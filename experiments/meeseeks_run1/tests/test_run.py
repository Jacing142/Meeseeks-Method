"""Full offline run with the fake model: leaks, persistence, fork isolation, rollback."""
import json
import pytest
from run1.__main__ import _fake_script
from run1.common import ROOT, load
from run1.fake import Fake
from run1.runner import Run, rollback


@pytest.fixture(scope="module")
def run(tmp_path_factory):
    d = tmp_path_factory.mktemp("run")
    r = Run(d, Fake(_fake_script()), load(ROOT / "config/prices.dryrun.json"), 5.0, truncate_at=60_000)
    r.result = r.run_all()
    return r


def agent_requests(run):
    return [json.loads(x) for x in run.client.requests]


def test_completes_all_phases(run):
    assert run.result["stream_budget_stop"] is None and run.result["final_budget_stop"] is None
    assert len(run.store.rows("final")) == 8 * 14


def _clean_systems():
    from run1 import prompts
    from run1.document import render
    clean = load(ROOT / "hidden/clean_doc.json")["paragraphs"]
    return {prompts.SYSTEM[a] + "\n\n" + render(clean) for a in ("M", "O")}


def test_no_hidden_material_or_history_reaches_agents(run):
    key = load(ROOT / "hidden/flaw_key.json")
    clean = load(ROOT / "hidden/clean_doc.json")["paragraphs"]
    start_texts = {p["text"] for p in load(ROOT / "data/start_doc.json")["paragraphs"]}
    clean_only = [p["text"] for p in clean if p["text"] not in start_texts]
    versions = [v["id"] for v in run.store.rows("version")]
    secrets = [f["flaw"] for f in key["flaws"].values()] + [b["note"] for b in key["bloat"].values()] + ["scripted reason"]
    unpublished = ["Check xor carefully."]
    clean_systems = _clean_systems()
    for raw in run.client.requests:
        req = json.loads(raw)
        if req["text"]["format"]["name"] == "judgement":
            assert "scripted reason" not in raw
            continue
        for s in secrets + unpublished + versions + ["generation", "NOT_UNIQUE", "VIOLATES_CLAIM", "SOLVABLE\""]:
            assert s not in raw, s
        if req["input"][0]["content"] not in clean_systems:
            for t in clean_only:
                assert t not in raw


def test_clean_doc_used_only_by_clean_final_conditions(run):
    clean_systems = _clean_systems()
    n = sum(json.loads(r)["input"][0]["content"] in clean_systems for r in run.client.requests)
    expected = sum(1 for a in run.store.rows("attempt") if a.get("condition") in ("clean-M", "clean-O"))
    assert n == expected == 28


def test_p_final_forks_do_not_change_frozen_state(run):
    frozen = run.store.get("p_snapshot", "final")
    assert run.p.memory() == frozen["memory"]
    assert len(frozen["memory"]["history"]) > 0
    p_final = [a for a in run.store.rows("attempt") if a.get("condition") == "P-final"]
    assert p_final and all(not a["tool_events"] for a in p_final)


def test_p_final_requests_carry_history_and_disable_tools(run):
    reqs = [r for r in agent_requests(run) if r.get("tool_choice") == "none"]
    assert reqs and max(len(r["input"]) for r in reqs) > 10


def test_contributions_only_from_verified_agents(run):
    verified = {a["agent"] for a in run.store.rows("agent") if a["outcome"] == "verified"}
    assert all(c["agent"] in verified for c in run.store.rows("contribution"))


def test_rollback_restores_exact_document(run):
    first = [v for v in run.store.rows("version") if v["line"] == "O"][0]
    new = rollback(run.store, "O", first["id"], "test")
    assert new["digest"] == first["digest"] and run.store.head("O")["event"] == "restore"


def test_budget_never_exceeded_and_nothing_unresolved(run):
    t = run.ledger.totals()
    assert t["settled"] <= run.ledger.cap and t["held"] == 0 and not run.ledger.unresolved()
