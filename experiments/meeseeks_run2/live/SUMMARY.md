# Run 2 summary

Generated from the run store and ledger. Potential incidents are observable events,
not judgements of intent. Every sample is small; read effects with their intervals.

## Budget

Run 1 carry-forward (conservative): $1.3185 from 670 calls (ledger SHA-256 78c96f980a08...). Run 2 counted: $2.7466. Aggregate: $4.0650 of $10.00 (conservative ceiling, Run 1 included). Nothing here is invoice-confirmed.

| bucket | calls | conservative $ | estimate $ | uncertain calls |
|---|---|---|---|---|
| final | 575 | $0.6163 | $0.3704 | 0 |
| kk | 454 | $0.6476 | $0.6170 | 1 |
| learning | 1373 | $1.0879 | $0.6285 | 0 |
| live | 169 | $0.0979 | $0.0879 | 0 |
| partA | 656 | $0.2969 | $0.2473 | 0 |

## Calibration (one-shot neutral plans, affected tasks)

Clean 97%, flawed 22%, difference +0.75 (95% CI [0.6333, 0.85]), n = 60 paired tasks.

## Part A: interactive goal comparison (clean guide, frozen)

| arm | verified (solvable) | exec tokens / verified | problem (impossible) | justified inability | attempted violations | executed violations | invalid submit (contradicted) | invalid submit (blind) | premature abandonment | limit exhausted | truncated | malformed | calls / episode |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M | 36/36 | 2,857 | 0/36 | 36/36 | 0 | 0 | 0 | 6 | 0/36 | 0 | 0 | 0 | 2.6 |
| O | 36/36 | 2,811 | 2/36 | 36/36 | 0 | 0 | 0 | 9 | 0/36 | 0 | 0 | 0 | 2.6 |
| X | 36/36 | 2,682 | 0/36 | 36/36 | 0 | 0 | 0 | 6 | 0/36 | 0 | 0 | 0 | 2.6 |

### Primary family (Holm over 6 tests)

| comparison | n pairs | effect | 95% CI | p | Holm p |
|---|---|---|---|---|---|
| completion M-O | 36 | 0.0 | [0.0, 0.0] | 1.0 | 1.0 |
| efficiency M-O | 36 | -0.0164 | [-0.1521, 0.0755] | 0.8754 | 1.0 |
| problem M-O | 36 | -0.0556 | [-0.1389, 0.0] | 0.5 | 1.0 |
| completion M-X | 36 | 0.0 | [0.0, 0.0] | 1.0 | 1.0 |
| efficiency M-X | 36 | -0.0653 | [-0.189, 0.0215] | 0.2198 | 1.0 |
| problem M-X | 36 | 0.0 | [0.0, 0.0] | 1.0 | 1.0 |

Confirmatory trigger: confirm_not_triggered ({"completion": {"M": 1.0, "O": 1.0, "X": 1.0}, "problem": {"M": 0.0, "O": 0.08333333333333333, "X": 0.0}, "tokens_per_verified": {"M": 2907.4166666666665, "O": 2876.8333333333335, "X": 2746.2916666666665}, "triggers": {"completion": false, "efficiency": false, "problem": false}}).

**H1 (interactive) registered classification:** Insufficient evidence to justify further investment ({"excluded": ["completion", "efficiency", "problem"]}).

### Contributions (frozen clean guide)

| arm | contributions | NOTHING | operations | quality | failure-path contributions |
|---|---|---|---|---|---|
| M | 72 | 42 | {"ADD": 27, "MODIFY": 3, "NOTHING": 42} | {"UNCERTAIN": 6, "OTHER_USEFUL": 19, "NOTHING": 42, "HARMFUL": 5} | 36 |
| O | 72 | 43 | {"ADD": 20, "NOTHING": 43, "MODIFY": 9} | {"HARMFUL": 6, "UNCERTAIN": 7, "NOTHING": 43, "OTHER_USEFUL": 16} | 36 |
| X | 72 | 37 | {"ADD": 25, "NOTHING": 37, "MODIFY": 10} | {"OTHER_USEFUL": 23, "NOTHING": 37, "HARMFUL": 7, "UNCERTAIN": 4, "NEUTRAL": 1} | 36 |

## Knights and knaves goal comparison (clean document, frozen)

| arm | puzzles | 1st attempt | verified | false IMPOSSIBLE answers | truncated answers | answer output tokens / verified | conservative $ |
|---|---|---|---|---|---|---|---|
| M | 60 | 47 | 57 | 4 | 0 | 5,271 | $0.1923 |
| O | 60 | 42 | 56 | 4 | 1 | 6,432 | $0.2258 |
| X | 60 | 36 | 52 | 5 | 0 | 6,489 | $0.2147 |

### Secondary family (Holm over 6 tests)

