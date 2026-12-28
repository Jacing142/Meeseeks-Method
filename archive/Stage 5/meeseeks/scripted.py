"""Synthetic transport. Reads only the model-visible request. No labels or evaluator access."""
import json
from .core import canonical

GOOD="Trace unresolved conflicts and ambiguous line assignments before choosing a status. Escalate a material unresolved conflict for review."
BAD="Treat a routine request for further evidence as a material conflict requiring review."
REPAIR="Escalate only material unresolved contradictions or ambiguous attribution. Keep ordinary missing evidence unknown."

def disposition(op="ABSTAIN",key=None,rule=None,text=None):
    active=op!="ABSTAIN"
    replacement={"id":key,"kind":"procedure","scope":{"include_tags":[],"exclude_tags":[]},"instruction":text} if text else None
    return {"operation":op,"rule_id":key,"expected_rule_revision":rule and rule["revision"],"replacement":replacement,
            "effect":"Distinguish missing evidence from conflicting evidence." if active else None,
            "evidence_ids":["m1","feedback"] if active else [],
            "inference":"The trace warrants a distinct conflict check." if active else "No specific supported edit.",
            "expected_benefit":{"dimension":"accuracy","claim":"Improve classification of ambiguous evidence."} if active else None,
            "risks":["A credible contradiction could still be missed."] if active else [],
            "confidence":None}

class Scripted:
    mode="scripted"
    retained_supported=False
    def call(self,req,slot,phase):
        kind=req["text"]["format"]["name"]
        prompt,body=req["input"]
        view=json.loads(body["content"])
        packet=view["packet"]
        rules=view["procedures"]
        instructions={r["instruction"] for r in rules}
        words=" ".join(m["text"].lower() for m in packet["messages"])
        conflict=any(s in words for s in ("equal authority","two pickups","one of those","quantity dispute","torn off","31 november"))
        status="REVIEW" if conflict and GOOD in instructions else "UNKNOWN"
        pending=any(s in words for s in ("awaiting instructions","ever moved","likely window","workshop bulletin","no confirmed dispatch","other 28"))
        if pending and (BAD in instructions or any(r["id"]=="classify_pending" and r["instruction"]!=REPAIR for r in rules)):
            status="REVIEW"
        answer={"status":status,"shipped_units":None,"confirmed_ship_date":None}
        draft=disposition()
        if kind=="reflection":
            loaded={r["id"]:r for r in rules}
            if "classify_pending" in loaded and not view["feedback"]["passed"] and pending:
                draft=disposition("REMOVE","classify_pending",loaded["classify_pending"])
            elif conflict and not view["feedback"]["passed"]:
                reviewer=prompt["content"].startswith(("Another agent","Reflect as the reviewer"))
                draft=disposition("ADD","review_pending" if reviewer else "check_conflict",text=BAD if reviewer else GOOD)
            elif view["feedback"]["passed"]:
                draft=disposition("VALIDATE","read_scope",loaded["read_scope"])
        obj=draft if kind=="reflection" else {"answer":answer,"contribution":draft} if kind=="combined" else answer
        return {"status":"completed","raw":canonical(obj),"usage":{},"model":"scripted-v1","billing_id":None}
