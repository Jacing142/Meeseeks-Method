import pytest
from run1.document import InvalidContribution, apply, change_key, flaw_status, render, size, start_doc
from run1.common import ROOT, load

DOC = [{"id": "a", "text": "Alpha.", "origin": ["a"]}, {"id": "b", "text": "Beta rule here.", "origin": ["b"]},
       {"id": "c", "text": "Gamma.", "origin": ["c"]}]


def c(op, targets=(), text="", after=None):
    return {"operation": op, "targets": list(targets), "after": after, "text": text, "reason": "r"}


def test_operations():
    assert [p["text"] for p in apply(DOC, c("ADD", text="New.", after=0))][0] == "New."
    assert [p["text"] for p in apply(DOC, c("ADD", text="New."))][-1] == "New."
    assert apply(DOC, c("MODIFY", [2], "Changed."))[1]["origin"] == ["b"]
    assert len(apply(DOC, c("REMOVE", [3]))) == 2
    assert apply(DOC, c("SHORTEN", [2], "Beta."))[1]["text"] == "Beta."
    merged = apply(DOC, c("MERGE", [1, 3], "Alpha and gamma."))
    assert [p["text"] for p in merged] == ["Alpha and gamma.", "Beta rule here."] and merged[0]["origin"] == ["a", "c"]
    assert apply(DOC, c("NOTHING")) == DOC


@pytest.mark.parametrize("bad", [c("MODIFY", [4], "x"), c("MODIFY", [1, 2], "x"), c("REMOVE", []), c("ADD", [1], "x"),
                                 c("SHORTEN", [2], "Much longer than before, clearly."), c("MERGE", [1], "x"),
                                 c("NOTHING", [1]), c("DELETE", [1]), c("MODIFY", [1], ""), c("ADD", text="x", after=9)])
def test_invalid(bad):
    with pytest.raises(InvalidContribution):
        apply(DOC, bad)


def test_change_key_normalises_text_and_uses_stable_ids():
    assert change_key(DOC, c("MODIFY", [2], "Beta  RULE.")) == change_key(DOC, c("MODIFY", [2], "beta rule"))
    assert change_key(DOC, c("REMOVE", [2], "whatever")) == change_key(DOC, c("REMOVE", [2]))
    assert change_key(DOC, c("REMOVE", [1])) != change_key(DOC, c("REMOVE", [2]))


def test_render_numbers_only():
    assert render(DOC) == "[1] Alpha.\n\n[2] Beta rule here.\n\n[3] Gamma."


def test_start_doc_size_and_flaws():
    doc = start_doc()
    assert 1200 <= size(doc) <= 1500
    key = load(ROOT / "hidden" / "flaw_key.json")
    assert set(flaw_status(doc, key).values()) == {"untouched"}
    f3 = next(i for i, p in enumerate(doc, 1) if p["id"] == key["flaws"]["F3"]["paragraph"])
    assert flaw_status(apply(doc, c("REMOVE", [f3])), key)["F3"] == "removed"
    assert flaw_status(apply(doc, c("MODIFY", [f3], "x")), key)["F3"] == "modified"


def test_rules_are_not_in_the_editable_doc():
    from run1.prompts import TASK_RULES
    text = render(start_doc())
    assert "Puzzle rules" not in text and "Answer format" not in text
    assert "always tells the truth" in TASK_RULES and "every level of nesting" in TASK_RULES


def test_copied_paragraph_number_is_stripped():
    # seen in the live check: the model copied the "[5] " render prefix into its MODIFY text
    new = apply(DOC, c("MODIFY", [2], "[2] Beta, improved."))
    assert new[1]["text"] == "Beta, improved."
    assert change_key(DOC, c("MODIFY", [2], "[2] Beta, improved.")) == change_key(DOC, c("MODIFY", [2], "Beta, improved."))
