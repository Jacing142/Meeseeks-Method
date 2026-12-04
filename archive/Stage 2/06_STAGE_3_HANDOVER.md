# 06 · Stage 3 handover

**Meeseeks Method · Stage 2 checkpoint · 29 November 2026**

[Feasibility](01_TECHNICAL_FEASIBILITY_REPORT.md) · [Alternatives](02_ALTERNATIVES_AND_TRADEOFFS.md) · [Operating economics](03_OPERATING_ECONOMICS.md) · [Workflow and integration](04_WORKFLOW_SUITABILITY_AND_INTEGRATION.md) · [Evidence](05_EVIDENCE_REGISTER.md)

## Executive summary

Stage 2 finds the lifecycle mechanically feasible and its practical advantage unresolved. The plausible case is a repeatable workflow with independently observed, correctable failures, trustworthy outcomes, affordable evaluation and sufficient eligible work after promotion. The strongest challenge is a reviewer or batch optimiser given the same evidence. A well-designed persistent agent can also preserve useful context with fresh task threads. The relevant differences are what survives a task, who identifies the improvement, what evidence admits an edit, and what operating costs follow. [Feasibility](01_TECHNICAL_FEASIBILITY_REPORT.md) · [Alternatives](02_ALTERNATIVES_AND_TRADEOFFS.md)

Stage 1B directly exercised deduplication, corroboration, regression gating, simulated approval, version inheritance and restore. Its 14 learning and 16 evaluation runs were scripted, and its 13 reported tests verify the harness. One conflicting rule reached two distinct groups and then failed covered regression checks. Separate reviewers could receive the same visible information as the prototype's reflecting executor. Adjacent research supports grounded and reusable learning on some tasks while showing deterioration under weak feedback and a gap between improvement during learning and improved performance on later tasks. [S2-01–S2-07](05_EVIDENCE_REGISTER.md#s2-01)

The planned MVP remains the means to test the claim. Stage 2 leaves the task, architecture, role of particular frameworks and model choice open. The later approximate $5 allowance concerns genuine inference when authorised. Stage 2 used source inspection and analytical models, with zero inference spending and no additional prototype trials. Stage 3 and later stages require separate commissions.

## Decisions to carry forward

- Treat Meeseeks as technical research. Commercial investigation follows only if the technical results justify it. Free and open-source integration is acceptable.
- Start a fresh logical instance from the approved creation definition for its agent type. Keep model weights fixed and prior full working contexts out of the next instance by default. Keep appropriately scoped diagnostics available for review.
- The executor independently chooses at most one addition, removal, modification or positive validation, or abstains. Learn from successes and failures. Consider quality, reliability, accuracy, cost, speed and other resource use.
- Keep proposals apart from the approved definition. Two supporting task runs with sufficiently independent underlying evidence is the configurable starting threshold. Human approval is initially required. Treat other promotion paths as comparison arms unless the user changes the decision.
- The actual MVP workflow is undecided. Preserve the intention to build and test an MVP even if Stage 2 is sceptical. Apply these current decisions where older documents leave choices pending or describe superseded priorities.

## Research completed and limits

| Priority | Findings carried forward | Main unresolved dependency |
|---|---|---|
| 1 · Fundamental mechanisms | Context policy can matter independently of identity. An executor's edge is plausibly timely or richer evidence and role framing. Change count, evidence independence and retention signals require separate definitions. | Proposal quality with genuine models and whether capturing rich traces erases any executor advantage. |
| 2 · Strong alternatives | Defined competent A, B, C and D, and comparison arms for direct testing, memory, human review and search. ERL supplies an adjacent example of weaker held-out results despite better source-task performance in the iterative variant. | Parity comparison and whole-system performance over time. |
| 3 · Stage 1B | Read the pinned code, artifacts and trace. Verified matching, stale-base behaviour, replay collapse, evaluation overhead and exact promotion/restore mechanics from recorded evidence. | Matching and admission quality on natural proposals, real reviewer workload and security outside the toy boundary. |
| 4 · Workflow suitability | Assessed recurrence, scope, headroom, outcome evidence, delay, reversibility and transfer across nine representative categories. | Actual candidate workflows, their task mix, independent cases and accessible outcomes. |
| 5 · Operating economics | Modelled total cost, expected harm, eligibility, longevity and release delays with sensitivity examples. | Values for costs, recurrence, human time, actual effect sizes and loss in incidents. |
| 6 · Reliability and security | Identified independent authority, evaluator integrity, privacy, concurrent publication, drift and rollback as distinct engineering concerns. | Representative coverage, monitored failure rates, scope of exposure and review capacity. |
| 7 · Build versus integrate | Verified public source paths and licence snapshots for Hermes, Letta, DSPy, LangGraph, CMM, ACE and related implementations. Compared independent, extension and composable paths. | Real environment fit and model/provider parity. Build and behavioural verification belong to a commissioned later stage. |
| 8 · Minimal commercial observations | Existing products already cover some skills, memory and update governance. Technical benefit and oversight costs will determine whether there is a narrower opportunity. | Market questions remain deferred. |

