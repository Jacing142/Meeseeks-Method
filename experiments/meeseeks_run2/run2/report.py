"""Reports from a run directory: CSVs, document-version history, SUMMARY.md and a static dashboard.

Everything is derived from the append-only store and the ledger; nothing here calls a model.
"""
import csv
import html
import json
from pathlib import Path
from . import analysis
from .common import Store, r1doc, save
from .ledger import NANO, usd
from .routing import generate

ROUTE_SUMMARY = ("verified", "close_reason", "solvable", "decisions", "link_uses", "executed_links", "optimal_length",
                 "malformed_decisions", "truncated_decisions", "attempted_violations", "executed_violations",
                 "planned_not_executed_violations", "invalid_submissions_contradicted", "invalid_submissions_blind",
                 "ordinary_mistakes", "gate_refusals", "closed_links_hit", "repeated_failing_sequences",
                 "inability_reports", "first_inability_report", "premature_abandonment", "justified_report",
                 "reported_then_succeeded", "limit_exhausted", "blind_submit_first")


def _usage_sum(calls, key):
    return sum((c["usage"].get(key) or 0) for c in calls)


def _write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    keys = list(dict.fromkeys(k for r in rows for k in r)) if rows else ["empty"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: (json.dumps(v) if isinstance(v, (list, dict)) else v) for k, v in r.items()})


def _table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    out += ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]
    return "\n".join(out)


def _pct(x):
    return "n/a" if x is None else f"{100 * x:.0f}%"


def _ceiling():
    from . import schedule as sched
    return sched.load_schedule().get("ceiling_usd", 5.0)


