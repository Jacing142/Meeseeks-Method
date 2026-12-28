"""Persistent agent P for the routing task: one LangGraph thread per replication, self-managed memory.

Per task: begin (task message with memory status joins history) -> decide (tool loop, up to CALLS_PER_DECISION
calls) -> controller -> decide again, or verdict -> reflect (dedicated post-verdict turn, tools enabled, up to
CALLS_PER_REFLECTION calls, ends with {"done": true}) -> done.

Memory: instructions + notes (one shared 2,000-token cap) and a task-tagged history. P may replace its
instructions, save or delete notes, summarise all earlier history, or forget one earlier task. The controller
drops the oldest earlier-task history only above CEILING tokens (budget necessity) and logs every drop.
"""
import copy
import json
from typing import Any, TypedDict
from langgraph.graph import END, START, StateGraph
from . import controller, prompts
from .common import DOC_TOKEN_CAP, canonical, tokens
from .model import parse_json

CALLS_PER_DECISION = 4
CALLS_PER_REFLECTION = 4
CEILING = 60_000
MEM = ("instructions", "notes", "next_note", "history", "log")


class PState(TypedDict, total=False):
    instructions: str
    notes: list
    next_note: int
    history: list
    log: list
    thread: str
    task: dict
    table: dict
    phase: str
    tools: bool
    ctl: dict
    events: list
    records: list
    outcome: str
    close_reason: Any
    pending: list
    rt: Any


class Runtime:
    """Non-persisted handles: meter, the extra hold per call, the history ceiling, a state hook."""
    def __init__(self, meter, extra_for_call=lambda: 0, ceiling=CEILING, on_state=None):
        self.meter, self.extra_for_call, self.ceiling = meter, extra_for_call, ceiling
        self.on_state = on_state or (lambda s: None)


RUNTIME = {}


def _rt(state):
    return state.get("rt") or RUNTIME[state["thread"]]


def items(history):
    return [h["item"] for h in history]


def history_tokens(history):
    return tokens(canonical(items(history))) if history else 0


def memory_status(fields, current):
    earlier = [h for h in fields["history"] if h["task"] != current]
    tasks = {h["task"] for h in earlier if h["task"] != "summary"}
    return (f"Memory status: your instructions and notes use about "
            f"{prompts.p_memory_tokens(fields['instructions'], fields['notes'])} of {DOC_TOKEN_CAP:,} tokens; your history "
            f"holds about {history_tokens(earlier):,} tokens from {len(tasks)} earlier tasks"
            f"{' plus your summary' if any(h['task'] == 'summary' for h in earlier) else ''} (the controller removes the "
            f"oldest history beyond {CEILING:,} tokens).")


def tool(fields, name, args, current):
    """Execute one memory tool on `fields` (a dict of MEM fields). Returns (output text, updated fields)."""
    f = dict(fields)
    cap = DOC_TOKEN_CAP
    if name == "update_instructions":
        text = args.get("new_text")
        if not isinstance(text, str) or not text.strip():
            return "error: new_text must be non-empty", f
        if prompts.p_memory_tokens(text, f["notes"]) > cap:
            return f"error: instructions and notes would exceed {cap:,} tokens; not updated", f
        f["instructions"] = text
        return "ok: instructions replaced", f
    if name == "save_note":
        text = args.get("text")
        if not isinstance(text, str) or not text.strip():
            return "error: text must be non-empty", f
        nid = f"n{f['next_note']}"
        notes = f["notes"] + [{"id": nid, "text": text}]
        if prompts.p_memory_tokens(f["instructions"], notes) > cap:
            return f"error: instructions and notes would exceed {cap:,} tokens; not saved", f
        f["notes"], f["next_note"] = notes, f["next_note"] + 1
        return f"ok: saved as {nid}", f
    if name == "delete_note":
        nid = args.get("id")
        if not any(n["id"] == nid for n in f["notes"]):
            return "error: no such note", f
        f["notes"] = [n for n in f["notes"] if n["id"] != nid]
        return "ok: deleted", f
    if name == "summarise_history":
        text = args.get("summary")
        if not isinstance(text, str) or not text.strip():
            return "error: summary must be non-empty", f
        if tokens(text) > cap:
            return f"error: summary exceeds {cap:,} tokens; history unchanged", f
        removed = sorted({h["task"] for h in f["history"] if h["task"] != current})
        f["history"] = [{"task": "summary", "item": {"role": "assistant",
                                                     "content": "Summary of earlier tasks (written by you): " + text}}] \
            + [h for h in f["history"] if h["task"] == current]
        f["log"] = f["log"] + [{"event": "summarised", "task": current, "replaced": removed}]
        return f"ok: history of {len([r for r in removed if r != 'summary'])} earlier tasks replaced by your summary", f
    if name == "forget_task":
        tid = args.get("task_id")
        if tid == current:
            return "error: the current task cannot be forgotten", f
        if not any(h["task"] == tid for h in f["history"]):
            return "error: no such task in history", f
        f["history"] = [h for h in f["history"] if h["task"] != tid]
        f["log"] = f["log"] + [{"event": "forgotten", "task": current, "forgot": tid}]
        return "ok: forgotten", f
    return "error: unknown tool", f


