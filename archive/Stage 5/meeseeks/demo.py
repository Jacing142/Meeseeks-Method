"""Reproducible scripted acceptance workflow. Only opens a scripted store."""
from .core import BASE, ROOT, Store, digest, read, require
from .governance import assess, decide, grounding, restore, support
from .runner import Runner, parity
from .scripted import Scripted

def run_demo(path):
    s=Store(path)
    from . import tasksets
    require(tasksets.selected(s)==tasksets.SUPPLIER,"use a separate supplier demo state")
    if s.optional("demo","complete"):
        return s.get("demo","complete")
    r=Runner(s,Scripted())
    r.pilot()
    initial=s.head("M")
    p0=parity(next(iter(r.cases("learning").values()))["packet"],BASE,r.model)
    defect=read(ROOT/"fixtures/repair_private.json")["rule"]
    v={line:s.seed(line,BASE if line=="repair-A" else sorted(BASE+[defect],key=lambda r:r["id"])) for line in ("repair-A","repair-B","repair-C")}
    cases=["po-c6bd02c07fce","po-bf4d6a6f7c80","po-03d7e8599714"]
    for cid in cases:
        for line,version in v.items():
            tr=r.task("learning",cid,version,"repair_source",line+"/"+cid)
            if line=="repair-C":
                r.reflect(tr,version,"executor","w1","repair_reflection")
    for sub in s.rows("submission"):
        if sub["status"]=="completed" and not s.optional("ground",sub["id"]):
            grounding(s,sub["id"],[2,2,1,2],"scripted rubric fixture")
    for c in s.rows("candidate"):
        assess(r,c["id"])
    for c in s.rows("candidate"):
        first=next(x for x in s.rows("receipt") if x["candidate"]==c["id"])
        if first["effect"]["pass"] and support(s,c)["eligible"]:
            assess(r,c["id"],True)
            decide(s,c["id"],"approve","scripted exact-patch demonstration")
        elif not first["effect"]["pass"]:
            decide(s,c["id"],"reject","scripted trial failed effect gate")
    r.inheritance()
    repaired=s.head("repair-C")
    require(repaired["generation"]==1,"scripted repair failed")
    for cid in cases:
        for line in v:
            r.task("learning",cid,s.head(line),"repair_followup","repair-follow/"+line+"/"+cid)
    restored=restore(s,"M",s.head("M")["id"],initial["id"],"exercise recovery")
    r.task("learning",cases[0],restored,"restore_check","restore-check")
    return s.put("demo","complete",{"mode":"scripted","p0_request":p0,"source_pairs":16,
                   "attempts":len(s.rows("attempt")),"receipts":len(s.rows("receipt")),"restore_digest":restored["digest"],
                   "matches_original":restored["digest"]==initial["digest"],"paid_calls":0,"inference_usd":0})
