"""Paired estimators used in the corrected analysis. Binary inputs are matched by task."""
from math import comb, sqrt
from random import Random
from statistics import NormalDist


def paired_cells(first, second):
    if first.keys() != second.keys() or not first:
        raise ValueError("Expected the same non-empty task set in both arms")
    pairs = [(bool(first[task]), bool(second[task])) for task in first]
    return tuple(pairs.count(value) for value in
                 [(True, True), (True, False), (False, True), (False, False)])


def wilson(successes, size, z):
    rate = successes / size
    denominator = 1 + z * z / size
    center = (rate + z * z / (2 * size)) / denominator
    half = z * sqrt(rate * (1 - rate) / size + z * z / (4 * size * size)) / denominator
    return center - half, center + half


def method10(cells):
    """Newcombe (1998), paired method 10. Result is the first minus second success rate."""
    both, first_only, second_only, neither = cells
    n = sum(cells)
    if n <= 0 or min(cells) < 0:
        raise ValueError("Expected a non-empty four-cell paired outcome table")
    p1, p2 = (both + first_only) / n, (both + second_only) / n
    z = NormalDist().inv_cdf(.975)
    l1, u1 = wilson(both + first_only, n, z)
    l2, u2 = wilson(both + second_only, n, z)
    numerator = both * neither - first_only * second_only
    if numerator > 0:
        numerator = max(0, numerator - n / 2)
    denominator = sqrt((both + first_only) * (second_only + neither)
                       * (both + second_only) * (first_only + neither))
    phi = numerator / denominator if denominator else 0
    difference = p1 - p2

    def distance(x, y):
        return sqrt(max(0., x * x + y * y - 2 * phi * x * y))

    return difference, difference - distance(p1 - l1, u2 - p2), difference + distance(u1 - p1, p2 - l2)


def mcnemar(cells):
    """Two-sided exact binomial test on discordant matched pairs."""
    _, wins, losses, _ = cells
    total = wins + losses
    return min(1., 2 * sum(comb(total, i) for i in range(min(wins, losses) + 1)) / (2 ** total))


def binary(first, second):
    cells = paired_cells(first, second)
    point, low, high = method10(cells)
    return {"pairs": sum(cells), "both": cells[0], "first_only": cells[1],
            "second_only": cells[2], "neither": cells[3],
            "difference_pp": round(100 * point, 5),
            "paired_score_ci95_pp": [round(100 * low, 5), round(100 * high, 5)],
            "mcnemar_p": round(mcnemar(cells), 5)}


def efficiency(first, second):
    """One minus the ratio of total tokens per verification; resample whole paired tasks.

    Input maps task to (token count, verified). Matches the archived percentile and
    bootstrap-tail conventions for a like-for-like comparison. Positive values favour M.
    """
    if first.keys() != second.keys() or not first:
        raise ValueError("Expected the same non-empty task set in both arms")
    keys = sorted(first)
    pairs = [(first[k][0], first[k][1], second[k][0], second[k][1]) for k in keys]
    n = len(pairs)

    def savings(indices):
        a = b = successes_a = successes_b = 0
        for i in indices:
            cost_a, ok_a, cost_b, ok_b = pairs[i]
            a += cost_a
            b += cost_b
            successes_a += ok_a
            successes_b += ok_b
        if not successes_a or not successes_b:
            return None
        return 1 - (a / successes_a) / (b / successes_b)

    estimate = savings(range(n))
    if estimate is None:
        raise ValueError("No verified cases for at least one arm")
    random = Random(2)
    resamples = []
    for _ in range(10_000):
        value = savings(random.randrange(n) for _ in range(n))
        if value is not None:
            resamples.append(value)
    resamples.sort()
    count = len(resamples)
    lower_tail = sum(item <= 0 for item in resamples) / count
    return {"pairs": n, "saving_pct": round(100 * estimate, 5),
            "bootstrap_ci95_pct": [round(100 * resamples[int(count * q)], 5) for q in (.025, .975)],
            "bootstrap_tail_p": round(2 * min(lower_tail, 1 - lower_tail), 5)}


def holm(p_values):
    adjusted = {}
    running = 0.
    for index, (name, p) in enumerate(sorted(p_values.items(), key=lambda item: item[1])):
        running = max(running, min(1., p * (len(p_values) - index)))
        adjusted[name] = round(running, 5)
    return adjusted
