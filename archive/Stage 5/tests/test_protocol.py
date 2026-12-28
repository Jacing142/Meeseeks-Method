from concurrent.futures import ThreadPoolExecutor
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from meeseeks import governance as g, pilot
from meeseeks.core import BASE, Store, digest
from meeseeks.runner import Runner
from meeseeks.scripted import Scripted, disposition, GOOD

class Protocol(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"state"
        self.s=Store(self.path)
        self.addCleanup(self.s.db.close)
        self.r=Runner(self.s,Scripted())
        self.v=self.s.seed("M",BASE)

    def submissions(self):
        pairs=[]
        for i,cid in enumerate(["po-03d7e8599714","po-f3eac2403eb7"]):
            tr=self.r.task("learning",cid,self.v,"source","slot"+str(i))
            sub=self.r.reflect(tr,self.v,"executor","w1")
            g.grounding(self.s,sub["id"],[2,2,1,2],"fixture")
            pairs.append((sub,tr))
        return pairs

    def test_publication_race(self):
        pairs=self.submissions()
        cid=pairs[0][0]["candidate"]
        g.assess(self.r,cid)
        g.assess(self.r,cid,True)
        def approve(i):
            s=Store(self.path)
            try:
                return g.decide(s,cid,"approve","race fixture")["id"]
            except ValueError:
                return None
            finally:
                s.db.close()
        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(sum(x is not None for x in pool.map(approve,range(2))),1)
        self.assertEqual(self.s.head("M")["generation"],1)
        self.assertEqual(self.s.get("trace",pairs[0][1]["id"])["version"],self.v["id"])

    def test_recheck_required_and_defer(self):
        cid=self.submissions()[0][0]["candidate"]
        g.assess(self.r,cid)
        with self.assertRaises(ValueError):
            g.decide(self.s,cid,"approve","first screen only")
        self.assertEqual(g.decide(self.s,cid,"defer","awaiting recheck")["decision"],"defer")
        self.assertEqual(self.s.head("M")["id"],self.v["id"])

    def test_changed_receipt_profile(self):
        cid=self.submissions()[0][0]["candidate"]
        g.assess(self.r,cid)
        other=Runner(self.s,Scripted(),effort="medium")
        with self.assertRaises(KeyError):
            g.assess(other,cid,True)

    def test_contradictory_matching_blocks_recheck(self):
        p=self.submissions()
        cid=p[0][0]["candidate"]
        tr=self.r.task("learning","po-bcb52cd4a968",self.v,"source","third")
        sub=self.r.submit(tr,self.v,"executor","w1",disposition("ADD","second_rule",text="Consult only the earliest update when sources disagree."),"fixture","completed")
        g.grounding(self.s,sub["id"],[2,1,2,1],"fixture")
        g.relate(self.s,cid,sub["candidate"],"contradicts","mutually inconsistent")
        gates=g.support(self.s,self.s.get("candidate",cid))
        self.assertFalse(gates["eligible"])
        self.assertIn(sub["candidate"],gates["conflicts"])

    def test_distinct_ids_duplicate_source(self):
        a,b=self.submissions()
        cid=a[0]["candidate"]
        meta=copy.deepcopy(self.r.meta)
        meta[b[1]["case"]]["source_group"]=meta[a[1]["case"]]["source_group"]
        with patch("meeseeks.core.lineage",return_value=meta):
            self.assertEqual(len(g.support(self.s,self.s.get("candidate",cid))["groups"]),1)

    def test_qualification_cannot_use_scripted_model_as_live_model(self):
        self.r.pretest()
        self.assertEqual(pilot.qualification(self.s)["route"],None)
        self.assertEqual(len(self.s.rows("submission")),10)

    def test_fake_release_into_live_fails(self):
        cid=self.submissions()[0][0]["candidate"]
        g.assess(self.r,cid)
        g.assess(self.r,cid,True)
        self.s.mode="live"
        with self.assertRaisesRegex(ValueError,"receipts fail"):
            g.release_packet(self.s,cid)

    def test_unknown_closed_slot_and_registration_gate(self):
        with patch.dict("os.environ",{},clear=True),self.assertRaises(ValueError):
            from meeseeks.transport import Hosted
            Hosted({},"luna")
        with self.assertRaises(KeyError):
            self.s.get("route","selected")

    def test_human_rubric_applied_to_every_individual_disposition(self):
        tr=self.r.task("learning","po-03d7e8599714",self.v,"source","slot")
        sub=self.r.reflect(tr,self.v,"executor","w1")
        grounded=g.grounding(self.s,sub["id"],[1,2,2,2],"evidence too weak")
        self.assertFalse(grounded["pass"])
        with self.assertRaises(ValueError):
            g.assess(self.r,sub["candidate"])

    def test_unknown_billing_recovery_preserves_original_slot(self):
        runner=self.r
        runner.s.mode="live"
        req={"model":runner.model}
        with patch.object(runner.adapter,"call",return_value={"status":"unknown_billing","billing_id":18,"raw":"","usage":{}}):
            with self.assertRaisesRegex(ValueError,"Reservation retained"):
                runner.ask(req,"once","source")
        self.assertEqual(len(self.s.rows("transport_loss")),1)
        self.assertFalse(self.s.rows("attempt"))
        with patch.object(runner.adapter,"call",return_value={"status":"administrative_loss","billing_id":18,"raw":"","usage":{}}):
            self.assertEqual(runner.ask(req,"once","source")["status"],"administrative_loss")
        self.assertEqual(len(self.s.rows("attempt")),1)