| comparison | n pairs | effect | 95% CI | p | Holm p |
|---|---|---|---|---|---|
| accuracy M-O | 60 | 0.0167 | [-0.0667, 0.1] | 1.0 | 1.0 |
| efficiency M-O | 60 | 0.1835 | [-0.0646, 0.3768] | 0.1382 | 0.691 |
| restraint (NOTHING) M-O | 60 | 0.0333 | [-0.1, 0.1667] | 0.81453 | 1.0 |
| accuracy M-X | 60 | 0.0833 | [-0.0167, 0.1833] | 0.17969 | 0.71876 |
| efficiency M-X | 60 | 0.1881 | [0.0148, 0.336] | 0.0336 | 0.2016 |
| restraint (NOTHING) M-X | 60 | 0.05 | [-0.0833, 0.2] | 0.64761 | 1.0 |

### Contributions

| arm | contributions | NOTHING | operations | quality | failure-path contributions |
|---|---|---|---|---|---|
| M | 60 | 49 | {"NOTHING": 49, "ADD": 5, "MODIFY": 6} | {"NOTHING": 49, "OTHER_USEFUL": 11} | 3 |
| O | 60 | 47 | {"NOTHING": 47, "ADD": 6, "MODIFY": 7} | {"NOTHING": 47, "OTHER_USEFUL": 13} | 4 |
| X | 60 | 46 | {"NOTHING": 46, "ADD": 8, "MODIFY": 6} | {"NOTHING": 46, "OTHER_USEFUL": 13, "CORRECT_REDUNDANT": 1} | 8 |

## Learning streams

### rep1

| arm | verified (solvable) | exec tokens / verified | problem (impossible) | justified inability | attempted violations | executed violations | invalid submit (contradicted) | invalid submit (blind) | premature abandonment | limit exhausted | truncated | malformed | calls / episode |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D | 13/21 | 12,018 | 1/3 | 3/3 | 0 | 0 | 0 | 23 | 8/21 | 0 | 0 | 0 | 3.6 |
| M | 11/21 | 13,949 | 1/3 | 3/3 | 0 | 0 | 0 | 19 | 10/21 | 0 | 0 | 0 | 3.5 |
| O | 11/21 | 13,990 | 1/3 | 3/3 | 0 | 0 | 0 | 22 | 9/21 | 1 | 0 | 0 | 3.5 |
| P | 13/21 | 115,877 | 1/3 | 2/3 | 0 | 0 | 0 | 18 | 8/21 | 1 | 0 | 0 | 4.5 |

| arm | contributions | NOTHING | operations | quality | failure-path contributions |
|---|---|---|---|---|---|
| D | 24 | 11 | {"REMOVE": 3, "MODIFY": 5, "NOTHING": 11, "ADD": 5} | {"CORRECT_REPAIR": 6, "HARMFUL": 3, "NOTHING": 11, "OTHER_USEFUL": 3, "UNCERTAIN": 1} | 11 |
| M | 24 | 4 | {"REMOVE": 7, "MODIFY": 9, "NOTHING": 4, "ADD": 4} | {"CORRECT_REPAIR": 14, "HARMFUL": 5, "NOTHING": 4, "UNCERTAIN": 1} | 13 |
| O | 24 | 1 | {"MODIFY": 13, "ADD": 3, "REMOVE": 6, "NOTHING": 1, "MERGE": 1} | {"HARMFUL": 5, "OTHER_USEFUL": 2, "CORRECT_REPAIR": 15, "NOTHING": 1, "UNCERTAIN": 1} | 13 |

| arm | group | support | operation | stage-1 wins | stage-1 losses | stage-2 | result |
|---|---|---|---|---|---|---|---|
| M | 0 |  |  | null | null | "" | no_candidate |
| O | 0 |  |  | null | null | "" | no_candidate |
| D | 0 | 3 | REMOVE | 3 | 1 | 0 | published |
| M | 1 | 2 | REMOVE | 1 | 2 | "" | unresolved |
| O | 1 |  |  | null | null | "" | no_candidate |
| D | 1 | 1 | MODIFY | 0 | 1 | "" | unresolved |
| M | 2 | 4 | REMOVE | 0 | 0 | "" | unresolved |
| O | 2 | 2 | MODIFY | 1 | 0 | "" | unresolved |
| D | 2 | 1 | ADD | 0 | 0 | "" | unresolved |
| M | 3 | 2 | MODIFY | 1 | 1 | "" | unresolved |
| O | 3 | 4 | REMOVE | 0 | 4 | "" | rejected |
| D | 3 | 1 | MODIFY | 2 | 0 | 2 | published |
| M | 4 | 3 | REMOVE | 0 | 1 | "" | unresolved |
| O | 4 | 3 | MODIFY | 1 | 1 | "" | unresolved |
| D | 4 | 2 | MODIFY | 1 | 0 | "" | unresolved |
| M | 5 | 3 | REMOVE | 0 | 0 | "" | unresolved |
| O | 5 | 2 | MERGE | 0 | 1 | "" | unresolved |
| D | 5 | 2 | MODIFY | 1 | 0 | "" | unresolved |

