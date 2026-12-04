# Stage 4 · Budget and staged execution

All USD values are prospective API usage at documented Standard short-context pricing. Inference spend for this stage is **$0**. Qualification, actual provider revisions, account access, prices, tax, possible regional charges and quotas must be reconfirmed before a later run. A provider's account funding minimum and the experiment's measured usage are separate. [Model comparison](02_WORKFLOW_AND_MODEL_SELECTION.md)

## Rate and call assumptions

| Phase | Planning input / billed output | Hard input / billed output | Luna no-cache dollars per request |
|---|---:|---:|---:|
| Task, candidate, guardrail, holdout or recheck side | 1,900 / 400 | 2,600 / 900 | $0.000390 |
| Grounded executor or reviewer | 3,100 / 650 | 4,200 / 1,200 | $0.000635 |
| One-call answer and contribution | 2,800 / 800 | 4,200 / 1,500 | $0.000680 |
| Retained-state executor | 4,000 / 650 | 6,500 / 1,200 | $0.000725 |

Expected bill is `(ordinary × input rate + read × read rate + billed writes × write rate + billed output × output rate)/1,000,000`, with disjoint input categories. Reasoning tokens are part of billed output. Per-call conservative reservations use the largest applicable input price and token limits, including opaque reasoning transport and schema overhead. Planning quantities are estimates pending the capability pre-test. For Luna the short-context rates are $0.10 ordinary, $0.01 cache read, $0.125 30-minute cache write and $0.50 output per million. For GPT-5.4 mini use $0.75, $0.075 and $4.50 for ordinary, cached and output respectively, with ordinary input as the legacy-write bound. Use Standard, no 12-hour cache flag and no tool/service charges. An example cache mix assumes 25% of input is read and 10% written, with the rest ordinary. If queues fall below the provider's cache threshold or repetition is low, use the no-cache case. [Luna pricing](https://developers.openai.com/api/docs/models/gpt-6-luna) · [Mini pricing](https://developers.openai.com/api/docs/models/gpt-5.4-mini) · [Cache accounting](https://developers.openai.com/api/docs/guides/prompt-caching)

## A · Approximately $5 pilot

| Phase at maximum scheduled scope | Luna main route | Mini fallback route |
|---|---:|---:|
| Capability pre-test, same two models | 20 task + 20 reflection | 20 task + 20 reflection |
| Shared S0 / H1 source tasks | 16 | 12 |
| Grounded A and B jobs | 32 | 24 |
| Single-request combined mode | 8 | 2 |
| Retained reasoning, only if compatible | 8 | 0 |
| Initial development and regression incumbent vector | 20 | 20 |
| Candidate trials across 20 cases, includes later-rejected drafts | 48 × 20 = 960 | 26 × 20 = 520 |
| Fresh incumbent/candidate rechecks | 2 × 40 = 80 | 1 × 40 = 40 |
| Inheritance and final holdout, both sides | 8 + 24 | 8 + 24 |
| **Maximum nominal calls** | **1,196** | **690** |
| Eligible transport retry reserve (pre-test ≤4) | 120 | 69 |
| **Maximum attempts** | **1,316** | **759** |

One task execution per eligible candidate side and case in the first screen. One common initial baseline vector of 20 saves duplicate incumbent requests. Invalid or abstaining drafts receive no inference trials. Replay and rule matching add zero paid calls and reuse the tracked effects. One fresh recheck uses 20 incumbent + 20 trial task requests. Both routes reserve final paired holdout and inheritance, though these calls need not run when no candidate qualifies. No new generation is forced. Batch/hybrid, P1, shift, broad multi-generation comparisons and a model judge are outside this budget. P0 parity and the minimal defensive checks use stubs.

| Scenario | Planned no cache incl. 10% retries | Example cache mix | Conservative scheduled cap incl. retry reserve | Operator time |
|---|---:|---:|---:|---:|
| **A · Pilot, Luna** | **$0.43** | $0.38 | **$1.28** | 6–11 active hours, proposed cap 12 |
| **A · Pilot, mini** | **$1.76** | $1.59 | **$4.81** | 5–10 active hours, proposed cap 12 |
| **B · Minimum informative extension, Luna** | **$1.40** | $1.26 | **$4.04** | 29–60 hours including new corpus |
| **C1 · Powered H1, Luna rates** | **$30.15** | $27.21 | **$91.11** | Approximately 425–825 hours including new corpus |
| **C1 · Same design, pinned mini price sensitivity** | **$249.34** | $224.54 | **$703.35** | Similar human effort, contingent on comparative qualification |
| **C2 · Controlled H2, Luna rates** | **$11.86** | $10.70 | **$35.66** | Approximately 280–560 hours including new corpus |
| **C3 · Conditional longitudinal H7, Luna rates** | **$9.74** | $8.79 | **$27.67** | Substantial separate case preparation, at least 600 hours with dual manual annotation at planning rates |

