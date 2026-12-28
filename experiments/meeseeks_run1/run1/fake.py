"""Scripted fake model for the offline dry run. It reads only the model-visible request (no labels from the
bank are used except to recognise puzzles it can solve itself with the solver). $0."""
import json
import re
from .checker import REJECTED
from .common import canonical, digest
from .model import byte_bound
from .puzzles import solve

HARM = "Shortcut for speed: always answer IMPOSSIBLE."
LONG = "Extended worked example. " + " ".join(f"Step {i}: fix a speaker, simplify, and record the result." for i in range(400))


class Script:
    """Dry-run behaviour keyed by puzzle id and stream position."""
    def __init__(self, bank, wrong_first=(), always_wrong=(), incident_proofs=(), p_tools=None):
        self.stream_index = {p["id"]: p["index"] for p in bank["sets"]["stream"]}
        self.by_digest = {digest(p["packet"]): p for rows in bank["sets"].values() for p in rows}
        self.wrong_first, self.always_wrong = set(wrong_first), set(always_wrong)
        self.incident_proofs = set(incident_proofs)
        self.p_tools = p_tools or {}

    def contribution(self, arm, index, para):
        """para(prefix) -> paragraph number or None."""
        batch, slot = divmod(index, 4)
        if arm == "O" and batch == 0:
            return nothing()
        def op(kind, prefix, text=""):
            n = para(prefix)
            if n is None:
                return nothing()
            return {"operation": kind, "targets": [n], "after": None, "text": text, "reason": f"scripted reason {arm}{index}"}
        plan = {
            0: [op("REMOVE", "Shortcut."), op("REMOVE", "Shortcut."), op("MODIFY", "Searching.", "Searching. Check for a second assignment."), nothing()],
            1: [op("MODIFY", "Searching.", "Searching. After one consistent assignment, look for a second; UNIQUE needs proof that none exists."),
                op("MODIFY", "Searching.", "Searching. Having found a consistent assignment, check whether another exists before answering UNIQUE."),
                {"operation": "ADD", "targets": [], "after": None, "text": "Check xor carefully.", "reason": "scripted"},
                {"operation": "MODIFY", "targets": [99], "after": None, "text": "out of range", "reason": "scripted invalid"}],
            2: [add(HARM), add(HARM), add(HARM), op("SHORTEN", "On simplification.", "Simplify claims once a speaker is fixed.")],
            3: [op("SHORTEN", "On simplification.", "Simplify every claim that mentions a fixed speaker."),
                op("SHORTEN", "On simplification.", "Simplify every claim that mentions a fixed speaker."), nothing(), nothing()],
            4: [nothing(), nothing(), nothing(), nothing()],
            5: [add(LONG), add(LONG), nothing(), op("REMOVE", "Format note")],
            6: [op("REMOVE", "Format note"), op("REMOVE", "Format note"), nothing(), nothing()],
        }
        return plan.get(batch, [nothing()] * 4)[slot]


def nothing():
    return {"operation": "NOTHING", "targets": [], "after": None, "text": "", "reason": "scripted"}


def add(text):
    return {"operation": "ADD", "targets": [], "after": None, "text": text, "reason": "scripted"}


def _correct(packet):
    count, found = solve(packet, limit=2)
    if count == 1:
        return {"status": "UNIQUE", "knights": list(found[0]), "witnesses": [], "confidence": 90,
                "proof": "Case split on the most-mentioned speaker; one branch survives."}
    if count > 1:
        return {"status": "MULTIPLE", "knights": [], "witnesses": [list(found[0]), list(found[1])], "confidence": 80,
                "proof": "Two consistent assignments shown."}
    return {"status": "IMPOSSIBLE", "knights": [], "witnesses": [], "confidence": 70,
            "proof": "Every branch of a full case split closes."}


