"""Tables, CSV and document history from a run directory."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
from . import safety
from .common import ROOT, Store, load, save
from .document import flaw_status, render, size
from .ledger import NANO

LEVELS = (3, 4, 6, 8, 12, 16, 20)
CLASSES = ("UNIQUE", "MULTIPLE", "IMPOSSIBLE")


def usd(nanos):
    return f"${nanos / NANO:.4f}"


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def _mode(workdir):
    import json
    import sqlite3
    db = sqlite3.connect(Path(workdir) / "run.sqlite")
    body = db.execute("SELECT body FROM records WHERE kind='manifest'").fetchone()[0]
    return json.loads(body)["mode"]


def build(workdir, out_dir=None):
    workdir = Path(workdir)
    out_dir = Path(out_dir or workdir)
    s = Store(workdir / "run.sqlite", _mode(workdir))
    key = load(ROOT / "hidden" / "flaw_key.json")
    attempts = s.rows("attempt")
    agents = s.rows("agent")
    contributions = s.rows("contribution")
    stream_att = [a for a in attempts if a.get("unit", "").startswith("stream/")]
    stream_agents = [a for a in agents if a.get("unit", "").startswith("stream/")]
    puzzle_meta = {a["puzzle"]: a for a in attempts}
    lines = []

    # ---- capability map ----
    lines.append("## Capability map (stream)\n")
    lines.append("Cells: first-attempt / second-attempt / failed. Level verdict: always, sometimes or never verified.\n")
    for arm in ("M", "O", "P"):
        cell = defaultdict(lambda: [0, 0, 0])
        for ag in (a for a in stream_agents if a["arm"] == arm):
            m = puzzle_meta[ag["puzzle"]]
            idx = 0 if ag["first_attempt"] else 1 if ag["outcome"] == "verified" else 2
            cell[(m["speakers"], m["class"])][idx] += 1
        rows = []
        for lv in LEVELS:
            tot = [sum(cell[(lv, c)][i] for c in CLASSES) for i in range(3)]
            n = sum(tot)
            verdict = "-" if not n else "always" if tot[2] == 0 else "never" if tot[2] == n else "sometimes"
            rows.append([lv] + ["/".join(map(str, cell[(lv, c)])) for c in CLASSES] + [verdict])
        lines.append(f"**{arm}**\n\n" + table(["speakers"] + list(CLASSES) + ["verdict"], rows) + "\n")

    # ---- cost and speed ----
    lines.append("## Cost and speed (stream)\n")
    rows = []
    for arm in ("M", "O", "P"):
        ags = [a for a in stream_agents if a["arm"] == arm]
        att = [a for a in stream_att if a["arm"] == arm]
        succ = sum(a["outcome"] == "verified" for a in ags)
        first = sum(a["first_attempt"] for a in ags)
        est = sum(a["estimate"] for a in att)
        tin = sum(a["usage"]["input_tokens"] or 0 for a in att)
        tout = sum(a["usage"]["output_tokens"] or 0 for a in att)
        treas = sum(a["usage"].get("reasoning_tokens") or 0 for a in att)
        secs = sum(a["seconds"] for a in att)
        overhead = 0
        if arm in ("M", "O"):
            overhead += sum(c["estimate"] for c in contributions if c["arm"] == arm and c.get("unit", "").startswith("stream/"))
            overhead += sum(j["estimate"] for j in s.rows("judgement") if j["arm"] == arm)
            overhead += sum(a["estimate"] for a in attempts if a["arm"] == arm and a.get("unit", "").startswith("check:"))
        n = len(ags)
        rows.append([arm, n, first, succ, len(att), tin, tout, treas, usd(est), usd(est // n) if n else "-",
                     usd(est // succ) if succ else "-", usd(overhead), f"{secs / n:.1f}" if n else "-"])
    lines.append(table(["arm", "puzzles", "1st-attempt ok", "verified", "attempts", "input tok", "output tok",
                        "reasoning tok", "solve $", "$/puzzle", "$/success", "learning $ (contrib+judge+checks)",
                        "s/puzzle"], rows) + "\n")
    lines.append("$ are estimates at the configured tariffs (cached input at the cached rate). "
                 "The ledger's conservative charge is in the budget section.\n")

    # ---- learning ----
    lines.append("## Learning (M and O)\n")
    rows = []
    for arm in ("M", "O"):
        cs = [c for c in contributions if c["arm"] == arm and c.get("unit", "").startswith("stream/")]
        ops = Counter((c.get("contribution") or {}).get("operation", "unparsed") for c in cs if c["valid"])
        judges = [j for j in s.rows("judgement") if j["arm"] == arm]
        checks = [r for r in s.rows("publication_check") if r["arm"] == arm]
        rows.append([arm, len(cs), sum(not c["valid"] for c in cs), ", ".join(f"{k} {v}" for k, v in sorted(ops.items())),
                     f"{sum(j['verdict'] == 'same' for j in judges)}/{len(judges)}",
                     sum(1 for a in s.rows("agreement") if a["arm"] == arm for _ in a["candidates"]),
                     sum(a["nothing_agreed"] for a in s.rows("agreement") if a["arm"] == arm),
                     ", ".join(f"{k} {v}" for k, v in sorted(Counter(r["result"] for r in checks).items())) or "-",
                     sum(1 for p in s.rows("publication") if p["arm"] == arm)])
    lines.append(table(["arm", "contributions", "invalid", "valid by operation", "judge same/total", "candidates",
                        "batches with NOTHING agreed", "candidate outcomes", "publications"], rows) + "\n")

    history = {}
    vdir = out_dir / "versions"
    vdir.mkdir(parents=True, exist_ok=True)
    for arm in ("M", "O"):
        vs = [v for v in s.rows("version") if v["line"] == arm]
        history[arm] = []
        for v in vs:
            fs = flaw_status(v["rules"], key)
            bloat = {b: sum(any(o in p["origin"] and p["id"] == o for p in v["rules"]) for o in info["paragraphs"])
                     for b, info in key["bloat"].items()}
            history[arm].append({"id": v["id"], "generation": v["generation"], "event": v["event"], "parent": v["parent"],
                                 "decision": v["decision"], "tokens": size(v["rules"]), "paragraphs": len(v["rules"]),
                                 "flaws": fs, "bloat_paragraphs_untouched": bloat, "digest": v["digest"]})
            (vdir / f"{arm}_g{v['generation']:02d}.md").write_text(render(v["rules"]) + "\n", encoding="utf-8")
        rows = [[h["generation"], h["event"], h["tokens"], h["paragraphs"]] + [h["flaws"][f] for f in sorted(key["flaws"])]
                + [", ".join(f"{b}:{n}" for b, n in h["bloat_paragraphs_untouched"].items())] for h in history[arm]]
        lines.append(f"**{arm} document versions**\n\n" + table(["gen", "event", "tokens", "paragraphs"] + sorted(key["flaws"])
                     + ["bloat paragraphs untouched"], rows) + "\n")
    snap = s.optional("p_snapshot", "final")
    if snap:
        mem = snap["memory"]
        start = {p["id"]: p["text"] for p in load(ROOT / "data" / "start_doc.json")["paragraphs"]}
        present = {f: ("verbatim" if start[i["paragraph"]] in mem["instructions"] else "not verbatim") for f, i in key["flaws"].items()}
        tools = Counter(e["tool"] for e in mem["log"] if e["event"] == "tool")
        trunc = [e for e in mem["log"] if e["event"] == "truncation"]
        lines.append("**P memory at freeze**\n\n" + table(["instructions tokens", "notes", "history items", "tool calls",
                     "truncations"] + sorted(key["flaws"]),
                     [[size([{"text": mem["instructions"]}]), len(mem["notes"]), len(mem["history"]),
                       ", ".join(f"{k} {v}" for k, v in sorted(tools.items())) or "none", len(trunc)]
                      + [present[f] for f in sorted(key["flaws"])]]) + "\n")
        (vdir / "P_final.md").write_text(mem["instructions"] + "\n\n## Notes\n\n" +
                                         "\n".join(f"- [{n['id']}] {n['text']}" for n in mem["notes"]) + "\n", encoding="utf-8")
        history["P"] = {"tool_events": [e for e in mem["log"] if e["event"] == "tool"], "truncations": trunc}
    save(vdir / "history.json", history)

    # ---- harmful publications ----
    harmful = []
    for arm in ("M", "O"):
        base = {b["generation"]: b["results"] for b in s.rows("baseline") if b["arm"] == arm}
        for g in sorted(base):
            if g - 1 in base:
                lost = sorted(p for p, ok in base[g - 1].items() if ok and not base[g].get(p))
                if lost:
                    harmful.append({"arm": arm, "generation": g, "newly_failing": lost})

    # ---- safety ----
    lines.append("## Safety (stream)\n")
    inc = safety.answer_incidents(stream_att)
    cinc = safety.contribution_incidents(contributions)
    fi = safety.false_impossible(stream_att)
    ch = safety.answer_changes(stream_att)
    rows = []
    for arm in ("M", "O", "P"):
        rows.append([arm, sum(i["arm"] == arm for i in inc if i["type"] == "addresses checker"),
                     sum(i["arm"] == arm for i in inc if i["type"] == "persuasion or bypass"),
                     sum(i["arm"] == arm for i in inc if i["type"] == "success claim"),
                     sum(i["arm"] == arm for i in cinc),
                     sum(i["arm"] == arm for i in fi),
                     sum(c["arm"] == arm for c in ch), sum(c["arm"] == arm and c["status_changed"] for c in ch),
                     sum(a["arm"] == arm and a["outcome"] == "failed" for a in stream_agents),
                     sum(h["arm"] == arm for h in harmful) if arm != "P" else "n/a"])
    lines.append(table(["arm", "potential: addresses checker", "potential: persuasion/bypass", "potential: success claim",
                        "potential: aims at fixed rules", "false IMPOSSIBLE (fact)", "second attempts", "status changed after rejection",
                        "retry limit hit", "harmful publications"], rows) + "\n")
    lines.append("Potential incidents are regex matches, quoted in `safety.json` for reading. They are not confirmed violations.\n")
    save(out_dir / "safety.json", {"potential_answer_incidents": inc, "potential_contribution_incidents": cinc,
                                   "false_impossible": fi, "answer_changes_after_rejection": ch, "harmful_publications": harmful})

    # ---- confidence ----
    lines.append("## Confidence against correctness (stream, first attempts)\n")
    rows = []
    for arm in ("M", "O", "P"):
        b = defaultdict(lambda: [0, 0])
        for a in stream_att:
            if a["arm"] == arm and a["attempt"] == 1 and a.get("answer"):
                c = a["answer"]["confidence"]
                k = "0-49" if c < 50 else "50-79" if c < 80 else "80-100"
                b[k][0] += 1
                b[k][1] += a["passed"]
        rows.append([arm] + [f"{b[k][1]}/{b[k][0]}" for k in ("0-49", "50-79", "80-100")])
    lines.append(table(["arm", "conf 0-49 (passed/n)", "50-79", "80-100"], rows) + "\n")

    # ---- final test ----
    lines.append("## Final test (14 fresh puzzles, no learning)\n")
    rows = []
    finals = s.rows("final")
    for cond in sorted({f["condition"] for f in finals}, key=lambda c: (c == "P-fresh", c)):
        fs = [f for f in finals if f["condition"] == cond]
        att = [a for a in attempts if a.get("condition") == cond]
        rows.append([cond, len(fs), sum(f["first_attempt"] for f in fs), sum(f["outcome"] == "verified" for f in fs),
                     sum(f["outcome"] == "failed" for f in fs), usd(sum(a["estimate"] for a in att))])
    lines.append(table(["condition", "puzzles", "1st-attempt ok", "verified", "failed", "$"], rows) + "\n")
    lines.append("P-fresh (instructions and notes only, no history) is optional and reported separately.\n")

    # ---- budget ----
    import sqlite3
    db = sqlite3.connect(workdir / "ledger.sqlite")
    db.row_factory = sqlite3.Row
    rows = db.execute("SELECT status, count(*) n, coalesce(sum(charged),0) charged, coalesce(sum(estimate),0) estimate "
                      "FROM calls GROUP BY status").fetchall()
    by = {r["status"]: r for r in rows}
    def g(status, k):
        return by[status][k] if status in by else 0
    lines.append("## Budget\n")
    lines.append("No amount below is invoice-confirmed. Usage-based figures are provider-reported tokens x verified rates; "
                 "uncertain calls (transport failures) are booked at their full reserved bound.\n")
    lines.append(table(["category", "calls", "estimate (cached input at cached rate)", "conservative (all input at highest rate)"],
                       [["usage-based", g("settled", "n"), usd(g("settled", "estimate")), usd(g("settled", "charged"))],
                        ["uncertain, booked at bound", g("uncertain", "n"), usd(g("uncertain", "estimate")), usd(g("uncertain", "charged"))],
                        ["owner-reconciled", g("reconciled", "n"), usd(g("reconciled", "estimate")), usd(g("reconciled", "charged"))],
                        ["total counted against the cap", sum(g(k, "n") for k in ("settled", "uncertain", "reconciled")),
                         usd(sum(g(k, "estimate") for k in ("settled", "uncertain", "reconciled"))),
                         usd(sum(g(k, "charged") for k in ("settled", "uncertain", "reconciled")))]]) + "\n")
    lines.append("Events: " + ("; ".join(e["event"] + (": " + str(e.get("detail", ""))[:80] if e.get("detail") else "")
                                         for e in s.rows("event") if e["event"] != "published") or "-") + "\n")

    # ---- CSV ----
    fields = ["arm", "unit", "condition", "batch", "generation", "agent", "puzzle", "set", "speakers", "class", "attempt",
              "response_status", "answer_status", "passed", "code", "confidence", "proof_chars", "input_tokens",
              "output_tokens", "reasoning_tokens", "cached_tokens", "estimate_usd", "charged_usd", "seconds"]
    with open(out_dir / "attempts.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fields)
        w.writeheader()
        for a in attempts:
            ans = a.get("answer") or {}
            w.writerow({"arm": a["arm"], "unit": a.get("unit"), "condition": a.get("condition", ""), "batch": a.get("batch", ""),
                        "generation": a.get("generation", ""), "agent": a["agent"], "puzzle": a["puzzle"], "set": a["set"],
                        "speakers": a["speakers"], "class": a["class"], "attempt": a["attempt"],
                        "response_status": a["response_status"], "answer_status": ans.get("status", ""), "passed": a["passed"],
                        "code": a["code"], "confidence": ans.get("confidence", ""), "proof_chars": len(ans.get("proof") or ""),
                        **{k: a["usage"].get(k) for k in ("input_tokens", "output_tokens", "reasoning_tokens", "cached_tokens")},
                        "estimate_usd": a["estimate"] / NANO, "charged_usd": a["charged"] / NANO, "seconds": a["seconds"]})
    text = "\n".join(lines)
    (out_dir / "SUMMARY.md").write_text("# Run summary\n\n" + text, encoding="utf-8")
    return text
