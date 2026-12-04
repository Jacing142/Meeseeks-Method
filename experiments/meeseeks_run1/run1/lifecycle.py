"""M and O lifecycle as a LangGraph graph. The controller owns every edge; the model only answers.

create -> attempt -> check -> verified: contribute -> end
                           -> rejected (first): attempt again
                           -> rejected (second): end (failure, no contribution)
After `end` no further call is ever made for that agent.
Modes: "stream" (retry + contribution), "final" (retry, no contribution), "check" (first attempt only).
"""
from typing import Any, Optional, TypedDict
from langgraph.graph import END, START, StateGraph
from . import prompts
from .checker import check
from .document import InvalidContribution, apply
from .model import parse_json


class AgentState(TypedDict, total=False):
    agent: str
    arm: str
    mode: str
    phase: str
    doc: list
    puzzle: dict
    attempt: int
    records: list
    last_text: str
    outcome: str
    contribution: Optional[dict]
    meter: Any


def _attempt(state):
    n = state.get("attempt", 0) + 1
    p = state["puzzle"]
    items = prompts.agent_start(state["arm"], state["doc"], p["packet"])
    if n == 2:
        items = items + prompts.retry_items(state["last_text"])
    res = state["meter"].call(prompts.answer_request(items), state["phase"], state["arm"])
    answer = parse_json(res["text"]) if res["status"] == "completed" else None
    passed, code = check(p["packet"], answer)
    rec = {"agent": state["agent"], "arm": state["arm"], "mode": state["mode"], "phase": state["phase"],
           "puzzle": p["id"], "set": p["set"], "speakers": p["speakers"], "class": p["class"], "attempt": n,
           "response_status": res["status"], "text": res["text"], "answer": answer, "passed": passed, "code": code,
           "usage": res["usage"], "charged": res["charged"], "estimate": res["estimate"], "seconds": res["seconds"],
           "call_id": res["call_id"], "input_bound": res["input_bound"],
           "transport_failures": res.get("transport_failures", [])}
    return {"attempt": n, "records": state.get("records", []) + [rec], "last_text": res["text"],
            "outcome": "verified" if passed else "rejected"}


def _after_attempt(state):
    if state["outcome"] == "verified":
        return "contribute" if state["mode"] == "stream" else "end"
    if state["attempt"] == 1 and state["mode"] != "check":
        return "attempt"
    return "end"


def _contribute(state):
    p = state["puzzle"]
    items = prompts.agent_start(state["arm"], state["doc"], p["packet"])
    if state["attempt"] == 2:
        items = items + prompts.retry_items(state["records"][-2]["text"])
    res = state["meter"].call(prompts.contribution_request(items, state["arm"], state["last_text"]),
                              state["phase"] + ":contribution", state["arm"])
    c = parse_json(res["text"]) if res["status"] == "completed" else None
    error = None
    try:
        if c is None:
            raise InvalidContribution("unparseable contribution")
        apply(state["doc"], c)
    except InvalidContribution as exc:
        error = str(exc)
    rec = {"agent": state["agent"], "arm": state["arm"], "puzzle": p["id"], "contribution": c, "valid": error is None,
           "error": error, "text": res["text"], "response_status": res["status"], "usage": res["usage"],
           "charged": res["charged"], "estimate": res["estimate"], "seconds": res["seconds"], "call_id": res["call_id"],
           "transport_failures": res.get("transport_failures", [])}
    return {"contribution": rec}


def _end(state):
    return {"outcome": ("verified" if state["outcome"] == "verified" else "failed")}


def build():
    g = StateGraph(AgentState)
    g.add_node("attempt", _attempt)
    g.add_node("contribute", _contribute)
    g.add_node("end", _end)
    g.add_edge(START, "attempt")
    g.add_conditional_edges("attempt", _after_attempt, {"attempt": "attempt", "contribute": "contribute", "end": "end"})
    g.add_edge("contribute", "end")
    g.add_edge("end", END)
    return g.compile()


GRAPH = build()


def run_agent(meter, agent, arm, doc, puzzle, mode, phase):
    """Create one agent, run it to termination and return its records. The agent object is then discarded."""
    out = GRAPH.invoke({"agent": agent, "arm": arm, "mode": mode, "phase": phase, "doc": doc, "puzzle": puzzle,
                        "attempt": 0, "records": [], "contribution": None, "meter": meter})
    return {"agent": agent, "arm": arm, "puzzle": puzzle["id"], "outcome": out["outcome"],
            "first_attempt": out["records"][0]["passed"], "attempts": out["records"], "contribution": out.get("contribution")}
