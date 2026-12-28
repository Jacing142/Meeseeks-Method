"""Independent document optimisers (one review each, ordinary agent, no flaw key, no clean guide).

R1: the starting document only. R2: the starting document plus a fixed, predeclared set of recorded experiences
(the group-1 episodes of the O and D arms of the same replication, all run on the unchanged starting document),
given as compact transcripts without the agents' reasoning or contributions.
"""
import re
from . import prompts
from .common import DOC_TOKEN_CAP, canonical, r1doc
from .model import parse_json
from .routing import env


def transcript(task, result):
    """Compact, factual record of one episode: task data, decisions, observations, verdict."""
    lines = [f"Task {task['id']}:", "Network and task: " + canonical(env.packet(task))]
    for e in result["events"]:
        if e.get("decision") == "MALFORMED":
            lines.append(f"Decision {e['n']}: unreadable.")
            continue
        lines.append(f"Decision {e['n']}: {e['decision']} {', '.join(e.get('links', []))}".rstrip())
        if e.get("observations"):
            lines += ["  " + x for x in env.render_observations(e["observations"], e.get("not_executed", []))]
        if e.get("submitted"):
            lines.append(f"  Checker: {'verified' if e['certified'] else 'not verified (' + e['check_code'] + ')'}.")
        if e.get("inability"):
            lines.append(f"  Inability report {e['inability']} by the controller.")
    verdict = "verified" if result["outcome"] == "verified" else f"unsuccessful ({result['close_reason']})"
    lines.append(f"Verdict: {verdict}.")
    return "\n".join(lines)


def to_doc(paragraphs, label):
    out = []
    for i, t in enumerate(paragraphs):
        t = re.sub(r"^\[\d+\]\s*", "", (t or "").strip())
        if t:
            out.append({"id": f"{label}-{i + 1:02d}", "text": t, "origin": []})
    return out


def optimise(meter, doc, phase, label, experiences=None):
    res = meter.call(prompts.optimiser_request(doc, experiences), phase, label)
    parsed = parse_json(res["text"]) if res["status"] == "completed" else None
    ok = isinstance(parsed, dict) and isinstance(parsed.get("paragraphs"), list) and all(isinstance(p, str) for p in parsed["paragraphs"])
    new = to_doc(parsed["paragraphs"], label) if ok else None
    if not new:
        ok, new = False, [dict(p) for p in doc]       # an unusable review leaves the document unchanged (recorded)
    size = r1doc.size(new)
    return {"label": label, "valid": ok, "doc": new, "tokens": size, "over_cap": size > DOC_TOKEN_CAP,
            "summary": (parsed or {}).get("summary"), "experiences": len(experiences or []),
            "response_status": res["status"], "usage": res["usage"], "charged": res["charged"],
            "estimate": res["estimate"], "seconds": res["seconds"], "call_id": res["call_id"],
            "input_bound": res["input_bound"], "transport_failures": res.get("transport_failures", []), "phase": phase}
