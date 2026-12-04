# Meeseeks Method — Project Brief and Continuation Guide

**Status (updated 1 December 2026):** Stages 1, 1B, 2 and 3 are complete and merged to main. Next is Stage 4 (evaluation dataset and experimental methodology). Read §8.1 before starting Stage 4, 5 or 6.  
**Baseline date:** 29 November 2026. The rest of this brief records the baseline unless marked as updated.  
**Purpose:** Preserve the project context, decisions, hypotheses and roadmap so a new GenAI assistant or collaborator can continue without access to previous conversations.

## 1. Executive summary

Meeseeks is a proposed methodology for building and operating temporary AI agents whose experiences improve the shared definition used to create future agents of the same type. Each agent starts with fresh task context, performs a task, reflects on success or failure, selects one high-confidence contribution, and then terminates. Accepted contributions persist in the shared creation folder; the individual execution context does not persist as the next agent's working context.

The aim is to test whether this combination of lifecycle, selective inheritance and autonomous incremental improvement yields superior long-term performance, cost, reliability and maintainability relative to existing approaches. It is not assumed to be novel or superior. The project proceeds from methodology research to experimentation, and then, if justified, to a reusable framework and a commercially useful product. A negative finding is acceptable. A controlled MVP and empirical test are intended even if initial research is pessimistic.

## 2. Working definition and classification

Meeseeks is best described provisionally as a **self-improving agent architecture and lifecycle methodology**, not a new machine-learning algorithm. It may overlap with continual learning, experience-based adaptation, prompt optimisation, memory systems, program optimisation and software engineering practices. Those relationships require verification in Stage 1.

The initial system improves artefacts surrounding an existing model. Changing model weights, fine-tuning or training models is outside the initial implementation scope. These may be researched as clearly separated future extensions, not as requirements or evidence that the core method works.

### Core lifecycle

1. Instantiate a fresh agent from the currently approved version of a creation folder for its agent type.
2. Give it the task and whatever task-specific data or tools are necessary.
3. Execute the task, recording appropriate outcomes and feedback where available.
4. Reflect on both successful and failed executions. If an execution crashes or is interrupted, investigate how the surrounding system could recover useful failure evidence without pretending the agent completed reflection.
5. Independently identify the highest-value, highest-confidence contribution: add, remove, replace, optimise or validate something that already works. Consider quality, reliability, cost, speed and resources together.
6. Record the contribution in the pending-proposals mechanism. Do not promote unverified task content or arbitrary agent-generated changes directly to the active definition.
7. Require corroboration from at least two separate task runs before applying a proposed change under the initial design. Additional evaluation, security checks and approval may be necessary. Agreement alone is not proof of correctness or safety.
8. Terminate the individual agent. Its raw execution context is not carried forward as the next agent's prompt. Diagnostic records may be retained separately, subject to privacy and retention rules.
9. Future agents of the same type are instantiated using the latest accepted version of the creation folder.

The individual agent is disposable; its selected, accepted learning is not. Termination here refers to the end of the logical task-scoped agent instance, not necessarily shutting down a model server, creating a new model, or starting a new operating-system process. Those implementation choices are open.

### Shared creation folder and pending proposals

The creation folder is a conceptual, reusable agent definition. It may eventually be implemented with files, a database, a registry or another mechanism. The initial name should not constrain the architecture. Possible contents include instructions, operating rules, reusable knowledge, workflows, tool definitions/configurations and other artefacts. What agents may modify, under which permissions, is an open design question. The active folder is distinct from the untrusted or not-yet-approved proposal area and from task logs.

Long term, multiple specialised agent types should support different tasks. Their learning should not indiscriminately propagate to unrelated types. Whether agent types share a parent definition, inherit selectively, branch or remain independent is unresolved. A company research agent is a candidate experimental subject, not a committed choice.

## 3. Decision register

