# 01 · Technical architecture overview

**Meeseeks Method · Stage 3 · 30 November 2026**

[Lifecycle and learning](02_AGENT_LIFECYCLE_AND_LEARNING_CONFIGURATIONS.md) · [State and contributions](03_STATE_DATA_AND_CONTRIBUTION_DESIGN.md) · [Evaluation and security](04_EVALUATION_GOVERNANCE_AND_SECURITY.md) · [Technology decisions](05_TECHNOLOGY_AND_INTEGRATION_DECISIONS.md) · [MVP blueprint](06_MVP_BLUEPRINT_AND_OBSERVABILITY.md) · [Stage 4 handover](07_STAGE_4_HANDOVER.md)

## Executive summary

Build a small local experiment that can answer whether Meeseeks finds and retains better instructions at an acceptable cost. Each task starts from one approved version. The executor can learn from a verified error or success and submit one proposed improvement, confirm an existing rule or abstain. The proposal is held apart from the instructions. Under the original design it needs sufficiently independent support, checks on new cases and human approval before the next agent can inherit it.

Use the same task runner for the main alternatives. A separate reviewer can examine the executor's exact visible evidence. A batch optimiser can look across multiple traces, and a hybrid can first collect brief executor accounts. A persistent agent can start with the same context as a temporary one or use a separately measured memory policy. The design makes these differences observable and lets each alternative earn its cost.

