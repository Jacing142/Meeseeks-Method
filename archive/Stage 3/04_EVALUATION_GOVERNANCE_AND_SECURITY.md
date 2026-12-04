# 04 · Evaluation, governance and security

[Overview](01_ARCHITECTURE_OVERVIEW.md) · [State and contributions](03_STATE_DATA_AND_CONTRIBUTION_DESIGN.md) · [Observability](06_MVP_BLUEPRINT_AND_OBSERVABILITY.md) · [Stage 4 handover](07_STAGE_4_HANDOVER.md)

## Independent evaluation

Use a deterministic verifier backed by task truth where feasible. The verifier records the outcome of a particular execution, including partial checks, missing labels and late results. An evaluator uses the verifier and a protected experiment plan to compare two definitions on new cases. A third decision applies the approved release policy. Separating these roles allows the same verifier implementation to measure outcomes across configurations while keeping control of case selection, scoring and publication outside the learner. [Stage 2 S2-02–S2-03 and S2-09](../Stage%202/05_EVIDENCE_REGISTER.md#s2-02)

| Question | Evidence needed |
|---|---|
| Did the proposal identify a grounded issue or opportunity? | Verify its cited observations, applicable task evidence and known counterexamples. Record scope, diagnosis quality and uncertainty. |
| Does this exact change improve outcomes? | Compare the pinned candidate and incumbent on independent target cases under the same contract, model, budget and tool conditions. Quantify improvement in an agreed quality, reliability, accuracy, time or cost measure. |
| Does it preserve existing capabilities? | Include representative prior passes, excluded cases, edge conditions and other important slices. Report wins, losses and neutral cases separately. A suite with no observed regression can still show neutral or inconclusive benefit. |
| Does it respect constraints? | Structural and policy validation plus observable correctness, privacy and capability checks in safe fixtures. A good task score cannot override failed policy checks. |

### Evaluation flow

1. **Preflight.** Validate exact patch, base, scope, schema and limits. Resolve candidate conflicts and check protected invariants. Confirm this candidate was admitted under the arm's policy. Direct evaluation is a separate, explicit arm with the same preflight.
2. **Materialise a trial.** Apply the patch to the immutable base in isolation. Use the resulting digest and candidate ID to identify the trial. Use the same operator-controlled contract, model/runtime, tool definitions, memory policy, selection and fixed references on both sides. Specify the case assignment, order or counterbalance, and seed/repeats when available. Freeze retrieval inputs where required for a paired test. Turn learning off and keep the trial outside the active registry.
3. **Compare.** Run paired tasks with separately authorised evaluation inputs and output verification. Keep tool effects simulated or read-only. Retain result-level outcomes and call costs, including failure, timeouts and exclusions. Use scoped benefit checks, regression across affected and unaffected slices, and risk checks. Unsupported metrics or missing observations may make a result inconclusive. Document any permitted reuse of incumbent outcomes as such, with exact fingerprints and limits on what cached measurements can establish.
4. **Issue a receipt.** The evaluator records benefit, regression, constraint and completeness results separately. Release-ready status requires a qualifying effect and passing required safeguards under the protected plan. For an efficiency change, an agreed resource gain with acceptable quality and safety can qualify. Stage 4 sets the metrics, minimum improvements, evidence requirements and uncertainty criteria.
5. **Review and report.** Show the exact diff and scope, both sides of the evidence, confounders, status, usage and judge limitations before a human decision. Track accepted, rejected, neutral, stale and inconclusive candidates. If quantitative feedback is delayed or subjective, prefer independently sourced labels or blinded adjudication. An optional model score has a separate rater role, schema and budget. Calibrate it against human or objective checks, report disagreement and order effects, and account for common model biases. [Stage 1 F017 and F026](../Stage%201/03_EVIDENCE_REGISTER.md#f017)

Partition by task lineage before assigning data to **learning**, **release development and regression**, and **final holdout**. Learning sees only authorised diagnostic evidence. Repeated release checks are development data even when proposers see only compact results or releases. The evaluator alone loads formal holdout cases and references. During a holdout execution, the task model sees its assigned case input through the normal adapter. Its trace, any labels and scores stay out of learner and memory views. Keep a holdout access ledger and freeze arms before the final measurement. Optimisers get a protected training/development view with a fixed query budget. Source-derived duplicates and partitions are checked in the manifest. [Stage 1 F026](../Stage%201/03_EVIDENCE_REGISTER.md#f026) · [Stage 2 S2-10](../Stage%202/05_EVIDENCE_REGISTER.md#s2-10)

### Receipt and command bindings

| Record | Binding and required outcome |
|---|---|
| Admission receipt | Candidate and line, base version, exact evidence and match decisions as of cutoff, group identities/count, contradictions, admission policy revision, result, reason and time. |
| Evaluation receipt | Candidate patch and trial snapshot digests, exact incumbent version and digest, arm and protected manifest digest, evaluator/contract/tool/model fingerprints, evaluation plan and dataset digest, case/attempt IDs, metric vectors, covered slices, completeness, effect/regression/constraint results, cost and timing. Use an application-issued receipt ID. |
| Human decision | Reviewer identity from the trusted operator path, time, action and rationale, candidate and patch digest, expected active version, admission and evaluation receipt IDs, protected policy revision and command ID. Record rejections and defer reasons. The CLI may accept a reviewer display name for provenance. That string carries no authority. |
| Activation event | Exact approved definition snapshot and new unique version, prior active version, decision and receipt references, commit time and restore ancestry if present. |

## Human approval and concurrent promotion

The operator reviews an immutable preview by candidate and receipt IDs. The local CLI is the initial command surface. It runs under the trusted experiment owner role with access controlled by the host. The evaluator produces receipts through trusted application code. The approval endpoint is never a model tool. Human effort includes equivalence adjudication, inspection, waiting time and decisions. Track active review minutes separately from queue age.

```mermaid
sequenceDiagram
    participant R as Review console
    participant P as Release service
    participant D as Registry
    R->>P: Human approval and exact receipt IDs
    P->>D: Open write transaction and read current bindings
    alt Current base and matching admissible evaluation
        P->>D: Publish version and decision, move active pointer
        D-->>R: Committed release ID
    else Stale base, ineligible evidence or receipt mismatch
        P->>D: Roll back publication transaction
        P-->>R: Report failed precondition
    end
```

```text
approve(command, operator):
    require operator_can_release(operator, command.line)
    in short write_transaction:
        prior = find_result_by_command_id(command.id)
        if prior exists:
            return result_after_verifying_identical_arguments(prior, command)
        require writable_line_and_expected_version(command)
        require exact_candidate_and_latest_eligible_admission(command)
        require complete_effect_regression_and_constraint_receipt(command)
        require pinned_manifest_plan_and_policy_are_current(command)
        snapshot = materialise_and_verify_trial_digest(command)
        new_version = insert_snapshot_and_human_decision(snapshot, command)
        require compare_and_swap_active_pointer(command.expected_version, new_version)
    return committed_release(new_version)
```

The idempotency check returns a prior result only for the same command ID and argument bindings. The transaction reloads candidate, admission status, evidence and policy. If the support snapshot materially changed, require a refreshed admission and explicit confirmation of the changed evidence. Exact evaluation artefacts can be reused when the candidate and evaluator inputs still match and the plan allows it. A competing release, restore or relevant runtime change breaks the binding and requires current preconditions and fresh evaluation as appropriate. SQLite serialises writers. Use a short write transaction and an expected-version update with a one-row success check. Evaluate outside the publication transaction. A reverted or failed transaction may produce a failure/audit event through a separate write. Rejections append a decision and close the candidate. Generation increments are reserved for activation. [SQLite transaction semantics](https://www.sqlite.org/lang_transaction.html) · [Stage 2 S2-12](../Stage%202/05_EVIDENCE_REGISTER.md#s2-12)

## Rollback and monitoring

```mermaid
sequenceDiagram
    participant H as Operator
    participant R as Registry
    participant W as Task runner
    participant E as Evaluator
    H->>R: Pause line and select known approved snapshot
    R->>W: Stop new assignments and quarantine affected results
    H->>R: Restore against expected active version
    R->>R: Publish new generation with restored content
    R->>E: Verify restored snapshot and current environment
    E-->>H: Restoration check and any follow-up evidence
    H->>R: Resume line when checks permit
    R-->>W: New runs pin restored generation
```

A restore reads a previously approved same-line snapshot and verifies the content digest. It writes a new version with the old content, new identity, current parent and reason. Pending edits and approvals tied to the replaced base become stale. Verify protected manifest compatibility and rerun required checks under the current model, tools and task contract before resuming. If the earlier version is incompatible, keep the line paused for a reviewed recovery candidate. An in-flight execution keeps its pinned version. The coordinator can cancel, record, or quarantine its output under the incident policy. If an eventual workflow has external side effects, reconciliation or compensation is its own recovery path.

Monitor outcomes, scope-specific regressions, policy events, resource use and error rates by generation. Retain a frozen reference for later monitoring. Check for feedback or workload drift as well as changes in the definition. Record detection, pause, restore and revalidation times. A canary queue with reversible tasks may be justified in later operation. The initial experiment can use deliberate release boundaries and operator pause/restore. Back up the database with a consistent snapshot and rehearse restoring evidence and registry state together. [Stage 2 S2-12](../Stage%202/05_EVIDENCE_REGISTER.md#s2-12)

## Threat model and controls

Assume one trusted local operator using sanitised or synthetic data, ordinary model errors, potentially misleading input or tool output, and component failure or a race. Treat both current and retrieved task content as untrusted. This boundary covers the app-owned coordinator and explicit adapters. A general-purpose shell, unattended external writes and shared hosted tenancy would change the risk model and are outside the first MVP.

| Threat | MVP enforcement outside the model | Residual risk or later requirement |
|---|---|---|
| Prompt injection through a task, tool result or trace | Context builder uses explicit data boundaries and scoped views. Tool dispatcher validates typed arguments, allowlists, limits and read-only boundaries on every call. Raw data cannot call the release service. | Text can still steer outputs or propose an unsafe procedure. Labels and sanitisation can reduce risk. Enforced permissions contain the actions available. |
| Poisoned definition, bad advice or sensitive content | Versioned drafts are quarantined. Allow only typed, scoped plain-text procedure patches. Check identifiers, scope, size and sensitive fields. Give the human exact text, origins, contradictions and evaluator results. Encrypt or protect local files under host controls and minimise retained data. | A plausible malicious or incorrect edit may pass both review and narrow tests. Policy checks, scoped exposure, monitoring and prompt safe handling remain necessary. |
| Evaluator manipulation and leakage | Protected criteria, reference answers and data partitions are outside the model's mutable surface and learner reads. Score sealed outputs and permitted side effects. Trials use fixed tools and no learning writes. Segregate holdout artefacts and blind identities where feasible. | Poor metrics can reward shortcuts. Reused development data introduces overfitting. Constrained checks and vetted case selection mitigate some of the risk. |
| Escalation, unapproved writes or cross-arm leakage | Model API sees no DB handles, credentials, shell, approval or policy tools. Authorise CLI commands at the host boundary. Enforce experiment/arm/type/split predicates on every data projection. Run candidate trials against the same minimal capabilities. | A trusted host user, arbitrary integrated tool or compromised component could bypass app policy. Stronger process or OS isolation is needed before introducing untrusted executable tools or multiple users. |
| Confused or deceptive evidence | Attach origin and verifier by trusted code, validate observation references, deduplicate linked sources, distinguish inference from facts, and show both supporting and contradictory evidence. | Shared upstream, model and verifier errors can survive distinct lineage checks. Corroboration measures recurrence within a known provenance policy. |
| Concurrent writes, crash or loss | Pin versions, use short atomic transactions and idempotent command IDs, retain immutable records, validate state on restart and keep tested backups. Quarantine incomplete publishing or uncertain external outcomes. | Hashes detect some integrity failures. Host administrator tampering and unrecoverable disk loss need independent backups and stronger integrity controls. |

Review surfaces render drafts as plain text or safe escaped data, with no model-controlled widget commands, HTML or script execution. Keep raw evidence scoped to the experiment, restrict read paths, cap output sizes and retention, and avoid emitting payloads in general telemetry. Source hashes derived from sensitive low-entropy inputs can still leak through guessing. Use experiment-scoped keyed fingerprints or opaque source IDs when relevant. If raw replay material is deleted under retention policy, preserve a tombstone and qualify replay claims. Backups and exports follow the same rules. [Stage 2 S2-21](../Stage%202/05_EVIDENCE_REGISTER.md#s2-21) · [OWASP AI Agent Security](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html)

## Path toward automated approval

Use one approval interface with actor kind, policy revision, evidence, decision and rationale. In the MVP the writer requires a human decision. Automate validation, triage and evaluator checks. A future policy may run in shadow mode and record what it would decide. Compare its harmful approvals, denied useful changes, review load and behaviour under drift against human decisions and independent follow-up outcomes. Progression requires a separate decision and evidence supporting automation within a defined scope.

A future narrow auto-release policy could start with reversible, small-scope text edits, current verified benefit under reliable checks, adequate regression and protected-rule coverage, qualified provenance and low uncertainty by a predeclared risk rubric. Novel or high-consequence scope, conflicting evidence, stale evaluation, uncertain provenance or changed external dependencies should escalate to an operator. Keep a kill switch, monitored exposure and rollback available. Promotion authority remains in the release service. An automated policy cannot modify its own scope, protected criteria or permissions. The initial human path supplies comparison and calibration data for that transition.
