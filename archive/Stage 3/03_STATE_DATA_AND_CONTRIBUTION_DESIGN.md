# 03 · State, data and contribution design

[Overview](01_ARCHITECTURE_OVERVIEW.md) · [Lifecycle](02_AGENT_LIFECYCLE_AND_LEARNING_CONFIGURATIONS.md) · [Evaluation and release](04_EVALUATION_GOVERNANCE_AND_SECURITY.md) · [Instrumentation](06_MVP_BLUEPRINT_AND_OBSERVABILITY.md)

## State and authority

Use a local SQLite database for bounded runtime records, candidate drafts, immutable definition snapshots and release events. Import task definitions, initial rules, dataset manifests and evaluation specifications from operator-controlled files. Keep credentials out of all records. Only the coordinator can access the SQLite writer. A model returns task responses and typed drafts through the inference boundary. This gives proposal staging and active publication one transaction boundary.

| State | Authoritative owner | What a task executor may see |
|---|---|---|
| Approved creation definition | Registry via the release service and operator approval | Current pinned snapshot's applicable procedures and render order. |
| Task contract and fixed references | Protected task adapter and manifest | Requirements, output schema, permitted fixed reference data and task-specific observations. |
| Task inputs, retrieved episodes and tool results | External source, stored through bounded ingestion | Only the current case and explicitly permitted context. Treat payload text as untrusted. |
| Working state | Task runner | This run's messages and artefacts. Termination expires working capabilities and clears transient state. |
| Execution and observation records | Coordinator, verifier and event log | Own authorised transcript/feedback for A. Other phase projections depend on strategy, split and scope. Receipt metadata and source content have distinct trust. |
| Drafts, evidence links and match decisions | Submission and admission services | The model sees its own schema and allowed evidence. Original independent proposers have no visibility of pending edits, peer suggestions or the approval queue. |
| Evaluation criteria and protected cases | Evaluator and operator-controlled manifests | The worker in an evaluation run gets one task input and an execution snapshot. Release cases, labels, scoring traces and formal holdout results have restricted routes. |
| Approval policy and active pointer | Operator configuration and release transaction | Application-enforced status. Policy, thresholds, evaluator and active pointer are outside the mutable schema. |
| Tool policy, capabilities and secrets | Protected runtime and adapter | Only the allowed tool descriptions and validated tool results for the phase. Credentials stay in the tool or model transport process. |

```mermaid
flowchart TD
    K["Protected contract and tool grant"] --> R["Trusted context renderer"]
    V["Pinned approved definition"] --> R
    T["Untrusted case and bounded recall"] --> R
    R --> I["Task instance"]
    I --> O["Sealed output and trace"]
    O --> F["Verifier observation"]
    O --> L["Permitted learner view"]
    F --> L
    L --> P["Staged contribution"]
    P --> E["Admission and independent evaluation"]
    E --> G["Human release decision"]
    G --> V
```

The renderer builds the authoritative task contract and behaviour block using explicit framing and deterministic order. Approved procedures can guide method within the contract and permission policy. The task adapter supplies trusted scope metadata separately from case text. Model-generated instructions in data blocks carry zero application privileges.

## Creation definition

Use one versioned JSON snapshot with a short array of plain-text procedures. Give each rule a stable ID, content revision and bounded scope. The first MVP supports one procedure change per candidate and treats render settings, rule selection and precedence as protected configuration. Initialisation can import a human-authored JSON seed. Export each approved snapshot and ancestry in the same portable format. Git versions the repository and initial inputs. Runtime releases use the SQLite registry as their authority.

```json
{
  "schema_version": 1,
  "agent_type": "example_type",
  "rules": [
    {
      "id": "check_required_fields",
      "kind": "procedure",
      "scope": {"include_tags": ["standard_input"], "exclude_tags": ["partial_input"]},
      "instruction": "Check that every required field has a source before returning a value."
    }
  ]
}
```

Scope tags come from a small catalog under the task adapter. MVP semantics are **all included tags required and any excluded tag disables the rule**. An empty scope applies to all cases of that type and arm and warrants explicit reviewer attention. Reject unknown tags, overlapping include/exclude requirements and duplicate IDs. Use canonical tag ordering. Dependencies on tools, task contract versions or reference revisions are captured in the pinned manifest. Later scoped dependencies can be added as structured data.