| ID | Status | Decision or hypothesis |
|---|---|---|
| D01 | Core definition | Temporary task-specific agents start fresh and terminate after the execution/reflection lifecycle. |
| D02 | Core definition | Future agents inherit the approved, evolving creation folder associated with their agent type, rather than the previous agent's complete working context. |
| D03 | Core definition | The executing agent independently chooses its own contribution; the long-term intent is agent-driven updates, not merely human prompt editing. |
| D04 | Initial design | Each run targets one highest-value, highest-confidence contribution, including positive validation of an existing rule. Whether to permit explicit abstention (at most one rather than exactly one), and how validation votes are represented, remain open. |
| D05 | User decision for initial design | At least two separate task runs must support a proposed change before it is applied. Multiple reviewers of the same execution do not satisfy the requirement. Keep pending proposals separate from approved instructions. Treat alternative thresholds/mechanisms as research and experimental comparisons, not as an unapproved replacement of this decision. |
| D06 | User decision | Reflection is important after failures as well as successes. |
| D07 | User decision | Agents should consider efficiency, cost, time and resource use alongside quality and reliability when choosing improvements. |
| D08 | User decision | Specialised agent types for different tasks are a long-term objective; exact taxonomy and inheritance are open. |
| D09 | User decision | Human-in-the-loop approval is acceptable initially; automated evaluation is compatible with the concept. The long-term goal is independent agent selection and updating, with necessary safeguards. |
| D10 | User decision | If temporary agents provide no defensible advantage over appropriate persistent alternatives, the central concept may fail. Literature alone is not sufficient to conclude this; implement and experiment. |
| D11 | Scope decision | Model weights are out of scope for the initial implementation; research possible future extensions separately. |
| D12 | User decision | Commission Stage 1 only now. No target to finish later stages within the remaining allowance; review Stage 1 and then decide whether to continue or wait. |
| D13 | User decision | All prior-art citations mentioned in the chat are leads, not established findings. Verify them in Stage 1. No research has been commissioned as part of this brief. |
| D14 | User decision | The ambition is methodology → reusable framework → product, progressively. Commercial viability and near-term cash income matter more than a speculative venture-scale outcome. |
| D15 | User decision | Build and test an MVP even if the literature is pessimistic. Later framework/product development depends on results. |
| D16 | Open decision | Optional early exploratory prototype after Stage 1, before full feasibility/architecture/evaluation work. User has not approved or rejected it yet. *(Update 1 Dec 2026: carried out as Stage 1B.)* |
| D17 | Pending user confirmation (added 1 Dec 2026) | Abstention is allowed: each run makes at most one contribution and may abstain. Stage 1B onwards treat this as a user decision; the baseline brief records it as open under D04. Confirm before Stage 4 relies on it. |
| D18 | Pending user confirmation (added 1 Dec 2026) | Commercial investigation is deferred until technical results justify it (Stage 2 handover). This shifts the emphasis of D14. Confirm before Stage 4 relies on it. |

The single-change principle, multi-run corroboration and positive validation are important initial design features to research and test. Do not assume every mechanism is individually necessary or sufficient. Distinguish testing an alternative from silently changing the agreed design.

## 4. Research hypotheses and counterarguments

**Central research question:** Can disposable, task-specific agents that independently contribute selective updates to a shared creation definition achieve measurable, cumulative performance improvements relative to strong existing agent architectures, at acceptable cost, reliability and security?

| Hypothesis | Counterargument / alternative explanation |
|---|---|
| Output quality improves over successive runs. | The system may reinforce errors, learn overly specific rules, plateau, oscillate or deteriorate. |
| Fresh task context helps reduce accumulated noise and token cost. | Well-designed conventional agents already start fresh or retrieve selectively. Reflection, corroboration, evaluation and a growing creation folder can outweigh savings. |
| Selective inheritance reduces unwanted contextual bias. | Bias can instead be embedded in the approved folder, becoming more influential across future runs. |
| Small changes reduce regression risk and simplify attribution. | Even a small instruction change can have broad unintended effects; many interacting changes can obscure attribution. |
| Agreement across different runs reduces noise. | The same model, tools, sources or task distribution can produce correlated errors across runs; repeated support is not independent proof. |
| Learning from failures and successes produces durable, useful knowledge. | Self-judgment is unreliable without feedback; successful outcomes can be misattributed; useful exceptions can become harmful universal rules. |
| Positive validation protects effective behaviours. | Validation can reinforce bad rules or make the system excessively resistant to change. Confidence/usage records need a defined meaning and mechanism. |
| Autonomous updates reduce manual maintenance. | Security review, evaluator maintenance, conflict resolution and operational governance may increase work. |
| Selective learning scales across future agents. | Concurrency, divergent specialisations and cross-task variation may cause conflicts, negative transfer and fragmentation. |
| The system continues to improve economically over time. | Gains may diminish, older rules may become obsolete, and the cost of learning may exceed the benefit. |

