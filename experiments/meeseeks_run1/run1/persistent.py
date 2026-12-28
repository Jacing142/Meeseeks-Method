"""Persistent arm P: one LangGraph thread across all puzzles, with three self-managed memory tools.

Per puzzle: begin (task message joins history) -> attempt (tool loop, up to CALLS_PER_ATTEMPT calls)
-> verdict (fixed checker text joins history) -> attempt again once, or finish.
History keeps user messages, tool calls/outputs and answers. Encrypted reasoning items are replayed only
within one attempt. The controller truncates the oldest raw messages only above TRUNCATE_AT input tokens,
and logs every truncation.
"""
import copy
import json
from typing import Any, TypedDict
from langgraph.graph import END, START, StateGraph
from . import prompts
from .checker import FINAL_REJECTED, REJECTED, VERIFIED, check
from .common import DOC_TOKEN_CAP, tokens
from .model import parse_json

CALLS_PER_ATTEMPT = 4
TRUNCATE_AT = 900_000


class PState(TypedDict, total=False):
    instructions: str
    notes: list
    next_note: int
    history: list
    log: list
    puzzle: dict
    phase: str
    tools: bool
    attempt: int
    outcome: str
    last_text: str
    records: list
    rt: Any


class Runtime:
    """Non-persisted runtime handles (meter, counters, budget hooks)."""
    def __init__(self, meter, count_input, extra_for_call=lambda: 0, truncate_at=TRUNCATE_AT, on_state=None):
        self.meter, self.count_input, self.extra_for_call = meter, count_input, extra_for_call
        self.truncate_at, self.on_state = truncate_at, on_state or (lambda s: None)


RUNTIME = {}


def _rt(state):
    return state.get("rt") or RUNTIME[state["phase"].split(":")[0]]


def _begin(state):
    history = state["history"] + [{"role": "user", "content": prompts.task_message(state["puzzle"]["packet"])}]
    return {"history": history, "attempt": 0, "records": [], "outcome": "", "last_text": ""}


def _tool(state, name, args):
    """Execute one memory tool. Returns (output text, updated fields)."""
    if name == "update_instructions":
        text = args.get("new_text", "")
        if not isinstance(text, str) or not text.strip():
            return "error: new_text must be non-empty", {}
        if tokens(text) > DOC_TOKEN_CAP:
            return f"error: instructions exceed {DOC_TOKEN_CAP} tokens; not updated", {}
        return "ok: instructions replaced", {"instructions": text}
    if name == "save_note":
        text = args.get("text", "")
        if not isinstance(text, str) or not text.strip():
            return "error: text must be non-empty", {}
        nid = f"n{state['next_note']}"
        return f"ok: saved as {nid}", {"notes": state["notes"] + [{"id": nid, "text": text}], "next_note": state["next_note"] + 1}
    if name == "delete_note":
        nid = args.get("id")
        if not any(n["id"] == nid for n in state["notes"]):
            return "error: no such note", {}
        return "ok: deleted", {"notes": [n for n in state["notes"] if n["id"] != nid]}
    return "error: unknown tool", {}


def _persistable(item):
    if item.get("type") == "function_call":
        return {"type": "function_call", "call_id": item["call_id"], "name": item["name"], "arguments": item["arguments"]}
    return None


def _truncate(state, rt, request_builder):
    """Last resort: drop the oldest raw history messages (keeping tool call/output pairs together)."""
    history, log = list(state["history"]), list(state["log"])
    count = rt.count_input(request_builder(history))
    while count > rt.truncate_at and len(history) > 1:
        drop = 1
        if history[0].get("type") == "function_call":
            drop = 2 if len(history) > 1 and history[1].get("type") == "function_call_output" else 1
        removed = history[:drop]
        history = history[drop:]
        before, count = count, rt.count_input(request_builder(history))
        log.append({"event": "truncation", "puzzle": state["puzzle"]["id"], "removed_items": len(removed),
                    "tokens_before": before, "tokens_after": count})
    return history, log


