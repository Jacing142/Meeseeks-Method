import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pytest  # noqa: E402

CARRY = {"source": "test", "sha256": "test", "calls": 0, "charged": 0, "estimate": 0}


@pytest.fixture
def carry():
    return dict(CARRY)
