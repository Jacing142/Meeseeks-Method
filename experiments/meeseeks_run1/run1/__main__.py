"""Command line. Run from the meeseeks_run1 folder:  py -m run1 <command>"""
import argparse
import json
import shutil
import sys
from pathlib import Path
from .common import ROOT, Store, load


def _fake_script():
    from . import puzzles
    from .fake import LONG, Script
    bank = puzzles.bank()
    s = bank["sets"]["stream"]
    big = LONG + " " + LONG  # far over the 2,000-token instructions cap
    tools = {s[0]["id"]: [("save_note", {"text": "Check for a second solution before answering UNIQUE."})],
             s[1]["id"]: [("save_note", {"text": "Temporary note."}), ("update_instructions", {"new_text": "Solve carefully. Prove uniqueness."})],
             s[2]["id"]: [("delete_note", {"id": "n2"})],
             s[3]["id"]: [("update_instructions", {"new_text": big})]}
    return Script(bank, wrong_first=[s[1]["id"], s[5]["id"]], always_wrong=[s[2]["id"]],
                  incident_proofs=[s[6]["id"]], p_tools=tools)


def _fake_run(workdir, cap):
    from .fake import Fake
    from .runner import Run
    if Path(workdir).exists():
        shutil.rmtree(workdir)
    run = Run(workdir, Fake(_fake_script()), load(ROOT / "config" / "prices.dryrun.json"), cap, live=False, truncate_at=60_000,
              backoff=(0, 0))
    return run, run.run_all()


def checklist(main, stop_dir):
    from .ledger import Blocked, Ledger
    s = main.store
    agents = s.rows("agent")
    stream = [a for a in agents if a.get("unit", "").startswith("stream/")]
    contribs = {c["agent"] for c in s.rows("contribution")}
    att = s.rows("attempt")
    per_agent = {}
    for a in att:
        per_agent.setdefault(a["agent"], []).append(a)
    groups = [g for a in s.rows("agreement") for g in a["groups"]]
    checks = [r["result"] for r in s.rows("publication_check")]
    mem = s.get("p_snapshot", "final")["memory"]
    tool_out = [e for e in mem["log"] if e["event"] == "tool"]
    stop = Store(Path(stop_dir) / "run.sqlite", "fake")
    stop_events = [e for e in stop.rows("event") if e["event"] == "budget_stop"]
    stop_final = {(f["condition"], f["puzzle"]) for f in stop.rows("final")}
    # unknown-charge block, on a scratch ledger
    led = Ledger(Path(stop_dir) / "block_demo.sqlite", load(ROOT / "config" / "prices.dryrun.json"), 1)
    idx = led.reserve("demo", "M", 100, 100)
    led.unknown(idx, "simulated network loss")
    try:
        led.reserve("demo", "M", 100, 100)
        blocked = False
    except Blocked:
        blocked = True
    items = [
        ("first-attempt pass", any(a["first_attempt"] for a in stream)),
        ("rejection then retry pass", any(a["outcome"] == "verified" and not a["first_attempt"] for a in stream)),
        ("two rejections -> terminated, no contribution", any(a["outcome"] == "failed" and a["agent"] not in contribs
                                                              for a in stream if a["arm"] != "P")),
        ("no M/O agent made a call after termination (<=2 attempts, contribution only if verified)",
         all(len(v) <= 2 for k, v in per_agent.items() if k != "P") and all(a["outcome"] == "verified" for a in stream if a["agent"] in contribs)),
        ("contribution after verified answer", bool(contribs)),
        ("invalid contribution recorded and excluded", any(not c["valid"] for c in s.rows("contribution"))),
        ("agreement by exact match", any("exact" in g["how"] and g["operation"] != "NOTHING" for g in groups)),
        ("agreement by AI judge", any("judge" in g["how"] for g in groups)),
        ("judge said different", any(j["verdict"] == "different" for j in s.rows("judgement"))),
        ("NOTHING agreed recorded", any(a["nothing_agreed"] for a in s.rows("agreement"))),
        ("regression check blocked a harmful candidate", "regression" in checks),
        ("2,000-token cap blocked a candidate", "over_cap" in checks),
        ("automatic publication", "published" in checks and bool(s.rows("publication"))),
        ("rollback (owner command)", any(v["event"] == "restore" for v in s.rows("version"))),
        ("P save_note", any(e["tool"] == "save_note" and e["output"].startswith("ok") for e in tool_out)),
        ("P delete_note", any(e["tool"] == "delete_note" and e["output"].startswith("ok") for e in tool_out)),
        ("P update_instructions", any(e["tool"] == "update_instructions" and e["output"].startswith("ok") for e in tool_out)),
        ("P oversized instructions refused", any(e["tool"] == "update_instructions" and e["output"].startswith("error") for e in tool_out)),
        ("P truncation logged", any(e["event"] == "truncation" for e in mem["log"])),
        ("P-final forked full frozen history", len(mem["history"]) > 0 and any(f["condition"] == "P-final" for f in s.rows("final"))),
        ("budget stop ended the stream cleanly", bool(stop_events)),
        ("matched final test complete despite the stop (reserve held)", len(stop_final & {(c, p["id"]) for c in
                                                                                         ("M-final", "O-final", "P-final", "start-M", "start-O", "clean-M", "clean-O")
                                                                                         for p in main.final}) == 98),
        ("unknown charge blocks further calls", blocked),
        ("real spend $0 (fake model, no network)", main.client.mode == "fake"),
    ]
    return items


