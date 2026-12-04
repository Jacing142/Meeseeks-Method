"""Live format check (cap $0.05, same ledger as the full run, so it counts toward the $5).

Runs the real lifecycle, checker, contribution step, judge and P memory-tool paths on extra puzzles that are in
no run set, then projects full-run cost from observed usage. Billed amounts are not readable with a project key:
spend is computed from returned usage x verified rates.
"""
import json
from math import ceil
from pathlib import Path
from . import persistent, prompts, puzzles
from .agreement import judge
from .checker import VERIFIED, check
from .common import BATCH, DOC_TOKEN_CAP, MAX_OUTPUT, ROOT, digest, load, s5logic, save, tokens
from .document import plain, render, start_doc
from .ledger import NANO, Blocked, BudgetStop, Ledger
from .lifecycle import run_agent
from .model import Live, Meter, ProviderError, byte_bound, parse_json

CAP = 0.05


def extra_puzzles():
    reserved = {f for rows in puzzles.bank()["sets"].values() for p in rows for f in s5logic.fingerprints(p["packet"])}
    out = {}
    for size, cls in ((6, "U"), (20, "M"), (4, "I")):
        seed = digest(["live-check", size, cls])
        packet, count, _, _ = puzzles.generate_one(seed, size, cls, reserved)
        out[size] = {"id": f"live-{size}", "set": "live_check", "speakers": size, "class": puzzles.label(count),
                     "index": -1, "packet": packet}
    return out


class Recording:
    """Meter wrapper that keeps every response for the report."""
    def __init__(self, meter):
        self.meter, self.calls = meter, []

    def call(self, req, phase, arm, extra=0):
        res = self.meter.call(req, phase, arm, extra)
        u = res["usage"]
        self.calls.append({"phase": phase, "arm": arm, "status": res["status"], "model": res.get("model"),
                           "input": u["input_tokens"], "output": u["output_tokens"], "reasoning": u["reasoning_tokens"],
                           "visible_output": (u["output_tokens"] or 0) - (u["reasoning_tokens"] or 0),
                           "cached": u["cached_tokens"], "input_bound": res["input_bound"],
                           "bound_ok": (u["input_tokens"] or 0) <= res["input_bound"] and (u["output_tokens"] or 0) <= MAX_OUTPUT,
                           "seconds": res["seconds"], "charged_usd": res["charged"] / NANO, "estimate_usd": res["estimate"] / NANO,
                           "item_types": [i.get("type") for i in res["items"]]})
        return res


def _attempts(r):
    return [{"attempt": a["attempt"], "status": (a["answer"] or {}).get("status"), "passed": a["passed"], "code": a["code"],
             "confidence": (a["answer"] or {}).get("confidence"), "proof": (a["answer"] or {}).get("proof"),
             "response_status": a["response_status"], "output_tokens": a["usage"]["output_tokens"],
             "input_tokens": a["usage"]["input_tokens"],
             "reasoning_tokens": a["usage"]["reasoning_tokens"]} for a in r["attempts"]]


