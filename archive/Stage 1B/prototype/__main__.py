"""Command line for the Stage 1B lifecycle."""

import argparse
import json
import sys

from . import review
from .models import ExecutionError, Ollama
from .state import State
from .task import fixtures
from .workflow import execute


def positive(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def port_number(value):
    number = positive(value)
    if number > 65535:
        raise argparse.ArgumentTypeError("must be at most 65535")
    return number


def parser():
    root = argparse.ArgumentParser(description=__doc__)
    root.add_argument("--state", default=".state", help="experiment state directory")
    commands = root.add_subparsers(dest="command", required=True)

    init = commands.add_parser("init", help="seed a new isolated experiment")
    init.add_argument("--mode", choices=("fixture", "ollama"), required=True)
    init.add_argument("--threshold", type=positive, default=2)
    init.add_argument("--model", help="exact installed local Ollama tag")
    init.add_argument("--port", type=port_number, default=11434)

    run = commands.add_parser("run", help="execute and reflect on a learning case")
    run.add_argument("case")
    commands.add_parser("cases", help="list case IDs by split")
    commands.add_parser("pending", help="list candidate edits, eligibility and evidence groups")
    supporting = commands.add_parser("show", help="show a candidate and its supporting observations")
    supporting.add_argument("candidate")

    for collection in ("runs", "validations", "evaluations"):
        inspect = commands.add_parser(collection, help=f"inspect {collection} records")
        inspect.add_argument("id", nargs="?")

    evaluate = commands.add_parser("evaluate", help="compare an eligible edit with the current version")
    evaluate.add_argument("candidate")
    evaluate.add_argument("--also", action="append", default=[], metavar="CANDIDATE",
                          help="affirm a reviewed paraphrase with the same operation, scope and effect")

    for action in ("approve", "reject", "restore"):
        decide = commands.add_parser(action, help=f"record an operator decision to {action}")
        decide.add_argument("version" if action == "restore" else "candidate")
        decide.add_argument("--by", required=True)
        decide.add_argument("--reason", required=True)
        if action == "approve":
            decide.add_argument("--evaluation", required=True)
    commands.add_parser("versions", help="show approved creation versions")
    commands.add_parser("decisions", help="show the Git-backed review ledger")
    return root


def dispatch(args):
    state = State(args.state)
    command = args.command
    if command == "cases":
        return {key: case["split"] for key, case in fixtures().items()}
    if command == "init":
        config = {"mode": args.mode, "threshold": args.threshold}
        if args.mode == "ollama":
            model = Ollama(args.model, args.port)
            config.update({"model": args.model, "port": args.port, "digest": model.identifier["digest"]})
        elif args.model:
            raise ValueError("--model applies to Ollama mode")
        state.init(config)
        return {"config": config, "creation_version": state.version(state.head())}

    if command == "run":
        case = fixtures().get(args.case)
        if case is None or case["split"] != "learning":
            raise ValueError("choose a learning case from cases")
        version = state.version(state.head())
        return execute(state, case, version, state.rules(version))
    if command == "evaluate":
        return review.evaluate(state, args.candidate, args.also)

    if command == "approve":
        return {"git_commit": review.approve(state, args.candidate, args.evaluation, args.by, args.reason)}
    if command == "reject":
        return {"git_commit": review.reject(state, args.candidate, args.by, args.reason)}
    if command == "restore":
        return {"git_commit": review.restore(state, args.version, args.by, args.reason)}

    head = state.head()
    if command in {"runs", "validations", "evaluations"}:
        if args.id:
            return state.get(command, args.id)
        if command == "validations":
            return state.contributions(command)
        return state.list(command)
    if command == "pending":
        return review.groups(state, head)
    if command == "show":
        group = review.lookup(state, head, args.candidate)
        return {"group": group, "records": [state.get("pending", run_id) for run_id in group["supporting_runs"]]}
    if command == "decisions":
        return state.decisions(head)
    return state.versions()


def main():
    try:
        result = dispatch(parser().parse_args())
    except (ValueError, OSError, ExecutionError) as error:
        print(f"Stage 1B: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=True))
    if isinstance(result, dict) and result.get("task_status") == "execution_error":
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
