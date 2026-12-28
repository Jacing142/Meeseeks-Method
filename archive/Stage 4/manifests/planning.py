#!/usr/bin/env python3
"""Reproduce the Stage 4 design power and API cost scenarios."""

import argparse
from dataclasses import dataclass
import json
from math import ceil, sqrt
from pathlib import Path

PILOT = json.loads(Path(__file__).with_name("pilot.json").read_text(encoding="utf-8"))


@dataclass(frozen=True)
class Rate:
    ordinary: float
    read: float
    write: float
    output: float


PRICES = {"luna": Rate(.10, .01, .125, .50), "mini": Rate(.75, .075, .75, 4.50)}
PRETEST = {(model, kind): 10 for model in PRICES for kind in ("task", "reflection")}


def tokens_cost(model, kind, limit=False, with_cache=False):
    rate = PRICES[model]
    quantities = PILOT["request_tokens"][kind]
    if limit:
        unit_input = max(rate.ordinary, rate.read, rate.write)
        in_tokens, out_tokens = quantities["max_input"], quantities["max_billed_output"]
    else:
        unit_input = rate.ordinary
        if with_cache:
            unit_input = .65 * rate.ordinary + .25 * rate.read + .10 * rate.write
        in_tokens = quantities["planning_input"]
        out_tokens = quantities["planning_billed_output"]
    return (unit_input * in_tokens + rate.output * out_tokens) / 1_000_000


def cost(counts, limit=False, with_cache=False):
    return sum(count * tokens_cost(model, kind, limit, with_cache)
               for (model, kind), count in counts.items())


def pilot_usage(model, max_case):
    plan = PILOT[model + "_plan"]
    traces = plan["h1_trace_pairs"]
    patches = plan["trial_patches_max"] if max_case else {"luna": 28, "mini": 16}[model]
    rechecks = plan["promotion_rechecks_max"] if max_case else 1
    items = PRETEST.copy()
    items[(model, "task")] += (
        traces + plan["first_bank_cases"] * (1 + patches + 2 * rechecks)
        + 2 * plan["post_release_cases"] + 2 * plan["holdout_cases"]
    )
    items[(model, "reflection")] += 2 * traces
    items[(model, "combined")] = plan["combined_pairs"]
    items[(model, "retained")] = plan["retained_pairs_max"]
    return items


def summarise_pilot(model):
    plan = PILOT[model + "_plan"]
    main_types = ["task", "reflection", "combined"]
    if plan["retained_pairs_max"]:
        main_types.append("retained")
    retry_max = plan["transport_retries_max"]
    pretest_retries = 4
    retry_reserve = pretest_retries * tokens_cost("mini", "reflection", True) + (
        retry_max - pretest_retries
    ) * max(tokens_cost(model, kind, True) for kind in main_types)
    expected, bound = pilot_usage(model, False), pilot_usage(model, True)
    if sum(bound.values()) != plan["nominal_attempts_max"]:
        raise ValueError("pilot schedule call limits do not reconcile")
    return {
        "expected_no_cache_with_10pct_retries": 1.1 * cost(expected),
        "expected_cache_mix_with_10pct_retries": 1.1 * cost(expected, with_cache=True),
        "max_before_retry_reserve": cost(bound, True),
        "retry_reserve": retry_reserve,
        "max_with_retry_reserve": cost(bound, True) + retry_reserve,
        "nominal_attempts": sum(bound.values()),
        "max_attempts": sum(bound.values()) + retry_max,
    }


def later_study(task_nontrial, opportunities, trials_per_candidate, reflections):
    """Use expected 65% distinct eligible drafts and a 100% reservation bound."""
    return (
        task_nontrial + ceil(.65 * opportunities) * trials_per_candidate,
        task_nontrial + opportunities * trials_per_candidate,
        reflections,
    )


def summarise_later(expected_tasks, max_tasks, reflections, model="luna"):
    counts = {(model, "task"): expected_tasks, (model, "reflection"): reflections}
    max_calls = max_tasks + reflections
    max_retries = ceil(.10 * max_calls)
    return {
        "expected_task_calls": expected_tasks,
        "max_task_calls": max_tasks,
        "reflection_calls": reflections,
        "expected_no_cache_with_10pct_retries": 1.1 * cost(counts),
        "expected_cache_mix_with_10pct_retries": 1.1 * cost(counts, with_cache=True),
        "max_with_retry_reserve": (
            max_tasks * tokens_cost(model, "task", True)
            + (reflections + max_retries) * tokens_cost(model, "reflection", True)
        ),
        "max_attempts_with_retries": max_calls + max_retries,
    }


def show_costs():
    extension = later_study(48 + 4 * 40 + 8 * 40 + 48, 96, 40, 96)
    h1 = later_study(1176 + 49 * 40 + 49 * 40 + 200, 2352, 40, 2352)
    h2 = later_study(912 + 38 * 40, 912, 40, 912)
    h7 = (2 * 2736 + 38 * 96 + 114 * 80, 2 * 2736 + 38 * 96 + 228 * 80, 2736)
    report = {"pilot_luna": summarise_pilot("luna"), "pilot_mini": summarise_pilot("mini")}
    for name, amounts in (("extension", extension), ("controlled_h1", h1),
                          ("controlled_h2", h2), ("conditional_h7", h7)):
        report[name] = summarise_later(*amounts)
    report["controlled_h1_pinned_mini_sensitivity"] = summarise_later(*h1, model="mini")
    return report


def show_power():
    from scipy.stats import nct, t

    def power(blocks, effect):
        critical = t.ppf(.975, blocks - 1)
        shift = effect * sqrt(blocks)
        return nct.sf(critical, blocks - 1, shift) + nct.cdf(-critical, blocks - 1, shift)

    def required(effect, target):
        return next(n for n in range(5, 1000) if power(n, effect) >= target)

    def h1_effect(delta, discordance, icc):
        return delta * sqrt(12 / ((discordance - delta**2) * (1 + 11 * icc)))

    return {
        "h1": {
            str(q): {str(icc): required(h1_effect(.10, q, icc), .90) for icc in (0, .02, .05)}
            for q in (.20, .30, .40, .50)
        },
        "h1_effect_sensitivity": {str(delta): required(h1_effect(delta, .40, .02), .90)
                                   for delta in (.05, .10, .15)},
        "h2_or_h7": {str(d): required(d, .80) for d in (.375, .50, .60, .75)},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--power", action="store_true", help="also reproduce power tables (requires SciPy)")
    args = parser.parse_args()
    print(json.dumps({"costs": show_costs(), **({"power": show_power()} if args.power else {})}, indent=2))
