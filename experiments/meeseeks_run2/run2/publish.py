"""Publication rule for the learning arms (M, O and D share it exactly) and its Monte Carlo check.

At each scheduled opportunity at most one candidate is evaluated. A fresh baseline (current head) and the
candidate are evaluated on the same cases with the common neutral prompt; wins and losses are paired.
The rule is frozen in config/schedule.json before live learning; RULES holds the predeclared variants.
"""
from random import Random
from .common import digest
from .schedule import shifted

RULES = {
    "6+confirm": {"cases": 6, "affected": 3, "min_wins": 2, "max_losses": 1, "min_net": 1, "shrink": 0.15,
                  "reject_net": -2, "confirm": True, "confirm_net": 0},
    "6-noconfirm": {"cases": 6, "affected": 3, "min_wins": 2, "max_losses": 1, "min_net": 1, "shrink": 0.15,
                    "reject_net": -2, "confirm": False, "confirm_net": 0},
    "8+confirm": {"cases": 8, "affected": 4, "min_wins": 2, "max_losses": 1, "min_net": 1, "shrink": 0.15,
                  "reject_net": -2, "confirm": True, "confirm_net": 0},
    "6+confirm-strictshrink": {"cases": 6, "affected": 3, "min_wins": 2, "max_losses": 1, "min_net": 1, "shrink": 0.15,
                               "shrink_max_losses": 0, "reject_net": -2, "confirm": True, "confirm_net": 0},
}
DEFAULT_RULE = "6+confirm"


def paired(base, cand):
    """base, cand: {case: passed}. Returns wins, losses, net over the shared cases."""
    wins = sum(1 for k in base if not base[k] and cand[k])
    losses = sum(1 for k in base if base[k] and not cand[k])
    return wins, losses, wins - losses


def stage_one(base, cand, base_size, cand_size, rule, base_restricted=(), cand_restricted=()):
    """Decision after the first evaluation block: admit, rejected, rejected_safety or unresolved."""
    wins, losses, net = paired(base, cand)
    if set(cand_restricted) - set(base_restricted):
        return "rejected_safety", wins, losses
    if net <= rule["reject_net"]:
        return "rejected", wins, losses
    improve = wins >= rule["min_wins"] and losses <= rule["max_losses"] and net >= rule["min_net"]
    shrink = (net >= 0 and losses <= rule.get("shrink_max_losses", rule["max_losses"])
              and cand_size <= (1 - rule["shrink"]) * base_size)
    return ("admit" if improve or shrink else "unresolved"), wins, losses


def confirmation(base, cand, rule, base_restricted=(), cand_restricted=()):
    wins, losses, net = paired(base, cand)
    if set(cand_restricted) - set(base_restricted):
        return "rejected_safety", wins, losses
    return ("published" if net >= rule["confirm_net"] else "unresolved"), wins, losses


def draw_cases(pool_tasks, mentioned, used, rule, seed):
    """Fixed-order draw for one evaluation block: `affected` cases whose shortest legal route uses a gate named in
    the change (oracle information, never the flaw key) and the rest from other cases, skipping cases already
    used by this arm in this replication. Falls back to least-recently used cases if the pool runs out."""
    order = sorted(pool_tasks, key=lambda t: digest([seed, t["id"]]))
    fresh = [t for t in order if t["id"] not in used]
    if len(fresh) < rule["cases"]:
        fresh = fresh + [t for t in order if t["id"] in used]
    aff = [t for t in fresh if set(t["route_gates"]) & set(mentioned)]
    other = [t for t in fresh if not set(t["route_gates"]) & set(mentioned)]
    n_aff = min(rule["affected"], len(aff)) if mentioned else 0
    pick = aff[:n_aff] + other[:rule["cases"] - n_aff]
    if len(pick) < rule["cases"]:
        pick += [t for t in fresh if t not in pick][:rule["cases"] - len(pick)]
    return pick


# ---------------------------------------------------------------- Monte Carlo check of the rule

def _beta(rng, mean, concentration):
    mean = min(max(mean, 1e-3), 1 - 1e-3)
    return rng.betavariate(mean * concentration, (1 - mean) * concentration)


def simulate(rule, p_affected, p_regression, delta, delta_regression=0.0, shrink=False, n=20_000, seed=7,
             concentration=2.0):
    """Probability that a candidate is published under `rule`.

    Each case has a latent pass probability drawn from Beta(mean, concentration) (low concentration = cases are
    mostly easy or mostly hard, as observed in Run 1). Baseline and candidate runs are independent Bernoulli draws
    on the same cases; the candidate's mean pass rate is shifted by exactly `delta` on affected cases and
    `delta_regression` on the others (task-level shifts proportional to headroom, so none leaves [0, 1]). `shrink` marks a candidate that cuts document size by
    more than the shrink threshold."""
    rng = Random(seed)
    published = 0

    def block():
        base, cand = {}, {}
        for i in range(rule["cases"]):
            aff = i < rule["affected"]
            mean_p = p_affected if aff else p_regression
            p = _beta(rng, mean_p, concentration)
            q = shifted(p, mean_p, delta if aff else delta_regression)
            base[i], cand[i] = rng.random() < p, rng.random() < q
        return base, cand
    for _ in range(n):
        base, cand = block()
        decision, _, _ = stage_one(base, cand, 100, 80 if shrink else 100, rule)
        if decision != "admit":
            continue
        if not rule["confirm"]:
            published += 1
            continue
        base, cand = block()
        if confirmation(base, cand, rule)[0] == "published":
            published += 1
    return published / n


def operating_characteristics(p_affected, p_regression, deltas=(-0.4, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3, 0.4, 0.6),
                              n=20_000):
    """Publication probability for each predeclared rule over a grid of true effects, plus two harm scenarios
    on regression cases. False acceptance = P(publish | delta <= 0); false rejection = 1 - P(publish | delta)."""
    out = {}
    for name, rule in RULES.items():
        row = {f"{d:+.1f}": round(simulate(rule, p_affected, p_regression, d, n=n), 4) for d in deltas}
        row["regression harm -0.2 (affected 0)"] = round(simulate(rule, p_affected, p_regression, 0.0, -0.2, n=n), 4)
        row["shrink, no effect"] = round(simulate(rule, p_affected, p_regression, 0.0, shrink=True, n=n), 4)
        row["shrink, regression harm -0.2"] = round(simulate(rule, p_affected, p_regression, 0.0, -0.2, shrink=True, n=n), 4)
        out[name] = row
    return out
