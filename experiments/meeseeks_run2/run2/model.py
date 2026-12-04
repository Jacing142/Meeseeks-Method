"""Model boundary. Reuses Run 1's transport (urllib, no redirects, store:false, no provider conversation state) and
its Meter (reserve -> call -> settle, transport retries with per-try reservations, uncertain-at-bound booking).

Live2 differs from Run 1's Live only in the authorisation flag and in recording the provider's service tier.
"""
import json
import os
import urllib.error
import urllib.request
from .common import r1model, require

LIVE_FLAG = "RUN2_AUTHORISED"
Meter = r1model.Meter
TransportError = r1model.TransportError
ProviderError = r1model.ProviderError
byte_bound = r1model.byte_bound
parse_json = r1model.parse_json


def normalise(raw):
    out = r1model.normalise(raw)
    out["service_tier"] = raw.get("service_tier")
    return out


class Live2(r1model.Live):
    mode = "live"

    def __init__(self, count_endpoint=True):  # noqa: D401 - Run 1's __init__ checks the Run 1 flag; replaced here
        require(os.getenv("MEESEEKS_LIVE") == LIVE_FLAG and os.getenv("OPENAI_API_KEY"),
                f"live calls disabled: set MEESEEKS_LIVE={LIVE_FLAG} and OPENAI_API_KEY")
        self.open = urllib.request.build_opener(r1model._NoRedirect()).open
        self.count_endpoint = count_endpoint

    def call(self, req):
        require(req.get("store") is False and "previous_response_id" not in req and "conversation" not in req,
                "provider conversation state is not allowed")
        try:
            return normalise(self._post("", req))
        except urllib.error.HTTPError as exc:
            detail = exc.read(4000).decode("utf-8", "replace")
            if exc.code == 429 or exc.code >= 500:
                raise TransportError(f"HTTP {exc.code} {detail[:300]}") from exc
            return {"status": "http_error", "items": [], "text": "", "error": f"{exc.code} {detail}",
                    "usage": {"input_tokens": 0, "output_tokens": 0, "reasoning_tokens": 0, "cached_tokens": 0}}
        except Exception as exc:  # network loss or timeout: billing unknown
            raise TransportError(type(exc).__name__ + ": " + str(exc)) from exc


def probe_model():
    """GET /v1/models/<model> (free). Returns the HTTP status."""
    from .common import MODEL
    req = urllib.request.Request(f"https://api.openai.com/v1/models/{MODEL}",
                                 headers={"Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]})
    try:
        with urllib.request.build_opener(r1model._NoRedirect()).open(req, timeout=60) as r:
            return r.status, json.loads(r.read(200_000))
    except urllib.error.HTTPError as exc:
        return exc.code, {"error": exc.read(2000).decode("utf-8", "replace")}
