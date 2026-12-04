"""Aggregate budget ledger for Run 2, built on Run 1's ledger (integer nanodollars).

Hard rules, enforced on every call:
- Absolute per-call hold: input upper bound x the highest input tariff + max_output_tokens x the output tariff
  (long-context multipliers above 272k input tokens), exactly as in Run 1.
- Aggregate ceiling: Run 1's counted (conservative) spend is booked once as an immutable carry-forward row, so a
  new database can never reset the $5 total. A call is refused if carry + Run 2 settled + in-flight holds + this
  call + protected reserves would exceed the cap.
- An unknown or overrun charge blocks every later call until the owner reconciles it.

Planning mechanisms (owner-accepted), which never relax the hard rules:
- Phase buckets: each phase prefix ("kk", "partA", "learning", ...) has an allocation cap.
- Protected reserves: a callable returns the reserve held for higher-priority phases not yet run.
"""
import hashlib
from pathlib import Path
import sqlite3
import threading
from .common import RUN1_LEDGER, now, r1ledger, require

NANO = r1ledger.NANO
BudgetStop = r1ledger.BudgetStop
Blocked = r1ledger.Blocked
upper = r1ledger.upper
verify_prices = r1ledger.verify_prices


def usd(nanos):
    return round(nanos / NANO, 4)


def run1_carry(path=RUN1_LEDGER):
    """Read Run 1's ledger without modifying it. Refuses if any Run 1 call is unresolved."""
    path = Path(path)
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    db = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
    try:
        unresolved = db.execute("SELECT count(*) FROM calls WHERE status IN ('reserved','unknown','overrun')").fetchone()[0]
        require(unresolved == 0, "Run 1 ledger has unresolved calls: reconcile them in Run 1 first")
        n, charged, estimate = db.execute(
            "SELECT count(*), coalesce(sum(charged),0), coalesce(sum(estimate),0) FROM calls "
            "WHERE status IN ('settled','uncertain','reconciled')").fetchone()
    finally:
        db.close()
    return {"source": "meeseeks_run1/live/ledger.sqlite", "sha256": sha, "calls": n, "charged": charged,
            "estimate": estimate}


class AggregateLedger(r1ledger.Ledger):
    def __init__(self, path, prices, cap_usd=5.0, live=False, carry=None, buckets=None):
        super().__init__(path, prices, cap_usd, live)
        self.lock = threading.RLock()      # every read takes the lock: the connection is shared across worker threads
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS carry(id TEXT PRIMARY KEY, source TEXT, sha256 TEXT, calls INTEGER,
          charged INTEGER, estimate INTEGER, created TEXT);
        CREATE TRIGGER IF NOT EXISTS carry_no_update BEFORE UPDATE ON carry BEGIN SELECT RAISE(ABORT,'immutable'); END;
        CREATE TRIGGER IF NOT EXISTS carry_no_delete BEFORE DELETE ON carry BEGIN SELECT RAISE(ABORT,'immutable'); END;
        """)
        row = self.db.execute("SELECT * FROM carry WHERE id='run1'").fetchone()
        if row is None:
            require(carry is not None, "a Run 1 carry-forward is required for a new Run 2 ledger")
            self.db.execute("INSERT INTO carry VALUES('run1',?,?,?,?,?,?)",
                            (carry["source"], carry["sha256"], carry["calls"], carry["charged"], carry["estimate"], now()))
        elif carry is not None:
            require(row["sha256"] == carry["sha256"] and row["charged"] == carry["charged"],
                    "Run 1 ledger changed after its carry-forward was booked: owner review required")
        self.buckets = dict(buckets or {})        # bucket -> cap in nanodollars
        self.protected = lambda bucket: 0           # nanodollars held for higher-priority phases

    def carry(self):
        with self.lock:
            return dict(self.db.execute("SELECT * FROM carry WHERE id='run1'").fetchone())

    def totals(self):
        with self.lock:
            t = super().totals()
            c = self.carry()
        t.update(run2_settled=t["settled"], run2_estimate=t["estimate"], carry_charged=c["charged"],
                 carry_estimate=c["estimate"])
        t["settled"] += c["charged"]
        t["estimate"] += c["estimate"]
        return t

    def bucket_spend(self, bucket):
        """Counted spend plus in-flight holds for one phase bucket."""
        with self.lock:
            r = self.db.execute("""SELECT
                coalesce(sum(CASE WHEN status IN ('settled','reconciled','uncertain') THEN charged ELSE 0 END),0),
                coalesce(sum(CASE WHEN status='reserved' THEN bound+extra ELSE 0 END),0),
                coalesce(sum(CASE WHEN status IN ('settled','reconciled','uncertain') THEN estimate ELSE 0 END),0)
                FROM calls WHERE phase=? OR phase LIKE ?""", (bucket, bucket + "/%")).fetchone()
        return {"charged": r[0], "held": r[1], "estimate": r[2]}

    def remaining(self):
        t = self.totals()
        return self.cap - t["settled"] - t["held"]

    def reserve(self, phase, arm, input_bound, max_output, extra=0):
        require(type(input_bound) is int and input_bound > 0 and type(max_output) is int and max_output > 0, "bounds")
        bound = self.call_bound(input_bound, max_output)
        bucket = phase.split("/")[0]
        protected = self.protected(bucket)     # computed outside the lock
        final = self.final_reserve()
        with self.lock:
            if self.db.execute("SELECT 1 FROM calls WHERE status IN ('unknown','overrun') LIMIT 1").fetchone():
                raise Blocked("unknown or overrun charge: reconcile before any further call")
            t = self.totals()
            if t["settled"] + t["held"] + bound + extra + protected + final > self.cap:
                raise BudgetStop(f"{phase}: aggregate {t['settled']} + held {t['held']} + call {bound} + extra {extra}"
                                 f" + protected {protected + final} > cap {self.cap} (nanodollars)")
            if bucket in self.buckets:
                b = self.bucket_spend(bucket)
                if b["charged"] + b["held"] + bound + extra > self.buckets[bucket]:
                    raise BudgetStop(f"{phase}: bucket '{bucket}' {b['charged']} + held {b['held']} + call {bound}"
                                     f" > allocation {self.buckets[bucket]} (nanodollars)")
            return self.db.execute(
                "INSERT INTO calls(phase,arm,input_bound,bound,extra,status,created) VALUES(?,?,?,?,?,'reserved',?)",
                (phase, arm, input_bound, bound, extra, now())).lastrowid
