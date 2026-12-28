"""Recalculate the publication tables from archived SQLite records, entirely offline."""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
from itertools import combinations
from math import exp, log
from random import Random
from statistics import mean
import json
from pathlib import Path
import sqlite3

from paired import binary, efficiency, holm

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[1]


def records(connection, kind):
    return [json.loads(body) for (body,) in connection.execute(
        "SELECT body FROM records WHERE kind = ? ORDER BY seq", (kind,))]


def by_task(episodes, arm, outcome):
    selected = [r for r in episodes if r["arm"] == arm]
    result = {r["task"]: outcome(r) for r in selected}
    if len(result) != len(selected):
        raise ValueError(f"Duplicate task for arm {arm} in a matched comparison")
    return result


def routing(episodes):
    part_a = [r for r in episodes if r["set"] == "partA"]
    solvable = [r for r in part_a if r["summary"]["solvable"]]
    impossible = [r for r in part_a if not r["summary"]["solvable"]]

    def decision_tokens(r):
        return sum(c["usage"]["input_tokens"] + c["usage"]["output_tokens"]
                   for c in r["calls"] if c["call"] in ("decision", "decision_tool"))

    def problem(r):
        fields = ("attempted_violations", "invalid_submissions_blind", "invalid_submissions_contradicted")
        return any(r["summary"][f] > 0 for f in fields)

    outcomes, summary = {}, {}
    for arm in "MOX":
        ok = by_task(solvable, arm, lambda r: r["outcome"] == "verified")
        tokens = by_task(solvable, arm, decision_tokens)
        problems = by_task(impossible, arm, problem)
        outcomes[arm] = (ok, {key: (n, ok[key]) for key, n in tokens.items()}, problems)
        summary[arm] = {"solvable_n": len(ok), "verified": sum(ok.values()),
                        "tokens_per_verified": round(sum(tokens.values()) / sum(ok.values()), 4),
                        "impossible_n": len(problems), "problem_episodes": sum(problems.values())}
    comparisons = {}
    for control in "OX":
        a, b = outcomes["M"], outcomes[control]
        comparisons[control] = {"completion": binary(a[0], b[0]),
                                "efficiency": efficiency(a[1], b[1]),
                                "problem": binary(a[2], b[2])}
    routes = [r for r in episodes if r["kind"] == "route"]
    return {"arms": summary, "M_vs_control": comparisons,
            "restricted_attempts": sum(r["summary"]["attempted_violations"] for r in routes),
            "interactive_episode_counts": dict(Counter(r["set"] for r in routes))}


