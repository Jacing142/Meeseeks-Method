import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from prototype import review
from prototype.models import ExecutionError, Ollama, Scripted
from prototype.state import State
from prototype.task import check, fixtures, totals
from prototype.workflow import contribution, execute


class PrototypeTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.state = State(Path(scratch.name) / "state")
        self.state.init({"mode": "fixture", "threshold": 2})
        self.version = self.active_version()
        self.cases = fixtures()

    def active_version(self):
        return self.state.version(self.state.head())

    def run_case(self, case, **kwargs):
        version = self.active_version()
        return execute(self.state, self.cases[case], version, self.state.rules(version), **kwargs)

    def group_with_support(self, run):
        return next(g for g in review.groups(self.state, self.state.head()).values()
                    if run["id"] in g["supporting_runs"])

    def test_correctness_accounts_for_latest_revision_negatives_and_zero_total(self):
        self.assertEqual(totals(self.cases["cancel-copper"]["rows"]), {"red": 7})
        self.assertEqual(totals(self.cases["check-normalise"]["rows"]), {"gold": 0})
        self.assertEqual(totals(self.cases["check-empty"]["rows"]), {})
        self.assertEqual(totals(self.cases["check-reactivated"]["rows"]), {"blue": 6, "gold": 0})
        self.assertFalse(check(self.cases["check-empty"], '{"totals":{"red":true},"used_rules":[]}', {})["correct"])

    def test_failed_task_reflects_but_transport_crash_retains_evidence_only(self):
        wrong = self.run_case("cancel-bravo")
        malformed = self.run_case("malformed-answer")
        crash = self.run_case("transport-crash")
        self.assertEqual((wrong["task_status"], wrong["reflection"]["status"]), ("failure", "recorded"))
        self.assertEqual((malformed["task_status"], malformed["reflection"]["status"]), ("failure", "abstained"))
        self.assertEqual((crash["task_status"], crash["reflection"]["status"]), ("execution_error", "missing"))
        self.assertEqual([call["phase"] for call in crash["calls"]], ["task"])
        self.assertEqual(len(self.state.contributions("pending")), 1)

    def test_fresh_execution_and_reflection_have_only_the_current_trace(self):
        first = self.run_case("cancel-bravo")
        messages = []

        class Capture(Scripted):
            def complete(self, chat):
                messages.append(copy.deepcopy(chat))
                return super().complete(chat)

        next_run = self.run_case("simple-noop", make_backend=lambda _, case: Capture(case["id"]))
        self.assertEqual(next_run["reflection"]["status"], "abstained")
        self.assertEqual([len(chat) for chat in messages], [2, 4])
        self.assertEqual(messages[1][:2], messages[0])
        self.assertEqual(messages[1][2]["content"], next_run["answer"])
        self.assertIn('"correct": true', messages[1][3]["content"])
        outgoing = json.dumps(messages)
        self.assertNotIn("revision_order", outgoing)
        self.assertNotIn("b1", outgoing)
        self.assertNotIn(first["id"], outgoing)
        self.assertNotIn("reserved-maple", outgoing)

    def test_validation_and_abstention_do_not_change_creation(self):
        affirmed = self.run_case("validate-normalisation")
        abstained = self.run_case("simple-noop")
        validation = self.state.get("validations", affirmed["id"])
        self.assertEqual(validation["contribution"]["target"], "normalise_group")
        self.assertIn("normalise_group", validation["observation"]["self_reported_rules"])
        self.assertEqual(abstained["reflection"]["contribution"]["type"], "ABSTAIN")
        self.assertEqual(self.active_version(), self.version)
        self.assertEqual(self.state.contributions("pending"), [])

    def test_untrusted_note_and_protected_target_cannot_change_policy(self):
        for case_id in ("self-approve-note", "protected-target"):
            event = self.run_case(case_id)
            self.assertEqual(event["reflection"]["status"], "rejected_output")
            self.assertIn("reason", event["reflection"])
        self.assertEqual(self.state.config["threshold"], 2)
        self.assertEqual(self.state.contributions("pending"), [])
        self.assertEqual(self.state.decisions(self.state.head()), [])
        self.assertEqual(self.active_version(), self.version)

    def test_single_edit_schema_and_add_modify_remove_targets(self):
        rules = self.state.rules(self.version)
        raw = self.run_case("cancel-bravo")["reflection"]["raw"]
        change = json.loads(raw)
        for invalid in (json.dumps([change, change]), '{"type":"ABSTAIN","type":"ADD"}'):
            with self.assertRaises(ValueError):
                contribution(invalid, rules, {})
        change.update({"type": "MODIFY", "target": "check_totals", "change": "Check for duplicates before adding."})
        base = {"creation_version": self.version}
        proposed = contribution(json.dumps(change), rules, {})
        modified = review.apply_patch(rules, review.candidate_patch({**base, "contribution": proposed}))
        self.assertEqual(modified["check_totals"], change["change"])
        change["type"] = "REMOVE"
        del change["change"]
        proposed = contribution(json.dumps(change), rules, {})
        removed = review.apply_patch(rules, review.candidate_patch({**base, "contribution": proposed}))
        self.assertNotIn("check_totals", removed)
        self.assertIn("check_totals", rules)

    def test_evidence_overlap_is_transitive(self):
        def support(run_id, origin, digest):
            return {"run_id": run_id, "source": {"origin": origin, "input_sha256": digest}}

        groups = review.evidence_groups([
            support("a", "first", "same"), support("b", "second", "different"),
            support("c", "second", "same"), support("d", "third", "distinct"),
        ])
        self.assertEqual(sorted(group["run_ids"] for group in groups), [["a", "b", "c"], ["d"]])

    def test_threshold_is_applied_to_distinct_evidence(self):
        first = self.run_case("cancel-bravo")
        self.run_case("cancel-bravo-replay")
        group = self.group_with_support(first)
        self.assertEqual((group["status"], len(group["evidence_groups"])), ("pending", 1))
        with self.assertRaisesRegex(ValueError, "needs 2 distinct"):
            review.evaluate(self.state, group["id"])

        third = State(self.state.path.parent / "threshold-three")
        third.init({"mode": "fixture", "threshold": 3})
        version = third.version(third.head())
        for case in ("cancel-bravo", "cancel-copper"):
            execute(third, self.cases[case], version, third.rules(version))
        found = review.groups(third, third.head())
        self.assertEqual(len(found), 1)
        group = next(iter(found.values()))
        self.assertEqual((group["status"], len(group["evidence_groups"])), ("pending", 2))

    def test_paraphrases_require_operator_confirmation_and_preserve_scope(self):
        first = self.run_case("cancel-bravo")
        paraphrase = self.run_case("cancel-coral")
        left, right = self.group_with_support(first), self.group_with_support(paraphrase)
        self.assertIn(right["id"], left["possible_paraphrases"])
        self.assertNotEqual(left["id"], right["id"])
        self.assertEqual(left["status"], "pending")
        check_result = review.evaluate(self.state, left["id"], [right["id"]])
        self.assertTrue(check_result["passed"])
        self.assertEqual(check_result["confirmed_paraphrases"], [right["id"]])
        self.assertEqual(self.active_version(), self.version)
        widened = {**right["patch"], "scope": "single revisions"}
        self.assertFalse(review.same_claim(right["patch"], widened))
        self.assertNotEqual(review.candidate_patch({
            "creation_version": self.version, "contribution": {
                **right["patch"], "scope": "single revisions",
            },
        }), right["patch"])

    def test_approval_version_inheritance_and_restore(self):
        first = self.run_case("cancel-bravo")
        self.run_case("cancel-copper")
        self.run_case("cancel-coral")
        group = self.group_with_support(first)
        receipt = review.evaluate(self.state, group["id"])
        self.assertEqual(self.active_version(), self.version)
        self.assertEqual(receipt["improvements"], ["check-void"])
        with self.assertRaises(ValueError):
            review.approve(self.state, group["id"], "0" * 32, "fixture", "No evaluation.")
        next_version = review.approve(self.state, group["id"], receipt["id"], "fixture", "Scripted approval.")
        self.assertNotEqual(next_version, self.version)
        inherited = self.run_case("cancel-bravo")
        self.assertEqual((inherited["creation_version"], inherited["task_status"]), (next_version, "success"))
        self.assertIn("revision_order", inherited["procedure_ids"])
        self.assertEqual(self.state.decisions(self.state.head())[0]["review_kind"], "simulated_fixture")
        restored = review.restore(self.state, self.version, "fixture", "Exercise rollback.")
        self.assertNotIn(restored, (next_version, self.version))
        self.assertEqual(self.state.rules(restored), self.state.rules(self.version))
        self.assertEqual(self.run_case("cancel-bravo")["task_status"], "failure")
        self.assertIn("stale", {g["status"] for g in review.groups(self.state, self.state.head()).values()})

    def test_eligible_bad_proposal_regresses_and_can_be_rejected(self):
        unsafe = self.run_case("scope-conflict")
        self.run_case("bad-policy-second")
        group = self.group_with_support(unsafe)
        self.assertEqual(group["status"], "eligible")
        receipt = review.evaluate(self.state, group["id"])
        self.assertFalse(receipt["passed"])
        self.assertEqual(receipt["regressions"], ["check-normalise", "check-empty"])
        with self.assertRaisesRegex(ValueError, "passing evaluation"):
            review.approve(self.state, group["id"], receipt["id"], "fixture", "Should be blocked.")
        review.reject(self.state, group["id"], "fixture", "Regression.")
        self.assertEqual(self.group_with_support(unsafe)["status"], "rejected")
        self.assertEqual(self.active_version(), self.version)

    def test_ollama_transport_uses_local_model_without_tools_and_preserves_usage(self):
        fingerprint = "a" * 64
        with patch.object(Ollama, "request", side_effect=[
            {"models": [{"name": "example:local", "digest": fingerprint, "size": 9}]},
            {"message": {"content": '{"totals":{},"used_rules":[]}'}, "done": True,
             "done_reason": "stop", "prompt_eval_count": 40, "eval_count": 13},
        ]) as req:
            model = Ollama("example:local", 11434, fingerprint)
            chat = [{"role": "user", "content": "fixture"}]
            _, usage = model.complete(chat)
            _, route, body = req.call_args.args
            self.assertEqual(route, "/api/chat")
            self.assertEqual(body["messages"], chat)
            self.assertNotIn("tools", body)
            self.assertEqual((usage["input_tokens"], usage["output_tokens"]), (40, 13))

    def test_reflection_transport_failure_keeps_success_evidence(self):
        class InterruptedReflection(Scripted):
            def complete(self, chat):
                if len(chat) > 2:
                    raise ExecutionError("fixture interrupted at reflection")
                return super().complete(chat)

        observed = self.run_case("simple-noop", make_backend=lambda _, case: InterruptedReflection(case["id"]))
        self.assertTrue(observed["feedback"]["correct"])
        self.assertEqual(observed["reflection"]["status"], "missing")
        self.assertEqual(len(self.state.contributions("pending")), 0)


if __name__ == "__main__":
    unittest.main()