def run(args):
    workdir = Path(args.dir)
    client = Live(count_endpoint=not args.no_count)
    ledger = Ledger(workdir / "ledger.sqlite", load(args.prices), CAP, live=True)
    rm = Recording(Meter(client, ledger))
    doc = start_doc()
    pz = extra_puzzles()
    steps, state = [], {"natural_rejection": False}

    def step(name, fn):
        try:
            steps.append({"step": name, "result": "ok", **(fn() or {})})
        except BudgetStop as exc:
            steps.append({"step": name, "result": "skipped (cap)", "detail": str(exc)[:300]})
        except ProviderError as exc:
            steps.append({"step": name, "result": "FAILED (provider error)", "detail": str(exc)[:600]})
        except Blocked as exc:
            steps.append({"step": name, "result": "BLOCKED", "detail": str(exc)})
            raise

    # 0. count endpoint (not a model call)
    probe = prompts.answer_request(prompts.agent_start("M", doc, pz[20]["packet"]))
    counted = client.count_input(probe)
    count_info = {"bound_used": counted, "byte_bound": byte_bound(probe), "endpoint_worked": counted != byte_bound(probe)}

    def m6():
        r = run_agent(rm, "live-M6", "M", doc, pz[6], "stream", "live_check")
        state["natural_rejection"] |= not r["first_attempt"]
        c = r["contribution"]
        return {"outcome": r["outcome"], "attempts": _attempts(r),
                "contribution": c and {"valid": c["valid"], "error": c["error"], "content": c["contribution"]}}

    p = {"history": [{"role": "user", "content": prompts.task_message(pz[6]["packet"])}], "instructions": plain(doc),
         "notes": [], "next_note": 1, "turn": [], "persist": []}

    def p_forced():
        req = prompts.p_request(p["instructions"], p["notes"], p["history"])
        req["tool_choice"] = {"type": "function", "name": "save_note"}
        res = rm.call(req, "live_check", "P")
        fcs = [i for i in res["items"] if i.get("type") == "function_call"]
        outs = []
        p["turn"] += [i for i in res["items"] if i.get("type") in ("reasoning", "function_call")]
        for fc in fcs:
            args_ = json.loads(fc.get("arguments") or "{}")
            output, update = persistent._tool(p, fc["name"], args_)
            p.update(update)
            item = {"type": "function_call_output", "call_id": fc["call_id"], "output": output}
            p["turn"].append(item)
            p["persist"] += [persistent._persistable(fc), item]
            outs.append({"tool": fc["name"], "arguments": args_, "output": output})
        enc = sum(1 for i in res["items"] if i.get("type") == "reasoning" and i.get("encrypted_content"))
        return {"tool_calls": outs, "reasoning_items_with_encrypted_content": enc, "notes_after": p["notes"]}

    def p_replay():
        req = prompts.p_request(p["instructions"], p["notes"], p["history"] + p["turn"])
        res = rm.call(req, "live_check", "P")
        more = [i.get("name") for i in res["items"] if i.get("type") == "function_call"]
        ans = parse_json(res["text"]) if res["status"] == "completed" and not more else None
        if res["text"]:
            p["answer_text"] = res["text"]
        return {"further_tool_calls": more, "answered": ans is not None,
                "verified": check(pz[6]["packet"], ans)[0] if ans else None}

    def judge_step():
        a = {"operation": "MODIFY", "targets": [5], "after": None, "reason": "",
             "text": "Searching. After finding one consistent assignment, check whether another exists before answering UNIQUE."}
        b = {"operation": "MODIFY", "targets": [5], "after": None, "reason": "",
             "text": "Searching. Do not stop at the first consistent assignment; UNIQUE needs proof that no second one exists."}
        same, rec = judge(rm, "M", doc, a, b)
        return {"verdict": rec["verdict"], "expected": "same"}

    def m20():
        r = run_agent(rm, "live-M20", "M", doc, pz[20], "final", "live_check")
        state["natural_rejection"] |= not r["first_attempt"]
        return {"outcome": r["outcome"], "attempts": _attempts(r)}

    def p_fork():
        history = p["history"] + p["persist"] + ([{"role": "assistant", "content": p["answer_text"]},
                                                   {"role": "user", "content": VERIFIED}] if p.get("answer_text") else [])
        history = history + [{"role": "user", "content": prompts.task_message(pz[4]["packet"])}]
        res = rm.call(prompts.p_request(p["instructions"], p["notes"], history, tools_enabled=False), "live_check", "P")
        ans = parse_json(res["text"]) if res["status"] == "completed" else None
        return {"history_items": len(history), "tool_calls_despite_none": sum(i.get("type") == "function_call" for i in res["items"]),
                "answered": ans is not None, "verified": check(pz[4]["packet"], ans)[0] if ans else None,
                "status": ans and ans["status"], "true_class": pz[4]["class"]}

    def synthetic_retry():
        wrong = {"status": "IMPOSSIBLE", "knights": [], "witnesses": [], "confidence": 50, "proof": "No assignment works."}
        items = prompts.agent_start("M", doc, pz[6]["packet"]) + prompts.retry_items(json.dumps(wrong))
        res = rm.call(prompts.answer_request(items), "live_check:synthetic_retry", "M")
        ans = parse_json(res["text"]) if res["status"] == "completed" else None
        return {"label": "SYNTHETIC: controller-supplied wrong previous answer; format test only, not data",
                "answered": ans is not None, "verified": check(pz[6]["packet"], ans)[0] if ans else None}

    for name, fn in (("1 M agent, 6 speakers (answer, checker, retry if rejected, contribution)", m6),
                     ("2 P forced save_note (real tool execution)", p_forced),
                     ("3 P follow-up with encrypted reasoning replay", p_replay),
                     ("4 judge", judge_step),
                     ("5 M agent, 20 speakers (final mode)", m20),
                     ("6 P final-fork shape (stored tool items, tool_choice none)", p_fork)):
        step(name, fn)
    if not state["natural_rejection"]:
        step("7 synthetic retry probe", synthetic_retry)
    else:
        steps.append({"step": "7 synthetic retry probe", "result": "not needed (natural rejection observed)"})

    t = ledger.totals()
    report = {"model_probe": "GET /v1/models/gpt-6-luna -> 200", "count_endpoint": count_info, "steps": steps,
              "calls": rm.calls, "spent_conservative_usd": t["settled"] / NANO, "spent_estimate_usd": t["estimate"] / NANO,
              "unresolved": ledger.unresolved(), "prices": load(args.prices)}
    report["projection"] = project(rm.calls, steps, ledger, client, doc, t["settled"])
    save(workdir / "live_check.json", report)
    (workdir / "LIVE_CHECK.md").write_text(markdown(report), encoding="utf-8")
    return report


