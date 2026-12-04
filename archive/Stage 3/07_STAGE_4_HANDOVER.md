# 07 · Stage 4 handover

**Meeseeks Method · Design checkpoint · 30 November 2026**

[Architecture](01_ARCHITECTURE_OVERVIEW.md) · [Lifecycle and inference](02_AGENT_LIFECYCLE_AND_LEARNING_CONFIGURATIONS.md) · [State and contributions](03_STATE_DATA_AND_CONTRIBUTION_DESIGN.md) · [Evaluation and security](04_EVALUATION_GOVERNANCE_AND_SECURITY.md) · [Technology](05_TECHNOLOGY_AND_INTEGRATION_DECISIONS.md) · [MVP and observability](06_MVP_BLUEPRINT_AND_OBSERVABILITY.md)

## Executive summary

The recommended experimental instrument is a local Python/SQLite coordinator. One task adapter, one underlying model and an independent task verifier serve all arms. Every task pins an approved definition and records its visible context. Learners return typed proposals to staging. A configurable evidence gate admits exact candidate edits to paired evaluation. An operator authorises publication of a qualifying exact version. A restore creates a new revision from known approved bytes. The simplest practical interface is a CLI with an optional local inspection dashboard.

The first two questions are whether the executing agent yields more useful proposals than an independent reviewer at matched evidence and resources, and whether corroboration improves release decisions enough to justify evaluation savings, matching labour and delay. Temporary and persistent identities with identical context are expected to be equivalent for stateless inference. Test the rendered request and tool boundary first. Selective recall is a distinct treatment.

Stage 3 reviewed existing project materials and current technology sources and produced design documents. Stage 1B's recorded tests and exercises used scripted responses and simulated decisions. No genuine inference or infrastructure spend occurred in Stage 3. The use case, model, evaluation corpus, sample sizes, metrics, release thresholds and later spend require Stage 4 decisions and appropriate authorisation.

## Selected direction

| Decision | Rationale and limit |
|---|---|
| Explicit task runner and one model transport | Exact visible inputs, tool exposure and costs can be compared. Use a one-request smoke where possible. The main grounded authorship comparison adds one post-outcome request per arm. |
| Versioned scoped JSON procedures | One rule per edit initially, with ADD, REMOVE, MODIFY, VALIDATE or ABSTAIN. A record of positive validation can preserve evidence for later retention studies. |
| App-owned evidence and admission | Count independent source groups and independently authored matching changes in the original arm. Two groups is a configurable starting point. Same-model correlation and provenance uncertainty remain measurable limitations. |
| Independent evaluation and human approval | Benefit, regression and policy evidence bind to the exact candidate. Automated triage can start immediately in a future build. Automated release needs a separately justified transition from human approval. |
| SQLite registry and rollback | One publication transaction is easy to inspect and reproduces exact activation. The initial trusted local setting bounds security and concurrency assumptions. |
| First build scope | Competent static baseline, original Meeseeks, grounded reviewer fork, gate replay and equivalent-context parity. Batch, hybrid and selective memory use the same interfaces when the experimental plan supports them. |

## Priorities for the first experiments

