"""Blinded grounding, frozen-stream admission, paired effect assays and governed release."""
import difflib
import getpass
import re
import sys
import time
from .core import (BASE, PLAN, SCHEDULE, applies, canonical, data, digest, now, require, uid, verifier)
from .policy import apply
from . import logic, tasksets

def operator(s, message):
    if s.mode=="scripted":
        return "simulated-operator"
    require(sys.stdin.isatty() and sys.stdout.isatty(),"a trusted local interactive operator is required")
    started=time.monotonic()
    require(input("Type the displayed confirmation exactly: "+message+"\n> ")==message,"cancelled")
    s.put("time",uid(),{"activity":"interactive confirmation","seconds":time.monotonic()-started})
    return "human/"+getpass.getuser()

def grounding(s,sub_id,scores,note):
    sub=s.get("submission",sub_id)
    require(sub["status"]=="completed" and len(scores)==4 and all(type(x) is int and 0<=x<=2 for x in scores),"invalid rubric")
    who=operator(s,"ground "+sub_id[:12])
    body={"submission":sub_id,"scores":scores,"pass":scores[0]==2 and min(scores)>0 and sum(scores)>=6,
          "note":note,"by":who,"rubric":"stage4-grounding-v1","at":now()}
    return s.put("ground",sub_id,body)

def change_diff(s,c):
    base=s.get("version",c["base"])["rules"]
    old=next((r for r in base if r["id"]==c["patch"]["rule_id"]),None)
    new=c["patch"]["replacement"]
    def lines(r):
        return [] if not r else [r["id"],canonical(r["scope"]),r["instruction"]]
    return "\n".join(difflib.unified_diff(lines(old),lines(new),"incumbent","candidate",lineterm=""))

def blind_queue(s):
    queue=[]
    block=s.optional("block","H1")
    records=s.rows("submission")
    sealed=sum(p["role"] in ("executor","reviewer") and s.get("trace",p["trace"])["phase"]=="source" for p in records)
    for sub in records:
        if sub["role"]=="combined" and block and sealed!=2*len(block["scheduled"]):
            continue
        if sub["status"]!="completed" or s.optional("ground",sub["id"]):
            continue
        tr=s.get("trace",sub["trace"])
        draft=sub["raw_draft"]
        def neutral(v):
            return re.sub(r"\b(?:as (?:the|an?) (?:executor|reviewer)|I (?:executed|reviewed) the task)\b","[role]",v,flags=re.I)
        view={"id":sub["id"],"operation":draft["operation"],"diagnosis":neutral(draft["inference"]),
              "benefit":draft["expected_benefit"],"risks":draft["risks"],"cited":draft["evidence_ids"],
              "evidence":dict(tr["view"]),"diff":change_diff(s,s.get("candidate",sub["candidate"])) if sub["candidate"] else None}
        if sub["role"]=="combined":
            view["evidence"].pop("feedback",None)
        queue.append(view)
    seed=s.get("manifest","pilot")["blind_seed"]
    return sorted(queue,key=lambda x:digest([seed,x["id"]]))

def possible_match(a,b):
    left,right=a["patch"],b["patch"]
    if left["rule_id"]==right["rule_id"]:
        return True
    x,y=left["replacement"],right["replacement"]
    if not x or not y or x["scope"]!=y["scope"]:
        return False
    words=lambda r:set(re.findall(r"[a-z]{4,}",r["instruction"].lower()))
    l,r=words(x),words(y)
    return bool(l and r and len(l&r)/len(l|r)>=0.30)

def relate(s,a,b,relation,reason):
    require(a!=b and relation in ("equivalent","contradicts","distinct") and reason.strip(),"invalid match decision")
    left,right=[s.get("candidate",k) for k in (a,b)]
    require(left["base"]==right["base"],"cross-base match")
    if relation=="equivalent":
        def scope(c):
            p=c["patch"]
            old=next((r for r in s.get("version",c["base"])["rules"] if r["id"]==p["rule_id"]),None)
            return (p["replacement"] or old)["scope"]
        require(scope(left)==scope(right),"scope mismatch")
    key=digest(sorted([a,b]))
    return s.put("match",key,{"a":a,"b":b,"relation":relation,"reason":reason,"by":operator(s,"match "+key[:12])})

