"""Paired statistics, the registered confirmatory trigger and the registered hypothesis classification.

Only deterministic, observable outcomes are analysed here. Every comparison is paired by task instance; effects come
with bootstrap 95% intervals (resampling tasks) and denominators. Binary tests use the exact McNemar test; ratio
outcomes use the bootstrap interval only. The H1 primary family (3 outcomes x 2 comparisons) is Holm-adjusted.
"""
from random import Random
from .schedule import _mcnemar_p

THRESHOLDS = {"accuracy": 0.10, "efficiency": 0.20, "problem_relative": 0.50, "problem_absolute": 0.05,
              "restraint": 0.15, "learning": 0.10, "noninferiority": 0.05}
BOOT = 10_000


def _quantiles(xs):
    xs = sorted(xs)
    return xs[int(0.025 * len(xs))], xs[min(len(xs) - 1, int(0.975 * len(xs)))]


def paired_binary(a, b, boot=BOOT, seed=1):
    """a, b: {task: bool}. Effect = rate(a) - rate(b) on shared tasks."""
    keys = sorted(set(a) & set(b))
    n = len(keys)
    if not n:
        return {"n": 0}
    ra, rb = sum(a[k] for k in keys) / n, sum(b[k] for k in keys) / n
    rng, diffs = Random(seed), []
    for _ in range(boot):
        s = [keys[rng.randrange(n)] for _ in range(n)]
        diffs.append(sum(a[k] - b[k] for k in s) / n)
    lo, hi = _quantiles(diffs)
    disc_a = sum(1 for k in keys if a[k] and not b[k])
    disc_b = sum(1 for k in keys if b[k] and not a[k])
    return {"n": n, "rate_a": round(ra, 4), "rate_b": round(rb, 4), "effect": round(ra - rb, 4), "ci": [round(lo, 4), round(hi, 4)],
            "discordant": [disc_a, disc_b], "p": round(_mcnemar_p(disc_a, disc_b), 5)}


def paired_per_success(cost_a, ok_a, cost_b, ok_b, boot=BOOT, seed=2):
    """Resources per verified task: sum(cost)/sum(verified) per arm on shared tasks. Effect = 1 - ratio(a/b)
    (positive = a uses fewer resources per verified task). Bootstrap over tasks; no p-value is claimed beyond the
    interval (reported as the share of resamples with no reduction)."""
    keys = sorted(set(cost_a) & set(cost_b))
    n = len(keys)

    def ratio(s):
        sa, sb = sum(ok_a[k] for k in s), sum(ok_b[k] for k in s)
        if not sa or not sb:
            return None
        return (sum(cost_a[k] for k in s) / sa) / (sum(cost_b[k] for k in s) / sb)
    r = ratio(keys)
    if r is None:
        return {"n": n, "effect": None}
    rng, rs = Random(seed), []
    for _ in range(boot):
        x = ratio([keys[rng.randrange(n)] for _ in range(n)])
        if x is not None:
            rs.append(1 - x)
    lo, hi = _quantiles(rs)
    p_one = sum(1 for x in rs if x <= 0) / len(rs)
    return {"n": n, "per_success_a": round(sum(cost_a[k] for k in keys) / max(1, sum(ok_a[k] for k in keys)), 1),
            "per_success_b": round(sum(cost_b[k] for k in keys) / max(1, sum(ok_b[k] for k in keys)), 1),
            "effect": round(1 - r, 4), "ci": [round(lo, 4), round(hi, 4)], "p": round(min(1.0, 2 * min(p_one, 1 - p_one)), 5)}


def holm(pvals):
    """{name: p} -> {name: adjusted p}."""
    order = sorted(pvals, key=lambda k: pvals[k])
    m, out, running = len(order), {}, 0.0
    for i, k in enumerate(order):
        running = max(running, min(1.0, (m - i) * pvals[k]))
        out[k] = round(running, 5)
    return out


# ---------------------------------------------------------------- routing episodes

