"""Corroboration, same-fixture evaluation, and operator-only Git updates."""

from collections import defaultdict
import re

from .state import uid
from .task import CHECKER, CONTRACT, digest, fixtures
from .workflow import execute


def label(text):
    return re.sub(r"[-_\s]+", " ", text.casefold()).strip()


def candidate_patch(record):
    proposal = record["contribution"]
    return {
        "creation_version": record["creation_version"],
        "type": proposal["type"],
        "target": proposal["target"],
        "scope": label(proposal["scope"]),
        "effect": label(proposal["effect"]),
        "change": " ".join(proposal.get("change", "").split()),
    }


def evidence_groups(records):
    """Collapse overlap transitively by trusted source ID or canonical input digest."""
    buckets = []
    for record in records:
        source = record["source"]
        links = {("origin", source["origin"]), ("input", source["input_sha256"])}
        ids = [record["run_id"]]
        for bucket in buckets[:]:
            if links & bucket[0]:
                links.update(bucket[0])
                ids.extend(bucket[1])
                buckets.remove(bucket)
        buckets.append((links, ids))
    return [
        {
            "origins": sorted(value for kind, value in links if kind == "origin"),
            "input_sha256": sorted(value for kind, value in links if kind == "input"),
            "run_ids": sorted(ids),
        }
        for links, ids in buckets
    ]


def same_claim(left, right):
    keys = ("creation_version", "type", "target", "scope", "effect")
    return all(left[key] == right[key] for key in keys)


def groups(state, head):
    version = state.version(head)
    decisions = state.decisions(head)
    config = state.config
    threshold = config["threshold"]
    closed = {candidate: event["decision"] for event in decisions for candidate in event["closed"]}
    patches = {}
    support = defaultdict(list)
    for record in state.contributions("pending"):
        if record["mode"] != config["mode"]:
            continue
        patch = candidate_patch(record)
        identifier = digest(patch)[:32]
        patches[identifier] = patch
        support[identifier].append(record)

    results = {}
    for identifier, patch in patches.items():
        records = support[identifier]
        clusters = evidence_groups(records)
        status = "eligible" if len(clusters) >= threshold else "pending"
        if patch["creation_version"] != version:
            status = "stale"
        results[identifier] = {
            "id": identifier,
            "patch": patch,
            "status": closed.get(identifier, status),
            "supporting_runs": [record["run_id"] for record in records],
            "evidence_groups": clusters,
        }

    for group in results.values():
        group["possible_paraphrases"] = [
            peer["id"] for peer in results.values()
            if peer is not group and same_claim(group["patch"], peer["patch"])
        ]
    return results


def lookup(state, head, candidate):
    result = groups(state, head).get(candidate)
    if result is None:
        raise ValueError("unknown candidate ID")
    return result


def corroborate(state, head, candidate, also=()):
    observed = groups(state, head)
    identifiers = [candidate, *also]
    if len(set(identifiers)) != len(identifiers):
        raise ValueError("a candidate can only be included once")
    active = [observed.get(identifier) for identifier in identifiers]
    if any(group is None or group["status"] not in {"pending", "eligible"} for group in active):
        raise ValueError("candidate or supporting variant is unknown, stale, or closed")
    patch = active[0]["patch"]
    if any(not same_claim(patch, group["patch"]) for group in active[1:]):
        raise ValueError("a variant must match the base version, edit type, target, scope, and effect")
    records = [
        state.get("pending", run_id) for group in active for run_id in group["supporting_runs"]
    ]
    clusters = evidence_groups(records)
    required = state.config["threshold"]
    if len(clusters) < required:
        raise ValueError(f"needs {required} distinct evidence groups, has {len(clusters)}")
    return patch, clusters


def apply_patch(rules, patch):
    next_rules = rules.copy()
    target = patch["target"]
    if patch["type"] == "REMOVE":
        del next_rules[target]
    else:
        next_rules[target] = patch["change"]
    if next_rules == rules:
        raise ValueError("candidate makes no change")
    return next_rules


