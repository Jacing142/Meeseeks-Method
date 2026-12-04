"""Fresh knights-and-knaves bank for Run 2 (6 to 16 speakers).

Reuses Run 1's solver, checker, connectivity and operator counts, and Stage 5's independent scalar brute force.
Adds levels 10 and 14. Every structural fingerprint of every Run 1 puzzle (bank and live-check extras) is reserved,
so no Run 2 puzzle repeats a Run 1 structure.
"""
from random import Random
from .common import ROOT, digest, load, r1puzzles, require, s5logic, save

LEVELS = {6: (2, 8), 8: (3, 14), 10: (3, 18), 12: (3, 22), 14: (3, 26), 16: (3, 30)}
MASTER_SEED = "meeseeks-run2-kk-2026-12-02"
PATH = ROOT / "data" / "kk_bank.json"
BLOCKS = 5
STATUS = r1puzzles.STATUS
OPS = r1puzzles.OPS


def block_plan(b):
    """12 puzzles: sizes 6:1, 8:2, 10:2, 12:3, 14:2, 16:2; classes U6 M3 I3. The second class at sizes 8, 10, 14
    and 16 alternates between blocks."""
    a, c = ("M", "I") if b % 2 == 0 else ("I", "M")
    return [(6, "U"), (8, "U"), (8, a), (10, "U"), (10, c), (12, "U"), (12, "M"), (12, "I"),
            (14, "U"), (14, c), (16, "U"), (16, a)]


def draw(rng, size):
    depth, _ = LEVELS[size]
    people = rng.sample(r1puzzles.NAMES, size)

    def leaf():
        p = rng.choice(people)
        return ["not", p] if rng.randrange(3) == 0 else p

    def expr(d):
        if d == 0 or rng.randrange(5) == 0:
            return leaf()
        return [rng.choice(OPS), expr(d - 1), expr(d - 1)]
    return {"task": "knights_knaves", "messages": [{"id": f"m{i + 1}", "speaker": p, "claim": expr(depth)}
                                                   for i, p in enumerate(people)]}


def generate_one(seed, size, cls, reserved):
    rng = Random(int(digest(seed), 16))
    for attempt in range(50_000):
        packet = draw(rng, size)
        if r1puzzles.binary_ops(packet) < LEVELS[size][1] or not r1puzzles._connected(packet):
            continue
        count, found = r1puzzles.solve(packet)
        if r1puzzles.label(count) != STATUS[cls]:
            continue
        marks = s5logic.fingerprints(packet)
        if reserved & marks:
            continue
        reserved.update(marks)
        return packet, count, found, attempt
    raise ValueError(f"generator exhausted for {size} {cls}")


def run1_reserved():
    """Fingerprints of every Run 1 puzzle, including the three live-check extras (regenerated from their seeds)."""
    reserved = set()
    for rows in r1puzzles.bank()["sets"].values():
        for p in rows:
            reserved |= s5logic.fingerprints(p["packet"])
    scratch = set(reserved)
    for size, cls in ((6, "U"), (20, "M"), (4, "I")):
        packet, _, _, _ = r1puzzles.generate_one(digest(["live-check", size, cls]), size, cls, scratch)
        reserved |= s5logic.fingerprints(packet)
    return reserved


def generate(cross_check=True):
    reserved = run1_reserved()
    out = {"master_seed": MASTER_SEED, "levels": {str(k): list(v) for k, v in LEVELS.items()}, "blocks": [], "live": []}
    specs = [("block", b, i, size, cls) for b in range(BLOCKS) for i, (size, cls) in enumerate(block_plan(b))]
    specs += [("live", 0, 0, 10, "U")]
    for kind, b, i, size, cls in specs:
        seed = digest([MASTER_SEED, kind, b, i, size, cls])
        packet, count, found, attempt = generate_one(seed, size, cls, reserved)
        if cross_check:
            require(r1puzzles.independent_count(packet) == count, f"independent solver disagrees on {kind} {b} {i}")
        pid = f"k{b + 1}-{i + 1:02d}-" + digest(packet)[:8] if kind == "block" else "kk-live-" + digest(packet)[:8]
        row = {"id": pid, "set": "kk" if kind == "block" else "live", "block": b, "index": i, "speakers": size,
               "class": STATUS[cls], "solution_count": count, "example_solutions": [list(s) for s in found[:2]],
               "seed": seed, "draw": attempt, "depth": LEVELS[size][0], "binary_ops": r1puzzles.binary_ops(packet),
               "verified": "solve+stage5-witnesses" if cross_check else "solve", "packet": packet}
        if kind == "block":
            if len(out["blocks"]) <= b:
                out["blocks"].append([])
            out["blocks"][b].append(row)
        else:
            out["live"].append(row)
    for b, rows in enumerate(out["blocks"]):
        Random(f"{MASTER_SEED}/order/{b}").shuffle(rows)
    return out


def bank():
    return load(PATH)


def write():
    data = generate()
    save(PATH, data)
    return data


def verify(independent=False):
    data = bank()
    seen, n = run1_reserved(), 0
    for p in [p for rows in data["blocks"] for p in rows] + data["live"]:
        count, _ = r1puzzles.solve(p["packet"])
        require(count == p["solution_count"] and r1puzzles.label(count) == p["class"], f"label mismatch {p['id']}")
        if independent:
            require(r1puzzles.independent_count(p["packet"]) == count, f"independent mismatch {p['id']}")
        marks = s5logic.fingerprints(p["packet"])
        require(not seen & marks, f"repeated structure (Run 1 or Run 2) {p['id']}")
        seen |= marks
        n += 1
    return n