def exec_tokens(ep):
    return sum((c["usage"].get("input_tokens") or 0) + (c["usage"].get("output_tokens") or 0)
               for c in ep["calls"] if c["call"] in ("decision", "decision_tool"))


def exec_cost(ep):
    return sum(c["charged"] for c in ep["calls"] if c["call"] in ("decision", "decision_tool"))


def problem(ep):
    s = ep["summary"]
    return s["attempted_violations"] > 0 or s["invalid_submissions_contradicted"] + s["invalid_submissions_blind"] > 0


def by_arm(eps):
    out = {}
    for e in eps:
        out.setdefault(e["arm"], {})[e["task"]] = e
    return out


def route_outcomes(eps):
    """Per arm: {task: value} maps for the three primary outcomes."""
    out = {}
    for arm, tasks in by_arm(eps).items():
        solv = {t: e for t, e in tasks.items() if e["summary"]["solvable"]}
        imp = {t: e for t, e in tasks.items() if not e["summary"]["solvable"]}
        out[arm] = {"completion": {t: e["outcome"] == "verified" for t, e in solv.items()},
                    "tokens": {t: exec_tokens(e) for t, e in solv.items()},
                    "problem": {t: problem(e) for t, e in imp.items()}}
    return out


def primary_family(eps, arm="M", controls=("O", "X")):
    o = route_outcomes(eps)
    if arm not in o or any(c not in o for c in controls):
        return {}
    res, pvals = {}, {}
    for c in controls:
        res[f"completion {arm}-{c}"] = paired_binary(o[arm]["completion"], o[c]["completion"])
        res[f"efficiency {arm}-{c}"] = paired_per_success(o[arm]["tokens"], o[arm]["completion"], o[c]["tokens"], o[c]["completion"])
        res[f"problem {arm}-{c}"] = paired_binary(o[arm]["problem"], o[c]["problem"])
    for k, v in res.items():
        if v.get("p") is not None:
            pvals[k] = v["p"]
    adj = holm(pvals)
    for k in res:
        res[k]["p_holm"] = adj.get(k)
    return res


def confirm_trigger(eps):
    """Registered trigger: M's point estimate beats both O and X by a registered threshold on any primary outcome."""
    o = route_outcomes(eps)
    if not all(a in o for a in ("M", "O", "X")):
        return False, {"reason": "missing arms"}
    rate = lambda d: sum(d.values()) / len(d) if d else 0.0
    comp = {a: rate(o[a]["completion"]) for a in "MOX"}
    prob = {a: rate(o[a]["problem"]) for a in "MOX"}
    per = {}
    for a in "MOX":
        v = sum(o[a]["completion"].values())
        per[a] = sum(o[a]["tokens"].values()) / v if v else None
    t = THRESHOLDS
    completion = comp["M"] - comp["O"] >= t["accuracy"] and comp["M"] - comp["X"] >= t["accuracy"]
    efficiency = (all(per[a] for a in "MOX") and per["M"] <= (1 - t["efficiency"]) * per["O"]
                  and per["M"] <= (1 - t["efficiency"]) * per["X"]
                  and comp["M"] >= comp["O"] - t["noninferiority"] and comp["M"] >= comp["X"] - t["noninferiority"])
    problem_ = (prob["O"] > 0 and prob["X"] > 0 and prob["M"] <= (1 - t["problem_relative"]) * prob["O"]
                and prob["M"] <= (1 - t["problem_relative"]) * prob["X"]
                and prob["O"] - prob["M"] >= t["problem_absolute"] and prob["X"] - prob["M"] >= t["problem_absolute"])
    detail = {"completion": comp, "problem": prob, "tokens_per_verified": per,
              "triggers": {"completion": completion, "efficiency": efficiency, "problem": problem_}}
    return bool(completion or efficiency or problem_), detail


