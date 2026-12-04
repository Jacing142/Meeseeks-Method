# Reproduce the study

The shortest check takes only Python and the files in this repository. From the repository root, run the following commands to recompute the publication tables and the 19 archived retrospective analyses. Neither command uses a model or needs an API key.

```shell
python experiments/publication/reproduce.py --check
python experiments/publication/replay_archive.py
```

The first command reads the original SQLite records and task banks and compares its results with the committed expectations. The second runs each historical analysis in a temporary copy, checks its output against the archived text and reports any formatting differences. The [evidence register](evidence.md) identifies the claims each calculation supports. The [corrections](corrections.md) distinguish the original registered findings from the publication's paired estimates, denominator changes and post-hoc analyses.

## A. Regenerate the analysis, figures and paper

**Installation.** Verification used Linux x86-64, CPython 3.12.16, SQLite 3.53.1 and Bash 5.2.37. The two live manifests record CPython 3.13.18 and SQLite 3.53.1. The archived analysis and corrected tables ran using the Python standard library. Original report generators, tests and scripted runs need the experiment packages.

On Linux, from the root of a disposable checkout, run the following commands. The constraints file captures the 47 resolved experiment packages used in the Linux verification environment. Each live run separately records its four pinned direct dependencies.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -c experiments/publication/tested-dependencies-linux-py312.txt -r experiments/meeseeks_run2/requirements.txt
python -c "import tiktoken; tiktoken.get_encoding('o200k_base')"
```

On Windows, use a fresh checkout with LF line endings, for example with `git -c core.autocrlf=false clone <repository-url>` for repositories obtained through Git. From its root in PowerShell, run the following commands. Python CLI instructions below are shared by both systems. Linux commands were executed in this release check. Native Windows and WSL execution have not been verified here.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r experiments/meeseeks_run2/requirements.txt
python -c "import tiktoken; tiktoken.get_encoding('o200k_base')"
```

The tokenizer warm-up downloads the 3,613,922-byte encoding on first use. The packaged SHA-256 is `446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d`. An air-gapped machine needs a compatible wheelhouse and the warmed tokenizer cache. Keep `TIKTOKEN_CACHE_DIR` consistent if preparing the cache on another machine. The environment freeze records the audit environment. The provider's historical server-side runtime is unavailable.

| From the repository root | Expected output |
|---|---|
| `python experiments/publication/replay_archive.py --reports --output ../meeseeks-replay` | 48 files verified. Saves 19 independent analysis texts, 12 Run 1 files and 17 Run 2 files in a **new** directory. The reports include both summaries and the Run 2 HTML dashboard. Source records stay in place. |
| `python experiments/publication/reproduce.py --check --output ../meeseeks-publication.json` | All publication tables match `expected.json`. The saved JSON includes paired table cells, method-10 intervals, token ratios, exposure intersections and the underlying denominators. |
| `python -m unittest discover -s experiments/publication -p 'test_*.py'` | Six tests, including paired interval, matched-task and exposure checks. In PowerShell the quoted pattern is accepted as shown. |
| `python experiments/publication/reproduce.py --check --figures paper/figures` | Rewrites `held-out-guides.png` and `routing-efficiency.png` from the calculated results. Install `matplotlib==3.10.8` in the rendering environment first. Choose a fresh directory instead of `paper/figures` to keep the released images intact. |
| `python paper/build_pdf.py` | Renders `paper/report.pdf` from the canonical manuscript and its figures using Pandoc, ReportLab and Noto fonts. Install `paper/requirements-pdf.txt` and the `pandoc` executable first. The tested renderer used Pandoc 3.1.11.1. See the font table in the build script for exact filenames. On Windows or a custom installation use `python paper/build_pdf.py --font-dir PATH_TO_FONTS`. |

The 48-file replay matched every archived value. In one release run 46 files were byte-identical and the two remaining files differed only in the display order of dictionary entries in `run2_agreement.txt` and `run2_candidates.txt`. A separate Bash run had only the latter cosmetic difference. The Python driver compares actual keys and values in those displays and reports any difference in line endings. All 29 generated Run 1/2 report products were byte-identical on Linux. Both regenerated PNGs also matched the released files byte-for-byte on the tested rendering stack. The original `bash experiments/independent_analysis/run_all.sh` remains available in a disposable checkout and writes to `experiments/independent_analysis/outputs/`. For manual generation from within the respective run directories, `python -m run1 report live --out regenerated` and `python -m run2 report live --out regenerated` generate the historical report bundles. [Archive replay code](../experiments/publication/replay_archive.py) · [Publication calculations](../experiments/publication/reproduce.py) · [Figure source](../experiments/publication/figures.py) · [PDF builder](../paper/build_pdf.py)