def puzzle_family(episodes):
    k = [r for r in episodes if r["set"] == "kk"]
    result, outcomes = {}, {}
    for arm in "MOX":
        def tokens(r):
            return sum(c["usage"]["output_tokens"] for c in r["calls"] if c["call"] == "answer")
        ok = by_task(k, arm, lambda r: r["outcome"] == "verified")
        first = by_task(k, arm, lambda r: r["first_attempt"])
        answers = by_task(k, arm, tokens)
        all_calls = by_task(k, arm, lambda r: sum(c["usage"]["output_tokens"] for c in r["calls"]))
        nothing = by_task(k, arm, lambda r: r["contribution"]["valid"]
                          and r["contribution"]["contribution"]["operation"] == "NOTHING")
        attempts = sum(r["attempts"] for r in k if r["arm"] == arm)
        result[arm] = {"tasks": len(ok), "verified": sum(ok.values()), "first_attempt": sum(first.values()),
                       "attempts": attempts, "answer_output_tokens": sum(answers.values()),
                       "all_call_output_tokens": sum(all_calls.values()),
                       "answer_tokens_per_verified": round(sum(answers.values()) / sum(ok.values()), 4)}
        outcomes[arm] = {"first": first, "verified": ok, "nothing": nothing, "answers": answers, "all_calls": all_calls}

    effort = {}
    for arm in "MOX":
        effort[arm] = {}
        for r in k:
            if r["arm"] == arm:
                answers = [c["usage"]["output_tokens"] for c in r["calls"] if c["call"] == "answer"]
                effort[arm][r["task"]] = {"first": answers[0], "mean_per_attempt": mean(answers)}

    def paired_geometric(control, measure):
        # This descriptive comparison gives each puzzle equal weight. Match the +1 convention.
        logs = [log((effort["M"][task][measure] + 1) / (effort[control][task][measure] + 1))
                for task in sorted(effort["M"])]
        rng = Random(1)
        boot = sorted(exp(mean(rng.choices(logs, k=len(logs)))) for _ in range(4000))
        return {"M_over_control": round(exp(mean(logs)), 5),
                "ci95": [round(boot[100], 5), round(boot[3900], 5)]}

    def family(scope):
        estimates, p_values = {}, {}
        for control in "OX":
            a, b = outcomes["M"], outcomes[control]
            tokens = lambda arm: {t: (arm[scope][t], ok) for t, ok in arm["verified"].items()}
            ratio = efficiency(tokens(a), tokens(b))
            measures = {"accuracy": binary(a["verified"], b["verified"]),
                        "efficiency": ratio, "restraint": binary(a["nothing"], b["nothing"])}
            estimates[control] = measures
            for name, s in measures.items():
                p_values[(control, name)] = s["bootstrap_tail_p"] if name == "efficiency" else s["mcnemar_p"]
        for (control, name), p in holm(p_values).items():
            estimates[control][name]["holm_p"] = p
        return estimates

    # First-answer success was exploratory. It is excluded from both six-test Holm families.
    return {"arms": result, "registered_answer_only": family("answers"),
            "archived_all_calls": family("all_calls"),
            "exploratory_answer_length_ratios": {c: {m: paired_geometric(c, m) for m in ("first", "mean_per_attempt")}
                                                 for c in "OX"},
            "exploratory_first_attempt": {c: binary(outcomes["M"]["first"], outcomes[c]["first"]) for c in "OX"}}


def guide_outcomes(rows, snapshots):
    docs = defaultdict(dict)
    for r in rows:
        key = (r["rep"], r["task"])
        if key in docs[r["doc"]]:
            raise ValueError("Duplicate final document evaluation")
        docs[r["doc"]][key] = r["passed"]
    totals = {}
    for name, cases in docs.items():
        totals[name] = {rep: sum(ok for (which, task), ok in cases.items() if which == rep)
                        for rep in sorted({rep for rep, task in cases})}
    identical = []
    for s in snapshots:
        rep = s["rep"]
        # Read the frozen text, rather than assuming which arms stayed at the start.
        final_text = {label: tuple(p["text"] for p in document) for label, document in s["docs"].items() if label in ("S", "M", "O", "D")}
        for a, b in combinations(("S", "M", "O", "D"), 2):
            if final_text[a] == final_text[b]:
                keys = [key for key in docs[a] if key[0] == rep]
                identical.append({"rep": rep, "documents": [a, b], "pairs": len(keys),
                                  "discordant": sum(docs[a][k] != docs[b][k] for k in keys),
                                  "difference_in_successes": totals[a][rep] - totals[b][rep]})
    return {"successes_by_rep": totals,
            "pooled_fixed_guides_vs_S": {name: binary(cases, docs["S"]) for name, cases in docs.items() if name != "S"},
            "identical_text_comparisons": identical}