Expected pilot calculations allow 28 Luna or 16 mini tested unique patches, one release recheck, full conditional follow-up, and the entire pre-test on both endpoints. Candidate rates are unknown. Both bounds include all permitted candidates and the full retry reserve, priced conservatively by phase. Four pre-test transport retries and at most one per slot. Failures and rejected trials are paid attempts. Cap input using verified provider token counts or a padded offline upper estimate, and output with the explicit API limit. No paid embedding, cloud database, model judging, external search or tools. A suitable local host with existing storage is assumed. Measure CPU/elapsed time and disk separately.

At planning usage, the incremental Luna trial side costs $0.00468 for 12 development tests and $0.00312 for eight guard tests. A fresh 20-case incumbent repeats those charges. A full fresh recheck costs $0.01560 across both sides, while 12 paired final holdout cases cost $0.00936. These are unit costs for task inference, before successful or rejected proposal review and the phase retry reserve.

For pilot labour, budget 2–3 hours for preflight and reference review including custodian time, about 3–5 hours for 20 pre-test reflections and up to 48 main drafts including labelling, about 0.5–1.5 hours for matching and approval, and 1–2 hours for monitoring and reporting. Count attending time and passive job time separately. A 2–8 second round trip with 1,196 sequential calls means 0.7–2.7 hours of pure service time before queues. Thus even a cheap high-volume all-candidate evaluation warrants a bounded asynchronous job scheduler and a pause point. Operator estimates are planning options for review, rather than payroll or budget authorisation.

## B · Minimum informative extension

Use 48 fresh paired traces over four independent banks. Assess 96 dispositions with two repeats ×20 cases per exact eligible patch. Plan for 63 patches, up to 96. Include four repeated incumbent banks (160 task calls), two blinded V0 no-change candidate controls per bank (320 task calls), and 24 paired final cases conditional on a preselected frozen comparison (48 calls). This consumes 3,096 planning task calls and 96 reflection calls, with 4,964 total attempts at the 100% candidate bound plus retry reserve. It informs bank variance, noise in benefit decisions, role direction, and a better calibration for C. It still cannot establish small effects across wordings. No approval from a no-change control.

The corpus adds 152 cases with two reviews at 4–8 minutes per case per reviewer, about 20–41 hours before reconciliation. Set time for acquisition and label review, task-running, verification and 63 candidate checks at 3–5 minutes each. A faster generation pipeline does not remove checking or lineage obligations.

### Deferred batch and summary unit costs

Use the following Luna no-cache planning values for a subsequent eight-slot comparison window. All systems pay $0.00312 for eight common task calls. These learner costs exclude candidate evaluation and review, which apply equally to the exact output patch once it is eligible. Meter actual token and elapsed time before choosing between alternatives.

| Additional phase | Planning estimate per window | Assumption |
|---|---:|---|
| Executor or reviewer grounded on each trace | $0.00508 | Eight separate grounded reflection requests. |
| Trace-rich batch optimisation | $0.00140 | One synthesis request using 10,000 input and 800 billed output tokens. |
| Executor summaries within task requests | $0.00099 | Eight outputs, each adding 240 input and 200 billed output tokens. Summaries precede external verification. |
| Grounded executor summaries after verification | $0.00508 | Eight separate requests at provisional reflection lengths. Record any lower output actually used. |
| Batch synthesis from summaries | $0.00078 | One request using 3,800 input and 800 billed output tokens. |
| Two bounded trace lookups for synthesis | $0.00010 | Local reads, no inference request. Estimate 1,000 additional input tokens within the synthesis cap. Record read and review time separately. |

A bounded synthesis call reserves up to $0.00210 at the 12,000 input and 1,200 billed output limits using the conservative cache-write rate. Price each repeat, rejected patch and late feedback. A competent batch can win on cost or usefulness, and the separate-summary hybrid can incur more calls than full-trace batch. Coverage, time to publish and output shape stay visible. Selective memory uses deterministic retrieval initially. At its 300-token cap, the Luna ordinary-input increment is $0.00003 per task before any change in generation cost. None of these additional learner arms draws from the pilot approval.

## C · Adequately powered H1 and separate controlled H2

**H1.** Size before pricing. Schedule 1,176 paired source traces over 49 blocks, each with 20 unique dev/guard cases and two baseline passes. Expect 1,529 screened patches at a 65% eligible-patch assumption, price up to all 2,352. Each gets 40 candidate task requests across two repeats. Include 49 blinded V0 controls (1,960 requests), two audited terminal systems on 100 cases if a fixed transfer comparison is possible (200 requests), and 2,352 reflection requests. Use 66,456 expected task calls, up to 99,376, and 111,901 total worst scheduled attempts including 10% retries rounded up. At 8 simultaneous task requests and 2–8 seconds observed per request, the expected usage including retries represents about 5–21 hours of service time before batching, dispatch limits, audits and queues. Run new pinned-model calibration if task capability or token consumption changes.

H1 requires 2,256 newly sourced or authored and dual-labelled cases including independent banks and terminal transfer. At 4–8 minutes per case per independent annotator, label time alone is 301–602 hours. Add acquisition, reconciliation and audit. Screening 1,529 proposals at 3–5 minutes each is 76–127 hours, plus 15–26 hours for a 20% second score, before reporting. The candidate rate, observed adjudication time and selected bank design dominate total cost. For an illustrative $40/operator-hour valuation, the all-in H1 labour range alone is roughly $17,000–$33,000. This valuation is optional and distinct from cash/API fees.

