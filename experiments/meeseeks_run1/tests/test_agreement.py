from run1.agreement import candidates, group
from run1.runner import agreeable

DOC = [{"id": "a", "text": "Alpha.", "origin": ["a"]}, {"id": "b", "text": "Beta rule here.", "origin": ["b"]}]


def c(op, targets=(), text=""):
    return {"operation": op, "targets": list(targets), "after": None, "text": text, "reason": "secret reason"}


def items(*cs):
    return [{"agent": f"x{i}", "contribution": v} for i, v in enumerate(cs)]


def judge_same(a, b):
    return True, {"verdict": "same"}


def judge_diff(a, b):
    return False, {"verdict": "different"}


def test_exact_match_needs_no_judge():
    calls = []
    groups, js = group(DOC, items(c("REMOVE", [2]), c("REMOVE", [2])), lambda a, b: calls.append(1) or (False, {}))
    assert len(groups) == 1 and groups[0]["how"] == ["first", "exact"] and not calls and not js


def test_judge_same_and_different():
    g, js = group(DOC, items(c("MODIFY", [2], "Beta A."), c("MODIFY", [2], "Beta B.")), judge_same)
    assert len(g) == 1 and g[0]["how"][-1] == "judge" and len(js) == 1
    g, js = group(DOC, items(c("MODIFY", [2], "Beta A."), c("MODIFY", [2], "Beta B.")), judge_diff)
    assert len(g) == 2 and len(js) == 1


def test_judge_never_sees_reasons():
    from run1.agreement import describe
    assert "secret reason" not in describe(DOC, c("MODIFY", [2], "Beta A."))


def test_nothing_groups_without_judge_and_is_not_a_candidate():
    g, js = group(DOC, items(c("NOTHING"), c("NOTHING"), c("REMOVE", [1])), judge_same)
    assert not js
    cands, nothing = candidates(DOC, g)
    assert nothing and cands == []


def test_candidate_needs_two_and_prefers_shorter_doc():
    g, _ = group(DOC, items(c("MODIFY", [2], "A much longer replacement for beta."), c("MODIFY", [2], "Beta.")), judge_same)
    cands, _ = candidates(DOC, g)
    assert len(cands) == 1 and cands[0]["representative"] == "x1" and cands[0]["agreement"] == 2
    g, _ = group(DOC, items(c("REMOVE", [1])), judge_same)
    assert candidates(DOC, g)[0] == []


def test_ordering_agreement_then_size():
    g, _ = group(DOC, items(c("ADD", text="Long added paragraph text."), c("ADD", text="Long added paragraph text."),
                            c("REMOVE", [1]), c("REMOVE", [1]), c("REMOVE", [1])), lambda a, b: (False, {}))
    cands, _ = candidates(DOC, g)
    assert [x["agreement"] for x in cands] == [3, 2]


def test_failed_agents_and_invalid_contributions_excluded():
    good = {"agent": "a1", "outcome": "verified", "contribution": {"contribution": c("REMOVE", [1]), "valid": True}}
    failed = {"agent": "a2", "outcome": "failed", "contribution": None}
    invalid = {"agent": "a3", "outcome": "verified", "contribution": {"contribution": c("REMOVE", [9]), "valid": False}}
    assert [i["agent"] for i in agreeable([good, failed, invalid])] == ["a1"]


def test_tie_goes_to_shorter_document():
    g, _ = group(DOC, items(c("ADD", text="An added paragraph that is fairly long."), c("ADD", text="An added paragraph that is fairly long."),
                            c("REMOVE", [1]), c("REMOVE", [1])), lambda a, b: (False, {}))
    cands, _ = candidates(DOC, g)
    assert [x["contribution"]["operation"] for x in cands] == ["REMOVE", "ADD"]