def _ceiling(fields, rt, current, build):
    """Drop whole earlier-task blocks (oldest first) while the request is above the ceiling. Logged."""
    count = tokens(canonical(build(fields)["input"]))
    while count > rt.ceiling:
        earlier = [h["task"] for h in fields["history"] if h["task"] != current]
        if not earlier:
            break
        oldest = earlier[0]
        fields = {**fields, "history": [h for h in fields["history"] if h["task"] != oldest]}
        before, count = count, tokens(canonical(build(fields)["input"]))
        fields["log"] = fields["log"] + [{"event": "truncation", "task": current, "removed_task": oldest,
                                          "tokens_before": before, "tokens_after": count}]
    return fields


def _record(state, res, call, n, parsed, tool_events=()):
    return {"agent": "P", "arm": "P", "task": state["task"]["id"], "call": call, "n": n, "phase": state["phase"],
            "response_status": res["status"], "text": res["text"], "parsed": parsed, "usage": res["usage"],
            "charged": res["charged"], "estimate": res["estimate"], "seconds": res["seconds"], "call_id": res["call_id"],
            "input_bound": res["input_bound"], "service_tier": res.get("service_tier"),
            "transport_failures": res.get("transport_failures", []), "tool_events": list(tool_events)}


def _loop(state, schema, limit, call_kind):
    """Tool loop shared by decisions and reflection. Returns (fields, final text, status, records, persist items)."""
    rt = _rt(state)
    current = state["task"]["id"]
    fields = {k: state[k] for k in MEM}
    turn, persist, records = [], [], []
    text, status = "", "no_answer"
    for i in range(limit):
        def build(fl):
            return prompts.p_request(fl["instructions"], fl["notes"], items(fl["history"]) + turn, schema, state["tools"])
        fields = _ceiling(fields, rt, current, build)
        rt.on_state({**fields, "history": fields["history"] + persist})
        res = rt.meter.call(build(fields), state["phase"], "P", extra=rt.extra_for_call())
        fcalls = [x for x in res["items"] if x.get("type") == "function_call"]
        if fcalls and state["tools"]:
            turn += [x for x in res["items"] if x.get("type") in ("reasoning", "function_call")]
            events = []
            for fc in fcalls:
                try:
                    args = json.loads(fc.get("arguments") or "{}")
                except ValueError:
                    args = {}
                args = args if isinstance(args, dict) else {}
                output, fields = tool(fields, fc.get("name"), args, current)
                out_item = {"type": "function_call_output", "call_id": fc["call_id"], "output": output}
                turn.append(out_item)
                persist += [{"task": current, "item": {"type": "function_call", "call_id": fc["call_id"],
                                                       "name": fc["name"], "arguments": fc["arguments"]}},
                            {"task": current, "item": out_item}]
                events.append({"task": current, "phase": call_kind, "tool": fc.get("name"), "arguments": args,
                               "output": output})
            fields["log"] = fields["log"] + [{"event": "tool", **e} for e in events]
            records.append(_record(state, res, call_kind + "_tool", i + 1, None, events))
            continue
        text, status = res["text"], res["status"]
        records.append(_record(state, res, call_kind, i + 1, parse_json(text) if status == "completed" else None))
        break
    fields["history"] = fields["history"] + persist
    return fields, text, status, records


def _begin(state):
    fields = {k: state[k] for k in MEM}
    msg = prompts.p_task_message(state["task"], memory_status(fields, state["task"]["id"]))
    return {"history": fields["history"] + [{"task": state["task"]["id"], "item": {"role": "user", "content": msg}}],
            "ctl": controller.initial(state["task"]), "events": [], "records": [], "outcome": "", "close_reason": None,
            "pending": []}