Start with one underlying model, a local Python runner, a SQLite registry, short typed rules and a CLI. Where the chosen task permits, a one-call smoke trial can combine the answer with a pre-feedback reflection. Use a second call per arm for the grounded authorship test, so the executor and reviewer can each receive the same independently checked outcome. A small local dashboard can make the experiment easier to inspect after the core loop works. [Technology decisions](05_TECHNOLOGY_AND_INTEGRATION_DECISIONS.md) · [Inference design](02_AGENT_LIFECYCLE_AND_LEARNING_CONFIGURATIONS.md#one-model-and-the-request-budget)

## System context

```mermaid
flowchart TD
    O["Operator and reviewer"] -->|"Manifest, task schedule and decisions"| C["Local experiment coordinator"]
    D["Task inputs and protected reference data"] -->|"Scoped cases and truth"| C
    C -->|"Explicit messages and schema"| M["One model endpoint"]
    M -->|"Outputs and usage"| C
    C -->|"Checks and optional bounded reads"| V["Task and verification adapters"]
    V -->|"Observations"| C
    C -->|"Runs, proposals, receipts and versions"| R["SQLite registry"]
    R -->|"Review views and metrics"| O
```

Keep the task contract, case assignment and evaluator protected from the learner. Use verified outcomes from the task environment where possible. For the first MVP, prefer a deterministic verifier, no tools or a small read-only tool set, and one agent type. Scope the experiment per arm and record which exact approved snapshot each run used. All release-command paths require operator authority.

## Component architecture

```mermaid
flowchart TD
    A["Manifest and case schedule"] --> B["Task runner and context policy"]
    S["Approved snapshot"] --> B
    B --> T["Trace and verified outcome"]
    T --> L["Selected learner"]
    T --> X["Costs and run metrics"]
    L --> P["Draft and evidence store"]
    P --> G["Admission policy"]
    G --> E["Independent evaluator"]
    E --> H["Human review and release"]
    H --> S
    E --> X
    H --> X
```

| Component | Responsibility |
|---|---|
| Experiment coordinator and task adapter | Enforce manifests, set case/split and role, assign run IDs, pin snapshot and capabilities, seal task outputs. |
| Context policy and model adapter | Render actual message order and scope. Call one configured model with declared settings, schema and limits. Log request, response and usage at the transport boundary. |
| Task verifier and evidence store | Produce timed observations using protected task truth. Preserve precise evidence and lineage as far as retention permits. Present authorised views to the executor, reviewer and batch jobs. |
| Learning jobs | Generate at most one contribution for an original executor. Alternative jobs share output schema and evidence interfaces. Close instances after the corresponding phase and keep their working state scoped. |
| Matching and admission | Track exact edits, confirmed equivalents, related evidence sources, contradictions and eligible candidates. Support direct evaluation and variable corroboration as separate policies. |
| Independent evaluator | Compare candidate and incumbent versions on appropriate development cases, measuring benefit, regression and constraints. Keep holdout insulated from learning and release selection. |
| Registry and release service | Store immutable snapshots, evidence and receipt bindings. Promote an exact tested patch with human approval using one transaction. Roll back by publishing a new version with known approved content. |
| CLI, optional dashboard and reporting | Review outcomes, costs, support and decisions. Inspect versions and arm comparisons. Invoke the authorised release service through CLI commands. |

## Design rationale

- **Preserve exact evidence for critical comparisons.** Share the task trace and feedback between grounded proposer arms under a controlled cutoff. Track token and phase decisions at the model boundary. Versioned manifests and outcome records support reproduction, with clear qualifications for nondeterministic or hosted runtimes.
- **Make policies explicit and independent.** Vary the logical identity, context policy, learner, feedback timing and admission policy independently. Keep privacy, tool policy, permissions and evaluator controls outside agent-authored artefacts. Use the same trusted task and evaluation abstractions across arms.
- **Bound learned changes and infrastructure.** Start with one scoped procedural rule per candidate. A single local registry holds snapshots, releases and their audit history. Start with deterministic exact matching and explicit human confirmation for uncertain variants. Add complexity when the selected task or measured bottleneck requires it.
- **Record the cost of every stage.** Measure the work to discover, confirm, evaluate, review and maintain changes, including discarded proposals and release delays. Capture quality and reliability alongside resource use so that a cheaper or more effective static, reviewer or batch system can win.
- **Maintain a transferable starting point.** Version the task adapter and rules separately. New types can receive explicitly approved snapshots without acquiring the raw context or private evidence of other types.

The first two mechanism tests are authorship at matched evidence and resources, and corroborated admission versus direct evaluation on comparable candidates. A static fresh-context baseline provides a reference for the full loop. Temporary and persistent identities first receive a request-parity check. A separate memory test adds explicit recall. Batch and hybrid treatments use the same runner and release pipeline when the task stream and budget support them. Read whole-system comparisons as a question about practical trade-offs, with ablations supporting narrower attribution. [Stage 2 hypotheses](../Stage%202/06_STAGE_3_HANDOVER.md#ranked-hypotheses) · [Experiment support](06_MVP_BLUEPRINT_AND_OBSERVABILITY.md#comparison-plan-support)

## Scope and limitations

Stage 1B reported 13 passing implementation tests and a trace of 14 scripted learning and 16 scripted evaluation executions. Code and trace inspection confirmed the distinction between separate run IDs and distinct evidence, and the value of version-specific evaluation. This is mechanical evidence. Genuine proposal quality, transfer, cost, generalisation and safe routine automation are still open. Corroboration can delay useful rare changes and repeat a common cause. A human and a limited evaluator can both miss a plausible bad rule. Controlled inputs, permissions and rollback bound the initial experiment's exposure. [Stage 1B trace](../Stage%201B/runs/scripted-demo.json) · [S2-01](../Stage%202/05_EVIDENCE_REGISTER.md#s2-01) · [Threat model](04_EVALUATION_GOVERNANCE_AND_SECURITY.md#threat-model-and-controls)

The primary runtime is one host, one active definition per experimental line, one underlying model and a trusted operator. Multi-user claims, production deployment and a universal plugin system require separate designs. The approximately $5 allowance discussed for later inference is a planning scenario. Its applicability depends on authorised model prices, trace sizes and required case counts. Stage 4 chooses the actual use case, datasets, metrics, decision thresholds and inference plan. Stage 3 is the design checkpoint.

## Repository inputs

Read the project brief, Stage 1 prompt and all Stage 1 outputs from main. Read the requested Stage 1B and Stage 2 documents on their dedicated branches, including the Stage 1B runner, models, state, checks, fixtures, tests and recorded trace. The earlier-stage files matched their copies on main by Git blob hash. Use that main revision as the base for the documentation branch. [Main snapshot](../README.md) · [Stage 1B snapshot](../Stage%201B) · [Stage 2 snapshot](../Stage%202)