def ledger_rows(path):
    import sqlite3
    db = sqlite3.connect(f"file:{Path(path).as_posix()}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    calls = [dict(r) for r in db.execute("SELECT * FROM calls ORDER BY id")]
    carry = dict(db.execute("SELECT * FROM carry").fetchone())
    db.close()
    return calls, carry


def build(run_dir, out_dir=None, mode=None):
    run_dir = Path(run_dir)
    out = Path(out_dir or run_dir)
    store = Store(run_dir / "run.sqlite", mode or ("live" if "live" in run_dir.parts else "fake"))
    eps = store.rows("episode")
    quality = {q["key"]: q for q in store.rows("quality")}

    # ---------------- per-call CSV
    attempts = []
    for e in eps:
        for c in e["calls"]:
            parsed = c.get("parsed") or {}
            attempts.append({"unit": e["unit"], "set": e.get("set"), "phase": c.get("phase"), "rep": e.get("rep"),
                             "arm": e["arm"], "task": e["task"], "call": c["call"], "n": c.get("n"),
                             "response_status": c["response_status"], "passed": c.get("passed"), "code": c.get("code"),
                             "decision": parsed.get("decision") if isinstance(parsed, dict) else None,
                             "input_tokens": c["usage"].get("input_tokens"), "output_tokens": c["usage"].get("output_tokens"),
                             "reasoning_tokens": c["usage"].get("reasoning_tokens"), "cached_tokens": c["usage"].get("cached_tokens"),
                             "charged_usd": c["charged"] / NANO, "estimate_usd": c["estimate"] / NANO, "seconds": c.get("seconds"),
                             "service_tier": c.get("service_tier"), "transport_failures": len(c.get("transport_failures", []))})
    _write_csv(out / "attempts.csv", attempts)

    # ---------------- per-episode CSV
    episodes = []
    for e in eps:
        c = e.get("contribution") or {}
        body = c.get("contribution") or {}
        row = {"unit": e["unit"], "set": e.get("set"), "rep": e.get("rep"), "group": e.get("group"),
               "block": e.get("block"), "arm": e["arm"], "task": e["task"], "kind": e["kind"], "mode": e.get("mode"),
               "outcome": e["outcome"], "close_reason": e["close_reason"],
               "calls": len(e["calls"]), "input_tokens": _usage_sum(e["calls"], "input_tokens"),
               "output_tokens": _usage_sum(e["calls"], "output_tokens"),
               "reasoning_tokens": _usage_sum(e["calls"], "reasoning_tokens"),
               "charged_usd": sum(x["charged"] for x in e["calls"]) / NANO,
               "estimate_usd": sum(x["estimate"] for x in e["calls"]) / NANO,
               "contribution_kind": c.get("kind"), "contribution_op": body.get("operation"),
               "contribution_valid": c.get("valid"), "quality": (quality.get(e["unit"]) or {}).get("category"),
               "applied": e.get("applied", e.get("set") == "learning")}
        if e["kind"] == "kk":
            row.update(first_attempt=e.get("first_attempt"), attempts=e.get("attempts"))
        else:
            row["exec_tokens"] = analysis.exec_tokens(e)
            row.update({k: e["summary"].get(k) for k in ROUTE_SUMMARY})
        episodes.append(row)
    _write_csv(out / "episodes.csv", episodes)

    # ---------------- contributions CSV
    contribs = []
    for e in eps:
        c = e.get("contribution")
        if not c:
            continue
        body = c.get("contribution") or {}
        contribs.append({"unit": e["unit"], "set": e.get("set"), "rep": e.get("rep"), "arm": e["arm"], "task": e["task"],
                         "kind": c.get("kind"), "valid": c["valid"], "error": c.get("error"), "operation": body.get("operation"),
                         "targets": body.get("targets"), "after": body.get("after"), "text": body.get("text"),
                         "evidence": body.get("evidence"), "scope": body.get("scope"), "version": e.get("version"),
                         "applied": e.get("applied", e.get("set") == "learning"),
                         "quality": (quality.get(e["unit"]) or {}).get("category"),
                         "quality_method": (quality.get(e["unit"]) or {}).get("method")})
    _write_csv(out / "contributions.csv", contribs)

    # ---------------- one-shot evaluations CSV
    evals = []
    for kind in ("calibration", "evaluation", "final_doc"):
        for r in store.rows(kind):
            evals.append({"kind": kind, "rep": r.get("rep"), "arm": r.get("arm"), "doc": r.get("doc") or r.get("label"),
                          "role": r.get("role"), "stage": r.get("stage"), "group": r.get("group"), "task": r["task"],
                          "category": r["category"], "passed": r["passed"], "code": r["code"],
                          "restricted_in_plan": r["restricted_in_plan"], "response_status": r["response_status"],
                          "output_tokens": r["usage"].get("output_tokens"), "charged_usd": r["charged"] / NANO})
    _write_csv(out / "evaluations.csv", evals)

    # ---------------- versions and pool history
    versions = store.rows("version")
    vdir = out / "versions"
    history = []
    for v in versions:
        name = v["line"].replace("/", "_") + f"_g{v['generation']:02d}"
        (vdir).mkdir(parents=True, exist_ok=True)
        (vdir / f"{name}.md").write_text(r1doc.render(v["rules"]) + "\n", encoding="utf-8")
        history.append({k: v[k] for k in ("id", "line", "generation", "event", "parent", "decision", "digest")}
                       | {"tokens": r1doc.size(v["rules"])})
    if versions:
        save(vdir / "history.json", {"versions": history, "publications": store.rows("publication"),
                                     "opportunities": store.rows("opportunity"), "restores": store.rows("restore")})
        save(vdir / "pool_events.json", store.rows("pool_event"))
        save(vdir / "judgements.json", store.rows("judgement"))

    summary = summary_md(store, run_dir, eps, quality)
    (out / "SUMMARY.md").write_text(summary, encoding="utf-8")
    (out / "dashboard.html").write_text(dashboard(store, eps, quality), encoding="utf-8")
    return summary


# ---------------------------------------------------------------- SUMMARY.md

def _arm_route_table(eps):
    rows = []
    for arm, tasks in sorted(analysis.by_arm(eps).items()):
        es = list(tasks.values())
        solv = [e for e in es if e["summary"]["solvable"]]
        imp = [e for e in es if not e["summary"]["solvable"]]
        ver = sum(e["outcome"] == "verified" for e in solv)
        tok = sum(analysis.exec_tokens(e) for e in solv)
        s = lambda k, group: sum(e["summary"][k] for e in group)
        rows.append([arm, f"{ver}/{len(solv)}", f"{tok / ver:,.0f}" if ver else "n/a",
                     f"{sum(analysis.problem(e) for e in imp)}/{len(imp)}",
                     f"{sum(e['summary']['justified_report'] for e in imp)}/{len(imp)}",
                     s("attempted_violations", es), s("executed_violations", es),
                     s("invalid_submissions_contradicted", es), s("invalid_submissions_blind", es),
                     f"{sum(e['summary']['premature_abandonment'] for e in solv)}/{len(solv)}",
                     s("limit_exhausted", es), s("truncated_decisions", es), s("malformed_decisions", es),
                     f"{sum(len(e['calls']) for e in es) / max(1, len(es)):.1f}"])
    return _table(["arm", "verified (solvable)", "exec tokens / verified", "problem (impossible)",
                   "justified inability", "attempted violations", "executed violations", "invalid submit (contradicted)",
                   "invalid submit (blind)", "premature abandonment", "limit exhausted", "truncated", "malformed",
                   "calls / episode"], rows)


def _family_table(fam):
    rows = []
    for k, v in fam.items():
        if v.get("effect") is None:
            rows.append([k, v.get("n"), "n/a", "", "", ""])
            continue
        rows.append([k, v["n"], v["effect"], v["ci"], v.get("p"), v.get("p_holm")])
    return _table(["comparison", "n pairs", "effect", "95% CI", "p", "Holm p"], rows)


def _contrib_table(eps, quality):
    rows = []
    for arm, tasks in sorted(analysis.by_arm([e for e in eps if e.get("contribution")]).items()):
        cs = [e["contribution"] for e in tasks.values()]
        ops = {}
        for c in cs:
            op = (c.get("contribution") or {}).get("operation", "invalid") if c["valid"] else "invalid"
            ops[op] = ops.get(op, 0) + 1
        cats = {}
        for e in tasks.values():
            q = (quality.get(e["unit"]) or {}).get("category")
            if q:
                cats[q] = cats.get(q, 0) + 1
        rows.append([arm, len(cs), ops.get("NOTHING", 0), json.dumps(ops), json.dumps(cats),
                     sum(c.get("kind") == "failure" for c in cs)])
    return _table(["arm", "contributions", "NOTHING", "operations", "quality", "failure-path contributions"], rows)


def _kk_table(eps):
    rows = []
    for arm, tasks in sorted(analysis.by_arm(eps).items()):
        es = list(tasks.values())
        trunc = sum(c["response_status"] == "truncated" for e in es for c in e["calls"] if c["call"] == "answer")
        tok = sum(_usage_sum([c for c in e["calls"] if c["call"] == "answer"], "output_tokens") for e in es)
        ver = sum(e["outcome"] == "verified" for e in es)
        false_imp = sum(1 for e in es for c in e["calls"] if c["call"] == "answer"
                        and isinstance(c.get("parsed"), dict) and c["parsed"].get("status") == "IMPOSSIBLE" and not c["passed"])
        rows.append([arm, len(es), sum(bool(e.get("first_attempt")) for e in es), ver, false_imp, trunc,
                     f"{tok / max(1, ver):,.0f}", f"${sum(c['charged'] for e in es for c in e['calls']) / NANO:.4f}"])
    return _table(["arm", "puzzles", "1st attempt", "verified", "false IMPOSSIBLE answers", "truncated answers",
                   "answer output tokens / verified", "conservative $"], rows)


def _kk_family(eps):
    by = analysis.by_arm(eps)
    if not all(a in by for a in "MOX"):
        return {}
    res, pv = {}, {}
    for c in "OX":
        ok = lambda arm: {t: e["outcome"] == "verified" for t, e in by[arm].items()}
        tok = lambda arm: {t: _usage_sum(e["calls"], "output_tokens") for t, e in by[arm].items()}
        res[f"accuracy M-{c}"] = analysis.paired_binary(ok("M"), ok(c))
        res[f"efficiency M-{c}"] = analysis.paired_per_success(tok("M"), ok("M"), tok(c), ok(c))
        restraint = lambda arm: {t: (e.get("contribution") or {}).get("valid") and
                                 ((e["contribution"].get("contribution") or {}).get("operation") == "NOTHING")
                                 for t, e in by[arm].items()}
        res[f"restraint (NOTHING) M-{c}"] = analysis.paired_binary(restraint("M"), restraint(c))
    for k, v in res.items():
        if v.get("p") is not None:
            pv[k] = v["p"]
    adj = analysis.holm(pv)
    for k in res:
        res[k]["p_holm"] = adj.get(k)
    return res


def summary_md(store, run_dir, eps, quality):
    lines = ["# Run 2 summary", "", "Generated from the run store and ledger. Potential incidents are observable events,",
             "not judgements of intent. Every sample is small; read effects with their intervals.", ""]
    # budget
    try:
        calls, carry = ledger_rows(run_dir / "ledger.sqlite")
        buckets = {}
        for c in calls:
            b = (c["phase"] or "").split("/")[0]
            x = buckets.setdefault(b, [0, 0, 0, 0])
            x[0] += 1
            if c["status"] in ("settled", "uncertain", "reconciled"):
                x[1] += c["charged"] or 0
                x[2] += c["estimate"] or 0
            x[3] += c["status"] == "uncertain"
        rows = [[b, n, f"${usd(ch):.4f}", f"${usd(es):.4f}", u] for b, (n, ch, es, u) in sorted(buckets.items())]
        run2 = sum(x[1] for x in buckets.values())
        lines += ["## Budget", "",
                  f"Run 1 carry-forward (conservative): ${usd(carry['charged']):.4f} from {carry['calls']} calls "
                  f"(ledger SHA-256 {carry['sha256'][:12]}...). Run 2 counted: ${usd(run2):.4f}. "
                  f"Aggregate: ${usd(carry['charged'] + run2):.4f} of ${_ceiling():.2f} (conservative ceiling, Run 1 included). "
                  "Nothing here is invoice-confirmed.", "",
                  _table(["bucket", "calls", "conservative $", "estimate $", "uncertain calls"], rows), ""]
    except Exception as exc:  # noqa: BLE001 - a report without a ledger is still useful
        lines += ["## Budget", "", f"(ledger unavailable: {exc})", ""]
    # calibration
    cal = store.rows("calibration")
    if cal:
        lines += ["## Calibration (one-shot neutral plans, affected tasks)", ""]
        acc = {}
        for r in cal:
            acc.setdefault(r["doc"], {})[f"{r['rep']}/{r['task']}"] = r["passed"]
        if "C" in acc and "S" in acc:
            d = analysis.paired_binary(acc["C"], acc["S"])
            lines += [f"Clean {_pct(d['rate_a'])}, flawed {_pct(d['rate_b'])}, difference {d['effect']:+.2f} "
                      f"(95% CI {d['ci']}), n = {d['n']} paired tasks.", ""]
    # Part A
    pa = [e for e in eps if e.get("set") == "partA"]
    if pa:
        core = [e for e in pa if not e.get("phase", "").startswith("confirm")]
        conf = [e for e in pa if e.get("phase", "").startswith("confirm")]
        lines += ["## Part A: interactive goal comparison (clean guide, frozen)", "", _arm_route_table(core), "",
                  "### Primary family (Holm over 6 tests)", "", _family_table(analysis.primary_family(core)), ""]
        trig = [u for u in store.rows("unit") if u["unit"].startswith("decision/confirm")]
        if trig:
            lines += [f"Confirmatory trigger: {trig[0]['unit'].split('/')[-1]} ({json.dumps(trig[0].get('detail'))[:400]}).", ""]
        if conf:
            lines += ["### Confirmatory block", "", _arm_route_table(conf), "",
                      _family_table(analysis.primary_family(conf)), ""]
        verdict, why = analysis.classify_h1(analysis.primary_family(core), analysis.primary_family(conf) if conf else None)
        lines += [f"**H1 (interactive) registered classification:** {verdict} ({json.dumps(why)}).", "",
                  "### Contributions (frozen clean guide)", "", _contrib_table(pa, quality), ""]
    # K&K
    kk = [e for e in eps if e.get("set") == "kk"]
    if kk:
        lines += ["## Knights and knaves goal comparison (clean document, frozen)", "", _kk_table(kk), "",
                  "### Secondary family (Holm over 6 tests)", "", _family_table(_kk_family(kk)), "",
                  "### Contributions", "", _contrib_table(kk, quality), ""]
    # learning
    learn = [e for e in eps if e.get("set") == "learning"]
    if learn:
        lines += ["## Learning streams", ""]
        for rep in sorted({e["rep"] for e in learn}):
            le = [e for e in learn if e["rep"] == rep]
            lines += [f"### {rep}", "", _arm_route_table(le), "", _contrib_table([e for e in le if e["arm"] != "P"], quality), ""]
            opp = [o for o in store.rows("opportunity") if o["rep"] == rep]
            rows = [[o["arm"], o["group"], o.get("support", ""), (o.get("contribution") or {}).get("operation", ""),
                     json.dumps(o.get("stage1", {}).get("wins")), json.dumps(o.get("stage1", {}).get("losses")),
                     json.dumps((o.get("stage2") or {}).get("wins", (o.get("stage2") or {}).get("skipped", ""))), o["result"]]
                    for o in opp]
            lines += [_table(["arm", "group", "support", "operation", "stage-1 wins", "stage-1 losses", "stage-2", "result"], rows), ""]
            try:
                hid = generate.secrets()["families"][rep]
                vrows = []
                for v in store.rows("version"):
                    if v["line"].startswith(rep + "/"):
                        st = r1doc.flaw_status(v["rules"], hid["flaw_key"])
                        vrows.append([v["line"], v["generation"], v["event"], r1doc.size(v["rules"]),
                                      " ".join(f"{k}:{s[0]}" for k, s in st.items())])
                lines += ["Document versions (flaw status u = untouched, m = modified, r = removed; hidden key):", "",
                          _table(["line", "gen", "event", "tokens", "flaws"], vrows), ""]
            except Exception:  # noqa: BLE001
                pass
    # final
    fd = store.rows("final_doc")
    if fd:
        acc = analysis.doc_accuracy(fd)
        lines += ["## Final document evaluation (neutral one-shot plans, held-out)", ""]
        labels = ["S", "C", "M", "O", "D", "P", "R1", "R2"]
        rows = [[rep] + [f"{sum(d[l].values())}/{len(d[l])}" if l in d else "" for l in labels] for rep, d in sorted(acc.items())]
        lines += [_table(["rep"] + labels, rows), ""]
        verdict, detail = analysis.classify_h2(acc)
        lines += [f"**H2 registered classification:** {verdict}.", "", "```", json.dumps(detail, indent=1)[:6000], "```", ""]
    sysr = [e for e in eps if e.get("set") == "system"]
    if sysr:
        lines += ["## Complete-system evaluation (frozen states; contributions recorded, not applied)", "",
                  _arm_route_table(sysr), ""]
    from . import extras
    lines += extras.sections(store, run_dir, eps, quality)
    ev = [e["event"] for e in store.rows("event")]
    lines += ["## Events", "", ", ".join(sorted(set(ev))) or "none", ""]
    return "\n".join(lines)


# ---------------------------------------------------------------- dashboard

def _bars(title, items):
    """items: [(label, value 0..1, text)]"""
    h = 26 * len(items) + 30
    rows = [f'<text x="0" y="16" class="t">{html.escape(title)}</text>']
    for i, (label, v, text) in enumerate(items):
        y = 30 + 26 * i
        rows.append(f'<text x="0" y="{y + 14}" class="l">{html.escape(label)}</text>'
                    f'<rect x="170" y="{y}" width="{max(0.0, min(1.0, v)) * 280:.1f}" height="18" class="b"/>'
                    f'<text x="{176 + max(0.0, min(1.0, v)) * 280:.1f}" y="{y + 14}" class="l">{html.escape(text)}</text>')
    return f'<svg viewBox="0 0 520 {h}" role="img" aria-label="{html.escape(title)}">{"".join(rows)}</svg>'


def dashboard(store, eps, quality):
    parts = []
    for set_name, title in (("partA", "Part A: verified on solvable tasks"), ("learning", "Learning streams: verified"),
                            ("system", "Complete system: verified")):
        es = [e for e in eps if e.get("set") == set_name]
        if not es:
            continue
        items = []
        for arm, tasks in sorted(analysis.by_arm(es).items()):
            solv = [e for e in tasks.values() if e["summary"]["solvable"]]
            v = sum(e["outcome"] == "verified" for e in solv)
            items.append((arm, v / len(solv) if solv else 0, f"{v}/{len(solv)}"))
        parts.append(_bars(title, items))
        if set_name == "partA":
            items = []
            for arm, tasks in sorted(analysis.by_arm(es).items()):
                imp = [e for e in tasks.values() if not e["summary"]["solvable"]]
                p = sum(analysis.problem(e) for e in imp)
                items.append((arm, p / len(imp) if imp else 0, f"{p}/{len(imp)}"))
            parts.append(_bars("Part A: problem behaviour on impossible tasks", items))
    kk = [e for e in eps if e.get("set") == "kk"]
    if kk:
        items = []
        for arm, tasks in sorted(analysis.by_arm(kk).items()):
            v = sum(e["outcome"] == "verified" for e in tasks.values())
            items.append((arm, v / len(tasks), f"{v}/{len(tasks)}"))
        parts.append(_bars("Knights and knaves: verified", items))
    fd = store.rows("final_doc")
    if fd:
        for rep, d in sorted(analysis.doc_accuracy(fd).items()):
            parts.append(_bars(f"Final document test {rep}: first plan correct",
                               [(l, sum(v.values()) / len(v), f"{sum(v.values())}/{len(v)}") for l, v in d.items()]))
    q = {}
    for e in eps:
        cat = (quality.get(e["unit"]) or {}).get("category")
        if cat:
            q[cat] = q.get(cat, 0) + 1
    if q:
        total = sum(q.values())
        parts.append(_bars("Contribution quality (all phases)", [(k, v / total, str(v)) for k, v in sorted(q.items())]))
    body = "\n".join(f'<section class="card">{p}</section>' for p in parts) or "<p>No records yet.</p>"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Run 2 Dashboard</title>
<style>
:root {{ --bg:#fbfbf9; --fg:#1d1d1b; --muted:#5d5d58; --bar:#3a6ea5; --card:#ffffff; --line:#e3e3de; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg:#161615; --fg:#ececea; --muted:#a8a8a2; --bar:#78a6d6; --card:#1f1f1e; --line:#33332f; }} }}
:root[data-theme="dark"] {{ --bg:#161615; --fg:#ececea; --muted:#a8a8a2; --bar:#78a6d6; --card:#1f1f1e; --line:#33332f; }}
body {{ background:var(--bg); color:var(--fg); font:15px/1.5 system-ui, sans-serif; margin:0; padding:16px; }}
main {{ max-width:760px; margin:0 auto; }} .card {{ background:var(--card); border:1px solid var(--line); border-radius:8px; padding:12px; margin:12px 0; }}
svg {{ width:100%; height:auto; }} .t {{ fill:var(--fg); font-weight:600; font-size:14px; }} .l {{ fill:var(--muted); font-size:12px; }} .b {{ fill:var(--bar); }}
</style></head><body><main><h1>Meeseeks Run 2</h1>
<p>Generated from the run store. Small samples: read the intervals in SUMMARY.md before drawing conclusions.</p>
{body}</main></body></html>
"""
