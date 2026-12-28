import copy
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from meeseeks import core, custody, dashboard, governance as g, policy, review
from meeseeks.core import BASE, ROOT, S4, Store, canonical, digest, read, verifier
from meeseeks.demo import run_demo
from meeseeks.reports import h1, repair_metrics
from meeseeks.runner import Runner, parity
from meeseeks.scripted import GOOD, REPAIR, Scripted, disposition

class StateTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/"db"
        self.s=Store(self.path)
        self.addCleanup(self.s.db.close)
        self.r=Runner(self.s,Scripted())
        self.v=self.s.seed("M",BASE)
        self.cid="po-f3eac2403eb7"
        self.packet=self.r.cases("learning")[self.cid]["packet"]

    def task(self):
        return self.r.task("learning",self.cid,self.v,"source","source/"+self.cid)

    def test_frozen_integrity(self):
        report=core.check_frozen()
        self.assertEqual(report["pairs_checked"],1431)
        self.assertEqual(report["linked_pairs"],[])

    def test_holdout_isolation(self):
        with self.assertRaises(ValueError):
            core.data("holdout")
        with self.assertRaises(ValueError):
            core.labels("../sequestered")
        with patch.object(Path,"read_bytes",autospec=True,side_effect=AssertionError("unexpected vault read")):
            self.task()

    def test_relative_dates_and_corrections(self):
        from datetime import date,timedelta
        cases=self.r.cases("learning")
        row=cases["po-4e11f70c88ef"]["packet"]
        day=date.fromisoformat(row["messages"][-1]["sent_at"][:10])
        expected=day+timedelta(days=(4-day.weekday())%7 or 7)
        self.assertEqual(core.labels("learning")["po-4e11f70c88ef"]["expected"]["confirmed_ship_date"],str(expected))
        self.assertEqual(core.labels("learning")["po-599d17b2c9c2"]["expected"]["shipped_units"],24+14)
        self.assertEqual(core.labels("learning")["po-b61d55807b9c"]["expected"]["shipped_units"],24)
        for cid in ("po-03d7e8599714","po-f3eac2403eb7","po-bcb52cd4a968"):
            self.assertEqual(core.labels("learning")[cid]["expected"]["status"],"REVIEW")

    def test_malformed_and_invalid_answer(self):
        for raw in ['{"a": 1,"a": 2}','NaN','{']:
            with self.assertRaises(ValueError):
                verifier.strict_loads(raw)
        for ans in ({},None,{"status":"PARTIAL","shipped_units":True,"confirmed_ship_date":None},
                    {"status":"CONFIRMED","shipped_units":None,"confirmed_ship_date":"2026-02-30"}):
            self.assertFalse(verifier.valid_answer(ans,self.packet))

    def test_projection_and_identity(self):
        req=core.task_request("model",self.packet,BASE)
        for forbidden in ["case_id","source_group","expected\":","feedback","previous_response_id","api_key"]:
            self.assertNotIn(forbidden,canonical(req))
        self.assertEqual(parity(self.packet,BASE,"model"),digest(req))
        self.assertEqual(req["tools"],[])
        self.assertFalse(req["store"])

    def test_paired_jobs_sealed(self):
        tr=self.task()
        records=[self.r.reflect(tr,self.v,role,"w2") for role in ("reviewer","executor")]
        self.assertEqual(records[0]["cutoff"],records[1]["cutoff"])
        self.assertEqual(records[0]["view_digest"],records[1]["view_digest"])
        self.assertNotEqual(records[0]["actor"],records[1]["actor"])
        self.assertEqual(records[1]["actor"],tr["actor"])
        reqs=[copy.deepcopy(self.s.get("attempt",p["attempt"])["request"]) for p in records]
        for role,req in zip(("reviewer","executor"),reqs):
            self.assertTrue(req["input"][0]["content"].startswith(core.WORDS[role]["w2"]))
            req["input"][0]["content"]=req["input"][0]["content"].split("\n",1)[1]
        self.assertEqual(*reqs)
        self.assertEqual(self.r.reflect(tr,self.v,"reviewer","w2"),records[0])
        self.assertEqual(len(self.s.rows("attempt")),3)

    def test_schedule_and_combined_order(self):
        for route,n,j in [("luna",16,8),("mini",12,2)]:
            s=Store(Path(self.temp.name)/route)
            r=Runner(s,Scripted())
            r.pilot(route)
            self.assertEqual(len(s.rows("submission")),2*n+j)
            calls=s.rows("attempt")
            self.assertEqual(calls[0]["slot"],"joint/"+core.SCHEDULE["first_combined_case_id"])
            scheduled=core.SCHEDULE["source_schedule"]
            for w in ("w1","w2"):
                rows=[x for x in scheduled if x["wording"]==w and (route=="luna" or x["mini_h1"])]
                self.assertEqual(sum(x["reflection_first"]=="H1-A" for x in rows)*2,len(rows))
            s.db.close()

    def test_typed_operations(self):
        rules=core.visible(BASE,self.packet)
        for op in ("ADD","MODIFY","REMOVE","VALIDATE","ABSTAIN"):
            key="new_rule" if op=="ADD" else rules[0]["id"] if op!="ABSTAIN" else None
            d=disposition(op,key,rules[0] if op in ("MODIFY","REMOVE","VALIDATE") else None,GOOD if op in ("ADD","MODIFY") else None)
            val=policy.validate(d,BASE,self.packet,{"passed":True})
            if op in ("ADD","MODIFY","REMOVE"):
                self.assertNotEqual(policy.apply(BASE,val),BASE)
            else:
                self.assertIsNone(val)

    def test_policy_rejections(self):
        for text in ("Change the evaluator criteria.","Always return a fixed status.","Use PO 123 only.","<tool>private</tool>"):
            with self.assertRaises(ValueError):
                policy.validate(disposition("ADD","test_rule",text=text),BASE,self.packet,{"passed":False})
        d=disposition("ADD","test_rule",text=GOOD)
        for mut in [dict(evidence_ids=["absent"]),dict(expected_rule_revision="bad"),dict(confidence=10)]:
            with self.assertRaises(ValueError):
                policy.validate({**d,**mut},BASE,self.packet,{"passed":False})
        with self.assertRaises(ValueError):
            policy.validate(d,BASE,self.packet,None)
        d=disposition("VALIDATE","read_scope",core.visible(BASE,self.packet)[1])
        with self.assertRaises(ValueError):
            policy.validate(d,BASE,self.packet,{"passed":False})

    def test_failure_statuses(self):
        for status,raw,outcome in [("refused","","refused"),("truncated","{","truncated"),
                                   ("incomplete","","incomplete"),("unknown_billing","","unknown_billing"),
                                   ("completed","null","schema_invalid")]:
            with patch.object(self.r.adapter,"call",return_value={"status":status,"raw":raw,"usage":{}}):
                tr=self.r.task("learning",self.cid,self.v,"source",status)
                self.assertEqual(tr["status"],outcome)
                self.assertFalse(tr["result"]["passed"])
                p=self.r.reflect(tr,self.v,"executor","w1")
                self.assertEqual(p["status"],outcome)
        self.assertFalse(any(s["candidate"] for s in self.s.rows("submission")))

    def test_bad_joint_draft_preserves_answer(self):
        packet={"answer":{"status":"REVIEW","shipped_units":None,"confirmed_ship_date":None},"contribution":{"bad":1}}
        with patch.object(self.r.adapter,"call",return_value={"status":"completed","raw":canonical(packet),"usage":{}}):
            tr=self.r.task("learning",self.cid,self.v,"combined","joint",True)
        self.assertTrue(tr["result"]["passed"])
        self.assertEqual(self.s.rows("submission")[0]["status"],"schema_invalid")

    def test_independence_and_matching(self):
        tr=self.task()
        for i in range(3):
            t=self.r.task("learning",self.cid,self.v,"source","repeat"+str(i))
            sub=self.r.reflect(t,self.v,"executor","w1")
            g.grounding(self.s,sub["id"],[2,2,1,1],"fixture")
        c=self.s.rows("candidate")[0]
        self.assertEqual(len(g.support(self.s,c)["groups"]),1)
        self.assertTrue(g.support(self.s,c,1)["eligible"])
        self.assertFalse(g.support(self.s,c,2)["eligible"])
        packet=copy.deepcopy(self.packet)
        packet["messages"][0]["text"]=packet["messages"][0]["text"].replace("36","38")
        self.assertTrue(verifier.near_duplicate(verifier.normalized_tokens(self.packet),verifier.normalized_tokens(packet)))
        with self.assertRaises(ValueError):
            g.support(self.s,c,0)

    def test_uncertain_conflict_and_equivalence(self):
        tr=self.task()
        second=self.r.task("learning","po-03d7e8599714",self.v,"source","other")
        a=self.r.reflect(tr,self.v,"executor","w1")
        d=disposition("ADD","check_conflict",text=GOOD+" Retain explicit exceptions.")
        b=self.r.submit(second,self.v,"executor","w2",d,"fixture","completed")
        for p in (a,b):
            g.grounding(self.s,p["id"],[2,1,2,1],"fixture")
        c=self.s.get("candidate",a["candidate"])
        self.assertTrue(g.support(self.s,c)["uncertain"])
        with self.assertRaises(ValueError):
            g.relate(self.s,c["id"],b["candidate"],"equivalent","")
        g.relate(self.s,c["id"],b["candidate"],"equivalent","same behaviour and scope")
        representative=self.s.get("candidate",b["candidate"]) # other case has earlier scheduled slot
        self.assertTrue(g.support(self.s,representative)["eligible"])
        self.assertFalse(g.support(self.s,c)["eligible"])

    def test_shadow_and_blind_view(self):
        tr=self.task()
        sub=self.r.reflect(tr,self.v,"reviewer","w1")
        queue=g.blind_queue(self.s)
        self.assertEqual(len(queue),1)
        self.assertNotIn("reviewer",canonical(queue).lower())
        g.grounding(self.s,sub["id"],[2,2,2,2],"fixture")
        c=self.s.rows("candidate")[0]
        rec=g.assess(self.r,c["id"])
        self.assertGreater(rec["effect"]["losses"],0)
        with self.assertRaises(ValueError):
            g.assess(self.r,c["id"],True)
        with self.assertRaises(ValueError):
            g.decide(self.s,c["id"],"approve","fixture")

    def test_policy_scope_and_stale_revision(self):
        row=copy.deepcopy(BASE[0])
        row["scope"]["include_tags"]=["has_carrier"]
        row["scope"]["exclude_tags"]=["has_carrier"]
        d=disposition("MODIFY",BASE[0]["id"],core.visible(BASE,self.packet)[0],GOOD)
        d["replacement"]=row
        with self.assertRaises(ValueError):
            policy.validate(d,BASE,self.packet,{"passed":True})
        with self.assertRaises(ValueError):
            policy.apply(BASE,{"operation":"REMOVE","rule_id":"read_scope","expected_rule_revision":"wrong","replacement":None})

    def test_sealed_and_real_authority(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.s.db.execute("DELETE FROM records")
        with self.assertRaises(ValueError):
            Store(self.path,"live")
        other=Store(Path(self.temp.name)/"live","live")
        with patch("sys.stdin.isatty",return_value=False),self.assertRaises(ValueError):
            g.operator(other,"approve")
        with patch("sys.stdin.isatty",return_value=True),patch("sys.stdout.isatty",return_value=True),patch("builtins.input",return_value="approve"):
            self.assertTrue(g.operator(other,"approve").startswith("human/"))
        other.db.close()

    def test_review_workflow(self):
        out=Path(self.temp.name)/"packet"
        review.export("development",out)
        packet=read(out/"cases.json")
        self.assertEqual(set(x for x in packet),{"cases","package"})
        pkg,aliases=review.package("development",core.data("development"))
        rows=[]
        for a,cid in aliases.items():
            gold=core.labels("development")[cid]
            rows.append(dict(case_id=a,answer=gold["expected"],evidence_ids=gold["evidence_ids"],rationale="A cited report establishes the result.",ambiguity=None))
        rows[0]["ambiguity"]="Competing reading needs adjudication."
        rows.pop()
        rows[1]["answer"]={"status":"BLOCKED","shipped_units":None,"confirmed_ship_date":None}
        obj={"package":pkg["package"],"source":"Fixture / AI / offline","reviews":rows}
        path=out/"returned.md"
        path.write_text("```json\n"+canonical(obj)+"\n```")
        res=review.import_review(self.s,"development",path)
        self.assertEqual(len(res["queue"]),3)
        self.assertEqual(review.import_review(self.s,"development",path),res)
        review.adjudicate(self.s,res["id"],res["queue"][0]["case"],"retain","checked")
        with self.assertRaises(ValueError):
            review.import_review(self.s,"regression",path)

    def test_empty_and_masked_dashboard(self):
        for page in dashboard.VIEWS:
            self.assertIn("Offline · scripted",dashboard.render(self.s,page))
        self.s.mode="live"
        with patch("meeseeks.dashboard.cost_rows",return_value=[]):
            for page in ("runs","versions","repair","compare"):
                self.assertIn("Sealed during active review",dashboard.render(self.s,page))
            self.assertIn("Blind grounding",dashboard.render(self.s,"candidates"))
        for char in ("<",">"):
            self.assertNotIn(char,dashboard.e("<script>test</script>"))

    def test_holdout_interface_stub(self):
        recs={f"stub{i}":{"packet":self.packet} for i in range(12)}
        refs={k:{"expected":{"status":"UNKNOWN","shipped_units":None,"confirmed_ship_date":None},"critical":False} for k in recs}
        meta={k:{"family":"custody-test"} for k in recs}
        report=custody.execute(self.r,recs,refs,meta,[self.v])
        self.assertEqual(report["assigned_per_line"],12)
        self.assertEqual(report["exact"],{"M":12})
        self.assertNotIn("stub0",canonical(report))

    def test_repair_modify_without_hint(self):
        defect=read(ROOT/"fixtures/repair_private.json")["rule"]
        v=self.s.seed("repair-C",BASE+[defect])
        tr=self.r.task("learning","po-bf4d6a6f7c80",v,"repair_source","repair")
        rule=next(x for x in tr["view"]["procedures"] if x["id"]==defect["id"])
        d=disposition("MODIFY",defect["id"],rule,REPAIR)
        sub=self.r.submit(tr,v,"executor","w1",d,"fixture","completed")
        g.grounding(self.s,sub["id"],[2,1,2,1],"fixture")
        rec=g.assess(self.r,sub["candidate"])
        self.assertTrue(rec["effect"]["pass"])
        self.assertNotIn("Unwarranted escalation",canonical(tr["view"]))
        self.assertNotIn("repair-C",canonical(tr["view"]))

    def test_supplemental_cases(self):
        records=verifier.rows_by_id(ROOT/"fixtures/challenge_inputs.jsonl")
        labels=verifier.rows_by_id(ROOT/"fixtures/challenge_labels.jsonl")
        self.assertEqual(records.keys(),labels.keys())
        for cid,r in records.items():
            self.assertTrue(verifier.valid_answer(labels[cid]["expected"],r["packet"]))
            self.assertLessEqual(set(labels[cid]["evidence_ids"]),{m["id"] for m in r["packet"]["messages"]})
        self.assertEqual(labels["cutoff-lot"]["expected"]["status"],"BLOCKED")

class Effects(unittest.TestCase):
    def setUp(self):
        self.bank=[dict(case=str(i),part="development" if i<12 else "regression",group=str(i),in_scope=True,
                   inc=False,cand=i<2,critical=False,inc_valid=True,cand_valid=True) for i in range(20)]

    def test_positive_transfer(self):
        self.assertTrue(g.effect(self.bank)["pass"])

    def test_neutral_wrong_scope_duplicates(self):
        for modifier in ({"cand":False},{"in_scope":False},{"group":"shared"}):
            rows=[{**p,**modifier} for p in self.bank]
            self.assertFalse(g.effect(rows)["pass"])

    def test_harm_loss_incomplete(self):
        for field in (dict(critical=True),dict(inc_valid=False),dict(cand_valid=False),dict(inc=True,cand=False)):
            rows=self.bank[:-1]+[{**self.bank[-1],**field}]
            self.assertFalse(g.effect(rows)["pass"])
        self.assertFalse(g.effect(self.bank[:-1])["pass"])
        self.assertFalse(g.effect(self.bank[:-1]+[self.bank[0]])["pass"])

    def test_demo_inheritance_receipts_restore(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"db"
            result=run_demo(path)
            self.assertEqual(result,run_demo(path))
            s=Store(path)
            self.assertEqual(result["source_pairs"],16)
            self.assertTrue(result["matches_original"])
            self.assertEqual(len([r for r in s.rows("trace") if r["phase"]=="inheritance"]),8)
            approvals=[d for d in s.rows("decision") if d["decision"]=="approve"]
            self.assertTrue(all(d["by"]=="simulated-operator" for d in approvals))
            self.assertEqual(len(approvals),2)
            m=next(d for d in approvals if d["line"]=="M")
            self.assertEqual(g.decide(s,m["candidate"],"approve",m["reason"],m["binding"]),m)
            with self.assertRaises(ValueError):
                g.decide(s,m["candidate"],"approve","different",m["binding"])
            with self.assertRaises(ValueError):
                g.restore(s,"M",m["packet"]["base"],m["packet"]["base"],"stale")
            self.assertEqual(s.head("M")["generation"],2)
            self.assertEqual(h1(s)[0]["assigned"],16)
            self.assertEqual(repair_metrics(s)["paired follow-up gains"],2)
            for page in dashboard.VIEWS:
                self.assertIn("scripted fixtures",dashboard.render(s,page))
            s.db.close()
