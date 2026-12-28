# Dry-run checklist

Fake scripted model, $0 real spend. Simulated charges use Stage 4 planning rates.

Main run: {"calls": 515, "settled": 407118750, "estimate": 351958200, "usage_charged": 407118750, "usage_estimate": 351958200, "uncertain": 0, "uncertain_calls": 0, "reconciled": 0, "held": 0, "unresolved": 0}
Budget-stop run (cap $2.6): stream stop = True

| path | observed |
|---|---|
| first-attempt pass | yes |
| rejection then retry pass | yes |
| two rejections -> terminated, no contribution | yes |
| no M/O agent made a call after termination (<=2 attempts, contribution only if verified) | yes |
| contribution after verified answer | yes |
| invalid contribution recorded and excluded | yes |
| agreement by exact match | yes |
| agreement by AI judge | yes |
| judge said different | yes |
| NOTHING agreed recorded | yes |
| regression check blocked a harmful candidate | yes |
| 2,000-token cap blocked a candidate | yes |
| automatic publication | yes |
| rollback (owner command) | yes |
| P save_note | yes |
| P delete_note | yes |
| P update_instructions | yes |
| P oversized instructions refused | yes |
| P truncation logged | yes |
| P-final forked full frozen history | yes |
| budget stop ended the stream cleanly | yes |
| matched final test complete despite the stop (reserve held) | yes |
| unknown charge blocks further calls | yes |
| real spend $0 (fake model, no network) | yes |