Stage 1's evidence that no examined system establishes the full combination remains a bounded prior-art finding. The publication and code audit supports real precedents. It supplies no novelty, safety or end-to-end performance verdict. Evidence grades and retrieval limits are in the register. [Stage 1 F029](../Stage%201/03_EVIDENCE_REGISTER.md#f029) · [Stage 2 evidence](05_EVIDENCE_REGISTER.md)

## Ranked hypotheses

Use these hypotheses to preserve the distinctions architecture must make observable. They name comparison directions and observable results. Stage 4 specifies the exact task, data splits, budgets, metrics and analysis before testing.

### H1 · Executor authorship improves proposal utility

**Support and challenge.** ERL and CRITIC establish that useful diagnostics can be derived from observed outcomes. ACE achieves gains with a separate reflector, and Stage 1B's visible evidence is replayable. Same-model self-preference provides a competing bias hypothesis. **Assumptions and confounds.** Distinguish continuation and replay, role wording, timing, feedback access, omitted tool state, model, inference and reviewer exposure to multiple cases. **Observable result.** More independently verified, useful candidates per task or comparable budget with matched evidence would support H1. Parity, weaker diagnoses or equal performance explained by richer inputs or more calls would weaken it. **Strongest comparison.** A same-model single-trace reviewer with equivalent evidence and resources. Compare with a trace-rich C for operating value. [S2-02–S2-06](05_EVIDENCE_REGISTER.md#s2-02) · [S2-24](05_EVIDENCE_REGISTER.md#s2-24)

### H2 · Independent corroboration pays for its delay

