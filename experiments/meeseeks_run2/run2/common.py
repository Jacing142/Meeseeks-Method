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


TOKENIZER_HELP = (
    "The o200k_base tokenizer is unavailable. tiktoken downloads it once from "
    "https://openaipublic.blob.core.windows.net/encodings/o200k_base.tiktoken (SHA-256 "
    "446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d) and caches it. Run "
    "python -c \"import tiktoken; tiktoken.get_encoding('o200k_base')\" once with network access, or set "
    "TIKTOKEN_CACHE_DIR to a directory containing that file saved as fb374d419588a4632f3f557e76b4b70aebbca790. "
    "See docs/reproduce.md, section 'Tokenizer'."
)


@lru_cache(maxsize=1)
def _encoding():
    import tiktoken
    try:
        return tiktoken.get_encoding("o200k_base")
    except Exception as error:  # publication adaptation: actionable message only, no behavioural change
        raise RuntimeError(TOKENIZER_HELP) from error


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
