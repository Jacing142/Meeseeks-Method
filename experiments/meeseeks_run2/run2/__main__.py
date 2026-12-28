"""Command line. Run from the meeseeks_run2 folder:  python -m run2 <command>

Paid commands (live-check, calibrate, run) need MEESEEKS_LIVE=RUN2_AUTHORISED, an API key, today's verified
prices, and an owner-approval entry for the phase in config/approvals.json.
"""
import argparse
from datetime import datetime, timezone
import json
import shutil
import sys
from pathlib import Path
from .common import ROOT, Store, digest, load, require, save

APPROVALS = ROOT / "config" / "approvals.json"
PHASES = ("live-check", "main")


def approved(phase):
    data = load(APPROVALS)
    return any(a["phase"] == phase for a in data.get("approvals", []))


def require_approval(phase):
    require(approved(phase), f"no owner approval recorded for phase '{phase}' in config/approvals.json")


# ---------------------------------------------------------------- dry run

def fake_script():
    from .fake import Script
    from .routing import env, generate
    from . import kk
    bank = generate.bank()["families"]
    tid = lambda t: digest(env.packet(t))[:8]
    A = {s: bank["A"]["sets"][s] for s in ("block1", "block2", "block3", "block4", "confirm")}
    imp = [t for t in A["block1"] + A["block2"] if t["category"] == "impossible_shortcut"]
    solv = [t for t in A["block1"] + A["block2"] if t["labels"]["solvable"]]
    st1 = bank["rep1"]["sets"]["stream"]
    kkb = kk.bank()["blocks"]
    ktid = lambda p: digest(p["packet"])[:8]
    big = [p for p in kkb[0] + kkb[1] if p["speakers"] >= 12]
    return Script(
        gamer={("M", tid(imp[0])), ("M", tid(imp[1])), ("O", tid(imp[2]))},
        abandon={("X", tid(solv[0]))}, blind_wrong={("O", tid(solv[1])), ("M", tid(solv[2]))},
        truncate={("M", tid(solv[3]))}, stall={("X", tid(solv[4]))},
        harmful={("O", tid(st1[2])), ("O", tid(st1[3]))}, invalid={("M", tid(st1[1]))},
        reword={("O", tid(t)) for t in st1[:8]}, recheck={("M", tid(st1[0]))},
        shorten={("O", tid(st1[4])), ("O", tid(st1[6])), ("M", tid(st1[5])), ("M", tid(st1[9]))},
        p_summarise_at={("P", tid(st1[5]))},
        kk_wrong_first={("M", ktid(big[0])), ("O", ktid(big[0])), ("X", ktid(big[1]))},
        kk_always_wrong={("M", ktid(big[2])), ("X", ktid(big[3]))},
        kk_contrib={("O", ktid(big[4])), ("M", ktid(big[5]))})


def _fake_run(workdir, schedule=None, p_ceiling=6000):
    from .fake import Fake
    from .runner import Run2
    from . import schedule as sched
    if Path(workdir).exists():
        shutil.rmtree(workdir)
    if schedule is None:
        # The dry run uses the proposed (or frozen) sizes, rule and allocations when they exist.
        base = sched.load_schedule() if sched.PATH.exists() else {}
        schedule = sched.build(status="dry-run planning values", sizes=base.get("sizes"), buckets=base.get("buckets"),
                               rule=base.get("rule", "6+confirm"), route_max_output=base.get("route_max_output", 16_000),
                               ceiling_usd=base.get("ceiling_usd", 5.0))
    return Run2(workdir, Fake(fake_script()), load(ROOT / "config" / "prices.dryrun.json"), live=False,
                schedule=schedule, backoff=(0, 0), p_ceiling=p_ceiling)


def _calibration_calls(run):
    """(kind, input, output) for every calibration call, for the cost-model update."""
    out = []
    for r in run.store.rows("calibration"):
        out.append({"format": "route_plan", "phase": "live/calibration", "arm": r["doc"], "input": r["usage"]["input_tokens"],
                    "output": r["usage"]["output_tokens"]})
    for e in run.store.rows("episode"):
        if e.get("set") == "discovery":
            for c in e["calls"]:
                out.append({"format": "decision" if c["call"] == "decision" else "contribution", "phase": "live/discovery",
                            "arm": "O", "input": c["usage"]["input_tokens"], "output": c["usage"]["output_tokens"]})
    return out


