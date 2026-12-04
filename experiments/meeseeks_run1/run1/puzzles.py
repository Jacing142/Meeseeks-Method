"""Knights-and-knaves puzzles for 3 to 20 speakers.

Labels come from `solve` (Stage 5's parallel truth-table method, extended to 24 speakers)
and are cross-checked at generation by Stage 5's independent scalar `witnesses`.
"""
from random import Random
from .common import ROOT, digest, load, require, s5logic, save

NAMES = ("Ada", "Bea", "Cal", "Dee", "Eli", "Fay", "Gil", "Hal", "Ivy", "Jon",
         "Kit", "Lou", "Max", "Ned", "Oli", "Pam", "Quin", "Rex", "Sal", "Tess")
OPS = ("and", "or", "iff", "implies", "xor")
STATUS = {"U": "UNIQUE", "M": "MULTIPLE", "I": "IMPOSSIBLE"}
# speakers -> (claim depth, minimum binary operators in the whole puzzle)
LEVELS = {3: (2, 3), 4: (2, 5), 6: (2, 8), 8: (3, 14), 12: (3, 22), 16: (3, 30), 20: (3, 38)}
MASTER_SEED = "meeseeks-run1-2026-12-02"
PATH = ROOT / "data" / "puzzles.json"
MAX_SPEAKERS = 24


def speakers(packet):
    return [m["speaker"] for m in packet["messages"]]


def validate(packet):
    people = speakers(packet)
    require(2 <= len(people) <= MAX_SPEAKERS and len(set(people)) == len(people), "invalid speakers")

    def check(e):
        if type(e) is bool or (isinstance(e, str) and e in people):
            return
        require(type(e) is list and e and isinstance(e[0], str), "invalid claim")
        require((e[0] == "not" and len(e) == 2) or (e[0] in OPS and len(e) == 3), "invalid operator or arity")
        for child in e[1:]:
            check(child)
    for m in packet["messages"]:
        check(m["claim"])


def _column(index, worlds):
    """Bit w is set when person `index` is a knight in world w. Built by doubling, not a 2^n loop."""
    block = 1 << index
    pattern, period = ((1 << block) - 1) << block, 2 * block
    while period < worlds:
        pattern |= pattern << period
        period *= 2
    return pattern


def solve(packet, limit=4):
    """Return (number of consistent assignments, up to `limit` of them as sorted knight tuples)."""
    validate(packet)
    people = sorted(speakers(packet))
    worlds = 1 << len(people)
    full = (1 << worlds) - 1
    columns = {p: _column(i, worlds) for i, p in enumerate(people)}

    def column(e):
        if type(e) is bool:
            return full if e else 0
        if isinstance(e, str):
            return columns[e]
        a = column(e[1])
        if e[0] == "not":
            return full ^ a
        b = column(e[2])
        return {"and": a & b, "or": a | b, "iff": full ^ a ^ b, "implies": (full ^ a) | b, "xor": a ^ b}[e[0]]
    mask = full
    for m in packet["messages"]:
        mask &= full ^ columns[m["speaker"]] ^ column(m["claim"])
    count = mask.bit_count()
    found = []
    while mask and len(found) < limit:
        low = mask & -mask
        w = low.bit_length() - 1
        found.append(tuple(p for i, p in enumerate(people) if w >> i & 1))
        mask ^= low
    return count, found


def satisfies(packet, knights):
    knights = set(knights)
    return all((m["speaker"] in knights) == s5logic.eval_claim(m["claim"], knights) for m in packet["messages"])


def label(count):
    return "UNIQUE" if count == 1 else "MULTIPLE" if count > 1 else "IMPOSSIBLE"


def _connected(packet):
    people = set(speakers(packet))
    graph = {p: set() for p in people}

    def mentions(e):
        if isinstance(e, list):
            for child in e[1:]:
                yield from mentions(child)
        elif isinstance(e, str):
            yield e
    for m in packet["messages"]:
        for p in mentions(m["claim"]):
            graph[p].add(m["speaker"])
            graph[m["speaker"]].add(p)
    seen, todo = set(), [min(people)]
    while todo:
        p = todo.pop()
        if p not in seen:
            seen.add(p)
            todo.extend(graph[p] - seen)
    return seen == people


