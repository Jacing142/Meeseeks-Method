import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from meeseeks import custody, dashboard, governance, logic as k, logic_ops, pilot, reports, tasksets
from meeseeks.core import BASE, Store, canonical, digest, matches_schema, reflection_request, task_request
from meeseeks.logic_demo import ScriptedLogic, run_demo
from meeseeks.runner import Runner


class LogicCases(unittest.TestCase):
    def test_golden_truth_classes_and_operator_arity(self):
        def puzzle(a,b):
            return {"task":"knights_knaves","messages":[{"speaker":"Ada","id":"m1","claim":a},
                                                       {"speaker":"Bea","id":"m2","claim":b}]}
        for packet,count in [(puzzle(True,"Ada"),1),(puzzle("Ada","Bea"),4),
                             (puzzle(["not","Ada"],True),0),(puzzle(["xor","Ada","Bea"],False),2)]:
            self.assertEqual(len(k.solutions(packet)),count)
            self.assertEqual(sorted(k.witnesses(packet)),sorted(k.solutions(packet)))
        for expr in (["and","Ada"],["alien","Bea"],"Cal"):
            with self.assertRaises(ValueError):
                k.solutions(puzzle(expr,True))

    def test_reference_and_deterministic_regeneration(self):
        self.assertEqual(logic_ops.check()["verified"],56)
        before=k.bank_digest()
        k.corpus.cache_clear()
        self.assertEqual(digest(k.corpus()),before)
        self.assertEqual(set(k.corpus()),{"pretest","learning","development","regression","fresh","shift"})
        for part,bank in k.corpus().items():
            for row in bank.values():
                self.assertEqual("xor" in k.scope_tags(row["packet"]),part=="shift")
                self.assertEqual(row["parameters"]["people"],k.CONFIG["levels"][str(row["complexity"])][0])
                self.assertEqual(row["difficulty"]==5,row["solution_count"]!=1)

    def test_opaque_ids_renaming_and_variant_lineage(self):
        packet=list(k.corpus()["learning"].values())[0]["packet"]
        repl={n:"P"+str(i) for i,n in enumerate(k.names(packet))}
        def rename(e):
            return [e[0],*(rename(x) for x in e[1:])] if isinstance(e,list) else repl.get(e,e)
        variant=copy.deepcopy(packet)
        for m in variant["messages"]:
            m["speaker"]=repl[m["speaker"]]
            m["claim"]=rename(m["claim"])
        variant["messages"].reverse()
        self.assertEqual(k.structure(packet),k.structure(variant))
        variant["messages"][0]["claim"]=True
        self.assertTrue(k.fingerprints(packet) & k.fingerprints(variant))

    def test_strict_scoring_and_feedback(self):
        row=next(r for r in k.corpus()["learning"].values() if r["solution_count"]>1)
        packet=row["packet"]
        valid={"status":"UNIQUE","knights":list(next(k.witnesses(packet)))}
        result=k.score(valid,packet,row,"completed")
        self.assertEqual(result,{"passed":False,"codes":["CONCLUSION_UNSUPPORTED"],"critical_error":True})
        self.assertTrue(k.score({"status":"MULTIPLE","knights":[]},packet,row,"completed")["passed"])
        self.assertFalse(k.valid_answer({"status":"MULTIPLE","knights":[k.names(packet)[0]]},packet))
        self.assertFalse(matches_schema({"status":"UNKNOWN","knights":[]},k.SCHEMA))
        self.assertFalse(k.valid_answer({"status":"UNIQUE","knights":["unseen"]},packet))

    def test_export_and_independent_draw(self):
        with tempfile.TemporaryDirectory() as folder:
            dst=Path(folder)/"export"
            result=logic_ops.export_public(dst,"practice")
            self.assertFalse(result["registered_pilot"])
            self.assertEqual(result["verified"],56)
            row=json.loads((dst/"inputs/learning.jsonl").read_text().splitlines()[0])
            self.assertEqual(set(row),{"case_id","packet"})
            self.assertFalse((dst/"inputs/holdout.jsonl").exists())
            with self.assertRaises(FileExistsError):
                logic_ops.export_public(dst)


