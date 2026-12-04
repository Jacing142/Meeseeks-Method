"""Interrupt a fake run with persistent transport failures at each stage, resume with a healthy model,
and compare with an uninterrupted reference run."""
import json
from collections import Counter
import pytest
from run1.__main__ import _fake_script
from run1.common import ROOT, load
from run1.fake import Fake
from run1.model import TransportError
from run1.prompts import SYSTEM, TASK_RULES
from run1.runner import Run

PRICES = load(ROOT / "config/prices.dryrun.json")


class Failing(Fake):
    """Raises TransportError for every request matching `when` (so all three tries fail)."""
    def __init__(self, script, when):
        super().__init__(script)
        self.when, self.failed = when, 0

    def call(self, req):
        if self.when(req):
            self.failed += 1
            raise TransportError("HTTP 502 upstream request failed (injected)")
        return super().call(req)


def make(d, client):
    return Run(d, client, PRICES, 5.0, backoff=(0, 0))


def summary(run):
    s = run.store
    return {"units": len(s.rows("unit")), "finals": Counter(f["condition"] for f in s.rows("final")),
            "versions": [(v["line"], v["generation"], v["digest"]) for v in s.rows("version")],
            "publications": sorted((p["arm"], p["batch"]) for p in s.rows("publication")),
            "agreements": sorted((a["arm"], a["batch"]) for a in s.rows("agreement")),
            "judgements": Counter((j["arm"], j["batch"]) for j in s.rows("judgement")),
            "pchecks": sorted((r["arm"], r["batch"], r["candidate_index"], r["result"]) for r in s.rows("publication_check")),
            "stream_agents": Counter(a["unit"] for a in s.rows("agent") if a["unit"].startswith("stream/"))}


@pytest.fixture(scope="module")
def reference(tmp_path_factory):
    run = make(tmp_path_factory.mktemp("ref"), Fake(_fake_script()))
    run.run_all(optional=False)
    return summary(run)


def _packet_id(req):
    msgs = [m for m in req["input"] if m.get("role") == "user" and "\nPuzzle:\n" in (m.get("content") or "")]
    return json.loads(msgs[-1]["content"].split("\nPuzzle:\n", 1)[1]) if msgs else None


def _is(pid):
    from run1 import puzzles
    packet = puzzles.all_puzzles()[pid]["packet"] if pid in puzzles.all_puzzles() else None
    return lambda req: _packet_id(req) == packet


def stage_predicates():
    from run1 import puzzles
    b = puzzles.bank()["sets"]
    c07 = _is(b["check"][6]["id"])
    o_b2 = _is(b["stream"][9]["id"])
    clean = load(ROOT / "hidden/clean_doc.json")["paragraphs"][3]["text"]
    final1 = _is(b["final"][1]["id"])
    return {
        # the live incident: one candidate-check call fails after the other 7 have completed
        "candidate_check": lambda r: r["text"]["format"]["name"] == "answer" and "tools" not in r and c07(r)
                                     and "Shortcut." not in r["input"][0]["content"],
        "stream_agent": lambda r: r["text"]["format"]["name"] == "answer" and "tools" not in r
                                  and r["input"][0]["content"].startswith(SYSTEM["O"]) and o_b2(r),
        "judge": lambda r: r["text"]["format"]["name"] == "judgement",
        "p_mid_puzzle": lambda r: "tools" in r and r.get("tool_choice") != "none"
                                  and any(m.get("type") == "function_call_output" for m in r["input"]),
        "final": lambda r: r["text"]["format"]["name"] == "answer" and clean in r["input"][0]["content"] and final1(r),
    }


@pytest.mark.parametrize("stage", ["candidate_check", "stream_agent", "judge", "p_mid_puzzle", "final"])
def test_interrupt_and_resume_matches_reference(tmp_path, reference, stage):
    failing = Failing(_fake_script(), stage_predicates()[stage])
    with pytest.raises(TransportError):
        make(tmp_path, failing).run_all(optional=False)
    assert failing.failed == 3  # one call, two transport retries, then the run stops
    run = make(tmp_path, Fake(_fake_script()))
    run.run_all(optional=False)
    got = summary(run)
    assert got == reference
    agents = run.store.rows("agent")
    keys = [(a["unit"], a["puzzle"], a.get("check_key", "")) for a in agents]
    assert len(keys) == len(set(keys))
    contribs = [c["agent"] for c in run.store.rows("contribution")]
    assert len(contribs) == len(set(contribs))
    t = run.ledger.totals()
    assert t["uncertain_calls"] == 3 and t["unresolved"] == 0 and t["held"] == 0
    tasks = [m for m in run.p.memory()["history"] if m.get("role") == "user" and m["content"].startswith(TASK_RULES)]
    assert len(tasks) == 48
    if stage == "candidate_check":
        ev = [e for e in run.store.rows("event") if e["event"] == "check_resumed"]
        assert len(ev) == 1 and len(ev[0]["reused"]) == 7 and len(ev[0]["rerun"]) == 1
        key = ev[0]["check_key"]
        assert sum(a.get("check_key") == key for a in agents) == 8


def test_legacy_keyless_check_records_are_reused(tmp_path, reference, monkeypatch):
    """Records written before check keys existed (the live O batch 1 check) are reused, not rerun."""
    original = Run._record_agent

    def legacy(self, result, unit, context, mark=None, extra_items=()):
        if unit == "check:candidate":
            context = {k: v for k, v in context.items() if k not in ("check_key", "candidate_index")}
        return original(self, result, unit, context, mark, extra_items)
    monkeypatch.setattr(Run, "_record_agent", legacy)
    failing = Failing(_fake_script(), stage_predicates()["candidate_check"])
    with pytest.raises(TransportError):
        make(tmp_path, failing).run_all(optional=False)
    monkeypatch.setattr(Run, "_record_agent", original)
    run = make(tmp_path, Fake(_fake_script()))
    run.run_all(optional=False)
    assert summary(run) == reference
    ev = [e for e in run.store.rows("event") if e["event"] == "check_resumed"]
    assert len(ev) == 1 and len(ev[0]["reused"]) == 7 and len(ev[0]["rerun"]) == 1
