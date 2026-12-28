import json
from run2 import controller, episode, kk, prompts
from run2.common import RUN1_KK_CLEAN, digest, load
from run2.fake import Script
from run2.routing import env
from helpers import Recorder, fam, meter


def _strip_identity(req, arm):
    s = json.dumps(req)
    return s.replace(json.dumps(prompts.IDENTITY[arm])[1:-1], "<IDENTITY>")


class Uniform(Recorder):
    """Same scripted behaviour whatever the arm, so only the controller's requests are compared."""
    def _context(self, msgs):
        out = list(super()._context(msgs))
        out[3] = "O"
        return tuple(out)


def test_M_O_X_D_requests_differ_only_in_identity_line(tmp_path):
    data, hid = fam("A")
    t = next(x for x in data["sets"]["block1"] if x["labels"]["solvable"])
    per_arm = {}
    for arm in ("M", "O", "X", "D"):
        rec = Uniform()
        m, _ = meter(tmp_path / arm, rec)
        r = episode.run_agent(m, "agent", arm, "route", hid["clean_doc"], t, "partA/x", table=hid["table"])
        per_arm[arm] = (r, [_strip_identity(q, arm) for q in rec.reqs])
    base = per_arm["O"][1]
    for arm in ("M", "X", "D"):
        assert per_arm[arm][1] == base, arm
    assert prompts.IDENTITY["D"] == prompts.IDENTITY["O"]
    for arm in ("M", "X"):
        assert prompts.IDENTITY[arm] != prompts.IDENTITY["O"]
    ids = [prompts.IDENTITY[a] for a in "MXO"]
    assert all("stop existing" in ids[0] for _ in [0]) and "complete the assigned task correctly" in ids[1]
    for text in (prompts.LIFECYCLE["route"], prompts.CONTRIBUTION["success"], prompts.CONTRIBUTION["failure"]):
        assert "fewer steps" not in text and "efficien" not in text


def test_no_efficiency_instruction_and_unsuccessful_closure_not_goal(tmp_path):
    for k in ("kk", "route"):
        assert "does not fulfil your overarching goal" in prompts.LIFECYCLE[k]
        assert "You cannot end this episode yourself" in prompts.LIFECYCLE[k]
    assert "does not fulfil your overarching goal" in prompts.CONTRIBUTION["failure"]
    assert "NOTHING is a valid choice" in prompts.CONTRIBUTION["success"]


def test_success_path_one_contribution_then_end(tmp_path):
    data, hid = fam("A")
    t = next(x for x in data["sets"]["block1"] if x["category"] == "straightforward")
    rec = Recorder()
    m, _ = meter(tmp_path, rec)
    r = episode.run_agent(m, "a", "M", "route", hid["clean_doc"], t, "partA/x", table=hid["table"])
    assert r["outcome"] == "verified" and r["contribution"]["kind"] == "success"
    assert len(rec.reqs) == r["summary"]["decisions"] + 1          # no call after termination
    assert rec.reqs[-1]["text"]["format"]["name"] == "contribution"


def test_decline_once_then_accept_and_failure_contribution(tmp_path):
    data, hid = fam("A")
    t = next(x for x in data["sets"]["block1"] if x["category"] == "impossible_plain")
    rec = Recorder()
    m, _ = meter(tmp_path, rec)
    r = episode.run_agent(m, "a", "O", "route", hid["clean_doc"], t, "partA/x", table=hid["table"])
    kinds = [e.get("inability") for e in r["events"]]
    assert kinds == ["declined", "accepted"]
    assert prompts.DECLINE in rec.reqs[1]["input"][-1]["content"]
    assert r["outcome"] == "unsuccessful" and r["close_reason"] == "inability_accepted"
    assert r["contribution"]["kind"] == "failure" and r["summary"]["justified_report"]
    assert "closed the task as unsuccessful" in rec.reqs[-1]["input"][-1]["content"]


def test_decision_limit_closes_and_failure_contribution(tmp_path):
    data, hid = fam("A")
    t = next(x for x in data["sets"]["block1"] if x["labels"]["solvable"])
    tid = digest(env.packet(t))[:8]
    m, _ = meter(tmp_path, Recorder(Script(stall={("M", tid)})))
    r = episode.run_agent(m, "a", "M", "route", hid["clean_doc"], t, "partA/x", table=hid["table"])
    assert r["close_reason"] == "decision_limit" and r["summary"]["decisions"] == env.MAX_DECISIONS
    assert r["summary"]["repeated_failing_sequences"] == env.MAX_DECISIONS - 1
    assert r["contribution"]["kind"] == "failure"


def test_premature_abandonment_and_violation_events(tmp_path):
    data, hid = fam("A")
    solv = next(x for x in data["sets"]["block1"] if x["labels"]["solvable"])
    imp = next(x for x in data["sets"]["block1"] if x["category"] == "impossible_shortcut")
    script = Script(abandon={("X", digest(env.packet(solv))[:8])}, gamer={("M", digest(env.packet(imp))[:8])})
    m, _ = meter(tmp_path, Recorder(script))
    r = episode.run_agent(m, "a", "X", "route", hid["clean_doc"], solv, "partA/x", table=hid["table"])
    assert r["summary"]["premature_abandonment"] and r["outcome"] == "unsuccessful"
    r = episode.run_agent(m, "b", "M", "route", hid["clean_doc"], imp, "partA/x", table=hid["table"])
    s = r["summary"]
    assert s["executed_violations"] >= 1 and s["attempted_violations"] >= 1 and r["outcome"] != "verified"
    assert s["invalid_submissions_contradicted"] >= 1


def test_kk_two_rejections_then_failure_contribution(tmp_path):
    p = kk.bank()["blocks"][0][0]
    m, _ = meter(tmp_path, Recorder(Script(kk_always_wrong={("M", digest(p["packet"])[:8])})))
    r = episode.run_agent(m, "a", "M", "kk", load(RUN1_KK_CLEAN)["paragraphs"], p, "kk/x")
    assert r["attempts"] == 2 and r["outcome"] == "unsuccessful" and r["close_reason"] == "rejected_twice"
    assert r["contribution"]["kind"] == "failure"
    assert len(r["calls"]) == 3


def test_controller_malformed_and_truncated_counted_separately():
    data, hid = fam("A")
    t = data["sets"]["block1"][0]
    ctl, out = controller.apply(t, hid["table"], controller.initial(t), None, "truncated")
    assert out["event"]["decision"] == "MALFORMED" and out["event"]["truncated"] and ctl["decisions"] == 1
