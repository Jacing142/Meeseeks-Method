"""Cost model, protected reserves, reduction priority and minimum detectable effects.

All dollar figures use the conservative tariff (all input at the highest input rate) that the ledger counts
against the cap, plus an "estimate" at the ordinary input rate. Token parameters start from Run 1 measurements
(knights and knaves) and planning assumptions (routing); `calibrate_from_live` replaces them with live-check
measurements before checkpoint 2.
"""
import csv
import math
from random import Random
from statistics import NormalDist, mean, pstdev
from .common import ROOT, RUN1, load, save

PATH = ROOT / "config" / "schedule.json"
RATES = {"input_max": 0.125, "input": 0.10, "output": 0.50}       # USD per million (verified 2026-12-02)
SAFETY = 1.25
BUCKETS = {"live": 0.25, "partA": 0.55, "confirm": 0.23, "kk": 0.55, "learning": 1.00, "final": 1.10}
PRIORITY = ["final_core", "partA_core", "learning_rep1", "learning_rep2", "confirm", "kk_core", "kk_extra",
            "partA_extra", "final_extra"]

# tokens per call: (input mean, input p95, output mean, output p95)
CALLS = {
    "kk_answer_6": (2200, 2600, 560, 1900), "kk_answer_8": (2300, 2700, 1680, 3900),
    "kk_answer_10": (2400, 2800, 2530, 8000), "kk_answer_12": (2450, 2900, 3380, 12100),
    "kk_answer_14": (2500, 3000, 3700, 13500), "kk_answer_16": (2550, 3100, 4020, 14300),
    "kk_contribution": (2900, 3600, 250, 600),
    "route_decision": (4000, 7000, 2500, 7000), "route_contribution": (5500, 9000, 300, 800),
    "plan": (2300, 2800, 2200, 6000), "judge": (700, 1200, 150, 400), "quality": (1500, 2500, 250, 600),
    "optimiser_r1": (2400, 2800, 2500, 6000), "optimiser_r2": (12000, 16000, 3000, 8000),
    "p_decision": (23000, 45000, 2500, 7000), "p_reflection": (25000, 47000, 600, 2000),
    "p_fork_decision": (40000, 62000, 2500, 7000), "p_fork_reflection": (42000, 64000, 600, 2000),
}
# expected calls per unit of work
RATES_OF_USE = {"kk_retry": 0.3, "route_decisions_goal": 2.1, "route_decisions_learning": 2.8, "p_decisions": 3.1,
                "p_reflection": 1.6, "quality_share": 0.6, "pool_judges_per_arm_group": 2.0, "candidate_rate": 0.7,
                "confirm_rate": 0.4}
KK_SIZES = {6: 1, 8: 2, 10: 2, 12: 3, 14: 2, 16: 2}


def call_cost(kind, p95=False, conservative=True, calls=CALLS):
    i_mean, i_p95, o_mean, o_p95 = calls[kind]
    rate = RATES["input_max"] if conservative else RATES["input"]
    return ((i_p95 if p95 else i_mean) * rate + (o_p95 if p95 else o_mean) * RATES["output"]) / 1e6


SIZES = {"partA_core_blocks": 3, "partA_extra_blocks": 1, "kk_core_blocks": 3, "kk_extra_blocks": 2, "stream_groups": 4,
         "heldout_core": 16, "heldout_extra": 8}


def p_calls(calls, tasks, base=2100, per_task=1500):
    """P's input grows with its history: about `per_task` tokens per earlier task (measured in the live check).
    Stream calls see half the stream on average (p95: almost all of it); final forks see all of it."""
    out = dict(calls)
    for kind, n_hist, n_p95 in (("p_decision", (tasks - 1) / 2, tasks - 1), ("p_reflection", (tasks - 1) / 2, tasks - 1),
                                ("p_fork_decision", tasks, tasks + 1), ("p_fork_reflection", tasks, tasks + 1)):
        _, _, o, op = calls[kind]
        out[kind] = (round(base + per_task * n_hist), round(base + per_task * n_p95), o, op)
    return out