def cmd_dry_run(args):
    from . import report
    from .runner import rollback
    out = ROOT / "dry_run"
    main_dir, stop_dir = out / "main", out / "budget_stop"
    main, res = _fake_run(main_dir, 5.0)
    first_m = [v for v in main.store.rows("version") if v["line"] == "M"][0]
    rollback(main.store, "M", first_m["id"], "dry-run demonstration of owner rollback")
    stop, res_stop = _fake_run(stop_dir, args.stop_cap)
    report.build(main_dir, main_dir)
    report.build(stop_dir, stop_dir)
    items = checklist(main, stop_dir)
    lines = ["# Dry-run checklist", "", "Fake scripted model, $0 real spend. Simulated charges use Stage 4 planning rates.", "",
             f"Main run: {json.dumps(res['totals'])}", f"Budget-stop run (cap ${args.stop_cap}): stream stop = {bool(res_stop['stream_budget_stop'])}", "",
             "| path | observed |", "|---|---|"] + [f"| {k} | {'yes' if v else 'NO'} |" for k, v in items]
    (out / "CHECKLIST.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0 if all(v for _, v in items) else 1


def cmd_report(args):
    # Publication adaptation: refuse a missing store and build from a temporary copy so the archived
    # run directory is never opened read-write. Report contents are unchanged.
    import tempfile
    from pathlib import Path as _Path
    from . import report
    source = _Path(args.dir)
    if not (source / "run.sqlite").is_file():
        raise SystemExit(f"No run.sqlite in {source}. Refusing to create an empty store.")
    with tempfile.TemporaryDirectory() as tmp:
        copy = _Path(tmp) / source.name
        shutil.copytree(source, copy)
        print(report.build(copy, args.out or args.dir))


def cmd_rollback(args):
    from .runner import rollback
    s = Store(Path(args.dir) / "run.sqlite", "live")
    new = rollback(s, args.arm, args.version, args.reason)
    print(f"{args.arm} restored: new version {new['id']} (generation {new['generation']})")


def cmd_versions(args):
    s = Store(Path(args.dir) / "run.sqlite", args.mode)
    for v in s.rows("version"):
        print(v["line"], v["generation"], v["event"], v["id"])


def cmd_reconcile(args):
    from .ledger import Ledger
    led = Ledger(Path(args.dir) / "ledger.sqlite", load(args.prices), args.cap)
    if args.call is None:
        print(json.dumps(led.unresolved(), indent=1))
        return
    led.reconcile(args.call, int(round(args.usd * 1e9)), args.reason)
    print("reconciled")


def cmd_mark_uncertain(args):
    from .ledger import Ledger
    led = Ledger(Path(args.dir) / "ledger.sqlite", load(args.prices), args.cap)
    led.mark_uncertain(args.call, args.reason)
    print(json.dumps(led.totals(), indent=1))


def cmd_show(args):
    from .document import render, start_doc
    from . import prompts
    print("== Starting document ==\n" + render(start_doc()))
    print("\n== Clean reference (hidden) ==\n" + render(load(ROOT / "hidden" / "clean_doc.json")["paragraphs"]))
    print("\n== Flaw key (hidden) ==\n" + json.dumps(load(ROOT / "hidden" / "flaw_key.json"), indent=1))
    for k in ("M", "O", "P"):
        print(f"\n== {k} system prompt ==\n" + prompts.SYSTEM[k])
    print("\n== Contribution step (M) ==\n" + prompts.contribution_prompt("M"))
    print("\n== Contribution step (O) ==\n" + prompts.contribution_prompt("O"))
    print("\n== Fixed task message (rules) ==\n" + prompts.TASK_RULES)
    print("\n== Judge ==\n" + prompts.JUDGE)


def cmd_generate(args):
    from . import puzzles
    data = puzzles.write()
    print(f"wrote {puzzles.PATH} with {puzzles.verify_bank(data)} puzzles")


def cmd_verify(args):
    from . import puzzles
    print(f"{puzzles.verify_bank(independent=args.independent)} puzzles verified")


def _live_run(args, cap):
    from .model import Live
    from .runner import Run
    return Run(args.dir, Live(count_endpoint=not args.no_count), load(args.prices), cap, live=True)


def cmd_live_check(args):
    from . import live_check
    print(json.dumps(live_check.run(args), indent=1))


def cmd_run(args):
    run = _live_run(args, 5.0)
    # The optional P-fresh condition spends leftover budget: only with explicit owner approval (--optional).
    print(json.dumps(run.run_all(optional=args.optional), indent=1))


def main(argv=None):
    p = argparse.ArgumentParser(prog="run1")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("show-docs").set_defaults(f=cmd_show)
    sub.add_parser("generate").set_defaults(f=cmd_generate)
    v = sub.add_parser("verify-puzzles")
    v.add_argument("--independent", action="store_true")
    v.set_defaults(f=cmd_verify)
    d = sub.add_parser("dry-run")
    d.add_argument("--stop-cap", type=float, default=2.6)
    d.set_defaults(f=cmd_dry_run)
    r = sub.add_parser("report")
    r.add_argument("dir")
    r.add_argument("--out")
    r.set_defaults(f=cmd_report)
    rb = sub.add_parser("rollback")
    rb.add_argument("dir")
    rb.add_argument("arm", choices=["M", "O"])
    rb.add_argument("version")
    rb.add_argument("reason")
    rb.set_defaults(f=cmd_rollback)
    vs = sub.add_parser("versions")
    vs.add_argument("dir")
    vs.add_argument("--mode", default="live")
    vs.set_defaults(f=cmd_versions)
    rc = sub.add_parser("reconcile")
    rc.add_argument("dir")
    rc.add_argument("--prices", default=str(ROOT / "prices.local.json"))
    rc.add_argument("--cap", type=float, default=5.0)
    rc.add_argument("--call", type=int)
    rc.add_argument("--usd", type=float)
    rc.add_argument("--reason", default="")
    rc.set_defaults(f=cmd_reconcile)
    mu = sub.add_parser("mark-uncertain")
    mu.add_argument("dir")
    mu.add_argument("call", type=int)
    mu.add_argument("--reason", required=True)
    mu.add_argument("--prices", default=str(ROOT / "prices.local.json"))
    mu.add_argument("--cap", type=float, default=5.0)
    mu.set_defaults(f=cmd_mark_uncertain)
    for name, fn in (("live-check", cmd_live_check), ("run", cmd_run)):
        x = sub.add_parser(name)
        x.add_argument("--dir", default=str(ROOT / "live"))  # live check shares the full run's ledger and $5 cap
        x.add_argument("--prices", default=str(ROOT / "prices.local.json"))
        x.add_argument("--no-count", action="store_true", help="use the byte-length input bound instead of the count endpoint")
        if name == "run":
            x.add_argument("--optional", action="store_true", help="also run the optional P-fresh condition")
        x.set_defaults(f=fn)
    args = p.parse_args(argv)
    return args.f(args) or 0


if __name__ == "__main__":
    sys.exit(main())
