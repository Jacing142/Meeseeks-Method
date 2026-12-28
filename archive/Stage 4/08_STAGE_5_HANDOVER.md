# Stage 5 implementation handover

**Entry condition** The project owner commissions Stage 5 after reviewing Stage 4. The current package contains definitions, schemas, synthetic cases and offline validation/planning utilities. Runtime development and genuine Stage 6 inference are separate commissions.

## First implementation slice

1. Use Python 3.12 with explicit transport and SQLite on a trusted local host. Build a thin provider-independent runner, a hard disabled-by-default live transport switch, and deterministic stub responses. Pin the interpreter, dependencies, adapter, schema and SQLite versions. Start with the CLI operations necessary to stage inputs, run the comparisons and inspect effects.
2. Implement task packet projection, the competent static V0 definition and strict native/local JSON decoding. Attach runtime and diagnostic status, seal the task trace, then fork H1-A and H1-B from it. Use the provided role wording and schedule, common feedback, cap settings, gates and attempt ledger. Prioritise H1 mechanics and useful-proposal scoring before adding other learners.
3. Add bounded candidate trial scheduling and evaluator-only ingestion of the full 12+8 development/regression bank. Blind grounding and approval displays, scope exact patches, preserve the parent digest and verify positive changes against the frozen rule set. Reporting may consume scored aggregates.
4. Add frozen G1/G2 replay and a guarded real approval interface as a second slice. Record candidate support, independent lineage, evidence receipts and staleness. Bind trial and recheck results to exact active snapshot and release command. One transaction publishes the new version. Exercise inheritance and restore with synthetic stubs. Label fixtures and simulated approvals explicitly.
5. Add the combined one-request arm and optional retained-reasoning plumbing with stubs. Do P0 effective-request parity as a no-inference test. Build only sufficient hooks for batch/hybrid/safe selective recall; their full online learners, C1/C2 tooling and long-running evaluation infrastructure are later slices contingent on evidence and authorisation.

Build scope is one loopback host and process-owned experiments, one task adapter, approved-only context, typed plain-text rule changes, one hosted API adapter and a stub. Reserve production integrations, package/framework generalisation, full agent suites, memory services, automated approval, on-prem provisioning and commercial features for separately justified commissions. Use LangGraph for measured orchestration needs or Hermes for a separately measured packaged comparator. [Stage 3 architecture](../Stage%203/01_ARCHITECTURE_OVERVIEW.md)

## Inputs and interfaces

| Item | Definition |
|---|---|
| Protected task and baseline | [Task contract](prompts/01_task_contract.md) · [Seed definition](prompts/definition_v0.json) · [Task schema](prompts/task.schema.json) |
| Reflection | [Directive](prompts/02_reflection_common.md) · [Role wordings](prompts/role_wordings.json) · [Draft schema](prompts/contribution.schema.json) |
| Allocation and caps | [Pilot manifest](manifests/pilot.json) · [Pilot schedule](manifests/pilot_schedule.json) · [Arm map](manifests/arms.json) · [Controlled parameters](manifests/controlled.json) · [Stage 4 artifact checksums](manifests/artifact_integrity.json) |
| Data and exact scoring | [Dataset guide](03_EVALUATION_DATASET.md) · [Scoring spec](datasets/scoring_spec.json) · [Integrity hashes](datasets/integrity.json) · [Offline checker](datasets/validate_pilot.py) |
| Decisions and assays | [Protocol](04_EXPERIMENTAL_PROTOCOL.md) · [Metrics and grounding rubric](05_METRICS_AND_STATISTICAL_ANALYSIS.md) · [Cost and progression](06_BUDGET_AND_EXECUTION_PLAN.md) |

Task adapter input is the assigned record and pinned rules. Its outbound object contains case packet fields alone plus the system contract and applicable procedures. Trusted IDs, lineage, partition, references and arbitrary local reads stay outside the prompt. The deterministic observation contains terminal code or Boolean pass and feedback codes. The rendering API returns the permitted UTF-8 messages, schema, generation settings, effective caps, snapshot digest and explicit cache/config state. The task runner seals output provenance before scheduling reflection. The H1 learner receives one task trace, feedback cutoff, fixed wording and authorized evidence-view digest, and returns exactly one disposition. The optional retained job adds only the same run's opaque item.