None of these advantages is established. In particular, a clean context is not by itself distinctive; compare against competent fresh-context alternatives. Measure total system cost, not just the input tokens of the execution step.

## 5. Research and design questions

### 5.1 Feedback and evaluation

- What external or independently grounded signals can an agent use: automated tests, verified answers, user ratings, human review, downstream outcome data, peer evaluation, task-specific metrics or tool execution results?
- How reliable are these signals, separately and in combination? When are LLM judges biased or poorly calibrated? How should missing, delayed, noisy or contradictory feedback be handled?
- How can failures be captured, including aborted executions? How should subjective quality tasks be evaluated?
- How can the system distinguish a genuinely reusable lesson from a coincidental correlation, a task-specific trick or a misleading self-assessment?

### 5.2 Security, poisoning and governance

- Untrusted web pages, documents, tool outputs and task inputs can contain injected instructions. A malicious or misleading lesson persisted in a shared definition could affect every future agent of that type. Investigate indirect prompt injection, persistent memory poisoning, shared-state poisoning, malicious proposals, supply-chain and tool-permission risks.
- Keep active definitions, pending proposals, untrusted evidence and task logs separate. Research provenance, input sanitisation/validation, instruction/data boundaries, least privilege, approval, testing, auditability and rollback. Repeated agreement is not a security control by itself.
- Investigate confidentiality, personal information retention, tenant isolation and cross-user leakage where relevant. Consider denial of service via proposal spam, and prevent an agent from escalating its own privileges or changing the gates that evaluate its proposals.
- Determine what changes can be safely automated versus what requires stronger evidence or human approval. Do not treat all editable artefacts as equally safe.

### 5.3 Proposals, corroboration and positive validation

- How should equivalent proposals be matched despite wording differences? How should evidence and version provenance be recorded?
- Should agents see pending proposals before generating their own contribution? Exposure may anchor them and undermine independent corroboration. Study independent generation followed by matching as one candidate, not a selected architecture.
- Can different task runs provide sufficient diversity? How do we handle correlated evidence, rare discoveries, conflicting votes, stale proposals or urgent corrections? Any exception to the initial two-run rule requires an explicit decision.
- How should confirmations be recorded without adding repetitive instruction text? Candidates include per-rule confidence, usage or validation counts, linked outcome evidence or separate metadata. These are not selected mechanisms.
- Should abstention be allowed when no credible update exists? Would mandatory contributions generate unnecessary noise? How should validation, deletion, replacement and consolidation count towards the one-contribution limit?

### 5.4 Context, retention and generalisation

- What belongs in the active definition versus external memory or task logs? What is retrieved for a particular task, and what is always included?
- How do we limit context growth, contradictions, redundant rules, stale knowledge and losses from over-aggressive compression? Study pruning, consolidation, replacement and selective retrieval.
- How should lessons express their applicability, exceptions and confidence? Determine whether a lesson is universal, task-type specific, conditional or too narrow to preserve.
- Investigate convergence, diminishing returns, oscillation, long-term drift, transfer to other models/providers and negative transfer between agent types. Do not assume more generations always mean better performance.

### 5.5 Operations and economics

- What artefacts may agents modify: instructions, knowledge, workflows, tools, code, model selection? Determine modification permissions and risk levels later.
- How should changes be versioned, attributed, tested, rolled back and reconciled when concurrent runs use different versions?
- Compare the full lifecycle costs: execution, reflection, proposal processing, corroboration, evaluation, storage, governance and maintenance. Evaluate amortisation across repeated tasks and the point at which improvement pays for itself, if any.
- Is a proposed framework useful for repeatable enterprise workflows or other narrowly scoped problems? Who would pay, for what outcome, and what alternatives are already available? Early commercial feasibility should focus on realistic income opportunities rather than speculative market size.

## 6. Experimental principles (for later stages)

Stage 1 researches evidence and comparison designs; it does not select or execute an experiment.

At minimum, formal testing should compare:

