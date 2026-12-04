"""The only hosted boundary. No provider session, tools, automatic retries or redirects."""
import os
import urllib.request
from .core import canonical, digest, require, verifier
from .budget import Ledger, LIVE_ROOT, verify_prices

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args):
        return None

class Hosted:
    mode="live"
    retained_supported=False
    def __init__(self, config, route):
        require(os.getenv("MEESEEKS_LIVE")=="STAGE6_AUTHORISED" and os.getenv("OPENAI_API_KEY"),"live transport disabled")
        verify_prices(config)
        self.config=config
        self.route=route
        self.ledger=Ledger(LIVE_ROOT/"budget.sqlite")
        self.post=urllib.request.build_opener(NoRedirect()).open

    def _post(self,path,body):
        req=urllib.request.Request("https://api.openai.com/v1/responses"+path,data=canonical(body).encode(),
               headers={"Content-Type":"application/json","Authorization":"Bearer "+os.environ["OPENAI_API_KEY"]})
        with self.post(req,timeout=90) as stream:
            return verifier.strict_loads(stream.read(2_000_000))

    def call(self,req,slot,phase):
        require(os.getenv("MEESEEKS_LIVE")=="STAGE6_AUTHORISED","live disabled")
        require(req.get("tools")==[] and req.get("store") is False and req.get("service_tier")=="default"
                and req.get("background") is False and req.get("truncation")=="disabled","unregistered transport capabilities")
        prior=self.ledger.db.execute("SELECT * FROM attempts WHERE slot=? ORDER BY id DESC LIMIT 1",(slot,)).fetchone()
        if prior and prior["status"]!="retryable":
            require(prior["req"]==digest(req),"slot payload changed")
            require(prior["status"] not in ("reserved","unknown","overrun"),"unreconciled transport; inspect ledger before resuming")
            # The provider finished before the local trace was durably recorded, or the operator closed
            # a lost response. Preserve the assigned slot at zero utility without another charge.
            return {"status":"administrative_loss","raw":"","usage":{},"billing_id":prior["id"],"reason":"omitted duplicate send"}
        # Count the exact input, reasoning and strict schema. Fail closed if route cannot account for it.
        count=self._post("/input_tokens",{k:req[k] for k in ("model","input","text","tools","reasoning","truncation")})["input_tokens"]
        idx=self.ledger.reserve(slot,phase,req,self.config,count,self.route)
        try:
            result=self._post("",req)
            usage=result["usage"]
            status=result["status"]
            content=[c for item in result.get("output",[]) if item["type"]=="message" for c in item["content"]]
            raw="".join(c["text"] for c in content if c["type"]=="output_text")
            if any(c["type"]=="refusal" for c in content):
                status="refused"
            elif status=="incomplete" and (result.get("incomplete_details") or {}).get("reason")=="max_output_tokens":
                status="truncated"
            require(result.get("service_tier") in (None,"default") and
                    (result.get("model")==req["model"] or result.get("model") in self.config.get("verified_aliases",{}).get(req["model"],[])),
                    "unverified provider route")
            from .core import PLAN
            caps=PLAN["request_tokens"][req["text"]["format"]["name"]]
            require(type(usage.get("input_tokens")) is int and usage["input_tokens"]<=caps["max_input"] and
                    type(usage.get("output_tokens")) is int and usage["output_tokens"]<=req["max_output_tokens"],
                    "provider usage outside pinned caps")
            self.ledger.settle(idx,usage,self.config["rates"][req["model"]],status)
            return {"status":status,"raw":raw,"usage":usage,"provider_id":result.get("id"),"model":result["model"],
                    "billing_id":idx,"reason":(result.get("incomplete_details") or {}).get("reason")}
        except Exception as exc:
            self.ledger.unknown(idx)
            return {"status":"unknown_billing","raw":"","usage":{},"billing_id":idx,"reason":type(exc).__name__}
