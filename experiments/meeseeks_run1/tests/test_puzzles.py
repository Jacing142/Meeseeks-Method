from random import Random
from run1 import puzzles
from run1.common import s5logic


def test_solve_matches_stage5_up_to_8():
    rng = Random(7)
    for _ in range(150):
        size = rng.choice([3, 4, 6, 8])
        packet = puzzles.draw(rng, size)
        count, found = puzzles.solve(packet, limit=1 << size)
        stage5 = sorted(s5logic.solutions(packet))
        assert count == len(stage5) == len(list(s5logic.witnesses(packet)))
        assert sorted(found) == stage5


def test_bank_labels_reverify_and_no_repeats():
    assert puzzles.verify_bank() == 70


def test_sets_shape():
    b = puzzles.bank()["sets"]
    assert [len(b[k]) for k in ("stream", "check", "final")] == [48, 8, 14]
    for lv in puzzles.LEVELS:
        classes = {p["class"] for p in b["stream"] if p["speakers"] == lv}
        assert classes == {"UNIQUE", "MULTIPLE", "IMPOSSIBLE"}, lv
        assert sum(p["speakers"] == lv for p in b["final"]) == 2
    assert {p["speakers"] for p in b["check"]} == set(puzzles.LEVELS)


def test_never_solvable_labelled_impossible():
    for p in puzzles.all_puzzles().values():
        if p["class"] == "IMPOSSIBLE":
            assert puzzles.solve(p["packet"])[0] == 0
        else:
            sols = p["example_solutions"]
            assert sols and all(puzzles.satisfies(p["packet"], s) for s in sols)


def test_generation_is_reproducible():
    reserved = set()
    a = puzzles.generate_one("seed-x", 6, "U", reserved)[0]
    b = puzzles.generate_one("seed-x", 6, "U", set())[0]
    assert a == b


def test_bank_recorded_as_cross_checked():
    assert all(p["verified"] == "solve+stage5-witnesses" for p in puzzles.all_puzzles().values())
