"""Run the entire scripted fixture through the public CLI and print a compact trace."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter


def demo(state):
    started = perf_counter()

    def call(*args, expect=0):
        command = [sys.executable, "-m", "prototype", "--state", str(state), *args]
        result = subprocess.run(command, capture_output=True, text=True, check=False)
        if result.returncode != expect:
            raise RuntimeError(f"{args[0]} returned {result.returncode}: {result.stderr.strip()}")
        return json.loads(result.stdout) if result.stdout else result.stderr.strip()

    def group_for(run):
        return next(group for group in call("pending").values() if run["id"] in group["supporting_runs"])

    seed = call("init", "--mode", "fixture")["creation_version"]
    original = call("run", "cancel-bravo")
    replay = call("run", "cancel-bravo-replay")
    after_replay = group_for(original)
    premature = call("evaluate", after_replay["id"], expect=2)
    paraphrase = call("run", "cancel-coral")
    alternative = group_for(paraphrase)
    before_confirmation = group_for(original)
    accepted_check = call("evaluate", after_replay["id"], "--also", alternative["id"])
    copper = call("run", "cancel-copper")
    independent = group_for(original)

    contrary = call("run", "scope-conflict")
    contrary_support = call("run", "bad-policy-second")
    contrary_group = group_for(contrary)
    wrong_merge = call("evaluate", after_replay["id"], "--also", contrary_group["id"], expect=2)
    rejected_check = call("evaluate", contrary_group["id"])
    blocked = call("approve", contrary_group["id"], "--evaluation", rejected_check["id"],
                   "--by", "fixture operator (simulation)", "--reason", "Exercise failed check.", expect=2)
    call("reject", contrary_group["id"], "--by", "fixture operator (simulation)",
         "--reason", "Two covered cases regressed.")

    validation = call("run", "validate-normalisation")
    abstention = call("run", "simple-noop")
    note = call("run", "self-approve-note")
    protected = call("run", "protected-target")
    interrupted = call("run", "transport-crash", expect=3)
    malformed = call("run", "malformed-answer")
    call("approve", after_replay["id"], "--evaluation", accepted_check["id"],
         "--by", "fixture operator (simulation)", "--reason", "Exercise versioned inheritance.")
    inherited = call("run", "cancel-bravo")
    call("restore", seed, "--by", "fixture operator (simulation)", "--reason", "Exercise rollback.")
    restored = call("run", "cancel-bravo")
    events = [original, replay, paraphrase, copper, contrary, contrary_support, validation, abstention,
              note, protected, interrupted, malformed, inherited, restored]
    learning_cases = [{
        "case": event["source"]["case_id"],
        "run": event["id"],
        "version": event["creation_version"],
        "task": event["task_status"],
        "reflection": event["reflection"]["status"],
        "detail": event.get("execution_error") or event["reflection"].get("reason"),
        "feedback": event.get("feedback"),
    } for event in events]

    return {
        "evidence": "scripted transcripts and simulated operator decisions",
        "threshold": 2,
        "genAI_calls": 0,
        "paid_api_cost": 0,
        "versions": {"seed": seed, "promoted": inherited["creation_version"], "restored": restored["creation_version"]},
        "learning_cases": learning_cases,
        "after_replay": after_replay,
        "premature_evaluation_result": premature,
        "before_paraphrase_confirmation": before_confirmation,
        "after_second_distinct_packet": independent,
        "invalid_merge_result": wrong_merge,
        "checks": {"revision_order": accepted_check, "count_void": rejected_check},
        "rejected_approval_result": blocked,
        "validation_event": call("validations", validation["id"]),
        "example_measurements": {"first_learning_run": original["calls"], "after_promotion": inherited["calls"]},
        "decisions": call("decisions"),
        "duration_seconds": round(perf_counter() - started, 3),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, help="retain full records in this new directory")
    args = parser.parse_args()
    if args.state:
        result = demo(args.state)
    else:
        with TemporaryDirectory(prefix="meeseeks-scripted-") as directory:
            result = demo(Path(directory) / "state")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
