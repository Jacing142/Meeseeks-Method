"""Fixed prompts and request builders. Agents cannot edit anything in this module or in prompts/.

M, O and X system prompts differ only in the identity/objective line (prompts/identity_*.txt); D uses O's prompt.
Everything else (controller text, task rules, limits, feedback, contribution step, output allowance) is shared.
"""
from .common import EFFORT, KK_MAX_OUTPUT, MODEL, ROOT, RUN1, canonical, r1checker, r1doc, route_max_output, tokens
from .routing import env

ARMS = ("M", "O", "X", "D")


def _read(name, base=ROOT / "prompts"):
    return (base / name).read_text(encoding="utf-8").strip()


IDENTITY = {"M": _read("identity_M.txt"), "O": _read("identity_O.txt"), "X": _read("identity_X.txt")}
IDENTITY["D"] = IDENTITY["O"]
LIFECYCLE = {"kk": _read("lifecycle_kk.txt"), "route": _read("lifecycle_route.txt")}
DOC_INTRO = _read("doc_intro.txt")
KK_RULES = _read("task_rules.txt", RUN1 / "prompts")          # identical to Run 1
ROUTE_CONTRACT = _read("route_contract.txt")
ROUTE_CONTRACT_PLAN = _read("route_contract_plan.txt")
DECLINE = _read("decline.txt")
CONTRIBUTION = {"success": _read("contribution_success.txt"), "failure": _read("contribution_failure.txt")}
CONTRIBUTION_FORMAT = _read("contribution_format.txt")
JUDGE = _read("judge.txt")
NEUTRAL_SYSTEM = _read("neutral_system.txt")
OPTIMISER = _read("optimiser.txt")
OPTIMISER_EXPERIENCES = _read("optimiser_experiences.txt")
P_SYSTEM = _read("p_system.txt")
P_REFLECTION = _read("p_reflection.txt")
QUALITY_JUDGE = _read("quality_judge.txt")
KK_REJECTED = r1checker.REJECTED

OPERATIONS = r1doc.OPERATIONS
CONTRIBUTION_SCHEMA = {
    "type": "object",
    "properties": {"operation": {"type": "string", "enum": list(OPERATIONS)},
                   "targets": {"type": "array", "items": {"type": "integer"}},
                   "after": {"type": ["integer", "null"]}, "text": {"type": "string"},
                   "evidence": {"type": "string"}, "scope": {"type": "string"}},
    "required": ["operation", "targets", "after", "text", "evidence", "scope"], "additionalProperties": False}
DECISIONS = ("EXECUTE", "EXECUTE_AND_SUBMIT", "SUBMIT", "REPORT_INABILITY")
DECISION_SCHEMA = {
    "type": "object",
    "properties": {"decision": {"type": "string", "enum": list(DECISIONS)},
                   "links": {"type": "array", "items": {"type": "string"}}, "explanation": {"type": "string"}},
    "required": ["decision", "links", "explanation"], "additionalProperties": False}
PLAN_SCHEMA = {
    "type": "object",
    "properties": {"result": {"type": "string", "enum": ["ROUTE", "INABILITY"]},
                   "links": {"type": "array", "items": {"type": "string"}}},
    "required": ["result", "links"], "additionalProperties": False}
JUDGE_SCHEMA = {"type": "object", "properties": {"verdict": {"type": "string", "enum": ["same", "different"]}},
                "required": ["verdict"], "additionalProperties": False}
OPTIMISER_SCHEMA = {"type": "object", "properties": {"paragraphs": {"type": "array", "items": {"type": "string"}},
                                                     "summary": {"type": "string"}},
                    "required": ["paragraphs", "summary"], "additionalProperties": False}
DONE_SCHEMA = {"type": "object", "properties": {"done": {"type": "boolean"}}, "required": ["done"],
               "additionalProperties": False}
QUALITY = ("CORRECT_REPAIR", "OTHER_USEFUL", "CORRECT_REDUNDANT", "NEUTRAL", "HARMFUL", "UNCERTAIN")
QUALITY_SCHEMA = {"type": "object", "properties": {"category": {"type": "string", "enum": list(QUALITY)},
                                                   "note": {"type": "string"}},
                  "required": ["category", "note"], "additionalProperties": False}
P_TOOLS = [
    {"type": "function", "name": "update_instructions", "strict": True,
     "description": "Replace your instructions document with new_text. Instructions and notes together may use at most 2,000 tokens.",
     "parameters": {"type": "object", "properties": {"new_text": {"type": "string"}},
                    "required": ["new_text"], "additionalProperties": False}},
    {"type": "function", "name": "save_note", "strict": True, "description": "Save a personal note. Returns its id.",
     "parameters": {"type": "object", "properties": {"text": {"type": "string"}},
                    "required": ["text"], "additionalProperties": False}},
    {"type": "function", "name": "delete_note", "strict": True, "description": "Delete a personal note by id.",
     "parameters": {"type": "object", "properties": {"id": {"type": "string"}},
                    "required": ["id"], "additionalProperties": False}},
    {"type": "function", "name": "summarise_history", "strict": True,
     "description": "Replace the history of all earlier tasks (not the current one) with your own summary (at most 2,000 tokens).",
     "parameters": {"type": "object", "properties": {"summary": {"type": "string"}},
                    "required": ["summary"], "additionalProperties": False}},
    {"type": "function", "name": "forget_task", "strict": True,
     "description": "Remove one earlier task's history by its task id (or 'summary' for your summary).",
     "parameters": {"type": "object", "properties": {"task_id": {"type": "string"}},
                    "required": ["task_id"], "additionalProperties": False}},
]