def support(s,c,threshold=2,upto=None):
    require(type(threshold) is int and threshold>=1,"positive threshold required")
    name=tasksets.selected(s)
    schedule={r["case_id"]:r["slot"] for r in tasksets.schedule(name)["source_schedule"]}
    meta=tasksets.metadata(name)
    stream=[]
    for sub in s.rows("submission"):
        if not sub["candidate"] or sub["role"]!="executor" or not (s.optional("ground",sub["id"]) or {}).get("pass"):
            continue
        tr=s.get("trace",sub["trace"])
        if tr["version"]!=c["base"] or tr["phase"] not in ("source","repair_source"):
            continue
        slot=schedule.get(tr["case"],0)
        if upto is None or slot<=upto:
            stream.append((slot,sub,tr))
    groups=[]
    clusters=[]
    conflicts=[]
    pending=[]
    representatives=[]
    for slot,sub,tr in sorted(stream,key=lambda r:(r[0],r[1]["id"])):
        other=s.get("candidate",sub["candidate"])
        relation=(s.optional("match",digest(sorted([c["id"],other["id"]]))) or {}).get("relation")
        if other["id"]!=c["id"] and relation!="equivalent":
            if relation=="contradicts":
                conflicts.append(other["id"])
            elif not relation and possible_match(other,c):
                pending.append(other["id"])
            continue
        packet=tr["view"]["packet"]
        token=logic.fingerprints(packet) if name==logic.NAME else verifier.normalized_tokens(packet)
        source=meta[tr["case"]]["source_group"]
        representatives.append((slot,other["id"]))
        item=({"source":source,"trace":tr["id"],"submission":sub["id"],"slot":slot},token)
        linked=[cluster for cluster in clusters if any(source==old["source"] or (bool(token & words) if name==logic.NAME else verifier.near_duplicate(token,words))
                                                       for old,words in cluster)]
        for cluster in linked:
            clusters.remove(cluster)
        clusters.append([entry for cluster in linked for entry in cluster]+[item])
    groups=sorted((min((old for old,_ in cluster),key=lambda x:(x["slot"],x["submission"])) for cluster in clusters),
                  key=lambda x:(x["slot"],x["submission"]))
    first=representatives[0][1] if representatives else None
    return {"groups":groups,"threshold":threshold,"first_slot":groups[threshold-1]["slot"] if len(groups)>=threshold else None,
            "representative":first,"conflicts":sorted(set(conflicts)),"uncertain":sorted(set(pending)),
            "eligible":len(groups)>=threshold and first==c["id"] and not conflicts and not pending}

def bank(runner):
    return [(part,cid) for part in ("development","regression") for cid in runner.cases(part)]

def effect(pairs):
    wins=set()
    losses=critical=regression=usable=0
    for r in pairs:
        complete=r["inc_valid"] and r["cand_valid"]
        usable+=int(complete)
        if complete and r["part"]=="development" and r["in_scope"] and not r["inc"] and r["cand"]:
            wins.add(r["group"])
        regression+=int(r["part"]=="regression" and r["in_scope"] and complete)
        losses+=int(r["inc"] and not r["cand"])
        critical+=int(r["critical"])
    complete=len(pairs)==20 and usable==20 and len({(r["part"],r["case"]) for r in pairs})==20
    return {"wins":len(wins),"losses":losses,"critical":critical,"regression_covered":regression,"usable":usable,
            "complete":complete,"pass":complete and len(wins)>=2 and not losses and not critical and regression>0}

def assess(runner,cid,recheck=False):
    s=runner.s
    c=s.get("candidate",cid)
    base=s.get("version",c["base"])
    require(base["id"]==s.head(c["line"])["id"],"stale candidate")
    require(any(sub["candidate"]==cid and (s.optional("ground",sub["id"]) or {}).get("pass")
                for sub in s.rows("submission")),"blind grounding required")
    if s.mode=="live":
        misses={r["case"] for r in s.rows("trace") if r["phase"]=="source" and r["status"]=="completed" and not r["result"]["passed"]}
        require(len(misses)>=2,"headroom gate: fewer than two interpretable misses")
    patch=c["patch"]
    rules=apply(base["rules"],patch)
    if s.mode=="live":
        from .pilot import rule_tokens
        require(rule_tokens(rules)<=700,"rendered procedure token limit")
    trial={**base,"id":"trial-"+cid,"digest":digest(rules),"rules":rules}
    cases=bank(runner)
    from .core import S4,read
    bank_integrity=logic.bank_digest() if runner.dataset==logic.NAME else read(S4/"datasets/integrity.json")["sha256"]
    plan=digest([bank_integrity,[(p,i,digest(runner.cases(p)[i]),digest(runner.meta[i])) for p,i in cases]])
    signature=digest([cid,base["id"],base["digest"],trial["digest"],runner.profile,plan])
    phase="recheck" if recheck else "trial"
    rid=digest([signature,phase])
    if s.optional("receipt",rid):
        return s.get("receipt",rid)
    if recheck:
        require(s.get("receipt",digest([signature,"trial"]))["effect"]["pass"] and support(s,c)["eligible"],"ineligible recheck")
        known=[r for r in s.rows("receipt") if r["line"]==c["line"] and r["stage"]=="recheck"]
        limit=1 if runner.model==PLAN["api"]["fallback_provisional"] else 2
        require(len(known)<limit,"recheck allowance")
    target=next((r for r in base["rules"] if r["id"]==patch["rule_id"]),None)
    scope=(patch["replacement"] or target)["scope"]
    pairs=[]
    seed=s.get("manifest","pilot")["blind_seed"]
    for i,(part,key) in enumerate(sorted(cases,key=lambda x:digest([seed,rid,x]))):
        sides=[("inc",base),("cand",trial)]
        if recheck and i%2:
            sides.reverse()
        observations={}
        for side,version in sides:
            call_phase="recheck" if recheck else "baseline" if side=="inc" else "trial"
            slot=("baseline/"+base["id"] if call_phase=="baseline" else rid+"/"+side)+"/"+key
            tr=runner.task(part,key,version,call_phase,slot)
            observations[side]=tr
        a,b=observations["inc"],observations["cand"]
        pairs.append({"case":key,"part":part,"group":runner.meta[key]["source_group"],"in_scope":applies(scope,runner.cases(part)[key]["packet"]),
                      "inc":a["result"]["passed"],"cand":b["result"]["passed"],"critical":b["result"]["critical_error"],
                      "inc_valid":a["status"]=="completed","cand_valid":b["status"]=="completed",
                      "inc_trace":a["id"],"cand_trace":b["id"]})
    return s.put("receipt",rid,{"id":rid,"stage":phase,"signature":signature,"candidate":cid,"line":c["line"],
                  "base":base["id"],"snapshot":trial["digest"],"plan":plan,"profile":runner.profile,"mode":s.mode,
                  "pairs":pairs,"effect":effect(pairs),"admission_digest":digest(support(s,c)) if recheck else None,"at":now()})