Include Stage 3 record types `ExperimentManifest`, `DefinitionVersion`, `CaseLineage`, `Run`, `Attempt`, `Observation`, `LearningJob`, `Submission`, `Candidate`, `Admission`, `Evaluation`, `Approval` and `Release`. Each names its schema version, stable ID, digests, timestamps and mode. Define statuses for pre-send, completed, truncated (with provider reason), refused, incomplete, schema invalid, local-policy invalid, transport/unknown billing and administrative failure. Bind an evaluator receipt to all required pairs, typed critical outcomes, exact candidate and incumbent, protected input plan and comparator config. The release gate receives protected IDs and authenticated host authority, never user-supplied confidence. Store rule addition, deletion, modification and validation provenance, actual applicable rule IDs, loaded token counts and total input usage from the first run. [Stage 3 contracts](../Stage%203/03_STATE_DATA_AND_CONTRIBUTION_DESIGN.md#record-contracts)

Reserve the upper bill and attempt count atomically before transport. All phases and retries use that path. Record provider returned billed input/cached/read/write/output and reasoning subset, token estimates kept distinct, actual attempt time, status and reconciliation. Hold follow-up reserve, block overspend, and recover idempotently on crash. Store credentials through environment or a secret store and exclude them from requests preserved on disk. Store redacted provider metadata separately. Limit export and retention to operator-approved scopes.

## Stage 5 acceptance cases

| Boundary | Stub or offline test required |
|---|---|
| Dataset and verifier | Regular and custodian integrity modes pass, case joins and scores match frozen truth, relative dates, expired commitments, duplicates, misleading footer, nulls and unknown fields behave as specified. |
| True role parity | Same trace and cutoff, schema, tool capabilities and caps for both jobs. Assert render differences are limited to the two lead-ins; assert order allocations balanced. Persistent ID alone leaves effective requests identical. |
| Phase typing | Invalid schema, model refusal, token truncation, no/late feedback and unavailable transport appear as distinct statuses. A retry does not add source support or a new disposition. Legitimate abstention and success validation persist without an edit. |
| Contribution and labels | Reject active writes, changed evaluator, unknown observation, case-key memorisation and protected scope. A shallow agree-with-yourself fixture never counts as independent support. Collapse retries and a one-value changed replay under different declared IDs. |
| Candidate proof | No-change, harmful, incomplete, wrong-scope and wrong-base candidates do not qualify. One apparent improvement and any regression fail. A preconfigured example with two eligible wins and no losses qualifies only with complete receipts. |
| Isolated effect and publication | Shadow receipts cannot approve live; uncorroborated or simulated approval cannot launch active M. Recheck and authorised approval are required. Mismatched lineage, receipt, active version, exact bytes or state fails closed. |
| Recovery | Duplicate release commands are idempotent only with identical bindings. Concurrent publishers produce one valid activation. New tasks load approved scope from the new version; an inflight task stays pinned. Restore approved bytes as a new version, verify and then reopen execution. |
| Accounting | Cap and retry ledger guard every normal and exceptional path. Reservations are durable and atomic. Token limits and per-phase allowances hold. Unknown usage does not disappear on restart, prior result reuse is labelled and no live transport is accidentally invoked. |
| Holdout | Custodian input/export boundary only. Remove the sequestered subtree from the dev checkout and test isolation with stubs. Learning, release selection and review queries cannot access final inputs, labels, traces or results. |

Report the exact tests, tool-free stub runs, simulated approvals, one-time allowance defaults and any known gaps. Verify that no live inference occurred during software acceptance. Never label a successful stub release as genuine evidence.

## Results and optional local view

Produce durable run and event exports for rates and representative trace excerpts. Include all denominators, terminal outcomes, paired tables by wording, usefulness funnel, chosen and rejected diffs with evidence and qualification reasons, two-group gate activations and wait time, repeated effects, exact versions and scopes loaded by later agents, final holdout scores and uncertainty. Track spend and operator time by phase, role and generation, plus classification errors and any rollbacks. Use a generation effort/quality view and cumulative USD chart only when multiple generations or real treatments exist. Show exact counts and intervals besides trends. State how many actual approvals, promotions and restores occurred and each comparator's versions and behaviour at execution date.

An optional Stage 5 read-only local page may offer run and candidate tables with filters for version/outcome, one drill-down showing evidence and exact diff, and separate cost/coverage summaries. Use escaped plain text from drafts and scoped data views. Render the analyst-approved reports. Keep credentials, approval operations and held-out reference data outside the page. CLI remains the reference operational interface. [Stage 3 local interface](../Stage%203/06_MVP_BLUEPRINT_AND_OBSERVABILITY.md#minimal-local-interface)

## Readiness gate

Keep the pilot approval pending until a user commissions Stage 6. Confirm the live operator and separate custody mechanism, Standard API account/prices/provider provenance, inference authorization and verified spend caps. Verify actual rendered limits, native schema transport, model qualification, pre-test isolation and optional encrypted continuation under that commission. If the provisional model cannot support the task, return under the documented competence and headroom rules. Report all gaps and deviations. Accept a real pilot release only when an exact M candidate genuinely qualifies under the preregistered policy.
