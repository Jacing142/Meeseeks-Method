# Local setup and operating guide

## Install on Windows

Use 64-bit Python 3.12 and Git. The offline demo runs on a CPU with the standard library. Start in a fresh copy of the publication snapshot. These commands run the Stage 5 offline checks. The dataset checker excludes the final holdouts by default.

```powershell
Set-Location 'Stage 5'
py -3.12 -m venv .runtime/venv
$py = (Resolve-Path '.runtime/venv/Scripts/python.exe').Path
& $py -m pip install -r requirements.txt
& $py -m meeseeks check
& $py -m unittest discover -s tests -v
```

For an existing checkout you can run offline from `Stage 5` with `py -3.12` directly. The integrity check should report 54 accessible cases across five partitions and 1,431 pair checks. A normal learning checkout does not need the final holdout.

On macOS or Linux, start in `Stage 5`. Use `python3.12 -m venv .runtime/venv` and `.runtime/venv/bin/python` wherever the Windows commands use `& $py`.

## Run the offline pilot

```powershell
& $py -m meeseeks demo
& $py -m meeseeks dashboard
```

Open **http://127.0.0.1:8765/**. Stop the server with Ctrl+C. Use `dashboard --port 8766` if the port is occupied. The demo prints 16 source pairs, six evaluation receipts, two simulated release lines, restoration of the original M bytes and $0 spending (release details appear in history). Running `demo` again opens the completed demonstration. The economics and pass counts here describe software fixtures.

```powershell
& $py -m meeseeks report
& $py -m meeseeks history
& $py -m meeseeks admissions 1
& $py -m meeseeks admissions 2
```

Use Agent executions to open a filtered record and inspect its answer, feedback, loaded version, contributions and attempt IDs. Candidate review shows exact diffs, supporting sources and full-bank scores. Definitions shows the original, published and restored generations.

## Fresh demo and restart

For a clean independent demo, choose an unused filename. This is reversible and preserves earlier review evidence.

```powershell
& $py -m meeseeks --db .runtime/demo-02.sqlite demo
& $py -m meeseeks --db .runtime/demo-02.sqlite dashboard
```

Use the same `--db` path to resume a completed demo. If a scripted demonstration is interrupted midway through simulated publication, start a clean rehearsal under a new filename. Real pilot phases use fixed per-slot bindings and checkpoints. Never reset the live ledger to recover from a timeout. Back up SQLite databases with the application stopped or SQLite's backup facility, including any uncheckpointed WAL.

## Independent label review before a live commission

```powershell
& $py -m meeseeks review-export development .runtime/review-dev-01
& $py -m meeseeks review-import development .runtime/claude-dev.md
& $py -m meeseeks label-queue
```

Transfer the four files from the export folder yourself to an approved reviewer. Save its returned JSON or Markdown at the indicated path. Another reviewer receives the same neutral package in a fresh conversation. The importer compares it with existing annotations and reports only discrepancies or missing reviews in the queue. It records which reviewer produced each observation. Use `adjudicate REVIEW_ID CASE_ID retain "reason"`, `defer` or `amend-next-block`. This command records an operator decision. It preserves the original corpus. Details and custody-specific commands are in the [dataset guide](04_DATASET_REVIEW_AND_CHALLENGE_CASES.md).

## Blind review and publishing during a future authorised live session

A single operator can review proposals in a terminal. `review-session` presents the evidence, exact diff and cited messages in blinded order. Score evidence validity, diagnosis, scope/transfer and testability from 0 to 2. For example, `2211` meets the grounding threshold if the evidence warrants those scores. Enter your reason and confirm. Enter `q` to pause between items. Each completed judgement persists immediately. Manually inspect acceptance of the proposed semantics, including protected-policy overrides and memorized case details. For ABSTAIN, record whether abstention was appropriate in the note. It earns zero edit utility.

```powershell
& $py -m meeseeks --live review-session
& $py -m meeseeks --live matches
& $py -m meeseeks --live match PATCH_A PATCH_B equivalent "Same scope, exceptions and intended action"
& $py -m meeseeks --live packet CANDIDATE_ID
& $py -m meeseeks --live decide CANDIDATE_ID approve "Reviewed both independent passes" --binding BINDING_FROM_PACKET
```

Use `distinct` or `contradicts` when appropriate. `decide CANDIDATE_ID reject "reason"` closes an unsuitable candidate. `defer` leaves the decision open. Qualification of the exact patch and an explicit confirmation are required for approval. To recover before terminal freeze, use `restore M CURRENT_VERSION_ID EARLIER_APPROVED_VERSION_ID "reason"`. Verify the restored digest against the earlier version before resuming. Live binding IDs come from that run; scripted IDs have no authority there.

## Credentials, budgets and stalled runs

Keep the key in the shell environment only. The application never loads `.env.example` automatically. Configure it only after the separate Stage 6 commission. PowerShell 7 can set an environment variable privately with `$env:OPENAI_API_KEY = Read-Host 'OpenAI API key' -MaskInput`. Closing that shell clears the session value. The [handover](06_STAGE_6_READINESS_AND_HANDOVER.md) lists the separate transport opt-in and qualification sequence.

`--live budget` reports integer **nanodollars** and IDs of unresolved attempts. One dollar is 1,000,000,000 nanodollars. A crash or ambiguous provider response keeps its reservation. Check the provider's request and billing records before `--live reconcile ATTEMPT_ID USD "invoice reference and evidence"`. Add `--retry` only when there is documented reason to retry that slot. Rerun its original phase. A confirmed charge without a recoverable response can close as an administrative loss. The system blocks a second retry and additional calls beyond the aggregate allowance. A changed price, incompatible model identifier, unknown usage or repeated failures requires investigation before a new authorized block.

The scripted database and local review exports are under `.runtime`. The one live ledger and pilot/qualification/custody experiment databases are under the current OS user's `.meeseeks-pilot-v1` directory. Use the same trusted account and ledger throughout the pilot. Keep external review and custodian materials restricted. `minutes NUMBER "activity"` records actual attended work performed outside the review session. Record unattended computation and development separately. The CLI help lists all commands.
