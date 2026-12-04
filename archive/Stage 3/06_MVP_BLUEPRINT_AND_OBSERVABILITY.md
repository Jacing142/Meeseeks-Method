# 06 · MVP blueprint and observability

[Overview](01_ARCHITECTURE_OVERVIEW.md) · [Lifecycle](02_AGENT_LIFECYCLE_AND_LEARNING_CONFIGURATIONS.md) · [State](03_STATE_DATA_AND_CONTRIBUTION_DESIGN.md) · [Evaluation](04_EVALUATION_GOVERNANCE_AND_SECURITY.md) · [Handover](07_STAGE_4_HANDOVER.md)

## Minimum experimental instrument

The MVP should use one repeated task family, one agent type and one model revision or documented hosted snapshot. The task must expose residual errors or avoidable costs after competent baseline preparation. Prefer a practical workflow with authorised, representative inputs, recoverable outcomes and a cheap independent verifier. If the practical choices need open-ended subjective assessment, expensive live tools or persistent access to sensitive data, use a controlled task that preserves the same research questions and document its limits. Stage 4 selects the workflow and datasets.

| Scope | Components |
|---|---|
| **Core MVP** | One typed task and outcome adapter, one model adapter and stub, explicit message rendering, frozen baseline, scoped approved snapshots, one-rule proposal schema, provenance, review, paired evaluator, protected human publication, restore and export. |
| **First mechanism comparisons** | Grounded executor and independent single-run reviewer from the same trace, bounded one-call pre-feedback execution variant, exact and confirmed matching, configurable lineage-group and direct admission, immutable comparison manifests, paired receipts and actual cost accounting. |
| **Cheap in the initial build** | Equivalent persistent bookkeeping with identical context, a context/request parity assertion using stubs, replay and gate simulation from sealed events, CLI tables and JSON export. |
| **Add in later experimental slices** | One count-triggered batch job with trace caps, then summary-plus-batch using the same scheduler and admission contracts. Scoped selective recall, compact-trace reviewer, retention ablation, higher thresholds, search or framework adapters where testable. |
| **Mock or keep optional** | Tool side effects simulated or avoided, labels in fixtures for mechanics checks, scripted/stub replies clearly tagged. Streamlit read-only dashboard after the core review and release loop. |
| **Future operations** | Automated approval, cross-type inheritance, long-lived retrieval service, multiple writer hosts, production identity and permissions, tenant isolation, rollout service and advanced observability exporters. |

An evidence-bearing early slice is a real task execution trace with an independently checked outcome, the same trace replayed to both grounded author roles, and independently tested exact candidate edits when any qualify. If neither author yields a usable edit, record that as a finding about this setup, with coverage and failure reasons. A scripted fixture can still verify the release/restore mechanics. Claims about cumulative performance require multiple opportunities for actual releases and measurement on subsequent tasks.

## Comparison plan support

Keep **system comparisons** distinct from **mechanism changes**. Configure all arms from a common competent starting point and record any necessary deviations.

| System | Context | Learning and release |
|---|---|---|
| Static fresh-context | Fresh working context plus fixed reference material | Original definition frozen, no contribution jobs. Common execution checks still record outcomes. |
| Original Meeseeks | Temporary instance and approved-only inheritance | A executor-led, at most one disposition, example threshold two sufficiently independent supporting groups, external evaluation and human approval. |
| Independent single-run reviewer | Same executor/context | B reads each sealed trace with equivalent feedback. Can use the same independently authored support policy and release cadence for a whole-system comparison. |
| Batch optimiser | Same executor/context | C analyses bounded groups of runs, using separate direct evaluation and human approval, or an explicitly declared case-recurrence policy. |
| Executor summary plus batch | Same executor/context | D captures neutral or proposal summaries and uses C's scheduling and release policy for the summary comparison. Count capture inference. |
| Persistent equivalent context | Stable bookkeeping identity, fresh context and identical approved inputs | Hold the learner and release state constant for the parity check. |
| Persistent selective memory | Same persistent identity with scoped recall | Initially hold approved instructions fixed across recall conditions. A later full-system version may add memory maintenance and governed skills. |

