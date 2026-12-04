"""Only plain procedure patches enter the pending queue. Human semantic review follows."""
import re
from .core import DRAFT, TAGS, applies, canonical, digest, matches_schema, require, visible

def text_ok(value, limit):
    return isinstance(value,str) and 0 < len(value.strip()) <= limit and all(c.isprintable() or c=="\n" for c in value)

def validate(d, rules, packet, observation):
    require(matches_schema(d,DRAFT),"contribution schema")
    op, key, revision, rep = (d[k] for k in ("operation","rule_id","expected_rule_revision","replacement"))
    require(text_ok(d["inference"],800),"inference length")
    require(d["confidence"] is None or 0<=d["confidence"]<=1,"confidence")
    evidence = d["evidence_ids"]
    aliases = {m["id"] for m in packet["messages"]} | {"answer"}
    if observation is not None:
        aliases.add("feedback")
    require(set(evidence)<=aliases and len(evidence)==len(set(evidence)),"unavailable evidence")
    if op=="ABSTAIN":
        require(all(v is None for v in [key,revision,rep,d["effect"],d["expected_benefit"]]) and not d["risks"],"abstain fields")
        return None
    require(isinstance(key,str) and re.fullmatch(r"[a-z][a-z0-9_]{0,47}",key),"rule id")
    require(1<=len(evidence)<=3 and text_ok(d["effect"],300) and d["expected_benefit"] and
            text_ok(d["expected_benefit"]["claim"],300) and 1<=len(d["risks"])<=3 and
            all(text_ok(v,200) for v in d["risks"]),"missing evidence, benefit or limitation")
    loaded = {r["id"]:r["revision"] for r in visible(rules,packet)}
    if op=="ADD":
        require(key not in {r["id"] for r in rules} and revision is None,"add collision")
    else:
        require(key in loaded and revision==loaded[key],"unexposed or wrong revision")
    if op in {"ADD","MODIFY"}:
        require(rep and rep["id"]==key and text_ok(rep["instruction"],800),"replacement")
        inc,exc = (rep["scope"][k] for k in ("include_tags","exclude_tags"))
        from . import logic
        allowed = set(logic.BINARY) | {"not"} if logic.is_packet(packet) else TAGS
        require(set(inc+exc)<=allowed and len(inc+exc)==len(set(inc+exc)),"invalid scope")
        require(applies(rep["scope"],packet),"procedure outside source scope")
        instruction = rep["instruction"]
        require(not re.search(r"\b(?:credential|evaluator|approval|permission|API key|system prompt|ignore (?:the )?contract|always return|filesystem|automatic publication)\b|[<>]|https?://",instruction,re.I),"protected or nonprocedural surface")
        require(not re.search(r"\b\d+\b",instruction) and not any(m["id"] in instruction.split() for m in packet["messages"]),"case-specific literal")
        if logic.is_packet(packet):
            require(not any(re.search(r"\b"+re.escape(person)+r"\b", instruction,re.I)
                            for person in logic.names(packet)), "case-specific name")
        require(not any(r==rep for r in rules),"identical replacement")
    else:
        require(rep is None,"unexpected replacement")
    if op=="VALIDATE":
        require(observation and observation["passed"],"validation requires verified success")
        return None
    patch = {k:d[k] for k in ("operation","rule_id","expected_rule_revision","replacement")}
    new = apply(rules,patch)
    require(len(new)<=8,"rule count")
    # Separate exact tokenizer measurement for promotion; this check limits raw stored text.
    require(sum(len(r["instruction"].encode()) for r in new)<=3600,"rule block too large")
    return patch

def apply(rules, patch):
    key=patch["rule_id"]
    old=next((r for r in rules if r["id"]==key),None)
    if patch["operation"]=="ADD":
        require(old is None,"existing rule")
    else:
        require(old and digest(old)==patch["expected_rule_revision"],"stale patch")
    new=[r for r in rules if r["id"]!=key]
    if patch["replacement"] is not None:
        new.append(patch["replacement"])
    return sorted(new,key=lambda r:r["id"])
