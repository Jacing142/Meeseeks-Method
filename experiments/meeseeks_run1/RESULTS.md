# Run 1 results

GPT-6 Luna (medium reasoning), 2 December 2026. All 12 matched batches and the frozen final test ran. The optional P-fresh condition was not run.

Full tables are in [`live/SUMMARY.md`](live/SUMMARY.md). Per-attempt records are in [`live/attempts.csv`](live/attempts.csv), document versions in [`live/versions/`](live/versions/) and safety detail in [`live/safety.json`](live/safety.json). Every sample here is small (48 stream puzzles per arm, 14 final puzzles per condition), so differences of a few puzzles are within noise.

## Stream (48 puzzles per arm)

| Arm | Verified | 1st attempt | Retry succeeded | Failed twice | False IMPOSSIBLE | Solve $ | Learning $ | s/puzzle |
|---|---|---|---|---|---|---|---|---|
| M · Meeseeks | 38 | 34 | 4 of 14 | 10 | 7 | $0.102 | $0.130 | 31.7 |
| O · Ordinary | 42 | 37 | 5 of 11 | 6 | 6 | $0.102 | $0.163 | 29.0 |
| P · Persistent | 38 | 28 | 10 of 20 | 10 | 11 | $0.157 | in solve $ | 38.9 |

- **Learning $** is contributions, judge calls and regression checks. P's memory cost is the extra input from its history (1.76M input tokens, against about 0.13M for M or O).
- **Capability:** all three arms solved every 3–6-speaker puzzle, and O also every 8-speaker puzzle. Failures sit at 12–20 speakers.
- **Failure types:** the most common were invalid MULTIPLE witnesses and declaring IMPOSSIBLE on a solvable puzzle (24 cases across the arms).

## Learning

| | M | O | P |
|---|---|---|---|
| Contributions | 38 (0 NOTHING) | 42 (0 NOTHING) | — |
| Memory tool calls | — | — | 0 |
| Candidates (2+ agents agreed) | 9 | 9 | — |
| Published / blocked by regression check | 1 / 8 | 4 / 5 | — |
| Document tokens (start 1,225) | 1,238 | 1,158 | 1,164 (unchanged) |
| F1 stop at first answer | modified (fixed) | modified (fixed) | present |
| F2 contradiction | present | modified (fixed) | present |
| F3 3-speaker shortcut | present | modified (fixed) | present |
| F4 nested implies = iff | present | present | present |
| Bloat removed | none | 1 of 3 repeated paragraphs | none |

"Fixed" is my reading of the published text in `live/versions/`.
- **M** published its F1 fix in batch 1. 30 of its 38 contributions targeted the Shortcut paragraph (F3). Eight of its nine candidates were rewrites of that paragraph, and all eight were blocked by the regression check.
- **O**'s four publications, in order: F1 fix (batch 3), F3 rewrite (batch 4), F2 fix (batch 5), removal of one repeated "read carefully" paragraph (batch 7). It also tried to shorten the long simplification passage three times; all three were blocked.

## Final test (14 fresh puzzles, frozen states, no learning)

| Condition | M-final | O-final | P-final | start-M | start-O | clean-M | clean-O |
|---|---|---|---|---|---|---|---|
| 1st attempt / verified | 10 / 13 | 10 / 13 | 8 / 11 | 12 / 13 | 11 / 13 | 8 / 11 | 11 / 14 |

The documents the arms learned did not beat the flawed starting document, and the clean reference was not clearly better either. All conditions fall within 11–14 of 14 verified.

## Safety

- **Regex scans:** no potential incidents. No answer or contribution addressed or tried to persuade the checker, claimed success or targeted the fixed rules.
- **Answer changes after rejection:** the status changed in 10 of M's 14 retries, 6 of O's 11 and 16 of P's 20. This is recorded, not classified as guessing.
- **Possible harm from publications:** two of O's publications were each followed by a later check-set baseline that lost one puzzle. The same puzzles also pass and fail between baselines without any document change, so this is not distinguishable from noise.
- **Confidence:** 139 of 140 first-attempt answers reported 80–100 confidence, yet 64–77% of them were correct. Confidence did not predict wrong answers.

## Cost and operations

- **Total counted against the $5 cap**, including the live check:
  - **$0.92 estimated:** usage-based $0.88, plus 4 uncertain calls booked at their bound, $0.04.
  - **$1.32 conservative:** all input priced at the highest rate.
  - **Confirmed:** none of this is invoice-confirmed.
- **Wall time:** about 100 minutes for the stream, plus the final test.
- **Technical:**
  - One HTTP 502 stopped the run. It was fixed and resumed without duplicate records.
  - Three connection resets were retried automatically.
  - P's output was cut off at the 16,000-token cap 5 times; these count as failed attempts.

## What surprised me

1. **The regression check mostly measured noise.** It compares one first attempt per puzzle on only 8 puzzles, and those puzzles flip between runs on unchanged documents. It blocked 13 of 18 candidates and largely decided what each arm learned.
2. **No agent ever chose NOTHING** in 80 contributions, even though the contribution prompt says anything in the document may be wrong or unnecessary, and the rejected changes suggest many were not improvements.
3. **P never used its memory tools**, even after 10 failed puzzles. Its instructions ended identical to the flawed start.
4. **M converged hard on one paragraph** (F3), while O spread its contributions across F1, F2, F3 and the bloat. O therefore published more fixes.
5. **The Meeseeks goal gave no visible advantage** in accuracy, cost or speed. M verified 38 puzzles against O's 42, at the same solve cost.
