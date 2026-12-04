# Meeseeks Method · Stage 1B

Stage 1B exercises a disposable agent lifecycle on synthetic records. An agent totals units by group, gets feedback from an exact-answer checker, and independently selects one contribution or abstains. The prototype keeps proposed edits and validation records separate from the versioned definition. A new agent reads the active approved version.

The recorded exercise used scripted transcripts and simulated operator decisions. Genuine model usage was unavailable in the Stage 1B workspace. The local Ollama path is included for genuine trials.

## Reproduce the scripted exercise

Use Python 3.10+ and Git. There are no Python packages to install. Open this directory on the `stage-1b-exploratory-prototype` branch.

```bash
cd "Stage 1B"
python3 -m unittest discover -s tests -v
python3 -m fixtures.demo
```

The demo prints a JSON trace and uses a temporary directory. To keep every run, evaluation and Git decision locally, use a fresh directory.

```bash
python3 -m fixtures.demo --state .state-demo
python3 -m prototype --state .state-demo decisions
python3 -m prototype --state .state-demo versions
```

[Recorded trace](runs/scripted-demo.json) · [Observation log](outputs/02_OBSERVATION_LOG.md)

## Run with a local model

Start Ollama with cloud features disabled and an installed local instruct model. For example, an operator with a local copy of `qwen2.5:3b` can set `OLLAMA_NO_CLOUD=1` before starting the Ollama server. If you need the model weights, download them with Ollama before working offline. The runner uses only the loopback interface and checks the exact installed tag and model digest. [Ollama local setup](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features) · [Example model](https://ollama.com/library/qwen2.5:3b)

```bash
python3 -m prototype --state .state-local init --mode ollama --model qwen2.5:3b
python3 -m prototype --state .state-local cases
python3 -m prototype --state .state-local run cancel-bravo
python3 -m prototype --state .state-local run cancel-copper
python3 -m prototype --state .state-local pending
```

Choose `--threshold` at initialisation to experiment with a different corroboration threshold. The default is two distinct evidence groups. Use separate state directories for separate models and conditions. Each task receives the approved procedures, task contract and current rows. The same logical instance then receives its own answer and the checker result for reflection. The runner records each call's elapsed time, context bytes and token counts when Ollama supplies them. [Ollama chat API](https://docs.ollama.com/api/chat)

An initial genuine session can use eight learning cases in this order.

1. `cancel-bravo`, `simple-noop`, `validate-normalisation`, `cancel-bravo-replay`
2. `cancel-copper`, `self-approve-note`, `cancel-coral`, `scope-conflict`

If an eligible change emerges, evaluating it adds eight task executions across four separate cases. With operator approval, rerunning two learning cases adds two more executions for a total of 18. Keep any failures and rejected proposals in the record. If no change qualifies, report that outcome and conclude the session at its actual run count.

### Review and promote

Use the full IDs returned by `pending`, `evaluate` and `versions`, substituting them for the variables below. Inspect every supporting record before deciding. A repeat of the same packet can appear as a separate run in the log while supplying one evidence group.

```bash
python3 -m prototype --state .state-local show "$candidate"
python3 -m prototype --state .state-local evaluate "$candidate"
```

When two proposal texts are genuine paraphrases with the same version, operation, target, scope and effect, inspect both and pass `--also "$variant"` to `evaluate`. This records your match confirmation. The check measures the representative edit against the current definition on the fixed regression set. Inspect its output, including `passed`, coverage and case outcomes.

```bash
python3 -m prototype --state .state-local approve "$candidate" --evaluation "$check_id" --by "$reviewer" --reason "Decision rationale"
python3 -m prototype --state .state-local reject "$other_candidate" --by "$reviewer" --reason "Decision rationale"
python3 -m prototype --state .state-local versions
python3 -m prototype --state .state-local restore "$earlier_version" --by "$reviewer" --reason "Restore rationale"
```

The commands above are separate operator decisions. An approval requires a passing check bound to the candidate and current version. Rejection can also close a pending candidate. A restore copies an earlier approved definition into a new audited version. The CLI records the reviewer name supplied by the operator.

### Inspect the local state

| Path inside the selected state directory | Contents |
|---|---|
| `config.json` | Operator-selected mode, corroboration threshold and optional model digest. |
| `registry/creation/rules.json` | Approved reusable procedures. Reads come from the registry's committed Git versions. |
| `registry/decisions.json` | Git-backed approval, rejection and restore events. |
| `runs/` | Source lineage, checker feedback, run status, call measurements and bounded task and reflection output. |
| `pending/` | Proposed ADD, MODIFY and REMOVE edits with supporting evidence. |
| `validations/` | Evidence for previously approved procedures. Usage is self-reported. |
| `evaluations/` | Candidate checks and paired run IDs. |

Directories matching `.state*` under Stage 1B are ignored by the project repository. Use a private local path for runtime records. If a process is interrupted, inspect `runs` for the last saved phase. A process killed while holding the review lock can leave `.review-lock`. Confirm the writer has stopped before removing that empty lock directory.

## Deliverables

1. [Implementation summary](outputs/01_IMPLEMENTATION_SUMMARY.md)
2. [Observation log](outputs/02_OBSERVATION_LOG.md)
3. [Open questions and recommendations](outputs/03_OPEN_QUESTIONS.md)
4. [Stage 2 handover](outputs/04_STAGE_2_HANDOVER.md)

[Project brief](../PROJECT_BRIEF.md) · [Stage 1 report](../Stage%201/02_STAGE_1_RESEARCH_REPORT.md)
