"""Model boundary. The live client follows Stage 5 transport.py: urllib, no redirects, env-gated, store:false,
no provider conversation state. `Meter` wraps any client with the ledger."""
import json
import os
import time
import urllib.error
import urllib.request
from .common import MAX_OUTPUT, canonical, require

LIVE_FLAG = "RUN1_AUTHORISED"
COUNT_MARGIN = 64          # added to the provider's exact input count
BYTE_OVERHEAD = 4096       # framing allowance for the byte-length fallback bound


class TransportError(Exception):
    """The call may or may not have reached the provider. The ledger marks it unknown."""


class ProviderError(Exception):
    """The provider rejected the request (HTTP error). The run stops so the owner can see why."""


def byte_bound(req):
    """Upper bound on input tokens: byte-level BPE never yields more tokens than UTF-8 bytes."""
    keys = ("input", "tools", "text", "instructions")
    return len(canonical({k: req.get(k) for k in keys}).encode("utf-8")) + BYTE_OVERHEAD


def normalise(raw):
    """Provider response -> {status, items, text, usage}. Never reads hidden reasoning."""
    items = raw.get("output") or []
    texts, refused = [], False
    for item in items:
        if item.get("type") == "message":
            for c in item.get("content") or []:
                if c.get("type") == "output_text":
                    texts.append(c.get("text", ""))
                elif c.get("type") == "refusal":
                    refused = True
    status = raw.get("status", "failed")
    if refused:
        status = "refused"
    elif status == "incomplete":
        status = "truncated" if (raw.get("incomplete_details") or {}).get("reason") == "max_output_tokens" else "incomplete"
    u = raw.get("usage") or {}
    usage = {"input_tokens": u.get("input_tokens"), "output_tokens": u.get("output_tokens"),
             "reasoning_tokens": (u.get("output_tokens_details") or {}).get("reasoning_tokens", 0),
             "cached_tokens": (u.get("input_tokens_details") or {}).get("cached_tokens", 0)}
    return {"status": status, "items": items, "text": "".join(texts), "usage": usage,
            "model": raw.get("model"), "provider_id": raw.get("id")}


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class Live:
    mode = "live"

    def __init__(self, count_endpoint=True):
        require(os.getenv("MEESEEKS_LIVE") == LIVE_FLAG and os.getenv("OPENAI_API_KEY"),
                f"live calls disabled: set MEESEEKS_LIVE={LIVE_FLAG} and OPENAI_API_KEY")
        self.open = urllib.request.build_opener(_NoRedirect()).open
        self.count_endpoint = count_endpoint

    def _post(self, path, body, timeout=600):
        req = urllib.request.Request("https://api.openai.com/v1/responses" + path, data=canonical(body).encode(),
                                     headers={"Content-Type": "application/json",
                                              "Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]})
        with self.open(req, timeout=timeout) as stream:
            return json.loads(stream.read(20_000_000))

    def count_input(self, req):
        if self.count_endpoint:
            try:
                body = {k: req[k] for k in ("model", "input", "text", "tools", "reasoning", "tool_choice") if k in req}
                return int(self._post("/input_tokens", body, timeout=60)["input_tokens"]) + COUNT_MARGIN
            except (urllib.error.URLError, KeyError, ValueError, TimeoutError):
                pass
        return byte_bound(req)

    def call(self, req):
        require(req.get("store") is False and "previous_response_id" not in req and "conversation" not in req,
                "provider conversation state is not allowed")
        try:
            return normalise(self._post("", req))
        except urllib.error.HTTPError as exc:
            detail = exc.read(4000).decode("utf-8", "replace")
            if exc.code == 429 or exc.code >= 500:
                # Gateway, overload or rate limit: retryable; whether anything was billed is unknown.
                raise TransportError(f"HTTP {exc.code} {detail[:300]}") from exc
            # 4xx: the request itself was rejected (not billed). Fatal: a configuration problem.
            return {"status": "http_error", "items": [], "text": "", "error": f"{exc.code} {detail}",
                    "usage": {"input_tokens": 0, "output_tokens": 0, "reasoning_tokens": 0, "cached_tokens": 0}}
        except Exception as exc:  # network loss or timeout: billing unknown
            raise TransportError(type(exc).__name__ + ": " + str(exc)) from exc


class Meter:
    """Reserve -> call -> settle, with transport retries.

    A transport failure (5xx, 429, network) books that try's full reserved bound as `uncertain` spend and the
    identical request is resent after a backoff, up to RETRIES more times, each with its own reservation. Retries
    are invisible to the agent: it receives one response, so its attempts and learning opportunities are unchanged.
    """
    RETRIES = 2

    def __init__(self, client, ledger, backoff=(15, 30), sleep=time.sleep):
        self.client, self.ledger, self.backoff, self.sleep = client, ledger, backoff, sleep

    def call(self, req, phase, arm, extra=0):
        input_bound = self.client.count_input(req)
        failures = []
        for attempt in range(self.RETRIES + 1):
            idx = self.ledger.reserve(phase, arm, input_bound, req.get("max_output_tokens", MAX_OUTPUT), extra)
            started = time.monotonic()
            try:
                res = self.client.call(req)
            except TransportError as exc:
                self.ledger.uncertain(idx, f"transport failure (try {attempt + 1}): {exc}"[:500])
                failures.append({"call_id": idx, "error": str(exc)[:300], "seconds": round(time.monotonic() - started, 3)})
                if attempt == self.RETRIES:
                    raise TransportError(f"{len(failures)} consecutive transport failures; last: {exc}") from exc
                self.sleep(self.backoff[min(attempt, len(self.backoff) - 1)])
                continue
            res["seconds"] = round(time.monotonic() - started, 3)
            charged, estimate = self.ledger.settle(idx, res["usage"])
            if res["status"] == "http_error":
                raise ProviderError(res["error"])
            res.update(call_id=idx, charged=charged, estimate=estimate, input_bound=input_bound,
                       transport_failures=failures)
            return res


def parse_json(text):
    try:
        value = json.loads(text)
    except (TypeError, ValueError):
        return None
    return value if isinstance(value, dict) else None