| Baseline | Purpose |
|---|---|
| A. Static fresh-context agent | Isolate the benefit of learning over an otherwise competent, fixed agent. |
| B. Meeseeks | Test the proposed per-run contribution and selective, corroborated inheritance lifecycle. |
| C. Batch optimiser | Test whether reviewing multiple runs and making periodic updates is more efficient or reliable than per-run learning. Potentially a strong competitor; exact implementations must be verified and chosen later. |
| D. Persistent agent with well-designed memory | Test whether the temporary lifecycle and inheritance provide benefits over a competent persistent alternative, not an artificially overloaded conversation. |

Keep task access, tools, model capabilities, feedback and cost constraints comparable where feasible. Use both matched-task and cost-aware comparisons when appropriate; report unequal resource budgets rather than concealing them. Distinguish the per-run learning mechanism from the timing of actual accepted changes under multi-run corroboration.

### Evaluation design requirements

- Establish a version-zero baseline and version every accepted change with provenance. A version-control system such as Git is a candidate, not a selected stack.
- Build evaluation data deliberately. Separate learning/feedback tasks, development/regression tests and held-out evaluation tasks so repeated optimisation does not contaminate final measurement. A repeatedly reused fixed regression suite is useful but insufficient as the sole final test.
- Test diverse representative tasks, repeat runs where practical, control or record stochastic variation and external data changes, and document failures, exclusions and costs. Avoid reporting anecdotal wins as proof.
- Measure task quality, success rate, regression rate, reliability, latency, full-system cost, token usage, context growth, security failures, human maintenance and performance trends over successive versions. Define task-specific metrics and trade-offs before formal testing.
- Conduct ablation studies where feasible: remove or vary the temporary lifecycle, shared learning, self-directed reflection, single-change constraint, multi-run corroboration and positive validation to determine which components matter. Keep experiments scoped; not all combinations need to be tested at once.
- Establish minimum meaningful improvement, acceptable cost and safety thresholds, uncertainty reporting and stopping criteria during Stage 4. Do not invent thresholds before selecting a task and evaluation protocol.
- A failed experiment is informative. Distinguish failure of a particular implementation from evidence against the underlying methodology. Do not claim universal superiority from a single use case.

## 7. Optional exploratory prototype (decision pending)

After Stage 1, a small disposable prototype could be built before detailed feasibility and architecture work. The suggested starting point is a Markdown-based instructions folder under version control, an end-of-run reflection step proposing one edit, removal or validation, a separate pending-proposals record and a small set of 10–20 fixed tasks at an initial and later generation. Use the agreed corroboration concept or explicitly label an isolated component test if it is omitted.

**Advantages:** fast exposure to implementation problems, real observations for later research, low initial complexity, less risk of excessive theoretical planning.

**Disadvantages:** anchoring to a weak design, duplicating existing work, misleading results from small or contaminated samples, time spent on throwaway code, inability to demonstrate long-term performance.

Purpose: feasibility learning and debugging, not validation of the overall methodology. The formal evaluation design, controlled MVP and comparative experiments still follow. The user has not yet decided whether to do this; do not commence it automatically.

## 8. Stage roadmap and deliverables

| Stage | Focus | Deliverable / gate |
|---|---|---|
| 0 | Concept definition | This brief, public README and Stage 1 prompt. |
| 1 | Existing landscape, prior art and evidence | Comparative research report, component/combination matrix, opposing evidence, feedback/security findings, commercial/open-source landscape, evidence register, gaps and Stage 2 handover. Stop and review. |
| 1B (optional) | Exploratory prototype | Small throwaway prototype and observation log. Requires separate user decision after Stage 1. |
| 2 | Critical analysis, feasibility and preliminary commercial viability | Balanced feasibility assessment, alternative approaches, practical risks and opportunities, realistic near-term income hypotheses and recommended directions to test. Pessimistic findings do not automatically cancel the MVP. |
| 3 | Architecture and design | Design options and trade-offs, proposed architecture, data flows, permissions, versioning, proposal lifecycle, feedback and evaluation interfaces; no assumption that a particular stack wins. |
| 4 | Evaluation dataset and experimental methodology | Task selection, datasets/splits, baselines, metrics, cost controls, tests, ablations, thresholds, reproducible experimental protocol. |
| 5 | Controlled MVP | Minimal working implementation, documented setup, test and security controls, reproducible runs. |
| 6 | Experimentation and validation | Comparative results, cost/quality trends, ablations, regression/security findings, uncertainty, failures and reproducibility materials. |
| 7 | Methodology refinement and conclusions | Evidence-based conclusions: retain, revise or reject principles; document limitations and unresolved questions. |
| 8 | Framework development | Reusable software and documentation for integrating the validated approach, contingent on evidence. |
| 9 | Commercial product development | Specific customer/use-case validation, commercial model and implementation if justified; contingent on technical and commercial evidence. |

