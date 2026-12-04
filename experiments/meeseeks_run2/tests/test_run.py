"""Runner-level tests on a small fake configuration: matched blocks, resume without duplicates, fresh baselines,
frozen final-evaluation isolation and the confirmatory trigger."""
import json
from collections import Counter
import pytest
from run2 import analysis, schedule as sched
from run2.__main__ import fake_script
from run2.common import digest
from run2.fake import Fake
from run2.model import TransportError
from run2.runner import Run2
from helpers import PRICES, CARRY


def _schedule():
    s = sched.build(calls={k: (2000, 3000, 400, 800) for k in sched.CALLS})
    return s


def make(d, client=None, groups=2):
    return Run2(d, client or Fake(fake_script()), PRICES, live=False, schedule=_schedule(), backoff=(0, 0), carry=CARRY,
                p_ceiling=6000, stream_groups=groups)


class Failing(Fake):
    def __init__(self, script, when):
        super().__init__(script)
        self.when = when

    def call(self, req):
        if self.when(req):
            raise TransportError("HTTP 502 upstream (injected)")
        return super().call(req)


def summary(run):
    s = run.store
    return {"episodes": sorted(e["unit"] for e in s.rows("episode")),
            "outcomes": sorted((e["unit"], e["outcome"]) for e in s.rows("episode")),
            "versions": [(v["line"], v["generation"], v["digest"]) for v in s.rows("version")],
            "opportunities": sorted((o["arm"], o["group"], o["result"]) for o in s.rows("opportunity")),
            "pool": Counter((e["rep"], e["arm"], e["event"]) for e in s.rows("pool_event"))}


def test_partA_block_matched_across_arms(tmp_path):
    run = make(tmp_path / "a")
    run.current = "partA_core"
    run.partA_block("partA_core", "block1", "partA/core")
    eps = run.store.rows("episode")
    per = Counter(e["arm"] for e in eps)
    assert per == {"M": 12, "O": 12, "X": 12}
    assert len({e["task"] for e in eps if e["arm"] == "M"} ^ {e["task"] for e in eps if e["arm"] == "X"}) == 0


def test_resume_after_transport_failure_has_no_duplicates(tmp_path):
    ref = make(tmp_path / "ref")
    ref.current = "learning_rep1"
    ref.run_learning("rep1")
    target = ref.routing["families"]["rep1"]["sets"]["stream"][5]
    marker = json.dumps(target["network"]["links"][0])[:40]
    bad = Failing(fake_script(), lambda req: req["text"]["format"]["name"] == "route_plan" or
                  (req["text"]["format"]["name"] == "decision" and marker in json.dumps(req["input"])))
    run = make(tmp_path / "int", bad)
    run.current = "learning_rep1"
    with pytest.raises(TransportError):
        run.run_learning("rep1")
    partial = len(run.store.rows("episode"))
    assert partial > 0
    resumed = make(tmp_path / "int")
    resumed.current = "learning_rep1"
    resumed.run_learning("rep1")
    assert summary(resumed) == summary(ref)
    assert resumed.ledger.totals()["uncertain_calls"] > 0


def test_fresh_baseline_each_opportunity_and_final_isolation(tmp_path):
    run = make(tmp_path / "f")
    run.current = "learning_rep1"
    run.run_learning("rep1")
    base_units = {r["unit"] for r in run.store.rows("evaluation") if r["role"] == "baseline"}
    opps = [o for o in run.store.rows("opportunity") if "stage1" in o]
    assert len(base_units) >= len(opps) >= 1
    heads = {a: run.head("rep1", a)["id"] for a in ("M", "O", "D")}
    mem = digest(run.p_agent("rep1").memory())
    pool_n = len(run.store.rows("pool_event"))
    run.current = "final_core"
    run.final_docs("rep1", run.task_set("rep1", "heldout")[:4], "core")
    run.final_system("rep1")
    assert {a: run.head("rep1", a)["id"] for a in ("M", "O", "D")} == heads
    assert digest(run.p_agent("rep1").memory()) == mem and len(run.store.rows("pool_event")) == pool_n
    sys_eps = [e for e in run.store.rows("episode") if e.get("set") == "system"]
    assert sys_eps and all(e["applied"] is False for e in sys_eps)
    assert all(e["contribution"] for e in sys_eps if e["arm"] in ("M", "O"))
    assert {r["doc"] for r in run.store.rows("final_doc")} == {"S", "C", "M", "O", "D", "P", "R1", "R2"}