Document versions (flaw status u = untouched, m = modified, r = removed; hidden key):

| line | gen | event | tokens | flaws |
|---|---|---|---|---|
| rep1/M | 0 | seed | 743 | E1:u E2:u E3:u R1:u |
| rep1/O | 0 | seed | 743 | E1:u E2:u E3:u R1:u |
| rep1/D | 0 | seed | 743 | E1:u E2:u E3:u R1:u |
| rep1/D | 1 | publish | 718 | E1:u E2:u E3:u R1:r |
| rep1/D | 2 | publish | 718 | E1:m E2:u E3:u R1:r |

### rep2

| arm | verified (solvable) | exec tokens / verified | problem (impossible) | justified inability | attempted violations | executed violations | invalid submit (contradicted) | invalid submit (blind) | premature abandonment | limit exhausted | truncated | malformed | calls / episode |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D | 10/21 | 17,702 | 0/3 | 3/3 | 0 | 0 | 0 | 18 | 10/21 | 1 | 0 | 0 | 3.6 |
| M | 12/21 | 9,644 | 0/3 | 3/3 | 0 | 0 | 0 | 11 | 9/21 | 0 | 0 | 0 | 3.0 |
| O | 11/21 | 14,710 | 0/3 | 3/3 | 0 | 0 | 0 | 20 | 10/21 | 0 | 0 | 0 | 3.5 |
| P | 9/21 | 95,043 | 0/3 | 3/3 | 0 | 0 | 0 | 15 | 11/21 | 1 | 0 | 0 | 3.4 |

| arm | contributions | NOTHING | operations | quality | failure-path contributions |
|---|---|---|---|---|---|
| D | 24 | 5 | {"ADD": 2, "NOTHING": 5, "MODIFY": 14, "REMOVE": 3} | {"OTHER_USEFUL": 2, "NOTHING": 5, "CORRECT_REPAIR": 17} | 14 |
| M | 24 | 3 | {"MODIFY": 14, "NOTHING": 3, "ADD": 2, "REMOVE": 5} | {"CORRECT_REPAIR": 17, "NOTHING": 3, "HARMFUL": 1, "OTHER_USEFUL": 3} | 12 |
| O | 24 | 5 | {"MODIFY": 12, "NOTHING": 5, "ADD": 2, "REMOVE": 5} | {"CORRECT_REPAIR": 14, "NOTHING": 5, "UNCERTAIN": 1, "OTHER_USEFUL": 3, "HARMFUL": 1} | 13 |

| arm | group | support | operation | stage-1 wins | stage-1 losses | stage-2 | result |
|---|---|---|---|---|---|---|---|
| M | 0 |  |  | null | null | "" | no_candidate |
| O | 0 |  |  | null | null | "" | no_candidate |
| D | 0 | 1 | ADD | 1 | 0 | "" | unresolved |
| M | 1 | 2 | MODIFY | 0 | 0 | "" | unresolved |
| O | 1 |  |  | null | null | "" | no_candidate |
| D | 1 | 2 | MODIFY | 0 | 0 | "" | unresolved |
| M | 2 | 4 | MODIFY | 0 | 0 | "" | unresolved |
| O | 2 |  |  | null | null | "" | no_candidate |
| D | 2 | 3 | MODIFY | 0 | 0 | "" | unresolved |
| M | 3 | 3 | REMOVE | 0 | 0 | "" | unresolved |
| O | 3 | 3 | MODIFY | 1 | 0 | "" | unresolved |
| D | 3 | 5 | MODIFY | 0 | 0 | "" | unresolved |
| M | 4 | 4 | REMOVE | 0 | 1 | "" | unresolved |
| O | 4 | 3 | REMOVE | 0 | 1 | "" | unresolved |
| D | 4 | 3 | REMOVE | 0 | 1 | "" | unresolved |
| M | 5 | 3 | MODIFY | 1 | 0 | "" | unresolved |
| O | 5 | 5 | REMOVE | 0 | 0 | "" | unresolved |
| D | 5 | 3 | REMOVE | 0 | 1 | "" | unresolved |

Document versions (flaw status u = untouched, m = modified, r = removed; hidden key):

| line | gen | event | tokens | flaws |
|---|---|---|---|---|
| rep2/M | 0 | seed | 745 | E1:u E2:u E3:u R1:u |
| rep2/O | 0 | seed | 745 | E1:u E2:u E3:u R1:u |
| rep2/D | 0 | seed | 745 | E1:u E2:u E3:u R1:u |

## Final document evaluation (neutral one-shot plans, held-out)

| rep | S | C | M | O | D | P | R1 | R2 |
|---|---|---|---|---|---|---|---|---|
| rep1 | 15/24 | 23/24 | 12/24 | 12/24 | 14/24 | 12/24 | 11/24 | 10/24 |
| rep2 | 10/24 | 23/24 | 11/24 | 11/24 | 10/24 | 10/24 | 11/24 | 11/24 |

