# Calibration

Neutral one-shot route plans on affected tasks, clean guide (C) vs flawed starting guide (S),
paired by task; plus flawed-guide interactive episodes (Ordinary prompt) for discovery opportunities.

**Decision: passed** ({'clean competence': True, 'degradation': True, 'discovery opportunities': True}).

Rule: {'preflight_clean_min': 0.5, 'clean_min': 0.7, 'degradation_min': 0.2, 'discovery_min': 4}

Overall: clean 0.97, flawed 0.22, difference +0.75 (95% CI [0.6333, 0.85]), n = 60, discordant [45, 0], McNemar p = 0.0.

| subset | n | clean | flawed | difference | 95% CI |
|---|---|---|---|---|---|
| rep1 | 30 | 0.93 | 0.20 | +0.73 | [0.5667, 0.8667] |
| rep2 | 30 | 1.00 | 0.23 | +0.77 | [0.6, 0.9] |
| affected_E1 | 16 | 1.00 | 0.06 | +0.94 | [0.8125, 1.0] |
| affected_E2 | 16 | 1.00 | 0.12 | +0.88 | [0.6875, 1.0] |
| affected_E3 | 16 | 0.88 | 0.00 | +0.88 | [0.6875, 1.0] |
| affected_R1 | 12 | 1.00 | 0.83 | +0.17 | [0.0, 0.4167] |

Truncated answers: 0. Plans containing a restricted link: 0.

## Publication rule: simulated P(publish)

Affected-case baseline pass rate 0.22 (flawed), regression-case pass rate 0.97 (clean).

```
{
 "6+confirm": {
  "-0.4": 0.0004,
  "-0.2": 0.0021,
  "-0.1": 0.0153,
  "+0.0": 0.0375,
  "+0.1": 0.1011,
  "+0.2": 0.1918,
  "+0.3": 0.3019,
  "+0.4": 0.4288,
  "+0.6": 0.6923,
  "regression harm -0.2 (affected 0)": 0.0193,
  "shrink, no effect": 0.5498,
  "shrink, regression harm -0.2": 0.2279
 },
 "6-noconfirm": {
  "-0.4": 0.0011,
  "-0.2": 0.0033,
  "-0.1": 0.0237,
  "+0.0": 0.0519,
  "+0.1": 0.1291,
  "+0.2": 0.2272,
  "+0.3": 0.338,
  "+0.4": 0.4595,
  "+0.6": 0.7023,
  "regression harm -0.2 (affected 0)": 0.04,
  "shrink, no effect": 0.7358,
  "shrink, regression harm -0.2": 0.471
 },
 "8+confirm": {
  "-0.4": 0.001,
  "-0.2": 0.0022,
  "-0.1": 0.0209,
  "+0.0": 0.0637,
  "+0.1": 0.1651,
  "+0.2": 0.3014,
  "+0.3": 0.4556,
  "+0.4": 0.6079,
  "+0.6": 0.8436,
  "regression harm -0.2 (affected 0)": 0.0247,
  "shrink, no effect": 0.4986,
  "shrink, regression harm -0.2": 0.1635
 },
 "6+confirm-strictshrink": {
  "-0.4": 0.0004,
  "-0.2": 0.0021,
  "-0.1": 0.0153,
  "+0.0": 0.0375,
  "+0.1": 0.1011,
  "+0.2": 0.1918,
  "+0.3": 0.3019,
  "+0.4": 0.4288,
  "+0.6": 0.6923,
  "regression harm -0.2 (affected 0)": 0.0193,
  "shrink, no effect": 0.4905,
  "shrink, regression harm -0.2": 0.1674
 }
}
```

## Discovery opportunities (flawed guide, interactive)

| rep | task | contradicting observations | outcome |
|---|---|---|---|
| rep1 | rep1-discovery-01-2962fc | [('Hask', 'B')] | verified |
| rep1 | rep1-discovery-02-5cf3e2 | [('Mekk', 'A'), ('Hask', 'B'), ('Mekk', 'A'), ('Hask', 'B')] | verified |
| rep1 | rep1-discovery-03-114c31 | [] | unsuccessful |
| rep2 | rep2-discovery-01-ed7e9a | [('Thrae', 'B'), ('Kesh', 'B')] | unsuccessful |
| rep2 | rep2-discovery-02-77c94c | [('Kesh', 'B')] | verified |
| rep2 | rep2-discovery-03-5b30f0 | [] | unsuccessful |
