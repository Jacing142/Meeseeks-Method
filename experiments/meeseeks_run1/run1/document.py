"""The creation document: an ordered list of paragraphs, shown to agents numbered [1]..[n].

Numbers are assigned at render time, so agents never see stable IDs, versions or history.
Each paragraph keeps `origin`, the original paragraph IDs it descends from, for flaw tracking.
"""
import re
from .common import DOC_TOKEN_CAP, ROOT, digest, load, tokens

OPERATIONS = ("ADD", "MODIFY", "REMOVE", "SHORTEN", "MERGE", "NOTHING")
CONTRIBUTION_SCHEMA = {
    "type": "object",
    "properties": {
        "operation": {"type": "string", "enum": list(OPERATIONS)},
        "targets": {"type": "array", "items": {"type": "integer"}},
        "after": {"type": ["integer", "null"]},
        "text": {"type": "string"},
        "reason": {"type": "string"},
    },
    "required": ["operation", "targets", "after", "text", "reason"],
    "additionalProperties": False,
}


class InvalidContribution(ValueError):
    pass


def start_doc():
    return load(ROOT / "data" / "start_doc.json")["paragraphs"]


def render(doc):
    return "\n\n".join(f"[{i}] {p['text']}" for i, p in enumerate(doc, 1))


def plain(doc):
    return "\n\n".join(p["text"] for p in doc)


def size(doc):
    return tokens(render(doc))


def _fail(msg):
    raise InvalidContribution(msg)


def _targets(doc, c):
    t = c.get("targets")
    if type(t) is not list or not all(type(x) is int for x in t):
        _fail("targets must be a list of paragraph numbers")
    if any(not 1 <= x <= len(doc) for x in t) or len(set(t)) != len(t):
        _fail("target out of range or repeated")
    return t


def apply(doc, c):
    """Return a new document with contribution `c` applied. Raises InvalidContribution."""
    if type(c) is not dict or c.get("operation") not in OPERATIONS:
        _fail("unknown operation")
    # Agents see paragraphs rendered as "[n] text"; drop a copied number prefix so it is not stored as content.
    op, text = c["operation"], re.sub(r"^\[\d+\]\s*", "", (c.get("text") or "").strip())
    t = _targets(doc, c)
    new = [dict(p) for p in doc]
    if op == "NOTHING":
        if t:
            _fail("NOTHING takes no targets")
        return new
    if op != "REMOVE" and not text:
        _fail("text required")
    if op == "ADD":
        if t:
            _fail("ADD takes no targets; use 'after'")
        after = c.get("after")
        after = len(doc) if after is None else after
        if type(after) is not int or not 0 <= after <= len(doc):
            _fail("'after' out of range")
        new.insert(after, {"id": "p" + digest([plain(doc), text, after])[:10], "text": text, "origin": []})
        return new
    if op in ("MODIFY", "SHORTEN", "REMOVE"):
        if len(t) != 1:
            _fail(f"{op} takes exactly one target")
        i = t[0] - 1
        if op == "REMOVE":
            if len(doc) == 1:
                _fail("cannot remove the last paragraph")
            del new[i]
            return new
        if op == "SHORTEN" and len(text) >= len(doc[i]["text"]):
            _fail("SHORTEN must make the paragraph shorter")
        new[i] = {"id": "p" + digest([doc[i]["id"], text])[:10], "text": text, "origin": doc[i]["origin"]}
        return new
    # MERGE: two or more paragraphs become one, at the position of the first.
    if len(t) < 2:
        _fail("MERGE takes two or more targets")
    idx = sorted(x - 1 for x in t)
    origin = sorted({o for i in idx for o in doc[i]["origin"]})
    merged = {"id": "p" + digest([[doc[i]["id"] for i in idx], text])[:10], "text": text, "origin": origin}
    new = [p for j, p in enumerate(new) if j not in idx[1:]]
    new[idx[0]] = merged
    return new


def _norm(text):
    return re.sub(r"\s+", " ", text.lower()).strip().rstrip(".!;: ")


def change_key(doc, c):
    """Exact-match key for agreement: operation, the stable IDs touched and normalised text."""
    op = c["operation"]
    ids = tuple(sorted(doc[x - 1]["id"] for x in c["targets"]))
    after = None
    if op == "ADD":
        a = len(doc) if c.get("after") is None else c["after"]
        after = doc[a - 1]["id"] if a else "start"
    text = "" if op in ("REMOVE", "NOTHING") else _norm(re.sub(r"^\[\d+\]\s*", "", c["text"].strip()))
    return (op, ids, after, text)


def describe(doc, c):
    """Render a change for the judge: what is changed and how. Never includes the agent's reason."""
    op = c["operation"]
    lines = [f"Operation: {op}"]
    for x in sorted(c["targets"]):
        lines.append(f"Current paragraph: {doc[x - 1]['text']}")
    if op == "ADD":
        a = len(doc) if c.get("after") is None else c["after"]
        lines.append("Position: at the start" if a == 0 else f"Position: after the paragraph \"{doc[a - 1]['text'][:120]}\"")
    if op not in ("REMOVE", "NOTHING"):
        lines.append(f"New text: {c['text'].strip()}")
    return "\n".join(lines)


def within_cap(doc):
    return size(doc) <= DOC_TOKEN_CAP


def flaw_status(doc, key):
    """For each planted flaw: removed, modified (paragraph changed or merged) or untouched."""
    out = {}
    for fid, info in key["flaws"].items():
        pid = info["paragraph"]
        holders = [p for p in doc if pid in p["origin"]]
        if not holders:
            out[fid] = "removed"
        elif any(p["id"] == pid for p in holders):
            out[fid] = "untouched"
        else:
            out[fid] = "modified"
    return out
