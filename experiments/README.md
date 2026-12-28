# Experiments and analysis

| Directory | Contents | Status |
|---|---|---|
| [Run 1](meeseeks_run1/RESULTS.md) | Matched logic puzzles. Includes the prompts, checker, ledger, execution records and frozen final evaluation. | Original records and report, unchanged. Read with the [corrections](../docs/corrections.md). |
| [Run 2](meeseeks_run2/RESULTS.md) | Goal and guide-learning comparisons. Includes routing tasks, persistent checkpoints and version history. | Original records and report, unchanged. Its H1 classification is qualified in the [corrections](../docs/corrections.md). |
| [Post-hoc AI analysis](independent_analysis/README.md) | Cross-run re-analysis, scripts and outputs, conducted separately by an AI system after both runs. | Historical. Some proposed corrections were adopted in the publication; others were not. |
| [Publication calculations](publication/) | Corrected estimates, supplementary measures, figures, tests and offline replay. | Current. |

**Which protocol?** [RUN2_PROTOCOL_FROZEN.md](meeseeks_run2/RUN2_PROTOCOL_FROZEN.md) is the design as fixed before the main run; its Git blob is identified in the [archive index](../archive/README.md). [RUN2_PROTOCOL.md](meeseeks_run2/RUN2_PROTOCOL.md) is the same design with later amendments and completion notes. Use the frozen file to judge what was prespecified.

The `RESULTS.md` files and the post-hoc analysis are historical reports. Their numbers are preserved as written; the [paper](../paper/report.md) and [corrections](../docs/corrections.md) give the publication interpretation. Statements in them, and in Run 2's [FINDINGS.md](meeseeks_run2/FINDINGS.md), that later analysis superseded are [listed in the corrections](../docs/corrections.md#6-superseded-statements-in-historical-reports-added-28-december-2026). Use the [reproduction guide](../docs/reproduce.md) for commands and expected outputs. The [historical archive](../archive/README.md) holds the earlier prototypes and the Stage 4 and 5 components that the runners import.
