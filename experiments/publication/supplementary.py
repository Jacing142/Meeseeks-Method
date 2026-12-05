"""Supplementary retrospective measures cited in the final manuscript (evidence EV22 to EV29).

This is a separate data path from reproduce.py. It uses only the standard library, opens every
SQLite store with mode=ro&immutable=1, and never imports the experiment packages.

    python experiments/publication/supplementary.py            # print the values as JSON
    python experiments/publication/supplementary.py --check    # compare with supplementary.json
    python experiments/publication/supplementary.py --output PATH
"""
import argparse
import ast
import collections
import csv
import json
import random
import sqlite3
import sys
from contextlib import closing
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN2 = ROOT / "experiments" / "meeseeks_run2"
EXPECTED = Path(__file__).with_name("supplementary.json")
DEFECTS = ("E1", "E2", "E3", "R1")  # R1 is the data's code for the inconsistent reminder


def connect(path):
    if not path.is_file():
        raise SystemExit(f"Missing record store: {path}")
    return sqlite3.connect(f"file:{path.as_posix()}?mode=ro&immutable=1", uri=True)


def records(db, kind):
    return [(i, json.loads(b)) for i, b in db.execute("select id, body from records where kind=? order by seq", (kind,))]


def literal(value):
    return ast.literal_eval(value) if isinstance(value, str) else value


def mcnemar(only_first, only_second):
    n, k = only_first + only_second, min(only_first, only_second)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0


def routing_headroom(db, bank):
    solvable = {t["id"]: t["labels"]["solvable"] for f in bank.values() for s in f["sets"].values() for t in s}
    eps = {(d["arm"], d["task"]): d for i, d in records(db, "episode") if i.startswith("partA/")}
    tasks = sorted(t for (a, t) in eps if a == "M" and solvable[t])
    decisions = lambda e: [c for c in e["calls"] if c["call"] == "decision"]
    output = lambda e: sum(c["usage"]["output_tokens"] for c in decisions(e))
    arms = {}
    for arm in "MOX":
        inp = sum(c["usage"]["input_tokens"] for t in tasks for c in decisions(eps[(arm, t)]))
        out = sum(output(eps[(arm, t)]) for t in tasks)
        arms[arm] = {"tasks": len(tasks), "input_share_pct": round(100 * inp / (inp + out), 1),
                     "one_decision_tasks": sum(len(decisions(eps[(arm, t)])) == 1 for t in tasks),
                     "output_per_task": round(out / len(tasks))}
    savings = {}
    for control in "OX":
        def saving(idx):
            return 1 - sum(output(eps[("M", tasks[i])]) for i in idx) / sum(output(eps[(control, tasks[i])]) for i in idx)
        rng, n = random.Random(11), len(tasks)
        draws = sorted(saving([rng.randrange(n) for _ in range(n)]) for _ in range(10000))
        savings[control] = [round(100 * saving(range(n)), 1), round(100 * draws[249]), round(100 * draws[9749])]
    return {"arms": arms, "output_only_saving_pct_point_low_high": savings}


def puzzles(db):
    eps = {(d["arm"], d["task"]): d for i, d in records(db, "episode") if i.startswith("kk/")}
    tasks = sorted({t for _, t in eps})
    answers = lambda e: [c for c in literal(e["calls"]) if c["call"] == "answer"]
    first = {a: {t: literal(eps[(a, t)]["first_attempt"]) in (True, "True") for t in tasks} for a in "MOX"}
    arms = {}
    for a in "MOX":
        attempts = sum(len(answers(eps[(a, t)])) for t in tasks)
        out = sum(c["usage"]["output_tokens"] for t in tasks for c in answers(eps[(a, t)]))
        arms[a] = {"puzzles": len(tasks), "first_attempt": sum(first[a].values()), "answer_attempts": attempts,
                   "answer_output": out, "output_per_attempt": round(out / attempts)}
    contrasts = {}
    for x, y in (("M", "O"), ("M", "X"), ("O", "X")):
        b = sum(first[x][t] and not first[y][t] for t in tasks)
        c = sum(first[y][t] and not first[x][t] for t in tasks)
        contrasts[f"{x}-{y}"] = [b, c, round(mcnemar(b, c), 3)]
    return {"arms": arms, "first_attempt_discordant_and_exact_p": contrasts}


