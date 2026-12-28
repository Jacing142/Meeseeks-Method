"""Aggregate budget ledger (design reused from Stage 5 budget.py). Integer nanodollars.

Before every call it reserves a worst-case bound: input upper bound x the highest input tariff plus
max_output_tokens x the output tariff (reasoning is billed as output and capped by max_output_tokens).
A call is refused if settled + in-flight holds + this bound + extra + the matched final-test reserve
would exceed the cap. An unknown outcome blocks all later calls until the owner reconciles it.
"""
from datetime import datetime, timezone
from decimal import Decimal, ROUND_CEILING
import json
from pathlib import Path
import sqlite3
import threading
from .common import MODEL, now, require

NANO = 1_000_000_000
LONG_CONTEXT = 272_000          # above this many input tokens the whole request is priced at long-context rates
LONG_INPUT, LONG_OUTPUT = Decimal(2), Decimal("1.5")


class BudgetStop(Exception):
    """A reservation would break the cap. The runner ends the current phase cleanly."""


class Blocked(Exception):
    """An unknown or overrun charge exists. Owner reconciliation is required before any further call."""


def upper(rate_per_million, tokens):
    """Nanodollars, rounded up. rate is USD per million tokens."""
    return int((Decimal(str(rate_per_million)) * tokens * 1000).to_integral_value(rounding=ROUND_CEILING))


def verify_prices(config, live):
    rates = config["rates"].get(MODEL) or {}
    require(set(rates) == {"input", "cached_input", "cache_write", "output"}
            and all(isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0 for v in rates.values()),
            "positive numeric rates for every tariff required")
    if live:
        require(config.get("verified_on") == datetime.now(timezone.utc).date().isoformat(),
                "re-verify today's provider prices in the prices file")
        require(str(config.get("source", "")).startswith("https://"), "price source URL required")
    return rates