## B. Verify the experimental machinery

Use separate disposable checkout copies for commands that write data. `generate` replaces task banks. `dry-run` removes and rebuilds `dry_run/main` and `dry_run/budget_stop`. Keep the original run directories together. Run 2 imports Run 1, Run 1 imports Stage 5, and Stage 5 imports Stage 4 prompts, manifests and validators. Run 2's ledger also reads Run 1's ledger. The report and replay need these relationships even when only Run 2 results are of interest.

| Working directory | Command | Observed in the release check |
|---|---|---|
| `experiments/meeseeks_run1` | `python -m pytest tests -q` | 84 tests passed. |
| `experiments/meeseeks_run2` | `python -m pytest tests -q` | 49 tests passed. |
| `experiments/meeseeks_run1` | `python -m run1 verify-puzzles --independent` | 70 K&K labels verified against the scalar truth-table solver. |
| `experiments/meeseeks_run2` | `python -m run2 verify-tasks --independent` | 418 routing and 61 K&K bank labels verified. The bank includes cases reserved for checks and optional phases. |
| `experiments/meeseeks_run2` | `python -m run2 generate` | Generated `data/routing_tasks.json`, `data/kk_bank.json` and `hidden/routing.json` matched the three archived files byte-for-byte. |
| `experiments/meeseeks_run1` | `python -m run1 dry-run` | All 24 scripted checks passed. |
| `experiments/meeseeks_run2` | `python -m run2 dry-run` | All 42 scripted checks passed in the candidate check. |
| `experiments/meeseeks_run2` | `python -m run2 simulate-publication --p-affected .22 --p-regression .97` | The frozen 8+confirm rule accepted 0.2961 of simulated +0.20 affected-case changes. CLI defaults .35 and .85 are the earlier planning assumptions. |
| `archive/Stage 1B` and `archive/Stage 5` separately | `python -m unittest discover -s tests -q` | 13 prototype tests and 58 Stage 5 tests passed. |
| `archive/Stage 4` | `python datasets/validate_pilot.py --include-holdout` | The validator checked the 66 synthetic supplier cases and all 2,145 unordered pairs. |

A previous default Run 2 dry run exhausted its 10-cent **simulated** live-check/calibration bucket because parallel workers were holding reservations at the same time. The unchanged command passed on retry. For a repeatable sequential fixture, run `python experiments/publication/scripted_routing.py` from the root. This invokes the same fake model, prices, carry, checks and schedule with one worker in a temporary tree. It cannot select the live transport. Tests and fake outputs exercise implementation paths and provide no additional observations about model learning. [Scripted routing](../experiments/publication/scripted_routing.py) · [Original Run 1 guide](../experiments/meeseeks_run1/README.md) · [Original Run 2 guide](../experiments/meeseeks_run2/README.md)

**Historical output caveat.** In `run2_p_memory.txt` an `absent` value can mean the registered parser missed a gate inside compact, multi-gate prose. For all 27 persistent-agent instruction rewrites, direct text and gate-segmented extraction recover the three planted errors. The published interpretation uses the segmented output and source snapshots. Both run databases share a `manifest.protocol` digest inherited from Stage 4's historical pilot plan. Identify the live protocols by the frozen files and fingerprints in the historical index. The two original run stores, two ledgers and two decompressed persistent checkpoint databases all passed SQLite integrity checks. Matching output bytes establishes that the calculations can be replayed from the saved inputs. [Historical index](../archive/README.md) · [Gate-segmented parser](../experiments/independent_analysis/scripts/run2/gatetable.py) · [Recorded correction](corrections.md)

## C. Run a new live replication

These commands describe a **future paid replication**. No live command or model availability probe was executed during publication verification. Both experiments used the Responses API with model identifier `gpt-6-luna`, medium reasoning effort, structured outputs and `store:false`. K&K had a 16,000-token output cap. Run 2 fixed routing responses at 7,044 tokens after calibration. Prompts are archived as text and request-building code. To view them, run `python -m run1 show-docs` and `python -m run2 show-docs` in the corresponding run directories. The K&K generator seeds were `meeseeks-run1-2026-12-02` and `meeseeks-run2-kk-2026-12-02`. The routing master seed was `meeseeks-run2-routing-2026-12-02`. Individual task seeds and split labels are retained in the generated banks. A hosted alias, stochastic inference, cache behavior, concurrent timing and potential backend changes preclude exact replay of live answers and invoices. [Run 1 requests](../experiments/meeseeks_run1/run1/prompts.py) · [Run 2 requests](../experiments/meeseeks_run2/run2/prompts.py) · [Frozen Run 2 protocol](../experiments/meeseeks_run2/RUN2_PROTOCOL_FROZEN.md) · [Frozen schedule](../experiments/meeseeks_run2/config/schedule.json)