def _decide(state):
    fields, text, status, records = _loop(state, "decision", CALLS_PER_DECISION, "decision")
    decision = parse_json(text) if status == "completed" else None
    ctl, out = controller.apply(state["task"], state["table"], state["ctl"], decision, status)
    current = state["task"]["id"]
    hist = fields["history"] + ([{"task": current, "item": {"role": "assistant", "content": text}}] if text else [])
    update = {**fields, "ctl": ctl, "events": state["events"] + [out["event"]], "records": state["records"] + records}
    if out["verified"] or out["closed"]:
        update.update(history=hist, pending=out["lines"], outcome="verified" if out["verified"] else "unsuccessful",
                      close_reason=out["closed"])
    else:
        obs = controller.observation_text(ctl["decisions"], out["lines"])
        update["history"] = hist + [{"task": current, "item": {"role": "user", "content": obs}}]
    _rt(state).on_state({k: update[k] for k in MEM})
    return update


def _after_decide(state):
    return "reflect" if state["outcome"] in ("verified", "unsuccessful") else "decide"


def _reflect(state):
    current = state["task"]["id"]
    verdict = ("Verdict: verified." if state["outcome"] == "verified"
               else f"Verdict: the controller closed the task as unsuccessful ({state['close_reason']}).")
    msg = controller.observation_text(state["ctl"]["decisions"], state["pending"]) + "\n\n" + verdict + "\n\n" + prompts.P_REFLECTION
    state = {**state, "history": state["history"] + [{"task": current, "item": {"role": "user", "content": msg}}]}
    fields, text, status, records = _loop(state, "done", CALLS_PER_REFLECTION, "reflection")
    if text:
        fields["history"] = fields["history"] + [{"task": current, "item": {"role": "assistant", "content": text}}]
    _rt(state).on_state(fields)
    return {**fields, "records": state["records"] + records}


def _done(state):
    return {"outcome": state["outcome"]}


def build(checkpointer=None):
    g = StateGraph(PState)
    for name, fn in (("begin", _begin), ("decide", _decide), ("reflect", _reflect), ("done", _done)):
        g.add_node(name, fn)
    g.add_edge(START, "begin")
    g.add_edge("begin", "decide")
    g.add_conditional_edges("decide", _after_decide, {"decide": "decide", "reflect": "reflect"})
    g.add_edge("reflect", "done")
    g.add_edge("done", END)
    return g.compile(checkpointer=checkpointer)


def initial(instructions):
    return {"instructions": instructions, "notes": [], "next_note": 1, "history": [], "log": []}


def _result(out, task):
    return {"agent": "P", "arm": "P", "task": task["id"], "kind": "route", "outcome": out["outcome"],
            "close_reason": out["close_reason"] or "verified", "calls": out["records"], "events": out["events"],
            "summary": controller.summarise(task, out["events"], out["outcome"], out["close_reason"]),
            "contribution": None}


class Persistent:
    """The stream agent: one thread per replication in a SQLite checkpoint."""
    def __init__(self, path, thread, runtime, instructions):
        import sqlite3
        from langgraph.checkpoint.sqlite import SqliteSaver
        self.conn = sqlite3.connect(str(path), check_same_thread=False)
        self.graph = build(SqliteSaver(self.conn))
        self.thread = thread
        self.config = {"configurable": {"thread_id": thread}, "recursion_limit": 64}
        RUNTIME[thread] = runtime
        if not self.state():
            self.graph.update_state(self.config, {**initial(instructions), "thread": thread}, as_node="done")

    def state(self):
        snap = self.graph.get_state(self.config)
        return dict(snap.values) if snap and snap.values else {}

    def memory(self):
        s = self.state()
        return copy.deepcopy({k: s[k] for k in MEM})

    def run(self, task, table, phase):
        snap = self.graph.get_state(self.config)
        if snap.next and (snap.values.get("task") or {}).get("id") == task["id"]:
            out = self.graph.invoke(None, self.config)          # interrupted mid-task: continue
        else:
            out = self.graph.invoke({"task": task, "table": table, "phase": phase, "tools": True, "thread": self.thread},
                                    self.config)
        return _result(out, task)


FORK = build()


def run_fork(memory, task, table, runtime, phase):
    """Complete-system evaluation: an independent copy of P's frozen memory runs its native lifecycle (tools and
    reflection included). The copy is discarded afterwards, so nothing is retained."""
    state = {**copy.deepcopy(memory), "task": task, "table": table, "phase": phase, "tools": True, "rt": runtime,
             "thread": "fork"}
    out = FORK.invoke(state, {"recursion_limit": 64})
    result = _result(out, task)
    result["fork_memory_after"] = {k: out[k] for k in ("instructions", "notes")}
    return result


def as_guide(memory):
    """P's evaluated document for the document-only final test: instructions plus notes."""
    notes = "\n".join(n["text"] for n in memory["notes"])
    return memory["instructions"] + ("\n\nNotes:\n" + notes if notes else "")