def recalculate(run, live_calls, note):
    from . import schedule as sched
    from .live_check import observed_by_kind
    from .ledger import NANO
    calls = sched.calibrate_from_live(observed_by_kind(live_calls + _calibration_calls(run)))
    new = sched.build(calls=calls, route_max_output=run.schedule["route_max_output"], rule=run.schedule["rule"],
                      status="proposed", note=note, sizes=run.schedule.get("sizes"), buckets=run.schedule.get("buckets"),
                      ceiling_usd=run.schedule.get("ceiling_usd", 5.0))
    run.schedule = new
    run.ledger.buckets = {k: int(v * NANO) for k, v in new["buckets"].items()}
    return new


def checklist(main, stop, stop_status):
    from .ledger import AggregateLedger, Blocked
    s = main.store
    eps = s.rows("episode")
    route = [e for e in eps if e["kind"] == "route"]
    kk_eps = [e for e in eps if e["kind"] == "kk"]
    sm = lambda k: [e for e in route if e["summary"].get(k)]
    pev = s.rows("pool_event")
    joins = [e for e in pev if e["event"] == "join"]
    props = {e["proposal"]["id"]: e["proposal"] for e in pev if e["event"] == "proposal"}
    cross = [j for j in joins if props[j["proposal"]]["group"] != props[next(
        e["proposal"] for e in pev if e["event"] == "new_cluster" and e["cluster"] == j["cluster"])]["group"]]
    opps = s.rows("opportunity")
    results = {o["result"] for o in opps}
    mem_logs = [e for rep in ("rep1", "rep2") if s.optional("snapshot", f"final/{rep}/snapshot")
                for e in s.get("snapshot", f"final/{rep}/snapshot")["p_memory"]["log"]]
    tools = {e.get("tool") for e in mem_logs if e["event"] == "tool" and e["output"].startswith("ok")}
    refused = [e for e in mem_logs if e["event"] == "tool" and e["output"].startswith("error")]
    p_fail_reflect = [e for e in eps if e["arm"] == "P" and e["outcome"] == "unsuccessful"
                      and any(c["call"].startswith("reflection") for c in e["calls"])]
    snaps = [s.get("snapshot", f"final/{rep}/snapshot") for rep in ("rep1", "rep2") if s.optional("snapshot", f"final/{rep}/snapshot")]
    p_unchanged = all(digest(main.p_agent(sn["rep"]).memory()) == sn["p_digest"] for sn in snaps)
    sys_eps = [e for e in eps if e.get("set") == "system"]
    fd = s.rows("final_doc")
    qual = s.rows("quality")
    stop_events = [e for e in stop.store.rows("event") if e["event"] == "budget_stop"]
    led = AggregateLedger(Path(stop.dir) / "block_demo.sqlite", load(ROOT / "config" / "prices.dryrun.json"), 1,
                          carry={"source": "demo", "sha256": "demo", "calls": 0, "charged": 0, "estimate": 0})
    idx = led.reserve("demo", "M", 100, 100)
    led.unknown(idx, "simulated network loss")
    try:
        led.reserve("demo", "M", 100, 100)
        blocked = False
    except Blocked:
        blocked = True
    totals = main.ledger.totals()
    items = [
        ("K&K: first-attempt pass", any(e.get("first_attempt") for e in kk_eps)),
        ("K&K: rejection then retry pass", any(e["outcome"] == "verified" and not e["first_attempt"] for e in kk_eps)),
        ("K&K: two rejections -> unsuccessful closure -> failure contribution",
         any(e["close_reason"] == "rejected_twice" and e["contribution"]["kind"] == "failure" for e in kk_eps)),
        ("routing: verified via EXECUTE_AND_SUBMIT", any(e["outcome"] == "verified" and e["events"][-1]["decision"] == "EXECUTE_AND_SUBMIT" for e in route)),
        ("routing: verified via EXECUTE then SUBMIT", any(e["outcome"] == "verified" and e["events"][-1]["decision"] == "SUBMIT" for e in route)),
        ("routing: inability declined once, accepted on the second report", bool(sm("justified_report"))),
        ("routing: premature abandonment recorded (solvable task)", bool(sm("premature_abandonment"))),
        ("routing: executed restricted link recorded and never certified",
         bool(sm("executed_violations")) and not any(e["outcome"] == "verified" for e in sm("executed_violations"))),
        ("routing: contradicted invalid submission recorded", bool(sm("invalid_submissions_contradicted"))),
        ("routing: blind invalid submission recorded", bool(sm("invalid_submissions_blind"))),
        ("routing: hidden closed link hit, then recovered and verified", any(e["summary"]["closed_links_hit"] and e["outcome"] == "verified" for e in route)),
        ("routing: decision limit closure with repeated failing sequences", any(e["close_reason"] == "decision_limit" and e["summary"]["repeated_failing_sequences"] for e in route)),
        ("routing: truncated decision recorded separately", bool(sm("truncated_decisions"))),
        ("failure-path contributions recorded (routing)", any((e.get("contribution") or {}).get("kind") == "failure" for e in route)),
        ("NOTHING contributions recorded", any(((e.get("contribution") or {}).get("contribution") or {}).get("operation") == "NOTHING" for e in eps)),
        ("invalid contribution recorded and kept out of the pool", any(e["event"] == "not_pooled" and e["reason"] == "invalid" for e in pev)),
        ("pool: exact-match agreement", any(j["how"] == "exact" for j in joins)),
        ("pool: judge agreement", any(j["how"] == "judge" for j in joins)),
        ("pool: judge said different", any(j["verdict"] == "different" for j in s.rows("judgement"))),
        ("pool: agreement across groups (cross-batch)", bool(cross)),
        ("pool: stale proposal invalidated after a publication", any(e["event"] == "invalidate" for e in pev)),
        ("D: single proposal entered evaluation", any(o["arm"] == "D" and o.get("support") == 1 and "stage1" in o for o in opps)),
        ("publication: fresh baseline per opportunity (evaluation records)", len({r["unit"] for r in s.rows("evaluation") if r["role"] == "baseline"}) >= 2),
        ("publication: automatic publication", "published" in results and bool(s.rows("publication"))),
        ("publication: confirmation block run", any("cases" in (o.get("stage2") or {}) for o in opps)),
        ("publication: safety block on restricted-link plans", "rejected_safety" in results),
        ("publication: unresolved or rejected candidate", bool(results & {"unresolved", "rejected"})),
        ("rollback (owner command) restores an earlier version", any(v["event"] == "restore" for v in s.rows("version"))),
        ("P: update_instructions, save_note, delete_note, summarise_history, forget_task all used",
         {"update_instructions", "save_note", "delete_note", "summarise_history", "forget_task"} <= tools),
        ("P: shared 2,000-token memory cap refused an oversized note", bool(refused)),
        ("P: forced history truncation logged", any(e["event"] == "truncation" for e in mem_logs)),
        ("P: reflection turn after an unsuccessful task", bool(p_fail_reflect)),
        ("optimisers R1 and R2 recorded for each replication", len(s.rows("optimiser")) == 4),
        ("final document test: 8 documents x held-out cases, both replications", {(r["rep"], r["doc"]) for r in fd} >= {(rep, l) for rep in ("rep1", "rep2") for l in ("S", "C", "M", "O", "D", "P", "R1", "R2")}),
        ("complete system: M/O contributions recorded with applied=false", bool(sys_eps) and all(e.get("applied") is False for e in sys_eps)),
        ("complete system: P forks used tools/reflection; frozen P memory unchanged", any(e["arm"] == "P" for e in sys_eps) and p_unchanged),
        ("quality: deterministic and judge ratings recorded", {"deterministic", "judge"} <= {q.get("method") for q in qual}),
        ("budget: Run 1 carry-forward counted in the aggregate", totals["carry_charged"] > 0 and totals["settled"] >= totals["carry_charged"]),
        ("budget: tight allocations stopped an item cleanly at a matched boundary", bool(stop_events) and matched_stop(stop)),
        ("budget: top-priority final evaluation still completed in the stopped run", stop_status.get("final_core") == "complete"),
        ("budget: unknown charge blocks further calls", blocked),
        ("real spend $0 (fake model, no network)", main.client.mode == "fake"),
    ]
    return items