1. **Authorship at parity.** Sample source traces by a declared rule, including successes, verified failures and missing evidence. Fork from the same cutoff. Record comparable caps, message framing, scorer partition, token/call deltas and time. The original run may have one contribution. Store any research forks in separate lanes so they never vote together. Compare valid/evidence-grounded drafts, abstentions and independently demonstrated utility per assigned trace and unit of compute. Evaluate the same exact patch once when appropriate for the frozen role comparison and record authorship ties. Use the same model for task and proposals and an external outcome signal.
2. **Admission at fixed candidate supply.** Replay timestamped proposals from one pinned base and the same grouping/adjudication events through direct, one-group, two-group and any higher-threshold policies. Use identical preflight, evaluator quality and human approval conditions. Preserve evidence availability and adjudication time, including delayed feedback. Evaluate a common or sampled set of exact candidates independently to learn about screened-out and rare cases when budget permits. Never attribute observations learned after the cutoff to an earlier decision. Record lag in tasks and wall time, candidates screened/untested, detected harm, missed or delayed benefit, extra grouping and review, and avoided evaluations. For untested candidates, show the limits of the comparison. A frozen-stream policy replay estimates selection and delay under that stream. A later online comparison measures downstream changes in task behaviour and future proposal supply.
3. **Lifecycle and memory.** Check equivalent-context request identity first, then add scoped recall under the same persistent ID and fixed definition. Check that the baseline can retrieve necessary fixed references. A later full-system comparison can measure state maintenance, quality, total cost and continuity across actual runs.
4. **Batch and hybrid.** Run C and D against matched schedules, base snapshots, eligible trace IDs and caps when testing summary effects. Keep a trace-rich batch condition as a credible competitor. Record D's summary-loss and raw-evidence lookup rates. A versus C comparisons combine timing and evidence breadth unless a narrower ablation controls them.
5. **Whole loop and remaining ablations.** Compare original Meeseeks against competent static and strongest available learning arms on the same assigned task stream and a stated budget. Track versions, applicability, review and release timing, performance by generation and held-out evaluation. A later ablation can vary one-contribution versus bounded multi-change, forced contribution versus abstention, validation shown versus ordinary retention, or pre-feedback versus grounded reflection. Keep separate IDs and capability policies for each change.

