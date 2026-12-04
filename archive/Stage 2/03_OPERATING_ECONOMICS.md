# 03 · Operating economics

**Meeseeks Method · Stage 2 · 29 November 2026**

[Feasibility](01_TECHNICAL_FEASIBILITY_REPORT.md) · [Alternatives](02_ALTERNATIVES_AND_TRADEOFFS.md) · [Workflow and integration](04_WORKFLOW_SUITABILITY_AND_INTEGRATION.md) · [Evidence](05_EVIDENCE_REGISTER.md) · [Stage 3 handover](06_STAGE_3_HANDOVER.md)

Meeseeks can pay for itself only if enough future tasks benefit from accepted changes to cover learning, release and operating overhead. An improvement can justify higher inference cost when it reduces credible downstream rework or avoids costly mistakes. A rule that saves tokens can still have negative total value if it increases review or regression risk. Evaluate these quantities relative to a stated alternative for the same workload. [S2-10](05_EVIDENCE_REGISTER.md#s2-10) · [S2-25](05_EVIDENCE_REGISTER.md#s2-25)

## Cost accounting

| Cost or benefit | Unit and attribution |
|---|---|
| Task execution | Input, cached input, output and billed reasoning tokens as available, model or local runtime, calls, tool costs, retries, elapsed and user-visible latency. Count all tasks including failures, and isolate extra prompt tokens or calls attributable to the current release. |
| Outcome feedback | Check calls, computation, labels or expert minutes, delayed reconciliation and missing or erroneous feedback. Some task checks are shared with A, C and D. Charge the incremental part in comparisons. |
| Reflection and submission | Reflection input and output, replay of trace, model and tool calls, invalid outputs, retries, abstentions and interrupted runs. Measure per task and per useful candidate. |
| Recording, matching and corroboration | Write/read and storage, indexing or embedding costs, grouping, provenance, duplicate handling, semantic triage, operator adjudication and waiting time. Waiting may consume little compute while forgoing weeks of benefit. |
| Candidate evaluation | Preflight tests, incumbent and candidate rollouts, sampled repeats, evaluator computation and external tooling, targeted and broader regression checks, set creation, refresh, and review of test failure. Include rejected, stale, merged and neutral candidates. |
| Approval, definition and versions | Human reading, test interpretation and decisions, queue management, re-evaluating stale candidates, version storage, activation and release monitoring. Record time cost using a stated rate or report human minutes separately. |
| Operating the new version | Extra loaded instructions or retrieval and release instrumentation, cache effects, ongoing reflection while it runs, memory storage and maintenance, expiry, pruning and interactions with other rules. Include local acceleration, energy and maintenance when relevant. |
| Failed releases and remediation | Extra retries, escalations, harm per affected task, detection and operational downtime, rollback work, cleanup of external state, and evaluation before resuming. Use scenarios for rare high-impact events and report impact separately where averaging obscures it. |
| Quality and efficiency benefit | Avoided rework, errors, cost, latency and tools per eligible run. Derive monetary quality only from a defensible outcome such as validated rework avoided. Track accuracy, policy adherence and latency separately and avoid valuing the same saved minute twice. |

A learning-cycle total is the incremental cost of all task, reflection, matching, evaluation, release, operations and incident work minus verified quality or resource savings. One way to allocate discovery cost per accepted change is to divide the whole relevant cycle's cost by releases from that cycle. This includes rejected and never-corroborated work. If no change ships, the cycle still costs money and has zero attributable release benefit. At system scale, count each receipt and run once, and track effects of interacting edits rather than adding individual benefits mechanically. Use the same unit of review and labour across alternatives. [S2-10](05_EVIDENCE_REGISTER.md#s2-10) · [S2-11](05_EVIDENCE_REGISTER.md#s2-11)

**Observed reference points.** Stage 1B used 16 scripted evaluation executions on two candidates. Its first recorded reflection payload was 2,730 bytes versus 1,089 for the task, and the task payload grew by 109 bytes after promotion. The byte counts cannot be converted into reliable token bills. No genuine inference or actual human approval time was measured. In adjacent work, ERL's Appendix D reports a single Gaia2 evaluation at $21.40 including heuristic generation and retrieval versus $15.27 for ReAct, roughly 40% more API cost alongside an observed accuracy benefit in the paper's test setting. Caching reduced the cost impact of a much larger input-token load. Neither study prices a functioning Meeseeks workflow. [S2-01](05_EVIDENCE_REGISTER.md#s2-01) · [S2-05](05_EVIDENCE_REGISTER.md#s2-05)

## Break-even models

### A single durable improvement

Let *C* be the incremental cost of discovering, reviewing and releasing a change, including an allocation of unsuccessful attempts. Let *s* be the expected net benefit per eligible future task, after any task-level overhead, in the same currency units. If *s* is positive, break-even eligible tasks are approximately *C / s*. Later tasks outside the rule's scope do not earn *s*. For example, an illustrative $12 change netting $0.06 on each applicable task needs 200 such tasks under constant conditions. At 20 eligible tasks per week and seven weeks of remaining relevance, 140 tasks provide only $8.40. Include overhead on ineligible tasks in a wider model. [S2-25](05_EVIDENCE_REGISTER.md#s2-25)

### Uncertain quality, ongoing overhead and regressions

For a representative released candidate, use the following quantities. These are conditional on acceptance where a probability is involved. They can vary with the release rule, change type, workload and verifier.

| Input | Meaning |
|---|---|
| *L* | Allocated incremental discovery, candidate checks and promotion cost up to release, including abandoned candidates. |
| *M* | Total tasks after release while the change remains relevant, including inapplicable tasks. *fM* are eligible, with eligible fraction *f*. |
| *pᵍ*, *pʰ* | Probabilities that an accepted change is net beneficial or harmful for its intended population. The rest are neutral in this model. Use separate measurements and allow harmful subgroups even within a beneficial change in the actual ledger. |
| *s*, *v* | Resource savings and monetised task quality benefit per eligible task conditional on a beneficial release. Record quality separately if it has no credible valuation. |
| *g*, *d* | Fraction of the eligible horizon affected before detection and mitigation in a harmful release, and incremental harm per exposed task. If harm spreads outside the intended scope, count that exposure separately or expand the population. |
| *R*, *h* | One-time remediation cost if harmful, and incremental operating cost per total post-release task regardless of applicability. Attribute ongoing reflection and monitoring once across overlapping releases. |

With these simplifications, expected incremental value relative to the comparator is

```text
Value ≈ M × (f × [pᵍ × (s + v) − pʰ × g × d] − h) − L − pʰ × R
```

The quantity multiplying *M* is the margin per total task. If the margin is positive and reasonably constant, the break-even total is *(L + pʰR) / margin*. Multiply by *f* for the corresponding eligible count. A non-positive margin means more runs do not recover the costs under these assumptions. In practice changing eligibility, exposure, benefit and overhead are better modelled over time or by segment. A fixed number of harmful tasks before detection is an alternative to *gM*. Some policy or side-effect failures call for a separate acceptance constraint. [S2-25](05_EVIDENCE_REGISTER.md#s2-25)

### Delay and comparative value of the gate

If a problem remains relevant for *T* days after discovery, a change takes *t* days to release and total throughput is *λ* tasks per day, a constant-volume approximation is *M = λ × max(T − t, 0)*. Add feedback waiting, the time until the next independent matching proposal, evaluator latency and the approval queue to estimate *t*. With variable arrivals and changing relevance, sum eligible work over the remaining period and show a range. Continuing proposal costs during a longer wait can raise *L* as well. [S2-25](05_EVIDENCE_REGISTER.md#s2-25)

For a simplified corroboration estimate, given the first genuine proposal, let *r* be the chance that an independent eligible opportunity yields the matching proposal. With stationary independent opportunities, the wait for the second support averages *1/r* opportunities, and the chance of seeing that support in *n* opportunities is *1 − (1 − r)ⁿ*. At an illustrative 5% recurrence probability, the mean is 20 independent opportunities, with about a 40% chance within 10. Raising the threshold to three needs two additional supports and doubles the expected opportunity count in this model. Eligibility, actual recurrence, proposal extraction and correct matching all affect *r*. Common causes invalidate the independence simplification, and counts on this calculation do not substitute for evidence lineage. [S2-07](05_EVIDENCE_REGISTER.md#s2-07) · [S2-25](05_EVIDENCE_REGISTER.md#s2-25)

Compare the two-run gate with a direct-evaluation arm. Its incremental value is the regression and incident loss avoided, plus evaluations and distracting reviews screened out, minus extra matching effort, forgone gains during delay, and useful changes that never reach release. Cheap, high-coverage tests reduce the value of screening before evaluation. Expensive or weak tests make recurrence more attractive for prioritisation while leaving independent effect measurement important. A reviewer can evaluate delayed and missed value by tracking promising single-run observations and their later disposition. [Alternatives](02_ALTERNATIVES_AND_TRADEOFFS.md#other-comparisons-that-isolate-a-mechanism)

## Illustrative scenarios and sensitivity

All dollar amounts and parameter values below are invented to show how the calculation behaves. They are neither quotes nor measured project outcomes.

**Illustrative candidate funnel.** Assume 200 task reflections at $0.004 each ($0.80), four groups to record and match at $0.10 each ($0.40), 16 candidate-check executions at $0.025 each ($0.40), 12 operator minutes at $45 per hour ($9), and $1.40 allocated to release work and verifier upkeep. Total *L* is $12 for a cycle with one successful release. The review cost dominates even when the model calls look cheap.

**Base case.** Assume 40 tasks per day, 30 days of relevance from discovery, five days to release, and 40% applicability. The horizon has 1,000 total tasks and 400 eligible. Use 80% beneficial, 10% harmful and 10% neutral releases. A beneficial change saves $0.03 in resources and yields $0.07 of independently valued quality per eligible task. A harmful change affects 25% of the eligible horizon at $0.30 per exposed task and costs $8 to remediate. The post-release cost is $0.005 per total task. Under these assumptions the margin is about $0.024 per total task. Break-even is around 530 total tasks, about 210 eligible. Expected value across the 1,000 tasks is about $11.

| Change to the base case | Break-even total tasks, approximate | Expected value within the remaining horizon, approximate |
|---|---:|---:|
| Base case | 530 | +$11 |
| Release takes 20 days and leaves only 400 tasks. Hold discovery cost constant to isolate lost time. | 530 | −$3 |
| Just 10% of 1,000 tasks are eligible. | 5,700 | −$11 |
| Count the $0.03 resource saving and assign no monetary value to quality. | 8,000 | −$11 |
| Beneficial and harmful release probabilities are 60% and 25%, with 15% neutral. | 1,200 | −$3 |
| The review time doubles to 24 minutes. All other costs and values stay constant. | 910 | +$2 |
| Incremental per-task overhead rises to $0.03. | No break-even under the model | −$14 |

The most important sensitivities are usually the share of eligible future runs, delay relative to a rule's useful life, reviewer work per candidate and the effect on costly failure modes. An obvious repeated fix can quickly saturate, leaving only harder cases and a recurring reflection bill. If the arrival rate of candidates multiplied by review minutes exceeds available review capacity, the queue expands and the base-case approval delay ceases to apply. Batch review and scoped retrieval have their own delay, maintenance and compute costs. Compare actual deployments before attributing an advantage to either architecture. [Alternatives](02_ALTERNATIVES_AND_TRADEOFFS.md) · [S2-05](05_EVIDENCE_REGISTER.md#s2-05)

## What the later experiment needs to measure

- **Opportunity and effect** include independent cases per time period, eligible mix, repeatable baseline errors, loss or gain by task segment, net calls or time saved, and whether benefits persist as the workload changes.
- **Inference and operations** include input, cached and output tokens, actual spend or local compute per stage, latency distribution, baseline/candidate rollout costs, retried jobs, loaded context and tool units. Tag by run, parent evidence, arm and version.
- **Candidate funnel** includes abstentions, invalid outputs, duplicates, confirmed and missed matches, candidates screened out, evaluated, approved, actually helpful or harmful, and time and human minutes at each step.
- **Releases and incidents** include tests and verifier upkeep, stale work and rebases, detection lag, blast radius, accidental side effects, recovery time and changes that become obsolete.
- **Baseline attribution** includes initial tuning, ordinary monitoring, alternative optimisation and review costs. Use both task-matched and budget-aware views. Record uncertainty and sensitivity separate from raw data.

The user has reserved approximately $5 for genuine inference at a later stage, subject to the later commission. A small inference budget can expose instrumentation and early candidate behaviour. It cannot by itself establish long-run net returns, rare-event rates or realistic human oversight costs. Stage 2 incurred no inference spend. [Stage 3 handover](06_STAGE_3_HANDOVER.md)
