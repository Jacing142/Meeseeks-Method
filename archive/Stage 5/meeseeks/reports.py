"""Read projections. Export no raw provider credentials, holdout rows or allocation key."""
from collections import Counter
from datetime import datetime
from math import comb
from .core import ROOT, SCHEDULE, digest, read
from .governance import support
from . import tasksets, logic

def exact_interval(k,n,alpha=.025):
    """Equal-tailed Clopper-Pearson interval, computed by inversion of the binomial CDF."""
    def solve(m,target):
        lo,hi=0.,1.
        for _ in range(55):
            p=(lo+hi)/2
            cdf=sum(comb(n,j)*p**j*(1-p)**(n-j) for j in range(m+1))
            if cdf>target:
                lo=p
            else:
                hi=p
        return (lo+hi)/2
    return (0 if k==0 else solve(k-1,1-alpha/2),1 if k==n else solve(k,alpha/2))

def h1(s):
    block=s.optional("block","H1")
    if not block:
        return []
    scores={}
    for p in s.rows("submission"):
        if p["role"] not in ("executor","reviewer"):
            continue
        tr=s.get("trace",p["trace"])
        if tr["phase"]!="source":
            continue
        ground=s.optional("ground",p["id"])
        receipt=next((r for r in s.rows("receipt") if r["candidate"]==p["candidate"] and r["stage"]=="trial"),None)
        eligible=p["status"]=="completed" and p["candidate"] is not None
        scores[tr["case"],p["role"]]=(bool(eligible and ground and ground["pass"] and receipt and receipt["effect"]["pass"]),
             bool(eligible and (not ground or (ground["pass"] and not receipt))))
    out=[]
    for w in ("all","w1","w2"):
        rows=[r for r in tasksets.schedule(tasksets.selected(s))["source_schedule"] if r["case_id"] in block["scheduled"] and (w=="all" or r["wording"]==w)]
        cells=Counter()
        unknown=0
        for r in rows:
            a,b=[scores.get((r["case_id"],role),(False,True)) for role in ("executor","reviewer")]
            cells[a[0],b[0]]+=1
            unknown+=int(a[1] or b[1])
        n=len(rows)
        a=exact_interval(cells[True,False],n)
        b=exact_interval(cells[False,True],n)
        interval=[round(a[0]-b[1],3),round(a[1]-b[0],3)] if n and not unknown and s.mode=="live" else None
        out.append({"wording":w,"assigned":n,"both":cells[True,True],"executor only":cells[True,False],
                    "reviewer only":cells[False,True],"neither credited":cells[False,False],"unknown pairs":unknown,"conservative 95% interval":interval,
                    "paired difference":round((cells[True,False]-cells[False,True])/n,3) if n else None})
    return out

def gates(s,threshold=2):
    out=[]
    for c in s.rows("candidate"):
        if c["line"]!="M":
            continue
        g1=support(s,c,1)
        g2=support(s,c,threshold)
        if g1["groups"] or g2["uncertain"]:
            history=[(slot,support(s,c,threshold,slot)["eligible"]) for slot in range(1,17)]
            direct=[slot for slot in range(1,17) if support(s,c,1,slot)["eligible"]]
            admitted=[slot for slot,valid in history if valid]
            receipt=next((r for r in s.rows("receipt") if r["candidate"]==c["id"] and r["stage"]=="trial"),None)
            out.append({"patch":c["id"][:10],"first G1 admission":min(direct,default=None),"first gated admission":min(admitted,default=None),
                        "delay in slots":min(admitted)-min(direct) if admitted and direct else None,
                        "screen utility":receipt["effect"]["pass"] if receipt and receipt["effect"]["complete"] else None,"direct first slot":g1["first_slot"],"threshold":threshold,
                        "threshold first slot":g2["first_slot"],"groups":len(g2["groups"]),
                        "eligible at close":g2["eligible"],"unresolved":len(g2["uncertain"])+len(g2["conflicts"])})
    return out

