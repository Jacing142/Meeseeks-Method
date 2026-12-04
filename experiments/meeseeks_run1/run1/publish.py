"""Automatic publication rule (M and O). At most one publication per batch.

Candidates are tried in order (agreement desc, resulting size asc). A candidate is published when the
resulting document is within the token cap and no check-set puzzle that passes on the current version
fails on the candidate (first attempt only, same arm prompt). No human approval is involved.
"""
from .common import DOC_TOKEN_CAP


def choose(cands, baseline_fn, check_fn, cap=DOC_TOKEN_CAP, decided=None, on_decision=None):
    """baseline_fn() -> {puzzle: passed} for the current version (cached by the caller).
    check_fn(doc, index) -> {puzzle: passed} for candidate `index` (a copy of the document).
    decided: {index: record} already decided before an interruption (not re-checked).
    on_decision(index, record) persists each decision as soon as it is made.
    Returns (published candidate or None, records)."""
    decided, records = decided or {}, []
    for i, cand in enumerate(cands):
        if i in decided:
            rec = decided[i]
            records.append(rec)
            if rec["result"] == "published":
                return cand, records
            continue
        rec = {"candidate_index": i, "agents": cand["agents"], "agreement": cand["agreement"], "tokens": cand["tokens"],
               "contribution": cand["contribution"]}
        if cand["tokens"] > cap:
            rec["result"] = "over_cap"
        else:
            base = baseline_fn()
            new = check_fn(cand["doc"], i)
            regressions = sorted(p for p, ok in base.items() if ok and not new.get(p))
            rec.update(baseline=base, check=new, regressions=regressions,
                       result="regression" if regressions else "published")
        if on_decision:
            on_decision(i, rec)
        records.append(rec)
        if rec["result"] == "published":
            return cand, records
    return None, records
