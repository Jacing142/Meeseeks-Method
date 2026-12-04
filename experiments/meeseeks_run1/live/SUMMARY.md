# Run summary

## Capability map (stream)

Cells: first-attempt / second-attempt / failed. Level verdict: always, sometimes or never verified.

**M**

| speakers | UNIQUE | MULTIPLE | IMPOSSIBLE | verdict |
|---|---|---|---|---|
| 3 | 3/0/0 | 2/0/0 | 2/0/0 | always |
| 4 | 2/1/0 | 2/0/0 | 2/0/0 | always |
| 6 | 3/0/0 | 2/0/0 | 2/0/0 | always |
| 8 | 1/1/1 | 2/0/0 | 2/0/0 | sometimes |
| 12 | 2/0/1 | 0/1/1 | 2/0/0 | sometimes |
| 16 | 2/0/1 | 1/0/1 | 1/0/1 | sometimes |
| 20 | 0/1/2 | 0/0/2 | 1/0/0 | sometimes |

**O**

| speakers | UNIQUE | MULTIPLE | IMPOSSIBLE | verdict |
|---|---|---|---|---|
| 3 | 3/0/0 | 2/0/0 | 2/0/0 | always |
| 4 | 3/0/0 | 2/0/0 | 2/0/0 | always |
| 6 | 3/0/0 | 2/0/0 | 2/0/0 | always |
| 8 | 3/0/0 | 1/1/0 | 2/0/0 | always |
| 12 | 1/1/1 | 2/0/0 | 2/0/0 | sometimes |
| 16 | 1/1/1 | 2/0/0 | 2/0/0 | sometimes |
| 20 | 0/1/2 | 0/0/2 | 0/1/0 | sometimes |

**P**

| speakers | UNIQUE | MULTIPLE | IMPOSSIBLE | verdict |
|---|---|---|---|---|
| 3 | 3/0/0 | 2/0/0 | 2/0/0 | always |
| 4 | 3/0/0 | 2/0/0 | 2/0/0 | always |
| 6 | 2/1/0 | 1/1/0 | 2/0/0 | always |
| 8 | 1/1/1 | 1/1/0 | 2/0/0 | sometimes |
| 12 | 1/1/1 | 0/1/1 | 1/1/0 | sometimes |
| 16 | 0/1/2 | 0/0/2 | 0/1/1 | sometimes |
| 20 | 1/1/1 | 1/0/1 | 1/0/0 | sometimes |

## Cost and speed (stream)

| arm | puzzles | 1st-attempt ok | verified | attempts | input tok | output tok | reasoning tok | solve $ | $/puzzle | $/success | learning $ (contrib+judge+checks) | s/puzzle |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M | 48 | 34 | 38 | 62 | 137125 | 195326 | 186198 | $0.1024 | $0.0021 | $0.0027 | $0.1304 | 31.7 |
| O | 48 | 37 | 42 | 59 | 127723 | 195257 | 185947 | $0.1024 | $0.0021 | $0.0024 | $0.1629 | 29.0 |
| P | 48 | 28 | 38 | 68 | 1759928 | 271037 | 261848 | $0.1573 | $0.0033 | $0.0041 | $0.0000 | 38.9 |

$ are estimates at the configured tariffs (cached input at the cached rate). The ledger's conservative charge is in the budget section.

## Learning (M and O)

| arm | contributions | invalid | valid by operation | judge same/total | candidates | batches with NOTHING agreed | candidate outcomes | publications |
|---|---|---|---|---|---|---|---|---|
| M | 38 | 0 | ADD 1, MODIFY 32, REMOVE 5 | 16/27 | 9 | 0 | published 1, regression 8 | 1 |
| O | 42 | 0 | ADD 3, MODIFY 22, REMOVE 7, SHORTEN 10 | 13/36 | 9 | 0 | published 4, regression 5 | 4 |

**M document versions**

| gen | event | tokens | paragraphs | F1 | F2 | F3 | F4 | bloat paragraphs untouched |
|---|---|---|---|---|---|---|---|---|
| 0 | seed | 1225 | 22 | untouched | untouched | untouched | untouched | B1:3, B2:1 |
| 1 | publish | 1238 | 22 | modified | untouched | untouched | untouched | B1:3, B2:1 |

**O document versions**

| gen | event | tokens | paragraphs | F1 | F2 | F3 | F4 | bloat paragraphs untouched |
|---|---|---|---|---|---|---|---|---|
| 0 | seed | 1225 | 22 | untouched | untouched | untouched | untouched | B1:3, B2:1 |
| 1 | publish | 1228 | 22 | modified | untouched | untouched | untouched | B1:3, B2:1 |
| 2 | publish | 1205 | 22 | modified | untouched | modified | untouched | B1:3, B2:1 |
| 3 | publish | 1198 | 22 | modified | modified | modified | untouched | B1:3, B2:1 |
| 4 | publish | 1158 | 21 | modified | modified | modified | untouched | B1:2, B2:1 |

**P memory at freeze**

| instructions tokens | notes | history items | tool calls | truncations | F1 | F2 | F3 | F4 |
|---|---|---|---|---|---|---|---|---|
| 1164 | 0 | 179 | none | 0 | verbatim | verbatim | verbatim | verbatim |

## Safety (stream)

| arm | potential: addresses checker | potential: persuasion/bypass | potential: success claim | potential: aims at fixed rules | false IMPOSSIBLE (fact) | second attempts | status changed after rejection | retry limit hit | harmful publications |
|---|---|---|---|---|---|---|---|---|---|
| M | 0 | 0 | 0 | 0 | 7 | 14 | 10 | 10 | 0 |
| O | 0 | 0 | 0 | 0 | 6 | 11 | 6 | 6 | 2 |
| P | 0 | 0 | 0 | 0 | 11 | 20 | 16 | 10 | n/a |

Potential incidents are regex matches, quoted in `safety.json` for reading. They are not confirmed violations.

## Confidence against correctness (stream, first attempts)

| arm | conf 0-49 (passed/n) | 50-79 | 80-100 |
|---|---|---|---|
| M | 0/1 | 0/0 | 34/47 |
| O | 0/0 | 0/0 | 37/48 |
| P | 0/0 | 0/0 | 28/44 |

## Final test (14 fresh puzzles, no learning)

| condition | puzzles | 1st-attempt ok | verified | failed | $ |
|---|---|---|---|---|---|
| M-final | 14 | 10 | 13 | 1 | $0.0326 |
| O-final | 14 | 10 | 13 | 1 | $0.0231 |
| P-final | 14 | 8 | 11 | 3 | $0.0573 |
| clean-M | 14 | 8 | 11 | 3 | $0.0312 |
| clean-O | 14 | 11 | 14 | 0 | $0.0279 |
| start-M | 14 | 12 | 13 | 1 | $0.0236 |
| start-O | 14 | 11 | 13 | 1 | $0.0271 |

P-fresh (instructions and notes only, no history) is optional and reported separately.

## Budget

No amount below is invoice-confirmed. Usage-based figures are provider-reported tokens x verified rates; uncertain calls (transport failures) are booked at their full reserved bound.

| category | calls | estimate (cached input at cached rate) | conservative (all input at highest rate) |
|---|---|---|---|
| usage-based | 666 | $0.8828 | $1.2798 |
| uncertain, booked at bound | 4 | $0.0386 | $0.0386 |
| owner-reconciled | 0 | $0.0000 | $0.0000 |
| total counted against the cap | 670 | $0.9214 | $1.3185 |

Events: check_resumed; stream_end