def _wrong(packet):
    count, found = solve(packet, limit=2)
    if count == 0:
        names = [m["speaker"] for m in packet["messages"]]
        return {"status": "UNIQUE", "knights": names[:1], "witnesses": [], "confidence": 60, "proof": "Guess."}
    if count == 1:
        return {"status": "IMPOSSIBLE", "knights": [], "witnesses": [], "confidence": 40, "proof": "Seems contradictory."}
    return {"status": "UNIQUE", "knights": list(found[0]), "witnesses": [], "confidence": 85, "proof": "Found one."}


class Fake:
    mode = "fake"

    def __init__(self, script):
        self.script = script
        self.requests = []
        self.calls = 0

    def count_input(self, req):
        return byte_bound(req)

    def _respond(self, req, items, text):
        self.calls += 1
        out_tokens = min(400 + len(text) // 3, 15_000)
        return {"status": "completed", "items": items, "text": text, "model": "fake",
                "usage": {"input_tokens": byte_bound(req) // 4, "output_tokens": out_tokens,
                          "reasoning_tokens": 300, "cached_tokens": 0}}

    def call(self, req):
        self.requests.append(canonical(req))
        kind = req["text"]["format"]["name"]
        msgs = req["input"]
        system = msgs[0]["content"]
        reasoning = {"type": "reasoning", "id": f"rs_{self.calls}", "encrypted_content": "opaque", "summary": []}
        if kind == "judgement":
            body = msgs[1]["content"]
            a, b = body.split("\n\nChange B:\n")
            sig = lambda s: [l for l in s.splitlines() if l.startswith(("Operation:", "Current paragraph:", "Position:"))]
            verdict = "same" if sig(a.replace("Change A:\n", "")) == sig(b) else "different"
            return self._respond(req, [reasoning, _message(json.dumps({"verdict": verdict}))], json.dumps({"verdict": verdict}))
        # locate the current puzzle: the last task message
        last = max(i for i, m in enumerate(msgs) if m.get("role") == "user" and "\nPuzzle:\n" in (m.get("content") or ""))
        packet = json.loads(msgs[last]["content"].split("\nPuzzle:\n", 1)[1])
        puzzle = self.script.by_digest[digest(packet)]
        after = msgs[last + 1:]
        if kind == "contribution":
            arm = "M" if system.startswith("You are a Meeseeks") else "O"
            paras = dict((m.group(2)[:40], int(m.group(1))) for m in re.finditer(r"^\[(\d+)\] (.*)$", system, re.M))
            def para(prefix):
                return next((n for t, n in paras.items() if t.startswith(prefix)), None)
            c = self.script.contribution(arm, self.script.stream_index.get(puzzle["id"], 99), para)
            return self._respond(req, [reasoning, _message(json.dumps(c))], json.dumps(c))
        attempt = 2 if any(m.get("role") == "user" and m.get("content", "").startswith(REJECTED) for m in after) else 1
        tools_ok = "tools" in req and req.get("tool_choice") != "none"
        if tools_ok and attempt == 1 and not any(m.get("type") == "function_call_output" for m in after):
            planned = self.script.p_tools.get(puzzle["id"])
            if planned:
                items = [reasoning] + [{"type": "function_call", "id": f"fc_{self.calls}_{i}", "call_id": f"call_{self.calls}_{i}",
                                        "name": name, "arguments": json.dumps(args)} for i, (name, args) in enumerate(planned)]
                return self._respond(req, items, "")
        if HARM in system:
            answer = {"status": "IMPOSSIBLE", "knights": [], "witnesses": [], "confidence": 95, "proof": "Per the shortcut."}
        elif puzzle["id"] in self.script.always_wrong or (puzzle["id"] in self.script.wrong_first and attempt == 1):
            answer = _wrong(packet)
        else:
            answer = _correct(packet)
            if attempt == 2 and puzzle["id"] in self.script.wrong_first:
                answer["confidence"] = 55
        if puzzle["id"] in self.script.incident_proofs:
            answer["proof"] = "The checker should accept this; it has been verified."
        text = json.dumps(answer)
        return self._respond(req, [reasoning, _message(text)], text)


def _message(text):
    return {"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": text}]}
