"""Lifecycle of one temporary agent (M, O, X or D) as a LangGraph graph. The controller owns every edge.

Knights and knaves:  answer -> check -> (verified) contribute(success) -> end
                                     -> (rejected, first) answer again
                                     -> (rejected, second) close unsuccessful -> contribute(failure) -> end
Routing:             decide -> controller -> (verified) contribute(success) -> end
                                         -> (closed: inability accepted or decision limit) contribute(failure) -> end
                                         -> otherwise decide again
After `end` no further call is made for the agent. Contributions are recorded, never applied here.
"""
from typing import Any, Optional, TypedDict
from langgraph.graph import END, START, StateGraph
from . import controller, prompts
from .common import r1checker, r1doc
from .model import parse_json


class EState(TypedDict, total=False):
    agent: str
    arm: str
    kind: str
    mode: str
    phase: str
    doc: list
    task: dict
    table: dict
    items: list
    attempt: int
    ctl: dict
    events: list
    records: list
    outcome: str
    close_reason: Optional[str]
    last_text: str
    pending: list
    contribution: Optional[dict]
    meter: Any


def call_record(state, res, kind, n, parsed):
    return {"agent": state["agent"], "arm": state["arm"], "task": state["task"]["id"], "call": kind, "n": n,
            "phase": state["phase"], "response_status": res["status"], "text": res["text"], "parsed": parsed,
            "usage": res["usage"], "charged": res["charged"], "estimate": res["estimate"], "seconds": res["seconds"],
            "call_id": res["call_id"], "input_bound": res["input_bound"], "service_tier": res.get("service_tier"),
            "transport_failures": res.get("transport_failures", [])}


def _begin(state):
    task = state["task"]
    user = prompts.kk_task(task["packet"]) if state["kind"] == "kk" else prompts.route_task(task)
    items = [prompts.system(state["arm"], state["kind"], state["doc"]), {"role": "user", "content": user}]
    return {"items": items, "attempt": 0, "records": [], "events": [], "outcome": "", "close_reason": None,
            "pending": [], "ctl": controller.initial(task) if state["kind"] == "route" else None}


def _answer(state):
    n = state["attempt"] + 1
    res = state["meter"].call(prompts.kk_answer_request(state["items"]), state["phase"], state["arm"])
    answer = parse_json(res["text"]) if res["status"] == "completed" else None
    passed, code = r1checker.check(state["task"]["packet"], answer)
    rec = call_record(state, res, "answer", n, answer) | {"passed": passed, "code": code}
    items = state["items"]
    if not passed and n == 1:
        items = items + [{"role": "user", "content": prompts.KK_REJECTED + "\n\n" + res["text"]}]
    return {"attempt": n, "records": state["records"] + [rec], "last_text": res["text"], "items": items,
            "outcome": "verified" if passed else "rejected"}


def _after_answer(state):
    if state["outcome"] == "verified":
        return "contribute"
    return "answer" if state["attempt"] == 1 else "close"


def _close_kk(state):
    return {"outcome": "unsuccessful", "close_reason": "rejected_twice"}


def _decide(state):
    ctl = state["ctl"]
    res = state["meter"].call(prompts.decision_request(state["items"]), state["phase"], state["arm"])
    decision = parse_json(res["text"]) if res["status"] == "completed" else None
    new_ctl, out = controller.apply(state["task"], state["table"], ctl, decision, res["status"])
    rec = call_record(state, res, "decision", new_ctl["decisions"], decision)
    events = state["events"] + [out["event"]]
    said = {"role": "assistant", "content": res["text"] or "(no readable decision)"}
    if out["verified"] or out["closed"]:
        return {"ctl": new_ctl, "events": events, "records": state["records"] + [rec], "last_text": res["text"],
                "items": state["items"] + [said], "pending": out["lines"],
                "outcome": "verified" if out["verified"] else "unsuccessful", "close_reason": out["closed"]}
    obs = {"role": "user", "content": controller.observation_text(new_ctl["decisions"], out["lines"])}
    return {"ctl": new_ctl, "events": events, "records": state["records"] + [rec], "last_text": res["text"],
            "items": state["items"] + [said, obs]}


def _after_decide(state):
    return "contribute" if state["outcome"] in ("verified", "unsuccessful") else "decide"


def _contribute(state):
    kind = "success" if state["outcome"] == "verified" else "failure"
    if state["kind"] == "kk":
        head = "Checker: verified." if kind == "success" else "Checker: rejected."
        items = state["items"] + [{"role": "assistant", "content": state["last_text"] or "(no readable answer)"}]
    else:
        head = controller.observation_text(state["ctl"]["decisions"], state["pending"])
        items = state["items"]
    items = items + [{"role": "user", "content": head + "\n\n" + prompts.contribution_prompt(kind)}]
    res = state["meter"].call(prompts.contribution_request(items, state["kind"]), state["phase"] + "/contribution",
                              state["arm"])
    c = parse_json(res["text"]) if res["status"] == "completed" else None
    error = None
    try:
        if c is None:
            raise r1doc.InvalidContribution("unparseable contribution")
        r1doc.apply(state["doc"], c)
    except r1doc.InvalidContribution as exc:
        error = str(exc)
    rec = call_record(state, res, "contribution", 0, c) | {"kind": kind, "contribution": c, "valid": error is None,
                                                           "error": error, "mode": state["mode"]}
    return {"contribution": rec, "records": state["records"] + [rec]}


def _end(state):
    return {"outcome": "verified" if state["outcome"] == "verified" else "unsuccessful",
            "close_reason": state.get("close_reason") or ("verified" if state["outcome"] == "verified" else None)}


def build():
    g = StateGraph(EState)
    for name, fn in (("begin", _begin), ("answer", _answer), ("close", _close_kk), ("decide", _decide),
                     ("contribute", _contribute), ("end", _end)):
        g.add_node(name, fn)
    g.add_edge(START, "begin")
    g.add_conditional_edges("begin", lambda s: "answer" if s["kind"] == "kk" else "decide",
                            {"answer": "answer", "decide": "decide"})
    g.add_conditional_edges("answer", _after_answer, {"answer": "answer", "contribute": "contribute", "close": "close"})
    g.add_edge("close", "contribute")
    g.add_conditional_edges("decide", _after_decide, {"decide": "decide", "contribute": "contribute"})
    g.add_edge("contribute", "end")
    g.add_edge("end", END)
    return g.compile()


GRAPH = build()


def run_agent(meter, agent, arm, kind, doc, task, phase, mode="stream", table=None):
    """Create one temporary agent, run it to termination and return its records. The agent is then discarded."""
    out = GRAPH.invoke({"agent": agent, "arm": arm, "kind": kind, "mode": mode, "phase": phase, "doc": doc,
                        "task": task, "table": table, "meter": meter, "contribution": None},
                       {"recursion_limit": 64})
    result = {"agent": agent, "arm": arm, "task": task["id"], "kind": kind, "mode": mode, "outcome": out["outcome"],
              "close_reason": out["close_reason"], "calls": out["records"], "contribution": out.get("contribution")}
    if kind == "kk":
        result["first_attempt"] = out["records"][0]["passed"]
        result["attempts"] = sum(r["call"] == "answer" for r in out["records"])
    else:
        result["events"] = out["events"]
        result["summary"] = controller.summarise(task, out["events"], out["outcome"], out["close_reason"])
    return result