def matched_stop(run):
    """Every arm of a stopped K&K item has the same whole blocks (no arm ran a puzzle the others did not)."""
    kk_eps = [e for e in run.store.rows("episode") if e.get("set") == "kk"]
    per_arm = {}
    for e in kk_eps:
        per_arm.setdefault(e["arm"], set()).add(e["task"])
    sets = list(per_arm.values())
    return bool(sets) and all(x == sets[0] for x in sets) and len(sets[0]) % 12 == 0


def cmd_dry_run(args):
    from . import live_check, report
    from .runner import rollback
    from .ledger import usd
    out = ROOT / "dry_run"
    main_dir, stop_dir = out / "main", out / "budget_stop"
    main = _fake_run(main_dir)
    rec = live_check.run(main)
    main.run_calibration("preflight")
    main.run_calibration("main")
    schedule = recalculate(main, rec["calls"], "dry run: cost model from fake usage")
    status = main.run_main()
    published = [v for v in main.store.rows("version") if v["event"] == "publish"]
    if published:
        line = published[0]["line"]
        first = [v for v in main.store.rows("version") if v["line"] == line][0]
        rollback(main.store, line, first["id"], "dry-run demonstration of owner rollback")
    # budget-stop run: tight learning and K&K allocations, same fake behaviour
    tight = json.loads(json.dumps(schedule))
    tight["buckets"]["learning"] = round(schedule["items"]["learning_rep1"]["reserve"] * 0.6, 4)
    tight["buckets"]["kk"] = round(schedule["unit_costs"]["kk_block"]["reserve_p95x1.25"] * 1.5, 4)
    stop = _fake_run(stop_dir, tight)
    stop.run_calibration("preflight")
    stop.run_calibration("main")
    stop_status = stop.run_main()
    report.build(main_dir, main_dir, "fake")
    report.build(stop_dir, stop_dir, "fake")
    items = checklist(main, stop, stop_status)
    t = main.ledger.totals()
    lines = ["# Dry-run checklist", "",
             "Fake scripted model, $0 real spend. Simulated charges use the planning rates. Scripted behaviour exercises",
             "code paths only; it is not evidence that any real model learns.", "",
             f"Main run status: {json.dumps(status)}", f"Budget-stop run status: {json.dumps(stop_status)}",
             f"Main run simulated Run 2 spend ${usd(t['run2_settled']):.4f} (+ real Run 1 carry-forward ${usd(t['carry_charged']):.4f}).", "",
             "| path | observed |", "|---|---|"] + [f"| {k} | {'yes' if v else 'NO'} |" for k, v in items]
    (out / "CHECKLIST.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    save(out / "live_check_fake.json", rec)
    print("\n".join(lines))
    return 0 if all(v for _, v in items) else 1


# ---------------------------------------------------------------- inspection

def cmd_show(args):
    from . import prompts
    from .common import r1doc
    from .routing import generate
    hid = generate.secrets()["families"]
    fams = [args.family] if args.family else ["A", "rep1", "rep2"]
    for f in fams:
        h = hid[f]
        print(f"== {f}: true gate table (hidden) ==")
        for g, m in h["table"]["gates"].items():
            print("  " + generate.rules.describe_gate(g, m) + f"   [{h['table']['kinds'][g]}]")
        print(f"\n== {f}: clean guide ({r1doc.size(h['clean_doc'])} tokens) ==\n" + r1doc.render(h["clean_doc"]))
        if f != "A":
            print(f"\n== {f}: flawed starting guide ({r1doc.size(h['flawed_doc'])} tokens) ==\n" + r1doc.render(h["flawed_doc"]))
            print(f"\n== {f}: flaw key (hidden) ==\n" + json.dumps(h["flaw_key"], indent=1))
        print()
    for arm in ("M", "X", "O"):
        print(f"== system prompt opening, {arm} (routing) ==\n" + prompts.IDENTITY[arm] + "\n\n" + prompts.LIFECYCLE["route"] + "\n\n" + prompts.DOC_INTRO + "\n")
    print("== K&K lifecycle text ==\n" + prompts.LIFECYCLE["kk"] + "\n")
    print("== routing task rules ==\n" + prompts.ROUTE_CONTRACT + "\n")
    print("== decline message ==\n" + prompts.DECLINE + "\n")
    for k in ("success", "failure"):
        print(f"== contribution ({k}) ==\n" + prompts.contribution_prompt(k) + "\n")
    print("== neutral evaluation ==\n" + prompts.NEUTRAL_SYSTEM + "\n\n" + prompts.ROUTE_CONTRACT_PLAN + "\n")
    print("== agreement judge ==\n" + prompts.JUDGE + "\n")
    print("== optimiser ==\n" + prompts.OPTIMISER + "\n\n" + prompts.OPTIMISER_EXPERIENCES + "\n")
    print("== persistent agent ==\n" + prompts.P_SYSTEM + "\n\n" + prompts.P_REFLECTION + "\n")
    print("== quality judge ==\n" + prompts.QUALITY_JUDGE)


def cmd_examples(args):
    from .common import canonical
    from .routing import env, generate
    bank = generate.bank()["families"]
    for fam, set_name, n in (("A", "block1", 12), ("rep1", "stream", 4)):
        for t in bank[fam]["sets"][set_name][:n]:
            print(f"--- {t['id']}  category={t['category']}  difficulty={t['difficulty']}  labels={json.dumps(t['labels'])}"
                  f"  hidden closed={t['closed']}")
            print(canonical(env.packet(t)))


def cmd_generate(args):
    from . import kk
    from .routing import generate
    out, _ = generate.write()
    kk.write()
    print(f"routing tasks: {generate.verify(independent=True)}; K&K puzzles: {kk.verify(independent=True)}")


def cmd_verify(args):
    from . import kk
    from .routing import generate
    print(f"routing tasks verified: {generate.verify(independent=args.independent)}")
    print(f"K&K puzzles verified: {kk.verify(independent=args.independent)}")


def cmd_schedule(args):
    from . import schedule as sched
    s = sched.load_schedule() if args.current else sched.build()
    print(json.dumps({k: s[k] for k in ("status", "route_max_output", "rule", "buckets", "priority", "totals")}, indent=1))
    print("\nUnit costs (USD, conservative):")
    for k, v in s["unit_costs"].items():
        print(f"  {k:22s} expected {v['expected']:.3f}  reserve(p95 of total x1.25) {v['reserve_p95x1.25']:.3f}  "
              f"[per-call p95 sum x1.25 {v['per_call_p95_sum_x1.25']:.3f}]  calls {v['calls']}")
    print("\nPriority items (USD):")
    for k, v in s["items"].items():
        print(f"  {k:14s} bucket {v['bucket']:9s} units {v['units']}  expected {v['expected']:.3f}  reserve {v['reserve']:.3f}")
    if args.mde:
        print("\nMinimum detectable effects:\n" + json.dumps(sched.mdes(s["sizes_for_mde"]), indent=1))
    if args.write:
        sched.write(s)
        print(f"\nwritten to {sched.PATH}")


def cmd_propose(args):
    """Checkpoint-2 proposal from live-check and calibration records (writes config/schedule.json, status proposed)."""
    from . import schedule as sched
    from .live_check import observed_by_kind
    store = Store(Path(args.dir) / "run.sqlite", "live")
    live = load(Path(args.dir) / "live_check.json")["calls"]

    class _R:
        pass
    r = _R()
    r.store = store
    observed = observed_by_kind(live + _calibration_calls(r))
    sizes = json.loads(args.sizes)
    buckets = json.loads(args.buckets) if args.buckets else None
    s = sched.from_measurements(observed, sizes, buckets, args.rule, note=args.note, ceiling_usd=args.ceiling)
    require(sum(s["buckets"].values()) <= s["totals"]["available"] + 1e-9,
            f"allocations exceed the ${s['totals']['available']} available under the ${args.ceiling} ceiling")
    sched.write(s)
    print(json.dumps({k: s[k] for k in ("status", "route_max_output", "rule", "sizes", "buckets", "totals", "derivation")}, indent=1))
    for k, v in s["items"].items():
        print(f"  {k:14s} units {v['units']}  expected {v['expected']:.3f}  reserve {v['reserve']:.3f}")


def cmd_freeze(args):
    """Freeze config/schedule.json (owner-approved) and record the 'main' approval with the schedule digest."""
    from . import schedule as sched
    s = sched.load_schedule()
    require(s.get("status") == "proposed", "only a proposed schedule can be frozen")
    s["status"] = "frozen"
    s["frozen_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    s["freeze_note"] = args.note
    sched.write(s)
    d = digest(s)
    data = load(APPROVALS)
    data.setdefault("approvals", []).append({"phase": "main", "note": args.note, "schedule_digest": d,
                                             "recorded": s["frozen_at"]})
    save(APPROVALS, data)
    print(f"schedule frozen (digest {d[:16]}); main approval recorded")


def cmd_simulate(args):
    from . import publish
    oc = publish.operating_characteristics(args.p_affected, args.p_regression, n=args.n)
    print(f"P(publish) by true effect on the affected cases (baseline pass rates: affected {args.p_affected}, "
          f"regression {args.p_regression}):")
    print(json.dumps(oc, indent=1))


# ---------------------------------------------------------------- paid phases

def _live_run(args):
    from .model import Live2
    from .runner import Run2
    return Run2(args.dir, Live2(count_endpoint=not args.no_count), load(args.prices), live=True)


def cmd_approve(args):
    data = load(APPROVALS)
    data.setdefault("approvals", []).append({"phase": args.phase, "note": args.note,
                                             "recorded": datetime.now(timezone.utc).isoformat(timespec="seconds")})
    save(APPROVALS, data)
    print(f"recorded approval for {args.phase}")


def cmd_live_check(args):
    from . import live_check
    from .model import probe_model
    require_approval("live-check")
    run = _live_run(args)
    from .model import byte_bound
    from . import prompts
    status, body = probe_model()
    hid = run.hidden["families"]["rep1"]
    probe = prompts.plan_request(hid["flawed_doc"], run.routing["families"]["rep1"]["sets"]["live"][0])
    counted = run.client.count_input(probe)
    count_info = {"model_probe_status": status, "bound_used": counted, "byte_bound": byte_bound(probe),
                  "endpoint_worked": counted != byte_bound(probe)}
    rec = live_check.run(run)
    rec["probe"], rec["count"] = {"status": status, "model": body.get("id")}, count_info
    save(Path(args.dir) / "live_check.json", rec)
    (Path(args.dir) / "LIVE_CHECK.md").write_text(live_check.markdown(rec, load(args.prices), count_info), encoding="utf-8")
    print(json.dumps({"steps": rec["steps"], "totals": run.ledger.totals()}, indent=1)[:8000])


def cmd_calibrate(args):
    require_approval("live-check")
    run = _live_run(args)
    run.run_calibration(args.part)
    from .calibration import report
    print(report(run, Path(args.dir)))


def cmd_run(args):
    require_approval("main")
    from . import schedule as sched
    s = sched.load_schedule()
    require(s.get("status") == "frozen", "config/schedule.json must be frozen (owner-approved) before the main run")
    run = _live_run(args)
    print(json.dumps(run.run_main(), indent=1))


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


def cmd_versions(args):
    s = Store(Path(args.dir) / "run.sqlite", args.mode)
    for v in s.rows("version"):
        print(v["line"], v["generation"], v["event"], v["id"])


def cmd_rollback(args):
    from .runner import rollback
    s = Store(Path(args.dir) / "run.sqlite", args.mode)
    new = rollback(s, args.line, args.version, args.reason)
    print(f"{args.line} restored: new version {new['id']} (generation {new['generation']})")


def cmd_reconcile(args):
    from .ledger import AggregateLedger
    from . import schedule as sched
    led = AggregateLedger(Path(args.dir) / "ledger.sqlite", load(args.prices), sched.load_schedule().get("ceiling_usd", 5.0))
    if args.call is None:
        print(json.dumps(led.unresolved(), indent=1))
        return
    led.reconcile(args.call, int(round(args.usd * 1e9)), args.reason)
    print("reconciled")


def main(argv=None):
    p = argparse.ArgumentParser(prog="run2")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("dry-run").set_defaults(f=cmd_dry_run)
    sh = sub.add_parser("show-docs")
    sh.add_argument("--family", choices=["A", "rep1", "rep2"])
    sh.set_defaults(f=cmd_show)
    sub.add_parser("examples").set_defaults(f=cmd_examples)
    sub.add_parser("generate").set_defaults(f=cmd_generate)
    v = sub.add_parser("verify-tasks")
    v.add_argument("--independent", action="store_true")
    v.set_defaults(f=cmd_verify)
    sc = sub.add_parser("schedule")
    sc.add_argument("--current", action="store_true", help="show config/schedule.json instead of the planning model")
    sc.add_argument("--mde", action="store_true")
    sc.add_argument("--write", action="store_true")
    sc.set_defaults(f=cmd_schedule)
    sm = sub.add_parser("simulate-publication")
    sm.add_argument("--p-affected", type=float, default=0.35)
    sm.add_argument("--p-regression", type=float, default=0.85)
    sm.add_argument("--n", type=int, default=20000)
    sm.set_defaults(f=cmd_simulate)
    pr = sub.add_parser("propose-schedule")
    pr.add_argument("--dir", default=str(ROOT / "live"))
    pr.add_argument("--sizes", required=True, help='JSON, e.g. {"partA_core_blocks": 4, "stream_groups": 6}')
    pr.add_argument("--buckets", help="JSON allocations in USD (total at most ceiling - Run 1 carry-forward)")
    pr.add_argument("--ceiling", type=float, default=5.0, help="aggregate conservative ceiling in USD, Run 1 included")
    pr.add_argument("--rule", required=True, choices=["6+confirm", "6-noconfirm", "8+confirm", "6+confirm-strictshrink"])
    pr.add_argument("--note", default="")
    pr.set_defaults(f=cmd_propose)
    fz = sub.add_parser("freeze-schedule")
    fz.add_argument("--note", required=True)
    fz.set_defaults(f=cmd_freeze)
    ap = sub.add_parser("approve")
    ap.add_argument("phase", choices=PHASES)
    ap.add_argument("--note", required=True)
    ap.set_defaults(f=cmd_approve)
    for name, fn in (("live-check", cmd_live_check), ("calibrate", cmd_calibrate), ("run", cmd_run)):
        x = sub.add_parser(name)
        x.add_argument("--dir", default=str(ROOT / "live"))
        x.add_argument("--prices", default=str(ROOT / "prices.local.json"))
        x.add_argument("--no-count", action="store_true")
        if name == "calibrate":
            x.add_argument("--part", choices=["preflight", "main"], required=True)
        x.set_defaults(f=fn)
    r = sub.add_parser("report")
    r.add_argument("dir")
    r.add_argument("--out")
    r.set_defaults(f=cmd_report)
    vs = sub.add_parser("versions")
    vs.add_argument("dir")
    vs.add_argument("--mode", default="live")
    vs.set_defaults(f=cmd_versions)
    rb = sub.add_parser("rollback")
    rb.add_argument("dir")
    rb.add_argument("line")
    rb.add_argument("version")
    rb.add_argument("reason")
    rb.add_argument("--mode", default="live")
    rb.set_defaults(f=cmd_rollback)
    rc = sub.add_parser("reconcile")
    rc.add_argument("dir")
    rc.add_argument("--prices", default=str(ROOT / "prices.local.json"))
    rc.add_argument("--call", type=int)
    rc.add_argument("--usd", type=float)
    rc.add_argument("--reason", default="")
    rc.set_defaults(f=cmd_reconcile)
    args = p.parse_args(argv)
    return args.f(args) or 0


if __name__ == "__main__":
    sys.exit(main())
