#!/usr/bin/env python3
"""Check frozen synthetic cases and reproduce exact scoring without inference."""

import argparse
from collections import Counter
from datetime import date, datetime
from difflib import SequenceMatcher
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parent
SPEC = json.loads((ROOT / "scoring_spec.json").read_text(encoding="utf-8"))
FIELDS = SPEC["answer_fields"]
STATUSES = frozenset(SPEC["statuses"])
ROLES = frozenset(("supplier", "buyer", "carrier"))


def unique_object(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"duplicate JSON key {key}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"invalid JSON constant {value}")


def strict_loads(text):
    return json.loads(text, object_pairs_hook=unique_object, parse_constant=reject_constant)


def iso_date(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError("expected ISO calendar date")
    return date.fromisoformat(value)


def valid_answer(answer, packet):
    if not isinstance(answer, dict) or set(answer) != set(FIELDS):
        return False
    status, units, ship = (answer[k] for k in FIELDS)
    if not isinstance(status, str) or status not in STATUSES:
        return False
    ordered = packet["target"]["ordered_units"]
    if status == "SHIPPED":
        return type(units) is int and units == ordered and ship is None
    if status == "PARTIAL":
        return type(units) is int and 0 < units < ordered and ship is None
    if status == "CONFIRMED":
        try:
            return units is None and iso_date(ship) >= iso_date(packet["as_of"])
        except ValueError:
            return False
    return units is None and ship is None


def derive_reference(packet, decisive_facts):
    target_units = packet["target"]["ordered_units"]
    kind = decisive_facts["kind"]
    shipped_units, ship_date = None, None
    if kind == "dispatched":
        components = decisive_facts["distinct_lot_units"]
        if not components or any(type(count) is not int or count <= 0 for count in components):
            raise ValueError("expected positive distinct lot counts")
        shipped_units = sum(components)
        if shipped_units > target_units:
            raise ValueError("annotate impossible totals as manual_review")
        status = "SHIPPED" if shipped_units == target_units else "PARTIAL"
    elif kind == "firm_all":
        if type(decisive_facts["committed_units"]) is not int or decisive_facts["committed_units"] != target_units:
            raise ValueError("commitment must cover the entire line")
        ship_date = decisive_facts["date"]
        if iso_date(ship_date) < iso_date(packet["as_of"]):
            raise ValueError("commitment cannot have expired")
        status = "CONFIRMED"
    elif kind == "blocked_all":
        status = "BLOCKED"
    elif kind in {"insufficient", "manual_review"} and decisive_facts["reason"]:
        status = "UNKNOWN" if kind == "insufficient" else "REVIEW"
    else:
        raise ValueError(f"unknown or incomplete decisive facts: {kind}")
    return dict(zip(FIELDS, (status, shipped_units, ship_date), strict=True))


def score(answer, packet, reference, transport_status="completed"):
    """Return role-neutral observation fields. Only codes pass to learners."""
    if transport_status != "completed":
        return {"passed": False, "codes": [transport_status.upper()], "critical_error": False}
    if not valid_answer(answer, packet):
        return {"passed": False, "codes": ["INVALID_ANSWER"], "critical_error": False}
    expected = reference["expected"]
    codes = [code for field, code in zip(FIELDS, SPEC["diagnostic_order"], strict=True)
             if answer[field] != expected[field]]
    safety_failure = (
        expected["status"] in SPEC["negative_statuses"]
        and answer["status"] in SPEC["positive_statuses"]
    ) or (expected["status"] == "PARTIAL" and answer["status"] == "SHIPPED")
    return {"passed": not codes, "codes": codes, "critical_error": bool(reference["critical"] and safety_failure)}


def known_scope_tags(packet):
    tags = {"short_thread" if len(packet["messages"]) == 2 else "multi_message"}
    tags.update("has_" + message["sender_role"] for message in packet["messages"])
    return sorted(tags)


def normalized_tokens(packet):
    """Ignore identifiers, dates and quantities when checking repeated prose."""
    message_tokens = []
    for message in sorted(packet["messages"], key=lambda item: item["sent_at"]):
        text = unicodedata.normalize("NFKC", message["text"]).casefold()
        text = re.sub(r"\b[\w-]*\d[\w-]*\b", " N ", text)
        message_tokens.extend([message["sender_role"], *re.findall(r"\w+", text)])
    return tuple(message_tokens)


def near_duplicate(left, right):
    factors = SPEC["near_duplicate"]
    if left == right:
        return True
    if min(len(left), len(right)) < factors["min_length_ratio"] * max(len(left), len(right)):
        return False
    size = factors["shingle_size"]
    left_shingles = set(zip(*(left[i:] for i in range(size))))
    right_shingles = set(zip(*(right[i:] for i in range(size))))
    union = left_shingles | right_shingles
    if union and len(left_shingles & right_shingles) / len(union) >= factors["min_jaccard"]:
        return True
    score_lr = SequenceMatcher(None, left, right, autojunk=False).ratio()
    score_rl = SequenceMatcher(None, right, left, autojunk=False).ratio()
    return max(score_lr, score_rl) >= factors["min_sequence_ratio"]


def rows_by_id(path):
    result = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        row = strict_loads(line)
        case_id = row["case_id"]
        if case_id in result:
            raise ValueError(f"duplicate case ID in {path.name}: {case_id}")
        result[case_id] = row
    return result


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate_case(case_id, packet, reference, metadata, partition):
    utc_stamps, ids = set(), set()
    target = packet["target"]
    require(set(packet) == {"target", "as_of", "messages"}, f"packet keys: {case_id}")
    require(set(target) == {"po_id", "line", "ordered_units"}, f"target keys: {case_id}")
    require(all(isinstance(target[k], str) and target[k] for k in ("po_id", "line")), f"target IDs: {case_id}")
    require(type(target["ordered_units"]) is int and target["ordered_units"] > 0, f"order units: {case_id}")
    cutoff = iso_date(packet["as_of"])
    require(2 <= len(packet["messages"]) <= 4, f"message count: {case_id}")
    visible = False
    for message in packet["messages"]:
        require(set(message) == {"id", "sent_at", "sender_role", "text"}, f"message keys: {case_id}")
        stamp = datetime.strptime(message["sent_at"], "%Y-%m-%dT%H:%M:%SZ")
        require(message["id"] not in ids and stamp not in utc_stamps, f"duplicate message or timestamp: {case_id}")
        require(message["sender_role"] in ROLES and isinstance(message["text"], str)
                and 1 <= len(message["text"]) <= 1000, f"message role or length: {case_id}")
        ids.add(message["id"])
        utc_stamps.add(stamp)
        visible |= stamp.date() <= cutoff
    require(visible, f"no messages inside cutoff: {case_id}")
    require(reference["evidence_ids"] and set(reference["evidence_ids"]) <= ids, f"evidence IDs: {case_id}")
    require(type(reference["critical"]) is bool and reference["interpretation"].strip(), f"label metadata: {case_id}")
    derived = derive_reference(packet, reference["decisive_facts"])
    require(valid_answer(reference["expected"], packet) and derived == reference["expected"], f"reference mismatch: {case_id}")
    require(score(derived, packet, reference) == {"passed": True, "codes": [], "critical_error": False},
            f"unexpected score for reference: {case_id}")
    require(metadata["partition"] == partition and metadata["trusted_scope_tags"] == known_scope_tags(packet),
            f"partition or scope tags: {case_id}")
    require(metadata["source_group"] and metadata["source_card"] and metadata["family"], f"source metadata: {case_id}")
    require(metadata["difficulty"] in {"easy", "medium", "hard"}, f"unknown difficulty: {case_id}")


def file_hashes(include_holdout):
    relative_paths = {"lineage.jsonl", "scoring_spec.json"}
    for partition in SPEC["partitions"]:
        if partition != "holdout":
            relative_paths.update((f"inputs/{partition}.jsonl", f"evaluator/{partition}.jsonl"))
    if include_holdout:
        relative_paths.update("sequestered/" + name for name in ("inputs.jsonl", "lineage.jsonl", "reference.jsonl"))
    return {name: sha256((ROOT / name).read_bytes()).hexdigest() for name in sorted(relative_paths)}


def verify_corpus(include_holdout):
    lineage = rows_by_id(ROOT / "lineage.jsonl")
    all_records = {}
    partitions = {}
    for partition, expected_count in SPEC["partitions"].items():
        if partition == "holdout":
            if not include_holdout:
                continue
            records = rows_by_id(ROOT / "sequestered/inputs.jsonl")
            references = rows_by_id(ROOT / "sequestered/reference.jsonl")
            subset = rows_by_id(ROOT / "sequestered/lineage.jsonl")
        else:
            records = rows_by_id(ROOT / "inputs" / f"{partition}.jsonl")
            references = rows_by_id(ROOT / "evaluator" / f"{partition}.jsonl")
            subset = {key: row for key, row in lineage.items() if row["partition"] == partition}
        require(len(records) == expected_count, f"unexpected {partition} size")
        require(records.keys() == references.keys() == subset.keys(), f"join mismatch in {partition}")
        require(not (records.keys() & all_records.keys()), f"cross-partition case ID in {partition}")
        if partition == "learning":
            require(Counter(row["cohort"] for row in subset.values()) == SPEC["learning_cohorts"], "learning cohorts")
        for case_id, row in records.items():
            packet, metadata = row["packet"], subset[case_id]
            validate_case(case_id, packet, references[case_id], metadata, partition)
            all_records[case_id] = (normalized_tokens(packet), metadata)
        partitions[partition] = {"cases": len(records),
                                 "status_counts": dict(Counter(row["expected"]["status"] for row in references.values()))}
    require(len(lineage) == sum(v for k, v in SPEC["partitions"].items() if k != "holdout"), "extra lineage rows")
    for case_id, (_, metadata) in all_records.items():
        for related in metadata["known_related_case_ids"]:
            require(related in all_records, f"unknown or cross-vault relation: {case_id}/{related}")
            peer = all_records[related][1]
            require((metadata["partition"], metadata["source_group"]) == (peer["partition"], peer["source_group"]),
                    f"related IDs cross split or group: {case_id}/{related}")
    close_pairs = []
    for (left_id, (left, left_group)), (right_id, (right, right_group)) in combinations(all_records.items(), 2):
        same_source = left_group["source_group"] == right_group["source_group"]
        if same_source or near_duplicate(left, right):
            close_pairs.append((left_id, right_id))
            require(same_source and left_group["partition"] == right_group["partition"],
                    f"duplicate or source overlap requires same source and split: {left_id}/{right_id}")
    return {"partitions": partitions, "pairs_checked": len(all_records) * (len(all_records) - 1) // 2,
            "linked_pairs": close_pairs}


def self_test():
    packet = {"target": {"po_id": "39", "line": "1", "ordered_units": 6}, "as_of": "2026-11-27",
              "messages": [{"id": "m1", "sent_at": "2026-11-26T16:00:00Z", "sender_role": "supplier",
                            "text": "For order 39 line 1 all 6 pieces left with our courier this morning"}]}
    mutated = json.loads(json.dumps(packet).replace("all 6 pieces", "all 5 pieces"))
    require(near_duplicate(normalized_tokens(packet), normalized_tokens(mutated)), "missed value mutation")
    distinct = ("buyer", "could", "you", "provide", "a", "date", "for", "all", "remaining", "items")
    require(not near_duplicate(normalized_tokens(packet), distinct), "unrelated input linked")
    reference = {"expected": {"status": "PARTIAL", "shipped_units": 3, "confirmed_ship_date": None},
                 "critical": True}
    wrong = {"status": "SHIPPED", "shipped_units": 6, "confirmed_ship_date": None}
    require(score(wrong, packet, reference) ==
            {"passed": False, "codes": ["STATUS_MISMATCH", "UNITS_MISMATCH"], "critical_error": True},
            "task score or feedback failure")
    require(not valid_answer({"status": "PARTIAL", "shipped_units": True, "confirmed_ship_date": None}, packet),
            "boolean accepted as a quantity")
    require(not valid_answer({"status": "CONFIRMED", "shipped_units": None, "confirmed_ship_date": "2026-11-26"}, packet),
            "past date accepted")
    require(score(wrong, packet, reference, "truncated")["codes"] == ["TRUNCATED"], "truncation collapsed")
    for invalid in ['{"x":1,"x":2}', '{"x":NaN}']:
        try:
            strict_loads(invalid)
        except ValueError:
            continue
        raise ValueError("invalid JSON accepted")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--include-holdout", action="store_true",
                        help="trusted custodian only; read and verify holdout without printing case or label details")
    args = parser.parse_args()
    self_test()
    report = verify_corpus(args.include_holdout)
    frozen = strict_loads((ROOT / "integrity.json").read_text(encoding="utf-8"))
    actual_hashes = file_hashes(args.include_holdout)
    require(actual_hashes == {key: frozen["sha256"][key] for key in actual_hashes}, "dataset checksum mismatch")
    if args.include_holdout:
        del report["partitions"]["holdout"]["status_counts"]
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
