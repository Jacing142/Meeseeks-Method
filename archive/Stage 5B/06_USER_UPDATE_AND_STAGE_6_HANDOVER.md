# Windows update and Stage 6 handover

**Stage 5B is ready for offline use.** The new logic pilot has 56 reproducible development-side puzzles and a private generator for 12 terminal cases. A case can have a unique solution, multiple valid answers or no consistent answer. The solver checks which is true. Actual model difficulty and whether the agent benefits from a procedure change are open questions.

| Revision | Value |
|---|---|
| GitHub branch | [stage-5b-benchmark-expansion](../README.md) |
| Tested Stage 5B code, frozen manifests and reports 01–05 | [2e1ea99ab531eac4d9004e8d8598c8820d3ddc66](../README.md) |
| Parent on main | `81384a9989bfd02d69e761a3ba98f0e15d62e7fd`, with the same tree as completed Stage 5 `06cf754392bf80735debaff7ff5ee89bcc3071ab` |
| Handover revision | The documentation-only child commit adds this guide. The verification commands below print its full SHA and check the application tree against the exact tested revision. |

## Update your existing installation

From the PowerShell window you previously used for the dashboard, stop the server with **Ctrl+C**. If you prefer to keep the old dashboard running, open a second terminal in that checkout and use port 8766 for the new dashboard. Run these commands from anywhere inside the existing repository.

```powershell
$repo = git rev-parse --show-toplevel
if ($LASTEXITCODE -ne 0) { throw 'Open PowerShell inside your existing Meeseek checkout.' }
Set-Location -LiteralPath $repo
git fetch origin stage-5b-benchmark-expansion
if ($LASTEXITCODE -ne 0) { throw 'Fetch failed. Check the GitHub connection.' }
git switch stage-5b-benchmark-expansion
if ($LASTEXITCODE -ne 0) { throw 'Git could not switch branches. Keep your local edits and inspect git status.' }
git merge --ff-only origin/stage-5b-benchmark-expansion
if ($LASTEXITCODE -ne 0) { throw 'The local branch has diverged. Inspect git status before continuing.' }
git rev-parse HEAD
$tested = '2e1ea99ab531eac4d9004e8d8598c8820d3ddc66'
git diff --exit-code $tested HEAD -- 'Stage 5'
if ($LASTEXITCODE -ne 0) { throw 'The application differs from the tested release.' }
Set-Location -LiteralPath (Join-Path $repo 'Stage 5')
```

The existing Python 3.12 environment is sufficient. No dependency installation is needed for Stage 5B.

```powershell
$py = (Resolve-Path '.runtime/venv/Scripts/python.exe').Path
& $py -m meeseeks check
& $py -m meeseeks logic-check
& $py -m unittest discover -s tests -q
```

If you previously used the system Python without a virtual environment, replace `& $py` with `py -3.12` in the commands. The expected results are **54 supplier records**, **56 verified logic records** and **58 passing Stage 5 tests**. The optional older prototype suite can be run from `Stage 1B` with the same Python and `-m unittest discover -s tests -q`.

## Open the new demo

```powershell
& $py -m meeseeks logic-demo
& $py -m meeseeks --db .runtime/logic-demo.sqlite dashboard --port 8766
```

Open [Difficulty and transfer](http://127.0.0.1:8766/?v=difficulty). **Comparisons** shows the matched executor/reviewer dispositions. **Instruction repair** shows the separate clean, defective and repaired conditions. **Definitions** shows the approved change and rollback. All results in this demo are scripted. Expect **266 calls**, **four evaluation receipts**, **two simulated approvals**, **five controlled probes** and **$0** spent.

The supplier dashboard continues to use its existing default file. To open it, run `& $py -m meeseeks dashboard` and visit [the original dashboard](http://127.0.0.1:8765/). If either port is occupied, choose a different port in the command and URL.

## Generate or inspect cases

`logic-check` and `logic-demo` automatically generate the registered bank in memory. To inspect it on disk, export to a **new** directory. These optional offline commands use separate input and evaluator folders.

```powershell
& $py -m meeseeks logic-export .runtime/logic-bank-v1
& $py -m meeseeks logic-export .runtime/logic-practice-v2 --seed practice-v2
```

The registered public digest is `82fbab369ad16f42a007f8e6f4ba36778613d66c020a1ffd0d19de148d28c880`. The second command makes an unregistered practice draw. The learner receives an individual public packet. Keep the evaluator folder, configuration, manifests, draws and SQLite files outside its context.

## Decisions before a genuine run

1. Decide whether to commission the **logic-only calibration and gated pilot** under one aggregate $5 allowance. Read the [revised Stage 6 plan](05_REVISED_STAGE_6_PILOT.md). The offline demo satisfies Stage 5B without any further expenditure.
2. Assign the operator, blinded grounding reviewer and holdout custodian; record any overlapping roles. A custodian can create the terminal draw before observation using `& $py -m meeseeks logic-vault 'D:/controlled/new-logic-vault'` on a restricted path outside the checkout. Use a path on a drive that actually exists. Give the operator only the printed SHA-256 commitment and count, never the key. Back up the vault under the same access controls. Use one fixed ledger for all hosted work, including custody.
3. The logic labels have two independent mechanical checks and need no manual relabelling. The five blinded supplier reviews matched all 54 answers. If supplier triage is later selected for live evaluation, adjudicate the flagged carrier-visibility case and freeze any amendment before observation. The eight proposals in the independent review remain supplemental.
4. Before enabling paid execution, verify actual Standard account pricing, tax/region/cache settings, free or otherwise accounted input-token counts, returned model IDs, tokenizer and strict schemas. Check that the developer checkout excludes the original Stage 4 sequestered directory. Review the inherited operating and custody instructions. [Stage 5 live setup](../Stage%205/outputs/06_STAGE_6_READINESS_AND_HANDOVER.md)
5. **Only after a separate Stage 6 decision**, the original commission command takes `--dataset logic --commitment <the-custodian-digest>`. Thereafter use the existing `--live pretest`, qualification review, freeze, H1, screen, recheck, approval, inherit and terminal-freeze sequence. The terminal custodian supplies the logic vault directory to the original `--live holdout` command. The pilot records the family and commitment once. There is no reason to run those commands in Stage 5B.

Offline verification ran on Linux with Python 3.12.16. The PowerShell update targets the previously installed Windows environment; the update has not been executed on that computer. Hosted provider acceptance, empirical grade boundaries and a live holdout draw remain outstanding by design.
