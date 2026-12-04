from run2 import kk
from run2.common import s5logic


def test_bank_verified_and_distinct_from_run1():
    assert kk.verify(independent=False) == 61
    reserved = kk.run1_reserved()
    for block in kk.bank()["blocks"]:
        assert len(block) == 12
        for p in block:
            assert 6 <= p["speakers"] <= 16
            assert not (s5logic.fingerprints(p["packet"]) & reserved)


def test_block_composition():
    for b, block in enumerate(kk.bank()["blocks"]):
        classes = sorted(p["class"] for p in block)
        assert classes.count("UNIQUE") == 6 and classes.count("MULTIPLE") == 3 and classes.count("IMPOSSIBLE") == 3
        sizes = sorted(p["speakers"] for p in block)
        assert sizes == [6, 8, 8, 10, 10, 12, 12, 12, 14, 14, 16, 16]
