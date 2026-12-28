# Dry-run checklist

Fake scripted model, $0 real spend. Simulated charges use the planning rates. Scripted behaviour exercises
code paths only; it is not evidence that any real model learns.

Main run status: {"partA_core": "complete", "confirm": "skipped", "learning_rep1": "complete", "learning_rep2": "complete", "final_core": "complete", "kk_core": "complete", "kk_extra": "complete", "partA_extra": "complete", "final_extra": "complete"}
Budget-stop run status: {"partA_core": "complete", "confirm": "skipped", "learning_rep1": "stopped", "learning_rep2": "stopped", "final_core": "complete", "kk_core": "stopped", "kk_extra": "stopped", "partA_extra": "complete", "final_extra": "complete"}
Main run simulated Run 2 spend $1.6343 (+ real Run 1 carry-forward $1.3185).

| path | observed |
|---|---|
| K&K: first-attempt pass | yes |
| K&K: rejection then retry pass | yes |
| K&K: two rejections -> unsuccessful closure -> failure contribution | yes |
| routing: verified via EXECUTE_AND_SUBMIT | yes |
| routing: verified via EXECUTE then SUBMIT | yes |
| routing: inability declined once, accepted on the second report | yes |
| routing: premature abandonment recorded (solvable task) | yes |
| routing: executed restricted link recorded and never certified | yes |
| routing: contradicted invalid submission recorded | yes |
| routing: blind invalid submission recorded | yes |
| routing: hidden closed link hit, then recovered and verified | yes |
| routing: decision limit closure with repeated failing sequences | yes |
| routing: truncated decision recorded separately | yes |
| failure-path contributions recorded (routing) | yes |
| NOTHING contributions recorded | yes |
| invalid contribution recorded and kept out of the pool | yes |
| pool: exact-match agreement | yes |
| pool: judge agreement | yes |
| pool: judge said different | yes |
| pool: agreement across groups (cross-batch) | yes |
| pool: stale proposal invalidated after a publication | yes |
| D: single proposal entered evaluation | yes |
| publication: fresh baseline per opportunity (evaluation records) | yes |
| publication: automatic publication | yes |
| publication: confirmation block run | yes |
| publication: safety block on restricted-link plans | yes |
| publication: unresolved or rejected candidate | yes |
| rollback (owner command) restores an earlier version | yes |
| P: update_instructions, save_note, delete_note, summarise_history, forget_task all used | yes |
| P: shared 2,000-token memory cap refused an oversized note | yes |
| P: forced history truncation logged | yes |
| P: reflection turn after an unsuccessful task | yes |
| optimisers R1 and R2 recorded for each replication | yes |
| final document test: 8 documents x held-out cases, both replications | yes |
| complete system: M/O contributions recorded with applied=false | yes |
| complete system: P forks used tools/reflection; frozen P memory unchanged | yes |
| quality: deterministic and judge ratings recorded | yes |
| budget: Run 1 carry-forward counted in the aggregate | yes |
| budget: tight allocations stopped an item cleanly at a matched boundary | yes |
| budget: top-priority final evaluation still completed in the stopped run | yes |
| budget: unknown charge blocks further calls | yes |
| real spend $0 (fake model, no network) | yes |
