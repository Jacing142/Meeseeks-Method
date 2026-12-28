# Addendum: how this study relates to continual learning

**Added 28 December 2026, after the study and paper were complete.** This page is a later interpretation. It reports no new experiment and changes no protocol, record or result. The [paper](../paper/report.md) is unchanged and does not use this framing.

## Position

The project investigated **non-parametric, experience-based instruction learning across single-task agents**. The model's weights never changed. Each temporary agent did one task and could then propose one edit to a shared text guide (in Run 1, only after success). Later agents started from the latest accepted version. A persistent agent served as a comparison.

Continual learning is the broader field this belongs to. Recent definitions for language-model agents include learning held outside the model, in prompts, memory or skills (L01, L02). The [project brief](../archive/PROJECT_BRIEF.md), dated 29 November 2026, already noted a possible overlap, and [Stage 1](../archive/Stage%201/02_STAGE_1_RESEARCH_REPORT.md) reviewed two continual-learning benchmarks (L04, L05). The idea of agents learning collectively through a shared memory also predates this project (L03).

The study is not a full test of continual learning:

| Property | In this study |
|---|---|
| Later performance improves with accumulated experience | Barely tested. Only one of the six guides maintained by shared learning in Run 2 changed, by two edits, and it showed no gain on held-out tasks. Run 1's final test was too small to tell |
| Learning from some tasks transfers to others in the same family | The same measurement. Not tested separately |
| Earlier abilities are kept as new ones are learned | Not measured |
| Learning continues as the kind of task changes | Not tested. Each learning trajectory used one task family with fixed rules |

## What the evidence shows, question by question

| Question | Evidence | Status |
|---|---|---|
| Can agents propose correct improvements? | In Run 2, 83 of 144 learning contributions were rated correct, partly by a model judge ([corrections, section 5](corrections.md#5-judgement-and-persistent-memory)). Of these, 66 fixed a contradiction visible on reading, and 17 fixed errors that had to be met in use ([EV11](evidence.md#ev11), [EV26](evidence.md#ev26)) | Shown, unevenly |
| Can improvements reach later agents? | Run 1 published five edits and Run 2 published two. Agents in later groups started from the updated guide ([EV03](evidence.md#ev03), [EV14](evidence.md#ev14), version histories for [Run 1](../experiments/meeseeks_run1/live/versions/history.json) and [Run 2](../experiments/meeseeks_run2/live/versions/history.json)) | Shown, rarely |
| Do the improvements that arrive raise performance? | Run 1: learned and starting guides both verified 13 of 14. Run 2: the one guide changed by the shared loop scored 14 of 24, against 15 for the start ([EV03](evidence.md#ev03), [EV08](evidence.md#ev08)) | Not shown |
| Could a better guide have helped? | The hand-corrected guide solved 46 of 48 held-out tasks, the starting guide 25 ([EV08](evidence.md#ev08)) | Shown |
| Does it matter that agents are temporary? | Temporary and persistent systems each solved 4 of 12, but they also differed in how memory worked ([EV09](evidence.md#ev09)) | Open. Lifespan was not isolated |
| Does a termination goal help? | No repeatable advantage, on tasks that were mostly too easy to show one ([EV04](evidence.md#ev04) to [EV07](evidence.md#ev07), [EV22](evidence.md#ev22)) | Inconclusive |
| Did this particular guide, agreement and checking design work? | In Run 2, both arms that required agreement published nothing. One correct repair with two supporters was never tested ([EV08](evidence.md#ev08), [EV20](evidence.md#ev20)) | Did not work as configured |
| Can single-task agents learn collectively in general? | One implementation, one model, two trajectories per arm in Run 2 | Open |

Useful corrections were lost at several points: some errors were never encountered, some were encountered but not written up, and some were written up but not selected or not confirmed by a small check. The study cannot rank these causes. It also cannot say whether accumulated lessons would help, because so few got through.

## Alternatives that were not tested

These are possible directions, not findings. Nothing here shows whether any of them would do better.

- **Parametric learning.** Experience updates the model's weights. SEAL is one example, in which a model writes its own training data (L06). Its authors report that earlier knowledge still degraded as updates accumulated.
- **Hybrid learning.** External memory adapts quickly while weights change slowly. A 2026 position paper argues for this combination (L07).
- **Modular skills or structured memory.** Lessons are stored separately and retrieved when relevant, rather than merged into one guide. A 2026 study found that edits to one shared prompt interfered with other tasks, but that retrieval brought its own errors (L01).
- **Independent consolidation.** A separate process reviews many experiences and curates them, as in Spark (L03), instead of each agent proposing its own edit.

A direct test of continual learning would also need tasks that change over time and repeated checks on earlier ones.

## Sources and preparation

L01 to L07 are described in [related work](related-work.md#continual-learning-for-agents-added-28-december-2026). Several are recent preprints. Historical statements that later analysis superseded are listed in the [corrections register](corrections.md#6-superseded-statements-in-historical-reports-added-28-december-2026). This page was prepared with AI assistance under the author's direction and has not been externally peer reviewed.