def repair_metrics(s):
    repair=[r for r in s.rows("trace") if r["line"].startswith("repair-")]
    p=read(ROOT/("fixtures/logic_repair.json" if tasksets.selected(s)==logic.NAME else "fixtures/repair_private.json"))
    subs=[x for x in s.rows("submission") if s.get("trace",x["trace"])["phase"]=="repair_source"]
    candidates={c["id"]:c for c in s.rows("candidate") if c["line"]=="repair-C"}
    def assigned(x):
        return candidates[x["candidate"]]["patch"] if x["candidate"] else None
    edits=[assigned(x) for x in subs if x["candidate"]]
    effects=[r for r in s.rows("receipt") if r["line"]=="repair-C" and r["stage"]=="trial"]
    follow=[r for r in repair if r["phase"]=="repair_followup"]
    controls={r["case"]:r["result"]["passed"] for r in follow if r["line"]=="repair-B"}
    adaptive=[r for r in follow if r["line"]=="repair-C"]
    ids={r["attempt"] for r in repair}|{x["attempt"] for x in subs}
    attempts=[a for a in s.rows("attempt") if a["id"] in ids]
    decision=next((d for d in s.rows("decision") if d["line"]=="repair-C" and d["decision"]=="approve"),None)
    cutoff=decision and decision["at"]
    before=[a for a in attempts if cutoff and a["started"]<=cutoff]
    wall=(datetime.fromisoformat(cutoff)-min(datetime.fromisoformat(a["started"]) for a in before)).total_seconds() if before else None
    versions=[v for v in s.rows("version") if v["line"]=="repair-C"]
    chars=[sum(len(r["instruction"]) for r in v["rules"]) for v in versions]
    return {"calls through repair approval":len(before),"wall seconds to repair approval":round(wall,3) if wall is not None else None,
            "instruction character change":chars[-1]-chars[0] if chars else None,"source dispositions":len(subs),"targeted remove or modify":sum(x["rule_id"]==p["rule"]["id"] and x["operation"] in ("REMOVE","MODIFY") for x in edits),
            "misattributed edits":sum(x["rule_id"]!=p["rule"]["id"] for x in edits),"additions":sum(x["operation"]=="ADD" for x in edits),
            "harmful tested repairs":sum(r["effect"]["losses"]>0 or r["effect"]["critical"]>0 for r in effects),
            "regression cases tested":sum(r["effect"]["regression_covered"] for r in effects),
            "fresh adaptive follow-ups":len(adaptive),"paired follow-up gains":sum(r["result"]["passed"] and controls.get(r["case"]) is False for r in adaptive),
            "calls including repair screens":len(attempts),"transport seconds":round(sum(a["elapsed"] for a in attempts),4),
            "scripted inference USD":0 if s.mode=="scripted" else None}


def difficulty_rows(s):
    """Independent denominators for task outcomes, reflection dispositions and useful edits."""
    groups = {}
    trial = {r["candidate"]:r["effect"]["pass"] for r in s.rows("receipt") if r["stage"]=="trial"}
    submits = {}
    for sub in s.rows("submission"):
        submits.setdefault(sub["trace"],[]).append(sub)
    for tr in s.rows("trace"):
        if tr["part"] in ("pretest","holdout") or tr["phase"] not in (
                "source","combined","inheritance","repair_source","repair_followup","restore_check","shift"):
            continue
        key=(tr["family"],tr["model"],tr["phase"],tr["line"],tr["generation"],tr.get("difficulty","unrated"),
             tr.get("truth_category","unclassified"))
        obs=groups.setdefault(key,Counter())
        obs["tasks"]+=1
        obs["exact"]+=int(tr["result"]["passed"])
        obs["technical"]+=int(tr["status"]!="completed")
        obs["false certainty"]+=int(tr["result"]["critical_error"])
        for sub in submits.get(tr["id"],[]):
            obs["assigned reflections"]+=1
            if sub["status"]!="completed":
                continue
            obs["valid reflections"]+=1
            obs["abstained"]+=int(sub["raw_draft"]["operation"]=="ABSTAIN")
            grounded=s.optional("ground",sub["id"])
            if sub["candidate"] and (grounded is None or (grounded["pass"] and sub["candidate"] not in trial)):
                obs["unresolved edits"]+=1
            obs["useful edits"]+=int(bool(grounded and grounded["pass"] and trial.get(sub["candidate"])))
    result=[]
    for key,g in sorted(groups.items(),key=lambda x:tuple(map(str,x[0]))):
        row=dict(zip(("family","model","phase","line","generation","intended level","truth class"),key))
        row.update({k:g[k] for k in ("tasks","exact","technical","false certainty","assigned reflections",
                                      "valid reflections","abstained","useful edits","unresolved edits")})
        row["success"]=f"{g['exact']/g['tasks']:.0%}"
        row["abstention / valid"]=f"{g['abstained']/g['valid reflections']:.0%}" if g["valid reflections"] else None
        result.append(row)
    return result