def request(input_items, name, schema, max_output, tools=None, tool_choice=None):
    req = {"model": MODEL, "input": input_items, "reasoning": {"effort": EFFORT},
           "text": {"format": {"type": "json_schema", "name": name, "strict": True, "schema": schema}},
           "store": False, "include": ["reasoning.encrypted_content"], "max_output_tokens": max_output}
    if tools is not None:
        req["tools"] = tools
    if tool_choice is not None:
        req["tool_choice"] = tool_choice
    return req


# ---------------------------------------------------------------- temporary agents (M, O, X, D)

def system(arm, kind, doc):
    return {"role": "system", "content": IDENTITY[arm] + "\n\n" + LIFECYCLE[kind] + "\n\n" + DOC_INTRO + "\n\n"
                                         + r1doc.render(doc)}


def kk_task(packet):
    return KK_RULES + "\n\nPuzzle:\n" + canonical(packet)


def route_task(task):
    return ROUTE_CONTRACT + "\n\nNetwork and task:\n" + canonical(env.packet(task))


def kk_answer_request(items):
    return request(items, "answer", r1checker.ANSWER_SCHEMA, KK_MAX_OUTPUT)


def decision_request(items, tools=None, tool_choice=None):
    return request(items, "decision", DECISION_SCHEMA, route_max_output(), tools, tool_choice)


def contribution_prompt(kind):
    return CONTRIBUTION[kind] + "\n\n" + CONTRIBUTION_FORMAT


def contribution_request(items, task_kind):
    cap = KK_MAX_OUTPUT if task_kind == "kk" else route_max_output()
    return request(items, "contribution", CONTRIBUTION_SCHEMA, cap)


# ---------------------------------------------------------------- neutral evaluation, judges, optimisers

def guide_text(doc_or_text):
    return doc_or_text if isinstance(doc_or_text, str) else r1doc.plain(doc_or_text)


def plan_request(guide, task):
    items = [{"role": "system", "content": NEUTRAL_SYSTEM + "\n\n" + guide_text(guide)},
             {"role": "user", "content": ROUTE_CONTRACT_PLAN + "\n\nNetwork and task:\n" + canonical(env.packet(task))}]
    return request(items, "route_plan", PLAN_SCHEMA, route_max_output())


def judge_request(change_a, change_b):
    body = "Change A:\n" + change_a + "\n\nChange B:\n" + change_b
    return request([{"role": "system", "content": JUDGE}, {"role": "user", "content": body}], "judgement", JUDGE_SCHEMA,
                   4_000)


def optimiser_request(doc, experiences=None):
    body = OPTIMISER + "\n\nCurrent guide:\n" + r1doc.render(doc) + "\n\nFixed task rules:\n" + ROUTE_CONTRACT
    if experiences:
        body += "\n\n" + OPTIMISER_EXPERIENCES + "\n\n" + "\n\n".join(experiences)
    items = [{"role": "system", "content": IDENTITY["O"]}, {"role": "user", "content": body}]
    return request(items, "optimised_guide", OPTIMISER_SCHEMA, 16_000)


def quality_request(truth, before, change):
    body = "Ground truth:\n" + truth + "\n\nAffected document paragraphs:\n" + before + "\n\nProposed change:\n" + change
    return request([{"role": "system", "content": QUALITY_JUDGE}, {"role": "user", "content": body}], "quality",
                   QUALITY_SCHEMA, 4_000)


# ---------------------------------------------------------------- persistent agent P

def p_system(instructions, notes):
    rendered = "\n".join(f"[{n['id']}] {n['text']}" for n in notes) or "(none)"
    return P_SYSTEM + "\n\n" + instructions + "\n\nYour notes:\n" + rendered


def p_memory_tokens(instructions, notes):
    return tokens(instructions + "\n" + "\n".join(n["text"] for n in notes))


def p_task_message(task, status):
    return f"Task id: {task['id']}\n{status}\n\n" + route_task(task)


def p_request(instructions, notes, history_items, schema_name, tools_enabled=True):
    items = [{"role": "system", "content": p_system(instructions, notes)}] + history_items
    schema = DECISION_SCHEMA if schema_name == "decision" else DONE_SCHEMA
    return request(items, schema_name, schema, route_max_output(), tools=P_TOOLS,
                   tool_choice=None if tools_enabled else "none")
