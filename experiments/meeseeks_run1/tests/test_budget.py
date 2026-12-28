import pytest
from run1.ledger import Blocked, BudgetStop, Ledger, NANO, upper

PRICES = {"rates": {"gpt-6-luna": {"input": 0.10, "cached_input": 0.01, "cache_write": 0.125, "output": 0.50}}}


def make(tmp_path, cap=0.05):
    return Ledger(tmp_path / "l.sqlite", PRICES, cap)


def test_bound_uses_highest_input_rate_and_full_output(tmp_path):
    led = make(tmp_path)
    assert led.call_bound(1000, 16000) == upper(0.125, 1000) + upper(0.50, 16000)


def test_reserve_refused_at_ceiling(tmp_path):
    led = make(tmp_path, cap=0.01)          # one 16k-output call bound is ~$0.008
    i = led.reserve("t", "M", 1000, 16000)
    with pytest.raises(BudgetStop):          # a second in-flight worst case would exceed $0.01
        led.reserve("t", "M", 1000, 16000)
    led.settle(i, {"input_tokens": 900, "output_tokens": 500})
    led.reserve("t", "M", 1000, 16000)       # actual spend released the hold


def test_final_reserve_is_held(tmp_path):
    led = make(tmp_path, cap=0.05)
    led.final_reserve = lambda: int(0.045 * NANO)
    with pytest.raises(BudgetStop):
        led.reserve("stream", "M", 1000, 16000)
    led.final_reserve = lambda: int(0.03 * NANO)
    led.reserve("stream", "M", 1000, 16000)


def test_extra_hold_counts(tmp_path):
    led = make(tmp_path, cap=0.02)
    with pytest.raises(BudgetStop):
        led.reserve("stream", "P", 1000, 16000, extra=int(0.015 * NANO))


def test_unknown_blocks_until_reconciled(tmp_path):
    led = make(tmp_path)
    i = led.reserve("t", "M", 100, 100)
    led.unknown(i, "network loss")
    with pytest.raises(Blocked):
        led.reserve("t", "M", 100, 100)
    led.reconcile(i, 1234, "invoice checked")
    led.reserve("t", "M", 100, 100)


def test_overrun_and_missing_usage_block(tmp_path):
    led = make(tmp_path)
    i = led.reserve("t", "M", 100, 100)
    with pytest.raises(Blocked):
        led.settle(i, {"input_tokens": 100, "output_tokens": 5000})
    with pytest.raises(Blocked):
        led.reserve("t", "M", 100, 100)
    led2 = Ledger(tmp_path / "l2.sqlite", PRICES, 1)
    j = led2.reserve("t", "M", 100, 100)
    with pytest.raises(Blocked):
        led2.settle(j, {"input_tokens": None, "output_tokens": 3})


def test_crashed_inflight_is_booked_uncertain_at_bound(tmp_path):
    led = make(tmp_path)
    i = led.reserve("t", "M", 100, 100)
    again = Ledger(tmp_path / "l.sqlite", PRICES, 0.05)
    row = again.db.execute("SELECT status, charged, bound FROM calls WHERE id=?", (i,)).fetchone()
    assert row["status"] == "uncertain" and row["charged"] == row["bound"]
    again.reserve("t", "M", 100, 100)  # conservative booking does not block


def test_uncertain_counts_as_spend_and_is_reported_separately(tmp_path):
    led = make(tmp_path, cap=0.02)
    i = led.reserve("t", "M", 1000, 16000)
    led.uncertain(i, "HTTP 502")
    t = led.totals()
    assert t["settled"] == t["uncertain"] == led.call_bound(1000, 16000) and t["usage_charged"] == 0
    assert t["uncertain_calls"] == 1
    with pytest.raises(BudgetStop):  # 2 x $0.0081 + another bound > $0.02
        led.reserve("t", "M", 1000, 16000)
        led.reserve("t", "M", 1000, 16000)


def test_mark_uncertain_only_on_zero_usage_settled_rows(tmp_path):
    led = make(tmp_path)
    i = led.reserve("t", "M", 100, 100)
    led.settle(i, {"input_tokens": 0, "output_tokens": 0})
    led.mark_uncertain(i, "HTTP 502 after 77 s")
    assert led.totals()["uncertain_calls"] == 1
    j = led.reserve("t", "M", 100, 100)
    led.settle(j, {"input_tokens": 50, "output_tokens": 5})
    with pytest.raises(ValueError):
        led.mark_uncertain(j, "x")


def test_live_prices_must_be_verified_today():
    from run1.ledger import verify_prices
    with pytest.raises(ValueError):
        verify_prices({**PRICES, "verified_on": "2000-01-01", "source": "https://x"}, live=True)
    with pytest.raises(ValueError):
        verify_prices({"rates": {"gpt-6-luna": {"input": None, "cached_input": 1, "cache_write": 1, "output": 1}}}, live=False)


def test_long_context_pricing_in_bound_and_charge(tmp_path):
    led = make(tmp_path, cap=1)
    short = led.call_bound(272_000, 1000)
    long = led.call_bound(272_001, 1000)
    assert long >= 2 * upper(0.125, 272_001) + upper(0.75, 1000) and long > 1.9 * short
    i = led.reserve("t", "P", 300_000, 1000)
    charged, estimate = led.settle(i, {"input_tokens": 300_000, "output_tokens": 1000, "cached_tokens": 0})
    assert estimate == upper(0.20, 300_000) + upper(0.75, 1000)