def _attempt(state):
    rt = _rt(state)
    n = state["attempt"] + 1
    fields = {k: state[k] for k in ("instructions", "notes", "next_note", "history", "log")}
    turn, persist, calls, text, status, usage_list, tool_events = [], [], 0, "", "no_answer", [], []
    while calls < CALLS_PER_ATTEMPT:
        # `turn` holds this attempt's replayable items in order (reasoning, call, output); `persist` the
        # stripped call/output items that join the long-lived history.
        def build(history):
            return prompts.p_request(fields["instructions"], fields["notes"], history + turn, state["tools"])
        if rt.count_input(build(fields["history"])) > rt.truncate_at:
            fields["history"], fields["log"] = _truncate({**state, **fields}, rt, build)
        rt.on_state({**fields, "history": fields["history"] + persist})
        res = rt.meter.call(build(fields["history"]), state["phase"], "P", extra=rt.extra_for_call())
        calls += 1
        usage_list.append({"call_id": res["call_id"], "usage": res["usage"], "charged": res["charged"],
                           "estimate": res["estimate"], "seconds": res["seconds"], "input_bound": res["input_bound"],
                           "status": res["status"], "transport_failures": res.get("transport_failures", [])})
        fcalls = [i for i in res["items"] if i.get("type") == "function_call"]
        if fcalls and state["tools"]:
            turn += [i for i in res["items"] if i.get("type") in ("reasoning", "function_call")]
            for fc in fcalls:
                try:
                    args = json.loads(fc.get("arguments") or "{}")
                except ValueError:
                    args = {}
                args = args if isinstance(args, dict) else {}
                output, update = _tool({**state, **fields}, fc.get("name"), args)
                fields.update(update)
                out_item = {"type": "function_call_output", "call_id": fc["call_id"], "output": output}
                turn.append(out_item)
                persist += [_persistable(fc), out_item]
                tool_events.append({"puzzle": state["puzzle"]["id"], "attempt": n, "tool": fc.get("name"),
                                    "arguments": args, "output": output})
            continue
        text, status = res["text"], res["status"]
        break
    answer = parse_json(text) if status == "completed" else None
    passed, code = check(state["puzzle"]["packet"], answer)
    fields["history"] = fields["history"] + persist + ([{"role": "assistant", "content": text}] if text else [])
    p = state["puzzle"]
    rec = {"agent": "P", "arm": "P", "mode": "stream" if state["tools"] else "final", "phase": state["phase"],
           "puzzle": p["id"], "set": p["set"], "speakers": p["speakers"], "class": p["class"], "attempt": n,
           "response_status": status, "text": text, "answer": answer, "passed": passed, "code": code,
           "calls": usage_list, "tool_events": tool_events,
           "usage": {k: sum((u["usage"].get(k) or 0) for u in usage_list)
                     for k in ("input_tokens", "output_tokens", "reasoning_tokens", "cached_tokens")},
           "charged": sum(u["charged"] for u in usage_list), "estimate": sum(u["estimate"] for u in usage_list),
           "seconds": round(sum(u["seconds"] for u in usage_list), 3)}
    fields["log"] = fields["log"] + [{"event": "tool", **e} for e in tool_events]
    rt.on_state(fields)
    return {**fields, "attempt": n, "records": state["records"] + [rec], "last_text": text,
            "outcome": "verified" if passed else "rejected"}


def _verdict(state):
    if state["outcome"] == "verified":
        msg = VERIFIED
    elif state["attempt"] == 1:
        msg = REJECTED + "\n\n" + state["last_text"]
    else:
        msg = FINAL_REJECTED
    return {"history": state["history"] + [{"role": "user", "content": msg}]}


def _route(state):
    return "attempt" if state["outcome"] == "rejected" and state["attempt"] == 1 else "done"


def _done(state):
    return {"outcome": "verified" if state["outcome"] == "verified" else "failed"}


def build(checkpointer=None):
    g = StateGraph(PState)
    g.add_node("begin", _begin)
    g.add_node("attempt", _attempt)
    g.add_node("verdict", _verdict)
    g.add_node("done", _done)
    g.add_edge(START, "begin")
    g.add_edge("begin", "attempt")
    g.add_edge("attempt", "verdict")
    g.add_conditional_edges("verdict", _route, {"attempt": "attempt", "done": "done"})
    g.add_edge("done", END)
    return g.compile(checkpointer=checkpointer)


def initial(instructions):
    return {"instructions": instructions, "notes": [], "next_note": 1, "history": [], "log": []}


class Persistent:
    """The stream agent: one thread ('P') in a SQLite checkpoint."""
    THREAD = {"configurable": {"thread_id": "P"}}

    def __init__(self, path, runtime, instructions):
        import sqlite3
        from langgraph.checkpoint.sqlite import SqliteSaver
        self.conn = sqlite3.connect(str(path), check_same_thread=False)
        self.graph = build(SqliteSaver(self.conn))
        RUNTIME["stream"] = runtime
        if not self.state():
            self.graph.update_state(self.THREAD, initial(instructions), as_node="done")

    def state(self):
        snap = self.graph.get_state(self.THREAD)
        return dict(snap.values) if snap and snap.values else {}

    def memory(self):
        s = self.state()
        return {k: s[k] for k in ("instructions", "notes", "next_note", "history", "log")}

    def run(self, puzzle):
        snap = self.graph.get_state(self.THREAD)
        if snap.next and (snap.values.get("puzzle") or {}).get("id") == puzzle["id"]:
            # Interrupted mid-puzzle: continue from the last completed node (no second task message).
            out = self.graph.invoke(None, self.THREAD)
        else:
            out = self.graph.invoke({"puzzle": puzzle, "phase": "stream", "tools": True}, self.THREAD)
        return {"agent": "P", "arm": "P", "puzzle": puzzle["id"], "outcome": out["outcome"],
                "first_attempt": out["records"][0]["passed"], "attempts": out["records"]}


FORK = build()


def run_fork(memory, puzzle, runtime, phase="final"):
    """Final test: an independent copy of P's frozen memory, no tools, discarded afterwards."""
    state = {**copy.deepcopy(memory), "puzzle": puzzle, "phase": phase, "tools": False, "rt": runtime}
    out = FORK.invoke(state)
    return {"agent": "P", "arm": "P", "puzzle": puzzle["id"], "outcome": out["outcome"],
            "first_attempt": out["records"][0]["passed"], "attempts": out["records"]}