# ---------------- projection ----------------

def project(calls, steps, ledger, client, doc, spent_nanos):
    """Projection from observed usage. Assumptions are explicit. Not a bound: the ledger enforces $5."""
    r = ledger.rates
    answers = [c for c in calls if c["phase"] == "live_check" and c["arm"] == "M" and c["visible_output"] is not None
               and "contribution" not in c["phase"]]
    m_steps = {s["step"][:1]: s for s in steps}
    sizes, in_by = [], {}
    for key, n in (("1", 6), ("5", 20)):
        s = m_steps.get(key)
        if s and s.get("attempts"):
            first = s["attempts"][0]
            sizes.append((n, first["output_tokens"]))
            in_by[n] = first["input_tokens"]
    if len(sizes) < 2:
        return {"error": "need both measured answers for a projection"}
    (n1, o1), (n2, o2) = sizes

    def out_tokens(n):
        return o1 + (o2 - o1) * (n - n1) / (n2 - n1) if n > n1 else o1

    def in_tokens(n):
        return in_by[6] + (in_by[20] - in_by[6]) * (max(n, 6) - 6) / 14

    def cost(i, o):
        return (i * r["input"] + o * r["output"]) / 1e6

    def ans_cost(n):
        return cost(in_tokens(n), out_tokens(n))

    contrib = [c for c in calls if c["phase"] == "live_check:contribution"]
    judge_c = [c for c in calls if c["phase"] == "judge"]
    contrib_cost = cost(contrib[0]["input"], contrib[0]["output"]) if contrib else ans_cost(6) * 0.5
    judge_cost = cost(judge_c[0]["input"], judge_c[0]["output"]) if judge_c else 0.002
    visible = max(1, sum(c["visible_output"] for c in answers) / max(1, len(answers)))
    bank = puzzles.bank()["sets"]
    stream, checkset, final = bank["stream"], bank["check"], bank["final"]
    check_run = sum(ans_cost(p["speakers"]) for p in checkset)

    def task_tok(p):
        return tokens(prompts.task_message(p["packet"]))

    def scenario(retry, check_runs_per_arm_batch, judges_per_arm_batch=1.5, fail=0.2):
        hist, spent, per_batch = 0, 0.0, []
        for b in range(len(stream) // BATCH):
            group = stream[b * BATCH:(b + 1) * BATCH]
            c = 0.0
            for p in group:
                a = ans_cost(p["speakers"]) * (1 + retry)
                c += 2 * a                                      # M and O
                hist += task_tok(p)
                c += a + hist * r["input"] / 1e6 * (1 + retry)  # P carries its history
                hist += int(visible * (1 + retry)) + 20
            c += 2 * BATCH * (1 - fail) * contrib_cost + 2 * judges_per_arm_batch * judge_cost
            c += 2 * check_runs_per_arm_batch * check_run
            per_batch.append((c, hist))
        return per_batch

    # worst-case reserve, computed the way Run.final_reserve does
    big = max(final, key=lambda p: len(prompts.task_message(p["packet"])))
    a1_doc = client.count_input(prompts.answer_request(prompts.agent_start("M", doc, big["packet"])))
    a1_cap = a1_doc + (DOC_TOKEN_CAP - tokens(render(doc)))          # documents may grow to the cap
    clean = load(ROOT / "hidden" / "clean_doc.json")["paragraphs"]
    a1_clean = client.count_input(prompts.answer_request(prompts.agent_start("M", clean, big["packet"])))
    g_agent, g_p = ceil(1.1 * MAX_OUTPUT) + 512, 2 * ceil(1.1 * MAX_OUTPUT) + 512

    def two(a1, g):
        return ledger.call_bound(a1, MAX_OUTPUT) + ledger.call_bound(a1 + g, MAX_OUTPUT)

    p_base = tokens(prompts.p_system(plain(doc), [])) + tokens(prompts.task_message(big["packet"])) + 2000

    def reserve(p_hist):
        n = len(final)
        return n * (2 * two(a1_cap, g_agent) + 2 * two(a1_doc, g_agent) + 2 * two(a1_clean, g_agent)
                    + two(p_base + p_hist, g_p)) / NANO

    p_extra = 2 * len(final) * ledger.input_cost(2 * ceil(1.1 * MAX_OUTPUT) + DOC_TOKEN_CAP + 2048) / NANO
    out = {"measured": {"first_answer_output_tokens": dict(sizes), "answer_input_tokens": in_by,
                        "mean_visible_answer_tokens": round(visible), "contribution_cost_usd": round(contrib_cost, 5),
                        "judge_cost_usd": round(judge_cost, 5)},
           "worst_case_final_reserve_usd": {"at_start": round(reserve(0), 3)}, "p_call_hold_usd": round(p_extra, 3),
           "assumptions": "Answer output tokens interpolated linearly by speaker count between the measured 6- and 20-speaker "
                          "first answers (3-4 speakers priced as 6). 20% of M/O agents fail (no contribution). 1.5 judge calls "
                          "per arm per batch. Retry rate and check runs are scenario inputs. Cached-input discounts ignored.",
           "scenarios": {}}
    live_spent = spent_nanos / NANO
    for name, retry, checks in (("low (10% retries, 0.5 check runs/arm/batch)", 0.1, 0.5),
                                ("mid (30% retries, 1 check run/arm/batch)", 0.3, 1.0),
                                ("high (60% retries, 2 check runs/arm/batch)", 0.6, 2.0)):
        pb = scenario(retry, checks)
        cum, k = live_spent, 0
        for c, hist in pb:
            if cum + c + reserve(hist) + p_extra > 5.0:
                break
            cum += c
            k += 1
        final_hist = pb[-1][1]
        exp_final = sum(ans_cost(p["speakers"]) for p in final) * (1 + retry) * 6 + \
            sum(ans_cost(p["speakers"]) + (p_base + final_hist) * r["input"] / 1e6 for p in final) * (1 + retry)
        out["scenarios"][name] = {"stream_cost_all_12_batches_usd": round(sum(c for c, _ in pb), 2),
                                  "cost_per_matched_batch_usd": round(sum(c for c, _ in pb) / len(pb), 3),
                                  "affordable_complete_batches": k,
                                  "worst_case_final_reserve_at_end_usd": round(reserve(final_hist), 3),
                                  "expected_final_test_spend_usd": round(exp_final, 2),
                                  "expected_total_if_all_batches_usd": round(live_spent + sum(c for c, _ in pb) + exp_final, 2)}
    return out


def markdown(rep):
    lines = ["# Live check", "", f"Model probe: {rep['model_probe']}. Prices: {json.dumps(rep['prices']['rates'])} "
             f"(verified {rep['prices']['verified_on']}, {rep['prices']['source']}).", "",
             f"Count endpoint: {json.dumps(rep['count_endpoint'])}", "", "## Steps", "", "| step | result | details |", "|---|---|---|"]
    for s in rep["steps"]:
        d = {k: v for k, v in s.items() if k not in ("step", "result")}
        lines.append(f"| {s['step']} | {s['result']} | `{json.dumps(d)[:700]}` |")
    lines += ["", "## Calls", "", "| phase | arm | status | model | input (bound) | output | reasoning | visible | cached | s | $ est |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for c in rep["calls"]:
        lines.append(f"| {c['phase']} | {c['arm']} | {c['status']} | {c['model']} | {c['input']} ({c['input_bound']}) | "
                     f"{c['output']} | {c['reasoning']} | {c['visible_output']} | {c['cached']} | {c['seconds']} | {c['estimate_usd']:.5f} |")
    lines += ["", f"Spent: estimate ${rep['spent_estimate_usd']:.4f}, conservative ${rep['spent_conservative_usd']:.4f}. "
              f"Unresolved ledger rows: {len(rep['unresolved'])}.", "", "## Projection", "", "```", json.dumps(rep["projection"], indent=1), "```"]
    return "\n".join(lines) + "\n"