def checks(db, hidden):
    versions = dict(records(db, "version"))
    evaluations = collections.defaultdict(dict)
    for _, d in records(db, "evaluation"):
        evaluations[d["unit"]][(d["role"], d["task"], d["stage"])] = d
    rows = []
    for i, d in records(db, "opportunity"):
        if d["result"] == "no_candidate":
            rows.append(None)
            continue
        flaws = hidden[d["rep"]]["flaw_key"]["flaws"]
        paragraphs = {s["paragraph"]: n for n, s in flaws.items()}
        gates = {s["gate"]: n for n, s in flaws.items()}
        rules, con = versions[d["version"]]["rules"], d["contribution"]
        targets = [rules[t - 1]["id"] for t in con.get("targets") or [] if 0 < t <= len(rules)]
        defect = (sorted({paragraphs[t] for t in targets if t in paragraphs})
                  or sorted({gates[g] for g in d.get("gates_mentioned", []) if g in gates}) or ["other"])
        pair = (versions[d["version"]]["digest"], con["operation"], tuple(targets), str(con.get("after")),
                (con.get("text") or "").strip())
        units = [k for k in evaluations if k.startswith(i + "/s1")]
        ev = evaluations[units[0]] if units else {}
        discordant = sensitive = 0
        for task in d["stage1"]["cases"]:
            b, c = ev.get(("baseline", task, 1)), ev.get(("candidate", task, 1))
            if b is None or c is None:
                continue
            discordant += b["passed"] != c["passed"]
            sensitive += any(b["category"] == "affected_" + f for f in defect)
        rows.append({"defect": "/".join(defect), "result": d["result"], "pair": pair,
                     "discordant": discordant, "sensitive": sensitive, "label": f"{d['rep']} {d['arm']} g{d['group']}"})
    done = [r for r in rows if r]
    histogram = collections.Counter(r["discordant"] for r in done)
    return {"opportunities": len(rows), "empty": len(rows) - len(done), "checks": len(done),
            "outcomes": dict(sorted(collections.Counter(r["result"] for r in done).items())),
            "by_defect": dict(sorted(collections.Counter(r["defect"] for r in done).items())),
            "distinct_guide_pairs": len({r["pair"] for r in done}),
            "discordance_histogram": {str(k): histogram[k] for k in sorted(histogram)},
            "checks_with_at_most_one_discordant": sum(r["discordant"] <= 1 for r in done),
            "transition_repair_sensitive_cases": [r["sensitive"] for r in done if r["defect"] in ("E1", "E2", "E3")]}