class LogicWorkflow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.path=Path(cls.tmp.name)/"demo.sqlite"
        cls.result=run_demo(cls.path)
        cls.s=Store(cls.path)

    @classmethod
    def tearDownClass(cls):
        cls.s.db.close()
        cls.tmp.cleanup()

    def test_pipeline_replay_and_receipts(self):
        self.assertEqual(self.result,run_demo(self.path))
        self.assertEqual(self.result["paid_calls"],0)
        self.assertTrue(self.result["matches_original"])
        self.assertEqual(self.result["approved"],2)
        for receipt in self.s.rows("receipt"):
            self.assertEqual(len(receipt["pairs"]),20)
            self.assertEqual(receipt["effect"],governance.effect(receipt["pairs"]))
            self.assertTrue(receipt["effect"]["pass"])
        self.assertEqual(reports.h1(self.s)[0]["assigned"],16)
        self.assertEqual(len([t for t in self.s.rows("trace") if t["part"]=="fresh" and t["phase"]=="inheritance"]),8)
        self.assertEqual(reports.repair_metrics(self.s)["targeted remove or modify"],2)
        self.assertEqual(self.s.head("M")["rules"],k.BASE)

    def test_blinding_and_paired_views(self):
        tr=next(t for t in self.s.rows("trace") if t["phase"]=="source")
        self.assertEqual(set(tr["view"]["packet"]),{"task","messages"})
        req1,req2=[reflection_request("fixture",tr["view"],role,"w1") for role in ("executor","reviewer")]
        self.assertEqual(req1["input"][1],req2["input"][1])
        for a in self.s.rows("attempt"):
            view=json.loads(a["request"]["input"][1]["content"])
            self.assertFalse(set(view)&{"case","difficulty","truth_category","solution_count","expected",
                                         "partition","seed","source_group","fixture","defect"})
            self.assertTrue(all(set(m)=={"id","speaker","claim"} for m in view["packet"]["messages"]))
            self.assertNotIn("holdout",view["packet"])
        repairs=[t for t in self.s.rows("trace") if t["line"].startswith("repair-")]
        self.assertTrue(all("finish_search" not in x["loaded_ids"] for x in repairs if x["line"]=="repair-A"))

    def test_controlled_probe_and_masked_dashboard(self):
        probes={p["fixture"]:p for p in self.s.rows("probe")}
        self.assertFalse(probes["isolated_error"]["passed"])
        self.assertTrue(probes["repeat"]["passed"])
        self.assertEqual(self.s.get("trace",probes["repeat"]["trace"])["case"],
                         self.s.get("trace",probes["isolated_error"]["trace"])["case"])
        html=dashboard.render(self.s,"difficulty")
        self.assertIn("intended level",html)
        self.assertIn("Scripted",html)
        self.assertIn("assigned reflections",html)
        with patch.object(self.s,"mode","live"),patch.object(dashboard,"cost_rows",return_value=[]):
            self.assertIn("Sealed during active review",dashboard.render(self.s,"difficulty"))

    def test_partition_binding_and_old_stores(self):
        runner=Runner(self.s,ScriptedLogic())
        with self.assertRaises(ValueError):
            runner.cases("holdout")
        key=next(iter(runner.cases("fresh")))
        with self.assertRaises(ValueError):
            runner.task("fresh",key,self.s.head("M"),"source","bad")
        tr=next(t for t in self.s.rows("trace") if t["part"]=="development")
        with self.assertRaises(ValueError):
            runner.reflect(tr,self.s.head("M"),"executor","w1")
        with self.assertRaises(ValueError):
            tasksets.register(self.s,"supplier")
        with tempfile.TemporaryDirectory() as folder:
            s=Store(Path(folder)/"old.sqlite")
            s.seed("M",BASE)
            self.assertEqual(tasksets.selected(s),"supplier")
            with self.assertRaises(ValueError):
                tasksets.register(s,k.NAME)
            s.db.close()

    def test_private_terminal_commitment_and_aggregate_only(self):
        with tempfile.TemporaryDirectory() as folder:
            vault=Path(folder)/"vault"
            receipt=logic_ops.create_vault(vault)
            self.assertEqual(set(receipt),{"count","holdout_commitment"})
            with self.assertRaises(ValueError):
                logic_ops.terminal_banks(vault,"0"*64)
            with self.assertRaises(FileExistsError):
                logic_ops.create_vault(vault)
            banks=logic_ops.terminal_banks(vault,receipt["holdout_commitment"])
            s=Store(Path(folder)/"custody.sqlite")
            tasksets.register(s,k.NAME,receipt["holdout_commitment"])
            runner=Runner(s,ScriptedLogic())
            result=custody.execute(runner,*banks,[s.seed("S0",k.BASE)])
            self.assertEqual(result["assigned_per_line"],12)
            self.assertFalse(any(cid in canonical(result) for cid in banks[0]))
            self.assertFalse(s.rows("submission"))
            s.db.close()
            self.assertFalse(any(t["part"]=="holdout" for t in self.s.rows("trace")))

    def test_logic_qualification_headroom_and_ledger_entry(self):
        # Scripted models never qualify for genuine observations.
        self.assertIsNone(pilot.qualification(self.s)["route"])
        from meeseeks.transport import Hosted
        with patch.dict("os.environ",{},clear=True),self.assertRaisesRegex(ValueError,"disabled"):
            Hosted({},"luna")

    def test_commission_pretest_routes_without_network(self):
        from contextlib import ExitStack
        from datetime import date
        import shutil
        from meeseeks.budget import MODELS
        from meeseeks.core import S4
        class FakeTransport(ScriptedLogic):
            mode="live"
            def __init__(self,config,route):
                pass
        class Encoding:
            def encode(self,text):
                return text.split()
        with tempfile.TemporaryDirectory() as folder, ExitStack() as stack:
            root=Path(folder)
            sparse=root/"s4"
            (sparse/"manifests").mkdir(parents=True)
            shutil.copy(S4/"manifests/artifact_integrity.json",sparse/"manifests")
            for name,value in [("LIVE_ROOT",root),("S4",sparse),("Hosted",FakeTransport)]:
                stack.enter_context(patch.object(pilot,name,value))
            stack.enter_context(patch.object(pilot,"tokenizer",return_value=Encoding()))
            stack.enter_context(patch.object(pilot,"operator",return_value="test-fixture"))
            stack.enter_context(patch.object(pilot.importlib.metadata,"version",return_value="fixture"))
            prices={"verified_on":date.today().isoformat(),"source":"https://fixture.invalid","all_in_verified":True,
                    "rates":{m:dict(input=1,output=1,read=1,write=1) for m in MODELS}}
            store=pilot.live_store()
            with self.assertRaisesRegex(ValueError,"commitment"):
                pilot.commission(store,prices,"logic")
            pilot.commission(store,prices,"logic","a"*64)
            self.assertEqual(tasksets.selected(pilot.authorize(prices)),"logic")
            self.assertEqual(pilot.pretest(prices)["tasks"],20)
            qual=pilot.live_store("qualification")
            for m in pilot.qualification(qual)["models"]:
                self.assertEqual([m["calibration"][str(i)]["assigned"] for i in range(1,6)],[2]*5)
            self.assertFalse(store.rows("trace"))
            self.assertIsNone(pilot.qualification(qual)["route"])
            store.db.close()
            qual.db.close()