The stages are sequential decision points, not a rigid waterfall: experimental findings may send the project back to earlier stages. Only Stage 1 is currently authorised. Do not assume the remaining subscription allowance maps to a specific amount of work. Do not auto-start the next stage or claim to know the remaining allowance.

### 8.1 Review addendum: requirements for Stages 4 to 6 (added 1 December 2026)

A review of Stages 0 to 3 found nothing that blocks Stage 4. It did find design questions that testing cannot settle afterwards. If they are left open, an experiment can run and still produce no usable answer. The stage that owns each item must address it explicitly and record its decision.

**Stage 4 (protocol) must decide and record:**

1. **Task and model.** One concrete task with legitimately usable data, and one model. Check the model's deprecation schedule before committing. State all results as "for this model and task".
2. **One primary metric per experiment.** Pre-register it with its test. Label every other metric exploratory. There are nine hypotheses and many metrics, so unregistered comparisons will produce chance findings.
3. **Definition of a "useful proposal"** (the H1 outcome). For example: the measured effect of the exact patch on held-out cases, plus a blinded grounding rubric. Name who or what scores it.
4. **Sample size from a power calculation, then the budget from the sample size.** Not the reverse. For illustration, a 20% vs 30% useful-proposal rate needs about 290 traces per arm (two-sided α = 0.05, 80% power, unpaired). The Stage 3 cost example (100 comparisons) is underpowered for anything but large effects.
   - A rebuilt estimate covers 200 traces, 150 candidates × 10 paired cases × 2 sides, 10% retries and a 100-case holdout, with no caching. It gives about $11 for a small tool-free task and about $79 for a modest six-turn agentic task at the repo's hypothetical $0.50 / $2 per million tokens. At ten times those rates the figures are about $105 and $788.
   - If the ~$5 allowance cannot fund the required sample, say so and choose: a cheaper task, local inference (with its speed and quality limits), or a larger budget.
5. **Feedback level given to reflection.** Choose binary pass/fail, a diagnostic, or the full expected answer, and fix it per comparison. The Stage 1B checker passes the full expected answer, which inflates proposal quality relative to realistic signals.
6. **Model capability pre-test.** Run two or three candidate models on about 10 real traces and compare valid-proposal rates before committing. A model that mostly abstains or returns invalid output would test the model, not the mechanism.
7. **Blinding.** Strip arm labels (executor vs reviewer, etc.) before any human matching, grounding judgement, scoring or approval. The same person designs, adjudicates and approves, so unblinded judgement can decide H1 and H2.
8. **At least two reflection-prompt wordings per arm.** Report an executor vs reviewer difference only if it holds across both wordings.
9. **An executor-with-retained-reasoning arm.** The Stage 3 parity design gives executor and reviewer identical visible bytes, so H1 then tests prompt wording only. Where the API allows a continuation to carry the model's own reasoning items, add an arm where the executor keeps them and the reviewer does not. That is the only genuine information asymmetry available.
10. **Operator hours.** Estimate human time per protocol (matching, scoring, approvals) and count it in the budget. As a guide, 150 candidates at 3 to 5 minutes each is 7.5 to 12.5 hours.
11. **Data permissions.** If any client, employer or other non-public material is used, record the permission, retention and provider-transfer terms in the manifest. Otherwise use public or synthetic data.
12. **Project-level stop rule.** Set maximum hours, maximum spend, and the result that ends the project. D15 is satisfied by a minimal MVP smoke run, so stopping after it is a valid outcome.

**Stage 5 (MVP build) must:**

1. **Build the H1 slice first:** task runner, executor and reviewer reflection roles, scoring and cost ledger. Add gate, batch and memory arms afterwards.
2. **Require a measured benefit before release.** The Stage 1B gate (`review.py`, `passed`) approves edits with no behavioural effect, because it checks only "no regressions and any success". Require at least one improvement on targeted cases, or a measured efficiency gain.
3. **Detect near-duplicate inputs** rather than trusting declared origin labels. In Stage 1B, two packets differing by one value but carrying different labels counted as two independent evidence groups.
4. **Give truncation its own status.** A cut-off model output (for example an Ollama `done_reason` of "length") must not be logged as the model's own invalid reflection. Size context and output limits from real trace lengths.
5. **Record sampling settings as a deliberate variable,** and treat support from the same model as correlated (common-mode) in analysis.
6. **Track additions vs removals and modifications,** and loaded rule tokens, for every generation from the first run.
7. **Optional:** let pending support survive releases that do not touch the same rule. Currently every release makes all pending candidates stale.