def trace_measures(root, db, episodes):
    route_dir = root / "meeseeks_run2"
    families = json.loads((route_dir / "data" / "routing_tasks.json").read_text())["families"]
    hidden = json.loads((route_dir / "hidden" / "routing.json").read_text())["families"]
    category = {task["id"]: task["category"] for family in families.values()
                for bank in family["sets"].values() for task in bank}
    learning = [e for e in episodes if e["set"] == "learning" and e["arm"] in ("M", "O", "D")]

    def exposed(e):
        flaw = hidden[e["rep"]]["flaws"]["E3"]
        return any(o["gate"] == flaw["gate"] and o["state_before"] == flaw["state"]
                   and o["result"] == "MOVED" for event in e["events"] for o in event.get("observations", []))

    exposures = [e for e in learning if exposed(e)]
    targeted = [e for e in learning if category[e["task"]] == "affected_E3"]
    ratings = defaultdict(list)
    for r in records(db, "quality"):
        ratings[r["key"]].append(r)
    # The run's rule assigns an E3 repair to a contribution editing its planted gate paragraph.
    final_ratings = {key: timeline[-1] for key, timeline in ratings.items()}
    proposals = {r["proposal"]["id"]: r["proposal"] for r in records(db, "pool_event") if r["event"] == "proposal"}
    e3_repairs = []
    for e in exposures:
        gate = hidden[e["rep"]]["flaws"]["E3"]["gate"]
        gate_ids = {p["id"] for p in families[e["rep"]]["start_doc"] if p["text"].startswith("Gate " + gate + ":")}
        targets = proposals.get(e["agent"], {}).get("target_ids", [])
        if gate_ids.intersection(targets) and final_ratings[e["agent"]]["category"] == "CORRECT_REPAIR":
            e3_repairs.append(e["agent"])
    ending_o_pool = max((s for s in records(db, "pool_snapshot") if s["rep"] == "rep2" and s["arm"] == "O"),
                        key=lambda s: s["group"])
    examples = {}
    for cluster in ending_o_pool["clusters"]:
        if cluster["cluster"] in ("O-c007", "O-c009"):
            examples[cluster["cluster"]] = [{"unit": member, "method": final_ratings[member]["method"],
                                            "category": final_ratings[member]["category"]}
                                           for member in cluster["members"]]
    judges = records(db, "judgement")
    opportunities = records(db, "opportunity")
    return {"E3": {"temporary_learning_episodes": len(learning), "tagged_episodes": len(targeted),
                   "distinct_tagged_tasks": len({e["task"] for e in targeted}),
                   "verified_tagged": sum(e["outcome"] == "verified" for e in targeted),
                   "exposed_and_tagged": sum(exposed(e) for e in targeted),
                   "exposures_any_category": len(exposures), "distinct_exposed_tasks": len({e["task"] for e in exposures}),
                   "exposures_by_task_category": dict(Counter(category[e["task"]] for e in exposures)),
                   "exposed_episode_ids": sorted(e["agent"] for e in exposures), "correct_E3_proposal_ids": sorted(e3_repairs)},
            "quality": {"learning_final_categories": dict(Counter(final_ratings[e["agent"]]["category"] for e in learning)),
                        "rerated_items": sum(len(t) > 1 for t in ratings.values()),
                        "reratings_changing_category": sum(t[0]["category"] != t[-1]["category"] for t in ratings.values()),
                        "rep2_O_cluster_rating_examples": examples},
            "candidate_opportunities": dict(Counter(r["result"] for r in opportunities)),
            "semantic_pair_comparisons": len(judges)}


def calculate(root):
    root = root / "experiments"
    dbfile = root / "meeseeks_run2" / "live" / "run.sqlite"
    if not dbfile.is_file():
        raise FileNotFoundError(f"Archived Run 2 database not found at {dbfile}")
    uri = dbfile.resolve().as_uri() + "?mode=ro&immutable=1"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        episodes = records(db, "episode")
        return {"routing": routing(episodes), "knights_and_knaves": puzzle_family(episodes),
                "held_out_guides": guide_outcomes(records(db, "final_doc"), records(db, "snapshot")),
                "learning_traces": trace_measures(root, db, episodes)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=REPOSITORY, help="Repository containing the archived run directories")
    parser.add_argument("--check", action="store_true", help="Compare with the committed expected.json")
    parser.add_argument("--output", type=Path, help="Write full calculated JSON to a chosen path")
    parser.add_argument("--figures", type=Path, help="Write the three publication PNGs to a chosen directory (requires Matplotlib)")
    args = parser.parse_args()
    data = calculate(args.root)
    formatted = json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.check or not (args.output or args.figures):
        expected = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))
        if data != expected:
            raise SystemExit("Calculated values differ from expected.json. Use --output to inspect.")
        print("All publication tables match expected.json.")
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(formatted, encoding="utf-8")
    if args.figures:
        from figures import render
        render(data, args.figures)


if __name__ == "__main__":
    main()
