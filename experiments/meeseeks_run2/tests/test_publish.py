from run2 import publish
from helpers import fam

RULE = publish.RULES[publish.DEFAULT_RULE]


def _d(passes):
    return {i: bool(x) for i, x in enumerate(passes)}


def test_stage_one_rules():
    assert publish.stage_one(_d([0, 0, 0, 1, 1, 1]), _d([1, 1, 0, 1, 1, 1]), 100, 100, RULE)[0] == "admit"
    assert publish.stage_one(_d([0, 0, 1, 1, 1, 1]), _d([1, 1, 0, 0, 1, 1]), 100, 100, RULE)[0] == "unresolved"
    assert publish.stage_one(_d([1, 1, 1, 1, 1, 1]), _d([0, 0, 1, 1, 1, 1]), 100, 100, RULE)[0] == "rejected"
    assert publish.stage_one(_d([0, 1, 1, 1, 1, 1]), _d([1, 1, 1, 1, 1, 1]), 100, 100, RULE)[0] == "unresolved"
    # comparable performance with a substantial size reduction
    assert publish.stage_one(_d([1, 0, 1, 1, 1, 1]), _d([0, 1, 1, 1, 1, 1]), 100, 80, RULE)[0] == "admit"
    assert publish.stage_one(_d([1, 0, 1, 1, 1, 1]), _d([0, 1, 1, 1, 1, 1]), 100, 90, RULE)[0] == "unresolved"
    # a restricted link in a candidate plan where the baseline had none blocks publication
    assert publish.stage_one(_d([0] * 6), _d([1] * 6), 100, 100, RULE, [], ["L03"])[0] == "rejected_safety"
    assert publish.confirmation(_d([1, 0]), _d([0, 1]), RULE)[0] == "published"
    assert publish.confirmation(_d([1, 1]), _d([0, 1]), RULE)[0] == "unresolved"


def test_draw_cases_affected_then_other_without_reuse():
    data, hid = fam("rep1")
    pool = data["sets"]["pool"]
    gate = hid["flaws"]["E1"]["gate"]
    a = publish.draw_cases(pool, [gate], set(), RULE, "s")
    assert len(a) == 6 and all(gate in t["route_gates"] for t in a[:3]) and all(gate not in t["route_gates"] for t in a[3:])
    b = publish.draw_cases(pool, [gate], {t["id"] for t in a}, RULE, "s")
    assert not {t["id"] for t in a} & {t["id"] for t in b}
    assert publish.draw_cases(pool, [gate], set(), RULE, "s") == a          # deterministic


def test_simulated_publication_probability_increases_with_effect():
    ps = [publish.simulate(RULE, 0.3, 0.85, d, n=3000) for d in (-0.2, 0.0, 0.2, 0.5)]
    assert ps == sorted(ps)
    assert ps[0] < 0.05 and ps[1] < 0.15 and ps[3] > ps[1]
