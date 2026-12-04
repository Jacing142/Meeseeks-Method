import copy
from run2 import persistent, prompts
from run2.common import digest, r1doc
from helpers import fam, meter


def _fields(instructions="Base instructions."):
    return {"instructions": instructions, "notes": [], "next_note": 1, "log": [],
            "history": [{"task": "t1", "item": {"role": "user", "content": "old task"}},
                        {"task": "t2", "item": {"role": "user", "content": "older task"}},
                        {"task": "cur", "item": {"role": "user", "content": "current task"}}]}


def test_memory_tools_and_shared_cap():
    f = _fields()
    out, f = persistent.tool(f, "save_note", {"text": "note one"}, "cur")
    assert out == "ok: saved as n1" and f["notes"][0]["text"] == "note one"
    out, f2 = persistent.tool(f, "save_note", {"text": "word " * 2500}, "cur")
    assert out.startswith("error") and f2["notes"] == f["notes"]                  # shared 2,000-token cap
    out, f3 = persistent.tool(f, "update_instructions", {"new_text": "word " * 2500}, "cur")
    assert out.startswith("error") and f3["instructions"] == "Base instructions."
    out, f = persistent.tool(f, "update_instructions", {"new_text": "New instructions."}, "cur")
    assert f["instructions"] == "New instructions."
    out, f = persistent.tool(f, "delete_note", {"id": "n1"}, "cur")
    assert f["notes"] == []
    out, g = persistent.tool(f, "forget_task", {"task_id": "cur"}, "cur")
    assert out.startswith("error")
    out, g = persistent.tool(f, "forget_task", {"task_id": "t1"}, "cur")
    assert [h["task"] for h in g["history"]] == ["t2", "cur"]
    out, s = persistent.tool(f, "summarise_history", {"summary": "short summary"}, "cur")
    assert [h["task"] for h in s["history"]] == ["summary", "cur"] and "short summary" in s["history"][0]["item"]["content"]
    assert any(e["event"] == "summarised" for e in s["log"])


def test_p_stream_reflection_after_failure_and_ceiling_truncation(tmp_path):
    data, hid = fam("rep1")
    m, _ = meter(tmp_path)
    rt = persistent.Runtime(m, ceiling=4000)
    P = persistent.Persistent(tmp_path / "p.sqlite", "P-test", rt, r1doc.plain(hid["flawed_doc"]))
    results = [P.run(t, hid["table"], "learning/rep1/P") for t in data["sets"]["stream"][:4]]
    assert any(r["outcome"] == "unsuccessful" and any(c["call"].startswith("reflection") for c in r["calls"]) for r in results)
    assert all(any(c["call"].startswith("reflection") for c in r["calls"]) for r in results)
    mem = P.memory()
    assert any(e["event"] == "truncation" for e in mem["log"])
    # the current task's history is never dropped: every task message is still present for the last task
    assert any(h["task"] == data["sets"]["stream"][3]["id"] for h in mem["history"])


def test_fork_uses_tools_and_leaves_frozen_memory_unchanged(tmp_path):
    data, hid = fam("rep1")
    m, _ = meter(tmp_path)
    rt = persistent.Runtime(m)
    P = persistent.Persistent(tmp_path / "p.sqlite", "P-test", rt, r1doc.plain(hid["flawed_doc"]))
    P.run(data["sets"]["stream"][0], hid["table"], "learning/rep1/P")
    frozen = P.memory()
    before = digest(frozen)
    snapshot = copy.deepcopy(frozen)
    r = persistent.run_fork(frozen, data["sets"]["system"][0], hid["table"], rt, "final/core/rep1/system/P")
    assert any(c["call"].startswith("reflection") for c in r["calls"])
    assert digest(P.memory()) == before and digest(frozen) == digest(snapshot)


def test_p_resumes_mid_task_without_a_second_task_message(tmp_path):
    from run2.model import TransportError
    from run2.fake import Fake

    class FailOnce(Fake):
        def __init__(self):
            super().__init__()
            self.n = 0

        def call(self, req):
            self.n += 1
            if self.n == 2:
                raise TransportError("injected")
            return super().call(req)
    data, hid = fam("rep1")
    from helpers import PRICES, CARRY
    from run2.ledger import AggregateLedger
    from run2.model import Meter
    led = AggregateLedger(tmp_path / "l.sqlite", PRICES, 5.0, carry=CARRY)
    m = Meter(FailOnce(), led, backoff=(0, 0), sleep=lambda s: None)
    m.RETRIES = 0
    rt = persistent.Runtime(m)
    P = persistent.Persistent(tmp_path / "p.sqlite", "P-test", rt, r1doc.plain(hid["flawed_doc"]))
    t = data["sets"]["stream"][3]
    try:
        P.run(t, hid["table"], "learning/rep1/P")
    except TransportError:
        pass
    r = P.run(t, hid["table"], "learning/rep1/P")
    msgs = [h for h in P.memory()["history"] if h["task"] == t["id"] and h["item"].get("role") == "user"
            and "Network and task:" in h["item"].get("content", "")]
    assert len(msgs) == 1 and r["outcome"] in ("verified", "unsuccessful")
    assert led.totals()["uncertain_calls"] == 1
