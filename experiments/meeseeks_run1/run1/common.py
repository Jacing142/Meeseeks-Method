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
    """Approximate GPT-6 Luna token count (o200k_base). Used for the 2,000-token document cap."""
    return len(_encoding().encode(text))