**Mutable surface.** ADD creates an unused procedure ID in the allowed namespace. MODIFY replaces the entire targeted procedure subject to its expected previous revision. REMOVE deletes it from the new snapshot and leaves immutable historical versions intact. Prefer a stable ID for the same behaviour across revisions. Rules cannot carry executable code, access grants, evaluator instructions or settings. ADD and MODIFY include a full rule and scope in the exact candidate. A new scope or scope expansion is part of the evaluated patch. Detect obvious contradictory IDs/scopes in code and have the reviewer inspect overlapping behavioural intent. An unresolved conflict that affects the proposed scope blocks release. Order is deterministic and protected. Rules have no authority to override the task specification, tools or permissions.

| Representation | Where it fits |
|---|---|
| Markdown | Good for longer human-authored task guides and exported readable diffs. Use bounded plain instruction text inside the typed snapshot for the mutable MVP surface. |
| JSON or YAML | JSON gives the import, hashing and validation boundary a small grammar. YAML could be an authoring format later with a safe parser, a schema and conversion to canonical JSON. |
| Skills and workflow definitions | Version separately when a real workflow warrants them. Initially use human-owned fixed workflow code and tool instructions. A governed plain-text skill can later compile into procedures. Executable skill or workflow changes would require a distinct risk model and test path. |
| Selectively retrieved material | Keep external facts and episodes in a versioned/scoped source outside the active definition. Behavioural guidance that crosses into the definition goes through promotion. Log the loaded rule and memory IDs and the policy used. |

Measure size and estimated/actual loaded tokens by version. Reject approval of a snapshot that cannot render within the declared budget in tested scopes. Monitor inactive, rarely used, conflicting or dependency-stale rules and focus reviews using scope and age. Flags open a maintenance candidate. Removal, replacement and consolidation use evaluation and release. Future multi-rule consolidation may need an atomic patch expressing one behavioural hypothesis. For additional agent types, create separate snapshots and evidence namespaces. A later type can explicitly import a pinned vetted rule package with destination scope and approval. Changes to one type have no implicit route into another type's active state.

## Record contracts

IDs and lowercase SHA-256 digests below are application-generated. Use UTC timestamps for observed and recorded events and a monotonic clock for durations. Keep IDs distinct from content digests. Serialise hashed payloads with a versioned deterministic UTF-8 encoding, sorted object keys and fixed array semantics. Decode with duplicate-key and non-finite-number rejection. Preserve legally relevant bytes, including rule text and message order. Apply task-specific normalisation only to the separate canonical *input fingerprint* used for duplicate detection.

| Record | Minimum required fields and integrity checks |
|---|---|
| **ExperimentManifest** | Experiment/arm/type IDs, learning strategy, context policy, protected config digest, task contract/adapter/renderer builds, initial definition, case manifest and splits, verifier and evaluator manifests, model endpoint class, requested model/revision and generation/cache options, seed/schedule, budgets, approval and admission policy revisions. Immutable for a comparison block. |
| **DefinitionVersion** | Line ID, generation and unique version ID, parent ID, snapshot bytes/digest and creation time, release event ID, optional restored-from ID. A line is an arm/type pair under an experiment. Its one active pointer identifies the exact revision. |
| **CaseLineage** | Stable case and observation-source IDs assigned by the task manifest, duplicate and origin keys with their computation versions, scope tags, source/entity/incident groups where known, optional collection time and upstream dataset/tool versions. Runtime records the actual input fingerprint and split membership. |
| **Run** | Run ID, logical instance and identity IDs, manifest ID, case/assignment ID, split and purpose, pinned approved or trial definition reference and content digest, permission scope, renderer and loaded context IDs, input/output/trace references and timestamped phase statuses. Reference trial content by candidate ID and digest as well as the base version. |
| **Attempt and Call** | Attempt ID, run or learning/evaluation job, phase, ordinal and budget reservation, request/response references and hash, model/tool identifiers, timestamps, status, finish/error category and measured usage. Distinguish attempted, confirmed and unknown-billed requests. See [observability](06_MVP_BLUEPRINT_AND_OBSERVABILITY.md). |
| **Observation** | Observation ID, run ID, source and verifier revision, phase, event and availability times, outcome/status, facts or metrics, limitations and supporting artefact references. Code can attest that a checker returned a result. Preserve uncertainty about what the result implies. |
| **LearningJob** | Job ID, strategy, role, run or ordered trace/summary IDs, author provenance, base version, cutoff and context projection version, eligibility inputs, result status and call IDs. Enforce one submitted disposition per job. The original executor job is unique per run. Replay forks have their own experimental scope. |
| **Submission** | Submission ID, job ID, originating runs, authored strategy, line/base version, action, target rule and expected current revision where relevant, patch body, intended effect/scope/exceptions, referenced observations, inferred explanation, expected benefit dimensions, claimed confidence, concerns and submission timestamp. Coordinator fills lineage and verifier links from its own records. |
| **Candidate and support link** | Exact canonical patch ID, line and base version, proposed resulting definition digest, representative submission and immutable match decisions. Each linked observation or submission has relation (supports, contradicts, uncertain), case lineage, derivation, decision actor and availability time. |
| **Admission, Evaluation and Release** | IDs, status and rationale, version/digest bindings, policy/suite and evidence snapshot revisions, outcome references, actor and times. Release ties exact candidate, evidence, evaluated definition, expected active version and human decision together. Full contract in [evaluation and release](04_EVALUATION_GOVERNANCE_AND_SECURITY.md). |