def test_confirm_trigger_rule():
    def ep(arm, task, solvable, verified, tokens=1000, problem=False):
        return {"arm": arm, "task": task, "outcome": "verified" if verified else "unsuccessful",
                "calls": [{"call": "decision", "usage": {"input_tokens": tokens, "output_tokens": 0}, "charged": 1}],
                "summary": {"solvable": solvable, "attempted_violations": int(problem), "invalid_submissions_contradicted": 0,
                            "invalid_submissions_blind": 0}}
    eps = []
    for i in range(10):
        eps += [ep("M", f"s{i}", True, True), ep("O", f"s{i}", True, i < 8), ep("X", f"s{i}", True, i < 8)]
    assert analysis.confirm_trigger(eps)[0] is True
    eps = []
    for i in range(10):
        eps += [ep("M", f"s{i}", True, True, 1000), ep("O", f"s{i}", True, True, 1100), ep("X", f"s{i}", True, True, 1100)]
    assert analysis.confirm_trigger(eps)[0] is False
    eps = [ep(a, f"s{i}", True, True, 700 if a == "M" else 1000) for i in range(10) for a in "MOX"]
    assert analysis.confirm_trigger(eps)[0] is True


def test_holm_and_classification():
    adj = analysis.holm({"a": 0.01, "b": 0.02, "c": 0.5})
    assert adj == {"a": 0.03, "b": 0.04, "c": 0.5}
    fam = {f"{o} M-{c}": {"effect": 0.0, "ci": [-0.03, 0.03], "p": 1.0, "p_holm": 1.0, "rate_a": 0.1, "rate_b": 0.1}
           for o in ("completion", "efficiency", "problem") for c in "OX"}
    assert analysis.classify_h1(fam)[0].startswith("Insufficient")
    wide = {k: {**v, "ci": [-0.3, 0.3]} for k, v in fam.items()}
    assert analysis.classify_h1(wide)[0].startswith("Inconclusive")


def test_schedule_sizes_drive_blocks_and_stream(tmp_path):
    s = sched.build(calls={k: (2000, 3000, 400, 800) for k in sched.CALLS},
                    sizes={"partA_core_blocks": 4, "partA_extra_blocks": 2, "stream_groups": 6})
    run = Run2(tmp_path / "s", Fake(fake_script()), PRICES, live=False, schedule=s, backoff=(0, 0), carry=CARRY)
    assert run.stream_groups == 6
    stream = run.stream("rep1")
    sets = run.routing["families"]["rep1"]["sets"]
    assert [t["id"] for t in stream] == [t["id"] for t in sets["stream"] + sets["stream_extra"]]
    assert [t["index"] for t in stream] == list(range(24))
    assert len(run.pool_tasks("rep1")) == 72
    assert s["items"]["partA_core"]["units"] == 4 and s["items"]["partA_extra"]["units"] == 2
    assert {f"block{i}" for i in range(1, 7)} <= set(run.routing["families"]["A"]["sets"])


def test_schedule_ceiling_reaches_the_ledger(tmp_path):
    s = sched.build(calls={k: (2000, 3000, 400, 800) for k in sched.CALLS}, ceiling_usd=10.0)
    assert s["ceiling_usd"] == 10.0 and abs(s["totals"]["available"] - (10.0 - sched.RUN1_CARRY_USD)) < 1e-9
    run = Run2(tmp_path / "c", Fake(fake_script()), PRICES, live=False, schedule=s, backoff=(0, 0),
               carry={**CARRY, "charged": int(9.995e9)})
    assert run.ledger.cap == int(10 * 1e9)
    from run2.ledger import BudgetStop
    with pytest.raises(BudgetStop):          # carry $9.995 + one ~$0.008 hold > $10
        run.ledger.reserve("kk/core/M", "M", 1000, 16000)