1. **Information-matched authorship.** Give A executor continuation and B separate reviewer the same sealed trace, permitted feedback, model and comparable caps. Blind candidate assessment where feasible. Evaluate evidence grounding, valid candidate coverage, independently tested utility, harms, compute and review time. Count absent and invalid reflections. The same trace can supply both jobs in separate experimental lanes. Classify pre-feedback one-call reflection as a separate inference variant. [Parity design](02_AGENT_LIFECYCLE_AND_LEARNING_CONFIGURATIONS.md#one-model-and-the-request-budget) · [Stage 2 H1](../Stage%202/06_STAGE_3_HANDOVER.md#h1--executor-authorship-improves-proposal-utility)
2. **Value of the gate.** Compare direct evaluation with one-group and example two-group admission over the same timed candidate stream. Keep evidence cutoff, candidate base, evaluator and approval policy consistent. Use common or sampled independent evaluations to measure effect, including some filtered candidates if budget permits. Report uncertainty about the unseen ones. Record delay in time and task opportunities, early false admission, missed improvements, wasted evaluations and operator effort. Use online trajectories later to measure adaptation after changes take effect. [Admission design](03_STATE_DATA_AND_CONTRIBUTION_DESIGN.md#matching-and-corroboration) · [Stage 2 economics](../Stage%202/03_OPERATING_ECONOMICS.md)
3. **Static and contextual controls.** Use the same competent initial definition, task contract, tools and verification. Compare fixed versus evolving definitions. Test temporary versus persistent equivalent context by request and capability parity. Add bounded recall under a constant identity to measure memory's effect. [Comparisons](06_MVP_BLUEPRINT_AND_OBSERVABILITY.md#comparison-plan-support)
4. **Batch and hybrid.** Give C and D the same batch windows, eligible case IDs and release rules. Compare trace-rich batch with neutral-summary and proposal-fed variants at measured end-to-end budgets. Record added calls, delay, omissions and observed gains. Include a later full-system comparison when enough real releases and subsequent work exist. [Learning configurations](02_AGENT_LIFECYCLE_AND_LEARNING_CONFIGURATIONS.md#learning-configurations)

Remain open to equal or better performance from the static baseline, single-run reviewer, batch optimiser or selective-memory system. A delay without enough screened failures, genuine gains that fail to transfer, or equivalent outcomes at greater cost would weaken a claim for Meeseeks in the selected setting. Absence of qualified candidates under an underpowered design may leave the mechanism unresolved. Report those outcomes separately. [Stage 2 S2-26](../Stage%202/05_EVIDENCE_REGISTER.md#s2-26)

## Choose a workflow with measurable headroom

| Stage 4 selection criterion | Evidence to seek |
|---|---|
| Practical use | A meaningful repeated outcome with authorised, reproducible cases and a clear definition of success. |
| Reason to learn | A competent static agent still has correctable recurring mistakes, reliability or resource costs. Consider deterministic solutions and well-tuned fixed guidance as real comparators. |
| Independent evidence | Distinct sources or case families with plausible recurrence, known common ancestors and a lineage split that keeps duplicates together. |
| Trustworthy feedback | Objective or expert-validated end states, turnaround usable by A/B, and a verifier with known limits. Failure and partial-run evidence must be observable. |
| Transfer and risk | Target cases, exceptions, unaffected slices and a protected holdout. Initial read-only tasks, simulated effects or other reversible exposure. |
| Practical cost | Task output and traces small enough for paired tests, eligible future task volume, label accessibility and review effort that fits an explicit budget. |

If practical candidates cannot support credible verification or independent cases at reasonable cost, select a controlled experimental workflow and state the generalisation limits. Changing task, model, policy or evaluator mid-comparison should start a declared comparison block or receive an explicitly preplanned treatment. [Stage 2 workflow assessment](../Stage%202/04_WORKFLOW_SUITABILITY_AND_INTEGRATION.md#workflow-suitability)

## Open questions and decisions

| Open item | What Stage 4 needs |
|---|---|
| Workflow, material and task permissions | User selects or authorises the task and types of data and tools available. Confirm access, privacy limits, retention and permissible storage. |
| Model and endpoint | Select one supported model and an affordable route. Validate effective request capture, structured output, usage and any undocumented state or drift before comparing results. Model terms and local machine requirements depend on the choice. |
| Price and actual allocation | Confirm whether the provisional ~$5 is available and approve any paid inference before use. Budget task, reflection, evaluation, retries and holdout, plus human time. The examples in the blueprint are sensitivity arithmetic. |
| Error observability | Check case-level verifiability, feedback latency, candidate-review evidence and whether useful failures recur across independent sources. |
| Effect, harms and inference | Predeclare primary metrics, acceptable trade-offs, evidence quality, review conditions, meaningful effects, repeats, uncertainty and stopping rules. Decide who reviews changes and which parts of the human workload matter. |
| Treatment order | Decide which stages of the two priority comparisons fit, then whether to prioritise batch/hybrid or selective memory next. Freeze context and policy settings. |
| Integration assumptions | Confirm a simple local runner fits the task. Adopt LangGraph if durable execution proves material, or a packaged harness as a separately measured system if its native tools or memory matter. |

Main architecture limits are the narrow one-rule schema, imperfect lineage, model-visible replay bounded by captured evidence, limited evaluator coverage, one trusted local workspace and an unmeasured human bottleneck. Versioned receipts and rollback contain some failure modes. Longitudinal benefit, rare harms, live security and automated approval depend on later evidence. [Evaluation and threat model](04_EVALUATION_GOVERNANCE_AND_SECURITY.md) · [Resource plan](06_MVP_BLUEPRINT_AND_OBSERVABILITY.md#budget-and-resource-planning)

## Continuation when Stage 4 is commissioned

1. Read the Stage 3 overview and this handover, then the detailed contracts and [Stage 2 hypotheses](../Stage%202/06_STAGE_3_HANDOVER.md#ranked-hypotheses). Apply current project decisions, including abstention, failed-run learning and temporary human approval. Use the Stage 3 learning strategy names in manifests.
2. Compare practical workflow candidates against the table above and record the selected task and basis. Specify verifier behaviour and known failure modes. Plan data access, lineage, partitions, clean baseline and test execution separately.
3. Write a reproducible protocol with arm manifests, assignment, adjudication, minimum effect/regression constraints, repeats, cost envelope, stopping rules and evaluation reporting. Preserve the exact traces and version relationships that the design requires. Leave holdout outputs sequestered until measurement.
4. Record implementation requirements and what would count as an inconclusive or negative result. Commission the MVP build and any genuine inference separately according to the project roadmap.
