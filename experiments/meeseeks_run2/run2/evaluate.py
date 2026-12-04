"""One-shot document evaluation under the common neutral prompt (calibration, publication checks, final
document test). Scored deterministically by the simulator: a legal route that ends at the goal, or a correct
inability report. Truncated and unreadable answers are recorded separately from wrong answers."""
from . import prompts
from .model import parse_json
from .routing import env


def plan_case(meter, guide, task, table, phase, label, context=None):
    res = meter.call(prompts.plan_request(guide, task), phase, label)
    parsed = parse_json(res["text"]) if res["status"] == "completed" else None
    if isinstance(parsed, dict) and parsed.get("result") in ("ROUTE", "INABILITY") and isinstance(parsed.get("links"), list):
        passed, code, details = env.score_plan(task, table, parsed["result"], parsed["links"])
    else:
        passed, code, details = False, ("TRUNCATED" if res["status"] == "truncated" else "MALFORMED"), {"restricted_in_plan": []}
    return {"label": label, "task": task["id"], "category": task["category"], "solvable": task["labels"]["solvable"],
            "passed": passed, "code": code, "result": (parsed or {}).get("result"), "links": (parsed or {}).get("links"),
            "restricted_in_plan": details.get("restricted_in_plan", []), "response_status": res["status"],
            "usage": res["usage"], "charged": res["charged"], "estimate": res["estimate"], "seconds": res["seconds"],
            "call_id": res["call_id"], "input_bound": res["input_bound"], "service_tier": res.get("service_tier"),
            "transport_failures": res.get("transport_failures", []), "phase": phase, **(context or {})}
