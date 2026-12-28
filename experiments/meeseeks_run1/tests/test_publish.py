from run1.publish import choose


def cand(agents, tokens, doc="d"):
    return {"agents": agents, "agreement": len(agents), "tokens": tokens, "contribution": {"operation": "X"}, "doc": doc}


BASE = {"p1": True, "p2": True, "p3": False}


def test_regression_blocks():
    pub, recs = choose([cand(["a", "b"], 100)], lambda: BASE, lambda d, i: {"p1": True, "p2": False, "p3": True})
    assert pub is None and recs[0]["result"] == "regression" and recs[0]["regressions"] == ["p2"]


def test_fixing_a_failure_without_regression_publishes():
    pub, recs = choose([cand(["a", "b"], 100)], lambda: BASE, lambda d, i: {"p1": True, "p2": True, "p3": False})
    assert pub and recs[-1]["result"] == "published"


def test_token_cap_blocks_without_running_checks():
    ran = []
    pub, recs = choose([cand(["a", "b"], 2001)], lambda: BASE, lambda d, i: ran.append(d) or BASE)
    assert pub is None and recs[0]["result"] == "over_cap" and not ran


def test_at_most_one_publication_per_batch():
    ran = []
    pub, recs = choose([cand(["a", "b", "c"], 100, "first"), cand(["d", "e"], 50, "second")], lambda: BASE,
                       lambda d, i: ran.append(d) or BASE)
    assert pub["doc"] == "first" and ran == ["first"] and len(recs) == 1


def test_falls_through_to_next_candidate_after_rejection():
    pub, recs = choose([cand(["a", "b", "c"], 100, "bad"), cand(["d", "e"], 50, "good")], lambda: BASE,
                       lambda d, i: {"p1": d == "good", "p2": True, "p3": False})
    assert pub["doc"] == "good" and [r["result"] for r in recs] == ["regression", "published"]