def learning(db, hidden, bank):
    category = {t["id"]: t.get("category") for f in bank.values() for s in f["sets"].values() for t in s}
    versions = dict(records(db, "version"))
    quality = {}
    for i, b in records(db, "quality"):
        if i.startswith("learning/") and (i.endswith("/recheck") or b["key"] not in quality):
            quality[b["key"]] = b["category"]
    episodes = {i: d for i, d in records(db, "episode") if i.startswith("learning/")}

    def addressed(d):
        flaws = hidden[d["rep"]]["flaw_key"]["flaws"]
        con = literal(d["contribution"]).get("contribution") or {}
        rules = versions[d["version"]]["rules"]
        ids = {rules[t - 1]["id"] for t in con.get("targets") or [] if isinstance(t, int) and 0 < t <= len(rules)}
        return {f for f, s in flaws.items() if s["paragraph"] in ids}

    stages = {f: collections.Counter() for f in DEFECTS}
    for i, d in episodes.items():
        if d.get("arm") not in ("M", "O", "D"):
            continue
        flaws = hidden[d["rep"]]["flaw_key"]["flaws"]
        exposed = set()
        for event in literal(d["events"]):
            for o in event.get("observations") or []:
                for f, s in flaws.items():
                    if o["gate"] != s["gate"] or o["state_before"] != s["state"]:
                        continue
                    if f == "E2" and o["result"] == "REJECTED" and o["code"] == "GATE_REFUSED":
                        exposed.add(f)
                    if f != "E2" and o["result"] == "MOVED":
                        exposed.add(f)
        edits = addressed(d)
        for f in DEFECTS:
            stages[f]["tagged_executions"] += category.get(d["task"]) == "affected_" + f
            stages[f]["exposed_episodes"] += f in exposed
            stages[f]["edits"] += f in edits
            stages[f]["correct_edits"] += f in edits and quality.get(i) == "CORRECT_REPAIR"
            stages[f]["edits_from_exposed"] += f in edits and f in exposed

    snapshots = {}
    for _, b in records(db, "pool_snapshot"):
        for c in b["clusters"]:
            snapshots[(b["rep"], c["cluster"])] = c  # the last snapshot holds the final membership
    members = collections.defaultdict(collections.Counter)
    for (rep, cluster), c in snapshots.items():
        if cluster[0] not in "MO":
            continue
        group = "corroborated" if len(c["members"]) >= 2 else "singleton"
        for x in c["members"]:
            target = sorted(addressed(episodes[x])) or ["other"]
            members[f"{group} {target[0]}"][quality.get(x)] += 1
    return {"per_defect": {f: dict(sorted(s.items())) for f, s in stages.items()},
            "mo_members_by_group_and_target_paragraph": {k: dict(sorted(v.items())) for k, v in sorted(members.items())}}


def held_out():
    with open(RUN2 / "live" / "evaluations.csv", newline="", encoding="utf-8") as handle:
        rows = [r for r in csv.DictReader(handle) if r["kind"] == "final_doc"]
    score = collections.Counter((r["doc"], r["rep"]) for r in rows if r["passed"] == "True")
    docs = sorted({r["doc"] for r in rows})
    by_rep = {d: [score[(d, "rep1")], score[(d, "rep2")]] for d in docs}
    return {"successes_rep1_rep2_of_24": by_rep,
            "identical_text_pooled": [sum(sum(by_rep[d]) for d in "SMO"), 6 * 24]}


def costs():
    charged = collections.Counter()
    with closing(connect(RUN2 / "live" / "ledger.sqlite")) as db:
        for phase, value in db.execute("select phase, charged from calls"):
            charged[phase] += value or 0
    dollars = lambda total: round(total / 1e9, 4)
    out = {}
    for rep in ("rep1", "rep2"):
        base = f"learning/{rep}/"
        out[rep] = {
            "learning_overhead": {a: dollars(sum(charged[base + a + s] for s in ("/contribution", "/judge", "/check"))) for a in "MOD"},
            "execution": {a: dollars(charged[base + a]) for a in "MOD"},
            "optimisers": {"guide_only": dollars(charged[base + "R1"]), "trace_informed": dollars(charged[base + "R2"])},
            "persistent": dollars(charged[base + "P"])}
    return out


def calculate():
    bank = json.loads((RUN2 / "data" / "routing_tasks.json").read_text(encoding="utf-8"))["families"]
    hidden = json.loads((RUN2 / "hidden" / "routing.json").read_text(encoding="utf-8"))["families"]
    with closing(connect(RUN2 / "live" / "run.sqlite")) as db:
        return {"h1_headroom": routing_headroom(db, bank), "knights_and_knaves": puzzles(db),
                "checks": checks(db, hidden), "learning": learning(db, hidden, bank),
                "held_out": held_out(), "costs_usd_conservative": costs()}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="compare with supplementary.json")
    parser.add_argument("--output", type=Path, help="write the JSON result to this path")
    args = parser.parse_args()
    result = json.loads(json.dumps(calculate()))
    text = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    if args.check:
        expected = json.loads(EXPECTED.read_text(encoding="utf-8"))
        if result != expected:
            for key in expected:
                if result.get(key) != expected[key]:
                    print(f"Mismatch in {key}", file=sys.stderr)
            raise SystemExit(1)
        print("All supplementary values match supplementary.json.")
    elif not args.output:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
