"""Experiment controller: interleaved stream (M batch, O batch, P x4), closing baselines, matched final test.

Resumable: each completed unit is recorded in the store and skipped on rerun.
"""
from concurrent.futures import ThreadPoolExecutor
from math import ceil
from pathlib import Path
import time
from . import agreement, lifecycle, persistent, prompts, puzzles
from .checker import FINAL_REJECTED
from .common import BATCH, DOC_TOKEN_CAP, MAX_OUTPUT, ROOT, Store, digest, load, now, uid
from .document import apply, plain, start_doc
from .ledger import BudgetStop, Ledger
from .model import Meter
from .publish import choose

RETRY_GROWTH = {"agent": ceil(1.1 * MAX_OUTPUT) + 512,   # attempt 2 carries the previous answer once (M, O)
                "P": 2 * ceil(1.1 * MAX_OUTPUT) + 512}    # P history holds the answer and the rejection copy
P_CALL_GROWTH = 2 * ceil(1.1 * MAX_OUTPUT) + DOC_TOKEN_CAP + 2048  # max history growth caused by one P call
MATCHED = ["M-final", "O-final", "P-final", "start-M", "start-O", "clean-M", "clean-O"]
OPTIONAL = "P-fresh"


class ResumeError(RuntimeError):
    """Stored state is inconsistent with an exact resume. Stop for owner review."""


def clean_doc():
    return load(ROOT / "hidden" / "clean_doc.json")["paragraphs"]


