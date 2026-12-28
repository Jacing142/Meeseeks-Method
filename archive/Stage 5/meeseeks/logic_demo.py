"""Scripted faults for pipeline acceptance. The transport sees only the public request."""
import json
from . import logic, tasksets
from .core import ROOT, Store, canonical, read, require
from .governance import assess, decide, grounding, restore, support
from .runner import Runner
from .scripted import disposition

CHECK = "Verify that alternative assignments exist before describing the evidence as underdetermined."


def proposal(operation, key, rule=None, instruction=None):
    draft = disposition(operation,key,rule,instruction)
    draft.update(effect="Check the claimed number of consistent assignments.",
                 inference="The conclusion lacks adequate evidence for the number of assignments claimed.",
                 expected_benefit={"dimension":"accuracy","claim":"Distinguish contradictory evidence from alternative assignments."},
                 risks=["Further search can increase execution time."])
    return draft


class ScriptedLogic:
    mode = "scripted"
    retained_supported = False

    def call(self, req, slot, phase):
        kind = req["text"]["format"]["name"]
        view = json.loads(req["input"][1]["content"])
        rules = {r["id"]:r for r in view["procedures"]}
        early_stop = next((r for r in rules.values() if "conclude the search" in r["instruction"]),None)
        draft = disposition()
        if kind == "reflection":
            if not view["feedback"]["passed"] and view["answer"]["status"] == "UNIQUE" and early_stop:
                draft = proposal("REMOVE",early_stop["id"],early_stop)
            elif not view["feedback"]["passed"] and view["answer"]["status"] == "MULTIPLE":
                draft = proposal("ADD","verify_alternatives",instruction=CHECK)
            obj = draft
        else:
            worlds = list(logic.witnesses(view["packet"]))
            answer = logic.answer_for(worlds)
            if worlds and early_stop:
                answer = logic.answer_for(worlds[:1])
            if not worlds and CHECK not in {r["instruction"] for r in rules.values()}:
                answer = {"status":"MULTIPLE","knights":[]}
            obj = {"answer":answer,"contribution":draft} if kind=="combined" else answer
        return {"status":"completed","raw":canonical(obj),"usage":{},"model":"scripted-logic-v1","billing_id":None}


def probes(s):
    """An ungoverned observation line for known interventions; cannot supply M support."""
    class Perturbation(ScriptedLogic):
        def call(self, req, slot, phase):
            result = super().call(req,slot,phase)
            if phase=="probe":
                packet=json.loads(req["input"][1]["content"])["packet"]
                answer=logic.answer_for(list(logic.witnesses(packet)))
                if self.perturb:
                    answer={"status":"IMPOSSIBLE" if answer["status"]!="IMPOSSIBLE" else "MULTIPLE","knights":[]}
                result["raw"]=canonical(answer)
            return result

    transport=Perturbation()
    r=Runner(s,transport,"scripted-probe-v1")
    v=s.seed("probe",r.base)
    bank=logic.corpus()["learning"]
    for label,spec,perturb in (("multiple","2M",False),("contradiction","3I",False),
                               ("extreme","4U",False),("isolated_error","4U",True),("repeat","4U",False)):
        index=logic.CONFIG["partitions"]["learning"].index(spec)
        cid=list(bank)[index]
        transport.perturb=perturb
        trace=r.task("learning",cid,v,"probe","probe/"+label)
        sub=r.reflect(trace,v,"executor","w1","probe_reflection")
        if not s.optional("probe",label):
            s.put("probe",label,{"fixture":label,"trace":trace["id"],"submission":sub["id"],
                  "perturbed":perturb,"passed":trace["result"]["passed"],"operation":sub["raw_draft"]["operation"]})


def run_demo(path):
    s = Store(path)
    try:
        tasksets.register(s,logic.NAME)
        if s.optional("demo","complete"):
            return s.get("demo","complete")
        r = Runner(s,ScriptedLogic(),"scripted-logic-v1")
        if not s.head("M") or s.head("M")["generation"]==0:
            r.pilot()
        initial = next(v for v in s.rows("version") if v["line"]=="M")
        defect = read(ROOT/"fixtures/logic_repair.json")["rule"]
        definitions = {line:s.seed(line,r.base if line=="repair-A" else r.base+[defect])
                       for line in ("repair-A","repair-B","repair-C")}
        # These are selected controlled fixtures. Keep allocation and planted cause off the prompt.
        sources = [cid for cid,row in logic.corpus()["learning"].items() if row["solution_count"]>1][:2]
        definitions={line:next(v for v in s.rows("version") if v["line"]==line) for line in definitions}
        for cid in sources:
            for line,v in definitions.items():
                tr = r.task("learning",cid,v,"repair_source",line+"/"+cid)
                if line=="repair-C":
                    r.reflect(tr,v,"executor","w1","repair_reflection")
        for sub in s.rows("submission"):
            if sub["status"]=="completed" and not s.optional("ground",sub["id"]):
                grounding(s,sub["id"],[2,2,1,2],"scripted grounding fixture")
        for candidate in s.rows("candidate"):
            cid = candidate["id"]
            if any(d["candidate"]==cid for d in s.rows("decision")):
                continue
            rec = assess(r,cid)
            if rec["effect"]["pass"] and support(s,candidate)["eligible"]:
                assess(r,cid,True)
                decide(s,cid,"approve","simulated review of exact patch")
        require(s.head("M")["generation"]>=1 and s.head("repair-C")["generation"]==1,"scripted release fixture")
        if s.head("M")["event"]!="restore":
            r.inheritance()
        for cid in r.cases("fresh"):
            for line in definitions:
                r.task("fresh",cid,s.head(line),"repair_followup","follow/"+line+"/"+cid)
        v1=next(v for v in s.rows("version") if v["line"]=="M" and v["event"]=="publish")
        for cid in r.cases("shift"):
            for version in (s.head("S0"),v1):
                r.task("shift",cid,version,"shift","shift/"+version["id"]+"/"+cid)
        probes(s)
        restored = s.head("M") if s.head("M")["event"]=="restore" else restore(s,"M",s.head("M")["id"],initial["id"],"scripted restore verification")
        return s.put("demo","complete",{"mode":"scripted","dataset":logic.FAMILY,
            "controlled_probes":len(s.rows("probe")),"source_pairs":len(r.schedule["source_schedule"]),"attempts":len(s.rows("attempt")),
            "receipts":len(s.rows("receipt")),"approved":len(s.rows("decision")),
            "matches_original":restored["digest"]==initial["digest"],"paid_calls":0,"inference_usd":0})
    finally:
        s.db.close()
