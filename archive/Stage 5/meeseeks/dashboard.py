"""Read-only, loopback-only local experiment dashboard, served by the Python standard library."""
from collections import Counter
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import sqlite3
from urllib.parse import parse_qs, urlencode, urlsplit
from .core import Store, canonical, require
from .budget import BILLION, LIVE_ROOT
from .governance import blind_queue, change_diff, support
from .reports import gates,h1,repair_metrics,difficulty_rows
from . import logic, tasksets

VIEWS={"overview":"Overview","runs":"Agent executions","candidates":"Candidate review","versions":"Definitions",
       "compare":"Comparisons","repair":"Instruction repair","cost":"Cost and resources","difficulty":"Difficulty and transfer"}
def e(x):
    return escape(str(x),quote=True)
def code(x):
    return "<pre>"+e(json.dumps(x,indent=2,ensure_ascii=False) if not isinstance(x,str) else x)+"</pre>"
def table(rows):
    if not rows:
        return "<p class='empty'>No observations recorded.</p>"
    keys=list(rows[0])
    return "<div class='scroll'><table><thead><tr>"+"".join("<th>"+e(k)+"</th>" for k in keys)+"</tr></thead><tbody>"+"".join(
        "<tr>"+"".join("<td>"+e(row.get(k) if row.get(k) is not None else "—")+"</td>" for k in keys)+"</tr>" for row in rows)+"</tbody></table></div>"
def cards(items):
    return "<div class='cards'>"+"".join("<div><small>"+e(k)+"</small><strong>"+e(v)+"</strong></div>" for k,v in items)+"</div>"
def section(title,body):
    return "<section><h2>"+e(title)+"</h2>"+body+"</section>"

def open_readonly(path):
    s=Store.__new__(Store)
    s.path=Path(path)
    s.db=sqlite3.connect(s.path.resolve().as_uri()+"?mode=ro",uri=True)
    s.db.execute("PRAGMA query_only=ON")
    s.mode=s.get("manifest","pilot")["mode"]
    require(s.mode=="scripted" or (s.mode=="live" and s.path.resolve()==(LIVE_ROOT/"pilot.sqlite").resolve()),
            "only main pilot and scripted demo states can be displayed")
    return s

def cost_rows(s):
    if s.mode!="live" or not (LIVE_ROOT/"budget.sqlite").exists():
        return []
    db=sqlite3.connect((LIVE_ROOT/"budget.sqlite").resolve().as_uri()+"?mode=ro",uri=True)
    db.row_factory=sqlite3.Row
    try:
        return [dict(r) for r in db.execute("SELECT id,slot,phase,bound,charged,billed,status,usage FROM attempts")]
    finally:
        db.close()