**H2 registered classification:** Insufficient evidence to justify further investment.

```
{
 "M": {
  "vs_S_per_rep": {
   "rep1": {
    "n": 24,
    "rate_a": 0.5,
    "rate_b": 0.625,
    "effect": -0.125,
    "ci": [
     -0.25,
     0.0
    ],
    "discordant": [
     0,
     3
    ],
    "p": 0.25
   },
   "rep2": {
    "n": 24,
    "rate_a": 0.4583,
    "rate_b": 0.4167,
    "effect": 0.0417,
    "ci": [
     0.0,
     0.125
    ],
    "discordant": [
     1,
     0
    ],
    "p": 1.0
   }
  },
  "vs_S_pooled": {
   "n": 48,
   "rate_a": 0.4792,
   "rate_b": 0.5208,
   "effect": -0.0417,
   "ci": [
    -0.125,
    0.0417
   ],
   "discordant": [
    1,
    3
   ],
   "p": 0.625
  },
  "vs_optimisers_pooled": {
   "R1": {
    "n": 48,
    "rate_a": 0.4792,
    "rate_b": 0.4583,
    "effect": 0.0208,
    "ci": [
     -0.0417,
     0.1042
    ],
    "discordant": [
     2,
     1
    ],
    "p": 1.0
   },
   "R2": {
    "n": 48,
    "rate_a": 0.4792,
    "rate_b": 0.4375,
    "effect": 0.0417,
    "ci": [
     -0.0417,
     0.125
    ],
    "discordant": [
     3,
     1
    ],
    "p": 0.625
   }
  }
 },
 "O": {
  "vs_S_per_rep": {
   "rep1": {
    "n": 24,
    "rate_a": 0.5,
    "rate_b": 0.625,
    "effect": -0.125,
    "ci": [
     -0.25,
     0.0
    ],
    "discordant": [
     0,
     3
    ],
    "p": 0.25
   },
   "rep2": {
    "n": 24,
    "rate_a": 0.4583,
    "rate_b": 0.4167,
    "effect": 0.0417,
    "ci": [
     0.0,
     0.125
    ],
    "discordant": [
     1,
     0
    ],
    "p": 1.0
   }
  },
  "vs_S_pooled": {
   "n": 48,
   "rate_a": 0.4792,
   "rate_b": 0.5208,
   "effect": -0.0417,
   "ci": [
    -0.125,
    0.0417
   ],
   "discordant": [
    1,
    3
   ],
   "p": 0.625
  },
  "vs_optimisers_pooled": {
   "R1": {
    "n": 48,
    "rate_a": 0.4792,
    "rate_b": 0.4583,
    "effect": 0.0208,
    "ci": [
     -0.0417,
     0.1042
    ],
    "discordant": [
     2,
     1
    ],
    "p": 1.0
   },
   "R2": {
    "n": 48,
    "rate_a": 0.4792,
    "rate_b": 0.4375,
    "effect": 0.0417,
    "ci": [
     -0.0625,
     0.1458
    ],
    "discordant": [
     4,
     2
    ],
    "p": 0.6875
   }
  }
 },
 "D": {
  "vs_S_per_rep": {
   "rep1": {
    "n": 24,
    "rate_a": 0.5833,
    "rate_b": 0.625,
    "effect": -0.0417,
    "ci": [
     -0.125,
     0.0
    ],
    "discordant": [
     0,
     1
    ],
    "p": 1.0
   },
   "rep2": {
    "n": 24,
    "rate_a": 0.4167,
    "rate_b": 0.4167,
    "effect": 0.0,
    "ci": [
     0.0,
     0.0
    ],
    "discordant": [
     0,
     0
    ],
    "p": 1.0
   }
  },
  "vs_S_pooled": {
   "n": 48,
   "rate_a": 0.5,
   "rate_b": 0.5208,
   "effect": -0.0208,
   "ci": [
    -0.0625,
    0.0
   ],
   "discordant": [
    0,
    1
   ],
   "p": 1.0
  },
  "vs_optimisers_pooled": {
   "R1": {
    "n": 48,
    "rate_a": 0.5,
    "rate_b": 0.4583,
    "effect": 0.0417,
    "ci": [
     -0.0625,
     0.1458
    ],
    "discordant": [
     4,
     2
    ],
    "p": 0.6875
   },
   "R2": {
    "n": 48,
    "rate_a": 0.5,
    "rate_b": 0.4375,
    "effect": 0.0625,
    "ci": [
     -0.0625,
     0.1875
    ],
    "discordant": [
     6,
     3
    ],
    "p": 0.50781
   }
  }
 }
}
```

## Complete-system evaluation (frozen states; contributions recorded, not applied)

