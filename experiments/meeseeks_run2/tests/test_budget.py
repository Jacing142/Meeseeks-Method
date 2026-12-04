import sqlite3
import pytest
from run2.common import digest
from run2.ledger import AggregateLedger, Blocked, BudgetStop, NANO, run1_carry, upper
from helpers import PRICES


def test_carry_forward_counts_and_is_immutable(tmp_path):
    carry = {"source": "x", "sha256": "abc", "calls": 3, "charged": int(4.995 * NANO), "estimate": int(3 * NANO)}
    led = AggregateLedger(tmp_path / "l.sqlite", PRICES, 5.0, carry=carry)
    assert led.totals()["settled"] == carry["charged"]
    with pytest.raises(BudgetStop):
        led.reserve("kk/core/M", "M", 1000, 16000)            # ~$0.0081 bound > $0.005 left
    with pytest.raises(sqlite3.DatabaseError):
        led.db.execute("UPDATE carry SET charged=0")
    with pytest.raises(Exception):
        AggregateLedger(tmp_path / "l.sqlite", PRICES, 5.0, carry={**carry, "sha256": "changed"})
    reopened = AggregateLedger(tmp_path / "l.sqlite", PRICES, 5.0)
    assert reopened.totals()["carry_charged"] == carry["charged"]
    with pytest.raises(Exception):
        AggregateLedger(tmp_path / "new.sqlite", PRICES, 5.0)    # a new ledger needs a carry-forward


def test_run1_carry_reads_without_modifying_and_refuses_unresolved(tmp_path):
    from run2.common import RUN1_LEDGER
    before = RUN1_LEDGER.read_bytes()
    c = run1_carry()
    assert c["calls"] == 670 and abs(c["charged"] / NANO - 1.3185) < 0.0001
    assert RUN1_LEDGER.read_bytes() == before
    db = sqlite3.connect(tmp_path / "r1.sqlite")
    db.execute("CREATE TABLE calls(id INTEGER PRIMARY KEY, status TEXT, charged INTEGER, estimate INTEGER)")
    db.execute("INSERT INTO calls(status, charged, estimate) VALUES('reserved', 1, 1)")
    db.commit()
    with pytest.raises(Exception):
        run1_carry(tmp_path / "r1.sqlite")


def test_absolute_per_call_bound_and_bucket_cap(tmp_path, carry):
    led = AggregateLedger(tmp_path / "l.sqlite", PRICES, 5.0, carry=carry, buckets={"kk": int(0.01 * NANO)})
    assert led.call_bound(1000, 16000) == upper(0.125, 1000) + upper(0.50, 16000)
    i = led.reserve("kk/core/M", "M", 1000, 16000)
    with pytest.raises(BudgetStop):
        led.reserve("kk/core/O", "O", 1000, 16000)            # bucket: settled + held + bound > $0.01
    led.settle(i, {"input_tokens": 500, "output_tokens": 100})
    led.reserve("kk/core/O", "O", 1000, 16000)
    led.reserve("partA/core/M", "M", 1000, 16000)            # other buckets unaffected


def test_protected_reserve_blocks_lower_priority(tmp_path, carry):
    led = AggregateLedger(tmp_path / "l.sqlite", PRICES, 1.0, carry=carry)
    led.protected = lambda bucket: int(0.995 * NANO)
    with pytest.raises(BudgetStop):
        led.reserve("kk/core/M", "M", 1000, 16000)
    led.protected = lambda bucket: 0
    led.reserve("kk/core/M", "M", 1000, 16000)


def test_unknown_charge_blocks_until_reconciled(tmp_path, carry):
    led = AggregateLedger(tmp_path / "l.sqlite", PRICES, 5.0, carry=carry)
    i = led.reserve("t", "M", 100, 100)
    led.unknown(i, "network loss")
    with pytest.raises(Blocked):
        led.reserve("t", "M", 100, 100)
    led.reconcile(i, 1234, "invoice checked")
    led.reserve("t", "M", 100, 100)


def test_uncertain_transport_failure_booked_at_bound_and_retried(tmp_path, carry):
    from run2.fake import Fake
    from run2.model import Meter, TransportError
    from run2 import prompts
    from helpers import fam

    class Flaky(Fake):
        def __init__(self):
            super().__init__()
            self.n = 0

        def call(self, req):
            self.n += 1
            if self.n == 1:
                raise TransportError("HTTP 502 (injected)")
            return super().call(req)
    led = AggregateLedger(tmp_path / "l.sqlite", PRICES, 5.0, carry=carry)
    m = Meter(Flaky(), led, backoff=(0, 0), sleep=lambda s: None)
    data, hid = fam("rep1")
    res = m.call(prompts.plan_request(hid["clean_doc"], data["sets"]["heldout"][0]), "final/core/x", "C")
    t = led.totals()
    assert res["status"] == "completed" and len(res["transport_failures"]) == 1
    assert t["uncertain_calls"] == 1 and t["uncertain"] > 0