class Run:
    def __init__(self, workdir, client, prices, cap_usd, live=False, truncate_at=persistent.TRUNCATE_AT, workers=BATCH,
                 backoff=(15, 30)):
        self.dir = Path(workdir)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.client, self.workers = client, workers
        self.store = Store(self.dir / "run.sqlite", "live" if live else "fake")
        self.ledger = Ledger(self.dir / "ledger.sqlite", prices, cap_usd, live)
        self.meter = Meter(client, self.ledger, backoff=backoff, sleep=time.sleep if any(backoff) else (lambda s: None))
        bank = puzzles.bank()
        self.stream, self.checkset, self.final = (bank["sets"][k] for k in ("stream", "check", "final"))
        self.largest_final = max(self.final, key=lambda p: len(prompts.task_message(p["packet"])))
        for arm in ("M", "O"):
            self.store.seed(arm, start_doc())
        self.pending = {}
        self._counts = {}
        # In-memory views for the budget hook, which runs in worker threads (no store access there).
        self.heads = {arm: self.store.head(arm)["rules"] for arm in ("M", "O")}
        self.final_done = {r["unit"] for r in self.store.rows("unit") if r["unit"].startswith("final/")}
        self.final_started = {}  # unit -> calls started (in-flight final puzzles hold only their remaining calls)
        self.agent_index = {(a["unit"], a["puzzle"], a.get("check_key", "")) for a in self.store.rows("agent")}
        self.runtime = persistent.Runtime(self.meter, client.count_input, self.p_extra, truncate_at, self._p_seen)
        self.final_runtime = persistent.Runtime(self.meter, client.count_input, lambda: 0, truncate_at)
        self.p = persistent.Persistent(self.dir / "p_checkpoint.sqlite", self.runtime, plain(start_doc()))
        self.p_view = self.p.memory()
        self.ledger.final_reserve = self.final_reserve

    # ---------- store helpers ----------
    def put(self, kind, body, key=None):
        with self.store.atomic():
            return self.store.put(kind, key or uid(), {**body, "at": now()})

    def done(self, unit):
        return self.store.optional("unit", unit) is not None

    def mark(self, unit, body=None):
        self.put("unit", {"unit": unit, **(body or {})}, key=unit)
        if unit.startswith("final/"):
            self.final_done.add(unit)

    def _write(self, items, unit=None, unit_body=None):
        """Write records (and optionally the unit mark) in one transaction. Refuses duplicate agent records."""
        with self.store.atomic():
            for kind, body in items:
                if kind == "agent":
                    k = (body["unit"], body["puzzle"], body.get("check_key", ""))
                    if k in self.agent_index:
                        raise ResumeError(f"duplicate agent record refused: {k}")
                self.store.put(kind, uid(), {**body, "at": now()})
            if unit:
                self.store.put("unit", unit, {"unit": unit, **(unit_body or {}), "at": now()})
        for kind, body in items:
            if kind == "agent":
                self.agent_index.add((body["unit"], body["puzzle"], body.get("check_key", "")))
        if unit and unit.startswith("final/"):
            self.final_done.add(unit)

    @staticmethod
    def _agent_items(result, unit, context):
        ctx = {"unit": unit, **context}
        items = [("agent", {k: v for k, v in result.items() if k not in ("attempts", "contribution")} | ctx)]
        items += [("attempt", {**rec, **ctx}) for rec in result["attempts"]]
        if result.get("contribution"):
            items.append(("contribution", {**result["contribution"], **ctx}))
        return items

    def _record_agent(self, result, unit, context, mark=None, extra_items=()):
        self._write(self._agent_items(result, unit, context) + list(extra_items), unit=mark, unit_body=context if mark else None)

    def recorded(self, match):
        """Rebuild completed agent results from the store: {puzzle: result} for agent records matching `match`."""
        agents = [a for a in self.store.rows("agent") if match(a)]
        if not agents:
            return {}
        names = {a["agent"] for a in agents}
        attempts, contribs = {}, {}
        for a in self.store.rows("attempt"):
            if a["agent"] in names and match(a):
                attempts.setdefault(a["agent"], []).append(a)
        for c in self.store.rows("contribution"):
            if c["agent"] in names and match(c):
                contribs[c["agent"]] = c
        out = {}
        for a in agents:
            out[a["puzzle"]] = {**a, "attempts": sorted(attempts.get(a["agent"], []), key=lambda x: x["attempt"]),
                                "contribution": contribs.get(a["agent"])}
        return out

    def _parallel(self, jobs):
        """Run jobs; record nothing here. Returns (results, first exception)."""
        results, error = [None] * len(jobs), None
        with ThreadPoolExecutor(self.workers) as ex:
            futures = [ex.submit(j) for j in jobs]
            for i, f in enumerate(futures):
                try:
                    results[i] = f.result()
                except Exception as exc:  # noqa: BLE001 - re-raised after recording completed work
                    error = error or exc
        return results, error

    # ---------- budget ----------
    def _count(self, req):
        key = digest(req["input"]) + str(req.get("tools") is not None)
        if key not in self._counts:
            self._counts[key] = self.client.count_input(req)
        return self._counts[key]

    def _p_seen(self, fields):
        self.p_view = {k: fields[k] for k in ("instructions", "notes", "history")} | {"next_note": fields.get("next_note", 1), "log": fields.get("log", [])}

    def head_doc(self, arm):
        return self.pending.get(arm) or self.heads[arm]

    def condition_doc(self, cond):
        return {"M-final": lambda: self.head_doc("M"), "O-final": lambda: self.head_doc("O"),
                "start-M": start_doc, "start-O": start_doc, "clean-M": clean_doc, "clean-O": clean_doc}[cond]()

    def _first_bound(self, cond):
        packet = self.largest_final["packet"]
        if cond == "P-final":
            v = self.p_view
            history = v["history"] + [{"role": "user", "content": prompts.task_message(packet)}]
            return self._count(prompts.p_request(v["instructions"], v["notes"], history, tools_enabled=False))
        arm = cond.split("-")[1] if cond.startswith(("start", "clean")) else cond[0]
        return self._count(prompts.answer_request(prompts.agent_start(arm, self.condition_doc(cond), packet)))

    def final_reserve(self):
        """Worst case for every matched final-test call not yet made (two attempts per remaining puzzle)."""
        total = 0
        for cond in MATCHED:
            started = [self.final_started.get(f"final/{cond}/{p['id']}", 0) for p in self.final
                       if f"final/{cond}/{p['id']}" not in self.final_done]
            if started:
                a1 = self._first_bound(cond)
                a2 = a1 + RETRY_GROWTH["P" if cond == "P-final" else "agent"]
                for n in started:
                    total += (self.ledger.call_bound(a1, MAX_OUTPUT) if n < 1 else 0) + (self.ledger.call_bound(a2, MAX_OUTPUT) if n < 2 else 0)
        return total

    def p_extra(self):
        """Held during each P stream call: the most that call can add to the P-final reserve."""
        return 2 * len(self.final) * self.ledger.input_cost(P_CALL_GROWTH)

    # ---------- check set ----------
    def check_run(self, arm, doc, phase, context, legacy=None):
        """First-attempt check-set run, resumable: results already recorded under the same check key are reused
        and only missing puzzles run. `legacy(record)` may accept keyless records from before keys existed."""
        key = digest([arm, context["version"], phase, digest(doc)])
        mine = lambda r: r.get("unit") == phase and r.get("arm") == arm and (
            r.get("check_key") == key or (legacy is not None and "check_key" not in r and legacy(r)))
        done = {pid: r["first_attempt"] for pid, r in self.recorded(mine).items()}
        todo = [(i, p) for i, p in enumerate(self.checkset) if p["id"] not in done]
        if done and todo:
            self.put("event", {"event": "check_resumed", "arm": arm, "phase": phase, "check_key": key,
                               "reused": sorted(done), "rerun": [p["id"] for _, p in todo], **context})
        ctx = {**context, "check_key": key}
        jobs = [lambda p=p, i=i: lifecycle.run_agent(self.meter, f"{arm}-{phase}-{key[:8]}-{i}", arm, doc, p, "check", phase)
                for i, p in todo]
        results, error = self._parallel(jobs)
        for r in results:
            if r:
                self._record_agent(r, phase, ctx)
                done[r["puzzle"]] = r["first_attempt"]
        if error:
            raise error
        return {p["id"]: done[p["id"]] for p in self.checkset}

    def baseline(self, arm, version):
        key = digest([arm, version["id"]])
        found = self.store.optional("baseline", key)
        if found:
            return found["results"]
        results = self.check_run(arm, version["rules"], "check:baseline", {"arm": arm, "version": version["id"],
                                                                         "generation": version["generation"]})
        self.put("baseline", {"arm": arm, "version": version["id"], "generation": version["generation"], "results": results}, key)
        return results

    # ---------- stream ----------
    def _batch_rows(self, kind, arm, b):
        return [r for r in self.store.rows(kind) if r.get("arm") == arm and r.get("batch") == b]

    def batch(self, arm, b):
        """One M or O batch. Idempotent stage by stage, so an interrupted batch resumes without duplicates."""
        unit = f"stream/{arm}/b{b:02d}"
        published = self._batch_rows("publication", arm, b)
        if published:  # interrupted after publishing: only the unit mark is missing
            self.heads[arm] = self.store.head(arm)["rules"]
            self.mark(unit, {k: published[0][k] for k in ("arm", "batch", "version", "generation")})
            return
        head = self.store.head(arm)
        doc = head["rules"]
        ctx = {"arm": arm, "batch": b, "version": head["id"], "generation": head["generation"]}
        group = self.stream[b * BATCH:(b + 1) * BATCH]

        # stage 1: agents (reuse recorded ones, run only the missing puzzles)
        have = self.recorded(lambda r: r.get("unit") == unit)
        if any(r["version"] != head["id"] for r in have.values()):
            raise ResumeError(f"{unit}: recorded agents used another document version")
        todo = [(i, p) for i, p in enumerate(group) if p["id"] not in have]
        if have and todo:
            self.put("event", {"event": "batch_agents_resumed", **ctx, "reused": sorted(have), "rerun": [p["id"] for _, p in todo]})
        jobs = [lambda p=p, i=i: lifecycle.run_agent(self.meter, f"{arm}-b{b:02d}-{i}", arm, doc, p, "stream", "stream")
                for i, p in todo]
        results, error = self._parallel(jobs)
        for r in results:
            if r:
                self._record_agent(r, unit, ctx)
                have[r["puzzle"]] = r
        if error:
            raise error
        results = [have[p["id"]] for p in group]

        # stage 2: agreement (reuse a recorded decision; judgements are written with it)
        prior = [a for a in self._batch_rows("agreement", arm, b) if a["version"] == head["id"]]
        if prior:
            cands = [{**c, "doc": apply(doc, c["contribution"])} for c in prior[0]["candidates"]]
        else:
            items = agreeable(results)
            groups, judgements = agreement.group(doc, items, lambda a, c: agreement.judge(self.meter, arm, doc, a, c))
            cands, nothing = agreement.candidates(doc, groups)
            self._write([("judgement", {**j, **ctx}) for j in judgements] + [("agreement", {
                **ctx, "valid_contributions": len(items),
                "groups": [{"agents": [m["agent"] for m in g["members"]], "how": g["how"],
                            "operation": g["members"][0]["contribution"]["operation"]} for g in groups],
                "candidates": [{k: c[k] for k in ("agents", "agreement", "tokens", "contribution")} for c in cands],
                "nothing_agreed": nothing})])

        # stage 3: regression checks, each decision persisted as soon as it is made
        decided = {r["candidate_index"]: r for r in self._batch_rows("publication_check", arm, b)
                   if r["version"] == head["id"] and "candidate_index" in r}
        within = [c for c in cands if c["tokens"] <= DOC_TOKEN_CAP]

        def legacy_ok(r):
            # Records written before check keys existed (one interrupted check in the live run). Accepted only
            # when the batch has exactly one within-cap candidate, so they can belong to no other check.
            return len(within) == 1 and r.get("batch") == b and r.get("version") == head["id"]

        def check(d, i):
            return self.check_run(arm, d, "check:candidate", {**ctx, "candidate_index": i}, legacy=legacy_ok)

        pub, _ = choose(cands, lambda: self.baseline(arm, head), check, decided=decided,
                        on_decision=lambda i, rec: self._write([("publication_check", {**rec, **ctx})]))

        # stage 4: publication and unit mark
        if pub:
            self.pending[arm] = pub["doc"]
            try:
                t = self.ledger.totals()
                if t["settled"] + t["held"] + self.final_reserve() > self.ledger.cap:
                    raise BudgetStop("publishing would leave too little for the final test")
            finally:
                self.pending.pop(arm, None)
            with self.store.atomic():
                key = uid()
                self.store.put("publication", key, {"id": key, **ctx, "agents": pub["agents"], "agreement": pub["agreement"],
                                                    "contribution": pub["contribution"], "tokens": pub["tokens"], "at": now()})
                new = self.store.version(arm, pub["doc"], "publish", head, key)
                self.store.put("event", uid(), {"event": "published", **ctx, "new_version": new["id"],
                                                "new_generation": new["generation"], "at": now()})
                self.store.put("unit", unit, {"unit": unit, **ctx, "at": now()})
            self.heads[arm] = pub["doc"]
        else:
            self.mark(unit, ctx)

    def p_puzzle(self, puzzle):
        unit = f"stream/P/{puzzle['id']}"
        result = self.p.run(puzzle)
        ctx = {"arm": "P", "batch": puzzle["index"] // BATCH, "stream_index": puzzle["index"]}
        self._record_agent(result, unit, ctx, mark=unit)
        self.p_view = self.p.memory()

    def run_stream(self):
        started = time.monotonic()
        try:
            for b in range(len(self.stream) // BATCH):
                for arm in ("M", "O"):
                    if not self.done(f"stream/{arm}/b{b:02d}"):
                        self.batch(arm, b)
                for p in self.stream[b * BATCH:(b + 1) * BATCH]:
                    if not self.done(f"stream/P/{p['id']}"):
                        self.p_puzzle(p)
            stopped = None
        except BudgetStop as exc:
            stopped = str(exc)
            self.put("event", {"event": "budget_stop", "phase": "stream", "detail": stopped})
        self.put("event", {"event": "stream_end", "seconds": round(time.monotonic() - started, 1), "budget_stop": stopped})
        return stopped

    def closing_baselines(self):
        """Measure each arm's final document on the check set (detects late harm). Unreserved; skipped if unaffordable."""
        for arm in ("M", "O"):
            try:
                self.baseline(arm, self.store.head(arm))
            except BudgetStop as exc:
                self.put("event", {"event": "budget_stop", "phase": "closing_baseline", "arm": arm, "detail": str(exc)})
                return False
        return True

    # ---------- final test ----------
    def freeze(self):
        snap = self.store.optional("p_snapshot", "final")
        if snap:
            return snap
        memory = self.p.memory()
        body = {"memory": memory, "digest": digest(memory), "M": self.store.head("M")["id"], "O": self.store.head("O")["id"]}
        return self.put("p_snapshot", body, key="final")

    def final_condition(self, cond, frozen):
        todo = [p for p in self.final if not self.done(f"final/{cond}/{p['id']}")]
        phase = f"final:{cond}"
        if cond in ("P-final", OPTIONAL):
            memory = frozen["memory"] if cond == "P-final" else {**frozen["memory"], "history": [], "log": []}
            jobs = [lambda p=p: persistent.run_fork(memory, p, self.final_runtime_for(cond, p), phase) for p in todo]
        else:
            arm = cond[0] if cond.endswith("final") else cond.split("-")[1]
            doc = {"M-final": lambda: self.store.get("version", frozen["M"])["rules"],
                   "O-final": lambda: self.store.get("version", frozen["O"])["rules"]}.get(cond, lambda: self.condition_doc(cond))()
            jobs = [lambda p=p: lifecycle.run_agent(_Counted(self, f"final/{cond}/{p['id']}"), f"{cond}-{p['id']}", arm, doc, p,
                                                    "final", phase) for p in todo]
        results, error = self._parallel(jobs)
        for p, r in zip(todo, results):
            if r:
                unit = f"final/{cond}/{p['id']}"
                row = ("final", {"condition": cond, "puzzle": p["id"], "speakers": p["speakers"], "class": p["class"],
                                 "outcome": r["outcome"], "first_attempt": r["first_attempt"], "attempts": len(r["attempts"])})
                self._record_agent(r, unit, {"condition": cond}, mark=unit, extra_items=[row])
        if error:
            raise error

    def final_runtime_for(self, cond, p):
        return persistent.Runtime(_Counted(self, f"final/{cond}/{p['id']}"), self.client.count_input, lambda: 0,
                                  self.final_runtime.truncate_at)

    def run_final(self, optional=True):
        frozen = self.freeze()
        stopped = None
        try:
            for cond in MATCHED:
                self.final_condition(cond, frozen)
        except BudgetStop as exc:
            stopped = str(exc)
            self.put("event", {"event": "budget_stop", "phase": "final", "detail": stopped})
        if optional and not stopped:
            try:
                self.final_condition(OPTIONAL, frozen)
            except BudgetStop as exc:
                self.put("event", {"event": "budget_stop", "phase": "optional P-fresh", "detail": str(exc)})
        return stopped

    def run_all(self, optional=True):
        stopped = self.run_stream()
        self.closing_baselines()
        final_stopped = self.run_final(optional)
        return {"stream_budget_stop": stopped, "final_budget_stop": final_stopped, "totals": self.ledger.totals()}


def agreeable(results):
    """Contributions eligible for agreement: verified agents with a valid contribution, in agent order."""
    return [{"agent": r["agent"], "contribution": r["contribution"]["contribution"]}
            for r in results if r["outcome"] == "verified" and r.get("contribution") and r["contribution"]["valid"]]


class _Counted:
    """Meter for one final-test puzzle: counts calls started so the reserve holds only the remaining ones."""
    def __init__(self, run, unit):
        self.run, self.unit = run, unit

    def call(self, req, phase, arm, extra=0):
        self.run.final_started[self.unit] = self.run.final_started.get(self.unit, 0) + 1
        return self.run.meter.call(req, phase, arm, extra)


def rollback(store, arm, target_version, reason):
    """Owner action: restore an earlier document version as a new head (reimplements Stage 5 restore)."""
    old = store.get("version", target_version)
    with store.atomic():
        head = store.head(arm)
        if old["line"] != arm or old["id"] == head["id"] or not reason.strip():
            raise ValueError("incompatible rollback")
        decision = uid()
        store.put("restore", decision, {"id": decision, "arm": arm, "target": target_version, "from": head["id"],
                                        "reason": reason, "at": now()})
        new = store.version(arm, old["rules"], "restore", head, decision)
    if new["digest"] != old["digest"]:
        raise ValueError("restore verification failed")
    return new


__all__ = ["Run", "rollback", "MATCHED", "OPTIONAL", "FINAL_REJECTED"]
