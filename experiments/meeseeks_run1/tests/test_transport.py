import io
import urllib.error
import pytest
from run1.ledger import BudgetStop, Ledger
from run1.model import Live, Meter, ProviderError, TransportError

PRICES = {"rates": {"gpt-6-luna": {"input": 0.10, "cached_input": 0.01, "cache_write": 0.125, "output": 0.50}}}
OK = {"status": "completed", "items": [], "text": "{}", "usage": {"input_tokens": 10, "output_tokens": 5,
                                                                  "reasoning_tokens": 0, "cached_tokens": 0}}


class Flaky:
    def __init__(self, failures, result=OK):
        self.failures, self.result, self.calls = failures, result, 0

    def count_input(self, req):
        return 100

    def call(self, req):
        self.calls += 1
        if self.calls <= self.failures:
            raise TransportError("HTTP 502 upstream request failed")
        return dict(self.result)


def meter(tmp_path, client, cap=1.0):
    led = Ledger(tmp_path / "l.sqlite", PRICES, cap)
    return led, Meter(client, led, backoff=(0, 0), sleep=lambda s: None)


REQ = {"max_output_tokens": 16000}


@pytest.mark.parametrize("n", [1, 2])
def test_retry_then_success_books_failures_at_bound(tmp_path, n):
    led, m = meter(tmp_path, Flaky(n))
    res = m.call(REQ, "stream", "M")
    assert len(res["transport_failures"]) == n
    rows = [dict(r) for r in led.db.execute("SELECT status, charged, bound FROM calls ORDER BY id")]
    assert [r["status"] for r in rows] == ["uncertain"] * n + ["settled"]
    assert all(r["charged"] == r["bound"] for r in rows[:n])


def test_three_failures_raise(tmp_path):
    led, m = meter(tmp_path, Flaky(3))
    with pytest.raises(TransportError):
        m.call(REQ, "stream", "M")
    assert led.totals()["uncertain_calls"] == 3


def test_each_retry_needs_its_own_reservation(tmp_path):
    led, m = meter(tmp_path, Flaky(1), cap=0.01)  # one bound (~$0.0081) fits, a second does not
    with pytest.raises(BudgetStop):
        m.call(REQ, "stream", "M")


def test_client_error_is_not_retried(tmp_path):
    bad = {**OK, "status": "http_error", "error": "400 bad schema",
           "usage": {"input_tokens": 0, "output_tokens": 0, "reasoning_tokens": 0, "cached_tokens": 0}}
    client = Flaky(0, bad)
    led, m = meter(tmp_path, client)
    with pytest.raises(ProviderError):
        m.call(REQ, "stream", "M")
    assert client.calls == 1


def test_retries_do_not_add_agent_attempts(tmp_path):
    from run1 import puzzles
    from run1.document import start_doc
    from run1.fake import Fake, Script
    from run1.lifecycle import run_agent
    p = puzzles.bank()["sets"]["stream"][0]

    class FlakyFake(Fake):
        def call(self, req):
            self.n = getattr(self, "n", 0) + 1
            if self.n in (1, 3):
                raise TransportError("HTTP 503")
            return super().call(req)
    fake = FlakyFake(Script(puzzles.bank()))
    led, m = meter(tmp_path, fake)
    r = run_agent(m, "a", "M", start_doc(), p, "stream", "stream")
    assert len(r["attempts"]) == 1 and r["contribution"] and r["outcome"] == "verified"
    assert len(r["attempts"][0]["transport_failures"]) == 1 and len(r["contribution"]["transport_failures"]) == 1


@pytest.mark.parametrize("code,retryable", [(502, True), (503, True), (429, True), (400, False), (401, False)])
def test_live_http_classification(monkeypatch, code, retryable):
    monkeypatch.setenv("MEESEEKS_LIVE", "RUN1_AUTHORISED")
    monkeypatch.setenv("OPENAI_API_KEY", "dummy")
    live = Live(count_endpoint=False)

    def boom(req, timeout=0):
        raise urllib.error.HTTPError("https://api.openai.com/v1/responses", code, "x", {}, io.BytesIO(b"upstream"))
    live.open = boom
    req = {"store": False, "model": "m", "input": []}
    if retryable:
        with pytest.raises(TransportError):
            live.call(req)
    else:
        assert live.call(req)["status"] == "http_error"
