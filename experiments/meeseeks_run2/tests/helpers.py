"""Shared helpers for the Run 2 tests."""
from run2.common import ROOT, load
from run2.fake import Fake, Script
from run2.ledger import AggregateLedger
from run2.model import Meter
from run2.routing import generate

PRICES = load(ROOT / "config" / "prices.dryrun.json")
CARRY = {"source": "test", "sha256": "test", "calls": 0, "charged": 0, "estimate": 0}


def meter(tmp_path, client=None, cap=5.0, carry=None, buckets=None):
    led = AggregateLedger(tmp_path / "l.sqlite", PRICES, cap, carry=carry or CARRY, buckets=buckets)
    return Meter(client or Fake(Script()), led, backoff=(0, 0), sleep=lambda s: None), led


def fam(name):
    return generate.bank()["families"][name], generate.secrets()["families"][name]


class Recorder(Fake):
    """Fake that keeps every request."""
    def __init__(self, script=None):
        super().__init__(script)
        self.reqs = []

    def call(self, req):
        self.reqs.append(req)
        return super().call(req)
