"""Regression checks for the publication corrections. No inference or external services."""
import unittest
from pathlib import Path
from paired import efficiency, method10, paired_cells
from reproduce import calculate


class PairedIntervalTests(unittest.TestCase):
    def test_perfect_agreement_at_boundary_has_nonzero_width(self):
        effect, low, high = method10((36, 0, 0, 0))
        self.assertEqual(effect, 0)
        self.assertAlmostEqual(low, -.09641863, places=7)
        self.assertAlmostEqual(high, .09641863, places=7)

    def test_continuity_correction_in_a_high_agreement_table(self):
        # The independent archive used uncorrected positive phi, giving about [-.060,+.018].
        effect, low, high = method10((24, 0, 1, 23))
        self.assertAlmostEqual(effect, -1 / 48)
        self.assertAlmostEqual(low, -.07582038, places=7)
        self.assertAlmostEqual(high, .03477484, places=7)

    def test_mismatched_task_sets_are_rejected(self):
        with self.assertRaises(ValueError):
            paired_cells({"a": True}, {"b": True})
        with self.assertRaises(ValueError):
            efficiency({"a": (1, True)}, {"b": (1, True)})


class ArchivedRecordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = calculate(Path(__file__).resolve().parents[2])

    def test_secondary_family_uses_answer_output_and_six_comparisons(self):
        puzzles = self.data["knights_and_knaves"]
        self.assertEqual(puzzles["arms"]["M"]["answer_output_tokens"], 300451)
        self.assertEqual(puzzles["arms"]["M"]["all_call_output_tokens"], 317225)
        self.assertEqual(puzzles["registered_answer_only"]["X"]["efficiency"]["holm_p"], .2184)
        self.assertEqual(puzzles["archived_all_calls"]["X"]["efficiency"]["holm_p"], .2016)

    def test_self_sealing_intersection_and_rating_provenance(self):
        traces = self.data["learning_traces"]
        e3 = traces["E3"]
        self.assertEqual((e3["exposures_any_category"], e3["exposed_and_tagged"]), (4, 1))
        self.assertEqual((e3["distinct_exposed_tasks"], len(e3["correct_E3_proposal_ids"])), (2, 2))
        ratings = traces["quality"]["rep2_O_cluster_rating_examples"]
        self.assertEqual(ratings["O-c007"][0]["method"], "judge")
        self.assertEqual(ratings["O-c009"][0]["method"], "deterministic")

    def test_equal_scores_can_have_different_per_task_outcomes(self):
        pairs = self.data["held_out_guides"]["identical_text_comparisons"]
        mo = next(p for p in pairs if p["rep"] == "rep1" and p["documents"] == ["M", "O"])
        self.assertEqual((mo["difference_in_successes"], mo["discordant"]), (0, 4))


if __name__ == "__main__":
    unittest.main()
