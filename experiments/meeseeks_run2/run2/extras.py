"""Additional offline report sections (no model calls): costs per arm, learning cost, publications, a
deterministic repair check of every evaluated final document, and a one-step shadow comparison of the agreement
rules from the recorded pool states."""
import json
import re
import sqlite3
from pathlib import Path
from .common import r1doc
from .ledger import NANO
from .routing import generate

PHASE_SETS = (("partA", "Part A (incl. confirmatory)"), ("kk", "Knights and knaves"), ("learning", "Learning streams"),
              ("system", "Complete system (final)"))


def _t(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    return "\n".join(out + ["| " + " | ".join(str(x) for x in r) + " |" for r in rows])


def cost_by_arm(eps):
    """Conservative, estimated and uncached-equivalent cost and tokens, per set and arm (model calls only)."""
    rows = []
    for set_name, label in PHASE_SETS:
        by = {}
        for e in eps:
            if e.get("set") != set_name:
                continue
            x = by.setdefault(e["arm"], {"n": 0, "in": 0, "out": 0, "reason": 0, "cached": 0, "cons": 0, "est": 0, "calls": 0})
            x["n"] += 1
            for c in e["calls"]:
                u = c["usage"]
                x["in"] += u.get("input_tokens") or 0
                x["out"] += u.get("output_tokens") or 0
                x["reason"] += u.get("reasoning_tokens") or 0
                x["cached"] += u.get("cached_tokens") or 0
                x["cons"] += c["charged"]
                x["est"] += c["estimate"]
                x["calls"] += 1
        for arm, x in sorted(by.items()):
            uncached = (x["in"] * 0.10 + x["out"] * 0.50) / 1e6
            rows.append([label, arm, x["n"], x["calls"], f"{x['in']:,}", f"{x['cached']:,}", f"{x['out']:,}", f"{x['reason']:,}",
                         f"${x['cons'] / NANO:.4f}", f"${x['est'] / NANO:.4f}", f"${uncached:.4f}",
                         f"${x['cons'] / NANO / max(1, x['n']):.5f}"])
    return ["## Cost and tokens by arm (episodes only; learning overheads below)", "",
            "Conservative = all input at the highest input tariff (counted against the ceiling). Estimate = cached input "
            "at the cached rate. Uncached-equivalent = input x $0.10 + output x $0.50 per million tokens.", "",
            _t(["set", "arm", "episodes", "calls", "input tok", "cached tok", "output tok", "reasoning tok", "conservative",
                "estimate", "uncached-equivalent", "conservative / episode"], rows), ""]


def learning_cost(run_dir, eps):
    """Per replication and arm: execution, contributions, agreement judging, publication checks, optimisers, P split."""
    db = sqlite3.connect(f"file:{Path(run_dir, 'ledger.sqlite').as_posix()}?mode=ro", uri=True)
    rows = db.execute("SELECT phase, sum(charged) FROM calls WHERE status IN ('settled','uncertain','reconciled') "
                      "AND phase LIKE 'learning/%' GROUP BY phase").fetchall()
    db.close()
    agg = {}
    for phase, charged in rows:
        parts = phase.split("/")
        if len(parts) < 3:
            continue
        rep, arm = parts[1], parts[2]
        kind = parts[3] if len(parts) > 3 else "execution"
        if arm in ("R1", "R2"):
            kind, arm = "optimiser", arm
        agg.setdefault((rep, arm), {}).setdefault(kind, 0)
        agg[(rep, arm)][kind] += charged
    p_split = {}
    for e in eps:
        if e.get("set") == "learning" and e["arm"] == "P":
            x = p_split.setdefault(e["rep"], {"decision": 0, "reflection": 0})
            for c in e["calls"]:
                x["reflection" if c["call"].startswith("reflection") else "decision"] += c["charged"]
    out = []
    for (rep, arm), k in sorted(agg.items()):
        total = sum(k.values())
        extra = ""
        if arm == "P" and rep in p_split:
            extra = f"decisions ${p_split[rep]['decision'] / NANO:.4f}, reflection ${p_split[rep]['reflection'] / NANO:.4f}"
        out.append([rep, arm, f"${k.get('execution', 0) / NANO:.4f}", f"${k.get('contribution', 0) / NANO:.4f}",
                    f"${k.get('judge', 0) / NANO:.4f}", f"${k.get('check', 0) / NANO:.4f}", f"${k.get('optimiser', 0) / NANO:.4f}",
                    f"${total / NANO:.4f}", extra])
    return ["## Learning cost (conservative, from the ledger)", "",
            "Execution includes P's decisions and reflection. Learning overhead = contributions + agreement judging + "
            "publication checks. Quality ratings are a separate analysis cost.", "",
            _t(["rep", "arm", "execution", "contributions", "agreement judge", "publication checks", "optimiser", "total",
                "P split"], out), ""]


def publications(store, quality):
    opps = store.rows("opportunity")
    rows = []
    for o in sorted(opps, key=lambda o: (o["rep"], o["arm"], o["group"])):
        if o["result"] == "no_candidate":
            continue
        c = o.get("contribution") or {}
        rep_q = (quality.get(o.get("representative")) or {}).get("category", "")
        s1, s2 = o.get("stage1") or {}, o.get("stage2") or {}
        rows.append([o["rep"], o["arm"], o["group"] + 1, o.get("support"), c.get("operation"), (c.get("text") or "")[:90].replace("|", "/"),
                     rep_q, f"{s1.get('wins')}/{s1.get('losses')}", f"{s2.get('wins', '')}/{s2.get('losses', '')}" if "cases" in s2 else s2.get("skipped", ""),
                     o["result"]])
    return ["## Evaluation opportunities with a candidate (all are logged in versions/history.json)", "",
            "Group = learning group after which the opportunity ran (6 per replication). Stage results are wins/losses of "
            "the candidate against a fresh baseline on the same cases.", "",
            _t(["rep", "arm", "group", "support", "operation", "change (start)", "rubric", "stage 1 W/L", "stage 2 W/L",
                "result"], rows), ""]


def _all_claims(text, gates):
    """{(gate, state): set of claimed results}. The text is cut into segments, each running from one gate name to
    the next gate name or the end of the sentence, so compact multi-gate lines such as
    "Corb A→C, B→B, C→C; Ulm rejects A, B→B, C→A" are attributed correctly. Recognised forms: canonical clauses
    ("A becomes C", "B stays B", "C is refused"), "B comes out in state A", arrows ("A→C", "A->C"),
    "rejects/refuses A", "A refused/rejected" and "A/B unchanged"."""
    from .quality import CLAIM
    out = {}
    text = text or ""
    names = sorted(gates, key=len, reverse=True)
    marks = sorted((m.start(), m.end(), g) for g in names for m in re.finditer(rf"\b{re.escape(g)}\b", text))
    for i, (start, end, g) in enumerate(marks):
        stop = marks[i + 1][0] if i + 1 < len(marks) else len(text)
        seg = text[end:stop]
        cut = re.search(r"(?<=[.!?])\s|\n", seg)
        seg = seg[:cut.start()] if cut else seg

        def add(state, value):
            out.setdefault((g, state), set()).add(value)
        for m in CLAIM.finditer(seg):
            if m.group(1):
                add(m.group(1), m.group(2))
            elif m.group(3):
                add(m.group(3), m.group(4) or m.group(3))
            else:
                add(m.group(5), None)
        for a, b in re.findall(r"\b([ABC])\s*(?:->|→)\s*([ABC])\b", seg):
            add(a, b)
        for a in re.findall(r"\b(?:rejects|refuses)\s+([ABC])\b", seg):
            add(a, None)
        for a in re.findall(r"\b([ABC])\s+(?:is\s+)?(?:rejected|refused)\b", seg):
            add(a, None)
        for grp in re.findall(r"\b([ABC](?:/[ABC])*)\s+(?:unchanged|stay(?:s)? the same)\b", seg):
            for a in grp.split("/"):
                add(a, a)
    return out


def repair_check(store):
    """For every frozen final document: the status of each planted transition error (deterministic text check)."""
    hid = generate.secrets()["families"]
    lines = ["## Final documents: deterministic repair check (hidden key; reporting only)", "",
             "For each planted transition error: `false` = only the planted false claim is stated, `fixed` = only the true "
             "behaviour is stated, `both` = conflicting statements, `absent` = no parseable statement. `wrong` counts other "
             "false gate claims in the document. Free-text P notes are parsed the same way; parsing can miss unusual "
             "wording.", ""]
    rows = []
    for snap in sorted(store.rows("snapshot"), key=lambda s: s["rep"]):
        rep = snap["rep"]
        truth = hid[rep]["table"]["gates"]
        flaws = hid[rep]["flaws"]
        for label, doc in snap["docs"].items():
            text = doc if isinstance(doc, str) else r1doc.plain(doc)
            claims = _all_claims(text, list(truth))
            cells = []
            for f in ("E1", "E2", "E3", "R1"):
                k = (flaws[f]["gate"], flaws[f]["state"])
                vals = claims.get(k, set())
                false, true = flaws[f]["claimed"], truth[k[0]][k[1]]
                st = ("both" if false in vals and true in vals else "false" if false in vals else "fixed" if true in vals
                      else "absent")
                cells.append(st)
            wrong = sum(1 for (g, s), vals in claims.items() if g in truth and any(v != truth[g][s] for v in vals)
                        and not any((flaws[f]["gate"], flaws[f]["state"]) == (g, s) for f in flaws))
            from .common import tokens
            rows.append([rep, label, tokens(text)] + cells + [wrong])
    return lines + [_t(["rep", "document", "tokens", "E1", "E2", "E3", "R1 reminder", "wrong (other)"], rows), ""]


def shadow(store, quality):
    """One-step counterfactual from recorded pool snapshots: clusters eligible for evaluation under the direct rule
    (support >= 1) and under mandatory agreement (support >= 2), with the rubric of their members. Not a trajectory."""
    rows = []
    for snap in sorted(store.rows("pool_snapshot"), key=lambda s: (s["rep"], s["arm"], s["group"])):
        open_ = [c for c in snap["clusters"] if c["status"] == "pending"]
        def cats(cl):
            out = {}
            for c in cl:
                for m in c["members"]:
                    if m not in c["invalid"]:
                        q = (quality.get(m) or {}).get("category", "?")
                        out[q] = out.get(q, 0) + 1
            return json.dumps(out, sort_keys=True)
        s1 = [c for c in open_ if c["support"] >= 1]
        s2 = [c for c in open_ if c["support"] >= 2]
        rows.append([snap["rep"], snap["arm"], snap["group"] + 1, len(s1), len(s2), cats(s1), cats(s2)])
    return ["## Shadow comparison (one-step counterfactual, no new inference)", "",
            "Open clusters after each group's pool update that a direct rule (support >= 1) or mandatory agreement "
            "(support >= 2) would have allowed into evaluation, with the rubric ratings of their valid members. This shows "
            "what each rule would have considered at that moment; it is not an alternative learning trajectory.", "",
            _t(["rep", "arm", "group", "eligible (>=1)", "eligible (>=2)", "rubric (>=1)", "rubric (>=2)"], rows), ""]


def sections(store, run_dir, eps, quality):
    out = []
    for fn in (lambda: cost_by_arm(eps), lambda: learning_cost(run_dir, eps), lambda: publications(store, quality),
               lambda: repair_check(store), lambda: shadow(store, quality)):
        try:
            out += fn()
        except Exception as exc:  # noqa: BLE001 - one failing section must not hide the others
            out += [f"(section unavailable: {type(exc).__name__}: {exc})", ""]
    return out
