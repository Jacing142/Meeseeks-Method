import pytest
from run2 import pool as poolmod
from run2.common import r1doc
from helpers import fam


def _doc():
    return fam("rep1")[1]["flawed_doc"]


def _ep(agent, task, contribution, valid=True, outcome="verified"):
    return {"agent": agent, "task": task, "outcome": outcome,
            "contribution": {"valid": valid, "contribution": contribution}}


def _mod(n, text):
    return {"operation": "MODIFY", "targets": [n], "after": None, "text": text, "evidence": "", "scope": ""}


def _prop(doc, agent, seq, c, group=0):
    return poolmod.make_proposal(_ep(agent, f"t{seq}", c), doc, "v0", seq, {"group": group})


def never(a, b):
    raise AssertionError("judge must not be called")


def test_exact_agreement_across_groups_and_threshold():
    doc = _doc()
    p = poolmod.Pool("M", 2, ["Mekk"])
    p.add(_prop(doc, "a1", 0, _mod(4, "Gate Corb: A becomes C; B stays B; C stays C!"), group=0), never)
    assert p.candidate(doc) is None                       # one vote is not enough for M
    p.add(_prop(doc, "a2", 9, _mod(4, "gate corb: a becomes c; b stays b; c stays c"), group=2), never)
    c = p.candidate(doc)
    assert c and c["support"] == 2 and c["members"] == ["a1", "a2"]


def test_direct_threshold_one():
    doc = _doc()
    p = poolmod.Pool("D", 1, [])
    p.add(_prop(doc, "a1", 0, _mod(4, "Gate Corb: A becomes C.")), never)
    assert p.candidate(doc)["support"] == 1


def test_duplicate_vote_refused():
    doc = _doc()
    p = poolmod.Pool("M", 2, [])
    prop = _prop(doc, "a1", 0, _mod(4, "x"))
    p.add(prop, never)
    ev, _ = p.add(prop, never)
    assert ev == [{"event": "duplicate_refused", "proposal": "a1"}]
    assert p.candidate(doc) is None


def test_judge_only_on_comparable_pairs_and_same_joins():
    doc = _doc()
    calls = []

    def judge(a, b):
        calls.append((a, b))
        return True, {"verdict": "same"}
    p = poolmod.Pool("O", 2, ["Corb", "Ulm"])
    p.add(_prop(doc, "a1", 0, _mod(4, "Gate Corb: version one.")), judge)
    p.add(_prop(doc, "a2", 1, _mod(5, "Gate Ulm: unrelated.")), judge)     # different target: not compared
    assert calls == []
    ev, jd = p.add(_prop(doc, "a3", 2, _mod(4, "Gate Corb: version two.")), judge)
    assert len(calls) == 1 and ev[-1]["how"] == "judge"
    assert p.candidate(doc)["support"] == 2


def test_stale_proposal_invalidated_when_target_changes():
    doc = _doc()
    p = poolmod.Pool("M", 2, [])
    p.add(_prop(doc, "a1", 0, _mod(13, "Checking. Short.")), never)
    p.add(_prop(doc, "a2", 1, _mod(13, "Checking. Short.")), never)
    new_head = r1doc.apply(doc, _mod(13, "Checking. Something else entirely."))
    ev = p.refresh(new_head)
    assert {e["proposal"] for e in ev} == {"a1", "a2"}
    assert p.candidate(new_head) is None
    # an unrelated change keeps the proposal valid
    q = poolmod.Pool("M", 2, [])
    q.add(_prop(doc, "b1", 0, _mod(13, "Checking. Short.")), never)
    q.add(_prop(doc, "b2", 1, _mod(13, "Checking. Short.")), never)
    other = r1doc.apply(doc, _mod(3, "Reading. Read the link list."))
    assert q.refresh(other) == [] and q.candidate(other)["support"] == 2


def test_nothing_and_invalid_never_pooled():
    doc = _doc()
    assert poolmod.make_proposal(_ep("a", "t", {"operation": "NOTHING", "targets": [], "after": None, "text": ""}), doc, "v", 0, {}) is None
    assert poolmod.make_proposal(_ep("a", "t", _mod(4, "x"), valid=False), doc, "v", 0, {}) is None


def test_replay_reproduces_state():
    doc = _doc()
    p = poolmod.Pool("M", 2, [])
    events = []
    for i, agent in enumerate(("a1", "a2")):
        ev, _ = p.add(_prop(doc, agent, i, _mod(4, "Gate Corb: fixed.")), never)
        events += ev
    q = poolmod.Pool.replay("M", 2, [], events)
    assert q.snapshot() == p.snapshot()


def test_unresolved_twice_retires():
    doc = _doc()
    p = poolmod.Pool("D", 1, [])
    ev, _ = p.add(_prop(doc, "a1", 0, _mod(4, "x")), never)
    cid = ev[-1]["cluster"]
    for _ in range(2):
        p._apply({"event": "evaluated", "cluster": cid, "result": "unresolved"})
    assert p.candidate(doc) is None
