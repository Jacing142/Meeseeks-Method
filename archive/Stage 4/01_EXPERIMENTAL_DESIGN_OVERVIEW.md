# Stage 4 · Experimental design overview

**Design baseline** 1 December 2026 · **Status** ready for user review · **Base** `0a9e79f7b31dd8084963e94d41039cce129db604`

## Executive summary

Use supplier-email triage as the first Meeseeks task. Given a purchase-order line and a short thread, the model returns its current shipping status, units physically shipped when known, and a firm ship date when supported. A deterministic checker scores all three fields against separately authored reference outcomes. The corpus contains **66 synthetic cases**, including **12 final holdout cases** reserved for evaluator-only use after a definition freezes.

The first comparison gives an executor and an independent reviewer the same completed task trace, the same diagnostic feedback and the same inference budget. Each can suggest one edit or abstain. An edit earns credit only when independent cases demonstrate benefit and the source evidence grounds its rationale. This tests the effect of role framing on a common record. A distinct optional comparison gives the executor its own opaque provider reasoning items, subject to an API capability and parity check.

Run a small capability pre-test with GPT-6 Luna and GPT-5.4 mini. GPT-6 Luna is the provisional first route. Its public API catalogue currently lists only the undated ID, so a stronger cross-time reproduction claim needs a verifiable snapshot or a separate pinned model block. The later $5 ceiling buys a genuine **exploratory** workflow, up to 16 paired reflections and one governed release if an edit qualifies. Under the planning assumptions, the primary-model pilot is about **$0.43** in API usage and about **$1.28** at the conservative scheduled-call bound. Model competence, natural recurrence and transfer are still open. No live calls or paid pre-tests were run for Stage 4. [GPT-6 Luna catalogue](https://developers.openai.com/api/docs/models/gpt-6-luna)

## What the study can decide

| Question | Test | Interpretation |
|---|---|---|
| Does an executor find more useful edits than a matched reviewer? | Sealed shared traces and two independently counterbalanced role wordings. Primary outcome is independently useful edits per assigned trace. | Supports or weakens a role-framing effect for this model and task. |
| Is corroboration worth waiting for? | Replay the same time-ordered executor stream through one-lineage and two-lineage admission. Verify filtered edits independently where possible. | Measures screening load, missed gains and delay at a frozen base. |
| Does a later agent inherit a useful change? | If there is a qualifying edit, independently recheck it, obtain human approval and compare fresh instances pinned to the updated and initial definitions. | A proof of operation plus a small transfer check on 12 protected cases. |
| Does one request suffice? | Pair joint answer and reflection with answer-first and subsequent grounded reflection. | Measures the bundled effects of schema, timing and feedback. |
| Does keeping an agent alive matter? | Audit effective request, state and capability parity before any calls. Then test explicitly scoped selective memory separately. | Equivalent app identities imply the same stochastic API distribution under matched state. Memory policy is an empirical question. |

The frozen starting policy includes line matching, temporal corrections, reliable evidence, quantity reconciliation and strict output rules. A credible static model, reviewer, batch learner or persistent memory system can win. Ceiling performance, few qualifying edits, weak verifier coverage and unstable outcomes can each yield an inconclusive pilot. The experiment uses one task family with simulated communications and does not measure live procurement value, production security, novelty or automated release reliability.

## Progression

1. Validate the corpus, build the H1 runner and exercise the recording, policy and budget boundaries with stubs in Stage 5.
2. In Stage 6, after user approval, verify provider conditions and run a capability pre-test. Then run the one-call smoke and the shared-trace H1 slice. Score all eligible drafts. Use the executor stream for exploratory gate replay.
3. If a genuinely corroborated edit meets the benefit and regression criteria twice, approve at most one exact release and measure inheritance on fresh assignments and the sealed holdout.
4. Extend to new banks if the pilot yields interpretable observations. The controlled H1 plan requires **44 intact independent blocks** under the stated effect and dependence assumptions, with **49 scheduled blocks / 1,176 source traces** allowing for block loss. Its planning estimate is about **$30** in Luna API usage, plus substantial case preparation and blinded review. A separate H2 study is sized on candidate streams. Re-estimate both from independent planning evidence. [Analysis](05_METRICS_AND_STATISTICAL_ANALYSIS.md) · [Budget](06_BUDGET_AND_EXECUTION_PLAN.md)

**Fallback workflow** Synthetic customer-support entitlement triage from a short ticket and fixed policy. A new pre-test and independently labelled corpus are required if procurement triage lacks competence, headroom or workable labels.

[Workflow and model](02_WORKFLOW_AND_MODEL_SELECTION.md) · [Dataset](03_EVALUATION_DATASET.md) · [Protocol](04_EXPERIMENTAL_PROTOCOL.md) · [Decisions and evidence](07_DECISION_REGISTER_AND_EVIDENCE.md) · [Stage 5 handover](08_STAGE_5_HANDOVER.md)
