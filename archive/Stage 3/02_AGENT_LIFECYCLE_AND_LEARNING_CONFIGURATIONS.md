# 02 · Agent lifecycle and learning configurations

[Overview](01_ARCHITECTURE_OVERVIEW.md) · [State and contributions](03_STATE_DATA_AND_CONTRIBUTION_DESIGN.md) · [Evaluation](04_EVALUATION_GOVERNANCE_AND_SECURITY.md) · [MVP](06_MVP_BLUEPRINT_AND_OBSERVABILITY.md)

## Identity, context and termination

| Concept | Lifetime and effect |
|---|---|
| Agent type | Stable namespace and task contract. Each experimental arm has its own approved definition and version history within the type. |
| Logical identity | A task-scoped ID for a temporary agent or a stable ID across tasks for a persistent agent. The coordinator uses it for ownership and, where enabled, scoped memory lookup. Keep identity IDs out of model inputs in the parity comparison. |
| Agent instance | A bounded task execution and any attached executor reflection. It includes pinned instructions, a working transcript, transient artefacts and a scoped capability grant. The same instance may make multiple requests to the same model. |
| Run and attempt | A run is one assigned task slot with a purpose, arm and version. A retry or resumed phase is an attempt within that run when its assignment and snapshot remain valid. A new assignment on the same input gets a new run ID and retains the same evidence lineage. |
| Session | A provider or app conversation carrier. The preferred adapter sends explicit messages from an app-owned transcript. A stored remote conversation or a framework checkpoint is a separate state policy and must be declared in the manifest. |
| Termination | The coordinator closes the instance, expires its task capabilities, clears its working context and releases scratch resources. It separately records diagnostics and reconciles outstanding actions. A running model server and cache can continue across tasks. |

| Lifecycle | Context on each new task | What is retained and available |
|---|---|---|
| **Temporary instance** | Current task, protected contract and fixed references, scoped approved definition and, if required, tool results from this task. New app-owned working context. | Approved definition survives by type and arm. Diagnostic records are available to authorised evaluators and learners. Future executors inherit approved procedures through the registry. |
| **Persistent identity with equivalent context** | The same start and reset policy, renderer, model settings, tools and definition snapshot as the temporary comparator. Each task gets a fresh working context. | The stable identity is used for bookkeeping. Prior traces and memory have the same model visibility as in the temporary arm. |
| **Persistent identity with selective memory** | Same fresh task start plus a bounded, deterministic selection of relevant, dated memory items for the persistent identity. | Keep scoped, source-linked corrections, facts and summaries with validity metadata. Retrieve by declared scope, tags, validity and relevance within a token cap. Procedures that carry reusable authority go through the same promotion channel as other behavioural rules. |