def regression_suite():
    return [case for case in fixtures().values() if case["split"] == "regression"]


def suite_digest(suite):
    return digest({"cases": suite, "checker": CHECKER, "contract": CONTRACT})


def evaluate(state, candidate, also=()):
    head = state.head()
    patch, evidence = corroborate(state, head, candidate, also)
    version = patch["creation_version"]
    baseline = state.rules(version)
    trial = apply_patch(baseline, patch)
    cases = regression_suite()
    pairs = []
    for case in cases:
        before = execute(state, case, version, baseline, "eval_baseline")
        after = execute(state, case, version, trial, "eval_candidate")
        pairs.append({
            "case": case["id"],
            "baseline": before["id"],
            "candidate": after["id"],
            "baseline_status": before["task_status"],
            "candidate_status": after["task_status"],
        })
    completed = all(
        pair[field] in {"success", "failure"}
        for pair in pairs for field in ("baseline_status", "candidate_status")
    )
    regressions = [pair["case"] for pair in pairs
                   if pair["baseline_status"] == "success" and pair["candidate_status"] != "success"]
    improvements = [pair["case"] for pair in pairs
                    if pair["baseline_status"] == "failure" and pair["candidate_status"] == "success"]
    result = {
        "id": uid(),
        "candidate": candidate,
        "confirmed_paraphrases": list(also),
        "base_version": version,
        "suite_sha256": suite_digest(cases),
        "candidate_rules_sha256": digest(trial),
        "mode": state.config["mode"],
        "pairs": pairs,
        "regressions": regressions,
        "improvements": improvements,
        "complete": completed,
        "passed": completed and not regressions and any(p["candidate_status"] == "success" for p in pairs),
        "evidence_groups": evidence,
    }
    state.put("evaluations", result["id"], result)
    return result


def event_details(state, decision, candidate, by, reason):
    if not by.strip() or not reason.strip():
        raise ValueError("reviewer and reason are required")
    return {
        "decision": decision,
        "candidate": candidate,
        "by": by.strip(),
        "reason": reason.strip(),
        "review_kind": "simulated_fixture" if state.config["mode"] == "fixture" else "operator_cli",
        "closed": [],
    }


def approve(state, candidate, evaluation_id, by, reason):
    with state.review_lock():
        head = state.head()
        receipt = state.get("evaluations", evaluation_id)
        version = state.version(head)
        if (receipt["candidate"] != candidate or receipt["base_version"] != version
                or receipt["mode"] != state.config["mode"] or not receipt["passed"]
                or receipt["suite_sha256"] != suite_digest(regression_suite())):
            raise ValueError("approval requires a passing evaluation for this candidate, mode, and current version")
        also = receipt["confirmed_paraphrases"]
        patch, evidence = corroborate(state, head, candidate, also)
        trial = apply_patch(state.rules(version), patch)
        if receipt["candidate_rules_sha256"] != digest(trial):
            raise ValueError("candidate rules changed since evaluation")
        event = event_details(state, "approved", candidate, by, reason)
        event.update({"base_version": version, "evaluation": evaluation_id,
                      "evidence_groups": evidence, "closed": [candidate, *also]})
        return state.record_decision(head, event, trial)


def reject(state, candidate, by, reason):
    with state.review_lock():
        head = state.head()
        group = lookup(state, head, candidate)
        if group["status"] not in {"eligible", "pending"}:
            raise ValueError("candidate is stale or closed")
        event = event_details(state, "rejected", candidate, by, reason)
        event.update({"base_version": group["patch"]["creation_version"], "closed": [candidate]})
        return state.record_decision(head, event)


def restore(state, version, by, reason):
    with state.review_lock():
        head = state.head()
        current = state.version(head)
        if version not in {line.split()[0] for line in state.versions()}:
            raise ValueError("restore requires a full approved creation version from versions")
        rules = state.rules(version)
        if state.rules(current) == rules:
            raise ValueError("these rules are already active")
        event = event_details(state, "restored", version, by, reason)
        event.update({"base_version": current, "restored_from": version})
        return state.record_decision(head, event, rules)
