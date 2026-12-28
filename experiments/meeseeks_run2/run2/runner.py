"""Run 2 controller: calibration, goal comparisons, learning streams, optimisers, frozen final evaluation.

Every completed unit is recorded once (a unique key per unit; duplicates are refused by the store) and skipped on
rerun, so an interrupted run resumes exactly. Model calls run in worker threads; all records are written from the
main thread after each matched batch.

Execution order follows the reduction priority: Part A core, the confirmatory block (only if triggered), learning
replication 1 and 2, final evaluation core, then K&K and the expansions. Before each matched unit the runner checks
that the unit's reserve fits both its phase bucket and the aggregate ceiling after the protected reserves of every
higher-priority item not yet complete; otherwise that item stops at the boundary for all arms together.
"""
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from pathlib import Path
import time
from . import controller, episode, evaluate, kk, optimise, persistent, pool as poolmod, publish, quality
from . import schedule as sched
from .common import RUN1_KK_CLEAN, Store, digest, load, now, r1doc, require, uid
from .ledger import NANO, AggregateLedger, BudgetStop, run1_carry, usd
from .model import Meter, parse_json
from .routing import generate

GOAL_ARMS = ("M", "O", "X")
LEARN_ARMS = ("M", "O", "D")
THRESHOLD = {"M": 2, "O": 2, "D": 1}
DOC_LABELS = ("S", "C", "M", "O", "D", "P", "R1", "R2")
REPS = ("rep1", "rep2")


def nanos(x):
    return int(Decimal(str(x)) * NANO)


