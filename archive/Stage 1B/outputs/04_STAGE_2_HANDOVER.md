# 04 · Stage 2 handover

## Checkpoint

Stage 1B delivered a functioning exploratory lifecycle, synthetic fixtures, a deterministic checker, tests, and a versioned approval path. The recorded exercise used scripted task and reflection replies. It verified the mechanics of distinct-evidence gating, operator decisions, inheritance and restore. Genuine LLM trials are outstanding because the environment lacked a usable no-new-charge model path. The optional local-model runner is ready for setup. Stage 2 requires a separate commission.

Repository [Jacing142/Meeseek](../../README.md) · branch [stage-1b-exploratory-prototype](..)

## Decisions to preserve

- Fresh logical instances use the active approved creation definition for their type. The next run gets the current task and approved definition only. Model weights are outside this lifecycle.
- The executing agent independently selects at most one ADD, REMOVE, MODIFY or VALIDATE contribution and can abstain. It attempts reflection after ordinary success or failure. A crash record with no original reflection is distinct evidence.
- Two distinct supporting task runs are the initial configurable threshold. Shared evidence weakens independence. Human approval is required initially, following evaluation in this prototype.
- Improvement includes quality, reliability, efficiency, cost, speed and resource use. A validation records relevant evidence for an existing rule without automatically editing it.
- The synthetic task is a Stage 1B fixture. The actual MVP use case and long-term stack remain open.
- Keep genuine approvals and genuine model outputs explicitly distinguishable from fixture decisions and outputs. Any newly paid inference or infrastructure requires user approval.

## Retrieve and reproduce

| Read or run | Use |
|---|---|
| [Project brief](../../PROJECT_BRIEF.md), [Stage 1 prompt](../../README.md#from-concept-to-experiment), [matrix](../../Stage%201/01_COMPARISON_MATRIX.md), [report](../../Stage%201/02_STAGE_1_RESEARCH_REPORT.md), [evidence register](../../Stage%201/03_EVIDENCE_REGISTER.md), [research handover](../../Stage%201/04_STAGE_2_HANDOVER.md) | Project decisions, prior art, evidence strength, baseline alternatives and research gaps. Apply the Stage 1B decisions above where the earlier documents record a pending choice. |
| [Stage 1B README](../README.md) and [implementation summary](01_IMPLEMENTATION_SUMMARY.md) | Setup, CLI, file layout and operational assumptions. |
| [Observation log](02_OBSERVATION_LOG.md), [demo trace](../runs/scripted-demo.json) and [open questions](03_OPEN_QUESTIONS.md) | Actual software observations, simulated data and decisions, metrics, limitations and candidate follow-ups. |

From `Stage 1B/`, run `python3 -m unittest discover -s tests -v` and `python3 -m fixtures.demo`. The Python package has no external dependencies. The optional genuine mode uses a loopback-only Ollama chat endpoint with a pinned installed model digest. Configure a fresh state directory for each condition.

## Mechanics established in the exercise

- Seeding an experiment creates a Git-backed approved definition. Each run pins a creation revision, stores checker feedback, and writes a separate pending edit or validation after a completed reflection. The active registry accepts changes through operator commands only.
- Replay produced two runs but one evidence group. A distinct second packet enabled corroboration. Formatting normalisation grouped exact procedure text with the same canonical scope and intended effect. An apparent paraphrase needed an explicit confirmation before its evidence counted toward the representative candidate. Conflicting effects were reviewed separately.
- One scripted candidate preserved three baseline passes and recovered the fourth check. A conflicting proposal reached the same corroboration threshold and lost two baseline passes. The check blocked its approval. Simulated operator decisions covered rejection, promotion and restore. A fresh worker inherited the promoted rule and a later worker inherited the restored content.
- All 13 tests passed. The demo comprised 14 scripted learning runs and 16 scripted evaluations. A normal task failure, a malformed answer and an interrupted call left distinct records. One validation remained separate from the prompt. The security tests exercised invalid proposal fields and a protected target in a toy boundary with a tool-free model adapter.
- Zero genuine model runs and zero genuine approvals were recorded. Task quality, authorship value, independence across real sources, causal validation effectiveness, abstention behaviour, model costs and resistance to malicious instructions remain unmeasured.

## Recommended continuation, if commissioned

1. **Feasibility first.** Compare candidate workflow patterns by verifiable feedback, recurrence of independent problems, cost of mistakes, operator review burden and credible user value. Use the highest-priority Stage 1 evidence (F005, F013, F018, F020–F021 and F027) and the Stage 1B findings to frame the trade-offs.
2. **Keep the model questions empirical.** If local access becomes available, run the documented first batch of eight learning cases and use the fixed regression cases if a candidate qualifies. Capture every attempt and all advice generated, including failed outputs and abstentions. Use fresh post-approval runs only after a genuine operator decision. Keep the scripted trace as a mechanics check.
3. **Compare authorship on identical evidence.** A separate reviewer can be shown this run's complete visible transcript and feedback. Later experimentation should align feedback, model, input scope and budgets and measure proposal usefulness, harmful attribution, duplication, time and token count.
4. **Compare competent alternatives.** Carry forward a static fresh agent, a periodic batch reviewer or optimiser, and a selective-memory persistent agent. Evaluate the value of independent worker proposals and human-governed updates in a workflow where quality changes matter.
5. **Defer permanent design and formal claims.** Leave the production approval architecture, semantic matching, workflow selection, sequestered datasets and statistical experiment to their commissioned stages. Account for review, delayed promotion, repeated evaluations, context growth and rollback in all cost models.

The next assistant should start with the requested stage and report its completion criteria. Stage 1B's code can be used as an instrument or replaced. Its fixture and regression results do not establish quality or cost improvements under a live model.
