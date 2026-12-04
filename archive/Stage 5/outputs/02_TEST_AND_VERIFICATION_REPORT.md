# Stage 5 test and verification report

**Executed offline on Linux with Python 3.12.14 and SQLite 3.53.1.** The Stage 5 suite passed **46 tests**. The unmodified Stage 1B prototype suite separately passed **13 tests**. No API key, model subscription, paid inference or external label adjudicator was used in these checks.

## Commands and results

| Check actually executed | Result |
|---|---|
| From Stage 5, `python -m unittest discover -s tests -v` | 46 passed, zero failures or errors |
| From Stage 1B, `python -m unittest discover -s tests -q` | 13 passed |
| `python -m meeseeks check` and Stage 4 `python datasets/validate_pilot.py` | 54 non-holdout cases, 1,431 lineage-pair checks, zero linked pairs. Reference derivation and strict scoring self-checks passed. |
| Stage 4 checker with `--include-holdout` in a separate temporary custodian copy | 66 cases, 2,145 lineage-pair checks, zero linked pairs. Only aggregate figures were returned. The temporary copy was removed. |
| `python -m meeseeks --db .runtime/release-check.sqlite demo` | 286 scripted calls, 16 H1 source pairs, six effect receipts, two simulated releases on separate lines, one restore. Spend $0. |
| All seven loopback dashboard routes requested over HTTP | Each returned 200 with rendered HTML. Chromium-based Qt WebEngine loaded the actual local dashboard for the overview and repair images. |
| Export of the 12-case development review packet | Neutral export generated with four transferable files. Automated tests exercised JSON/Markdown import, duplicate imports, missing cases, ambiguous evidence, disagreement, adjudication and cross-package rejection. |

## Regression coverage

- **Corpus and verifier.** Frozen manifest checks, malformed JSON, duplicate keys, invalid field combinations, invalid and relative dates, corrected counts, cumulative/duplicate lot accounting, ambiguity, sequestered-path denial and a synthetic twelve-case custody interface.
- **H1 and single call.** Explicit model/actor separation, identical replay view and cutoff, counterbalanced roles under both wordings and routes, first joint request, correct joint/grounded job counts, fresh logical actors, consistent effective P0 request and lossless handling of a valid joint answer with an invalid draft.
- **Learning.** All five operations, grounded success validation, refusal, truncation, missing/incomplete responses, failure reflection, scope mismatch, protected text rejection, exact expected revisions, conflicting semantic decisions, near-duplicate inputs and multiple IDs sharing a source. Unavailable feedback cannot support validation.
- **Governance.** Positive, neutral, harmful, one-group, stale, incomplete, regressive, wrong-scope and wrong-profile candidates. Human TTY authority checks were exercised with mocked terminal input. Scripted receipts cannot authorize live publication. Actual concurrent publisher threads produced one activation. The acceptance suite exercises version pinning, independent rechecks, duplicate command binding, inheritance and rollback. No real operator approved a live release.
- **Recovery and budget.** Disabled-by-default live transport, typed usage validation, integer rounding, count and output caps, phase ceilings, concurrent reservations, full retention on unknown billing/restart, limits on retries, shared-route expenditure, preserved follow-up reserve and manual invoice reconciliation. The hosted envelope was tested with a mocked HTTP boundary, including timeout and duplicate-send prevention.
- **Dashboard and review.** Empty state, populated results, HTML escaping, blind-view restrictions, denominators, simulated provenance, repair attribution and input-only review exports. The live API wire protocol and Windows installation have not been exercised on a genuine provider account or Windows host.

## End-to-end observations

| Stage in the scripted demonstration | Observed |
|---|---|
| Shared source block | 16 frozen source tasks, 32 grounded role jobs, eight combined calls. Each role saw its common source evidence before either proposal was revealed. |
| H1 candidate screening | One executor patch gained 3 distinct development lineages with zero losses. A reviewer patch lost 4 previously correct cases. The latter received a simulated rejection. |
| Gate replay | The recurring executor patch had 3 independent groups. G1 first admitted it at slot 3; G2 at slot 10. The seven-slot delay is fixture-specific. |
| Fresh proof and inheritance | The executor patch repeated its 3 gains and zero losses on a fresh complete 20-pair recheck. Four follow-up cases ran on both fresh S0 and the published M definition. |
| Restore | Restoring M appended generation 2. Its rule bytes matched the original V0 digest. A fresh scripted task ran on the restored version. |
| Separate repair condition | The targeted removal gained 2 distinct development lineages with zero losses on both screen and recheck. C recovered from 0/3 to 2/3 on the three matched recovery assignments. The unchanged defective control stayed at 0/3, the competent static control at 2/3. Two submissions targeted the planted rule and one proposed an unrelated addition. |
| Whole demonstration | 43 submitted dispositions, four exact candidates, four first-screen receipts and two fresh rechecks. There were two simulated approvals, one simulated rejection and one unpromoted repair-side edit. |

The 286 attempts include 40 initial incumbent calls across the two experimental bases, 80 candidate-side trial calls, 80 fresh recheck calls, eight inheritance calls, nine repair-source calls, three repair reflections, nine repair follow-ups and one restore check. Repeated scripted runs reproduce the counts and outcomes. UUIDs, timestamps, blind order and elapsed time vary.

## Interpretation and remaining verification

The scripted adapter deliberately supplies known gains, losses and missed diagnoses to test the instrument. The scorer independently determines whether each emitted answer matches the frozen annotation. These trials establish functional behavior, including successful rejection. They supply no estimate of model benefit, natural error prevalence, false promotion probability or human review time. The primary dataset remains single-author until review. The [readiness handover](06_STAGE_6_READINESS_AND_HANDOVER.md) identifies the provider, custody, cost and human preconditions for live use.
