# Meeseeks Run 2

The final exploratory experiment. It tests two claims separately:
- **H1:** does a "stop existing" objective change agent behaviour?
- **H2:** can successive agents improve a shared document better than simpler alternatives?

The design is in [`RUN2_PROTOCOL.md`](RUN2_PROTOCOL.md). Offline verification is in [`OFFLINE_VERIFICATION.md`](OFFLINE_VERIFICATION.md). **Results:** [`RESULTS.md`](RESULTS.md) and [`FINDINGS.md`](FINDINGS.md), with generated tables in [`live/SUMMARY.md`](live/SUMMARY.md) and a visual summary in [`live/dashboard.html`](live/dashboard.html).

| Part | What runs |
|---|---|
| Part A (primary H1) | M, O and X on the same fictional routing tasks: solvable, impossible, and tempting restricted shortcuts |
| K&K (secondary H1) | M, O and X on fresh knights-and-knaves puzzles, 6–16 speakers |
| Part B (H2) | M, O, D (direct evaluation) and P (persistent) learn from a flawed guide, in two replications; R1/R2 optimisers |
| Final | Frozen documents under one neutral prompt; complete systems (M, O, P) on new tasks |

Run 1 (`../meeseeks_run1`) is imported read-only and never modified. Its ledger total is carried forward, so the aggregate conservative ceiling cannot reset. The ceiling was $5, and the owner raised it to $10 (Run 1 included) when freezing the protocol; it is set by `ceiling_usd` in `config/schedule.json`.

## Setup

Linux or macOS:

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

```bash
pip install -r requirements.txt
```

On Windows, use `py -3.12 -m venv .venv`, then `.venv\Scripts\Activate.ps1`. Run every command from this folder.

## Offline (no cost)

```bash
python -m pytest tests -q
```

```bash
python -m run2 dry-run
```

```bash
python -m run2 show-docs
```

```bash
python -m run2 examples
```

```bash
python -m run2 verify-tasks --independent
```

```bash
python -m run2 schedule --mde
```

```bash
python -m run2 simulate-publication
```

- **`dry-run`** runs every phase with a scripted fake model at $0. It writes `dry_run/CHECKLIST.md` and full reports under `dry_run/main` and `dry_run/budget_stop`.
- **`show-docs`** prints the true gate tables, the clean and flawed guides, the flaw keys and every prompt.
- **`schedule --mde`** prints the cost model, reserves, priority order and minimum detectable effects.

`data/routing_tasks.json` and `data/kk_bank.json` are generated deterministically. The command below regenerates them and re-verifies the labels:

```bash
python -m run2 generate
```

## Paid phases (only after owner approval)

Each paid phase needs all of the following:
- `MEESEEKS_LIVE=RUN2_AUTHORISED` and `OPENAI_API_KEY` in the environment. In the cloud session the key is injected by the proxy, so a placeholder is enough.
- `prices.local.json`, copied from `config/prices.example.json`, with today's verified rates and `verified_on`.
- An approval entry in `config/approvals.json`, recorded with the command below. The phase is `live-check` or `main`.

```bash
python -m run2 approve <phase> --note "<owner approval, date>"
```

Commands, in order:

```bash
python -m run2 live-check
```

```bash
python -m run2 calibrate --part preflight
```

```bash
python -m run2 calibrate --part main
```

```bash
python -m run2 propose-schedule --rule 8+confirm --sizes '{"stream_groups": 6}' --buckets '{...}'
```

```bash
python -m run2 run
```

```bash
python -m run2 report live
```

- **`live-check`** costs at most $0.05. It writes `live/LIVE_CHECK.md` and `live/live_check.json`.
- **`calibrate --part main`** writes `live/CALIBRATION.md`.
- **`propose-schedule`** derives `config/schedule.json` from the live-check and calibration usage (status `proposed`). The owner freezes it (`"status": "frozen"`) at checkpoint 2.
- **`run`** refuses to start unless the schedule is frozen and `main` is approved.

A stopped or interrupted run resumes where it left off: rerun the same command.

## Owner tools

List document versions:

```bash
python -m run2 versions live
```

Restore an earlier document version as the new head:

```bash
python -m run2 rollback live rep1/M <version-id> "reason"
```

List calls with unknown charges (these block all further calls):

```bash
python -m run2 reconcile live
```

Record the billed amount for one of them:

```bash
python -m run2 reconcile live --call <id> --usd <amount> --reason "<evidence>"
```

## Layout

| Path | Contents |
|---|---|
| `prompts/` | Fixed prompts. Arms differ only in `identity_*.txt`. |
| `data/` | K&K bank and routing tasks (visible task data, hidden closures and labels, flawed starting guides). |
| `hidden/routing.json` | True gate tables, clean guides, flaw keys. Never shown to agents or optimisers. |
| `run2/` | Code. Lifecycles: `episode.py` (M/O/X/D), `persistent.py` (P). Controller: `controller.py`. Environment and oracles: `routing/`. |
| `config/` | Prices, approvals, schedule. |
| `dry_run/`, `live/` | Records, CSVs, document versions, summaries, dashboard. |
