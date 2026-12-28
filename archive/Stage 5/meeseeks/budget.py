"""Durable aggregate pilot ledger. Integer nanodollars, including fallback and custody calls."""
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_CEILING
from pathlib import Path
import sqlite3
from .core import PLAN, canonical, digest, now, require

BILLION = 1_000_000_000
CEILING = 5 * BILLION
MODELS = [PLAN["api"][k] for k in ("primary_provisional","fallback_provisional")]
LIVE_ROOT = Path.home()/".meeseeks-pilot-v1"
LIMITS = {
    "pretest_task":(20,20),"pretest_reflection":(20,20),"source":(16,12),"reflection":(32,24),
    "combined":(8,2),"baseline":(20,20),"trial":(960,520),"recheck":(80,40),
    "inheritance":(8,8),"holdout":(24,24),"repair":(0,0),"retained":(0,0)}
def upper(rate, tokens):
    return int((Decimal(str(rate))*tokens*1000).to_integral_value(rounding=ROUND_CEILING))

def verify_prices(config):
    require(config["verified_on"]==datetime.now(timezone.utc).date().isoformat(),"reverify today's provider prices")
    require(config["all_in_verified"] is True and config["source"].startswith("https://"),"dated all-in price attestation required")
    require(set(config["rates"])==set(MODELS),"verify both model routes")
    for row in config["rates"].values():
        try:
            require(set(row)=={"input","read","write","output"} and all(Decimal(str(v)).is_finite() and
                    Decimal(str(v))>0 for v in row.values()),"positive verified rates required")
        except InvalidOperation as exc:
            raise ValueError("invalid model price; enter all verified rates") from exc

