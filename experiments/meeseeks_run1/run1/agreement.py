"""Group contributions from one batch (same frozen document) and find candidates.

Exact normalised matches and NOTHING group without a model call. Otherwise an AI judge compares the two
proposed changes only (never the agents' reasons) and answers same/different. Every judgement is returned.
"""
from . import prompts
from .document import apply, change_key, describe, size
from .model import parse_json


def judge(meter, arm, doc, a, b):
    """Return (same: bool, record). An unparseable verdict counts as 'different'."""
    da, db = describe(doc, a), describe(doc, b)
    res = meter.call(prompts.judge_request(da, db), "judge", arm)
    verdict = (parse_json(res["text"]) or {}).get("verdict") if res["status"] == "completed" else None
    return verdict == "same", {"change_a": da, "change_b": db, "verdict": verdict, "usage": res["usage"],
                               "charged": res["charged"], "estimate": res["estimate"], "call_id": res["call_id"]}


def group(doc, contributions, same_fn):
    """contributions: [{agent, contribution}] from successful agents with valid contributions.
    same_fn(a, b) -> (bool, record). Returns (groups, judgements)."""
    groups, judgements = [], []
    for item in contributions:
        c = item["contribution"]
        placed = False
        for g in groups:
            rep = g["members"][0]["contribution"]
            if (c["operation"] == "NOTHING") != (rep["operation"] == "NOTHING"):
                continue
            if c["operation"] == "NOTHING" or change_key(doc, c) == change_key(doc, rep):
                g["members"].append(item)
                g["how"].append("exact")
                placed = True
                break
            same, rec = same_fn(rep, c)
            judgements.append({**rec, "agents": [g["members"][0]["agent"], item["agent"]]})
            if same:
                g["members"].append(item)
                g["how"].append("judge")
                placed = True
                break
        if not placed:
            groups.append({"members": [item], "how": ["first"]})
    return groups, judgements


def candidates(doc, groups):
    """Groups with 2+ agreeing agents and a real change. Representative = member giving the shortest doc.
    Ordered by agreement (desc), then resulting doc size (asc)."""
    out, nothing_agreed = [], False
    for g in groups:
        if len(g["members"]) < 2:
            continue
        if g["members"][0]["contribution"]["operation"] == "NOTHING":
            nothing_agreed = True
            continue
        options = []
        for m in g["members"]:
            new = apply(doc, m["contribution"])
            options.append((size(new), m["agent"], m, new))
        tok, _, rep, new = min(options, key=lambda x: (x[0], x[1]))
        out.append({"agreement": len(g["members"]), "agents": [m["agent"] for m in g["members"]],
                    "how": g["how"], "representative": rep["agent"], "contribution": rep["contribution"],
                    "doc": new, "tokens": tok})
    out.sort(key=lambda c: (-c["agreement"], c["tokens"]))
    return out, nothing_agreed