When request content, role encoding, model/runtime state, capabilities and tool-visible information are equivalent, the two reset policies induce the same distribution of model behaviour under a stateless inference API. Stochastic samples can differ. Check rendered messages, schema, schema transport, tool calls and effective config by digest, excluding non-model-visible transport identifiers. Run an inexpensive structural parity check before allocating model calls. Any measured difference with matching inputs warrants checking runtime state, caching, request order, timing and random variation. A process-per-task or separate sandbox might change recovery, isolation and cost and deserves its own treatment if a future workflow needs it. [Stage 2 S2-24](../Stage%202/05_EVIDENCE_REGISTER.md#s2-24) · [Stage 1 F022](../Stage%201/03_EVIDENCE_REGISTER.md#f022)

```mermaid
flowchart TD
    A["Temporary identity"] --> T["Fresh task context"]
    B["Persistent identity"] --> T
    T --> R["Common request renderer"]
    S["Current case and approved snapshot"] --> R
    B -. "Selective-memory variant only" .-> M["Scoped memory lookup"]
    M -. "Bounded dated excerpts" .-> R
    R --> P["Model-visible request"]
```

To measure *inheritance*, compare a frozen competent starting definition with later approved versions using the same executor and context policy. To measure *selective recall*, hold persistent identity and the definition fixed and vary only the explicit retrieval policy. Provide a usable recall comparator with same-scope permitted evidence, a bounded order and recency strategy, and a record of which items were included or missed. A later full-system comparator can combine recall and evolving skills with measured maintenance cost. Keep episodic recall distinct from fixed authoritative reference retrieval, which can be available in every arm. [Stage 2 S2-13](../Stage%202/05_EVIDENCE_REGISTER.md#s2-13)

## Task and reflection lifecycle

```mermaid
stateDiagram-v2
    [*] --> Assigned
    Assigned --> Executing: pin definition and context
    Executing --> OutcomeCheck: seal output
    Executing --> Interrupted: capture attempt and partial evidence
    Interrupted --> Executing: resume safe phase within budget
    Interrupted --> Closed: task unrecoverable
    OutcomeCheck --> Reflecting: feedback arrives or cutoff reached
    OutcomeCheck --> Closed: reflection disabled or deferred
    Reflecting --> Closed: submitted, abstained, invalid or missing
    Closed --> [*]
```

1. **Assign.** Load the case through a task adapter, pin the arm's definition and protected contract, and record scope, manifest and request budget before contacting the model. Render an explicit message list. Only approved procedures and the allowed task context can enter the working prompt. When selective recall is enabled, log the items and retrieval policy that supplied them.
2. **Execute.** Validate each tool request against the frozen capability grant and log any permitted tool result as data. Seal the output before post-execution reflection. Outcome checking can accept, reject or partially verify an output. Use a distinct status for unavailable observations, interrupted model requests and verifier errors.
3. **Reflect or schedule.** With grounded executor reflection, append the permitted feedback and a reflection prompt to the run's transcript. Attempt reflection after passes, wrong answers and interpretable format failures. A legitimate model response can yield an abstention. If an execution produced no usable transcript, record missing executor reflection. Later participants may diagnose the partial evidence under their own authorship. If the verifier is late, record its eventual result with an availability timestamp. Apply the same cutoff and missing-feedback policy to compared roles.
4. **Close.** Commit at most one original contribution or validation, or record abstention, invalid response, timeout or missing reflection. Expire task privileges and discard transient working state. Keep a bounded, access-controlled record of what the authorised reviewer can replay. Generation and release continue independently of the closed instance.

Checkpoint before external calls and after recording their outcomes. A post-output crash can leave a verified task outcome and a missing reflection. A resumable checkpoint may continue the phase under the same logical instance and record a new attempt if the necessary state and budget are intact. An unknown in-flight request may already have incurred charges. Mark that attempt unresolved before a bounded retry. A side-effecting tool would require idempotent operation IDs and reconciliation before any retry. The first MVP uses no external writes.

**Replay modes.** Evidence replay reads sealed inputs, messages, allowed artefacts and observations without model calls. Fixture replay substitutes recorded responses or a local stub to exercise mechanics. A live reproduction sends the recorded model-visible inputs under a pinned or explicitly changed runtime, records new attempts and outputs, and may produce different answers. Mark a replay or a variant of one source as related in the evidence register. A partial or redacted envelope limits reproduction. [Stage 2 S2-01 and S2-11](../Stage%202/05_EVIDENCE_REGISTER.md#s2-01)

## Learning configurations

Use the strategy names below in manifests and data. Stage 2 used letters for *system baselines*. Its static A maps to the static baseline, its Meeseeks B uses the Stage 3 executor-led strategy, its C includes independent and batch learners, and its D maps to the persistent selective-memory system. The Stage 3 letters refer only to the four learning strategies.

```mermaid
flowchart TD
    T["Task trace and eligible feedback"] --> A["Executor continuation"]
    T --> B["Independent single-run review"]
    T --> C["Batch review of traces"]
    T --> D["Executor summary"]
    D --> S["Batch synthesis"]
    S -. "Bounded trace lookup" .-> T
    A --> P["Typed proposal or abstention"]
    B --> P
    C --> P
    S --> P
    P --> G["Admission and evaluation"]
```

| Strategy | Inputs and unit of work | Output, cost and failure mode |
|---|---|---|
| **A · Executor-led** | One task instance independently reflects on its own visible evidence, including verified failures. Each instance gets one submission slot. | One ADD, REMOVE, MODIFY, VALIDATE or ABSTAIN disposition. Timely observations are available to the same role. Full feedback typically needs another request. The executor can repeat its initial misconception or misattribute a success. Original Meeseeks keeps this provenance and an initial two-group corroboration gate. |
| **B · Independent single-run reviewer** | Fresh logical reviewer receives the one run's same rendered evidence and available feedback. Same model, schema, request count and comparable token caps as grounded A in the role comparison. | Same disposition set and cap. Can work after closure and review partial traces. A compressed, differently encoded or later trace changes the information available and is a named comparison of its own. Extra reviews of one trace belong to that trace's evidence group. |
| **C · Batch optimiser** | Review a bounded snapshot of multiple tasks with their outcomes and base version. Include selected successful, failed and contradictory cases under a declared selection rule. | One proposed delta or abstention per batch in the first comparison. It can find recurring failures from several traces with one synthesis call. It may miss rare details, spend more tokens per call or increase release lag. A multi-candidate search or established optimiser is a later variant with every rollout charged. |
| **D · Executor summary plus batch synthesis** | One bounded executor-produced summary per task enters a scheduled batch selection. Summary can be an observation-first account with evidence references or a specific proposed contribution. | Synthesis can consolidate related observations, find exceptions and avoid replaying every transcript. Summaries can omit counterevidence or anchor the synthesiser to the executor's explanation. Allow bounded access to named original evidence and measure the cost of lookups and the loss from summary-only review. |

A neutral summary can contain the task class, a decision or failure observed, observed outcome reference, uncertainty and where to look. A summary written before verification can be joined to a later verifier record by the coordinator, with the availability time recorded. It remains a pre-feedback model account. A proposal summary preserves the exact submitted edit and separates inferred cause from referenced observations. If D forwards an existing exact proposal, retain the original author and record batch selection as a separate event. If D changes wording, scope or behaviour, register a new batch-authored candidate and preserve the ancestry. A neutral summary is diagnostic material and gains no proposal credit. A contributor's selection of a specific proposal uses that executor's one slot.

**Batch scheduling.** A synchronous scheduler can inspect completed logical task slots at agreed boundaries. Start with a count trigger and a manifest-defined cap on cases and input tokens. The same design can add thresholds for observed failures, elapsed or simulated time, lineage diversity or a protected opportunity score based on measured recurrence and cost. Record the trigger, eligibility snapshot, trace/summary IDs, cutoff, base version, excluded cases and consumption cursor. Book a job ID before inference so an operator retry cannot silently spend twice or make two proposals. Where feedback arrives after a boundary, the next eligible window can consume it with recorded availability. Preserve the selected case mix across C and D when testing summaries, including cases whose summaries are missing.

The batch job can inspect multiple independently sourced cases. Its one synthesis is still one authoring act. Keep case-level recurrence distinct from independently formulated edits. For a clean C/D comparison, use the same direct-evaluation admission and human approval in both. For a recurrence-sensitive batch variant, count independently verified case observations under an explicit policy. An original Meeseeks corroboration vote requires independently generated support for the matching change. [Stage 1 F005 and F007](../Stage%201/03_EVIDENCE_REGISTER.md#f005) · [Stage 2 S2-06 and S2-13](../Stage%202/05_EVIDENCE_REGISTER.md#s2-06)

Shared interfaces cover the task runner, feedback projection, learning jobs, validation of typed contributions, evidence lookups, admission, evaluator and publisher. An immediate per-run learning variant can enqueue evaluation as each proposal arrives while keeping release gates. A retrieval-based variant uses a bounded memory provider. Periodic human maintenance can submit the same patch type with human authorship and logged time. Online capture plus offline search can use the batch input contract. Each is an explicit variant with its own scope and approval policy.

## One model and the request budget

A **model** is the selected weights and runtime revision. A **request** asks it to generate an output. A **task execution** may include multiple requests when an agent must see tool results before forming an answer. A verifier running code on a finished answer adds work with zero inference requests. Continuing a transcript gives the model recorded messages and observations. Provider-private internal reasoning is outside the evidence envelope.

| Inference arrangement | Minimum requests for a tool-free task | Available evidence and accounting |
|---|---:|---|
| **Combined execution and reflection** | 1 | Ask for separate task and contribution fields. The contribution or summary can use the input, precomputed facts already supplied and the generated answer. Its author's view precedes the verifier's post-answer result. Store the verified outcome afterward and check whether the proposed edit is grounded and eligible. The joint schema, output token allocation and prompt may affect task quality and total latency. |
| **Execution, external check, executor reflection** | 2 | The second request sees its task messages, visible outputs/artefacts and verifier feedback. Resending context adds input tokens. The answer can be sealed before the second request completes. Measure if diagnostic depth justifies the call. |
| **Execution, external check, separate reviewer** | 2 | The reviewer can use the same evidence envelope and output cap as the executor. A full replay can have the same input burden. Use a separate actor with the same model and recorded evidence. |
| **Batch reflection over traces** | 1 per task plus at least 1 per batch | Batch sees multiple outcomes and can benefit from delayed results. It trades many proposals for a larger context and waiting. Candidate search, additional retrieval or tool loops add calls. |
| **Executor summary plus batch** | 1 per task plus at least 1 per batch with combined summaries | Grounded summary generation may add a post-task call. Include both summary production and synthesis in the budget. Charge all original-trace requests and any extra synthesis. |

If the task needs the model to react to a tool's result, each subsequent model turn is a separate invocation. Curling an API once or streaming results can obscure internal invocations in a managed harness. Keep orchestration and request accounting explicit. Start later live smoke testing with one request where the workflow permits. Treat combined reflection as the **pre-feedback** variant. For the first controlled authorship comparison, use the two-request grounded path per arm so both proponents have the same verified outcome. The test can share one task request between the two shadow reflection jobs. Post-answer feedback can validate or disqualify a pre-feedback draft, with its authorship and information limits preserved.

**Author parity.** Freeze a source trace and feedback projection at a declared cutoff. Fork it into A and B before either sees a proposal from the other. Preserve transcript content, message order and evidence limits. Use the same renderer and original message roles with an explicit authorship instruction for each arm. The reviewer is told whose transcript it is. The main contrast then tests role framing under matched evidence and request budgets. Record any token difference due to framing. If a provider requires re-encoding the transcript to change roles, assess encoding separately or qualify the result. An optional neutral-prompt control uses the same bytes in both logical identities and measures ordinary inference variation. Counterbalance order and inspect cache use. Keep shadow drafts out of the live learner's contribution slot and approval queue. Evaluate exact patches with the author hidden from the evaluator or adjudicator where feasible. Score grounding against cited observations, then measure transfer on new cases. Self-reported reasons and confidence remain hypotheses about behaviour, including when the executor describes its own answer. [Stage 2 S2-02–S2-06](../Stage%202/05_EVIDENCE_REGISTER.md#s2-02)

**Token and latency implications.** Combined mode sends the task input and joint schema once and generates both fields in series. A longer response can delay answer delivery or crowd its output budget. Grounded A and B each send the task context again plus the sealed answer, projected feedback and reflection directive. They produce a bounded draft and can operate after the task answer is returned. Compare the token counts of these two post-outcome requests directly. C and D add batch instructions and the sum of selected trace or summary sizes, within the same input cap when testing compression. D may add capture output or another generation call per task. Charge lookups and extra inference, and record both learner processing time and scheduling delay. Reviewer compression, batch selection and pre-feedback guesses offer different sources of attribution error.

**Provider boundary.** Prefer explicit message payloads and a simple native schema when supported. Use a documented provider subset and validate again locally against the full strict schema. Refusals, truncation, extra keys and malformed output get distinct statuses. In combined mode, a valid independently decoded task result can be sealed even if the contribution field fails its validation. If the response cannot be decoded, record the failure under the declared parser policy. Fix repair/retry rules and count repair calls. The primary parity comparison uses explicit messages and observes cache behaviour across both roles. Hosted continuation is an optional efficiency comparison with separate state and billing assumptions. Record model revision, request and trace digests, caps, usage, finish status, retries and per-phase time.

| Example endpoint | Capability and comparison implication |
|---|---|
| OpenAI Responses | Supports explicit input and optional conversation state. A continuation ID can change transport while prior inputs still enter token accounting. Native structured response formats support a defined schema subset. Record input and cache usage fields and use explicit messages for the primary comparison. [Conversation state](https://developers.openai.com/api/docs/guides/conversation-state) · [Structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs) · [Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching) |
| Anthropic Messages | Accepts an explicit message history. Supported models can constrain output with a JSON schema. Prompt caching reports separate read and creation quantities. Use the same cache setup and message projection across roles or report the difference. [Messages API](https://platform.claude.com/docs/en/api/messages) · [Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) · [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) |
| Local Ollama | Chat accepts explicit messages and local JSON/schema output. Its API exposes prompt and evaluation counts and timings. Validate schema support and determinism for the selected model and runtime. Meter local resources separately from provider billing. [Chat API](https://docs.ollama.com/api/chat) · [Structured outputs](https://docs.ollama.com/capabilities/structured-outputs) |

## Implementation scope

Start with approved-only reset, the frozen baseline, A grounded, a B shadow job and the single-call smoke path. Use one model adapter plus deterministic verification. Add one stored-history gate comparison using frozen submissions. The matching engine, evaluator and version registry serve all three. Allow the equivalent persistent ID through a manifest switch and prove request parity with a stub before spending. Add a count-triggered batch and its summary-fed variant after the first two mechanism comparisons fit the budget. Add selective recall after trace scoping and replay semantics are working. Dataset, sample size, actual model, author scoring and which live follow-ups fit belong to Stage 4. [MVP and observability](06_MVP_BLUEPRINT_AND_OBSERVABILITY.md)