def render(s,view,query=None):
    query=query or {}
    view=view if view in VIEWS else "overview"
    masked=s.mode=="live" and not s.optional("unblind","analysis")
    traces=[t for t in s.rows("trace") if t["part"] not in ("holdout","pretest")]
    public=[t for t in traces if t["phase"] in ("source","combined","inheritance","restore_check","repair_source","repair_followup","shift")]
    primary=[t for t in public if t["line"] in ("M","S0")]
    attempts=s.rows("attempt")
    subs=s.rows("submission")
    decisions=s.rows("decision")
    versions=s.rows("version")
    candidates=s.rows("candidate")
    receipts=s.rows("receipt")
    costs=cost_rows(s)
    billed=sum(a["billed"] or 0 for a in costs)/BILLION
    estimated=sum(a["charged"] or 0 for a in costs if a["billed"] is None)/BILLION
    held=sum(a["bound"] for a in costs if a["charged"] is None and a["billed"] is None)/BILLION
    mode="Offline · scripted fixtures" if s.mode=="scripted" else "Live · provider observations"
    body=""
    if view=="overview":
        exact=sum(t["result"]["passed"] for t in primary)
        n=len(primary)
        head=s.head("M")
        body=cards([("Primary exact tasks",f"{exact} / {n}"),("Technical failures",sum(t["status"]!="completed" for t in primary)),
             ("Contributions",len(subs)),("Unresolved candidates",len({c["id"] for c in candidates}-{d["candidate"] for d in decisions if d["decision"] in ("reject","approve")})),
             ("Approved / rejected",f"{sum(d['decision']=='approve' for d in decisions)} / {sum(d['decision']=='reject' for d in decisions)}"),
             ("Billed USD",f"{billed:.4f}"),("Budget available",f"${5-billed-estimated-held:.4f}")])
        body+=section("Current experiment",table([{"configuration":"H1 shared trace + single call","agent type":logic.FAMILY if tasksets.selected(s)==logic.NAME else "Supplier PO status",
                 "model":", ".join(sorted({t["model"] for t in primary})) or "Awaiting execution",
                 "active M generation":head["generation"] if head else None,"primary exact rate":f"{exact/n:.1%}" if n else None}]))
        body+=section("Execution history",table([{"phase":k,"completed":sum(t["status"]=="completed" for t in public if t["phase"]==k),
               "technical failures":sum(t["status"]!="completed" for t in public if t["phase"]==k)} for k in sorted({t["phase"] for t in public})]))
    elif view=="candidates" and masked:
        body=section("Blind grounding queue","".join("<details><summary>"+e(x["id"][:12]+" · "+x["operation"])+"</summary>"+code(x)+"</details>" for x in blind_queue(s)) or "<p>Queue empty.</p>")
        body+="<p>Record each rubric in the local CLI. Use the blind release packet for a qualifying change.</p>"
    elif masked and view in ("runs","versions","compare","repair","difficulty"):
        body="<p>Sealed during active review. The operator can open analysis after decisions are locked.</p>"
    elif view=="difficulty":
        if s.mode=="scripted":
            body="<p>Scripted outcomes exercise the instrument. Empirical model difficulty awaits genuine qualification.</p>"
        else:
            calibration=(s.optional("route","selected") or {}).get("models",[])
            body=section("Observed qualification results",table([
                {"model":m["model"],"intended level":level,**cell}
                for m in calibration for level,cell in m.get("calibration",{}).items()]))
        body+=section("Observed outcomes by level and generation",table(difficulty_rows(s)))
        if s.mode=="scripted" and s.rows("probe"):
            body+=section("Controlled response fixtures",table([
                {k:x[k] for k in ("fixture","perturbed","passed","operation")} for x in s.rows("probe")]))
        body+="<p>Fresh inheritance rows pair the static and approved versions on the same cases. A single release cannot establish a plateau.</p>"
    elif view=="runs":
        form="<form method='get'><input type='hidden' name='v' value='runs'>"
        pairs=[("line","Configuration"),("generation","Generation"),("family","Task family"),("outcome","Outcome")]
        for key,label in pairs:
            values=sorted({str(t[key]) if key!="outcome" else ("pass" if t["result"]["passed"] else "miss") for t in public})
            sel=query.get(key,"")
            form+="<label>"+e(label)+" <select name='"+key+"'><option value=''>All</option>"+"".join("<option "+("selected" if x==sel else "")+">"+e(x)+"</option>" for x in values)+"</select></label>"
        body=form+"<button>Filter</button></form>"
        for t in public:
            attrs=dict(t,outcome="pass" if t["result"]["passed"] else "miss")
            if any(query.get(k) and query[k]!=str(attrs[k]) for k,_ in pairs):
                continue
            a=s.get("attempt",t["attempt"])
            assoc=[{"role":p["role"],"status":p["status"],"operation":(p["raw_draft"] or {}).get("operation") if isinstance(p["raw_draft"],dict) else None,
                    "draft":p["raw_draft"],"attempt":p["attempt"],"tokens":s.get("attempt",p["attempt"])["usage"],
                    "elapsed_seconds":s.get("attempt",p["attempt"])["elapsed"]} for p in subs if p["trace"]==t["id"]]
            cost=next((x for x in costs if x["id"]==a.get("billing_id")),None)
            body+="<details><summary>"+e(f"{t['line']} · G{t['generation']} · {t['case']} · {t['phase']} · {attrs['outcome']}")+"</summary>"+code({
                  "run":t["id"],"version":t["version"],"input":t["view"]["packet"],"output":a["raw"],"result":t["result"],
                  "cutoff":t["cutoff"],"feedback":t["view"]["feedback"],"contributions":assoc,"provider_usage":a["usage"],
                  "cost_nano_usd":cost and {k:cost[k] for k in ("billed","charged","bound")},"elapsed_seconds":a["elapsed"]})+"</details>"
    elif view=="candidates":
        for c in candidates:
            gate=support(s,c)
            body+=section(c["patch"]["operation"]+" · "+c["patch"]["rule_id"],code(change_diff(s,c))+table([{"stage":r["stage"],**r["effect"]} for r in receipts if r["candidate"]==c["id"]])+
                code({"patch_id":c["id"],"gate":gate,"decisions":[(d["decision"],d["reason"],d["by"]) for d in decisions if d["candidate"]==c["id"]]}))
    elif view=="versions":
        for v in versions:
            parent=s.get("version",v["parent"]) if v["parent"] else None
            before={r["id"]:r for r in parent["rules"]} if parent else {}
            after={r["id"]:r for r in v["rules"]}
            edits={"added":sorted(after.keys()-before.keys()),"removed":sorted(before.keys()-after.keys()),
                   "modified":sorted(k for k in before.keys() & after.keys() if before[k]!=after[k])}
            body+="<details><summary>"+e(f"{v['line']} · G{v['generation']} · {v['event']} · {len(v['rules'])} rules")+"</summary>"+code({
              "version":v["id"],"digest":v["digest"],"parent":v["parent"],"changes":edits,"rules":v["rules"],"instruction_characters":sum(len(r["instruction"]) for r in v["rules"]),
              "rendered_rule_bytes_on_tasks":sorted({t["rule_bytes"] for t in traces if t["version"]==v["id"]}),
              "loaded_token_counts":sorted({t["rule_tokens"] for t in traces if t["version"]==v["id"] and t.get("rule_tokens") is not None}),
              "validations":sum(1 for p in subs if p["status"]=="completed" and p["raw_draft"]["operation"]=="VALIDATE" and s.get("trace",p["trace"])["version"]==v["id"])})+"</details>"
    elif view=="compare":
        body=section("H1 · useful dispositions per assigned pair",table(h1(s)))+section("Frozen executor stream · direct and two-group admission",table(gates(s)))
        groups=Counter((t["phase"],t["line"],t["generation"]) for t in primary)
        body+=section("Task outcomes",table([{"phase":p,"line":l,"generation":g,"exact":sum(t["result"]["passed"] for t in primary if
             (t["phase"],t["line"],t["generation"])==(p,l,g)),"assigned":n} for (p,l,g),n in groups.items()]))
        joint={t["case"]:t for t in primary if t["phase"]=="combined"}
        src={t["case"]:t for t in primary if t["phase"]=="source"}
        both=joint.keys()&src.keys()
        body+=section("Matched single-call assignments",table([{"paired cases":len(both),"joint exact":sum(joint[k]["result"]["passed"] for k in both),
               "pure task exact":sum(src[k]["result"]["passed"] for k in both)}]))
    elif view=="repair":
        rows=[t for t in public if t["line"].startswith("repair")]
        body=section("Matched recovery observations",table([{"stage":p,"condition":l,"exact":sum(t["result"]["passed"] for t in rows if (t["phase"],t["line"])==(p,l)),
             "assigned":n} for (p,l),n in Counter((t["phase"],t["line"]) for t in rows).items()]))
        body+=section("Attribution and follow-up",table([{"measure":k,"value":v} for k,v in repair_metrics(s).items()]))
        for c in candidates:
            if c["line"]=="repair-C":
                body+=section("Evaluated repair",code(change_diff(s,c))+table([{"stage":r["stage"],**r["effect"]} for r in receipts if r["candidate"]==c["id"]]))
    elif view=="cost":
        minutes=sum(x["seconds"] for x in s.rows("time"))/60
        success=sum(d["decision"]=="approve" for d in decisions)
        useful=sum(r["effect"]["pass"] for r in receipts if r["stage"]=="trial")
        body=cards([("Billed USD",f"{billed:.6f}"),("Usage-priced upper estimate",f"${estimated:.6f}"),("Reserved",f"${held:.6f}"),
             ("Available",f"${5-billed-estimated-held:.6f}"),("Operator minutes",f"{minutes:.1f}"),
             ("Retries",len(costs)-len({a["slot"] for a in costs}))])
        unresolved=[a for a in costs if a["status"] in ("unknown","reserved","overrun")]
        if unresolved:
            body+=section("Budget blocked",table([{"attempt":a["id"],"reason":a["status"]} for a in unresolved]))
        body+=section("Usage by phase",table([{"phase":p,"calls":n,"provider input tokens":sum(a["usage"].get("input_tokens",0) for a in attempts if a["phase"]==p),
             "provider output tokens":sum(a["usage"].get("output_tokens",0) for a in attempts if a["phase"]==p),
             "transport seconds":round(sum(a["elapsed"] for a in attempts if a["phase"]==p),3)} for p,n in Counter(a["phase"] for a in attempts).items()]))
        body+=section("Cost efficiency",table([{"scope":"all calls in aggregate pilot ledger","useful tested patches":useful,"successful changes":success,
              "billed USD / useful patch":billed/useful if useful and not estimated and not held else None,
              "billed USD / change":billed/success if success and not estimated and not held else None}]))
    nav="".join("<a "+("aria-current='page' " if v==view else "")+"href='?v="+v+"'>"+label+"</a>" for v,label in VIEWS.items())
    css=(Path(__file__).with_name("dashboard.css")).read_text()
    return "<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width'><title>Meeseeks · "+VIEWS[view]+"</title><style>"+css+"</style><header><b>Meeseeks</b><span>Experiment console</span><i>"+e(mode)+"</i></header><nav>"+nav+"</nav><main><h1>"+VIEWS[view]+"</h1>"+(body or "<p>No observations recorded.</p>")+"</main></html>"

def serve(path,port):
    with open_readonly(path).db as db:
        db.execute("SELECT 1")
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            route=urlsplit(self.path)
            if route.path!="/":
                self.send_error(404)
                return
            q={k:v[0] for k,v in parse_qs(route.query).items()}
            s=open_readonly(path)
            try:
                content=render(s,q.get("v","overview"),q).encode()
            finally:
                s.db.close()
            self.send_response(200)
            self.send_header("Content-Type","text/html; charset=utf-8")
            self.send_header("Content-Length",str(len(content)))
            self.send_header("Cache-Control","no-store")
            self.send_header("Content-Security-Policy","default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(content)
    with ThreadingHTTPServer(("127.0.0.1",port),Handler) as server:
        print(f"Dashboard at http://127.0.0.1:{server.server_port}/",flush=True)
        server.serve_forever()