class Ledger:
    def __init__(self, path, prices, cap_usd, live=False):
        self.rates = verify_prices(prices, live)
        self.cap = int(Decimal(str(cap_usd)) * NANO)
        self.final_reserve = lambda: 0
        self.lock = threading.Lock()
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, timeout=15, isolation_level=None, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS calls(id INTEGER PRIMARY KEY, phase TEXT, arm TEXT, input_bound INTEGER,
          bound INTEGER, extra INTEGER, charged INTEGER, estimate INTEGER, status TEXT, usage TEXT,
          reason TEXT, created TEXT, settled TEXT);
        """)
        # A reservation left by a crashed process may have been sent: book it conservatively at its bound.
        self.db.execute("UPDATE calls SET status='uncertain', charged=bound, estimate=bound, settled=?, "
                        "reason='process ended in flight; booked at reserved bound' WHERE status='reserved'", (now(),))

    @property
    def max_input_rate(self):
        return max(Decimal(str(self.rates[k])) for k in ("input", "cached_input", "cache_write"))

    def _mult(self, input_tokens):
        return (LONG_INPUT, LONG_OUTPUT) if input_tokens > LONG_CONTEXT else (Decimal(1), Decimal(1))

    def call_bound(self, input_bound, max_output):
        mi, mo = self._mult(input_bound)
        return upper(self.max_input_rate * mi, input_bound) + upper(Decimal(str(self.rates["output"])) * mo, max_output)

    def input_cost(self, tokens):
        return upper(self.max_input_rate * self._mult(tokens)[0], tokens)

    def output_cost(self, tokens, input_tokens=0):
        return upper(Decimal(str(self.rates["output"])) * self._mult(input_tokens)[1], tokens)

    def totals(self):
        """settled = spend counted against the cap: usage-based charges + uncertain calls at their bound + reconciled.
        usage_* come from provider-reported tokens x verified rates; nothing here is an invoice-confirmed amount."""
        r = self.db.execute("""SELECT count(*) calls,
            coalesce(sum(CASE WHEN status IN ('settled','reconciled','uncertain') THEN charged ELSE 0 END),0) settled,
            coalesce(sum(CASE WHEN status IN ('settled','reconciled','uncertain') THEN estimate ELSE 0 END),0) estimate,
            coalesce(sum(CASE WHEN status='settled' THEN charged ELSE 0 END),0) usage_charged,
            coalesce(sum(CASE WHEN status='settled' THEN estimate ELSE 0 END),0) usage_estimate,
            coalesce(sum(CASE WHEN status='uncertain' THEN charged ELSE 0 END),0) uncertain,
            coalesce(sum(CASE WHEN status='uncertain' THEN 1 ELSE 0 END),0) uncertain_calls,
            coalesce(sum(CASE WHEN status='reconciled' THEN charged ELSE 0 END),0) reconciled,
            coalesce(sum(CASE WHEN status='reserved' THEN bound+extra ELSE 0 END),0) held,
            coalesce(sum(CASE WHEN status IN ('unknown','overrun') THEN bound ELSE 0 END),0) unresolved
            FROM calls""").fetchone()
        return dict(r)

    def reserve(self, phase, arm, input_bound, max_output, extra=0):
        require(type(input_bound) is int and input_bound > 0 and type(max_output) is int and max_output > 0, "bounds")
        bound = self.call_bound(input_bound, max_output)
        final = self.final_reserve()  # computed outside the lock; it may count tokens
        with self.lock:
            if self.db.execute("SELECT 1 FROM calls WHERE status IN ('unknown','overrun') LIMIT 1").fetchone():
                raise Blocked("unknown or overrun charge: reconcile before any further call")
            t = self.totals()
            if t["settled"] + t["held"] + bound + extra + final > self.cap:
                raise BudgetStop(f"{phase}: settled {t['settled']} + held {t['held']} + call {bound} + extra {extra}"
                                 f" + final reserve {final} > cap {self.cap} (nanodollars)")
            return self.db.execute(
                "INSERT INTO calls(phase,arm,input_bound,bound,extra,status,created) VALUES(?,?,?,?,?,'reserved',?)",
                (phase, arm, input_bound, bound, extra, now())).lastrowid

    def settle(self, idx, usage):
        i, o = usage.get("input_tokens"), usage.get("output_tokens")
        cached = usage.get("cached_tokens") or 0
        with self.lock:
            row = self.db.execute("SELECT * FROM calls WHERE id=?", (idx,)).fetchone()
            require(row and row["status"] == "reserved", "not an in-flight call")
            if type(i) is not int or type(o) is not int or i < 0 or o < 0:
                self.db.execute("UPDATE calls SET status='unknown', reason='usage missing' WHERE id=?", (idx,))
                raise Blocked("provider usage missing")
            mi, mo = self._mult(i)
            charged = self.input_cost(i) + self.output_cost(o, i)
            estimate = (upper(Decimal(str(self.rates["input"])) * mi, i - cached)
                        + upper(Decimal(str(self.rates["cached_input"])) * mi, cached) + self.output_cost(o, i))
            status = "overrun" if charged > row["bound"] else "settled"
            self.db.execute("UPDATE calls SET charged=?, estimate=?, status=?, usage=?, settled=? WHERE id=?",
                            (charged, estimate, status, json.dumps(usage, sort_keys=True), now(), idx))
            if status == "overrun":
                raise Blocked("provider usage exceeded the reserved bound")
            return charged, estimate

    def uncertain(self, idx, reason):
        """A sent call whose outcome or billing is unknown: book its full reserved bound as spent. Non-blocking."""
        with self.lock:
            n = self.db.execute("UPDATE calls SET status='uncertain', charged=bound, estimate=bound, settled=?, reason=? "
                                "WHERE id=? AND status='reserved'", (now(), reason, idx)).rowcount
        require(n == 1, "not an in-flight call")

    def mark_uncertain(self, idx, reason):
        """Owner-approved correction: a call settled at zero usage after a transport error becomes uncertain at bound."""
        require(reason.strip(), "reason required")
        with self.lock:
            row = self.db.execute("SELECT * FROM calls WHERE id=?", (idx,)).fetchone()
            usage = json.loads(row["usage"] or "{}") if row else {}
            require(row and row["status"] == "settled" and not usage.get("input_tokens") and not usage.get("output_tokens"),
                    "only a settled zero-usage call can be marked uncertain")
            self.db.execute("UPDATE calls SET status='uncertain', charged=bound, estimate=bound, reason=? WHERE id=?",
                            (reason, idx))

    def unknown(self, idx, reason):
        with self.lock:
            self.db.execute("UPDATE calls SET status='unknown', reason=? WHERE id=? AND status='reserved'", (reason, idx))

    def release(self, idx, reason):
        """The request provably never reached the provider (e.g. refused locally before sending)."""
        with self.lock:
            self.db.execute("UPDATE calls SET status='released', charged=0, estimate=0, reason=? WHERE id=? AND status='reserved'",
                            (reason, idx))

    def unresolved(self):
        return [dict(r) for r in self.db.execute("SELECT id,phase,arm,bound,status,reason,created FROM calls "
                                                 "WHERE status IN ('unknown','overrun','reserved') ORDER BY id")]

    def reconcile(self, idx, charged_nanos, reason):
        """Owner action: record the billed amount for an unknown or overrun call."""
        require(type(charged_nanos) is int and charged_nanos >= 0 and reason.strip(), "amount and reason required")
        with self.lock:
            n = self.db.execute("UPDATE calls SET status='reconciled', charged=?, estimate=?, reason=? "
                                "WHERE id=? AND status IN ('unknown','overrun','uncertain')",
                                (charged_nanos, charged_nanos, reason, idx)).rowcount
        require(n == 1, "no unknown, overrun or uncertain call with that id")