class Ledger:
    def __init__(self,path):
        path=Path(path)
        path.parent.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(path,timeout=15,isolation_level=None)
        self.db.row_factory=sqlite3.Row
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS attempts(id INTEGER PRIMARY KEY, slot TEXT, phase TEXT, model TEXT, req TEXT,
          bound INTEGER, charged INTEGER, billed INTEGER, status TEXT, usage TEXT, reason TEXT, created TEXT);
        CREATE TABLE IF NOT EXISTS settings(k TEXT PRIMARY KEY, v TEXT);
        """)

    def freeze(self,k,v):
        self.db.execute("INSERT OR IGNORE INTO settings VALUES(?,?)",(k,v))
        require(self.db.execute("SELECT v FROM settings WHERE k=?",(k,)).fetchone()[0]==v,"frozen "+k+" differs")

    def totals(self):
        r=self.db.execute("""SELECT count(*) calls, coalesce(sum(CASE WHEN billed IS NOT NULL THEN billed ELSE 0 END),0) billed,
            coalesce(sum(CASE WHEN billed IS NULL AND charged IS NOT NULL THEN charged ELSE 0 END),0) estimated,
            coalesce(sum(CASE WHEN billed IS NULL AND charged IS NULL THEN bound ELSE 0 END),0) held,
            coalesce(sum(coalesce(billed,charged,bound)),0) liability FROM attempts""").fetchone()
        return dict(r)

    def reserve(self,slot,phase,request,config,input_count,route):
        verify_prices(config)
        require(route in ("luna","mini") and phase in LIMITS,"unregistered phase")
        model=request["model"]
        require(model in MODELS,"unregistered model")
        if not phase.startswith("pretest"):
            require(model==MODELS[route=="mini"],"model outside frozen route")
        category=request["text"]["format"]["name"]
        caps=PLAN["request_tokens"][category]
        require(type(input_count) is int and 0<input_count<=caps["max_input"] and
                0<request["max_output_tokens"]<=caps["max_billed_output"],"token cap")
        rates=config["rates"][model]
        bound=upper(max(Decimal(str(rates[k])) for k in ("input","read","write")),caps["max_input"])+upper(rates["output"],request["max_output_tokens"])
        self.db.execute("BEGIN IMMEDIATE")
        try:
            # Prices and request digest stay bound on retry. Verification date can be renewed.
            self.freeze("rates",digest(config["rates"]))
            if not phase.startswith("pretest"):
                self.freeze("route",route)
            require(not self.db.execute("SELECT 1 FROM attempts WHERE status IN ('unknown','reserved','overrun') LIMIT 1").fetchone(),
                    "unreconciled or in-flight call: reservation retained")
            prior=self.db.execute("SELECT * FROM attempts WHERE slot=?",(slot,)).fetchall()
            require(not prior or (len(prior)==1 and prior[0]["status"]=="retryable" and prior[0]["req"]==digest(request)),
                    "duplicate slot or retry limit")
            retry=self.db.execute("SELECT count(*)-count(DISTINCT slot) FROM attempts").fetchone()[0]
            require(not prior or retry<(69 if route=="mini" else 120),"aggregate retry limit")
            if prior and phase.startswith("pretest"):
                require(self.db.execute("SELECT count(*)-count(DISTINCT slot) FROM attempts WHERE phase LIKE 'pretest%'").fetchone()[0]<4,"pretest retries")
            count=self.db.execute("SELECT count(DISTINCT slot) FROM attempts WHERE phase=?",(phase,)).fetchone()[0]
            require(count+(not prior)<=LIMITS[phase][route=="mini"],"phase allowance")
            totals=self.totals()
            require(totals["calls"]<(759 if route=="mini" else 1316),"attempt allowance")
            # Preserve all unspent registered follow-up slots before screening or optional work.
            follow=0
            if phase not in {"inheritance","holdout","pretest_task","pretest_reflection"}:
                for name in ("inheritance","holdout"):
                    done=self.db.execute("SELECT count(DISTINCT slot) FROM attempts WHERE phase=?",(name,)).fetchone()[0]
                    follow+=(LIMITS[name][0]-done)*(upper(max(Decimal(str(rates[k])) for k in ("input","read","write")),2600)+upper(rates["output"],900))
            require(totals["liability"]+bound+follow<=CEILING,"aggregate dollar cap or follow-up reserve")
            idx=self.db.execute("INSERT INTO attempts(slot,phase,model,req,bound,status,created) VALUES(?,?,?,?,?,'reserved',?)",
                                (slot,phase,model,digest(request),bound,now())).lastrowid
            self.db.commit()
            return idx
        except BaseException:
            self.db.rollback()
            raise

    def settle(self,idx,usage,rates,status):
        row=self.db.execute("SELECT * FROM attempts WHERE id=?",(idx,)).fetchone()
        require(row and row["status"]=="reserved","not a pending attempt")
        i,o=usage.get("input_tokens"),usage.get("output_tokens")
        require(type(i) is int and type(o) is int and i>=0 and o>=0,"unknown provider usage")
        # Use the highest verified input tariff on all returned tokens. The invoice can release the difference.
        charge=upper(max(Decimal(str(rates[k])) for k in ("input","read","write")),i)+upper(rates["output"],o)
        outcome="overrun" if charge>row["bound"] else status
        self.db.execute("UPDATE attempts SET charged=?,status=?,usage=? WHERE id=?",(charge,outcome,canonical(usage),idx))
        require(outcome!="overrun","provider exceeded bound; reconcile before continuing")

    def unknown(self,idx):
        self.db.execute("UPDATE attempts SET status='unknown' WHERE id=? AND status='reserved'",(idx,))

    def unresolved(self):
        return [dict(r) for r in self.db.execute("SELECT id,phase,status,bound,created FROM attempts WHERE status IN ('unknown','reserved','overrun') ORDER BY id")]

    def reconcile(self,idx,billed,reason,retry=False):
        require(type(billed) is int and billed>=0 and reason.strip(),"invoice amount and evidence required")
        row=self.db.execute("SELECT * FROM attempts WHERE id=?",(idx,)).fetchone()
        require(row and row["billed"] is None and (not retry or row["status"] in ("unknown","reserved")),"invalid reconciliation")
        changed=self.db.execute("UPDATE attempts SET billed=?,reason=?,status=? WHERE id=? AND billed IS NULL",
                        (billed,reason,"retryable" if retry else "reconciled",idx)).rowcount
        require(changed==1,"reconciliation already recorded")
