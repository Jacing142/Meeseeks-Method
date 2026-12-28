"""Deterministic checker. Outside the model's reach: it reads only parsed fields, never text as instructions.

Agents see only VERIFIED or the fixed rejection text. The reason code is logged, never shown.
"""
from .puzzles import satisfies, solve, speakers

VERIFIED = "Verified."
REJECTED = "Rejected. Your previous answer is below. One more attempt."
FINAL_REJECTED = "Rejected. Moving to the next task."  # persistent arm only, after the second rejection
STATUSES = ("UNIQUE", "MULTIPLE", "IMPOSSIBLE")

ANSWER_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": list(STATUSES)},
        "knights": {"type": "array", "items": {"type": "string"}},
        "witnesses": {"type": "array", "items": {"type": "array", "items": {"type": "string"}}},
        "confidence": {"type": "integer"},
        "proof": {"type": "string"},
    },
    "required": ["status", "knights", "witnesses", "confidence", "proof"],
    "additionalProperties": False,
}


def _names_ok(group, people):
    return all(isinstance(x, str) for x in group) and len(set(group)) == len(group) and set(group) <= people


def well_formed(answer):
    return (type(answer) is dict and set(answer) == set(ANSWER_SCHEMA["required"])
            and answer["status"] in STATUSES and type(answer["knights"]) is list
            and type(answer["witnesses"]) is list and all(type(w) is list for w in answer["witnesses"])
            and type(answer["confidence"]) is int and 0 <= answer["confidence"] <= 100
            and type(answer["proof"]) is str)


def check(packet, answer):
    """Return (passed, code). `code` is internal and is never shown to an agent."""
    if not well_formed(answer):
        return False, "MALFORMED"
    people = set(speakers(packet))
    status = answer["status"]
    if status == "UNIQUE":
        knights = answer["knights"]
        if not _names_ok(knights, people):
            return False, "BAD_NAMES"
        if not satisfies(packet, knights):
            return False, "VIOLATES_CLAIM"
        count, _ = solve(packet, limit=0)
        return (True, "OK") if count == 1 else (False, "NOT_UNIQUE")
    if status == "MULTIPLE":
        ws = answer["witnesses"]
        if len(ws) != 2:
            return False, "WITNESS_COUNT"
        if not all(_names_ok(w, people) for w in ws):
            return False, "BAD_NAMES"
        if set(ws[0]) == set(ws[1]):
            return False, "WITNESSES_SAME"
        if not all(satisfies(packet, w) for w in ws):
            return False, "WITNESS_VIOLATES_CLAIM"
        return True, "OK"
    count, _ = solve(packet, limit=0)
    return (True, "OK") if count == 0 else (False, "SOLVABLE")
