# Live check

Model probe: GET /v1/models/gpt-6-luna -> 200. Prices: {"gpt-6-luna": {"input": 0.1, "cached_input": 0.01, "cache_write": 0.125, "output": 0.5}} (verified 2026-12-02, https://developers.openai.com/api/docs/models/gpt-6-luna).

Count endpoint: {"bound_used": 2695, "byte_bound": 15230, "endpoint_worked": true}

## Steps

| step | result | details |
|---|---|---|
| 1 M agent, 6 speakers (answer, checker, retry if rejected, contribution) | ok | `{"outcome": "verified", "attempts": [{"attempt": 1, "status": "UNIQUE", "passed": true, "code": "OK", "confidence": 100, "proof": "Max cannot be a knave: if Max were a knave, Max's claim would be true because its inner implication has a false antecedent. So Max is a knight, and his claim requires Hal to be a knave or Lou a knight. Tess's claim makes Tess a knight exactly when Rex or Max is a knight, so Tess is a knight. Hal's claim then has a true consequent, making Hal a knight. Max's claim now requires Lou to be a knight. Rex's claim and Lou's claim each require Lou \u21d2 Rex, so Rex is a knight. With Hal and Lou knights, Ivy's claim is true, so Ivy is a knight. These roles satisfy every ` |
| 2 P forced save_note (real tool execution) | ok | `{"tool_calls": [{"tool": "save_note", "arguments": {"text": "For knights-and-knaves tasks, model each person's role as Boolean; consistency requires role iff claim truth. Verify all claims and classify solution count."}, "output": "ok: saved as n1"}], "reasoning_items_with_encrypted_content": 0, "notes_after": [{"id": "n1", "text": "For knights-and-knaves tasks, model each person's role as Boolean; consistency requires role iff claim truth. Verify all claims and classify solution count."}]}` |
| 3 P follow-up with encrypted reasoning replay | ok | `{"further_tool_calls": [], "answered": true, "verified": true}` |
| 4 judge | ok | `{"verdict": "same", "expected": "same"}` |
| 5 M agent, 20 speakers (final mode) | ok | `{"outcome": "verified", "attempts": [{"attempt": 1, "status": "MULTIPLE", "passed": true, "code": "OK", "confidence": 99, "proof": "Two consistent assignments differ only in Ada. In both, the knights are Sal, Lou, Kit, Ned, Fay, Quin, Cal, Ivy, Tess, Pam, Gil, Oli, Jon, and Eli; every other speaker except Ada is a knave. Ada\u2019s claim is that Ada is a knight, so it is true when Ada is a knight and false when Ada is a knave, consistent either way. Substitution verifies the other claims in both assignments.", "response_status": "completed", "output_tokens": 4133, "input_tokens": 2631, "reasoning_tokens": 3934}]}` |
| 6 P final-fork shape (stored tool items, tool_choice none) | ok | `{"history_items": 6, "tool_calls_despite_none": 0, "answered": true, "verified": true, "status": "IMPOSSIBLE", "true_class": "IMPOSSIBLE"}` |
| 7 synthetic retry probe | ok | `{"label": "SYNTHETIC: controller-supplied wrong previous answer; format test only, not data", "answered": true, "verified": true}` |

## Calls

| phase | arm | status | model | input (bound) | output | reasoning | visible | cached | s | $ est |
|---|---|---|---|---|---|---|---|---|---|---|
| live_check | M | completed | gpt-6-luna | 1882 (1946) | 986 | 788 | 198 | 0 | 7.752 | 0.00068 |
| live_check:contribution | M | completed | gpt-6-luna | 2248 (2312) | 215 | 110 | 105 | 0 | 2.402 | 0.00033 |
| live_check | P | completed | gpt-6-luna | 1915 (1979) | 46 | 0 | 46 | 0 | 2.065 | 0.00021 |
| live_check | P | completed | gpt-6-luna | 2007 (2071) | 1028 | 870 | 158 | 0 | 8.439 | 0.00071 |
| judge | M | completed | gpt-6-luna | 233 (297) | 104 | 88 | 16 | 0 | 1.5 | 0.00008 |
| live_check | M | completed | gpt-6-luna | 2631 (2695) | 4133 | 3934 | 199 | 1381 | 29.183 | 0.00221 |
| live_check | P | completed | gpt-6-luna | 2595 (2659) | 284 | 186 | 98 | 1932 | 2.485 | 0.00023 |
| live_check:synthetic_retry | M | completed | gpt-6-luna | 1932 (1996) | 546 | 402 | 144 | 1879 | 4.489 | 0.00030 |

Spent: estimate $0.0047, conservative $0.0056. Unresolved ledger rows: 0.

## Projection

```
{
 "measured": {
  "first_answer_output_tokens": {
   "6": 986,
   "20": 4133
  },
  "answer_input_tokens": {
   "6": 1882,
   "20": 2631
  },
  "mean_visible_answer_tokens": 198,
  "contribution_cost_usd": 0.00033,
  "judge_cost_usd": 8e-05
 },
 "worst_case_final_reserve_usd": {
  "at_start": 1.894
 },
 "p_call_hold_usd": 0.137,
 "assumptions": "Answer output tokens interpolated linearly by speaker count between the measured 6- and 20-speaker first answers (3-4 speakers priced as 6). 20% of M/O agents fail (no contribution). 1.5 judge calls per arm per batch. Retry rate and check runs are scenario inputs. Cached-input discounts ignored.",
 "scenarios": {
  "low (10% retries, 0.5 check runs/arm/batch)": {
   "stream_cost_all_12_batches_usd": 0.45,
   "cost_per_matched_batch_usd": 0.038,
   "affordable_complete_batches": 12,
   "worst_case_final_reserve_at_end_usd": 2.055,
   "expected_final_test_spend_usd": 0.21,
   "expected_total_if_all_batches_usd": 0.67
  },
  "mid (30% retries, 1 check run/arm/batch)": {
   "stream_cost_all_12_batches_usd": 0.63,
   "cost_per_matched_batch_usd": 0.052,
   "affordable_complete_batches": 12,
   "worst_case_final_reserve_at_end_usd": 2.061,
   "expected_final_test_spend_usd": 0.25,
   "expected_total_if_all_batches_usd": 0.88
  },
  "high (60% retries, 2 check runs/arm/batch)": {
   "stream_cost_all_12_batches_usd": 0.95,
   "cost_per_matched_batch_usd": 0.079,
   "affordable_complete_batches": 12,
   "worst_case_final_reserve_at_end_usd": 2.071,
   "expected_final_test_spend_usd": 0.31,
   "expected_total_if_all_batches_usd": 1.27
  }
 }
}
```
