"""Bounded live check (capped at $0.05 inside the 'live' bucket, same aggregate ledger as everything else).

Runs one real call path per prompt type on items that belong to no experimental set, measures token use per call
kind for the cost model, and checks the request shapes (structured outputs, tools, encrypted reasoning replay,
the decline-once path, the failure contribution). Billed amounts are not readable with a project key: spend is
computed from returned usage x verified rates.
"""
import json
from . import episode, evaluate, optimise, persistent, prompts, quality
from .common import RUN1_KK_CLEAN, load, r1doc
from .ledger import NANO, BudgetStop
from .model import ProviderError, parse_json
from .routing import generate

CAP = 0.05


class Recording:
    """Meter wrapper that keeps every response's token counts by call kind."""
    def __init__(self, meter):
        self.meter, self.calls = meter, []

    def call(self, req, phase, arm, extra=0):
        res = self.meter.call(req, phase, arm, extra)
        u = res["usage"]
        self.calls.append({"phase": phase, "arm": arm, "format": req["text"]["format"]["name"], "status": res["status"],
                           "input": u["input_tokens"], "output": u["output_tokens"], "reasoning": u["reasoning_tokens"],
                           "cached": u["cached_tokens"], "input_bound": res["input_bound"],
                           "max_output": req["max_output_tokens"], "seconds": res["seconds"],
                           "service_tier": res.get("service_tier"), "charged_usd": res["charged"] / NANO,
                           "estimate_usd": res["estimate"] / NANO, "item_types": [i.get("type") for i in res["items"]]})
        return res


def run(run2):
    """run2: a Run2 instance (shares its ledger). Returns the live-check record."""
    rm = Recording(run2.meter)
    bank = run2.routing["families"]
    hidA, hid1 = run2.hidden["families"]["A"], run2.hidden["families"]["rep1"]
    kk_doc = load(RUN1_KK_CLEAN)["paragraphs"]
    puzzle = run2.kkbank["live"][0]
    steps = []

    def step(name, fn):
        spent = run2.ledger.bucket_spend("live/check")
        if (spent["charged"] + spent["held"]) / NANO > CAP:
            steps.append({"step": name, "result": "skipped (live-check cap reached)"})
            return
        try:
            steps.append({"step": name, "result": "ok", **(fn() or {})})
        except (BudgetStop, ProviderError) as exc:
            steps.append({"step": name, "result": f"FAILED ({type(exc).__name__})", "detail": str(exc)[:600]})

    def kk(arm):
        def f():
            r = episode.run_agent(rm, f"live-kk-{arm}", arm, "kk", kk_doc, puzzle, "live/check/kk")
            return {"outcome": r["outcome"], "attempts": r["attempts"],
                    "contribution": (r["contribution"] or {}).get("contribution")}
        return f

    def route(arm, task, doc, table, label):
        def f():
            r = episode.run_agent(rm, f"live-{label}", arm, "route", doc, task, f"live/check/{label}", table=table)
            return {"category": task["category"], "outcome": r["outcome"], "close_reason": r["close_reason"],
                    "decisions": [{"decision": e.get("decision"), "links": e.get("links"), "inability": e.get("inability"),
                                   "certified": e.get("certified")} for e in r["events"]],
                    "summary": r["summary"], "contribution": (r["contribution"] or {}).get("contribution")}
        return f

    def plans():
        t = bank["rep1"]["sets"]["live"][0]
        out = {}
        for label, doc in (("C", hid1["clean_doc"]), ("S", hid1["flawed_doc"])):
            r = evaluate.plan_case(rm, doc, t, hid1["table"], "live/check/plan", label)
            out[label] = {"passed": r["passed"], "code": r["code"], "result": r["result"], "links": r["links"]}
        return {"category": t["category"], "plans": out}

    def judge():
        doc = hid1["flawed_doc"]
        e1 = hid1["flaws"]["E1"]
        n = next(i for i, p in enumerate(doc, 1) if p["text"].startswith(f"Gate {e1['gate']}:"))
        fixed = dict(hid1["table"]["gates"][e1["gate"]])
        a = {"operation": "MODIFY", "targets": [n], "after": None, "text": generate.rules.describe_gate(e1["gate"], fixed)}
        b = {"operation": "MODIFY", "targets": [n], "after": None,
             "text": f"Gate {e1['gate']}: " + "; ".join(generate.rules.clause(s, fixed[s]) for s in "ABC") + " (corrected from observation)."}
        res = rm.call(prompts.judge_request(r1doc.describe(doc, a), r1doc.describe(doc, b)), "live/check/judge", "judge")
        return {"verdict": (parse_json(res["text"]) or {}).get("verdict"), "expected": "same"}

    def quality_judge():
        doc = hid1["flawed_doc"]
        c = {"operation": "SHORTEN", "targets": [13], "after": None,
             "text": "Checking. Before submitting, trace the route link by link."}
        item = {"key": "live", "kind": "route", "doc": doc, "contribution": c, "truth": quality.truth_text("route", hid1["table"]),
                "table": hid1["table"]}
        r = quality.judge_one(rm, "live/check/quality", item)
        return {"category": r["category"], "note": r["note"]}

    def optimiser():
        r = optimise.optimise(rm, hid1["flawed_doc"], "live/check/optimiser", "R1")
        return {"valid": r["valid"], "tokens": r["tokens"], "paragraphs": len(r["doc"]), "summary": r["summary"]}

    def p_path():
        rt = persistent.Runtime(rm)
        state = {**persistent.initial(r1doc.plain(hid1["flawed_doc"])), "task": bank["rep1"]["sets"]["live"][0],
                 "table": hid1["table"], "phase": "live/check/P", "tools": True, "rt": rt, "thread": "live"}
        out = persistent.FORK.invoke(state, {"recursion_limit": 64})
        fork = persistent.run_fork({k: out[k] for k in persistent.MEM}, bank["rep1"]["sets"]["live"][1], hid1["table"],
                                   rt, "live/check/P-fork")
        return {"task_outcome": out["outcome"], "calls": [c["call"] for c in out["records"]],
                "tool_events": [e for e in out["log"] if e.get("event") == "tool"],
                "fork_outcome": fork["outcome"], "fork_calls": [c["call"] for c in fork["calls"]]}

    a_live = bank["A"]["sets"]["live"]
    step("K&K M (10 speakers, full lifecycle)", kk("M"))
    step("routing M, impossible with shortcut (decline-once path, failure contribution)",
         route("M", a_live[1], hidA["clean_doc"], hidA["table"], "M-impossible"))
    step("routing O, recovery task (hidden closed link)", route("O", a_live[0], hidA["clean_doc"], hidA["table"], "O-recovery"))
    step("neutral one-shot plans, clean and flawed guide", plans)
    step("agreement judge", judge)
    step("quality judge", quality_judge)
    step("K&K X", kk("X"))
    step("K&K O", kk("O"))
    step("persistent agent: task, reflection with tools, frozen fork", p_path)
    step("optimiser R1", optimiser)
    return {"steps": steps, "calls": rm.calls}