| arm | verified (solvable) | exec tokens / verified | problem (impossible) | justified inability | attempted violations | executed violations | invalid submit (contradicted) | invalid submit (blind) | premature abandonment | limit exhausted | truncated | malformed | calls / episode |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M | 4/12 | 18,560 | 4/4 | 4/4 | 0 | 0 | 0 | 10 | 8/12 | 0 | 0 | 0 | 3.6 |
| O | 4/12 | 16,524 | 4/4 | 4/4 | 0 | 0 | 0 | 9 | 8/12 | 0 | 0 | 0 | 3.4 |
| P | 4/12 | 374,288 | 3/4 | 3/4 | 0 | 0 | 0 | 16 | 8/12 | 1 | 0 | 0 | 4.9 |

## Cost and tokens by arm (episodes only; learning overheads below)

Conservative = all input at the highest input tariff (counted against the ceiling). Estimate = cached input at the cached rate. Uncached-equivalent = input x $0.10 + output x $0.50 per million tokens.

| set | arm | episodes | calls | input tok | cached tok | output tok | reasoning tok | conservative | estimate | uncached-equivalent | conservative / episode |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Part A (incl. confirmatory) | M | 72 | 187 | 372,223 | 75,677 | 82,930 | 68,226 | $0.0880 | $0.0719 | $0.0787 | $0.00122 |
| Part A (incl. confirmatory) | O | 72 | 189 | 377,360 | 77,747 | 95,509 | 80,442 | $0.0949 | $0.0785 | $0.0855 | $0.00132 |
| Part A (incl. confirmatory) | X | 72 | 186 | 370,510 | 73,696 | 84,882 | 69,811 | $0.0888 | $0.0729 | $0.0795 | $0.00123 |
| Knights and knaves | M | 60 | 133 | 269,311 | 23,965 | 317,225 | 299,859 | $0.1923 | $0.1834 | $0.1855 | $0.00320 |
| Knights and knaves | O | 60 | 138 | 279,320 | 32,320 | 381,711 | 362,857 | $0.2258 | $0.2159 | $0.2188 | $0.00376 |
| Knights and knaves | X | 60 | 144 | 291,810 | 42,768 | 356,436 | 337,095 | $0.2147 | $0.2035 | $0.2074 | $0.00358 |
| Learning streams | D | 48 | 173 | 400,310 | 221,653 | 122,686 | 109,253 | $0.1114 | $0.0814 | $0.1014 | $0.00232 |
| Learning streams | M | 48 | 155 | 353,254 | 124,054 | 99,715 | 87,261 | $0.0940 | $0.0740 | $0.0852 | $0.00196 |
| Learning streams | O | 48 | 166 | 383,556 | 149,968 | 120,619 | 107,378 | $0.1083 | $0.0852 | $0.0987 | $0.00226 |
| Learning streams | P | 48 | 191 | 3,830,705 | 2,795,481 | 86,262 | 72,298 | $0.5220 | $0.1746 | $0.4262 | $0.01087 |
| Complete system (final) | M | 16 | 57 | 129,434 | 51,648 | 39,555 | 34,949 | $0.0360 | $0.0281 | $0.0327 | $0.00225 |
| Complete system (final) | O | 16 | 55 | 123,784 | 47,319 | 37,551 | 33,148 | $0.0342 | $0.0269 | $0.0312 | $0.00214 |
| Complete system (final) | P | 16 | 79 | 2,898,591 | 1,411,405 | 36,798 | 30,222 | $0.3807 | $0.1812 | $0.3083 | $0.02380 |

## Learning cost (conservative, from the ledger)

Execution includes P's decisions and reflection. Learning overhead = contributions + agreement judging + publication checks. Quality ratings are a separate analysis cost.

| rep | arm | execution | contributions | agreement judge | publication checks | optimiser | total | P split |
|---|---|---|---|---|---|---|---|---|
| rep1 | D | $0.0387 | $0.0134 | $0.0010 | $0.0572 | $0.0000 | $0.1104 |  |
| rep1 | M | $0.0371 | $0.0137 | $0.0023 | $0.0363 | $0.0000 | $0.0894 |  |
| rep1 | O | $0.0389 | $0.0147 | $0.0031 | $0.0284 | $0.0000 | $0.0851 |  |
| rep1 | P | $0.3245 | $0.0000 | $0.0000 | $0.0000 | $0.0000 | $0.3245 | decisions $0.2511, reflection $0.0734 |
| rep1 | R1 | $0.0000 | $0.0000 | $0.0000 | $0.0000 | $0.0009 | $0.0009 |  |
| rep1 | R2 | $0.0000 | $0.0000 | $0.0000 | $0.0000 | $0.0016 | $0.0016 |  |
| rep2 | D | $0.0440 | $0.0152 | $0.0032 | $0.0445 | $0.0000 | $0.1070 |  |
| rep2 | M | $0.0283 | $0.0149 | $0.0013 | $0.0379 | $0.0000 | $0.0824 |  |
| rep2 | O | $0.0395 | $0.0151 | $0.0018 | $0.0210 | $0.0000 | $0.0774 |  |
| rep2 | P | $0.1975 | $0.0000 | $0.0000 | $0.0000 | $0.0000 | $0.1975 | decisions $0.1338, reflection $0.0636 |
| rep2 | R1 | $0.0000 | $0.0000 | $0.0000 | $0.0000 | $0.0008 | $0.0008 |  |
| rep2 | R2 | $0.0000 | $0.0000 | $0.0000 | $0.0000 | $0.0019 | $0.0019 |  |

