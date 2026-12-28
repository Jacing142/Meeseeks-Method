# Reproduce the study

The shortest check needs only Python 3.12 or 3.13 and the files in this repository. From the repository root, run the following commands to recompute the publication tables, the supplementary measures cited in the paper and the 19 archived retrospective analyses. None of them uses a model, an API key or the network.

```shell
python experiments/publication/reproduce.py --check
python experiments/publication/supplementary.py --check
python -m unittest discover -s experiments/publication -p "test_*.py"
python experiments/publication/replay_archive.py
```

The first command reads the original SQLite records and task banks and compares its results with the committed `expected.json`. The second recomputes the measures added for the final manuscript (evidence EV22 to EV29) by a separate standard-library path. The tests recompute selected values a third way. The fourth runs each historical analysis in a temporary copy and compares its output with the archived text. The [evidence register](evidence.md) identifies the claims each calculation supports. The [corrections](corrections.md) distinguish the original registered findings from the publication's paired estimates and post-hoc analyses.

## Kinds of verification

These checks support different claims, and a pass of one kind does not imply the others.

| Kind | What it shows | Where used |
|---|---|---|
| Regression snapshot | The code still produces the values it produced when the expectations were written. It does not check that the method is right. | `reproduce.py --check` against `expected.json`; `supplementary.py --check` against `supplementary.json` |
| Independent recomputation | A value obtained by different code, such as raw CSV counts or a separately written statistic, agrees with the published one. | `test_independent.py`; the `--independent` label checks below |
| Byte-identical output | Regenerated files equal the archived or released files byte for byte. | Archive replay; Run 1 and Run 2 report bundles; `generate` |
| Pixel-identical image | Regenerated figures equal the released PNGs. This depends on the rendering stack. | `reproduce.py --figures` |
| Text-equivalent output | The text agrees after ignoring formatting such as dictionary display order or line endings. | Two archive replay files, noted below |
| Implementation test | Code paths behave as specified on fixed or fake inputs. These are not observations of model behaviour. | Run 1 and Run 2 `pytest`, dry runs, archive tests |

## Tokenizer

The Run 1 and Run 2 packages count tokens with tiktoken's `o200k_base` encoding. tiktoken downloads it once from `https://openaipublic.blob.core.windows.net/encodings/o200k_base.tiktoken` (3,613,922 bytes, SHA-256 `446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d`) and caches it under the file name `fb374d419588a4632f3f557e76b4b70aebbca790`. Warm the cache once with network access:

```shell
python -c "import tiktoken; tiktoken.get_encoding('o200k_base')"
```

For an offline machine, copy that cached file into a directory and set `TIKTOKEN_CACHE_DIR` to it. Any copy works if its SHA-256 matches; the encoding can also be rebuilt from the `bpe_ranks` field of `encoders/o200k_base.json` in the npm package `tiktoken` 1.0.22. If the encoding is missing, the packages stop with an error naming these steps; they never substitute another tokenizer. Commands that need it: Run 1 and Run 2 `pytest`, `dry-run` and `report`, `replay_archive.py --reports`, `scripted_routing.py` and every live command. The publication scripts, the plain archive replay, label verification, task generation, `simulate-publication`, the archive tests and the PDF build do not.

## A. Regenerate the analysis, figures and paper

