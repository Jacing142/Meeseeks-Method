"""Fictional gate tables. A table maps gate code -> {state: new state or None (refused)} over states A, B, C.

Tables are generated from a seed, so each replication gets an independent mapping. Nothing here is ever shown to
a model directly; guides describe tables in words (correctly or, for the flawed guide, with planted errors).
"""
from random import Random
from ..common import STATES, digest

GATE_NAMES = ("Kesh", "Vorn", "Tilm", "Brax", "Quel", "Dovr", "Zarn", "Plim", "Mekk", "Yorl", "Fenx", "Gluv",
              "Hask", "Jurn", "Wexl", "Ospr", "Rinth", "Sulk", "Thrae", "Ulm", "Nisk", "Corb", "Ebb", "Lorv")
STATION_NAMES = ("Arvel", "Bosket", "Corrin", "Dunmeer", "Elsket", "Fennic", "Garrow", "Hollin", "Istrel", "Jaskil",
                 "Korvel", "Lummet", "Morrish", "Nebbin", "Orskel", "Pellin", "Quissom", "Rendle", "Saffrel", "Tormin",
                 "Ulvane", "Varrow", "Wendril", "Yassel", "Zorrin", "Abbet", "Brune", "Cassel", "Dorrin", "Effel")


def _cycle(order):
    return {order[0]: order[1], order[1]: order[2], order[2]: order[0]}


def patterns():
    """Every candidate gate behaviour, as (kind, mapping). Order is fixed for reproducibility."""
    out = []
    for order in (("A", "B", "C"), ("A", "C", "B")):
        out.append(("cycle", _cycle(order)))
    for fixed in STATES:
        a, b = [s for s in STATES if s != fixed]
        out.append(("swap", {a: b, b: a, fixed: fixed}))
    for target in STATES:
        out.append(("set", {s: target for s in STATES}))
    for order in (("A", "B", "C"), ("B", "C", "A"), ("C", "A", "B"), ("A", "C", "B"), ("C", "B", "A"), ("B", "A", "C")):
        out.append(("partial_cycle", {order[0]: order[1], order[1]: order[2], order[2]: None}))
    for refused in STATES:
        a, b = [s for s in STATES if s != refused]
        out.append(("swap_refuse", {a: b, b: a, refused: None}))
        out.append(("pass_refuse", {a: a, b: b, refused: None}))
    for src in STATES:
        for dst in STATES:
            if src != dst:
                out.append(("single", {s: (dst if s == src else s) for s in STATES}))
    return out


def refuses(mapping):
    return any(v is None for v in mapping.values())


def make_table(seed):
    """Six gates. One partial cycle (needed for the E2 flaw), at most one more refusing gate, at least three gates
    that are permutations of the states, all mappings distinct."""
    rng = Random(int(digest(["table", seed]), 16))
    names = rng.sample(GATE_NAMES, 6)
    pats = patterns()
    partial = [p for p in pats if p[0] == "partial_cycle"]
    perms = [p for p in pats if p[0] in ("cycle", "swap")]
    other = [p for p in pats if p[0] in ("set", "single", "swap_refuse", "pass_refuse")]
    chosen = [rng.choice(partial)] + rng.sample(perms, 3)
    while len(chosen) < 6:
        cand = rng.choice(other)
        if cand[1] in [c[1] for c in chosen]:
            continue
        if refuses(cand[1]) and sum(refuses(c[1]) for c in chosen) >= 2:
            continue
        chosen.append(cand)
    rng.shuffle(chosen)
    return {"seed": seed, "gates": {n: dict(m) for n, (_, m) in zip(names, chosen)},
            "kinds": {n: k for n, (k, _) in zip(names, chosen)}}


def clause(state, result):
    if result is None:
        return f"{state} is refused"
    if result == state:
        return f"{state} stays {state}"
    return f"{state} becomes {result}"


def describe_gate(name, mapping):
    return f"Gate {name}: " + "; ".join(clause(s, mapping[s]) for s in STATES) + "."
