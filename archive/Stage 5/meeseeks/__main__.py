"""Command line entry point. Run python -m meeseeks --help."""
import argparse
from decimal import Decimal
import json
import os
from pathlib import Path
import sqlite3
import sys
import time
from . import custody, dashboard, demo, governance as gov, pilot, review
from .budget import BILLION, LIVE_ROOT, Ledger
from .core import BASE, ROOT, Store, check_frozen, data, digest, read, require, uid
from .reports import gates,h1
from . import logic, logic_ops, tasksets

def parser():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",type=Path,default=ROOT/".runtime/demo.sqlite",help="offline state file")
    p.add_argument("--live",action="store_true",help="use the fixed commissioned pilot ledger and state")
    p.add_argument("--qualification",action="store_true",help="use the isolated pretest review queue")
    p.add_argument("--prices",type=Path,default=Path("prices.local.json"))
    sp=p.add_subparsers(dest="cmd",required=True)
    specs={
      "logic-export":[("directory",Path)],"logic-check":[],"logic-demo":[],"logic-vault":[("directory",Path)],"check":[],"demo":[],"dashboard":[("port",int)],"report":[],"queue":[],"review-session":[],"ground":[("id",str),("scores",str),("reason",str)],
      "match":[("left",str),("right",str),("relation",str),("reason",str)],"matches":[],"admissions":[("threshold",int)],
      "packet":[("candidate",str)],"decide":[("candidate",str),("decision",str),("reason",str)],
      "restore":[("line",str),("current",str),("target",str),("reason",str)],"history":[],
      "review-export":[("partition",str),("directory",Path)],"review-import":[("partition",str),("file",Path)],
      "label-queue":[],"adjudicate":[("review",str),("case",str),("ruling",str),("reason",str)],
      "minutes":[("value",float),("activity",str)],"commission":[],"pretest":[],"qualification-report":[],
      "freeze-route":[],"run-h1":[],"screen":[],"recheck":[],"inherit":[],"freeze-terminal":[],"unblind":[],
      "holdout":[("vault",Path)],"custody-export":[("vault",Path),("directory",Path)],
      "custody-queue":[("vault",Path)],"custody-adjudicate":[("vault",Path),("review",str),("case",str),("ruling",str),("reason",str)],
      "custody-import":[("vault",Path),("file",Path)],"budget":[],"reconcile":[("attempt",int),("usd",Decimal),("reason",str)]}
    for name,fields in specs.items():
        cmd=sp.add_parser(name)
        for key,t in fields:
            if key=="port":
                cmd.add_argument("--port",type=t,default=8765)
            else:
                cmd.add_argument(key,type=t)
        if name=="logic-export":
            cmd.add_argument("--seed",help="alternative development draw for offline practice")
        if name=="commission":
            cmd.add_argument("--dataset",choices=["supplier","logic"],default="supplier")
            cmd.add_argument("--commitment",help="custodian SHA-256 receipt for the logic bank")
        if name in ("review-import","custody-import"):
            cmd.add_argument("--kind",choices=["AI-assisted","independent human"],default="AI-assisted")
        if name=="decide":
            cmd.add_argument("--binding",help="bind to the inspected release packet; identical retries reuse the decision")
        if name=="reconcile":
            cmd.add_argument("--retry",action="store_true",help="permit one documented transport retry")
    return p