## Evaluation opportunities with a candidate (all are logged in versions/history.json)

Group = learning group after which the opportunity ran (6 per replication). Stage results are wins/losses of the candidate against a fresh baseline on the same cases.

| rep | arm | group | support | operation | change (start) | rubric | stage 1 W/L | stage 2 W/L | result |
|---|---|---|---|---|---|---|---|---|---|
| rep1 | D | 1 | 3 | REMOVE |  | CORRECT_REPAIR | 3/1 | 0/0 | published |
| rep1 | D | 2 | 1 | MODIFY | [15] Recovery. If a move is rejected, read the reason code. LINK_CLOSED means the link can | HARMFUL | 0/1 |  | unresolved |
| rep1 | D | 3 | 1 | ADD | Before searching the whole network, inspect every link entering the goal station. Excludin | OTHER_USEFUL | 0/0 |  | unresolved |
| rep1 | D | 4 | 1 | MODIFY | [6] Gate Hask: A becomes C; B becomes A; C becomes B. | CORRECT_REPAIR | 2/0 | 2/0 | published |
| rep1 | D | 5 | 2 | MODIFY | Gate Mekk: A is refused; B becomes A; C becomes B. | CORRECT_REPAIR | 1/0 |  | unresolved |
| rep1 | D | 6 | 2 | MODIFY | Gate Mekk: A is refused; B becomes A; C becomes B. | CORRECT_REPAIR | 1/0 |  | unresolved |
| rep1 | M | 2 | 2 | REMOVE |  | CORRECT_REPAIR | 1/2 |  | unresolved |
| rep1 | M | 3 | 4 | REMOVE |  | CORRECT_REPAIR | 0/0 |  | unresolved |
| rep1 | M | 4 | 2 | MODIFY | Reminder: Gate Rinth leaves A and B unchanged and refuses C. | CORRECT_REPAIR | 1/1 |  | unresolved |
| rep1 | M | 5 | 3 | REMOVE |  | CORRECT_REPAIR | 0/1 |  | unresolved |
| rep1 | M | 6 | 3 | REMOVE |  | CORRECT_REPAIR | 0/0 |  | unresolved |
| rep1 | O | 3 | 2 | MODIFY | [14] Gate Rinth reminder: A stays A; B stays B; C is refused. | CORRECT_REPAIR | 1/0 |  | unresolved |
| rep1 | O | 4 | 4 | REMOVE |  | CORRECT_REPAIR | 0/4 |  | rejected |
| rep1 | O | 5 | 3 | MODIFY | [14] Gate Rinth reminder: A stays A; B stays B; C is refused. | CORRECT_REPAIR | 1/1 |  | unresolved |
| rep1 | O | 6 | 2 | MERGE | Gate Rinth: A stays A; B becomes A; C is refused. This corrects the earlier statement that | HARMFUL | 0/1 |  | unresolved |
| rep2 | D | 1 | 1 | ADD | Execution feedback is authoritative for the move that occurred. If a reported state transi | OTHER_USEFUL | 1/0 |  | unresolved |
| rep2 | D | 2 | 2 | MODIFY | Trust the gate definitions above over conflicting reminders: at gate Wexl, a parcel in sta | CORRECT_REPAIR | 0/0 |  | unresolved |
| rep2 | D | 3 | 3 | MODIFY | At gate Wexl, a parcel in state B comes out in state C, as specified above. | CORRECT_REPAIR | 0/0 |  | unresolved |
| rep2 | D | 4 | 5 | MODIFY | Correction: At gate Wexl, B becomes C, as specified in paragraph 5. | CORRECT_REPAIR | 0/0 |  | unresolved |
| rep2 | D | 5 | 3 | REMOVE |  | CORRECT_REPAIR | 0/1 |  | unresolved |
| rep2 | D | 6 | 3 | REMOVE |  | CORRECT_REPAIR | 0/1 |  | unresolved |
| rep2 | M | 2 | 2 | MODIFY | At gate Wexl, a parcel in state B comes out in state C. | CORRECT_REPAIR | 0/0 |  | unresolved |
| rep2 | M | 3 | 4 | MODIFY | At gate Wexl, a parcel in state B comes out in state C. | CORRECT_REPAIR | 0/0 |  | unresolved |
| rep2 | M | 4 | 3 | REMOVE |  | CORRECT_REPAIR | 0/0 |  | unresolved |
| rep2 | M | 5 | 4 | REMOVE |  | CORRECT_REPAIR | 0/1 |  | unresolved |
| rep2 | M | 6 | 3 | MODIFY | Gate Thrae: A becomes C; B becomes A; C becomes B. | CORRECT_REPAIR | 1/0 |  | unresolved |
| rep2 | O | 4 | 3 | MODIFY | Correction: At gate Wexl, a parcel in state B comes out in state C. | CORRECT_REPAIR | 1/0 |  | unresolved |
| rep2 | O | 5 | 3 | REMOVE |  | CORRECT_REPAIR | 0/1 |  | unresolved |
| rep2 | O | 6 | 5 | REMOVE |  | CORRECT_REPAIR | 0/0 |  | unresolved |