def draw(rng, size):
    depth, _ = LEVELS[size]
    people = rng.sample(NAMES, size)

    def leaf():
        p = rng.choice(people)
        return ["not", p] if rng.randrange(3) == 0 else p

    def expr(d):
        if d == 0 or rng.randrange(5) == 0:
            return leaf()
        return [rng.choice(OPS), expr(d - 1), expr(d - 1)]
    msgs = [{"id": f"m{i + 1}", "speaker": p, "claim": expr(depth)} for i, p in enumerate(people)]
    if size == 3:  # small puzzles open with one plain constant claim
        msgs[0]["claim"] = bool(rng.randrange(2))
    return {"task": "knights_knaves", "messages": msgs}


def binary_ops(packet):
    return sum(op != "not" for m in packet["messages"] for op in s5logic.operators(m["claim"]))


def generate_one(seed, size, cls, reserved):
    rng = Random(int(digest(seed), 16))
    for attempt in range(20000):
        packet = draw(rng, size)
        if binary_ops(packet) < LEVELS[size][1] or not _connected(packet):
            continue
        count, found = solve(packet)
        if label(count) != STATUS[cls]:
            continue
        marks = s5logic.fingerprints(packet)
        if reserved & marks:
            continue
        reserved.update(marks)
        return packet, count, found, attempt
    raise ValueError(f"generator exhausted for {size} {cls}")


def plan():
    """Fixed (set, level, class) list. Stream: 7 per level (U3 M2 I2), last level drops one I -> 48."""
    levels = sorted(LEVELS)
    stream = [(lv, c) for lv in levels for c in "UMUIUMI"][:-1]
    Random(MASTER_SEED).shuffle(stream)
    check = list(zip(levels + [8], "UMIUMIUU"))
    final = [(lv, c) for i, lv in enumerate(levels) for c in ("U", "M" if i % 2 == 0 else "I")]
    return {"stream": stream, "check": check, "final": final}


def independent_count(packet):
    """Stage 5 scalar brute force: an implementation independent of `solve`."""
    return sum(1 for _ in s5logic.witnesses(packet))


def generate(cross_check=True):
    reserved, out = set(), {"master_seed": MASTER_SEED, "levels": {str(k): list(v) for k, v in LEVELS.items()}, "sets": {}}
    for name, specs in plan().items():
        rows = []
        for index, (size, cls) in enumerate(specs):
            seed = digest([MASTER_SEED, name, index, size, cls])
            packet, count, found, attempt = generate_one(seed, size, cls, reserved)
            if cross_check:
                require(independent_count(packet) == count, f"independent solver disagrees on {name} {index}")
            pid = f"{name[0]}{index + 1:02d}-" + digest(packet)[:8]
            rows.append({"id": pid, "set": name, "index": index, "speakers": size, "class": STATUS[cls],
                         "solution_count": count, "example_solutions": [list(s) for s in found[:2]],
                         "seed": seed, "draw": attempt, "depth": LEVELS[size][0], "binary_ops": binary_ops(packet),
                         "verified": "solve+stage5-witnesses" if cross_check else "solve", "packet": packet})
        out["sets"][name] = rows
    return out


def bank():
    return load(PATH)


def by_set(name):
    return bank()["sets"][name]


def all_puzzles():
    return {p["id"]: p for rows in bank()["sets"].values() for p in rows}


def verify_bank(data=None, independent=False):
    """Re-derive every label. Returns the number of puzzles checked."""
    data = data or bank()
    seen, n = set(), 0
    for rows in data["sets"].values():
        for p in rows:
            count, _ = solve(p["packet"])
            require(count == p["solution_count"] and label(count) == p["class"], f"label mismatch {p['id']}")
            require(p["class"] != "IMPOSSIBLE" or count == 0, "solvable puzzle labelled impossible")
            if independent:
                require(independent_count(p["packet"]) == count, f"independent mismatch {p['id']}")
            marks = s5logic.fingerprints(p["packet"])
            require(not seen & marks, f"repeated puzzle structure {p['id']}")
            seen |= marks
            n += 1
    return n


def write():
    data = generate(cross_check=True)
    save(PATH, data)
    return data
