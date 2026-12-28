from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import copy
import json
from pathlib import Path
import os
from tempfile import TemporaryDirectory
import threading
import unittest
from unittest.mock import patch
from meeseeks.budget import CEILING, Ledger, MODELS, upper, verify_prices
from meeseeks.core import BASE, Store, data, task_request
from meeseeks.transport import Hosted

def prices():
    return {"verified_on":datetime.now(timezone.utc).date().isoformat(),"all_in_verified":True,
            "source":"https://example.invalid/offline-test","rates":{m:{"input":0.10,"write":0.125,"read":0.01,"output":0.50} for m in MODELS}}

class Accounting(unittest.TestCase):
    def setUp(self):
        self.temp=TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/"ledger"
        self.ledger=Ledger(self.path)
        self.addCleanup(self.ledger.db.close)
        self.config=prices()
        self.req=task_request(MODELS[0],next(iter(data("learning").values()))["packet"],BASE)

    def reserve(self,slot="test",phase="source",count=2200,route="luna"):
        return self.ledger.reserve(slot,phase,self.req,self.config,count,route)

    def test_disabled_by_default(self):
        with patch.dict(os.environ,{},clear=True),self.assertRaises(ValueError):
            Hosted(self.config,"luna")

    def test_prices_must_be_verified(self):
        for key,bad in (("verified_on","2000-01-01"),("all_in_verified",False),("source","")):
            with self.assertRaises(ValueError):
                verify_prices({**self.config,key:bad})
        self.config["rates"][MODELS[0]]["output"]=-1
        with self.assertRaises(ValueError):
            self.reserve()

    def test_input_output_phase_caps(self):
        for count in (True,-2,2601):
            with self.assertRaises(ValueError):
                self.reserve(count=count)
        self.req["max_output_tokens"]=901
        with self.assertRaises(ValueError):
            self.reserve()
        self.req["max_output_tokens"]=900
        for phase in ("repair","retained","other"):
            with self.assertRaises(ValueError):
                self.reserve(phase=phase)

    def test_round_up_and_billing_categories(self):
        self.assertEqual(upper("0.0000001",1),1)
        idx=self.reserve()
        self.assertEqual(self.ledger.totals()["held"],775000)
        self.ledger.settle(idx,{"input_tokens":1000,"output_tokens":100,"input_tokens_details":{"cached_tokens":400},
                              "output_tokens_details":{"reasoning_tokens":60}},self.config["rates"][MODELS[0]],"completed")
        self.assertEqual(self.ledger.totals()["billed"],0)
        self.assertEqual(self.ledger.totals()["estimated"],175000)
        self.ledger.reconcile(idx,120000,"fixture invoice")
        self.assertEqual(self.ledger.totals()["liability"],120000)
        with self.assertRaises(ValueError):
            self.ledger.reconcile(idx,0,"duplicate")

    def test_aggregate_mixed_models_and_reserved_followup(self):
        self.config["rates"][MODELS[0]]["output"]=5500
        idx=self.reserve(phase="pretest_task")
        self.ledger.settle(idx,{"input_tokens":2600,"output_tokens":900},self.config["rates"][MODELS[0]],"completed")
        self.req["model"]=MODELS[1]
        self.config["rates"][MODELS[1]]["output"]=5500
        with self.assertRaises(ValueError):
            self.reserve("fallback",phase="pretest_task",route="mini")
        self.config["rates"][MODELS[1]]["output"]=0.5
        # Rate changes are frozen; a single feasible call cannot discard follow-up allocation.
        self.req["model"]=MODELS[0]
        with self.assertRaisesRegex(ValueError,"cap|reserve"):
            self.reserve("next")

    def test_cap_across_routes_same_prices(self):
        for model in MODELS:
            self.config["rates"][model]["output"]=3000
        first=self.reserve(phase="pretest_task")
        self.ledger.settle(first,{"input_tokens":2500,"output_tokens":900},self.config["rates"][MODELS[0]],"completed")
        self.req["model"]=MODELS[1]
        with self.assertRaisesRegex(ValueError,"cap"):
            self.reserve("pretest-mini",phase="pretest_task",route="mini")
        self.assertLess(self.ledger.totals()["liability"],CEILING)

    def test_concurrent_reservation(self):
        barrier=threading.Barrier(2)
        def reserve(i):
            ledger=Ledger(self.path)
            barrier.wait()
            try:
                return ledger.reserve(str(i),"source",self.req,self.config,2200,"luna")
            except ValueError:
                return None
            finally:
                ledger.db.close()
        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(sum(x is not None for x in pool.map(reserve,[1,2])),1)
        self.assertEqual(self.ledger.totals()["calls"],1)

    def test_crash_unknown_and_retry(self):
        idx=self.reserve()
        restarted=Ledger(self.path)
        with self.assertRaises(ValueError):
            restarted.reserve("new","source",self.req,self.config,2200,"luna")
        self.assertEqual(restarted.totals()["held"],self.ledger.totals()["held"])
        restarted.unknown(idx)
        self.assertEqual(len(restarted.unresolved()),1)
        restarted.reconcile(idx,5000,"manual evidence",retry=True)
        restarted.db.close()
        second=self.reserve()
        self.ledger.unknown(second)
        self.ledger.reconcile(second,5000,"second reconciliation",retry=True)
        with self.assertRaises(ValueError):
            self.reserve()

    def test_phase_limit_not_reset_after_reopen(self):
        for i in range(16):
            idx=self.reserve("task"+str(i))
            self.ledger.settle(idx,{"input_tokens":200,"output_tokens":50},self.config["rates"][MODELS[0]],"completed")
        with self.assertRaisesRegex(ValueError,"phase"):
            self.reserve("excess")

    def test_malformed_usage_cannot_release_reservation(self):
        idx=self.reserve()
        for values in [{},{"input_tokens":False,"output_tokens":3},{"input_tokens":9,"output_tokens":-1}]:
            with self.assertRaises(ValueError):
                self.ledger.settle(idx,values,self.config["rates"][MODELS[0]],"completed")
        self.assertGreater(self.ledger.totals()["held"],0)

    def test_hosted_envelope_without_network(self):
        with patch.dict(os.environ,{"MEESEEKS_LIVE":"STAGE6_AUTHORISED","OPENAI_API_KEY":"fixture-never-sent"}),patch("meeseeks.transport.LIVE_ROOT",Path(self.temp.name)):
            adapter=Hosted(self.config,"luna")
            response={"id":"offline-mock","model":MODELS[0],"status":"incomplete","incomplete_details":{"reason":"max_output_tokens"},
                      "output":[],"usage":{"input_tokens":1800,"output_tokens":900},"service_tier":"default"}
            with patch.object(adapter,"_post",side_effect=[{"input_tokens":1800},response]) as mock:
                actual=adapter.call(self.req,"envelope","source")
                self.assertEqual(actual["status"],"truncated")
                self.assertEqual(mock.call_count,2)
                self.assertNotIn("fixture-never-sent",json.dumps(mock.call_args_list,default=str))
            with patch.object(adapter,"_post",side_effect=AssertionError("duplicate network request")):
                self.assertEqual(adapter.call(self.req,"envelope","source")["status"],"administrative_loss")
            with patch.object(adapter,"_post",side_effect=[{"input_tokens":1800},TimeoutError()]):
                self.assertEqual(adapter.call(self.req,"disconnect","source")["status"],"unknown_billing")
            self.assertGreater(adapter.ledger.totals()["held"],0)
            with patch.object(adapter,"_post",side_effect=AssertionError("retry before reconciliation")),self.assertRaises(ValueError):
                adapter.call(self.req,"disconnect","source")
            adapter.ledger.db.close()
