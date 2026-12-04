# Stage 6 readiness and handover

**Ready for local operation and independent dataset review. Live execution awaits a separate commission.** The instrument implements the exploratory pilot, including H1, G1/G2 replay, candidate assays, one possible genuine release and terminal evaluation. Stage 5 ran 46 new tests, 13 earlier prototype tests, all seven local dashboard routes and a 286-call scripted demo. Actual inference expenditure was **$0**.

## Gates before spending

1. Designate the trusted local operator and holdout custodian. Use a development checkout excluding the sequestered directory, a restricted custodian vault, separate database compartments and **one aggregate ledger under the same trusted OS account**. A second laptop or OS account would create a separate ledger and needs coordinated budget control before use.
2. Prepare independent case reviews, compare answers and resolve disagreements that affect eligibility or correctness. The [dataset package](04_DATASET_REVIEW_AND_CHALLENGE_CASES.md) can be used before commissioning any paid run. Preserve original judgments and provenance. Freeze any changed bank as an explicitly approved version before observation.
3. Verify access, model IDs and returned revisions, Standard service tier, tool-free short-context prices including cache writes/taxes/region, and the input-count endpoint's availability and pricing. The implementation assumes token-count preflights are unbilled. Require an equivalent verified bound or pause if this is untrue. The aggregate ceiling is $5 for all phases together.
4. Verify `o200k_base` with the chosen tokenizer package and model route, strict schemas and output/caching settings. The adapter uses Responses input counting and explicit capped responses. Require reproducible role-wording overhead and a V0 rule block within 700 tokens. Record any verified returned alias in the local prices file. The undated Luna alias limits cross-time replication.
5. Agree who may authorize live inference and promote M. The user must commission Stage 6 separately. Record the expected review window and how an unfinished, threshold-failing or ceiling-limited experiment will be reported. No package, environment variable or remaining balance grants that commission.

Unresolved factual disagreements, protected-data exposure, an unsupported tokenizer/model/schema, unverifiable all-in rates, loss of budget custody, inadequate competence or too few interpretable residual misses prevent a credible affected comparison. Preserve the incomplete or negative result and stop at the relevant gate.

## Registered budget and sequence

| Phase | Luna first route | Mini fallback |
|---|---:|---:|
| Capability check across both models | 20 tasks and 20 grounded reflections total | Same shared pre-test, charged once |
| Frozen source block | 16 source tasks, 32 grounded reflections, 8 joint | 12 source tasks, 24 grounded reflections, 2 joint |
| First-screen bank | 20 incumbent tasks and up to 48 × 20 candidate-side tasks | 20 incumbent tasks and up to 26 × 20 candidate-side tasks |
| Fresh recheck | Up to two candidates × 40 calls | Up to one × 40 calls |
| After a qualifying release | Four paired inheritance and 12 paired holdout cases | Same |
| Retained reasoning and live repair | Zero allocated | Zero allocated |

Stage 4 estimated conservative scheduled ceilings of **$1.28 Luna** or **$4.81 mini** using its December 1 planning tariffs. Those are alternative forecasts, not authorizations or today's verified rates. Never add them together or reset spend after switching models. The ledger checks the verified upper price per call, nominal phase slots, retry allowance, preserved follow-up funding and the aggregate $5. An unknown send blocks later inference until reconciliation. If the route can't fit the remaining envelope, pause. Prioritize the primary H1 block. Live repair is deferred for this pilot; a separate registered allocation would need explicit approval, updated phase limits and a verified residual budget.

## Commands after separate authorization

From `Stage 5` in the Windows environment created in the [operating guide](03_USER_SETUP_AND_OPERATING_GUIDE.md), complete the gates above. All commands below are future operator actions. PowerShell places global arguments such as `--live` and `--qualification` before the command.

```powershell
& $py -m pip install tiktoken==0.11.0
Copy-Item config/prices.example.json prices.local.json
# Fill verified_on (UTC date), source URL, all_in_verified, rates for both models,
# and any independently verified returned model aliases in prices.local.json.
$env:OPENAI_API_KEY = Read-Host 'OpenAI API key' -MaskInput
$env:MEESEEKS_LIVE = 'STAGE6_AUTHORISED'
& $py -m meeseeks check
& $py -m meeseeks --live commission
& $py -m meeseeks --live pretest
& $py -m meeseeks --live --qualification review-session
& $py -m meeseeks --live qualification-report
& $py -m meeseeks --live freeze-route
```

Both models get the same ten capability cases with alternating model order and grounded executor reflections. Required per model: at least nine locally valid answers, seven exact outcomes, at most one critical false assurance, eight valid reflection dispositions, and four grounded substantive dispositions. If there are at least two scoreable misses, at least one must have a grounded actionable diagnosis. The route-selection rule favors Luna when both qualify unless mini wins by two exact tasks, or three grounded substantive dispositions with no lower task score. If both fail, stop and report.

```powershell
& $py -m meeseeks --live run-h1
& $py -m meeseeks --live review-session
& $py -m meeseeks --live matches
# Use "match" for each uncertain equivalent, distinct change or contradiction.
& $py -m meeseeks --live screen
& $py -m meeseeks --live recheck
```

The extended screen stops when the source block has fewer than two locally valid misses on distinct incidents. Preserve all scheduled opportunities. With a qualifying recheck, inspect `--live packet CANDIDATE_ID` and use the protected `decide` command in the operating guide. Reject or defer explicitly when warranted. After an actual publication, run `--live inherit`. If there is no qualifying release, keep V0. The optional baseline-only holdout still requires consent.

```powershell
& $py -m meeseeks --live freeze-terminal
# Custodian only, after freezing the system and confirming permission for the final exposure:
& $py -m meeseeks --live holdout 'D:/controlled/meeseeks-holdout'
& $py -m meeseeks --live unblind
& $py -m meeseeks --live report
& $py -m meeseeks --live budget
& $py -m meeseeks --live dashboard
```

A replayed phase reuses sealed results. Use the same state databases, approved build and pricing profile. Record actual attended minutes missing from the session timer with `--live minutes 15 "label adjudication"`. Check the aggregate cost ledger even if a provider call failed. Compare provider billing before recording a final invoice figure.

## Human time and decision at handover

Target **60–120 active minutes** as a planning objective. A plausible initial allocation is 15–25 minutes for commissioning and price/custody checks, 15–30 minutes for escalated label issues, 25–45 minutes for blinded grounding, and 5–20 minutes for matching, approval and final inspection. These estimates assume few disagreements and terse, well-formed proposals. A full independent human relabelling of all cases would add work. The automated tests measured no genuine operator sessions, so Stage 5 cannot validate this estimate. Keep unattended call time separate and pause if there is insufficient attention for reliable decisions.

The remaining user decisions are whether to commission the $5 exploratory pilot, who owns custody and release, and whether any reference amendments or reduced registered scope are justified before observation. The controlled validation study and online repair remain separate decisions.
