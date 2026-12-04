"""Paths, Stage 5 reuse and small helpers."""
from functools import lru_cache
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
S5 = REPO / "archive" / "Stage 5"
if str(S5) not in sys.path:
    sys.path.insert(0, str(S5))

_bytecode = sys.dont_write_bytecode
sys.dont_write_bytecode = True  # keep the read-only Stage 4/5 folders free of __pycache__
from meeseeks import logic as s5logic  # noqa: E402  (Stage 5 solver, claim evaluation, fingerprints)
from meeseeks.core import Store, canonical, digest, now, require, uid  # noqa: E402,F401
sys.dont_write_bytecode = _bytecode

MODEL = "gpt-6-luna"
MAX_OUTPUT = 16_000
DOC_TOKEN_CAP = 2_000
BATCH = 4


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
    """Approximate GPT-6 Luna token count (o200k_base). Used for the 2,000-token document cap."""
    return len(_encoding().encode(text))
