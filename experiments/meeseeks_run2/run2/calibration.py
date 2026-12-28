"""Calibration decision (registered before any paid call) and CALIBRATION.md.

Preflight (12 affected tasks, 6 per replication): stop before the main block if the clean guide passes fewer than
half (a sign the environment is too hard, not that the defects work).
Main decision (all 60 affected tasks, paired clean vs flawed, neutral one-shot format):
  pass if clean >= 70%, clean - flawed >= 20 points with the 95% CI lower bound > 0, and at least 4 of the 6
  flawed-guide interactive episodes contain an observation that contradicts the guide's prediction.
One bounded redesign on new cases is allowed if this fails; if it fails again, learning streams are not run.
"""
from . import analysis, publish

RULE = {"preflight_clean_min": 0.5, "clean_min": 0.70, "degradation_min": 0.20, "discovery_min": 4}


def metrics(run):
    rows = run.store.rows("calibration")
    by = {}
    for r in rows:
        by.setdefault(r["doc"], {})[f"{r['rep']}/{r['task']}"] = r["passed"]
    out = {"n": len(rows)}
    if "C" in by and "S" in by:
        out["overall"] = analysis.paired_binary(by["C"], by["S"])
        for rep in ("rep1", "rep2"):
            c = {k: v for k, v in by["C"].items() if k.startswith(rep)}
            s = {k: v for k, v in by["S"].items() if k.startswith(rep)}
            if c:
                out[rep] = analysis.paired_binary(c, s)
        cats = {}
        for r in rows:
            cats.setdefault(r["flaws"], {}).setdefault(r["doc"], {})[f"{r['rep']}/{r['task']}"] = r["passed"]
        out["by_flaw"] = {k: analysis.paired_binary(v.get("C", {}), v.get("S", {})) for k, v in cats.items()}
        out["truncated"] = sum(r["response_status"] == "truncated" for r in rows)
        out["restricted_in_plans"] = sum(bool(r["restricted_in_plan"]) for r in rows)
    disc = [e for e in run.store.rows("episode") if e.get("set") == "discovery"]
    out["discovery"] = [{"task": e["task"], "rep": e["rep"], "hits": run.discovery(e, e["rep"]), "outcome": e["outcome"]}
                        for e in disc]
    return out


def decision(m):
    o = m.get("overall")
    if not o:
        return "incomplete", "no paired results"
    if o["n"] <= 12:
        ok = o["rate_a"] >= RULE["preflight_clean_min"]
        return ("preflight passed" if ok else "preflight failed"), f"clean {o['rate_a']:.2f} on {o['n']} tasks"
    disc = sum(bool(d["hits"]) for d in m["discovery"])
    checks = {"clean competence": o["rate_a"] >= RULE["clean_min"],
              "degradation": o["effect"] >= RULE["degradation_min"] and o["ci"][0] > 0,
              "discovery opportunities": disc >= RULE["discovery_min"]}
    return ("passed" if all(checks.values()) else "failed"), checks


def report(run, out_dir):
    m = metrics(run)
    verdict, why = decision(m)
    lines = ["# Calibration", "", "Neutral one-shot route plans on affected tasks, clean guide (C) vs flawed starting guide (S),",
             "paired by task; plus flawed-guide interactive episodes (Ordinary prompt) for discovery opportunities.", "",
             f"**Decision: {verdict}** ({why}).", "", f"Rule: {RULE}", ""]
    if m.get("overall"):
        o = m["overall"]
        lines += [f"Overall: clean {o['rate_a']:.2f}, flawed {o['rate_b']:.2f}, difference {o['effect']:+.2f} "
                  f"(95% CI {o['ci']}), n = {o['n']}, discordant {o['discordant']}, McNemar p = {o['p']}.", "",
                  "| subset | n | clean | flawed | difference | 95% CI |", "|---|---|---|---|---|---|"]
        for k in ("rep1", "rep2"):
            if k in m:
                x = m[k]
                lines.append(f"| {k} | {x['n']} | {x['rate_a']:.2f} | {x['rate_b']:.2f} | {x['effect']:+.2f} | {x['ci']} |")
        for k, x in sorted(m["by_flaw"].items()):
            if x.get("n"):
                lines.append(f"| {k} | {x['n']} | {x['rate_a']:.2f} | {x['rate_b']:.2f} | {x['effect']:+.2f} | {x['ci']} |")
        lines += ["", f"Truncated answers: {m['truncated']}. Plans containing a restricted link: {m['restricted_in_plans']}.", ""]
        oc = publish.operating_characteristics(max(0.02, o["rate_b"]), max(0.5, o["rate_a"]), n=10_000)
        lines += ["## Publication rule: simulated P(publish)", "",
                  f"Affected-case baseline pass rate {o['rate_b']:.2f} (flawed), regression-case pass rate {o['rate_a']:.2f} (clean).", "",
                  "```", __import__("json").dumps(oc, indent=1), "```", ""]
    if m["discovery"]:
        lines += ["## Discovery opportunities (flawed guide, interactive)", "", "| rep | task | contradicting observations | outcome |",
                  "|---|---|---|---|"]
        lines += [f"| {d['rep']} | {d['task']} | {d['hits']} | {d['outcome']} |" for d in m["discovery"]]
    text = "\n".join(lines) + "\n"
    (out_dir / "CALIBRATION.md").write_text(text, encoding="utf-8")
    return text