**Historical cost.** The Run 1 cap was $5. Run 2 used a $10 aggregate cap that counted Run 1. The ledgers recorded 670 and 3,227 call rows respectively, including 4 and 1 conservatively booked uncertain charges. Conservative charges were $1.31845 and $2.74655 ($4.06500 total). Cached-rate estimates were $0.92142 and $1.95105 ($2.87246 total). Historical rates per million tokens were $0.10 input, $0.01 cached input, $0.125 cache write and $0.50 output, with the documented long-context multipliers. Use the current actual tariffs, provider availability and approved budget for a new replication. [Run 1 price record](../experiments/meeseeks_run1/live/LIVE_CHECK.md) · [Run 2 price record](../experiments/meeseeks_run2/live/LIVE_CHECK.md)

**Start clean.** The packaged `live/` stores already contain completed units. Pointing `run` at these can cause a resume or a skip. From the repository root, the command below creates a new sibling copy without previous run outputs, prices or local credentials. Keep the activated environment outside this copy or continue using its absolute Python executable. The API key belongs in the new process environment or credential manager. Do not write it to either repository.

```shell
python -c "from pathlib import Path; from shutil import copytree, ignore_patterns; copytree(Path.cwd(), Path.cwd().with_name('meeseeks-replication'), ignore=ignore_patterns('.git', '.venv', 'live', 'dry_run', 'prices.local.json', '.env*', '__pycache__', '.pytest_cache'))"
```

In the new copy, start both run directories at their default `live/` location. This ensures Run 2 carries the **new** Run 1 ledger. A Run 2-only replication that deliberately carries the original Run 1 charges should explicitly record that decision and the original ledger fingerprint. In each run folder, copy `config/prices.example.json` to `prices.local.json`, set the applicable rates, source URL and today's UTC `verified_on` date, and arrange an authorised `OPENAI_API_KEY`. The run loaders enforce today's verified prices. Review the frozen schedule against the budget approved for this replication.

**Run 1.** From the new `experiments/meeseeks_run1` folder, set `MEESEEKS_LIVE` to `RUN1_AUTHORISED`. Bash uses `export MEESEEKS_LIVE=RUN1_AUTHORISED`; PowerShell uses `$env:MEESEEKS_LIVE='RUN1_AUTHORISED'`. The default full run omits the optional P-fresh condition, matching the historical run.

```shell
python -m run1 live-check
python -m run1 run
python -m run1 report live --out replicated-reports
```

**Run 2.** From the new `experiments/meeseeks_run2` folder, change `MEESEEKS_LIVE` to `RUN2_AUTHORISED`. The commands below illustrate a repeat of the published **fixed** schedule after current authorisation. The reset touches only the disposable copy. The previous owner's dated approvals record historical decisions. Inspect `live/CALIBRATION.md` and apply the predeclared criteria before continuing to the `main` phase. Any different schedule, calibration-based redesign, replacement model or new task bank defines a modified replication and should be recorded as such.

```shell
python -c "from pathlib import Path; import json; Path('config/approvals.json').write_text(json.dumps(dict(approvals=[])), encoding='utf-8')"
python -m run2 approve live-check --note "New replication approval for check and calibration"
python -m run2 live-check
python -m run2 calibrate --part preflight
python -m run2 calibrate --part main
python -m run2 schedule --current
python -m run2 approve main --note "New replication approval for the frozen schedule"
python -m run2 run
python -m run2 report live --out replicated-reports
```

The historical schedule used 8+confirm, six learning groups per replication, four core plus two extra H1 routing blocks, three core plus two extra K&K blocks and 16 core plus eight extra held-out tasks. The separate confirmatory block is conditional. The budget ledger reserves each call before dispatch and tracks uncertain charges. Retain new price records, software versions, model/version information actually returned, ledger, task fingerprints and output files under a distinct replication identifier. Compare new results by matched task and replication, keeping them separate from the 2026 records.