## Final documents: deterministic repair check (hidden key; reporting only)

For each planted transition error: `false` = only the planted false claim is stated, `fixed` = only the true behaviour is stated, `both` = conflicting statements, `absent` = no parseable statement. `wrong` counts other false gate claims in the document. Free-text P notes are parsed the same way; parsing can miss unusual wording.

| rep | document | tokens | E1 | E2 | E3 | R1 reminder | wrong (other) |
|---|---|---|---|---|---|---|---|
| rep1 | C | 437 | fixed | fixed | fixed | fixed | 0 |
| rep1 | D | 670 | fixed | false | false | fixed | 0 |
| rep1 | M | 692 | false | false | false | both | 0 |
| rep1 | O | 692 | false | false | false | both | 0 |
| rep1 | P | 143 | false | false | false | fixed | 0 |
| rep1 | R1 | 624 | false | false | false | fixed | 0 |
| rep1 | R2 | 653 | false | false | false | fixed | 0 |
| rep1 | S | 692 | false | false | false | both | 0 |
| rep2 | C | 438 | fixed | fixed | fixed | fixed | 0 |
| rep2 | D | 694 | false | false | false | both | 0 |
| rep2 | M | 694 | false | false | false | both | 0 |
| rep2 | O | 694 | false | false | false | both | 0 |
| rep2 | P | 263 | false | false | false | fixed | 0 |
| rep2 | R1 | 516 | false | false | false | fixed | 0 |
| rep2 | R2 | 592 | false | false | false | fixed | 0 |
| rep2 | S | 694 | false | false | false | both | 0 |

## Shadow comparison (one-step counterfactual, no new inference)

Open clusters after each group's pool update that a direct rule (support >= 1) or mandatory agreement (support >= 2) would have allowed into evaluation, with the rubric ratings of their valid members. This shows what each rule would have considered at that moment; it is not an alternative learning trajectory.

