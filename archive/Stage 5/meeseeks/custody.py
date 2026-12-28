"""Separate custodian process and database. Emit only aggregate terminal scores."""
from pathlib import Path
from .budget import MODELS
from .core import BASE, ROOT, canonical, digest, read, require, verifier
from .runner import Runner
from . import logic, logic_ops, tasksets
from .review import export, import_review

def bank(vault,kind):
    names={"cases":"inputs.jsonl","refs":"reference.jsonl","meta":"lineage.jsonl"}
    path=Path(vault)/names[kind]
    import hashlib
    from .core import S4
    expected=read(S4/"datasets/integrity.json")["sha256"]["sequestered/"+names[kind]]
    require(hashlib.sha256(path.read_bytes()).hexdigest()==expected,"custodian bank checksum")
    return verifier.rows_by_id(path)

def execute(runner,records,refs,metadata,snapshots):
    if runner.dataset==logic.NAME and runner.s.mode=="live":
        from .budget import LIVE_ROOT
        require(runner.s.path.resolve()==(LIVE_ROOT/"custody.sqlite").resolve(),"private terminal compartment required")
    require(len(snapshots) in (1,2) and len(records)==12 and records.keys()==refs.keys()==metadata.keys(),"invalid terminal bank")
    runner._banks={"holdout":records}
    runner._labels={"holdout":refs}
    runner.meta=metadata
    counts={v["line"]:0 for v in snapshots}
    paired={}
    for i,cid in enumerate(sorted(records,key=digest)):
        outcomes={}
        for v in (snapshots if i%2==0 else reversed(snapshots)):
            tr=runner.task("holdout",cid,v,"holdout","terminal/"+v["id"]+"/"+cid)
            passed=tr["result"]["passed"]
            counts[v["line"]]+=int(passed)
            outcomes[v["line"]]=int(passed)
        cell=" ".join(f"{k}={outcomes[k]}" for k in sorted(outcomes))
        paired[cell]=paired.get(cell,0)+1
    return {"assigned_per_line":12,"exact":counts,"matched":paired,"mode":runner.s.mode,
            "snapshots":{v["line"]:v["digest"] for v in snapshots}}

def run_terminal(prices,vault):
    from .pilot import active_runner, live_store
    from .governance import operator
    r,_=active_runner(prices)
    s=r.s
    freeze=s.get("terminal","frozen")
    snapshots=[s.get("version",v) for v in freeze["versions"]]
    require(all(s.head(v["line"])["id"]==v["id"] for v in snapshots),"terminal freeze stale")
    custody=live_store("custody")
    if custody.optional("report","terminal"):
        return custody.get("report","terminal")
    operator(custody,"run frozen holdout")
    if r.dataset==logic.NAME:
        commitment=s.get("dataset","registered")["holdout_commitment"]
        banks=logic_ops.terminal_banks(vault,commitment)
        tasksets.register(custody,logic.NAME,commitment)
    else:
        banks=(bank(vault,"cases"),bank(vault,"refs"),bank(vault,"meta"))
    rr=Runner(custody,r.adapter,r.model,r.effort)
    result=execute(rr,*banks,snapshots)
    return custody.put("report","terminal",result)
