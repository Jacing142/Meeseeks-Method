"""Fixed prompts and request builders. Agents cannot edit anything in this module or in prompts/."""
from .checker import ANSWER_SCHEMA, REJECTED
from .common import MAX_OUTPUT, MODEL, ROOT, canonical
from .document import CONTRIBUTION_SCHEMA, render


def _read(name):
    return (ROOT / "prompts" / name).read_text(encoding="utf-8").strip()


SYSTEM = {"M": _read("m_system.txt"), "O": _read("o_system.txt"), "P": _read("p_system.txt")}
TASK_RULES = _read("task_rules.txt")
CONTRIBUTION = _read("contribution.txt")
CONTRIBUTION_M_SUFFIX = _read("contribution_m_suffix.txt")
CONTRIBUTION_FORMAT = _read("contribution_format.txt")
JUDGE = _read("judge.txt")
JUDGE_SCHEMA = {"type": "object", "properties": {"verdict": {"type": "string", "enum": ["same", "different"]}},
                "required": ["verdict"], "additionalProperties": False}
P_TOOLS = [
    {"type": "function", "name": "update_instructions", "strict": True,
     "description": "Replace your instructions document with new_text (at most 2,000 tokens).",
     "parameters": {"type": "object", "properties": {"new_text": {"type": "string"}},
                    "required": ["new_text"], "additionalProperties": False}},
    {"type": "function", "name": "save_note", "strict": True, "description": "Save a personal note. Returns its id.",
     "parameters": {"type": "object", "properties": {"text": {"type": "string"}},
                    "required": ["text"], "additionalProperties": False}},
    {"type": "function", "name": "delete_note", "strict": True, "description": "Delete a personal note by id.",
     "parameters": {"type": "object", "properties": {"id": {"type": "string"}},
                    "required": ["id"], "additionalProperties": False}},
]


def request(input_items, name, schema, tools=None, tool_choice=None):
    req = {"model": MODEL, "input": input_items, "reasoning": {"effort": "medium"},
           "text": {"format": {"type": "json_schema", "name": name, "strict": True, "schema": schema}},
           "store": False, "include": ["reasoning.encrypted_content"], "max_output_tokens": MAX_OUTPUT}
    if tools is not None:
        req["tools"] = tools
    if tool_choice is not None:
        req["tool_choice"] = tool_choice
    return req


def task_message(packet):
    return TASK_RULES + "\n\nPuzzle:\n" + canonical(packet)


def agent_start(arm, doc, packet):
    """M and O: system prompt + rendered creation document, then the fixed task message."""
    return [{"role": "system", "content": SYSTEM[arm] + "\n\n" + render(doc)},
            {"role": "user", "content": task_message(packet)}]


def retry_items(previous_text):
    return [{"role": "user", "content": REJECTED + "\n\n" + previous_text}]


def contribution_prompt(arm):
    text = CONTRIBUTION + (" " + CONTRIBUTION_M_SUFFIX if arm == "M" else "")
    return text + "\n\n" + CONTRIBUTION_FORMAT


def answer_request(items):
    return request(items, "answer", ANSWER_SCHEMA)


def contribution_request(items, arm, answer_text):
    return request(items + [{"role": "assistant", "content": answer_text},
                            {"role": "user", "content": contribution_prompt(arm)}], "contribution", CONTRIBUTION_SCHEMA)


def judge_request(change_a, change_b):
    body = "Change A:\n" + change_a + "\n\nChange B:\n" + change_b
    return request([{"role": "system", "content": JUDGE}, {"role": "user", "content": body}], "judgement", JUDGE_SCHEMA)


def p_system(instructions, notes):
    rendered = "\n".join(f"[{n['id']}] {n['text']}" for n in notes) or "(none)"
    return SYSTEM["P"] + "\n\n" + instructions + "\n\nYour notes:\n" + rendered


def p_request(instructions, notes, history, tools_enabled=True):
    items = [{"role": "system", "content": p_system(instructions, notes)}] + history
    return request(items, "answer", ANSWER_SCHEMA, tools=P_TOOLS, tool_choice=None if tools_enabled else "none")