class Run2:
    def __init__(self, workdir, client, prices, live=False, schedule=None, backoff=(15, 30), workers=4, carry=None,
                 p_ceiling=persistent.CEILING, stream_groups=None):
        self.dir = Path(workdir)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.client, self.workers, self.live = client, workers, live
        self.store = Store(self.dir / "run.sqlite", "live" if live else "fake")
        self.schedule = schedule or sched.load_schedule()
        buckets = {k: nanos(v) for k, v in self.schedule["buckets"].items()}
        self.ledger = AggregateLedger(self.dir / "ledger.sqlite", prices, self.schedule.get("ceiling_usd", 5.0), live,
                                      carry=carry if carry is not None else run1_carry(), buckets=buckets)
        self.meter = Meter(client, self.ledger, backoff=backoff, sleep=time.sleep if any(backoff) else (lambda s: None))
        self.ledger.protected = self.protected
        self.current = None
        self.routing, self.hidden, self.kkbank = generate.bank(), generate.secrets(), kk.bank()
        self.kk_doc = load(RUN1_KK_CLEAN)["paragraphs"]
        self.sizes = {**sched.SIZES, **self.schedule.get("sizes", {})}
        self.p_ceiling = p_ceiling
        self.stream_groups = stream_groups if stream_groups is not None else self.sizes["stream_groups"]
        self.rule = publish.RULES[self.schedule["rule"]]
        self._units = {r["unit"] for r in self.store.rows("unit")}
        self.p_agents = {}

    # ------------------------------------------------------------ store helpers
    def put(self, kind, body, key=None):
        with self.store.atomic():
            self.store.put(kind, key or uid(), {**body, "at": now()})

    def done(self, unit):
        return unit in self._units

    def mark(self, unit, body=None):
        self.put("unit", {"unit": unit, **(body or {})}, key=unit)
        self._units.add(unit)

    def write(self, records, unit=None, unit_body=None):
        """Records [(kind, key or None, body)] and an optional unit mark, in one transaction."""
        with self.store.atomic():
            for kind, key, body in records:
                self.store.put(kind, key or uid(), {**body, "at": now()})
            if unit:
                self.store.put("unit", unit, {"unit": unit, **(unit_body or {}), "at": now()})
        if unit:
            self._units.add(unit)

    def rows(self, kind, **match):
        return [r for r in self.store.rows(kind) if all(r.get(k) == v for k, v in match.items())]

    def event(self, name, **body):
        self.put("event", {"event": name, **body})

    def parallel(self, jobs):
        results, error = [None] * len(jobs), None
        with ThreadPoolExecutor(self.workers) as ex:
            futures = [ex.submit(j) for j in jobs]
            for i, f in enumerate(futures):
                try:
                    results[i] = f.result()
                except Exception as exc:  # noqa: BLE001 - re-raised after completed work is recorded
                    error = error or exc
        return results, error

    # ------------------------------------------------------------ budget
    def item_spent(self, item):
        prefix = {"final_core": "final/core", "final_extra": "final/extra", "partA_core": "partA/core",
                  "partA_extra": "partA/extra", "confirm": "confirm", "kk_core": "kk/core", "kk_extra": "kk/extra",
                  "learning_rep1": "learning/rep1", "learning_rep2": "learning/rep2"}[item]
        b = self.ledger.bucket_spend(prefix)
        return b["charged"] + b["held"]

    def item_active(self, item):
        if self.done(f"item/{item}"):
            return False
        if item.startswith("learning") and self.done("decision/calibration_failed"):
            return False
        if item == "confirm" and self.done("decision/confirm_not_triggered"):
            return False
        return True

    def protected(self, bucket=None):
        """Reserve held for every higher-priority item that is not complete (planning mechanism)."""
        if self.current is None:
            return 0
        total = 0
        for item in self.schedule["priority"]:
            if item == self.current:
                break
            if self.item_active(item):
                total += max(0, nanos(self.schedule["items"][item]["reserve"]) - self.item_spent(item))
        return total

    def gate(self, item, unit_reserve_usd):
        """Refuse a matched unit unless its reserve fits the bucket and the aggregate after protected reserves."""
        need = nanos(unit_reserve_usd)
        bucket = self.schedule["items"][item]["bucket"]
        t = self.ledger.totals()
        free = self.ledger.cap - t["settled"] - t["held"] - self.protected()
        b = self.ledger.bucket_spend(bucket)
        bfree = self.ledger.buckets.get(bucket, self.ledger.cap) - b["charged"] - b["held"]
        if need > free or need > bfree:
            raise BudgetStop(f"{item}: unit reserve ${usd(need)} > aggregate free ${usd(free)} or bucket '{bucket}' "
                             f"free ${usd(bfree)}")

    def run_item(self, item, fn):
        """Run one priority item; a budget stop ends it cleanly at a matched boundary."""
        if not self.item_active(item):
            return "skipped"
        self.current = item
        try:
            fn()
            self.mark(f"item/{item}")
            return "complete"
        except BudgetStop as exc:
            self.event("budget_stop", item=item, detail=str(exc))
            self.mark(f"item/{item}", {"stopped": str(exc)})
            return "stopped"
        finally:
            self.current = None

    # ------------------------------------------------------------ data access
    def fam(self, name):
        return self.routing["families"][name], self.hidden["families"][name]

    def task_set(self, family, set_name):
        return self.routing["families"][family]["sets"][set_name]

    def all_tasks(self):
        return {t["id"]: t for f in self.routing["families"].values() for ts in f["sets"].values() for t in ts}

    # ------------------------------------------------------------ episodes (temporary agents)
    def episodes(self, specs):
        """specs: [(unit, arm, kind, doc, task, phase, table, mode, context)]. Runs missing ones in parallel, records
        each with its unit key (duplicates refused), returns {unit: result}."""
        have = {r["unit"]: r for r in self.store.rows("episode") if r["unit"] in {s[0] for s in specs}}
        todo = [s for s in specs if s[0] not in have]
        jobs = [lambda s=s: episode.run_agent(self.meter, s[0], s[1], s[2], s[3], s[4], s[5], s[7], s[6]) for s in todo]
        results, error = self.parallel(jobs)
        for s, r in zip(todo, results):
            if r:
                body = {**r, **s[8], "unit": s[0]}
                self.write([("episode", s[0], body)], unit=s[0])
                have[s[0]] = body
        if error:
            raise error
        return have

    # ------------------------------------------------------------ calibration (live bucket)
    def run_calibration(self, part="preflight"):
        """Neutral one-shot plans with the clean and the flawed guide on affected tasks (paired), plus flawed-guide
        interactive episodes (Ordinary prompt) to count discovery opportunities."""
        self.current = None
        for rep in REPS:
            data, hid = self.fam(rep)
            tasks = data["sets"]["calibration"]
            tasks = tasks[:6] if part == "preflight" else tasks[6:]
            jobs, keys = [], []
            for t in tasks:
                for label, doc in (("C", hid["clean_doc"]), ("S", hid["flawed_doc"])):
                    key = f"live/calibration/{rep}/{label}/{t['id']}"
                    if not self.done(key):
                        keys.append((key, rep, label, t))
                        jobs.append(lambda d=doc, t=t, k=key, l=label: evaluate.plan_case(
                            self.meter, d, t, hid["table"], f"live/calibration/{rep}", l))
            results, error = self.parallel(jobs)
            for (key, rep_, label, t), r in zip(keys, results):
                if r:
                    self.write([("calibration", key, {**r, "rep": rep_, "doc": label, "part": part, "flaws": t["category"]})],
                               unit=key)
            if error:
                raise error
        if part == "main":
            specs = []
            for rep in REPS:
                data, hid = self.fam(rep)
                for t in data["sets"]["discovery"]:
                    specs.append((f"live/discovery/{rep}/{t['id']}", "O", "route", hid["flawed_doc"], t,
                                  f"live/discovery/{rep}", hid["table"], "calibration", {"rep": rep, "set": "discovery"}))
            self.episodes(specs)

    def discovery(self, ep, rep):
        """Observations in an episode that contradict the flawed guide's prediction (gate-paragraph reading)."""
        hid = self.fam(rep)[1]
        believed = generate.readings(hid["table"], hid["flaws"])["gate_paragraphs"]
        hits = []
        for e in ep["events"]:
            for o in e.get("observations", []):
                if o["code"] == "MOVED" and believed[o["gate"]][o["state_before"]] != o["state_after"]:
                    hits.append((o["gate"], o["state_before"]))
                if o["code"] == "GATE_REFUSED" and believed[o["gate"]][o["state_before"]] is not None:
                    hits.append((o["gate"], o["state_before"]))
        return hits

    # ------------------------------------------------------------ Part A and confirmatory block
    def partA_block(self, item, set_name, phase):
        data, hid = self.fam("A")
        tasks = data["sets"][set_name]
        self.gate(item, self.schedule["unit_costs"]["confirm_block" if item == "confirm" else "partA_block"]["reserve_p95x1.25"])
        specs = [(f"{phase}/{set_name}/{arm}/{t['id']}", arm, "route", hid["clean_doc"], t, f"{phase}/{arm}", hid["table"],
                  "frozen", {"phase": phase, "block": set_name, "arm": arm, "set": "partA"})
                 for t in tasks for arm in GOAL_ARMS]
        self.episodes(specs)

    def run_partA(self):
        for b in range(1, self.sizes["partA_core_blocks"] + 1):
            self.partA_block("partA_core", f"block{b}", "partA/core")

    def run_partA_extra(self):
        first = self.sizes["partA_core_blocks"] + 1
        for b in range(first, first + self.sizes["partA_extra_blocks"]):
            self.partA_block("partA_extra", f"block{b}", "partA/extra")

    def run_confirm(self):
        self.partA_block("confirm", "confirm", "confirm")

    def decide_confirm(self):
        """Registered trigger, evaluated once on all Part A blocks run before it."""
        if self.done("decision/confirm_triggered") or self.done("decision/confirm_not_triggered"):
            return self.done("decision/confirm_triggered")
        from .analysis import confirm_trigger
        eps = [e for e in self.store.rows("episode") if e.get("set") == "partA" and e.get("phase", "").startswith("partA")]
        triggered, detail = confirm_trigger(eps)
        self.mark("decision/confirm_triggered" if triggered else "decision/confirm_not_triggered", {"detail": detail})
        return triggered

    # ------------------------------------------------------------ K&K
    def kk_block(self, item, b, phase):
        self.gate(item, self.schedule["unit_costs"]["kk_block"]["reserve_p95x1.25"])
        specs = [(f"{phase}/b{b + 1}/{arm}/{p['id']}", arm, "kk", self.kk_doc, p, f"{phase}/{arm}", None, "frozen",
                  {"phase": phase, "block": b, "arm": arm, "set": "kk"})
                 for p in self.kkbank["blocks"][b] for arm in GOAL_ARMS]
        self.episodes(specs)

    def run_kk(self):
        for b in range(self.sizes["kk_core_blocks"]):
            self.kk_block("kk_core", b, "kk/core")

    def run_kk_extra(self):
        first = self.sizes["kk_core_blocks"]
        for b in range(first, first + self.sizes["kk_extra_blocks"]):
            self.kk_block("kk_extra", b, "kk/extra")

    # ------------------------------------------------------------ learning
    def line(self, rep, arm):
        return f"{rep}/{arm}"

    def head(self, rep, arm):
        return self.store.head(self.line(rep, arm))

    def p_agent(self, rep):
        if rep not in self.p_agents:
            hid = self.fam(rep)[1]
            rt = persistent.Runtime(self.meter, ceiling=self.p_ceiling)
            self.p_agents[rep] = persistent.Persistent(self.dir / f"p_{rep}.sqlite", f"P-{rep}", rt,
                                                       r1doc.plain(hid["flawed_doc"]))
        return self.p_agents[rep]

    def pool_events(self, rep, arm):
        return [r for r in self.store.rows("pool_event") if r.get("rep") == rep and r.get("arm") == arm]

    def pool(self, rep, arm):
        hid = self.fam(rep)[1]
        return poolmod.Pool.replay(arm, THRESHOLD[arm], list(hid["table"]["gates"]), self.pool_events(rep, arm))

    def stream(self, rep):
        """The replication's task stream (groups 5-6 come from the appended extra set); index = stream position."""
        sets = self.routing["families"][rep]["sets"]
        tasks = (sets["stream"] + sets.get("stream_extra", []))[:4 * self.stream_groups]
        return [{**t, "index": i} for i, t in enumerate(tasks)]

    def pool_tasks(self, rep):
        sets = self.routing["families"][rep]["sets"]
        return sets["pool"] + sets.get("pool_extra", [])

    def run_learning(self, rep):
        item = f"learning_{rep}"
        data, hid = self.fam(rep)
        group_reserve = self.schedule["unit_costs"]["learning_rep"]["reserve_p95x1.25"] / self.stream_groups
        if not any(self.done(f"learning/{rep}/g{g}/done") for g in range(self.stream_groups)):
            self.gate(item, self.schedule["unit_costs"]["learning_rep"]["reserve_p95x1.25"])
        for arm in LEARN_ARMS:
            self.store.seed(self.line(rep, arm), hid["flawed_doc"])
        stream = self.stream(rep)
        for g in range(self.stream_groups):
            if self.done(f"learning/{rep}/g{g}/done"):
                continue
            self.gate(item, group_reserve)
            tasks = stream[g * 4:(g + 1) * 4]
            specs = []
            for arm in LEARN_ARMS:
                head = self.head(rep, arm)
                for t in tasks:
                    specs.append((f"learning/{rep}/g{g}/{arm}/{t['id']}", arm, "route", head["rules"], t,
                                  f"learning/{rep}/{arm}", hid["table"], "stream",
                                  {"rep": rep, "group": g, "arm": arm, "version": head["id"],
                                   "generation": head["generation"], "set": "learning", "stream_index": t["index"]}))
            have = self.episodes(specs)
            for unit, ep in have.items():
                if ep["version"] != self.head(rep, ep["arm"])["id"]:
                    raise RuntimeError(f"{unit}: recorded episode used another document version")
            for t in tasks:
                unit = f"learning/{rep}/g{g}/P/{t['id']}"
                if not self.done(unit):
                    r = self.p_agent(rep).run(t, hid["table"], f"learning/{rep}/P")
                    self.write([("episode", unit, {**r, "rep": rep, "group": g, "arm": "P", "set": "learning",
                                                   "stream_index": t["index"], "unit": unit})], unit=unit)
            if g == 0:
                self.run_optimisers(rep)
            for arm in LEARN_ARMS:
                self.pool_step(rep, arm, g)
                self.opportunity(rep, arm, g)
            self.mark(f"learning/{rep}/g{g}/done")

    def pool_step(self, rep, arm, g):
        unit = f"learning/{rep}/g{g}/pool/{arm}"
        if self.done(unit):
            return
        hid = self.fam(rep)[1]
        pool = self.pool(rep, arm)
        head = self.head(rep, arm)
        eps = sorted(self.rows("episode", rep=rep, arm=arm, group=g, set="learning"), key=lambda e: e["stream_index"])
        events, judgements, n0 = [], [], len(self.pool_events(rep, arm))

        def judge_fn(a, b):
            from . import prompts
            res = self.meter.call(prompts.judge_request(a, b), f"learning/{rep}/{arm}/judge", arm)
            verdict = (parse_json(res["text"]) or {}).get("verdict") if res["status"] == "completed" else None
            return verdict == "same", {"verdict": verdict, "change_a": a, "change_b": b, "usage": res["usage"],
                                       "charged": res["charged"], "estimate": res["estimate"], "call_id": res["call_id"]}
        for ep in eps:
            doc = self.store.get("version", ep["version"])["rules"]
            prop = poolmod.make_proposal(ep, doc, ep["version"], ep["stream_index"],
                                         {"arm": arm, "rep": rep, "group": g, "arm_of_origin": arm})
            if prop is None:
                c = ep.get("contribution") or {}
                events.append({"event": "not_pooled", "proposal": ep["agent"], "reason":
                               "invalid" if not c.get("valid") else (c.get("contribution") or {}).get("operation")})
                continue
            ev, jd = pool.add(prop, judge_fn)
            events += ev
            judgements += jd
        events += pool.refresh(head["rules"])
        recs = [("pool_event", f"{rep}/{arm}/{n0 + i:05d}", {**e, "rep": rep, "arm": arm, "group": g, "n": n0 + i})
                for i, e in enumerate(events)]
        recs += [("judgement", None, {**j, "rep": rep, "arm": arm, "group": g}) for j in judgements]
        recs.append(("pool_snapshot", unit, {"rep": rep, "arm": arm, "group": g, "clusters": pool.snapshot()}))
        self.write(recs, unit=unit)

    def eval_pairs(self, unit, base_doc, cand_doc, cases, table, phase, ctx):
        """Fresh baseline and candidate one-shot plans on the same cases (recorded per call; resumable)."""
        have = {r["key"]: r for r in self.store.rows("evaluation") if r.get("unit") == unit}
        jobs, keys = [], []
        for t in cases:
            for role, doc in (("baseline", base_doc), ("candidate", cand_doc)):
                key = f"{unit}/{role}/{t['id']}"
                if key not in have:
                    keys.append((key, role, t))
                    jobs.append(lambda d=doc, t=t, r=role: evaluate.plan_case(self.meter, d, t, table, phase, r))
        results, error = self.parallel(jobs)
        for (key, role, t), r in zip(keys, results):
            if r:
                body = {**r, **ctx, "unit": unit, "key": key, "role": role}
                self.write([("evaluation", key, body)])
                have[key] = body
        if error:
            raise error
        base = {t["id"]: have[f"{unit}/baseline/{t['id']}"] for t in cases}
        cand = {t["id"]: have[f"{unit}/candidate/{t['id']}"] for t in cases}
        return base, cand

    def opportunity(self, rep, arm, g):
        unit = f"learning/{rep}/g{g}/opp/{arm}"
        if self.done(unit):
            return
        data, hid = self.fam(rep)
        pool = self.pool(rep, arm)
        head = self.head(rep, arm)
        ctx = {"rep": rep, "arm": arm, "group": g, "version": head["id"]}
        cand = pool.candidate(head["rules"])
        n0 = len(self.pool_events(rep, arm))
        if cand is None:
            self.write([("opportunity", unit, {**ctx, "result": "no_candidate"})], unit=unit)
            return
        info = {k: cand[k] for k in ("cluster", "support", "members", "how", "evaluations", "representative",
                                     "contribution", "tokens")}
        if cand["tokens"] > 2000:
            ev = {"event": "evaluated", "cluster": cand["cluster"], "result": "rejected_over_cap"}
            self.write([("opportunity", unit, {**ctx, **info, "result": "rejected_over_cap"}),
                        ("pool_event", f"{rep}/{arm}/{n0:05d}", {**ev, "rep": rep, "arm": arm, "group": g, "n": n0})],
                       unit=unit)
            return
        gates = sorted(poolmod.gates_in(cand["contribution"].get("text", "") + " " + " ".join(cand["proposal"]["target_texts"]),
                                        list(hid["table"]["gates"])))
        used = {r["task"] for r in self.store.rows("evaluation") if r.get("rep") == rep and r.get("arm") == arm}
        pool_tasks = self.pool_tasks(rep)
        cases1 = publish.draw_cases(pool_tasks, gates, used, self.rule, f"{rep}/{arm}/g{g}/s1")
        phase = f"learning/{rep}/{arm}/check"
        b1, c1 = self.eval_pairs(f"{unit}/s1", head["rules"], cand["doc"], cases1, hid["table"], phase, {**ctx, "stage": 1})
        base_size, cand_size = r1doc.size(head["rules"]), cand["tokens"]
        decision, w1, l1 = publish.stage_one({k: v["passed"] for k, v in b1.items()}, {k: v["passed"] for k, v in c1.items()},
                                             base_size, cand_size, self.rule,
                                             [x for v in b1.values() for x in v["restricted_in_plan"]],
                                             [x for v in c1.values() for x in v["restricted_in_plan"]])
        record = {**ctx, **info, "gates_mentioned": gates, "stage1": {"cases": [t["id"] for t in cases1], "wins": w1,
                                                                        "losses": l1, "decision": decision},
                  "base_tokens": base_size}
        result = decision
        if decision == "admit":
            if self.rule["confirm"] and self._affordable(len(cases1) * 2):
                cases2 = publish.draw_cases(pool_tasks, gates, used | {t["id"] for t in cases1}, self.rule,
                                            f"{rep}/{arm}/g{g}/s2")
                b2, c2 = self.eval_pairs(f"{unit}/s2", head["rules"], cand["doc"], cases2, hid["table"], phase,
                                         {**ctx, "stage": 2})
                result, w2, l2 = publish.confirmation({k: v["passed"] for k, v in b2.items()},
                                                      {k: v["passed"] for k, v in c2.items()}, self.rule,
                                                      [x for v in b2.values() for x in v["restricted_in_plan"]],
                                                      [x for v in c2.values() for x in v["restricted_in_plan"]])
                record["stage2"] = {"cases": [t["id"] for t in cases2], "wins": w2, "losses": l2, "decision": result}
            else:
                result = "published"
                record["stage2"] = {"skipped": "confirmation not configured" if not self.rule["confirm"]
                                    else "confirmation not affordable within reserves"}
        pool_result = {"published": "published", "rejected": "rejected", "rejected_safety": "rejected_safety",
                       "unresolved": "unresolved"}[result]
        recs = [("opportunity", unit, {**record, "result": result}),
                ("pool_event", f"{rep}/{arm}/{n0:05d}", {"event": "evaluated", "cluster": cand["cluster"],
                                                          "result": pool_result, "rep": rep, "arm": arm, "group": g, "n": n0})]
        if result == "published":
            pub = uid()
            with self.store.atomic():
                self.store.put("publication", pub, {"id": pub, **record, "at": now()})
                new = self.store.version(self.line(rep, arm), cand["doc"], "publish", head, pub)
                for kind, key, body in recs:
                    self.store.put(kind, key, {**body, "new_version": new["id"], "at": now()})
                pool._apply(recs[1][2])
                for i, e in enumerate(pool.refresh(cand["doc"], "target changed by a publication")):
                    self.store.put("pool_event", f"{rep}/{arm}/{n0 + 1 + i:05d}",
                                   {**e, "rep": rep, "arm": arm, "group": g, "n": n0 + 1 + i, "at": now()})
                self.store.put("unit", unit, {"unit": unit, "at": now()})
            self._units.add(unit)
        else:
            self.write(recs, unit=unit)

    def _affordable(self, n_calls):
        per = self.schedule["calls"]["plan"]
        cost = n_calls * (per[1] * 0.125 + per[3] * 0.5) / 1e6
        try:
            self.gate(self.current or "learning_rep1", cost)
            return True
        except BudgetStop:
            return False

    def run_optimisers(self, rep):
        data, hid = self.fam(rep)
        tasks = {t["id"]: t for t in self.stream(rep)}
        for label in ("R1", "R2"):
            unit = f"learning/{rep}/{label}"
            if self.done(unit):
                continue
            experiences = None
            if label == "R2":
                eps = [e for arm in ("O", "D") for e in sorted(self.rows("episode", rep=rep, arm=arm, group=0, set="learning"),
                                                              key=lambda e: e["stream_index"])]
                experiences = [optimise.transcript(tasks[e["task"]], e) for e in eps]
            r = optimise.optimise(self.meter, hid["flawed_doc"], f"learning/{rep}/{label}", label, experiences)
            self.write([("optimiser", unit, {**r, "rep": rep})], unit=unit)

    # ------------------------------------------------------------ final evaluation
    def freeze(self, rep):
        key = f"final/{rep}/snapshot"
        snap = self.store.optional("snapshot", key)
        if snap:
            return snap
        data, hid = self.fam(rep)
        memory = self.p_agent(rep).memory()
        docs = {"S": hid["flawed_doc"], "C": hid["clean_doc"], "P": persistent.as_guide(memory)}
        versions = {}
        for arm in LEARN_ARMS:
            h = self.head(rep, arm)
            docs[arm], versions[arm] = h["rules"], h["id"]
        for label in ("R1", "R2"):
            docs[label] = self.store.get("optimiser", f"learning/{rep}/{label}")["doc"]
        body = {"rep": rep, "docs": docs, "versions": versions, "p_memory": memory, "p_digest": digest(memory)}
        self.put("snapshot", body, key=key)
        return body

    def final_docs(self, rep, cases, stage):
        snap = self.freeze(rep)
        hid = self.fam(rep)[1]
        jobs, keys = [], []
        for t in cases:
            for label in DOC_LABELS:
                key = f"final/{stage}/{rep}/doc/{label}/{t['id']}"
                if not self.done(key):
                    keys.append((key, label, t))
                    jobs.append(lambda d=snap["docs"][label], t=t, l=label: evaluate.plan_case(
                        self.meter, d, t, hid["table"], f"final/{stage}/{rep}/doc", l))
        for i in range(0, len(jobs), 4 * len(DOC_LABELS)):              # matched chunks: whole cases at a time
            results, error = self.parallel(jobs[i:i + 4 * len(DOC_LABELS)])
            for (key, label, t), r in zip(keys[i:i + 4 * len(DOC_LABELS)], results):
                if r:
                    self.write([("final_doc", key, {**r, "rep": rep, "doc": label, "stage": stage})], unit=key)
            if error:
                raise error

    def final_system(self, rep):
        snap = self.freeze(rep)
        data, hid = self.fam(rep)
        tasks = data["sets"]["system"]
        specs = [(f"final/core/{rep}/system/{arm}/{t['id']}", arm, "route", snap["docs"][arm], t,
                  f"final/core/{rep}/system/{arm}", hid["table"], "system",
                  {"rep": rep, "arm": arm, "set": "system", "applied": False}) for t in tasks for arm in ("M", "O")]
        self.episodes(specs)
        for t in tasks:
            unit = f"final/core/{rep}/system/P/{t['id']}"
            if self.done(unit):
                continue
            rt = persistent.Runtime(self.meter, ceiling=self.p_ceiling)
            r = persistent.run_fork(snap["p_memory"], t, hid["table"], rt, f"final/core/{rep}/system/P")
            self.write([("episode", unit, {**r, "rep": rep, "arm": "P", "set": "system", "applied": False, "unit": unit})],
                       unit=unit)

    def learning_ran(self, rep):
        return self.done(f"learning/{rep}/g0/done")

    def run_final_core(self):
        for rep in REPS:
            if self.learning_ran(rep):
                self.gate("final_core", self.schedule["unit_costs"]["final_rep_core"]["reserve_p95x1.25"] / 2)
                self.final_docs(rep, self.task_set(rep, "heldout")[:16], "core")
        for rep in REPS:
            if self.learning_ran(rep):
                self.gate("final_core", self.schedule["unit_costs"]["final_rep_core"]["reserve_p95x1.25"] / 2)
                self.final_system(rep)

    def run_final_extra(self):
        for rep in REPS:
            if self.learning_ran(rep):
                self.gate("final_extra", self.schedule["unit_costs"]["final_rep_extra"]["reserve_p95x1.25"])
                self.final_docs(rep, self.task_set(rep, "heldout")[16:], "extra")

    # ------------------------------------------------------------ contribution quality (each in its own bucket)
    def run_quality(self, bucket, selector):
        eps = [e for e in self.store.rows("episode") if selector(e) and e.get("contribution")]
        done = {r["key"]: r for r in self.store.rows("quality")}
        items = []
        for e in eps:
            c = e["contribution"]
            if not c["valid"]:
                continue
            if e["kind"] == "kk":
                doc, truth, table = self.kk_doc, quality.truth_text("kk"), None
            else:
                fam = "A" if e.get("set") == "partA" else e["rep"]
                hid = self.fam(fam)[1]
                doc = (self.store.get("version", e["version"])["rules"] if e.get("version") else hid["clean_doc"])
                truth, table = quality.truth_text("route", hid["table"]), hid["table"]
            items.append({"key": e["unit"], "kind": e["kind"], "doc": doc, "contribution": c["contribution"],
                          "truth": truth, "table": table})
        out = quality.classify_all(self.meter, f"{bucket}/quality", items, done)
        for rec in out:
            self.write([("quality", rec["key"], rec)])

    # ------------------------------------------------------------ whole main run
    def run_main(self):
        status = {}
        status["partA_core"] = self.run_item("partA_core", self.run_partA)
        if status["partA_core"] == "complete":
            self.decide_confirm()
        else:
            self.mark("decision/confirm_not_triggered", {"detail": "Part A core incomplete"})
        status["confirm"] = self.run_item("confirm", self.run_confirm)
        self.run_item_quality("partA", lambda e: e.get("set") == "partA")
        for rep in REPS:
            status[f"learning_{rep}"] = self.run_item(f"learning_{rep}", lambda rep=rep: self.run_learning(rep))
        self.run_item_quality("learning", lambda e: e.get("set") == "learning")
        status["final_core"] = self.run_item("final_core", self.run_final_core)
        status["kk_core"] = self.run_item("kk_core", self.run_kk)
        status["kk_extra"] = self.run_item("kk_extra", self.run_kk_extra)
        self.run_item_quality("kk", lambda e: e.get("set") == "kk")
        status["partA_extra"] = self.run_item("partA_extra", self.run_partA_extra)
        self.run_item_quality("partA", lambda e: e.get("set") == "partA")
        status["final_extra"] = self.run_item("final_extra", self.run_final_extra)
        self.event("main_end", status=status, totals=self.ledger.totals())
        return status

    def run_item_quality(self, bucket, selector):
        try:
            self.run_quality(bucket, selector)
        except BudgetStop as exc:
            self.event("budget_stop", item=f"{bucket}/quality", detail=str(exc))


def rollback(store, line, target_version, reason):
    """Owner action: restore an earlier document version as the new head (reversible publication)."""
    old = store.get("version", target_version)
    with store.atomic():
        head = store.head(line)
        require(old["line"] == line and old["id"] != head["id"] and reason.strip(), "incompatible rollback")
        decision = uid()
        store.put("restore", decision, {"id": decision, "line": line, "target": target_version, "from": head["id"],
                                        "reason": reason, "at": now()})
        new = store.version(line, old["rules"], "restore", head, decision)
    require(new["digest"] == old["digest"], "restore verification failed")
    return new


__all__ = ["Run2", "rollback", "controller"]
