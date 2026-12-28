# 01 · Implementation summary

Stage 1B implements the Meeseeks lifecycle in Python using one agent type and a synthetic unit-totalling task. Git versions the approved definition in a small local registry. JSON keeps rules, evidence, checks and decisions directly inspectable. The prototype runs with Python's standard library and Git. The optional live driver uses a local Ollama server.

## Lifecycle and trust boundary

```mermaid
flowchart TD
    A["Approved Git version"] --> B["Fresh task context"]
    B --> C["Exact-answer check"]
    C --> D["Executor reflection"]
    D --> E["Pending edit"]
    D --> F["Validation or abstention"]
    E --> G["Corroboration"]
    G --> H["Regression check"]
    H --> I["Operator decision"]
    I --> A
```

| Mechanism | Implementation |
|---|---|
| **Creation and inheritance** | A seed file holds two procedures with stable IDs. A fresh run pins one approved Git version and passes its procedures into a new context. It inherits only after an operator-approved commit. |
| **Task contract and feedback** | Each synthetic row has an ID, revision, state, group and signed unit count. The current revision determines eligibility. Authoritative rules and comparison code live outside the editable procedures. The checker reports exact group-level differences or an output format error. Reference answers and other cases stay outside the task request. |
| **Same-executor reflection** | A second call reuses this run's own task messages and answer, then adds the checker evidence and first-call measurements. Reflection is attempted after ordinary task failure, including an invalid answer. The harness logs a backend interruption separately. |
| **One contribution** | The harness accepts one schema-checked object. It supports ADD, MODIFY, REMOVE, VALIDATE and ABSTAIN. It attaches the originating run, version, source and verified observation. The agent supplies its own reasoning, evidence claim, applicable scope, expected benefit, confidence and risks where relevant. |
| **Pending and corroboration** | Exact edits match across spacing differences when their normalised scope and intended effect agree on the same version, operation and target. Differently worded candidates with identical labels are flagged for optional operator confirmation. Other candidates stay separate. Two evidence groups are required by default. Equal packet origins or canonical row digests connect runs transitively into a single group. |
| **Evaluation and approval** | The harness runs the current definition and candidate on four fixed regression cases, with reflection switched off for these cases. A candidate needs a completed check, at least one passing case and zero losses on baseline passes. The approval command confirms current eligibility and binds the receipt, rule digest, mode and version. |
| **Decision and recovery** | The operator can approve or reject with a name and rationale. A Git commit publishes rules and decision together. Rejecting a proposal preserves the original creation version. Restoring previous content creates a new version, so an earlier receipt stays stale. |
| **Positive validation** | A successful task with self-reported use of a supplied procedure can produce a separate validation record. The record shows an association between reported use and a correct result. The creation file gains no instruction from this action. |
| **Isolation** | The model receives text inputs and returns text. The adapter exposes zero tools. Only typed changes to a procedure ID can enter pending. Approval, evaluation, thresholds and permissions are owned by the runner. Fixture data and keys outside the proposal schema carry no authority. A human still reviews the meaning of every edit. |

The local registry applies a write lock during review and commits both approved files together. Runs pin the committed version at start and save the task outcome before reflection. Incomplete contribution records are excluded from promotion. State directories are disposable and scoped to one experimental condition.

## Choices and simplifications

- **One fixture, one type.** Numeric records offer a transparent reference answer and cover recurring errors, straightforward successes and ambiguity in proposed amendments. This fixture was selected for Stage 1B. The actual MVP use case remains open.
- **Constrained edits.** A contribution can change one short procedural rule. Static task semantics, tools and policy stay outside the editable file. The prototype delegates text safety to schema boundaries, a small behavioural check and operator review.
- **Conservative matching.** Canonical fields offer explainable matches. Uncertain wording can be reviewed manually where the supplied labels agree. Broader paraphrase resolution and detection of latent contradictions remain open.
- **Separate evidence lanes.** Fixture and Ollama experiments use different state directories. Fixture decisions are tagged `simulated_fixture`. The operator's CLI identity field is a local assertion.
- **Minimal evaluation.** The small repeated regression set detects certain losses. A candidate can pass with unchanged scores. Time and correctness trade-offs, formal holdout policy, review authentication, conflict rebasing, and cross-type inheritance are open design work.

## Verification and limitations

**13 tests passed** on Python 3.12.14 and Git 2.56.1. Coverage included response validation, failed-task reflection, interrupted reflection, fresh context, duplicate-lineage collapse, configurable threshold, paraphrase handling, invalid approval attempts, rejection, version inheritance, restores and a mocked local-model protocol. The public CLI demo also used the running prototype across 14 scripted learning executions and 16 scripted evaluation executions. [Scripted trace](../runs/scripted-demo.json) · [Observations](02_OBSERVATION_LOG.md)

The local model preflight returned a connection refusal. The subscription-backed Codex app server failed to initialise its state in this read-only runtime before any inference. Genuine LLM task, reflection, timing and token results are unavailable. A separate CLI smoke check sent the task and reflection through a local HTTP stub and verified message isolation and the token fields. [Local trial setup](../README.md#run-with-a-local-model)

The prototype assumes a trusted host operator and bundled synthetic data. It has no production identity, permission service, semantic verifier, redaction pipeline or tenant boundary. Common model, prompt and verifier biases can remain across different source packets. A fixed and repeated regression set offers limited coverage. These choices preserve the Stage 1B user decisions on abstention, outcome-grounded self-reflection, adjustable corroboration and human approval.