def units(calls=CALLS, use=RATES_OF_USE, sizes=SIZES):
    """Expected call counts per unit of work, as {unit: {call kind: count}}."""
    u = use
    kk_block = {}
    for size, n in KK_SIZES.items():
        kk_block[f"kk_answer_{size}"] = 3 * n * (1 + u["kk_retry"])
    kk_block["kk_contribution"] = 36
    kk_block["quality"] = 36 * u["quality_share"]
    partA_block = {"route_decision": 36 * u["route_decisions_goal"], "route_contribution": 36,
                   "quality": 36 * u["quality_share"]}
    confirm = {k: v * 1.5 for k, v in partA_block.items()}
    group = {"route_decision": 12 * u["route_decisions_learning"], "route_contribution": 12,
             "quality": 12 * u["quality_share"], "p_decision": 4 * u["p_decisions"], "p_reflection": 4 * u["p_reflection"],
             "judge": 3 * u["pool_judges_per_arm_group"],
             "plan": 3 * u["candidate_rate"] * 12 * (1 + u["confirm_rate"])}
    rep = {k: sizes["stream_groups"] * v for k, v in group.items()}
    rep["optimiser_r1"], rep["optimiser_r2"] = 1, 1
    final_core = {"plan": 8 * sizes["heldout_core"], "route_decision": 2 * 8 * u["route_decisions_learning"],
                  "route_contribution": 16, "p_fork_decision": 8 * u["p_decisions"], "p_fork_reflection": 8 * u["p_reflection"]}
    final_extra = {"plan": 8 * sizes["heldout_extra"]}
    live = {"plan": 120, "route_decision": 6 * u["route_decisions_learning"] + 8, "route_contribution": 8,
            "kk_answer_10": 3, "kk_contribution": 3, "judge": 2, "optimiser_r1": 1, "p_decision": 3, "p_reflection": 2}
    return {"kk_block": kk_block, "partA_block": partA_block, "confirm_block": confirm, "learning_rep": rep,
            "final_rep_core": final_core, "final_rep_extra": final_extra, "live_and_calibration": live}


def _lognormal(m, q):
    """Lognormal (mu, sigma) with mean m and 95th percentile q (sigma capped at 1.645 for very heavy tails)."""
    if q <= m:
        return math.log(m), 0.0
    gap = math.log(q) - math.log(m)
    disc = 1.645 ** 2 - 2 * gap
    sigma = 1.645 - math.sqrt(disc) if disc > 0 else 1.645
    return math.log(m) - sigma ** 2 / 2, sigma


def _poisson(rng, lam):
    if lam <= 0:
        return 0
    if lam > 50:
        return max(0, round(rng.gauss(lam, math.sqrt(lam))))
    k, p, limit = 0, 1.0, math.exp(-lam)
    while True:
        p *= rng.random()
        if p <= limit:
            return k
        k += 1


def total_p95(mix, calls=CALLS, sims=2000, seed=3, max_output=16_000):
    """95th percentile of a unit's total conservative cost: call counts ~ Poisson(expected), output tokens per
    call ~ lognormal fitted to (mean, p95) and capped at the output allowance, input at its mean."""
    rng = Random(seed)
    params = {k: _lognormal(calls[k][2], calls[k][3]) for k in mix}
    totals = []
    for _ in range(sims):
        t = 0.0
        for k, n in mix.items():
            mu, sigma = params[k]
            for _ in range(_poisson(rng, n)):
                out = min(max_output, math.exp(rng.gauss(mu, sigma)))
                t += (calls[k][0] * RATES["input_max"] + out * RATES["output"]) / 1e6
        totals.append(t)
    totals.sort()
    return totals[int(0.95 * sims) - 1]


def unit_costs(calls=CALLS, use=RATES_OF_USE, sizes=SIZES):
    out = {}
    for name, mix in units(calls, use, sizes).items():
        out[name] = {"expected": round(sum(n * call_cost(k, calls=calls) for k, n in mix.items()), 4),
                     "estimate_billed": round(sum(n * call_cost(k, conservative=False, calls=calls) for k, n in mix.items()), 4),
                     "reserve_p95x1.25": round(SAFETY * total_p95(mix, calls), 4),
                     "per_call_p95_sum_x1.25": round(SAFETY * sum(n * call_cost(k, p95=True, calls=calls) for k, n in mix.items()), 4),
                     "calls": round(sum(mix.values()), 1)}
    return out


def items(costs, sizes=SIZES):
    """Priority items: bucket, number of units, expected and reserved cost."""
    spec = {"final_core": ("final", "final_rep_core", 2), "partA_core": ("partA", "partA_block", sizes["partA_core_blocks"]),
            "learning_rep1": ("learning", "learning_rep", 1), "learning_rep2": ("learning", "learning_rep", 1),
            "confirm": ("confirm", "confirm_block", 1), "kk_core": ("kk", "kk_block", sizes["kk_core_blocks"]),
            "kk_extra": ("kk", "kk_block", sizes["kk_extra_blocks"]),
            "partA_extra": ("partA", "partA_block", sizes["partA_extra_blocks"]),
            "final_extra": ("final", "final_rep_extra", 2)}
    out = {}
    for name in PRIORITY:
        bucket, unit, n = spec[name]
        out[name] = {"bucket": bucket, "unit": unit, "units": n, "unit_reserve": costs[unit]["reserve_p95x1.25"],
                     "expected": round(n * costs[unit]["expected"], 4),
                     "reserve": round(n * costs[unit]["reserve_p95x1.25"], 4)}
    return out


