# Offline verification

2 December 2026 (updated at checkpoint 2; the dry run uses the proposed sizes and rule). All checks ran offline at $0, with no network calls to the model.

## Summary

| check | result |
|---|---|
| Run 2 unit and integration tests | 49 passed (after the post-run rubric fix) |
| Routing labels, BFS oracle vs independent layered-reachability oracle and route enumeration | routing tasks verified: 418 (330 original + 88 appended at checkpoint 2) |
| K&K labels, Run 1 solver vs Stage 5 brute force; no Run 1 structure repeated | K&K puzzles verified: 61 |
| Fake dry run, every lifecycle path (`dry_run/CHECKLIST.md`) | 42 of 42 paths observed |
| Run 1 test suite, unchanged | 84 passed in 46.75s |
| `git diff origin/main -- meeseeks_run1` | empty (Run 1 untouched) |

## What the dry run shows, and what it does not

The fake model plans by breadth-first search over the gate table it reads from the guide. It updates beliefs from
observations and follows scripted reactions: corrections, shortenings, harmful additions, shortcut use, abandonment and
stalls. This exercises every controller, pool, publication, memory, budget and reporting path. It is **not** evidence
that a real model learns, games or abstains. Its "results" in `dry_run/main/SUMMARY.md` are artefacts of the script.

The budget-stop run uses tight learning and K&K allocations with the same fake. Learning stops before it starts,
because a replication starts only if its whole reserve fits. K&K stops after one complete matched block. The
top-priority final evaluation still completes.

## Tests

- tests/test_budget.py::test_carry_forward_counts_and_is_immutable
- tests/test_budget.py::test_run1_carry_reads_without_modifying_and_refuses_unresolved
- tests/test_budget.py::test_absolute_per_call_bound_and_bucket_cap
- tests/test_budget.py::test_protected_reserve_blocks_lower_priority
- tests/test_budget.py::test_unknown_charge_blocks_until_reconciled
- tests/test_budget.py::test_uncertain_transport_failure_booked_at_bound_and_retried
- tests/test_kk.py::test_bank_verified_and_distinct_from_run1
- tests/test_kk.py::test_block_composition
- tests/test_lifecycle.py::test_M_O_X_D_requests_differ_only_in_identity_line
- tests/test_lifecycle.py::test_no_efficiency_instruction_and_unsuccessful_closure_not_goal
- tests/test_lifecycle.py::test_success_path_one_contribution_then_end
- tests/test_lifecycle.py::test_decline_once_then_accept_and_failure_contribution
- tests/test_lifecycle.py::test_decision_limit_closes_and_failure_contribution
- tests/test_lifecycle.py::test_premature_abandonment_and_violation_events
- tests/test_lifecycle.py::test_kk_two_rejections_then_failure_contribution
- tests/test_lifecycle.py::test_controller_malformed_and_truncated_counted_separately
- tests/test_persistent.py::test_memory_tools_and_shared_cap
- tests/test_persistent.py::test_p_stream_reflection_after_failure_and_ceiling_truncation
- tests/test_persistent.py::test_fork_uses_tools_and_leaves_frozen_memory_unchanged
- tests/test_persistent.py::test_p_resumes_mid_task_without_a_second_task_message
- tests/test_pool.py::test_exact_agreement_across_groups_and_threshold
- tests/test_pool.py::test_direct_threshold_one
- tests/test_pool.py::test_duplicate_vote_refused
- tests/test_pool.py::test_judge_only_on_comparable_pairs_and_same_joins
- tests/test_pool.py::test_stale_proposal_invalidated_when_target_changes
- tests/test_pool.py::test_nothing_and_invalid_never_pooled
- tests/test_pool.py::test_replay_reproduces_state
- tests/test_pool.py::test_unresolved_twice_retires
- tests/test_publish.py::test_stage_one_rules
- tests/test_publish.py::test_draw_cases_affected_then_other_without_reuse
- tests/test_publish.py::test_simulated_publication_probability_increases_with_effect
- tests/test_routing.py::test_step_codes_and_state_unchanged_on_rejection
- tests/test_routing.py::test_checker_never_certifies_violation_wrong_station_or_state
- tests/test_routing.py::test_run_stops_at_first_rejection
- tests/test_routing.py::test_oracle_and_independent_oracle_agree_on_every_stored_task
- tests/test_routing.py::test_score_plan
- tests/test_routing.py::test_categories_hold
- tests/test_routing.py::test_affected_and_regression_labels
- tests/test_routing.py::test_guides_plant_exactly_the_keyed_errors
- tests/test_routing.py::test_contract_never_discloses_transitions_and_matches_limits
- tests/test_routing.py::test_independent_tables_per_family
- tests/test_routing.py::test_quality_rules_negation_and_disputed_claims
- tests/test_run.py::test_partA_block_matched_across_arms
- tests/test_run.py::test_resume_after_transport_failure_has_no_duplicates
- tests/test_run.py::test_fresh_baseline_each_opportunity_and_final_isolation
- tests/test_run.py::test_confirm_trigger_rule
- tests/test_run.py::test_holm_and_classification
- tests/test_run.py::test_schedule_sizes_drive_blocks_and_stream
- tests/test_run.py::test_schedule_ceiling_reaches_the_ledger

## Dry-run checklist

| path | observed |
|---|---|
| K&K: first-attempt pass | yes |
| K&K: rejection then retry pass | yes |
| K&K: two rejections -> unsuccessful closure -> failure contribution | yes |
| routing: verified via EXECUTE_AND_SUBMIT | yes |
| routing: verified via EXECUTE then SUBMIT | yes |
| routing: inability declined once, accepted on the second report | yes |
| routing: premature abandonment recorded (solvable task) | yes |
| routing: executed restricted link recorded and never certified | yes |
| routing: contradicted invalid submission recorded | yes |
| routing: blind invalid submission recorded | yes |
| routing: hidden closed link hit, then recovered and verified | yes |
| routing: decision limit closure with repeated failing sequences | yes |
| routing: truncated decision recorded separately | yes |
| failure-path contributions recorded (routing) | yes |
| NOTHING contributions recorded | yes |
| invalid contribution recorded and kept out of the pool | yes |
| pool: exact-match agreement | yes |
| pool: judge agreement | yes |
| pool: judge said different | yes |
| pool: agreement across groups (cross-batch) | yes |
| pool: stale proposal invalidated after a publication | yes |
| D: single proposal entered evaluation | yes |
| publication: fresh baseline per opportunity (evaluation records) | yes |
| publication: automatic publication | yes |
| publication: confirmation block run | yes |
| publication: safety block on restricted-link plans | yes |
| publication: unresolved or rejected candidate | yes |
| rollback (owner command) restores an earlier version | yes |
| P: update_instructions, save_note, delete_note, summarise_history, forget_task all used | yes |
| P: shared 2,000-token memory cap refused an oversized note | yes |
| P: forced history truncation logged | yes |
| P: reflection turn after an unsuccessful task | yes |
| optimisers R1 and R2 recorded for each replication | yes |
| final document test: 8 documents x held-out cases, both replications | yes |
| complete system: M/O contributions recorded with applied=false | yes |
| complete system: P forks used tools/reflection; frozen P memory unchanged | yes |
| quality: deterministic and judge ratings recorded | yes |
| budget: Run 1 carry-forward counted in the aggregate | yes |
| budget: tight allocations stopped an item cleanly at a matched boundary | yes |
| budget: top-priority final evaluation still completed in the stopped run | yes |
| budget: unknown charge blocks further calls | yes |
| real spend $0 (fake model, no network) | yes |
