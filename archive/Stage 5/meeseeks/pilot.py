"""Stage 6 entry points; explicit local commission, qualification and freeze precede H1."""
import importlib.metadata
from pathlib import Path
from .budget import LIVE_ROOT, MODELS
from .core import BASE, ROOT, S4, SCHEDULE, Store, build_digest, canonical, check_frozen, digest, now, read, require, visible, WORDS
from .governance import assess, operator, support
from .runner import Runner
from .transport import Hosted
from . import logic, logic_ops, tasksets

def tokenizer():
    try:
        import tiktoken
    except ImportError as exc:
        raise ValueError("Install the Stage 6 tokenizer and verify the encoding for this route.") from exc
    return tiktoken.get_encoding("o200k_base")

def rule_tokens(rules):
    return len(tokenizer().encode(canonical([dict(r,revision=digest(r)) for r in rules])))

def live_store(kind="pilot"):
    require(kind in ("pilot","qualification","custody"),"state compartment")
    return Store(LIVE_ROOT/(kind+".sqlite"),"live")

def commission(s,prices,dataset="supplier",commitment=None):
    from .budget import verify_prices
    check_frozen()
    verify_prices(prices)
    require(not (S4/"datasets/sequestered").exists(),"remove holdout from developer checkout after arranging custody")
    require(dataset in (tasksets.SUPPLIER,logic.NAME),"dataset")
    if dataset==logic.NAME:
        require(isinstance(commitment,str) and len(commitment)==64 and all(c in "0123456789abcdef" for c in commitment),
                "supply the custodian commitment")
        logic_ops.check()
    else:
        require(commitment is None,"unexpected logic commitment")
    require(rule_tokens(tasksets.base(dataset))<=700 and all(abs(len(tokenizer().encode(WORDS["executor"][w]))-
            len(tokenizer().encode(WORDS["reviewer"][w])))<=64 for w in ("w1","w2")),"token parity or V0 cap")
    who=operator(s,"COMMISSION STAGE 6 MAX USD 5")
    # Register and commission atomically so a failed commission cannot select a corpus.
    with s.atomic():
        require(not s.rows("authority") and not s.rows("dataset") and not s.rows("version"),"occupied commission compartment")
        s.put("dataset","registered",{"name":dataset,"holdout_commitment":commitment})
        return s.put("authority","initial",{"by":who,"rates":digest(prices["rates"]),"at":now(),
                 "dataset":dataset,"corpus_digest":logic.bank_digest() if dataset==logic.NAME else None,"holdout_commitment":commitment,
                 "attestation":"Model access, all-in pricing, custody, qualified tokenizer, review plan and frozen label decisions checked",
                 "build":build_digest(),"artifact_manifest":digest(read(S4/"manifests/artifact_integrity.json")),
                 "tokenizer":importlib.metadata.version("tiktoken")})

def authorize(prices):
    root=live_store()
    authority=root.get("authority","initial")
    check_frozen()
    require(not (S4/"datasets/sequestered").exists(),"use a holdout-excluded learning checkout")
    require(authority["build"]==build_digest() and authority["artifact_manifest"]==digest(read(S4/"manifests/artifact_integrity.json")),
            "implementation or protected manifest changed after commission")
    require(authority.get("dataset","supplier")==tasksets.selected(root),"registered task family changed")
    if tasksets.selected(root)==logic.NAME:
        require(authority["holdout_commitment"]==root.get("dataset","registered")["holdout_commitment"]
                and authority["corpus_digest"]==logic.bank_digest()
                and logic_ops.public_manifest()==read(logic_ops.MANIFEST),"logic corpus changed since registration")
    require(digest(prices["rates"])==authority["rates"],"price profile differs from commission")
    return root

def pretest(prices):
    root=authorize(prices)
    s=live_store("qualification")
    if tasksets.selected(root)==logic.NAME:
        tasksets.register(s,logic.NAME,root.get("dataset","registered")["holdout_commitment"])
    runners=[Runner(s,Hosted(prices,route),model) for route,model in zip(("luna","mini"),MODELS)]
    for i,cid in enumerate(runners[0].cases("pretest")):
        for r in (runners if i%2==0 else reversed(runners)):
            v=s.seed("qualification",r.base)
            tr=r.task("pretest",cid,v,"pretest_task","pretest/"+cid)
            r.reflect(tr,v,"executor","w1" if i%2==0 else "w2","pretest_reflection")
    return {"tasks":len(s.rows("trace")),"review":"ground all qualification dispositions before freezing a route"}