# ---------------------------------------------------------------- minimum detectable effects

def _mcnemar_p(b, c):
    """Exact two-sided McNemar p-value for discordant counts b and c."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def shifted(p, mean_p, delta):
    """Task-level probability after a mean shift of exactly `delta`: gains are spread in proportion to each task's
    headroom (losses in proportion to its pass probability), so no task leaves [0, 1] and the mean moves by delta."""
    if delta >= 0:
        return p + delta * (1 - p) / max(1e-9, 1 - mean_p)
    return p + delta * p / max(1e-9, mean_p)


def power_paired_binary(n, p_base, delta, alpha, sims=2000, concentration=2.0, seed=11):
    """Simulated power of the exact McNemar test with task-level heterogeneity (latent Beta difficulty)."""
    rng = Random(seed)
    hits = 0
    for _ in range(sims):
        b = c = 0
        for _ in range(n):
            mean_p = min(max(p_base, 1e-3), 1 - 1e-3)
            p = rng.betavariate(mean_p * concentration, (1 - mean_p) * concentration)
            x, y = rng.random() < p, rng.random() < shifted(p, mean_p, delta)
            b += x and not y
            c += y and not x
        hits += _mcnemar_p(b, c) < alpha and c > b
    return hits / sims


def mde_binary(n, p_base, alpha, target=0.8):
    for d in [x / 100 for x in range(5, 81, 5)]:
        if p_base + d > 1:
            break
        if power_paired_binary(n, p_base, d, alpha) >= target:
            return d
    return None


def mde_ratio(n, sigma, alpha, target=0.8):
    z = NormalDist().inv_cdf(1 - alpha / 2) + NormalDist().inv_cdf(target)
    return 1 - math.exp(-z * sigma / math.sqrt(n))


def run1_log_ratio_sigma():
    """SD of log(M output tokens / O output tokens) per matched Run 1 stream puzzle."""
    rows = list(csv.DictReader(open(RUN1 / "live" / "attempts.csv", encoding="utf-8")))
    tot = {}
    for r in rows:
        if r["set"] == "stream" and r["arm"] in ("M", "O"):
            tot.setdefault(r["puzzle"], {}).setdefault(r["arm"], 0)
            tot[r["puzzle"]][r["arm"]] += int(r["output_tokens"])
    logs = [math.log(v["M"] / v["O"]) for v in tot.values() if v.get("M") and v.get("O")]
    return round(pstdev(logs), 3), len(logs)


def mdes(sizes):
    a6 = 0.05 / 6
    sigma_kk, n_run1 = run1_log_ratio_sigma()
    return {
        "note": ("Simulated exact McNemar power 0.8 with task heterogeneity; alpha 0.05/6 for the primary family "
                 "(Bonferroni bound on Holm's first step), 0.05/6 for the K&K family, 0.05 for learning. Efficiency "
                 "uses a paired log-ratio normal approximation."),
        "partA_completion_pp": mde_binary(sizes["partA_solvable"], 0.75, a6),
        "partA_problem_behaviour_pp": mde_binary(sizes["partA_impossible"], 0.05, a6),
        "partA_efficiency_reduction": round(mde_ratio(sizes["partA_verified_pairs"], 0.6, a6), 3),
        "kk_accuracy_pp": mde_binary(sizes["kk"], 0.75, a6),
        "kk_efficiency_reduction": round(mde_ratio(sizes["kk"], sigma_kk, a6), 3),
        "kk_log_ratio_sigma_from_run1": [sigma_kk, n_run1],
        "learning_vs_start_pp_per_rep": mde_binary(sizes["heldout_per_rep"], 0.35, 0.05),
        "learning_vs_start_pp_pooled": mde_binary(2 * sizes["heldout_per_rep"], 0.35, 0.05),
    }


RUN1_CARRY_USD = 1.3185      # Run 1's conservative total, booked as the ledger's carry-forward


def build(calls=CALLS, use=RATES_OF_USE, route_max_output=16_000, rule="6+confirm", status="proposed", note="",
          sizes=None, buckets=None, ceiling_usd=5.0):
    sizes = {**SIZES, **(sizes or {})}
    costs = unit_costs(calls, use, sizes)
    its = items(costs, sizes)
    mde_sizes = {"partA_solvable": 6 * sizes["partA_core_blocks"], "partA_impossible": 6 * sizes["partA_core_blocks"],
                 "partA_verified_pairs": round(4.7 * sizes["partA_core_blocks"]), "kk": 12 * sizes["kk_core_blocks"],
                 "heldout_per_rep": sizes["heldout_core"]}
    return {"status": status, "note": note, "ceiling_usd": ceiling_usd, "route_max_output": route_max_output, "rule": rule,
            "buckets": dict(buckets or BUCKETS), "sizes": sizes,
            "priority": PRIORITY, "items": its, "unit_costs": costs, "calls": {k: list(v) for k, v in calls.items()},
            "use": use, "rates": RATES, "safety_factor": SAFETY,
            "totals": {"expected_all_items": round(sum(i["expected"] for i in its.values()) + costs["live_and_calibration"]["expected"], 3),
                       "reserve_all_items": round(sum(i["reserve"] for i in its.values()) + costs["live_and_calibration"]["reserve_p95x1.25"], 3),
                       "available": round(ceiling_usd - RUN1_CARRY_USD, 4)},
            "sizes_for_mde": mde_sizes}


def load_schedule():
    return load(PATH) if PATH.exists() else build()


def write(schedule):
    save(PATH, schedule)
    return schedule


def calibrate_from_live(observed):
    """observed: {call kind: [(input tokens, output tokens), ...]} from the live check and calibration.
    Replaces mean and p95 for every kind with at least 3 observations; others keep their planning values."""
    calls = dict(CALLS)
    for kind, pairs in observed.items():
        if kind in calls and len(pairs) >= 3:
            ins, outs = sorted(p[0] for p in pairs), sorted(p[1] for p in pairs)
            q = lambda xs: xs[min(len(xs) - 1, math.ceil(0.95 * len(xs)) - 1)]
            calls[kind] = (round(mean(ins)), q(ins), round(mean(outs)), q(outs))
    return calls


ROUTING_KINDS = ("route_decision", "route_contribution", "plan", "p_decision", "p_reflection")


def from_measurements(observed, sizes, buckets, rule, note="", ceiling_usd=5.0):
    """Checkpoint-2 schedule from live-check and calibration usage.

    - Kinds with at least 3 observations replace the planning values (mean and p95).
    - Routing output allowance: max(6,000, 3 x the largest routing output observed), capped at 16,000.
    - P: decision outputs use the temporary agents' routing-decision measurements (larger sample, more conservative);
      inputs are modelled from history growth (about 1,500 tokens per earlier task, measured).
    - Knights and knaves: Run 1's per-size outputs are scaled by the ratio of the live-check mean at 10 speakers to
      the planning value (pessimistic; few observations).
    """
    calls = calibrate_from_live({k: v for k, v in observed.items() if not k.startswith(("p_", "kk_answer"))})
    largest = max(o for k in ROUTING_KINDS for _, o in observed.get(k, [(0, 0)]))
    route_max = min(16_000, max(6_000, 3 * largest))
    kk_obs = [o for _, o in observed.get("kk_answer_10", [])]
    ratio = max(1.0, mean(kk_obs) / CALLS["kk_answer_10"][2]) if len(kk_obs) >= 3 else 1.0
    for k in list(calls):
        if k.startswith("kk_answer_"):
            i, ip, o, op = calls[k]
            calls[k] = (i, ip, round(o * ratio), min(16_000, round(op * ratio)))
    d = calls["route_decision"]
    refl = sorted(o for _, o in observed.get("p_reflection", []))
    r_mean, r_p95 = (round(mean(refl)), refl[min(len(refl) - 1, math.ceil(0.95 * len(refl)) - 1)]) if len(refl) >= 3 \
        else CALLS["p_reflection"][2:]
    for k in ("p_decision", "p_fork_decision"):
        calls[k] = (0, 0, d[2], d[3])
    for k in ("p_reflection", "p_fork_reflection"):
        calls[k] = (0, 0, r_mean, r_p95)
    calls = p_calls(calls, 4 * {**SIZES, **sizes}["stream_groups"])
    out = build(calls=calls, route_max_output=route_max, rule=rule, status="proposed", note=note, sizes=sizes,
                buckets=buckets, ceiling_usd=ceiling_usd)
    out["derivation"] = {"largest_routing_output": largest, "kk_scale": round(ratio, 3),
                         "observations": {k: len(v) for k, v in observed.items()}}
    return out