An observation records, for example, that the verifier reported a missing required field. A submission can assert that checking every field against its source would fix that failure. This assertion and model-reported confidence can guide review. Independent evaluation is required to measure its effect.

A submitted edit is a discriminated union. The example uses stand-in identifiers and leaves real task content open. The wire format contains the allowed draft fields only. The coordinator appends the immutable envelope described above.

```json
{
  "operation": "MODIFY",
  "rule_id": "check_required_fields",
  "expected_rule_revision": "sha256:<current-rule-digest>",
  "replacement": {
    "id": "check_required_fields",
    "kind": "procedure",
    "scope": {"include_tags": ["standard_input"], "exclude_tags": ["partial_input"]},
    "instruction": "Check that every required field has a source. Flag fields whose source is ambiguous."
  },
  "effect": "distinguish ambiguous source evidence",
  "observation_ids": ["obs_example"],
  "inference": "The output treated ambiguous source evidence as definite.",
  "expected_benefit": {"dimension": "accuracy", "claim": "Fewer definite values without clear evidence."},
  "risks": ["The rule could increase unnecessary flags."],
  "confidence": 0.7
}
```

ADD has a replacement and requires the rule to be absent. MODIFY includes the revision of the currently installed rule and a complete replacement with that ID. REMOVE has a target and expected revision. VALIDATE references an exact active rule revision and scope with evidence and reasoning but has no patch. ABSTAIN records a reason. Use a strict decoder, a size and depth limit, bounded field lengths and action-specific validation. The application confirms evidence references belong to the authorised learner view, scope is legal, the rule ID is editable, and base and operation agree. A malformed response is recorded as invalid. The ablation that permits a bounded list would version the schema and maintain one author decision per list.