def dispatch(a):
    c=a.cmd
    if c.startswith("logic-"):
        require(not a.live and not a.qualification,"offline commands only")
        if c=="logic-check":
            return logic_ops.check()
        if c=="logic-export":
            return logic_ops.export_public(a.directory,a.seed)
        if c=="logic-vault":
            return logic_ops.create_vault(a.directory)
        from .logic_demo import run_demo
        return run_demo(a.db if a.db != ROOT/".runtime/demo.sqlite" else ROOT/".runtime/logic-demo.sqlite")
    if c=="check":
        return check_frozen()
    if c=="demo":
        require(not a.live,"demo uses scripted state only")
        return demo.run_demo(a.db)
    if c=="review-export":
        return review.export(a.partition,a.directory)
    if c=="custody-export":
        return review.export("holdout",a.directory,custody.bank(a.vault,"cases"))
    if c=="dashboard":
        require(not a.qualification,"pretest dashboard is isolated; use the blind qualification queue")
        dashboard.serve(LIVE_ROOT/"pilot.sqlite" if a.live else a.db,a.port)
        return
    stage6={"commission","pretest","freeze-route","run-h1","screen","recheck","inherit","freeze-terminal","holdout","reconcile","unblind"}
    require(c not in stage6 or a.live,"Stage 6 requires an explicit live operation")
    prices=read(a.prices) if c in {"commission","pretest","freeze-route","run-h1","screen","recheck","inherit","holdout"} else None
    s=pilot.live_store("qualification" if a.qualification else "pilot") if a.live else Store(a.db)
    if c in ("review-import","label-queue","adjudicate"):
        s=Store(ROOT/".runtime/dataset-review.sqlite","label-review")
    if c in ("custody-queue","custody-adjudicate"):
        s=Store(a.vault/"custodian-review.sqlite","custody-review")
        c=c.removeprefix("custody-")
        if c=="queue":
            c="label-queue"
    if c=="commission":
        require(not a.qualification,"use pilot compartment")
        return pilot.commission(s,prices,a.dataset,a.commitment)
    if c=="pretest":
        return pilot.pretest(prices)
    if c=="qualification-report":
        return pilot.qualification(pilot.live_store("qualification") if a.live else s)
    if c=="freeze-route":
        return pilot.freeze(prices)
    if c in ("run-h1","screen","recheck","inherit"):
        r,route=pilot.active_runner(prices)
        require(not r.s.optional("terminal","frozen"),"terminal systems frozen")
        if c=="run-h1":
            return {"assigned_pairs":r.pilot(route)}
        if c=="screen":
            return pilot.screen_all(r)
        if c=="recheck":
            return pilot.recheck_next(r)
        return r.inheritance()
    if c=="holdout":
        return custody.run_terminal(prices,a.vault)
    if c=="freeze-terminal":
        s.get("route","selected")
        block=s.get("block","H1")
        jobs=[p for p in s.rows("submission") if p["role"] in ("executor","reviewer") and s.get("trace",p["trace"])["phase"]=="source"]
        require(len(jobs)==2*len(block["scheduled"]) and not gov.blind_queue(s),"complete source assignments and blind review")
        misses={t["case"] for t in s.rows("trace") if t["phase"]=="source" and t["status"]=="completed" and not t["result"]["passed"]}
        if len(misses)>=2:
            qualified={p["candidate"] for p in s.rows("submission") if p["candidate"] and (s.optional("ground",p["id"]) or {}).get("pass")}
            require(qualified<={r["candidate"] for r in s.rows("receipt") if r["stage"]=="trial"},"unfinished candidate screens")
        if s.head("M")["event"]=="publish":
            require(len([t for t in s.rows("trace") if t["phase"]=="inheritance"])==8,"complete paired inheritance first")
        static=s.seed("S0",tasksets.base(tasksets.selected(s)))
        m=s.head("M")
        versions=[static["id"]]+([m["id"]] if m and m["event"]=="publish" else [])
        return s.put("terminal","frozen",{"versions":versions,"by":gov.operator(s,"freeze terminal "+digest(versions))})
    if c=="unblind":
        s.get("terminal","frozen")
        require(not gov.blind_queue(s),"pending blind review")
        return s.put("unblind","analysis",{"by":gov.operator(s,"unlock final analysis")})
    if c=="budget":
        if not a.live:
            return {"mode":"scripted","billed":0,"held":0}
        ledger=Ledger(LIVE_ROOT/"budget.sqlite")
        return {**ledger.totals(),"unit":"nano-USD","unresolved":ledger.unresolved()}
    if c=="reconcile":
        gov.operator(s,"reconcile "+str(a.attempt)+" "+str(a.usd))
        require(a.usd.is_finite() and a.usd*BILLION==(a.usd*BILLION).to_integral_value(),"invalid amount")
        return Ledger(LIVE_ROOT/"budget.sqlite").reconcile(a.attempt,int(a.usd*BILLION),a.reason,a.retry)
    if c=="review-import":
        return review.import_review(s,a.partition,a.file,a.kind)
    if c=="custody-import":
        vault_store=Store(a.vault/"custodian-review.sqlite","custody-review")
        return review.import_review(vault_store,"holdout",a.file,a.kind,custody.bank(a.vault,"cases"),custody.bank(a.vault,"refs"))
    if c=="label-queue":
        return [{"review":r["id"],**x} for r in s.rows("label_review") for x in r["results"] if x["reasons"] and
                not s.optional("adjudication",digest([r["id"],x["case"]]))]
    if c=="adjudicate":
        return review.adjudicate(s,a.review,a.case,a.ruling,a.reason)
    if c=="minutes":
        require(0<a.value<720 and a.activity.strip(),"record actual attended minutes")
        return s.put("time",uid(),{"activity":a.activity,"seconds":60*a.value})
    if c=="queue":
        return gov.blind_queue(s)
    if c=="review-session":
        require(sys.stdin.isatty(),"local interactive review required")
        saved=0
        for item in gov.blind_queue(s):
            start=time.monotonic()
            print(json.dumps(item,indent=2,ensure_ascii=False))
            answer=input("Evidence, diagnosis, scope, testability (four digits 0–2 each; q saves and exits): ").strip()
            if answer.lower()=="q":
                break
            require(len(answer)==4 and all(x in "012" for x in answer),"expected four rubric scores")
            reason=input("Brief reason, uncertainty or suspected recognition: ").strip()
            require(reason,"reason required")
            s.put("time",uid(),{"activity":"blind reading and scoring","seconds":time.monotonic()-start})
            gov.grounding(s,item["id"],[int(x) for x in answer],reason)
            saved+=1
        return {"grounded_this_session":saved,"remaining":len(gov.blind_queue(s))}
    if c=="ground":
        return gov.grounding(s,a.id,[int(x) for x in a.scores.split(",")],a.reason)
    if c=="matches":
        candidates=s.rows("candidate")
        return [{"left":x["id"],"right":y["id"],"left_diff":gov.change_diff(s,x),"right_diff":gov.change_diff(s,y)}
                for i,x in enumerate(candidates) for y in candidates[i+1:] if x["base"]==y["base"] and
                not s.optional("match",digest(sorted([x["id"],y["id"]]))) and gov.possible_match(x,y)]
    if c=="match":
        require(not s.optional("terminal","frozen"),"matching frozen")
        return gov.relate(s,a.left,a.right,a.relation,a.reason)
    if c=="packet":
        packet=gov.release_packet(s,a.candidate)
        return {"binding":digest(packet),"candidate":a.candidate,"diff":gov.change_diff(s,s.get("candidate",a.candidate)),
                "independent_groups":len(packet["admission"]["groups"]),"receipts":[{"stage":r["stage"],**r["effect"]}
                for r in s.rows("receipt") if r["candidate"]==a.candidate]}
    if c=="decide":
        require(not s.optional("terminal","frozen"),"terminal systems frozen")
        prior=next((d for d in s.rows("decision") if a.binding and d["binding"]==a.binding and d["reason"]==a.reason
                    and d["decision"]==a.decision and d["candidate"]==a.candidate),None)
        if prior:
            return prior
        if a.decision=="approve":
            print(json.dumps(dispatch(argparse.Namespace(**{**vars(a),"cmd":"packet"})),indent=2))
        return gov.decide(s,a.candidate,a.decision,a.reason,a.binding)
    if c=="restore":
        require(not s.optional("terminal","frozen"),"terminal systems frozen")
        return gov.restore(s,a.line,a.current,a.target,a.reason)
    if c=="admissions":
        return gates(s,a.threshold)
    require(s.mode=="scripted" or s.optional("unblind","analysis"),"analysis sealed until unblinding")
    if c=="history":
        return s.rows("version")
    return {"mode":s.mode,"h1":h1(s),"admissions":gates(s),"decisions":len(s.rows("decision"))}

def main():
    a=parser().parse_args()
    try:
        result=dispatch(a)
        if result is not None:
            print(json.dumps(result,ensure_ascii=False,indent=2,default=str))
    except (ValueError,KeyError,sqlite3.Error,OSError,RuntimeError) as exc:
        print(f"Blocked: {exc}",file=sys.stderr)
        raise SystemExit(2)

if __name__=="__main__":
    main()
