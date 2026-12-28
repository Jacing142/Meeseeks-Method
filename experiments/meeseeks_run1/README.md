# Meeseeks Run 1

Three arms solve the same 48 knights-and-knaves puzzles with GPT-6 Luna:

- **M (Meeseeks):** its only goal is to stop existing.
- **O (Ordinary):** same lifecycle as M, ordinary goal.
- **P (Persistent):** one long-lived agent that edits its own instructions and notes.

M and O agents end after a checker-verified answer and one contribution to the creation document. Contributions that two or more agents agree on are regression-checked and published automatically. The run ends with a final test on 14 fresh puzzles. The ledger stops all spending at $5.

## Setup (Windows, PowerShell)

Run from this folder.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

The first token count downloads the `o200k_base` tokenizer file once.

## Offline (no cost)

```powershell
python -m pytest tests -q
python -m run1 dry-run
python -m run1 show-docs
python -m run1 verify-puzzles --independent
```

- `dry-run` uses a scripted fake model. It writes `dry_run/CHECKLIST.md` and a full report under `dry_run/main` and `dry_run/budget_stop`.
- `show-docs` prints the starting document, the hidden clean document and flaw key, and every prompt.
- `verify-puzzles --independent` re-solves all 70 puzzles with the Stage 5 brute force, which takes about a minute.

## Live (only after the owner approves)

Start by recording today's verified prices.

```powershell
Copy-Item config\prices.example.json prices.local.json
```

Edit `prices.local.json`: set `verified_on` to today's date and fill in all four rates (USD per million tokens). Then set the credentials for this PowerShell session:

```powershell
$env:OPENAI_API_KEY = "<key>"
$env:MEESEEKS_LIVE = "RUN1_AUTHORISED"
```

Run the live check first: about 6 calls, capped at $0.05.

```powershell
python -m run1 live-check
```

After the owner's second go-ahead, run the full experiment (cap $5) and build the report:

```powershell
python -m run1 run
python -m run1 report live
```

A stopped run resumes where it left off: run `python -m run1 run` again.

## Owner tools

List the document versions:

```powershell
python -m run1 versions live
```

Restore an earlier version as the new head:

```powershell
python -m run1 rollback live M <version-id> "reason"
```

List calls whose charge is unknown (these block all spending):

```powershell
python -m run1 reconcile live
```

Record the billed amount for one of them:

```powershell
python -m run1 reconcile live --call <id> --usd <amount> --reason "<evidence>"
```

## Layout

| Path | Contents |
|---|---|
| `prompts/` | Fixed prompts and the puzzle rules. Agents cannot edit these. |
| `data/start_doc.json` | Starting document, shared by every arm (1,225 tokens). |
| `data/puzzles.json` | Puzzle bank: stream 48, check set 8, final test 14. Seeds and labels are recorded, and every label was cross-checked with Stage 5's brute force. |
| `hidden/` | Clean reference document and the planted-flaw key. Used only by reports and the final test. |
| `run1/` | Code. LangGraph lifecycles are in `lifecycle.py` (M, O) and `persistent.py` (P). |

Code reused from Stage 5:

- `logic.py` (claim evaluation, brute force, fingerprints) and `core.Store` (append-only versioned SQLite) are imported directly.
- The ledger, transport and rollback follow Stage 5's `budget.py`, `transport.py` and `governance.restore`.

## Budget rule

Before every call, the ledger reserves a worst-case bound:

- **Input:** the exact count from the provider's count endpoint plus 64 tokens. If that endpoint is unavailable, it uses the UTF-8 byte length, which is an upper bound. Input is priced at the highest input tariff.
- **Output:** the full 16,000 `max_output_tokens`, which also caps reasoning.

A call is refused if settled spend, plus in-flight holds, plus the call, plus the reserve for every unfinished matched final-test call would exceed $5. The final-test reserve includes P's full history. Each P stream call also holds the most it could add to that reserve.

A call with an unknown outcome blocks everything until it is reconciled.

## Accepted asymmetries

- M and O agents that fail twice make no contribution. P can learn from its failures.
- P may use up to 4 calls per attempt so that it can call its tools. M and O use 1 call per attempt.