**Stage 6 (results) should check for and report:**

- Parity between executor and reviewer, and whether it holds across prompt wordings.
- How often the two-run gate actually fires. Exact-text matching and staleness on every release may leave few or no admitted candidates.
- Whether the comparator systems (memory, skills, batch optimisers) have improved since the design, and the comparator versions used.

**Housekeeping completed with this addendum:**

- README status and hypothesis wording updated.
- Stray `Stage 1/test` file removed.
- D17 and D18 added to the decision register, pending confirmation.
- The citation spot-check of ACE, ERL, CMM, SkillLearnBench and ExpeL against primary sources is still outstanding.

## 9. Stage 1 scope and priorities

See [the Stage 1 research prompt](README.md#from-concept-to-experiment) for the executable brief. Research in this priority order, saving evidence and findings incrementally:

1. Comparison matrix: which mechanisms individually exist and whether the particular Meeseeks combination exists (including disposable agents, fresh context, shared definition, autonomous single contribution, multi-run agreement and positive validation).
2. Opposing evidence: negative results, failures, criticisms and limitations, including drift, context growth/compression, poisoning, weak self-evaluation and correlated errors.
3. Feedback and security: how existing approaches determine what is useful, valid and safe to inherit; pruning and learning mechanisms as they relate to these concerns.
4. Commercial and open-source landscape: practical systems, implementations, maturity, differentiation and documented capabilities.
5. Historical foundations and broader engineering practice: only as useful to the central question.

The earlier chat mentioned the following **unverified leads**. They are not established findings, and even the titles, identifiers and relevance must be checked against the primary sources:

- ExpeL — https://arxiv.org/abs/2308.10144
- Agentic Context Engineering (ACE) — https://arxiv.org/abs/2510.04618
- Darwin Gödel Machine — https://arxiv.org/abs/2505.22954
- Experiential Reflective Learning — https://arxiv.org/abs/2603.24639
- DSPy and batch optimisation — search and verify the relevant primary research/documentation.

Claims about ACE's terminology (e.g. context collapse or brevity bias), the typical context lifecycle of existing agents, and the comparative merits of batch optimisation were also raised in the discussion. Treat them as propositions to verify, not established results. Do not restrict the search to these leads or assume they are the closest prior art.

## 10. Continuation instructions for a new GenAI assistant

- Read this brief and the latest stage outputs before continuing. Use the decision register as the current source of truth; preserve the distinction between user decisions, initial hypotheses, open questions and empirical findings.
- Do not assume novelty, technical superiority, cost savings, security or commercial viability. Seek strong evidence both for and against, and clearly separate direct evidence, analogy, theoretical reasoning, commercial claims and unverified leads.
- Do not treat discussion, literature or a quick prototype as conclusive empirical validation of Meeseeks. The user wants implementation and controlled experimentation regardless of pessimistic literature.
- Do not prematurely choose a stack, use case, folder format, model, evaluation mechanism or architecture. Treat all examples in this brief as candidates unless explicitly approved.
- At each stage, maintain an evidence/decision register as relevant, record open questions and limitations, and create a self-contained handover. Update the brief or create a versioned addendum when actual decisions change; do not rewrite past decisions as if they were never made.
- Prioritise durable deliverables, save incremental progress when working in a supported workspace, and stop at the commissioned stage boundary. If interrupted, leave the next assistant an exact account of completed work, remaining work and source pointers.
- Do not build, deploy, contact customers, modify a repository or run experiments without the relevant stage being commissioned. The README is drafted for a future repository; no repository has been created or edited by preparing these files.

**Next action (updated 1 December 2026):** Confirm D17 and D18, then commission Stage 4 using the Stage 3 handover and §8.1. *(Baseline next action: run the Stage 1 prompt, review the deliverables and actual allowance, then decide whether to commission Stage 1B, Stage 2 or pause.)*