Use task-matched views to compare outcomes over the same assignments, including failures and missing results. Use budget-matched views to compare what each system achieves at the same spend or resource cap, with explicit treatment of dropped work. Same-budget comparisons should include paid calls, evaluation and allocated overhead. Record operator labour separately unless using a declared valuation. Stratify by source lineage, task family/scope and outcome. Repeated attempts help estimate stochasticity and do not add independent evidence. Version drift, feedback availability and changing case mix can confound trends. Use paired estimates, trace coverage and uncertainty reporting from the Stage 4 protocol. [Stage 2 S2-10 and S2-25](../Stage%202/05_EVIDENCE_REGISTER.md#s2-10)

## Instrumentation

| Required for the MVP | Record |
|---|---|
| Reproduction | Experiment, arm and manifest digest, case/lineage/split and schedule, task contract/renderer/tool versions, definition ID and digest, input artifact and exact permitted rendered messages or encrypted/restricted refs, memory items if enabled, model/provider/version, configuration, seed where supported and API/runtime version. |
| Runs and evidence | Task and instance/identity IDs, attempt/phase lineage, action and tool outcomes, output and observed results, timestamps and missingness, evaluator revision, distinguishing first failure, retry, final grade and reflection results. Store redaction and truncation metadata. |
| Inference and tools | Attempted calls by purpose (execution, reflection, reviewer, batch, optimiser, evaluator, retry), request/response IDs and sizes, uncached/cache-write/cache-read usage, output and reasoning counters where provided, actual/effective limits, success/error/finish reason, per-call elapsed and optional tool units. |
| Funnel and version history | Dispositions including abstentions, missing or malformed responses, candidate/match/evidence snapshots, eligibility times and blockers, test receipts, real and simulated decisions, active review and queue time, promotions, restore and later monitoring. |
| Outcomes and resource use | Quality, reliability and costs by configuration and generation, case scope, loaded rule/context size, wall time to task completion, review and release separately, and storage/compute estimates where measurable. Distinguish served versions from trial versions. |

Emit one durable record per request attempt and one terminal summary per run or job, with idempotent IDs. Use UTC times for evidence and monotonic clocks for elapsed time. Record the precise usage returned and a versioned mapping version for provider accounting. Missing usage stays missing or gets a separately labelled estimate. Hidden retries from an SDK or framework must be disabled or instrumented at transport. Compare actual billed usage against the local ledger where possible. For cache measurement, record settings, charged or reused tokens and request order. A cache hit is a performance variable. Explicit use of a common prompt prefix or local reuse can affect the observed bill and timing in both arms. [Stage 2 S2-11](../Stage%202/05_EVIDENCE_REGISTER.md#s2-11) · [OpenAI caching usage](https://developers.openai.com/api/docs/guides/prompt-caching) · [Anthropic cache accounting](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) · [Ollama durations and counts](https://docs.ollama.com/api/chat)

Use a local relational query/export interface initially. Full distributed tracing, external telemetry, energy metering, detailed cache timing and live dashboard refresh can wait. If a later exporter maps to OpenTelemetry, keep text content collection scoped, and retain model-agnostic run, evidence and proposal IDs. [Stage 2 S2-11](../Stage%202/05_EVIDENCE_REGISTER.md#s2-11)

### Budget and resource planning

For a metered call, normalise mutually exclusive input buckets to uncached, cache-write and cache-read according to the provider. Multiply each bucket and billed output by the corresponding dated rates. Record reasoning tokens when available and charge them once according to usage definitions. Add other metered tools or modalities only when used. Show raw usage and cost estimates separately. Local inference has hardware, wall-time, memory and possible energy costs. Use workload measurements when available. For budget enforcement reserve a conservative upper charge before each invocation using the endpoint's allowed rates, caps and tool settings. A failed request can bill. Preserve an uncertain reservation until reconciled or stop with an explicit outstanding estimate. Keep an experiment-wide cap, per-job limits and enough reserve for necessary evaluation. Compute charges include all attempted arms and excluded or rejected work, without counting shared calls twice.

A hypothetical price of **$0.50 per million input tokens** and **$2 per million output tokens**, with no caching, gives these arithmetic examples. These are planning assumptions, independent of provider and protocol selection.

| Illustrative work | Uncached estimate |
|---|---:|
| Task message with 2,000 input and 300 output tokens | $0.0016 |
| Grounded reflection with 3,200 input and 200 output tokens | $0.0020 |
| One task plus executor and reviewer from the same trace | $0.0056 |
| One candidate compared on six paired cases at one task call per case side | $0.0192 |
| 100 shared-trace author comparisons and 20 evaluations at these sizes | $0.944 before retries, holdout, tools and other phases |

At ten times those rates the last line would be $9.44. More calls, larger traces and uncertain costs can make a later ~$5 cap bind quickly. Either prioritise the narrow comparison, choose a verified lower-cost model route, or use local inference and report its resource constraints. A small budget may demonstrate mechanism behaviour and feasibility. It will often leave high-variance outcomes, rare harms and long-run economics unresolved. Keep effort for an unoptimised holdout and an honest stop if the budget cannot support the planned evidence. Paid calls require separate authorisation.

For the control plane, one local Python environment, SQLite on a local filesystem and enough disk for bounded trace payloads are sufficient design targets. Size storage from trace count × retained bytes plus indexes and backups. As a scale illustration, 1,000 retained traces averaging 20 KiB occupy about 20 MiB of payload before overhead. Local model compute can dominate footprint. Measure the selected model's memory, throughput and format reliability on the actual machine in a later stage. Keeping the coordinator separate makes local or authorised hosted inference interchangeable at its request contract. Cost reporting also includes human review, evaluation upkeep, post-release overhead and regression recovery. Relate one-time learning and release cost to net savings and remaining eligible runs, with coverage and quality constraints visible. [Stage 2 economics](../Stage%202/03_OPERATING_ECONOMICS.md)

## Configuration and project layout

Illustrative protected manifest fragment. Concrete task, model, builds, budgets and split references will be filled in by the commissioned design and build stages.

```json
{
  "agent_type": "example_type",
  "arm": "meeseeks",
  "identity": "temporary",
  "context": {"working_history": "fresh", "carryover": "approved_only"},
  "learner": {"strategy": "executor_led", "reflection": "grounded", "max_contributions": 1},
  "model": {"adapter": "<chosen-adapter>", "revision": "<pinned-or-recorded-revision>"},
  "admission": {"policy": "independent_proposals", "minimum_groups": 2},
  "evaluation": {"plan_id": "<protected-plan>", "learning_during_checks": false},
  "approval": "human",
  "run_budget": "<protected-request-and-token-caps>"
}
```

```text
Stage 3/                     architecture documents
mvp/
  runner/                    task and model boundary, context, phase orchestration
  learning/                  proposer strategies and batch selection
  evaluation/                verifier and paired experiment runner
  registry/                  typed records, schema, evidence, release and restore
  adapters/                  one selected workflow and one inference transport
  cli/                       run, compare, inspect, decide, pause and restore
  tests/                     fixture/replay, parity, release and failure checks
  ui/                        optional read-only projections
experiments/                 versioned manifest templates and declared assets
```

Use an operator-owned, private run directory for SQLite data and replay artefacts. Repository fixtures or dataset pointers carry documented scopes and revisions. Define retention separately for full traces and tabular measurements.

## High-level implementation order for a later commission

1. Pin the task contract, verifier, selected adapter and experiment manifests from the Stage 4 protocol. Exercise task assignment, context reset, strict parsing and storage with stub fixtures. Confirm a competent static path and explicit one-call request mode.
2. Add outcome capture, the two grounded proposer roles, one-submission accounting, blinded replay and cost ledger. Prove parity aside from the intended role instruction and check cancellation or crash records.
3. Add typed candidate staging, exact matching, explicit adjudication, lineage admission and replay. Protect frozen-arm and trial writes. Verify duplicate collapse and false-support rejection with controlled fixtures.
4. Complete the evaluator, approval and restore path. Exercise stale bases, retries, inappropriate write requests, invalid receipts, measured effect versus neutral evaluation and recovery after interrupted publication. Use the normal CLI entry points.
5. Run a one-call live smoke with later authorisation, then the smallest planned grounded-role and admission comparison. Persist all attempts, inspect the evidence and cost before widening to batch or selective memory. Follow the Stage 4 stopping rules and holdout plan.

The ordering keeps experiment correctness observable before larger dependencies, polished UI or general-purpose automation. Maintain an acceptance path for no valid drafts, missed corroboration and failure to show value.

## Minimal local interface

Start CLI-first. Once run and review views are reliable, add an optional local **Streamlit** view for filters, tables and simple generation plots. **Gradio Blocks** can present the same data with explicit event callbacks and may fit a task-input demo. The two upstream licences are Apache-2.0 and both have local app paths. Streamlit suits an inspection dashboard with fewer custom callbacks. Bind to loopback, turn off sharing and surplus telemetry, use bounded snapshots or read-only queries, and display proposal and trace text as plain text. Human release and restore commands use the authorised CLI first. Any later buttons invoke the same release service and require the same identity and receipts. Interface code owns no experiment policy. [Streamlit configuration](https://docs.streamlit.io/develop/api-reference/configuration/config.toml) · [Streamlit licence](https://github.com/streamlit/streamlit/blob/develop/LICENSE) · [Gradio local settings](https://gradio.app/guides/environment-variables) · [Gradio licence](https://github.com/gradio-app/gradio/blob/main/LICENSE)

| Screen | Initial content and actions |
|---|---|
| **Overview** | Arm and version filter, active definition, completed and failed tasks, pending/eligible proposals, budget usage and last activation. |
| **Runs** | Outcome and feedback availability, loaded rule IDs, call timing, tokens, role and model settings. Open a bounded trace excerpt via an approved projection. |
| **Candidates** | Status, exact diff, common/independent/uncertain evidence groups, contradictory cases, candidate and incumbent scores and receipt IDs. Copy a release or reject command for the operator. |
| **Versions and comparison** | Active version, ancestry, restore history, selected scope, outcome and cost by arm and generation. Expose exact counts alongside trends. |

A static export of the same views is sufficient initially if a running dashboard would impede the controlled test.