**Positive validation.** Store a rule-specific event with observed outcome, exposure (loaded), claimed use, independently observed use where measurable, and any attribution caveat. Accept initial positive-validation records with a relevant externally verified success and reported or observed use of the pinned rule. Record pre-feedback claims as unverified until the checker responds. A successful case with claimed use gives an association. Paired with/without-rule checks in the relevant scope can estimate effect. Validation events affect neither the rule text nor activation. A later retention treatment can expose scoped validation records and counterevidence to a maintainer. Compare against usual maintenance using ordinary usage and outcome data. [Stage 1 F001 and F003](../Stage%201/03_EVIDENCE_REGISTER.md#f001) · [Stage 2 S2-26](../Stage%202/05_EVIDENCE_REGISTER.md#s2-26)

## Matching and corroboration

1. **Validate and group exact edits.** Key on line, base version, operation, stable target, expected revision and resulting scoped patch. Hash the canonical patch. Keep exact candidate wording and its resolved condition set. Keep the model's effect label for review and shortlisting. Different labels alone have no effect on the identity of an identical patch. An accepted patch always has exactly the wording and scope tested.
2. **Shortlist plausible equivalents.** Filter by type/arm, base, operation, target or relevant behaviour key, scope, exceptions and effect. Start with exact matches and explicit human confirmation of variants. Inspect oppositely directed changes to the same target and possible conflicts across rules with overlapping scope. Semantic similarity can later shortlist useful pairs, with sampled false merges and missed matches. It supplies no authority to count a match. Preserve the original texts and record the adjudicated equivalence, decision time and representative patch. If combining proposals changes the tested patch, create a fresh candidate. Recompute support and test that exact candidate.
3. **Group underlying evidence.** Build connected components from the trusted case manifest and observed lineage links. Link retries, replays, duplicate/normalised input fingerprints, known shared incident/ancestor or source packets, and other declared dependencies relevant to this claim. Join through shared links transitively, including known bridge cases. One logical run and its replications contribute at most one group. Mark uncertain relatedness explicitly and withhold extra corroboration credit until resolved. Criteria depend on the task, including which upstream ancestors make observations meaningfully related. Shared model, prompt, tool build and verifier are common-mode risks even across groups. Record them without seeking superficial diversity through arbitrary IDs or seeds.
4. **Count qualified support.** Original A counts eligible, independently authored matching edits from sufficiently distinct lineage groups. Each counted source has grounded support for the applicable problem or opportunity and a traceable proposed effect. A model confidence score or a reviewer reiterating one trace supplies zero additional groups. C/D can attach multiple case observations to one synthesis. A distinct recurrence policy may use those observations while preserving the single authoring event. Keep contradictory observations in the same provenance system and expose them during review. Admission records reference the matching and grouping versions and exactly which evidence was available at decision time.
5. **Admit conditionally.** Stage 3's default example requires two groups in original Meeseeks. The registry also supports a one-group arm, higher thresholds and a direct-evaluation arm with a valid, evidence-linked draft and no minimum group count. All share protected schema, authority and independent evaluation checks. Eligibility admits work to evaluation. Evaluation measures effect and harm. Final release requires a separate human decision. Protect the original arm configuration from model edits and label alternative policies by manifest.

A candidate can remain pending if it is rare, evidence is incomplete or useful counterexamples are unresolved. Log age, wait reasons and treatment-level opportunity cost. A direct-evaluation arm or sampled shadow test can estimate the cost of missed discoveries. For an urgent verified problem, record an incident, pause or restore to a previously approved version through the operator path. Keep the original admission rule for new releases. A candidate becomes stale when the base revision changes or required dependencies expire. Rebase as a fresh candidate from the current base with an explicit diff. Keep prior evidence as historical context and apply the current support policy and re-evaluation before release. Timing and assignment of additional evidence must be auditable. [Stage 2 S2-01](../Stage%202/05_EVIDENCE_REGISTER.md#s2-01) · [S2-07](../Stage%202/05_EVIDENCE_REGISTER.md#s2-07) · [S2-25](../Stage%202/05_EVIDENCE_REGISTER.md#s2-25)

```mermaid
stateDiagram-v2
    [*] --> Submitted
    Submitted --> Invalid: schema or authority check fails
    Submitted --> Validation: positive evidence only
    Submitted --> Abstained: explicit abstention
    Submitted --> Pending: valid behavioural edit
    Pending --> Eligible: admission policy satisfied
    Pending --> Closed: rejected, expired or stale
    Eligible --> Evaluating
    Evaluating --> ReadyForReview: effect, regression and policy evidence
    Evaluating --> Closed: failed, inconclusive or stale
    ReadyForReview --> Promoted: human decision and atomic publication
    ReadyForReview --> Closed: rejected or stale
    Promoted --> [*]
```

Use append-only submitted evidence and immutable versioned receipts. Derived status can be indexed for queries. Budget pauses or recoverable verifier errors can create a fresh evaluation attempt for the same pinned candidate with the previous attempt retained. A completed run and its accepted submission should commit together at the close boundary so partial writes cannot count toward admission. If a run never closes successfully, recovery keeps its earlier observations available for separately attributed review.

## Component interfaces

Signatures are design contracts. A task adapter and model transport can be swapped independently.

```text
TaskAdapter.prepare(case_ref, protected_specs) -> TaskInput
ModelAdapter.generate(request, budget_reservation) -> CompletionOrFailure
OutcomeVerifier.check(task_input, sealed_output, verifier_spec) -> ObservationSet
ContextPolicy.render(task_input, version, allowed_memory_view) -> ModelRequest
Learner.propose(job, bounded_evidence_view) -> DraftOrDisposition
EvidenceStore.view(job, cutoff) -> VersionedEvidenceView
AdmissionPolicy.assess(candidate, evidence_view, policy) -> AdmissionReceipt
Evaluator.compare(eval_job, incumbent, candidate_snapshot) -> EvaluationReceipt
ReleaseService.decide(command, operator_authority) -> DecisionAndVersion
ReleaseService.restore(command, operator_authority) -> RestoreEventAndVersion
```

The registry resolves a snapshot by version and line. Public run and review commands use these contracts and supply expected IDs. The UI reads bounded projections of the same records. The evaluator can read protected cases and execute a trial snapshot but has no activation path. The release service stores approved snapshot, decision and active pointer atomically. Hashes aid integrity checks and replay. Trusted local access and verified backups are still needed for recovery from host compromise or disk loss. [SQLite transactions](https://www.sqlite.org/lang_transaction.html) · [Release design](04_EVALUATION_GOVERNANCE_AND_SECURITY.md)
