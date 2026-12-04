"""Paths, Run 1 reuse (read-only imports) and small helpers.

Run 1 lives in ../meeseeks_run1 and is never modified. Its modules are imported with bytecode writing switched
off so the Run 1 folder stays untouched.
"""
from functools import lru_cache
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
RUN1 = REPO / "meeseeks_run1"
if str(RUN1) not in sys.path:
    sys.path.insert(0, str(RUN1))

_bytecode = sys.dont_write_bytecode
sys.dont_write_bytecode = True
from run1.common import Store, canonical, digest, now, require, s5logic, uid  # noqa: E402,F401
from run1 import checker as r1checker  # noqa: E402,F401
from run1 import document as r1doc  # noqa: E402,F401
from run1 import ledger as r1ledger  # noqa: E402,F401
from run1 import model as r1model  # noqa: E402,F401
from run1 import puzzles as r1puzzles  # noqa: E402,F401
from run1 import safety as r1safety  # noqa: E402,F401
sys.dont_write_bytecode = _bytecode

MODEL = "gpt-6-luna"
EFFORT = "medium"
KK_MAX_OUTPUT = 16_000          # kept from Run 1 for knights and knaves
ROUTE_MAX_OUTPUT = 16_000       # provisional; set from live-check measurements (config/schedule.json)
DOC_TOKEN_CAP = 2_000
STATES = ("A", "B", "C")
RUN1_LEDGER = RUN1 / "live" / "ledger.sqlite"
RUN1_KK_CLEAN = RUN1 / "hidden" / "clean_doc.json"


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


@lru_cache(maxsize=1)
def _encoding():
    import tiktoken
    return tiktoken.get_encoding("o200k_base")


def tokens(text):
    """Approximate GPT-6 Luna token count (o200k_base)."""
    return len(_encoding().encode(text))


def route_max_output():
    """The routing output allowance frozen in config/schedule.json after the live check (provisional default)."""
    path = ROOT / "config" / "schedule.json"
    if path.exists():
        value = load(path).get("route_max_output")
        if isinstance(value, int) and 1_000 <= value <= 16_000:
            return value
    return ROUTE_MAX_OUTPUT