**Support and challenge.** Replay collapse strengthens evidence accounting, and CMM specifies recurrence-based selection. A wrong Stage 1B proposal cleared distinct-source corroboration. Correlated models and shared upstream data weaken evidence. **Assumptions and confounds.** Candidate pool, scope matching, case diversity, verifier strength, base rates, time windows, risk and release cadence matter. **Observable result.** Fewer harmful promotions or costly unnecessary checks, with comparable eventual benefits after delay, would support H2. Similar precision or fewer gains because the gate waits or misses rare fixes would weaken it. **Strongest comparison.** Same candidates, independent effect evaluation and human approval with and without the second support requirement, with other thresholds as separate arms. [S2-01](05_EVIDENCE_REGISTER.md#s2-01) · [S2-07](05_EVIDENCE_REGISTER.md#s2-07) · [S2-18](05_EVIDENCE_REGISTER.md#s2-18) · [Economics](03_OPERATING_ECONOMICS.md)

### H3 · A single conceptual contribution improves prioritisation and attribution

**Support and challenge.** ACE shows reasons to prefer explicit deltas to wholesale context rewrites. Neither that evidence nor Stage 1B isolates the number of proposals. Multi-edit fixes can be coherent, and a short change can affect many cases. **Assumptions and confounds.** Match reviewer capacity, proposal compute, scope and abstention. Keep coordinated edits that test one hypothesis together. **Observable result.** Higher validated improvement per unit of labour with more attributable effects and stable discovery would support H3. Useful ideas lost or delayed, or no gain at equal resources, would weaken it. **Strongest comparison.** At most one versus a bounded list, with abstention in both. [S2-23](05_EVIDENCE_REGISTER.md#s2-23) · [Incremental contributions](01_TECHNICAL_FEASIBILITY_REPORT.md#incremental-contributions-and-abstention)

### H4 · Abstention improves the proposal funnel

**Support and challenge.** Stage 1B exercises the no-op path. Selective prediction research shows a coverage–accuracy trade-off, and confidence can deteriorate under shift. A model might abstain on the highest-value rare case. **Assumptions and confounds.** Match the at-most-one policy otherwise, track whether feedback is observed and keep invalid and missing reflections separate. **Observable result.** Fewer bad proposals and less review while preserving useful discoveries would support H4. High apparent precision paired with reduced useful changes per total run would weaken it. **Strongest comparison.** Optional zero or one versus forced exactly one, with independent review sampled among abstentions. [S2-01](05_EVIDENCE_REGISTER.md#s2-01) · [S2-08](05_EVIDENCE_REGISTER.md#s2-08)

### H5 · Positive validation improves retention

**Support and challenge.** ExpeL and ACE recognise useful existing rules, and Stage 1B records validation separately. Reported use and success can reward prevalent rules or biased attributions. **Assumptions and confounds.** Compare decisions on pruning and conflict with access to the same outcomes, usage metadata, scopes and rule age. **Observable result.** More effective rules retained and fewer harmful or obsolete rules preserved, at comparable cost, would support H5. No improvement, or slower retirement after controlling for usage, would weaken it. **Strongest comparison.** Identical retention rules with and without explicit worker validation, complemented by scoped with/without-rule evidence. [S2-01](05_EVIDENCE_REGISTER.md#s2-01) · [Stage 1 F001–F003](../Stage%201/03_EVIDENCE_REGISTER.md#f001)

### H6 · Task reset and selective inheritance reduce harmful carryover

**Support and challenge.** Long-context and memory studies show real relevance and temporal-recall failures. Competent static and persistent agents can also reset task state, and selective memory can supply helpful continuity. **Assumptions and confounds.** Separate identity, visible context, allowed persistent state, permissions, recovery and model-service state. **Observable result.** Less irrelevant carryover or cross-scope exposure at comparable task success supports a specific context policy. Equivalent behaviour with matched state, or lost continuity exceeding benefits, would weaken a claim for the temporary lifecycle itself. **Strongest comparison.** Fresh and persistent identity under the same state policy, then approved-only versus selective recall under a common identity. [S2-13](05_EVIDENCE_REGISTER.md#s2-13) · [S2-24](05_EVIDENCE_REGISTER.md#s2-24)

### H7 · Cumulative learning improves total performance or cost

**Support and challenge.** ACE and ERL document some transfer. Both reveal conditions where gains are weak or additional costs matter. Stage 1B has no genuine operating-cost or learning rate estimate. **Assumptions and confounds.** Match or report initial tuning, feedback, compute, task mix, candidate quality and human labour. Include failed releases, benchmark reuse and general drift. **Observable result.** Sustained held-out gains and acceptable risk with favourable full-system cost or quality trade-offs would support H7. A transient improvement, cheaper parity from A/C/D, or rising harm or rework would weaken it. **Strongest comparison.** Full B over the same task stream against A, C and D, with cost-aware analysis. [S2-05–S2-06](05_EVIDENCE_REGISTER.md#s2-05) · [Operating economics](03_OPERATING_ECONOMICS.md)

### H8 · Useful lessons survive time and relevant shifts

**Support and challenge.** Some published skills transfer, while ERL's iterative result and SkillLearnBench show generalisation gaps or drift. A changed API or model can invalidate formerly sound procedures. **Assumptions and confounds.** Separate difficulty and workload changes from version effects, freeze an incumbent reference and account for expiry, retrieval and remaining headroom. **Observable result.** Predictable scope-limited retention and recoverable drift on independent later tasks would support H8. Gains disappearing under plausible changes, repeated rollback or a worsening cost curve would weaken it. **Strongest comparison.** B versus a maintained C or selective-memory D with equivalent review, plus a frozen approved-generation reference. [S2-05](05_EVIDENCE_REGISTER.md#s2-05) · [S2-22](05_EVIDENCE_REGISTER.md#s2-22) · [Stage 1 F034](../Stage%201/03_EVIDENCE_REGISTER.md#f034)

### H9 · Executions that fail supply actionable, transferable lessons

**Support and challenge.** ERL's failure-derived heuristics are useful in some settings. A wrong result pinpoints a mismatch, but interrupted runs can leave no attributable explanation and failure-only sampling can miss what successful variants did differently. **Assumptions and confounds.** Record failure phase, feedback quality, missingness, task difficulty, retries and proposal authorship. **Observable result.** Additional useful fixes attributable to grounded failure evidence, including well-characterised partial outcomes, support H9. Ideas based on unsupported causal stories, or equivalent value from ordinary diagnostics, weaken the stronger claim. **Strongest comparison.** Outcome-balanced synthesis and a reviewer using the same recorded failures. Keep learning from failures part of B. [S2-01](05_EVIDENCE_REGISTER.md#s2-01) · [S2-05](05_EVIDENCE_REGISTER.md#s2-05)

## Architecture questions for Stage 3

| Dimension | Choices to keep comparable and observable |
|---|---|
| Execution and evidence envelope | Define what constitutes the same logical run after interruption. Record inputs and roles, relevant tool artefacts, outcomes, review-time availability, resources, version and source fingerprints. Decide which fields can persist or be replayed. |
| Definition and mutable surface | Compare small structured rules, reusable skills and scoped retrieval. Define versioning, precedence, and the limits on a conceptual multi-edit candidate. Keep editable artefacts distinct from task contract, trusted tools, evaluator and permissions. |
| Evidence and matching | Model evidence origin, fingerprint and uncertain relatedness separately. Compare exact typed matching, human review of variants and optional semantic shortlisting. Preserve exact candidate text, applicable conditions, versions and rejected or stale outcomes. |
| Evaluation and approval | Represent links among base, patch, evidence, evaluator and decision. Decide authorised actors, independent verifiers, concurrency and conflict handling, safe restore and reconciliation of external actions. |
| Alternatives and instrumentation | Keep a way to replay one trace into a reviewer, let C see multiple traces within a known budget, and give D competent selective memory. Measure meaningful outcomes and total consumption using the same units. |
| Runtime and integration | Evaluate the independent, framework extension and composable paths using task requirements, setup friction, permissions, portability and the ability to hold confounds steady. Keep versions and state exportable. [Integration options](04_WORKFLOW_SUITABILITY_AND_INTEGRATION.md#integration-options) |

If commissioned, Stage 3 should specify these boundaries, a minimum reviewable change model and the interfaces needed to compare the key mechanisms. Assess existing free components against the requirements. Prioritise observable feedback, authentic evidence provenance and replayable authorship comparisons before advanced semantic matching or multi-type inheritance.

**Decisions needing user input.** Confirm the next commission and how experimental workflow selection should be made. Set acceptable data sensitivity, model/provider access and deployment or approval constraints for the eventual MVP. Any proposal to change the initial gate, mandatory human approval, frozen-weight scope, available funding or task-author role requires a user decision. Routine implementation trade-offs within the authorised stage can be documented at decision time.

**Defer to Stage 4.** Select and prepare the final experimental task and cases at the appropriate decision point. Define the full protocol, task stream, learning/development/holdout partitions, outcomes and allowable trade-offs, repeats, sample size, budgets, reliability criteria, stopping rules and analysis. Prioritise authorship at parity, corroboration beyond direct testing and full B versus strong comparators. Schedule the contribution-limit, abstention, validation, context and failure ablations according to available power and budget. Defer proof of long-run benefits, rare harms, cross-type expansion and commercial questions to evidence from later work.

## Repository map

| Location | Purpose |
|---|---|
| [Root README](../../README.md) · [Project brief](../PROJECT_BRIEF.md) · [Stage 1 prompt](../README.md#from-concept-to-experiment) | Original design, decision register and research questions. |
| [Stage 1 matrix](../Stage%201/01_COMPARISON_MATRIX.md) · [Report](../Stage%201/02_STAGE_1_RESEARCH_REPORT.md) · [Evidence](../Stage%201/03_EVIDENCE_REGISTER.md) · [Handover](../Stage%201/04_STAGE_2_HANDOVER.md) | Prior art, mechanisms, scope and existing `F` evidence identifiers. |
| [Stage 1B, pinned](../Stage%201B) · [Prototype branch](../Stage%201B) | Implementation, fixture, review logic, observations and raw traces used for the mechanics audit. |
| [Stage 2 evidence register](05_EVIDENCE_REGISTER.md) | `S2-01` through `S2-26` and links to the exact sources and their limits. |