**Installation.** The standard-library scripts were verified with CPython 3.12.16 and 3.13.18 on Linux x86-64 with SQLite 3.53.1. The two live manifests record CPython 3.13.18. Report generators, tests and scripted runs need the experiment packages. The constraints file captures the 47 resolved packages of the Linux verification environment; each live run separately records its four pinned direct dependencies.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -c experiments/publication/tested-dependencies-linux-py312.txt -r experiments/meeseeks_run2/requirements.txt
python -c "import tiktoken; tiktoken.get_encoding('o200k_base')"
```

On Windows, use a fresh checkout with LF line endings, for example `git -c core.autocrlf=false clone <repository-url>`, and in PowerShell run `py -3.12 -m venv .venv`, `.\.venv\Scripts\Activate.ps1`, then the same `pip` and tokenizer commands. Native Windows and WSL execution have not been verified.

| From the repository root | Expected output |
|---|---|
| `python experiments/publication/replay_archive.py --reports --output ../meeseeks-replay` | 48 files verified: 19 independent-analysis texts, 12 Run 1 files and 17 Run 2 files, written to a **new** directory. Source records stay in place. |
| `python experiments/publication/reproduce.py --check --output ../meeseeks-publication.json` | All publication tables match `expected.json`. The JSON adds paired cells, method-10 intervals, token ratios, exposure intersections and denominators. |
| `python experiments/publication/supplementary.py --output ../meeseeks-supplementary.json` | The measures for EV22 to EV29: H1 headroom, logic-puzzle contrasts, checks, per-defect stages, agreement by defect, held-out scores per replication and ledger costs. |
| `python -m unittest discover -s experiments/publication -p "test_*.py"` | 14 tests: six regression tests and eight independent recomputations. |
| `python experiments/publication/reproduce.py --check --figures ../meeseeks-figures` | Writes `learning-loop.png`, `routing-efficiency.png` and `held-out-guides.png` to the chosen directory. Needs `matplotlib==3.10.8`. Use a new directory to keep the released images intact. |
| `python paper/build_pdf.py --output ../meeseeks-report.pdf` | Renders the manuscript and its figures with Pandoc, ReportLab and Noto fonts. Install `paper/requirements-pdf.txt` and `pandoc` first, and pass `--font-dir PATH` if the fonts are not in a system location. Without `--output` it rewrites `paper/report.pdf`. Links point to the `main` branch of the repository; `--link-ref` selects another branch or tag. |

The released PDF was built with Pandoc 3.1.3, ReportLab 4.4.9, Pillow 13.0.0 and these font files:

| File | SHA-256 |
|---|---|
| NotoSerif-Regular.ttf | `19e72cd8d595fae5bd74a5206f5d938512e1183d4fed7abb1ec1be1d7efa5f88` |
| NotoSerif-Bold.ttf | `96656aa5cec8f1d6fd0e804c1fad397e1a1cfa082e6642124e0bda68cd8363ce` |
| NotoSerif-Italic.ttf | `749e80e313ef711f9373c6cce17c72297ef05490b3dcda7967d1d5d90bf1183f` |
| NotoSerif-BoldItalic.ttf | `c710c5b9cf354ae46e7a10472a08019b28220fafeb5887a482a76856f8f6fc0b` |
| NotoSans-Regular.ttf | `478c558ea716033cd60c03438f628dfa75694dcf6b5f6d505a2f05fd2b4f3823` |
| NotoSans-Bold.ttf | `1df075a380fc7cb898acf64c1f7b3b4dd780de3caa860178bf929de35817a913` |
| NotoSansMono-Regular.ttf | `65b5e2b2c4a1fba9ae8be1f026cb35b03dcb8886d9b2a4147054fde12f7e767d` |
| NotoSansMath-Regular.ttf | `d51afd5739c7ba6c44fcab35a88160e25dfb69a2d4ad0bd99533f8d894af1f96` |

Different fonts or versions change page layout but not content. A rebuild on 28 December 2026 with the Noto fonts packaged by Ubuntu gave the same 18 pages and the same extracted text. The PDF takes its creation date from the manuscript date, so rebuilding with the same inputs gives a stable date. That date is given only as “December 2026”, so the file's metadata reads 1 December 2026. It is a label, not the time of writing; the experiments ran on 2 December.

**Known advisories.** As of 28 December 2026, `pip-audit` lists open advisories for two pinned packages, and neither has a fixed release: `orjson` 3.13.0 (four, an indirect dependency of LangGraph) and `Pillow` 13.0.0 (one, used only for the PDF). In an instrumented run of both test suites the project imported `orjson` but never called it, and the PDF builder does not use the affected Pillow module. The pins are therefore unchanged, so that they match what was verified. The four commands at the top of this page use neither package. Check for newer releases before processing untrusted input or running a live replication.

The 48-file replay matched every archived value. In the first release checks, 46 files were byte-identical and two differed only in the display order of dictionary entries (`run2_agreement.txt` and `run2_candidates.txt`), which the driver compares as keys and values. That order can change between runs, so the byte-identical count may be 46, 47 or 48. All 29 generated Run 1 and Run 2 report products were byte-identical on Linux. The original `bash experiments/independent_analysis/run_all.sh` writes to `experiments/independent_analysis/outputs/`, so run it only in a disposable checkout. In each run directory, `python -m run1 report live --out regenerated` and `python -m run2 report live --out regenerated` regenerate the historical report bundles. They refuse to run if `run.sqlite` is missing and read from a temporary copy, so the original store is never opened for writing. [Archive replay code](../experiments/publication/replay_archive.py) · [Publication calculations](../experiments/publication/reproduce.py) · [Supplementary calculations](../experiments/publication/supplementary.py) · [Figure source](../experiments/publication/figures.py) · [PDF builder](../paper/build_pdf.py)

## B. Verify the experimental machinery

Use separate disposable checkout copies for commands that write data. `generate` replaces task banks. `dry-run` removes and rebuilds `dry_run/main` and `dry_run/budget_stop`. Keep the original directories together, because the code depends on the archive at run time: Run 2 imports Run 1, Run 1 imports `archive/Stage 5`, and Stage 5 imports Stage 4 prompts, manifests and validators. Run 2's ledger also reads Run 1's ledger. Stage 5 hashes every Stage 4 file listed in `archive/Stage 4/manifests/artifact_integrity.json` and refuses to run if any has changed, so Stage 4 files are published unedited.

| Working directory | Command | Expected result |
|---|---|---|
| `experiments/meeseeks_run1` | `python -m pytest tests -q` | 84 tests passed. |
| `experiments/meeseeks_run2` | `python -m pytest tests -q` | 49 tests passed. |
| `experiments/meeseeks_run1` | `python -m run1 verify-puzzles --independent` | 70 K&K labels verified against the scalar truth-table solver. |
| `experiments/meeseeks_run2` | `python -m run2 verify-tasks --independent` | 418 routing and 61 K&K bank labels verified. The bank includes cases reserved for checks and optional phases. |
| `experiments/meeseeks_run2` | `python -m run2 generate` | Generated `data/routing_tasks.json`, `data/kk_bank.json` and `hidden/routing.json` matched the three archived files byte-for-byte. |
| `experiments/meeseeks_run1` | `python -m run1 dry-run` | All 24 scripted checks passed. |
| `experiments/meeseeks_run2` | `python -m run2 dry-run` | All 42 scripted checks passed. |
| `experiments/meeseeks_run2` | `python -m run2 simulate-publication --p-affected .22 --p-regression .97` | The frozen 8+confirm rule accepted 0.2961 of simulated +0.20 affected-case changes. CLI defaults .35 and .85 are the earlier planning assumptions. |
| `archive/Stage 1B` and `archive/Stage 5` separately | `python -m unittest discover -s tests -q` | 13 prototype tests and 58 Stage 5 tests passed. |
| `archive/Stage 4` | `python datasets/validate_pilot.py --include-holdout` | The validator checked the 66 synthetic supplier cases and all 2,145 unordered pairs. |

Both `pytest` rows and both dry runs need the [tokenizer](#tokenizer). Without it, 66 of 84 Run 1 tests and 38 of 49 Run 2 tests pass, and the rest stop with an error naming the missing file. On 28 December 2026 every row above was rerun on Linux with CPython 3.12 and the tokenizer present, and gave the expected result. Relative to the development code, the published run packages differ only in giving an actionable tokenizer error and making `report` read-only; neither change alters a calculation.

A previous default Run 2 dry run exhausted its 10-cent **simulated** live-check/calibration bucket because parallel workers were holding reservations at the same time. The unchanged command passed on retry. For a repeatable sequential fixture, run `python experiments/publication/scripted_routing.py` from the root. This invokes the same fake model, prices, carry, checks and schedule with one worker in a temporary tree. It cannot select the live transport. Tests and fake outputs exercise implementation paths and provide no additional observations about model learning. [Scripted routing](../experiments/publication/scripted_routing.py) · [Original Run 1 guide](../experiments/meeseeks_run1/README.md) · [Original Run 2 guide](../experiments/meeseeks_run2/README.md)

**Historical output caveat.** In `run2_p_memory.txt` an `absent` value can mean the registered parser missed a gate inside compact, multi-gate prose. For all 27 persistent-agent instruction rewrites, direct text and gate-segmented extraction recover the three planted errors. The published interpretation uses the segmented output and source snapshots. Both run databases share a `manifest.protocol` digest inherited from Stage 4's historical pilot plan. Identify the live protocols by the frozen files and fingerprints in the historical index. The two original run stores, two ledgers and two decompressed persistent checkpoint databases all passed SQLite integrity checks. Matching output bytes establishes that the calculations can be replayed from the saved inputs, not that the original analyses were correct. [Historical index](../archive/README.md) · [Gate-segmented parser](../experiments/independent_analysis/scripts/run2/gatetable.py) · [Recorded correction](corrections.md)

## C. Run a new live replication

These commands describe a **future paid replication**. No live command or model availability probe was executed during publication verification. Both experiments used the Responses API with model identifier `gpt-6-luna`, medium reasoning effort, structured outputs and `store:false`. K&K had a 16,000-token output cap. Run 2 fixed routing responses at 7,044 tokens after calibration. Prompts are archived as text and request-building code. To view them, run `python -m run1 show-docs` and `python -m run2 show-docs` in the corresponding run directories. The K&K generator seeds were `meeseeks-run1-2026-12-02` and `meeseeks-run2-kk-2026-12-02`. The routing master seed was `meeseeks-run2-routing-2026-12-02`. Individual task seeds and split labels are retained in the generated banks. A hosted alias, stochastic inference, cache behavior, concurrent timing and potential backend changes preclude exact replay of live answers and invoices. [Run 1 requests](../experiments/meeseeks_run1/run1/prompts.py) · [Run 2 requests](../experiments/meeseeks_run2/run2/prompts.py) · [Frozen Run 2 protocol](../experiments/meeseeks_run2/RUN2_PROTOCOL_FROZEN.md) · [Frozen schedule](../experiments/meeseeks_run2/config/schedule.json)

**Historical cost.** The Run 1 cap was $5. Run 2 used a $10 aggregate cap that counted Run 1. The ledgers recorded 670 and 3,227 call rows respectively, including 4 and 1 conservatively booked uncertain charges. Conservative charges were $1.31845 and $2.74655 ($4.06500 total). Cached-rate estimates were $0.92142 and $1.95105 ($2.87246 total). The author reported actual combined API charges of $3.02. The conservative charges were budget accounting, not spending. None of these figures covers development or review work. Historical rates per million tokens were $0.10 input, $0.01 cached input, $0.125 cache write and $0.50 output, with the documented long-context multipliers. Use the current actual tariffs, provider availability and approved budget for a new replication. [Run 1 price record](../experiments/meeseeks_run1/live/LIVE_CHECK.md) · [Run 2 price record](../experiments/meeseeks_run2/live/LIVE_CHECK.md)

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

**Run 2.** From the new `experiments/meeseeks_run2` folder, change `MEESEEKS_LIVE` to `RUN2_AUTHORISED`. The commands below illustrate a repeat of the published **fixed** schedule after current authorisation. The reset touches only the disposable copy. The existing approvals record the original study's decisions and should not be reused. Inspect `live/CALIBRATION.md` and apply the predeclared criteria before continuing to the `main` phase. Any different schedule, calibration-based redesign, replacement model or new task bank defines a modified replication and should be recorded as such.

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

The historical schedule used 8+confirm, six learning groups per replication, four core plus two extra H1 routing blocks, three core plus two extra K&K blocks and 16 core plus eight extra held-out tasks. The separate confirmatory block is conditional. The budget ledger reserves each call before dispatch and tracks uncertain charges. Retain new price records, software versions, model/version information actually returned, ledger, task fingerprints and output files under a distinct replication identifier. Compare new results by matched task and replication, keeping them separate from the original records.