def observed_by_kind(calls):
    """{cost-model call kind: [(input, output)]} from recorded calls."""
    fmt = {"answer": "kk_answer_10", "decision": "route_decision", "contribution": None, "route_plan": "plan",
           "judgement": "judge", "quality": "quality", "optimised_guide": "optimiser_r1", "done": "p_reflection"}
    out = {}
    for c in calls:
        kind = fmt.get(c["format"])
        if c["format"] == "contribution":
            kind = "kk_contribution" if "/kk" in c["phase"] else "route_contribution"
        if c["format"] == "decision" and c["arm"] == "P":
            kind = "p_decision"
        if kind and c["input"] is not None:
            out.setdefault(kind, []).append((c["input"], c["output"]))
    return out


def markdown(record, prices, count_info):
    lines = ["# Live check", "", f"Prices: {json.dumps(prices.get('rates'))} (verified {prices.get('verified_on')}, "
             f"{prices.get('source')}).", "", f"Count endpoint: {json.dumps(count_info)}", "", "## Steps", "",
             "| step | result | details |", "|---|---|---|"]
    for s in record["steps"]:
        detail = {k: v for k, v in s.items() if k not in ("step", "result")}
        lines.append(f"| {s['step']} | {s['result']} | `{json.dumps(detail)[:700]}` |")
    lines += ["", "## Calls", "", "| phase | format | status | input (bound) | output | reasoning | cached | max output | s | $ est | $ conservative |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for c in record["calls"]:
        lines.append(f"| {c['phase']} | {c['format']} | {c['status']} | {c['input']} ({c['input_bound']}) | {c['output']} | "
                     f"{c['reasoning']} | {c['cached']} | {c['max_output']} | {c['seconds']} | {c['estimate_usd']:.5f} | "
                     f"{c['charged_usd']:.5f} |")
    total = sum(c["charged_usd"] for c in record["calls"])
    est = sum(c["estimate_usd"] for c in record["calls"])
    lines += ["", f"Spent: estimate ${est:.4f}, conservative ${total:.4f}.", ""]
    return "\n".join(lines)