def qualification(s):
    stats=[]
    for model in MODELS:
        traces=[r for r in s.rows("trace") if r["model"]==model and r["phase"]=="pretest_task"]
        tr={r["id"]:r for r in traces}
        subs=[p for p in s.rows("submission") if p["trace"] in tr and p["status"]=="completed"]
        reviewed=[p for p in subs if s.optional("ground",p["id"])]
        grounded=[p for p in reviewed if s.get("ground",p["id"])["pass"] and p["raw_draft"]["operation"]!="ABSTAIN"]
        valid=sum(r["status"]=="completed" for r in traces)
        exact=sum(r["result"]["passed"] for r in traces)
        critical=sum(r["result"]["critical_error"] for r in traces)
        actionable=any(p["candidate"] and not tr[p["trace"]]["result"]["passed"] for p in grounded)
        eligible=(len(traces)==10 and len(reviewed)==len(subs) and valid>=9 and exact>=7 and critical<=1
                  and len(subs)>=8 and len(grounded)>=4 and (valid-exact<2 or actionable))
        strata={}
        if tasksets.selected(s)==logic.NAME:
            for trc in traces:
                key=str(trc["difficulty"])
                cell=strata.setdefault(key,{"correct":0,"assigned":0})
                cell["assigned"]+=1
                cell["correct"]+=int(trc["result"]["passed"])
            eligible=(len(traces)==10 and len(reviewed)==len(subs) and valid>=9 and 5<=exact<=8
                      and strata.get("1",{}).get("correct")==2 and critical<=1
                      and len(subs)>=8 and len(grounded)>=4 and actionable and valid-exact>=2)
        stats.append(dict(calibration=strata,model=model,assigned=len(traces),valid=valid,exact=exact,critical=critical,
                          valid_dispositions=len(subs),grounded=len(grounded),miss_diagnosis=actionable,eligible=eligible))
    a,b=stats
    route=None
    if a["eligible"]:
        route="luna"
    if b["eligible"] and (not a["eligible"] or b["exact"]>=a["exact"]+2 or
                          (b["grounded"]>=a["grounded"]+3 and b["exact"]>=a["exact"])):
        route="mini"
    return {"models":stats,"route":route}

def freeze(prices):
    s=authorize(prices)
    report=qualification(live_store("qualification"))
    require(report["route"],"no qualified route; inspect capability gates")
    report["by"]=operator(s,"freeze "+report["route"])
    s.put("route","selected",report)
    return report

def active_runner(prices):
    s=authorize(prices)
    route=s.get("route","selected")["route"]
    return Runner(s,Hosted(prices,route),MODELS[route=="mini"]),route

def screen_all(r):
    s=r.s
    block=s.get("block","H1")
    require(len([x for x in s.rows("submission") if x["role"] in ("executor","reviewer") and
            s.get("trace",x["trace"])["phase"]=="source"])==2*len(block["scheduled"]),"H1 block incomplete")
    require(all(s.optional("ground",x["id"]) for x in s.rows("submission") if x["status"]=="completed"),"complete blind grounding first")
    candidates=[c for c in s.rows("candidate") if any(p["candidate"]==c["id"] and
                (s.optional("ground",p["id"]) or {}).get("pass") for p in s.rows("submission"))]
    seed=s.get("manifest","pilot")["blind_seed"]
    if candidates:
        from .governance import bank
        ver=s.get("version",block["version"])
        misses={r["case"] for r in s.rows("trace") if r["phase"]=="source" and r["status"]=="completed" and not r["result"]["passed"]}
        require(len(misses)>=2,"headroom gate: fewer than two interpretable misses")
        for part,key in sorted(bank(r),key=lambda x:digest([seed,"baseline",x])):
            r.task(part,key,ver,"baseline","baseline/"+ver["id"]+"/"+key)
    for c in sorted(candidates,key=lambda c:digest([seed,c["id"]])):
        assess(r,c["id"])
    return {"candidates":len(candidates)}

def recheck_next(r):
    s=r.s
    options=[]
    for receipt in s.rows("receipt"):
        if receipt["stage"]!="trial" or not receipt["effect"]["pass"]:
            continue
        cid=receipt["candidate"]
        gate=support(s,s.get("candidate",cid))
        if gate["eligible"] and not any(x["stage"]=="recheck" and x["candidate"]==cid for x in s.rows("receipt")):
            options.append((gate["first_slot"],cid))
    require(options,"no eligible candidate")
    receipt=assess(r,min(options)[1],True)
    return {"candidate":receipt["candidate"],"effect":receipt["effect"]}

# Extension points expose bounded, frozen input projections only.
def batch_window(traces, size=8):
    require(len(traces)==size and len({(t["version"],t["line"]) for t in traces})==1,"mixed or incomplete window")
    return [t["view"] for t in traces]

def summary_window(summaries,size=8):
    require(len(summaries)==size and all(x is None or len(tokenizer().encode(x))<=120 for x in summaries),"summary cap")
    return tuple(summaries)

def recall_none(packet, approved_version):
    return ()  # P0 default. P1 needs its own registered retrieval policy and corpus.