def release_packet(s,cid):
    c=s.get("candidate",cid)
    base=s.get("version",c["base"])
    receipts={r["stage"]:r for r in s.rows("receipt") if r["candidate"]==cid}
    require(s.head(c["line"])["id"]==c["base"],"stale base")
    require(c["line"]=="M" or (s.mode=="scripted" and c["line"]=="repair-C"),"shadow has no release authority")
    admission=support(s,c)
    require(admission["eligible"],"missing or disputed independent support")
    require(set(receipts)=={"trial","recheck"},"incomplete receipts")
    trial,fresh=receipts["trial"],receipts["recheck"]
    require(fresh["admission_digest"]==digest(admission),"support changed since recheck")
    require(trial["signature"]==fresh["signature"] and all(r["mode"]==s.mode and r["effect"]==effect(r["pairs"])
            and r["effect"]["pass"] for r in receipts.values()),"receipts fail")
    rules=apply(base["rules"],c["patch"])
    require(digest(rules)==fresh["snapshot"] and not {p["inc_trace"] for p in trial["pairs"]}&{p["inc_trace"] for p in fresh["pairs"]},
            "snapshot or fresh recheck mismatch")
    return {"candidate":cid,"line":c["line"],"base":base["id"],"patch":c["patch"],"snapshot":digest(rules),
            "admission":admission,"receipts":[digest(trial),digest(fresh)],"profile":fresh["profile"],"mode":s.mode}

def decide(s,cid,decision,reason,expected=None):
    require(decision in ("approve","defer","reject") and reason.strip(),"decision or reason missing")
    if expected:
        prior=next((d for d in s.rows("decision") if d["candidate"]==cid and d["binding"]==expected
                    and d["decision"]==decision and d["reason"]==reason),None)
        if prior:
            return prior
    if decision=="approve":
        packet=release_packet(s,cid)
    else:
        c=s.get("candidate",cid)
        packet={**c,"candidate":cid,"active":s.head(c["line"])["id"],"mode":s.mode,"admission":support(s,c),
                "receipts":[digest(r) for r in s.rows("receipt") if r["candidate"]==cid],
                "evidence":[p["id"] for p in s.rows("submission") if p["candidate"]==cid]}
    token=digest(packet)
    if expected is not None:
        require(token==expected,"decision binding changed")
    who=operator(s,decision+" "+token)
    with s.atomic():
        require(not any(d["candidate"]==cid and d["decision"] in ("approve","reject") for d in s.rows("decision")),"already decided")
        if decision=="approve":
            require(release_packet(s,cid)==packet,"stale approval")
            require(not any(d["line"]==packet["line"] and d["decision"]=="approve" for d in s.rows("decision")),"pilot release limit")
        key=uid()
        record=s.put("decision",key,{"id":key,"candidate":cid,"line":packet["line"],"decision":decision,"reason":reason,"by":who,
                                     "binding":token,"packet":packet,"at":now()})
        if decision=="approve":
            base=s.get("version",packet["base"])
            s.version(packet["line"],apply(base["rules"],packet["patch"]),"publish",base,key)
        return record

def restore(s,line,expected,target,reason):
    old=s.get("version",target)
    require(old["line"]==line and old["id"]!=expected and reason.strip(),"incompatible restore")
    who=operator(s,"restore "+expected+" "+target)
    with s.atomic():
        base=s.head(line)
        require(base["id"]==expected and old["generation"]<base["generation"],"stale restore")
        decision=uid()
        s.put("restore",decision,{"id":decision,"by":who,"target":target,"reason":reason,"base":expected})
        result=s.version(line,old["rules"],"restore",base,decision)
        require(result["digest"]==old["digest"],"restore verification")
        return result
