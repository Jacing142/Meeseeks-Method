"""Independent checks of published numbers. These tests recompute values by a different route
from reproduce.py (raw CSV counts, separately written statistics) and compare them with the
committed outputs and the manuscript. Standard library only; no model or network access."""
import csv
import json
import re
import unittest
from fractions import Fraction
from math import comb, sqrt
from pathlib import Path

import paired
import supplementary

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXPECTED = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))
PAPER = re.sub(r"\s+", " ", (ROOT / "paper" / "report.md").read_text(encoding="utf-8"))
Z = 1.959963984540054


def wilson_roots(successes, n):
    """Wilson limits as the roots of (p - x)^2 = z^2 x (1 - x) / n, solved directly."""
    p, k = successes / n, Z * Z / n
    a, b, c = 1 + k, -(2 * p + k), p * p
    disc = sqrt(max(0.0, b * b - 4 * a * c))
    return (-b - disc) / (2 * a), (-b + disc) / (2 * a)


def newcombe10(both, first_only, second_only, neither):
    """Newcombe (1998) method 10, written from the paper's formulae rather than paired.py."""
    n = both + first_only + second_only + neither
    p1, p2 = (both + first_only) / n, (both + second_only) / n
    l1, u1 = wilson_roots(both + first_only, n)
    l2, u2 = wilson_roots(both + second_only, n)
    a_d_minus_b_c = both * neither - first_only * second_only
    corrected = max(0.0, a_d_minus_b_c - n / 2) if a_d_minus_b_c > 0 else a_d_minus_b_c
    margins = (both + first_only) * (second_only + neither) * (both + second_only) * (first_only + neither)
    phi = corrected / sqrt(margins) if margins else 0.0
    d = p1 - p2
    lower = d - sqrt(max(0.0, (p1 - l1) ** 2 - 2 * phi * (p1 - l1) * (u2 - p2) + (u2 - p2) ** 2))
    upper = d + sqrt(max(0.0, (u1 - p1) ** 2 - 2 * phi * (u1 - p1) * (p2 - l2) + (p2 - l2) ** 2))
    return d, lower, upper


def exact_mcnemar(b, c):
    n = b + c
    tail = sum(Fraction(comb(n, i), 2 ** n) for i in range(min(b, c) + 1))
    return float(min(Fraction(1), 2 * tail))


def holm_step_down(p_values):
    ordered = sorted(p_values.items(), key=lambda item: item[1])
    adjusted, running = {}, 0.0
    for rank, (name, p) in enumerate(ordered):
        running = max(running, min(1.0, (len(ordered) - rank) * p))
        adjusted[name] = running
    return adjusted


class StatisticsTests(unittest.TestCase):
    def test_method10_matches_an_independent_formulation(self):
        for cells in [(25, 21, 0, 2), (31, 16, 5, 8), (0, 0, 2, 34), (36, 0, 0, 0), (24, 0, 1, 23), (10, 3, 7, 4)]:
            for mine, theirs in zip(newcombe10(*cells), paired.method10(cells)):
                self.assertAlmostEqual(mine, theirs, places=9, msg=str(cells))

    def test_published_intervals(self):
        cases = [(EXPECTED["held_out_guides"]["pooled_fixed_guides_vs_S"]["C"], (28.03, 57.49)),
                 (EXPECTED["routing"]["M_vs_control"]["O"]["problem"], (-18.14, 4.89))]
        for row, published in cases:
            cells = (row["both"], row["first_only"], row["second_only"], row["neither"])
            _, low, high = newcombe10(*cells)
            self.assertEqual((round(100 * low, 2), round(100 * high, 2)), published)

    def test_exact_mcnemar(self):
        row = EXPECTED["knights_and_knaves"]["exploratory_first_attempt"]["X"]
        self.assertAlmostEqual(exact_mcnemar(row["first_only"], row["second_only"]), row["mcnemar_p"], places=4)
        self.assertAlmostEqual(exact_mcnemar(21, 0), paired.mcnemar((25, 21, 0, 2)), places=12)

    def test_holm_family_for_logic_puzzles(self):
        family = EXPECTED["knights_and_knaves"]["registered_answer_only"]
        raw, published = {}, {}
        for control, outcomes in family.items():
            for name, row in outcomes.items():
                key = f"{control}/{name}"
                raw[key] = row["bootstrap_tail_p"] if name == "efficiency" else row["mcnemar_p"]
                published[key] = row["holm_p"]
        self.assertEqual(len(raw), 6)
        for key, value in holm_step_down(raw).items():
            self.assertAlmostEqual(value, published[key], places=4, msg=key)


class RecordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.supplementary = supplementary.calculate()

    def test_held_out_totals_from_the_raw_export(self):
        with open(ROOT / "experiments/meeseeks_run2/live/evaluations.csv", newline="", encoding="utf-8") as handle:
            rows = [r for r in csv.DictReader(handle) if r["kind"] == "final_doc"]
        self.assertEqual(len(rows), 8 * 2 * 24)
        for doc, by_rep in EXPECTED["held_out_guides"]["successes_by_rep"].items():
            for rep, published in by_rep.items():
                count = sum(r["passed"] == "True" for r in rows if r["doc"] == doc and r["rep"] == rep)
                self.assertEqual(count, published, msg=f"{doc} {rep}")

    def test_supplementary_values_match_committed_file(self):
        committed = json.loads((HERE / "supplementary.json").read_text(encoding="utf-8"))
        self.assertEqual(json.loads(json.dumps(self.supplementary)), committed)

    def test_supplementary_values_appear_in_the_manuscript(self):
        s = self.supplementary
        arms = s["h1_headroom"]["arms"]
        self.assertIn(f"{arms['M']['input_share_pct']}%, {arms['O']['input_share_pct']}% and {arms['X']['input_share_pct']}%", PAPER)
        self.assertIn(f"{arms['M']['one_decision_tasks']} of the {arms['M']['tasks']} solvable tasks", PAPER)
        kk = s["knights_and_knaves"]
        attempts = [kk["arms"][a]["answer_attempts"] for a in "MOX"]
        self.assertIn(f"{attempts[0]} answer attempts against {attempts[1]} and {attempts[2]}", PAPER)
        per_attempt = [kk["arms"][a]["output_per_attempt"] for a in "MOX"]
        self.assertIn("({:,} against {:,})".format(per_attempt[0], per_attempt[2]), PAPER)
        for pair, (b, c, _) in kk["first_attempt_discordant_and_exact_p"].items():
            self.assertIn(f"{b} against {c}", PAPER, msg=pair)
        checks = s["checks"]
        self.assertIn(f"The {checks['checks']} checks covered {checks['distinct_guide_pairs']} distinct pairs", PAPER)
        pooled = s["held_out"]["identical_text_pooled"]
        self.assertIn(f"solved {pooled[0]} of {pooled[1]} cases", PAPER)
        stages = s["learning"]["per_defect"]
        row = lambda key: " | ".join(str(stages[f][key]) for f in supplementary.DEFECTS)
        self.assertIn(f"| Arm–task executions tagged as affected | {row('tagged_executions')} |", PAPER)
        self.assertIn(f"(any task) | {row('exposed_episodes')} |", PAPER)
        self.assertIn(f"observed a contradiction | {row('edits_from_exposed')} |", PAPER)
        edits = " | ".join(f"{stages[f]['edits']} ({stages[f]['correct_edits']})" for f in supplementary.DEFECTS)
        self.assertIn(f"(rated correct) | {edits} |", PAPER)
        totals = {a: sum(s["costs_usd_conservative"][r]["learning_overhead"][a] for r in ("rep1", "rep2")) for a in "MOD"}
        self.assertIn("${:.3f} for M, ${:.3f} for O and ${:.3f} for D".format(totals["M"], totals["O"], totals["D"]), PAPER)

    def test_corroborated_edits_concentrate_on_the_reminder(self):
        groups = self.supplementary["learning"]["mo_members_by_group_and_target_paragraph"]
        corroborated = {k: sum(v.values()) for k, v in groups.items() if k.startswith("corroborated")}
        self.assertEqual(sum(corroborated.values()), 51)
        self.assertEqual(corroborated["corroborated R1"], 45)
        harmful = sum(v.get("HARMFUL", 0) for k, v in groups.items() if k.startswith("corroborated"))
        self.assertEqual(harmful, 2)


if __name__ == "__main__":
    unittest.main()