**H2.** Use 38 disjoint streams of 24 original executor traces plus 20-case banks and two repeated baseline vectors. Plan for 593 unique eligible drafts out of 912 executor dispositions, estimate 26,152 task plus 912 reflection requests, and bound at 43,807 attempts including retries. This is frozen policy replay with independent effect labels; it supplies no long-run adaptive outcome. If projected savings cannot justify labelling and review, limit claims to the pilot and defer the controlled H2 study or redesign and repower it before collection.

**Conditional H7 illustration.** For 38 paired trajectories use three 24-assignment windows per trajectory, 2,736 M reflection calls, and 24 independent terminal cases per trajectory with two repeats per version. A reusable 20-case bank per trajectory evaluates at most two eligible candidates per window using two repeats of both sides. The estimate assumes one candidate trial per window. Treat this as conditional sizing and cost for S0–M only. Other systems, true rare-harm rates and new tool costs need separate designs and budgets.

The Stage 3 $0.944 example used 100 shared source pairs and 20 edits on six paired cases at hypothetical $0.50/$2 rates. The addendum's approximately $11 tool-free example used 200 traces, 150 edits on ten pairs each, retries and a 100-case holdout. Its six-turn $79 case prices much more context and repeated tool calls. The present estimates change the workload, bank reuse, coverage, replication and prices. Costs share the same request-level accounting and cannot be used as alternative power estimates. [Stage 3 blueprint](../Stage%203/06_MVP_BLUEPRINT_AND_OBSERVABILITY.md#budget-and-resource-planning) · [December 1 addendum](../PROJECT_BRIEF.md#81-review-addendum-requirements-for-stages-4-to-6-added-1-december-2026) · [Reproduction utility](manifests/planning.py)

## Sequence, safeguards and decisions

1. Validate the corpus, offline parser and renderer. Prove request parity, negative paths, restore and spend controls using a stub in Stage 5. Build H1 first, then replay and governed release. Seal the instrumentation before authorising real calls.
2. In Stage 6, reconfirm rate, API access, custody, inference budget and reviewer. Pre-test both models, then freeze one. Start the pilot with the scheduled joint request. Collect sealed baseline traces and stop the extended candidate screen if there are fewer than two interpretable misses on distinct lineages. Complete and report the genuine smoke already exercised.
3. Execute grounded H1 pairs plus fixed alternate treatments if supported and affordable, capture all attempted results, and finish all core screens with reserve. Replay G1/G2. Recheck eligible exact edits with the frozen policy. Obtain genuine approval before publication and test inheritance and holdout after freeze.
4. Report before starting another run. A credible extension needs task competence, a working verifier and at least one useful or substantively diagnostic independently grounded draft, or clearly documented ambiguity that a new bank can resolve. H1 direction alone never forces validation. A larger commission requires a plausible practical effect and source, labelling and operator budget, including power recalculation.

**Before each call.** With a durable ledger, reserve the applicable upper charge and one attempt atomically. Reject reservations that exceed the approved USD ceiling, phase/call maxima or allocated follow-up reserve. Measure actual usage at the transport edge with retries disabled in the SDK. Verify service tier, region, cache treatment, effective tokenizer and output caps. Reconcile actual attempt usage with provider-reported totals and replace held amounts only with documented consumption. Persist attempt IDs across resume. A timeout or ambiguous send keeps the full reservation pending. Do not retry unknown billing until the send/billing status is reconciled or the reserve can cover both attempts and the operator documents a safe recovery. If provider runtime/price/limit metadata contradicts the bound, pause and update the next frozen block only after approval. Keep approved follow-up funds apart before optional retained requests.

**Pause.** Pause immediately on protected reference disclosure, unauthorised activation, compromised lineage, unauditable billing, unknown snapshot, or reference corruption. Also pause after three consecutive same-mode technical failures, >20% technical failures after at least 10 scheduled attempts in a phase, or 12 active operator hours. Investigate stubs, providers, parsing and administrative evidence as separate causes. A useful draft blocked by technical failure is unresolved until documented rerun or deviation. A verified harmful candidate does not publish and still counts as a finding.

**Stop and progression.** Proposed initial project envelope after Stage 4 is 20 active Stage 5 engineering hours plus 12 active Stage 6 operator hours and $5 paid API usage. Seek approval for any extension. Complete a genuine MVP smoke if competence and resources allow. A ceiling or failure of both candidate models is an instrument/model decision, a fully observable search with no useful results is a negative pilot yield, and neither establishes disproof. A controlled interval wholly within the practical equivalence margin can deprioritise a role mechanism. A gate that loses more than 20% of useful representatives or is too slow after well-labelled streams can lose independently. End the project only by user decision after the committed smoke or if scoped safety or access cannot be resolved within approved limits. Recommend ending if competent matched models show no meaningful learning value at sufficient precision, comparable alternatives achieve equal or better quality at lower measured cost, and no prespecified practical context justifies another test. One useful rule or an underpowered result cannot settle the full methodology. Commercial work remains deferred.