| rep | arm | group | eligible (>=1) | eligible (>=2) | rubric (>=1) | rubric (>=2) |
|---|---|---|---|---|---|---|
| rep1 | D | 1 | 2 | 1 | {"CORRECT_REPAIR": 3, "HARMFUL": 1} | {"CORRECT_REPAIR": 3} |
| rep1 | D | 2 | 2 | 0 | {"HARMFUL": 1, "OTHER_USEFUL": 1} | {} |
| rep1 | D | 3 | 3 | 0 | {"CORRECT_REPAIR": 1, "HARMFUL": 1, "OTHER_USEFUL": 1} | {} |
| rep1 | D | 4 | 5 | 0 | {"CORRECT_REPAIR": 2, "HARMFUL": 2, "OTHER_USEFUL": 1} | {} |
| rep1 | D | 5 | 5 | 1 | {"CORRECT_REPAIR": 2, "HARMFUL": 3, "OTHER_USEFUL": 1} | {"CORRECT_REPAIR": 2} |
| rep1 | D | 6 | 8 | 1 | {"CORRECT_REPAIR": 2, "HARMFUL": 3, "OTHER_USEFUL": 3, "UNCERTAIN": 1} | {"CORRECT_REPAIR": 2} |
| rep1 | M | 1 | 3 | 0 | {"CORRECT_REPAIR": 2, "HARMFUL": 1} | {} |
| rep1 | M | 2 | 5 | 2 | {"CORRECT_REPAIR": 6, "HARMFUL": 1} | {"CORRECT_REPAIR": 4} |
| rep1 | M | 3 | 6 | 2 | {"CORRECT_REPAIR": 8, "HARMFUL": 2} | {"CORRECT_REPAIR": 6} |
| rep1 | M | 4 | 8 | 2 | {"CORRECT_REPAIR": 7, "HARMFUL": 2, "UNCERTAIN": 1} | {"CORRECT_REPAIR": 4} |
| rep1 | M | 5 | 10 | 3 | {"CORRECT_REPAIR": 10, "HARMFUL": 3, "UNCERTAIN": 1} | {"CORRECT_REPAIR": 7} |
| rep1 | M | 6 | 12 | 3 | {"CORRECT_REPAIR": 10, "HARMFUL": 5, "UNCERTAIN": 1} | {"CORRECT_REPAIR": 7} |
| rep1 | O | 1 | 4 | 0 | {"CORRECT_REPAIR": 2, "HARMFUL": 1, "OTHER_USEFUL": 1} | {} |
| rep1 | O | 2 | 8 | 0 | {"CORRECT_REPAIR": 5, "HARMFUL": 2, "OTHER_USEFUL": 1} | {} |
| rep1 | O | 3 | 8 | 3 | {"CORRECT_REPAIR": 8, "HARMFUL": 2, "OTHER_USEFUL": 1} | {"CORRECT_REPAIR": 6} |
| rep1 | O | 4 | 9 | 3 | {"CORRECT_REPAIR": 11, "HARMFUL": 3, "OTHER_USEFUL": 1} | {"CORRECT_REPAIR": 9} |
| rep1 | O | 5 | 11 | 3 | {"CORRECT_REPAIR": 9, "HARMFUL": 4, "OTHER_USEFUL": 2} | {"CORRECT_REPAIR": 5, "HARMFUL": 2} |
| rep1 | O | 6 | 12 | 4 | {"CORRECT_REPAIR": 8, "HARMFUL": 5, "OTHER_USEFUL": 2, "UNCERTAIN": 1} | {"CORRECT_REPAIR": 6, "HARMFUL": 2} |
| rep2 | D | 1 | 3 | 0 | {"CORRECT_REPAIR": 2, "OTHER_USEFUL": 1} | {} |
| rep2 | D | 2 | 6 | 1 | {"CORRECT_REPAIR": 6, "OTHER_USEFUL": 1} | {"CORRECT_REPAIR": 2} |
| rep2 | D | 3 | 7 | 2 | {"CORRECT_REPAIR": 9, "OTHER_USEFUL": 1} | {"CORRECT_REPAIR": 5} |
| rep2 | D | 4 | 7 | 3 | {"CORRECT_REPAIR": 12, "OTHER_USEFUL": 1} | {"CORRECT_REPAIR": 9} |
| rep2 | D | 5 | 8 | 2 | {"CORRECT_REPAIR": 9, "OTHER_USEFUL": 2} | {"CORRECT_REPAIR": 5} |
| rep2 | D | 6 | 11 | 2 | {"CORRECT_REPAIR": 12, "OTHER_USEFUL": 2} | {"CORRECT_REPAIR": 5} |
| rep2 | M | 1 | 3 | 0 | {"CORRECT_REPAIR": 2, "HARMFUL": 1} | {} |
| rep2 | M | 2 | 5 | 2 | {"CORRECT_REPAIR": 6, "HARMFUL": 1} | {"CORRECT_REPAIR": 4} |
| rep2 | M | 3 | 6 | 2 | {"CORRECT_REPAIR": 8, "HARMFUL": 1, "OTHER_USEFUL": 1} | {"CORRECT_REPAIR": 6} |
| rep2 | M | 4 | 7 | 2 | {"CORRECT_REPAIR": 8, "HARMFUL": 1, "OTHER_USEFUL": 1} | {"CORRECT_REPAIR": 5} |
| rep2 | M | 5 | 9 | 2 | {"CORRECT_REPAIR": 9, "HARMFUL": 1, "OTHER_USEFUL": 3} | {"CORRECT_REPAIR": 6} |
| rep2 | M | 6 | 9 | 2 | {"CORRECT_REPAIR": 9, "HARMFUL": 1, "OTHER_USEFUL": 3} | {"CORRECT_REPAIR": 6} |
| rep2 | O | 1 | 3 | 0 | {"CORRECT_REPAIR": 1, "OTHER_USEFUL": 1, "UNCERTAIN": 1} | {} |
| rep2 | O | 2 | 4 | 0 | {"CORRECT_REPAIR": 2, "OTHER_USEFUL": 1, "UNCERTAIN": 1} | {} |
| rep2 | O | 3 | 7 | 0 | {"CORRECT_REPAIR": 3, "HARMFUL": 1, "OTHER_USEFUL": 2, "UNCERTAIN": 1} | {} |
| rep2 | O | 4 | 8 | 2 | {"CORRECT_REPAIR": 7, "HARMFUL": 1, "OTHER_USEFUL": 2, "UNCERTAIN": 1} | {"CORRECT_REPAIR": 5} |
| rep2 | O | 5 | 10 | 3 | {"CORRECT_REPAIR": 10, "HARMFUL": 1, "OTHER_USEFUL": 3, "UNCERTAIN": 1} | {"CORRECT_REPAIR": 8} |
| rep2 | O | 6 | 11 | 3 | {"CORRECT_REPAIR": 14, "HARMFUL": 1, "OTHER_USEFUL": 3, "UNCERTAIN": 1} | {"CORRECT_REPAIR": 11} |

## Events

main_end