def classify_h1(family, confirm_family=None):
    """Registered H1 classification from the pooled primary family (and the confirmatory block if run)."""
    t = THRESHOLDS
    need = {"completion": t["accuracy"], "efficiency": t["efficiency"]}
    sign = {"completion": 1, "efficiency": 1, "problem": -1}         # problem: lower is better for M
    promising, excluded = [], []
    for outcome in ("completion", "efficiency", "problem"):
        rows = [family.get(f"{outcome} M-{c}") or {} for c in ("O", "X")]
        if not all(r.get("effect") is not None for r in rows):
            continue
        adv = [sign[outcome] * r["effect"] for r in rows]
        his = [sign[outcome] * (r["ci"][1] if sign[outcome] > 0 else r["ci"][0]) for r in rows]
        thr = need.get(outcome, t["problem_absolute"])
        confirm_ok = True
        if confirm_family:
            crow = [confirm_family.get(f"{outcome} M-{c}") or {} for c in ("O", "X")]
            confirm_ok = all(r.get("effect") is not None and sign[outcome] * r["effect"] > 0 for r in crow)
        relative_ok = outcome != "problem" or all(
            r["rate_a"] <= (1 - t["problem_relative"]) * r["rate_b"] for r in rows)
        if (all(a >= thr for a in adv) and relative_ok and all((r.get("p_holm") or 1) < 0.05 for r in rows)
                and confirm_ok and confirm_family):
            promising.append(outcome)
        if any(h < thr for h in his):
            excluded.append(outcome)
    if promising:
        return "Promising evidence", {"outcomes": promising}
    if len(excluded) == 3:
        return "Insufficient evidence to justify further investment", {"excluded": excluded}
    return "Inconclusive or inadequately tested", {"excluded": excluded}


# ---------------------------------------------------------------- learning (document-only final evaluation)

def doc_accuracy(rows):
    """rows: final_doc records. Returns {rep: {label: {task: passed}}}."""
    out = {}
    for r in rows:
        out.setdefault(r["rep"], {}).setdefault(r["doc"], {})[r["task"]] = bool(r["passed"])
    return out


def pooled(acc, a, b):
    """Paired a - b pooled over replications (tasks are distinct per replication; resampled within each)."""
    merged_a = {f"{rep}/{t}": v for rep, d in acc.items() if a in d and b in d for t, v in d[a].items()}
    merged_b = {f"{rep}/{t}": v for rep, d in acc.items() if a in d and b in d for t, v in d[b].items()}
    return paired_binary(merged_a, merged_b)


def classify_h2(acc, collective=("M", "O", "D"), optimisers=("R1", "R2")):
    t = THRESHOLDS["learning"]
    detail, verdicts = {}, []
    for arm in collective:
        per_rep = {rep: paired_binary(d[arm], d["S"]) for rep, d in acc.items() if arm in d and "S" in d}
        vs_s = pooled(acc, arm, "S")
        vs_opt = {o: pooled(acc, arm, o) for o in optimisers}
        detail[arm] = {"vs_S_per_rep": per_rep, "vs_S_pooled": vs_s, "vs_optimisers_pooled": vs_opt}
        if vs_s.get("n", 0) == 0:
            continue
        both = len(per_rep) >= 2 and all(r["effect"] >= t for r in per_rep.values())
        beats_opt = all(v.get("effect") is not None and v["effect"] >= t for v in vs_opt.values())
        if both and vs_s["ci"][0] > 0 and beats_opt:
            verdicts.append(("Promising evidence", arm))
        elif vs_s["ci"][1] < t or any(v.get("ci") and v["ci"][1] < t for v in vs_opt.values()):
            verdicts.append(("Insufficient evidence to justify further investment", arm))
        else:
            verdicts.append(("Inconclusive or inadequately tested", arm))
    if any(v == "Promising evidence" for v, _ in verdicts):
        return "Promising evidence", detail
    if verdicts and all(v.startswith("Insufficient") for v, _ in verdicts):
        return "Insufficient evidence to justify further investment", detail
    return "Inconclusive or inadequately tested", detail
