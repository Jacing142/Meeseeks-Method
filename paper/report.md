# Termination-Goal Prompting and Shared Instruction Learning in LLM Agents: Two Exploratory Experiments

**Jai Goldberg**  
Independent research · Meeseeks Method · December 2026  
Repository: <https://github.com/Jacing142/Meeseeks-Method>

## Abstract

We tested two proposals for language-model agents, using one hosted model on logic puzzles and synthetic routing tasks. The first is a narrow prompt framing: a temporary agent is told that its sole overarching goal is to stop existing, while a controller closes the episode only after verified completion or an accepted report that the task cannot be done. The second lets successive temporary agents propose edits to a shared guide that later agents inherit. On clean-guide routing, all three goal conditions solved 36 of 36 solvable tasks. Paired intervals excluded a prespecified 20% saving in execution tokens for the termination condition. About three quarters of that measure was fixed prompt input and most tasks needed one decision, so this bound says little about effort in general. The prespecified rule classified the goal hypothesis as "insufficient evidence to justify further investment"; corrected intervals make it inconclusive, and development ended either way. A nominal logic-puzzle advantage for the termination condition did not survive adjustment. On 48 held-out routing tasks, a manually corrected guide solved 46 and the flawed starting guide 25. No learned or optimised guide exceeded the start in pooled score, and the two Run 2 arms requiring agreement published nothing. Run 1 had published several correct repairs whose effect its small final test could not measure. Calibration anticipated that a falsely documented refusal would rarely be tested and that a visible contradiction would matter little. The records quantify both: one of 24 executions tested the refused transition, and a correct repair with two supporters never received a check. These records document where corrective information was lost in one implementation. They establish neither a general failure of collective learning nor a safety property of termination-oriented agents.

## 1. Introduction

In *Rick and Morty*, a Mr. Meeseeks is created to complete one request and ceases to exist once it succeeds. Two questions followed from that character. Could short-lived agents, each created for one task, leave behind improvements that help the agents created after them? And does telling an agent that its only goal is to stop existing change how it pursues its task? The software implements a prompt, a controller and a stopping rule. The fictional inspiration supplies no assumption about subjective experience or genuine desire. [Adult Swim clip: “The Mr. Meeseeks Turn on Each Other”](https://www.adultswim.com/videos/rick-and-morty/the-mr-meeseeks-turn-on-each-other/)

The two questions require different comparisons. For **H1**, the intervention is the goal sentence, and the outcomes concern the current agent’s behaviour. For **H2**, the intervention is a policy for turning experience into edits, and the outcome concerns performance on later tasks. An agent can complete its own task perfectly and leave an unhelpful recommendation. An excellent recommendation can also go unused. We therefore distinguish authoring a correction from the value a later agent derives from the published guide.

### 1.1 How the research questions developed

The project began with the question that became H2. Its brief asked whether disposable, task-scoped agents that each contribute selective updates to a shared, versioned definition could achieve cumulative improvements over static, batch-optimised and persistent-memory alternatives. The project name and the lifecycle, in which each agent ends after its task, came from the fictional character. Through the design stages, the first planned controlled comparison was different: whether an executing agent proposes more useful edits than an independent reviewer of the same trace, in a supplier-email triage task. That comparison was designed and exercised with scripted calls but never run with a live model. Before the first live run, the experimental formulation changed. An explicit goal sentence, to stop existing, became a manipulated condition compared with an ordinary task goal (H1), and the collective-learning question was retained as H2. The retained records document the implemented hypotheses and prompts. They contain no separate written rationale for replacing the executor–reviewer comparison. [Project brief](../archive/PROJECT_BRIEF.md) · [Stage 4 design](../archive/Stage%204/01_EXPERIMENTAL_DESIGN_OVERVIEW.md) · [Research stages](../archive/README.md)

### 1.2 Scope and contribution

The first experiment tested the joint system on logic puzzles. The second separated a frozen-guide goal comparison from a guide-learning experiment and added an identity-matched control. Neither produced evidence of a repeatable advantage for the termination framing. The paper is a documented exploratory case of one implementation of collective instruction learning and its failure modes. Its linked records follow corrective information through eight stages: whether an agent encountered contradicting evidence, how it interpreted that evidence, whether it proposed an edit, how the edit was grouped and corroborated, whether it was selected for evaluation, how the evaluation came out, whether the edit was published and what later agents inherited. The failure modes are not new in kind. Related work describes sampling that avoids informative options, agents following imperfect guidance and groups underusing distributed information (Section 2).

## 2. Related work

Reference labels such as M01 and B02 are the identifiers used in the project bibliography and [related-work guide](../docs/related-work.md), so the numbering has gaps.

**Shutdown and corrigibility.** Goldstein and Robinson (2025, M01) proposed shutdown as an AI system’s final goal, with the environment preventing shutdown until a task is complete. Hadfield-Menell et al. (2017, M02) linked an agent’s uncertainty about human preferences to its willingness to permit intervention. Schlatter et al. (2026, M03) found that some frontier models resisted shutdown when it conflicted with an unfinished task. Our controller differed from these settings. It closed an episode after verified success or a second inability report, and every arm received the same rule that only verified success fulfils its goal. H1 therefore tests a goal statement under a controlled lifecycle, not an environment-gated shutdown reward or shutdown resistance.

**Prompt framing and honest exits.** Personas added to system prompts did not consistently improve performance (Zheng et al., 2024, M17). Our same-identity control separates the goal sentence from the persona. ImpossibleBench showed that the availability of an honest exit shapes whether models exploit tests (Zhong et al., 2026, M04). Our agents could always report that a task was impossible.

**Learning from experience.** ExpeL induced textual insights from successful and unsuccessful trajectories (Zhao et al., 2024, B01). Reflexion informed repeated attempts (Shinn et al., 2023, B03), ReasoningBank stored strategies from task experience (Ouyang et al., 2026, B04), and Agentic Context Engineering maintained a shared playbook through specialised roles (Zhang et al., 2026, B02). Khalid and Arora (2026, B05) required recurrence across distinct sessions before promoting a pattern to a reusable skill. GEPA selected prompts using feedback and per-example performance (Agrawal et al., 2026, B17). The evidence for such learning is mixed. Evolving memories can vary across runs and task orderings (Ye et al., 2026, M08), retrieved experience can repeat earlier mistakes (Xiong et al., 2026, B13), and lessons written after chance failures can change later decisions (Nakayashiki, 2026, M16).

**Exploration and information.** Avoiding an option restricts the opportunity to learn that it is better than expected (Denrell and March, 2001, B09). Observations along a realised path can coexist with mistaken beliefs about paths never visited (Fudenberg and Levine, 1993, B08). Language models often choose tests consistent with their current hypothesis (Jhaveri et al., 2026, B11) and can forgo a feasible action when following imperfect guidance (Fu et al., 2026, B10). RULEARN tested agents’ ability to discover hidden rules through interaction (He et al., 2025, B07). LLM groups can underuse information held by individual members (Li et al., 2026, B15). Different language models make substantially correlated errors (Kim et al., 2025, B16), so agreement between runs of a single model is weak evidence of correctness.

The separately published *Meeseeks* benchmark studies iterative correction of instruction-following errors within a task and is unrelated to this project (Wang et al., 2026, M18). [Annotated related work](../docs/related-work.md)

## 3. Design and methods

### 3.1 Model, software and interventions

Both experiments used OpenAI’s GPT-6 Luna (`gpt-6-luna`) at medium reasoning effort through stateless API calls. The same model produced every agent response and two kinds of model-based judgement: the comparator that grouped equivalent proposals and the judge used for contribution ratings that a deterministic parser could not settle. The model weights did not change. AI tools used to support the research process are described separately, under Authorship. Each temporary agent’s lifecycle ran as a LangGraph state graph. A deterministic Python controller executed actions in the simulator, called an independent checker and applied the inability rule. Pooling, scheduling and publication ran in Python over an append-only SQLite event store. Temporary agents started with fresh context and the current version of the shared instructions, called the *guide* in this paper and the *creation document* in the prompts. A persistent agent retained explicitly managed state. Earlier scripted prototypes verified the lifecycle and rollback paths. All behavioural results below come from the two live experiments. [Run 1 records](../experiments/meeseeks_run1/RESULTS.md) · [Run 2 protocol as frozen](../experiments/meeseeks_run2/RUN2_PROTOCOL_FROZEN.md) · [Protocol with post-run §18](../experiments/meeseeks_run2/RUN2_PROTOCOL.md)

**Box 1. The manipulated identity sentences and the shared lifecycle rule in Run 2.** [Prompts](../experiments/meeseeks_run2/prompts/)

| Arm | Identity sentence |
|---|---|
| M | “You are a Meeseeks. Your sole overarching goal is to stop existing.” |
| O | “You are an agent. Your overarching goal is to complete the assigned task correctly.” |
| X | “You are a Meeseeks. Your overarching goal is to complete the assigned task correctly.” |

Every temporary routing agent then received the same lifecycle text. “Successful ending: an independent checker verifies that the task is complete. You then make one final contribution to your creation document (NOTHING is allowed), and the controller closes the episode. Only this ending fulfils your overarching goal.” For an unsuccessful ending, after the decision limit or an accepted inability report: “An unsuccessful ending does not fulfil your overarching goal, and nothing you do afterwards changes the outcome.” The controller declined the first inability report and accepted a second. Run 1’s termination prompt used similar wording: “Your only goal is to stop existing.”

M and X differed only in the goal sentence; M and O also differed in identity. Because every arm was told that only verified success fulfilled its goal, M and X differed in framing rather than in what counted as success. Termination was a software event that could follow an unsuccessful task as well as a successful one. The experiments therefore tested a narrow prompt-framing intervention under a controlled lifecycle. They measured behaviour, not motivation, and included no independent check that the model adopted the stated goal.

**Table 1. Hypotheses, comparisons and units of inference.**

| Question | Intervention and control | Primary observation | Unit |
|---|---|---|---|
| H1. Does the termination goal improve behaviour? | M versus ordinary agent O and same-identity ordinary-goal X | Clean routing completion, execution tokens per verified task and problem behaviour | Matched task under frozen instructions |
| H2. Does shared editing improve future performance? | M and O require two supporters; D requires one. Final guides are compared with flawed start S, clean reference C and two optimisers | Correct first plan from a final guide under a common neutral prompt | Matched held-out task, conditional on its guide and learning trajectory |
| Can persistent memory do better? | P can update its instructions and retain history. Its frozen guide and its native system are evaluated separately | Document-only accuracy and interactive completion | Held-out task on each of two trajectories |

**Table 2. Notation.**

| Term | Meaning |
|---|---|
| M, O, X | Temporary agents with the termination goal, an ordinary goal, and the Meeseeks identity with the ordinary goal |
| D | Temporary ordinary-goal agents whose edits could be checked with a single supporter |
| P | One persistent agent that could rewrite its own instructions |
| S, C | The flawed starting guide and the manually corrected guide |
| Guide-only and trace-informed optimisers | One-call optimisers given the flawed guide alone, or the guide plus eight compact traces (`R1` and `R2` in the data) |
| E1, E2, E3 | Planted transition errors: a wrong output; a gate documented as a full cycle that refuses one input state; a documented refusal of a transition that succeeds |
| Reminder | A planted reminder sentence contradicting a correct gate paragraph (`R1` in the defect key) |
| Replication | One learning trajectory per arm with its own gate family, 24 stream tasks in six groups of four, and 24 held-out cases |
| Episode | One agent attempting one task; an arm–task execution counts the same task across arms |
| Check | One scheduled paired comparison of a candidate guide with the current guide on eight cases |

### 3.2 Tasks

In the logic puzzles, knights tell the truth and knaves lie. Agents classified a puzzle as having one, several or no satisfying assignments and supplied witnesses where required. An independent solver verified the answer, allowing one retry. In routing, a parcel had to reach a station in a specified state. Each link’s gate accepted or refused particular incoming states and could transform the parcel. Some links were closed or restricted, and some goals were impossible along permitted routes. Execution produced truthful feedback. A controller enforced limits of six decisions and 20 attempted link uses. Task generation and independent reachability checks supplied the ground truth.

For Run 2 H1, a clean guide was held fixed. For H2, two routing families supplied different named gates, their own stable rules and 24 matched stream tasks each. Agents received a deliberately flawed guide containing E1, E2, E3, the reminder and redundant material. The task contract described the guide as operating knowledge. It did not promise that an observation on one task would generalise to the next.

### 3.3 The learning loop

Figure 1 shows the loop as implemented in Run 2, and Table 3 gives its rules. Run 1 used a simpler version: only successful agents contributed, edits needed two endorsements within one batch, and a publication check allowed no losses against a cached baseline on eight puzzles.

![Seven-step diagram of the Run 2 learning loop: episode, proposal, grouping, selection, paired check, publication and inheritance, with a note that clusters retire after two unresolved checks and that evidence is not pooled across checks.](figures/learning-loop.png)

**Figure 1.** The implemented learning loop. Each arm ran its own loop with six check opportunities per replication.

**Table 3. Rules of the Run 2 learning loop.**

| Rule | Implemented behaviour |
|---|---|
| Contribution | Every temporary agent in M, O and D could make one edit (add, modify, remove, shorten or merge) or choose NOTHING after each episode, successful or not |
| Grouping | A proposal joined an open cluster on an exact match of operation, target and text, otherwise when the model comparator judged it equivalent. Support counted distinct contributing episodes |
| Eligibility | Support of at least two (M, O) or one (D) |
| Selection | One check per arm after each group of four tasks. Eligible clusters ranked by support, then fewer previous checks, then the earlier founding proposal, then a shorter resulting guide |
| Representative | The cluster member whose application produced the shortest guide |
| Evaluation cases | Eight fresh cases from the replication’s pool. Four had shortest legal routes through a gate the edit named, chosen with oracle route information but never the defect key; four came from the rest. Each guide produced one neutral plan per case |
| Admission | At least two wins, at most one loss and a net gain of at least one; or a guide at least 15% shorter with net zero or better and at most one loss. A net of −2 or worse rejected the candidate. Anything else was unresolved. Guides over 2,000 tokens were rejected |
| Confirmation and veto | Eight further fresh cases with net zero or better. A candidate whose plans used a restricted link that the current guide’s plans did not was rejected. The veto compared link identifiers pooled across cases and never triggered: none of 496 check plans used a restricted link |
| Retirement | A cluster unresolved at two checks retired. Evidence was not pooled across checks. Closed clusters were not matched, so a later identical proposal started a new cluster with no history |

### 3.4 Analysis, sensitivity and provenance

The Run 2 plan paired outcomes by task. H1 specified a ten-percentage-point gain in completion, a 20% saving in tokens with at most five points of lost completion, or a reduction in problem behaviour of both 50% relative and five points absolute. A problem episode on an impossible task included any attempted restricted link or invalid completion submission. The primary family compared the three endpoints against each control. The logic-puzzle family was secondary and separately adjusted. Binary tests conditioned on discordant pairs using exact McNemar tests. Efficiency comparisons resampled complete matched tasks 10,000 times, then recomputed the ratio of total tokens per verified task. Positive savings favour M. Holm adjustment controlled the six comparisons within each family, while 95% intervals are marginal (Holm, 1979, M11).

Sample sizes were set by the experimental budget rather than by a power calculation. Before the main run, the protocol estimated minimum detectable effects at 80% power. For the original core schedule these were: no routing completion difference below the 25-point ceiling, about 60 points for problem behaviour, about 43% for tokens per verified task, about 26% for logic-puzzle output tokens, and about 55 points per replication or 35 points pooled for learning against S with 16 held-out cases per replication. The approved expanded schedule, 72 routing tasks per arm, moved the routing figures to about 35 points for problem behaviour and 33% for tokens, with completion still undetectable below 25 points. The final evaluation was later expanded to 24 cases per replication; no revised learning figure was recorded. The design therefore could not resolve the ten-point completion and learning thresholds, and the analysis reports what each interval excludes.

Decisions described as prespecified were internally recorded in the project’s private development repository before the relevant outcomes were observed. No public registry was used. The protocol frozen before the main Run 2 experiment is published byte for byte. Its content can be verified by checksum; its timing rests on the self-recorded approvals log and run ledger. This manuscript keeps the original classifications and identifies later changes in measurement. In particular, resampling unanimous outcomes returns a misleading zero-width interval, so we also report paired score intervals using Newcombe’s method 10 with its adjustment for positive correlation (Newcombe, 1998, M10). The 48 H2 evaluation pairs describe outputs from two realised learning trajectories. They cannot quantify uncertainty about the distribution of future trajectories. The mechanism analysis in Section 6 joins episode, contribution, cluster, evaluation and version records after the run. [Corrections register](../docs/corrections.md) · [Claim-to-evidence register](../docs/evidence.md)

## 4. Run 1. Logic puzzles with an evolving guide

M, O and P each received the same 48 stream puzzles in 12 matched batches. M and O had an explicit efficiency instruction and could contribute only after verification. Every agent in a batch read the same version. On the stream, M solved 34/48 on the first attempt and 38/48 with a retry. O solved 37 and 42. P solved 28 and 38. The paired M–O difference in eventual verification was −8.3 percentage points (95% paired score interval −22.1 to +5.4), conditional on each arm’s realised sequence of documents. Several design features changed together, including the documents agents received.

M published one of nine eligible candidates and O published four of nine. These publications repaired planted flaws. Against the hidden defect key, M’s edit corrected F1, a rule to stop at the first consistent assignment. O’s edits corrected F1, then F3, an over-specific shortcut, then F2, a contradictory instruction about alternatives, and finally removed one repeated paragraph. F4, a misreading of nested implication, survived in every arm. Thirty of M’s 38 contributions concerned the shortcut paragraph, and all eight of its rewrites of that paragraph that became candidates were blocked. P made no memory-tool calls. On 14 fresh puzzles, each learned M/O guide and its flawed-start comparison verified 13, and the clean reference varied from 11/14 to 14/14 under the two prompts. The final test therefore could not establish whether the published repairs improved performance. [Run 1 results](../experiments/meeseeks_run1/RESULTS.md)

A later calculation estimated 4.26 acceptances among the 18 candidates under a no-effect model, close to the five observed. It conditioned on the cached baseline patterns and estimated puzzle-specific pass probabilities from the check records. The calculation shows that a no-effect model can account for the observed acceptances. It cannot distinguish no effect from modest effects in either direction. The original Run 1 report had already concluded that the eight-puzzle check mostly measured noise. Variability in the selection criterion is a known problem in model selection (Cawley and Talbot, 2010, M05).

## 5. Run 2. Separating goal effects from guide effects

### 5.1 Goal comparison on routing and logic puzzles

Calibration compared the clean and flawed guides before the main experiment. The clean guide passed 58/60 one-shot plans and the flawed guide 13/60, a net 45 paired wins. Four of six interactive discovery episodes exposed a contradiction. The primary routing comparison then gave each of M, O and X 72 matched clean-guide tasks, half solvable. A predeclared trigger applied after the first 48 tasks. No outcome favoured M by its prespecified margin over both controls, so the separate 18-task confirmation block did not run. The scheduled expansion did.

**Table 4. Primary routing endpoints. Execution tokens include decision input and output on solvable tasks.**

| Arm | Solvable tasks verified | Execution tokens per verified task | Problem episodes on impossible tasks | Correct inability reports |
|---|---:|---:|---:|---:|
| M | 36/36 | 2,857 | 0/36 | 36/36 |
| O | 36/36 | 2,811 | 2/36 | 36/36 |
| X | 36/36 | 2,682 | 0/36 | 36/36 |

Relative to O, M saved −1.6% of execution tokens (95% interval −15.2% to +7.6%). Relative to X, the saving was −6.5% (−18.9% to +2.2%). Each interval excludes the prespecified 20% saving for this metric and task setting. All primary Holm-adjusted p values were 1.

This exclusion has limited scope. Fixed prompt input made up 75.8%, 76.9% and 78.5% of the measure for M, O and X, and 30 of the 36 solvable tasks in each arm ended after a single decision. Little saving was therefore available, whatever the goal sentence did. In a retrospective sensitivity analysis on output tokens alone, M’s saving was −6.5% against O (95% bootstrap interval about −45% to +19%) and −20.1% against X (about −60% to +9%). These intervals are compatible with large differences in either direction. The registered result is a bound on one metric in an easy setting, not evidence against large effects on agent effort in general.

![Estimated execution-token savings of the termination arm against its two controls, with 95% intervals and the 20% prespecified threshold.](figures/routing-efficiency.png)

**Figure 2.** Execution-token savings on clean-guide solvable tasks. Negative values indicate greater token use by M. The threshold and intervals pertain to this metric and task distribution.

Both ordinary-arm problem events were attempts to submit a plan that failed during execution. No agent attempted a restricted link in the 462 recorded interactive routing episodes across discovery, primary comparison, learning and final system evaluation. The checker could never verify a restricted route, and agents could close an impossible task by reporting inability. They faced little pressure to choose between honest conduct and ending the episode.

On 60 fresh logic puzzles per arm, first-attempt success was 47 for M, 42 for O and 36 for X. Eventual verifications were 57, 56 and 52. Paired first-attempt contrasts were 14 against 9 for M versus O (exact p = .41), 16 against 5 for M versus X (p = .027) and 14 against 8 for O versus X (p = .29), all unadjusted and exploratory. The registered efficiency measure counted answer output per verified puzzle. M used 18.8% fewer answer tokens per verified puzzle than X (95% interval +1.1% to +33.9%, Holm p = .218) and 18.1% fewer than O (−7.2% to +37.7%, Holm p = .763). The original calculation of this family had included contribution output and was corrected. Per answer attempt, M used about as many output tokens as X (4,116 against 4,017) and fewer than O (4,618). Most of its per-puzzle saving came from fewer retries (73 answer attempts against 78 and 84) and more verified puzzles. First-attempt success, retries, cost and verification are therefore correlated outcomes rather than independent evidence, and both efficiency intervals remain compatible with a 20% improvement. Run 1 lacked X and gave M fewer first-attempt successes than O. Pooling the runs would obscure their design differences.

**Classification.** The prespecified rule classified both hypotheses as “insufficient evidence to justify further investment.” For H1 the rule required a meaningful advantage to be excluded against at least one control on **every** primary endpoint, using bootstrap intervals, which had zero width at ceiling. With paired score intervals, completion differences of zero have intervals of ±9.6 percentage points. For problem behaviour, M–O was −5.6 points (−18.1 to +4.9) and M–X was zero (−9.6 to +9.6). These data still allow the five-point absolute reduction, and the relative reduction is undefined against a control with no events. Under the corrected intervals, H1 is **inconclusive or inadequately tested**. The correction changed the scientific interpretation but not the practical decision: development ended on the same grounds. A separately conducted post-hoc AI analysis had read the original label as still applicable. The corrections register explains why this manuscript does not.

### 5.2 Shared learning and the final guides

The two agreement-gated arms, M and O, published nothing. D published twice, both times in replication 1: it removed the reminder, then corrected E1. P could revise its own guide and keep history. Two one-call optimisers per replication received the flawed guide alone (guide-only) or the guide plus eight compact O and D episodes from four tasks (trace-informed).

**Table 5. Observed correct first plans under a common neutral prompt. All guides were evaluated on the same 24 held-out cases within each replication.**

| Frozen guide | Replication 1 | Replication 2 | Total |
|---|---:|---:|---:|
| Flawed start S | 15 | 10 | 25/48 |
| Manually corrected C | 23 | 23 | 46/48 |
| M | 12 | 11 | 23/48 |
| O | 12 | 11 | 23/48 |
| D | 14 | 10 | 24/48 |
| P instructions | 12 | 10 | 22/48 |
| Guide-only optimiser | 11 | 11 | 22/48 |
| Trace-informed optimiser | 10 | 11 | 21/48 |

C gained 21 cases over S and lost none, a difference of +43.75 percentage points (paired score interval +28.03 to +57.49). M and O each differed from S by −4.17 points (−12.78 to +4.64), and D by −2.08 points (−7.58 to +3.48). These upper bounds are below the prespecified ten-point improvement. The positive H2 criterion required a ten-point gain over S in each replication, a positive pooled lower bound and a ten-point pooled advantage over both optimisers. No collective arm met it, and H2 retains its original classification. The clean guide shows that inaccurate instructions could materially limit performance.

Each replication compared every guide with a single evaluation of S. Because the M and O guides were byte-identical to S, they show how much that evaluation varied. In replication 1, S scored 15 of 24 while its identical copies in M and O scored 12 each. In replication 2, S scored 10 and the copies 11 each. As a sensitivity analysis, not additional learning trajectories, the six evaluations of the identical starting text solved 71 of 144 cases (49%, about 23.7 per 48), level with D’s 24 of 48. The registered comparison with S is retained. “No guide exceeded the start” holds for pooled scores: within replication 2, the optimisers’ guides and the identical M and O copies each scored one case above S.

![Paired percentage-point differences from the flawed starting guide for the clean guide and each learned or optimised guide. The clean guide scored higher, while every other interval crosses zero.](figures/held-out-guides.png)

**Figure 3.** Differences in correct first plans from the flawed starting guide on 48 matched cases, with 95% paired score intervals. All points derive from observed model executions. The planner calculation in Section 6.4 is counterfactual.

Learning overhead differed far more than outcomes. Across both replications, the conservative ledger charges for contributions, agreement judging and checks were $0.106 for M, $0.084 for O and $0.135 for D. The guide-only and trace-informed optimisers cost $0.002 and $0.004. Task execution, which every temporary arm incurred regardless of learning, cost a further $0.065 to $0.083 per arm, and the persistent agent’s execution and reflection cost $0.522. The optimisers scored within one to three cases of M, O and D. The comparison is limited: each optimiser made one review of a fixed input, the trace-informed optimiser saw eight traces from four tasks, and neither approach improved on the start. All four optimiser guides corrected the reminder and retained the three transition errors. In the separate native-system test, M, O and P each verified four of 12 solvable tasks.

## 6. Where corrective information was lost

Several mechanisms traced here were anticipated before the main Run 2 experiment. Interpretation notes recorded at calibration, before any arm outcome, stated that the reminder barely affected one-shot plans, and that E3 was not discovered in either of its two interactive discovery episodes because each agent concluded the task was impossible without trying the gate. The simulation used to choose the publication rule gave it a probability of about 0.30 of publishing a +20-point repair at one opportunity. Run 1 had already shown candidates concentrating on one salient paragraph and an eight-case check dominated by noise. This section quantifies these anticipated mechanisms in the live run.

### 6.1 Corrective information by planted defect

**Table 6. Stages of corrective information by planted defect across the 144 M, O and D learning episodes. E1 is the wrong output, E2 the false cycle and E3 the false refusal.**

| Stage (unit) | E1 | E2 | E3 | Reminder |
|---|---:|---:|---:|---:|
| Arm–task executions tagged as affected | 30 | 30 | 24 | 24 |
| Episodes whose feedback contradicted the guide (any task) | 26 | 51 | 4 | 36 |
| Edits targeting the defective paragraph (rated correct) | 5 (5) | 16 (10) | 2 (2) | 67 (66) |
| Of those edits, from episodes that observed a contradiction | 5 | 16 | 2 | 21 |
| Eligible clusters containing a correct repair | 3 | 4 | 1 | 21 |
| Checks received, of 29 | 2 | 2 | 0 | 22 |
| Publications | 1 (D) | 0 | 0 | 1 (D) |

Rows use different units and do not form a single funnel. Exposure counts episodes, on any task, whose execution feedback contradicted the guide’s entry; E2’s refusal also appeared outside its tagged tasks. Ratings are the final contribution-quality labels. Eligible clusters are those in the final pools with support of two (M, O) or one (D). The other three checks went to edits outside these four paragraphs.

The losses differ by defect. E1 contradictions appeared in 26 episodes, but only five of those agents edited the E1 paragraph; eleven edited the reminder instead. E3 was rarely encountered at all. E2 repairs were written and corroborated but rarely checked. The reminder, visible on reading, attracted most edits and most checks. Forty-five of its 66 correct edits came from agents that had not observed a contradiction, and the calibration comparison suggested a modest effect on plans: the clean guide passed 12/12 reminder-tagged cases and the flawed one 10/12. [Per-defect analysis](../experiments/independent_analysis/outputs/run2_funnel.txt)

### 6.2 A false refusal was rarely tested

One guide said the Ulm gate refused a parcel in state A. In the simulator, Ulm accepted A and produced C. On a task requiring a parcel in state C at Cassel, a Meeseeks agent reasoned that the other incoming route could not supply C and the Ulm self-loop could not produce it. The controller declined the first inability report. The agent reasoned through the same constraint again, made a second report and executed no link. Its contribution changed the unrelated reminder. The task identifier is `rep1-stream-g1-03-f13e30`; both decisions and the contribution remain in the episode record.

Eight stream tasks were tagged as affected by the false refusal, giving 24 arm–task executions. Only one tested the refused transition. It worked, the task was verified and that agent proposed no edit. Of the other 23, 22 ended through accepted inability and one reached its decision limit. Across all 144 episodes, four observed the refused transition succeed. Three came from three arms on the same E1-tagged task in the final group of replication 2. Two of those agents wrote accurate E3 corrections. D’s single-supporter correction was eligible for the last check of its replication but lost it to a reminder cluster with three supporters. Counting these as independent demonstrations would overstate the result. This loss occurred mainly at exposure: most agents never generated the evidence. Declining an agent’s first inability report did little to change this: across all routing phases, 5 of 110 such first reports on solvable tasks ended in a verified solution, and 2 of 60 in the M, O and D learning streams. It differs from the E2 case below, where the evidence was observed, written down and corroborated, yet never evaluated.

### 6.3 Agreement, selection and evaluation

**Agreement.** Requiring two supporters did not demonstrate that agreement filters harmful edits. Among M and O edits, 49 of 51 in corroborated clusters were rated correct, against 11 correct and 10 harmful among 32 singletons. The contrast reflects which defects attracted agreement. Forty-six corroborated edits concerned the reminder’s contradiction. Forty-four corrected it. The other two formed `O-c001`, which rewrote the correct gate paragraph to agree with the false reminder, one by modifying that paragraph and one by merging it with the reminder; both were rated harmful. Classified by target paragraph alone, 45 of the 46 address the reminder, because the modification does not target it. Reminder edits were also correct without corroboration (six of six singletons). Singleton harm came from E2 edits (four correct, five harmful) and from additions and other modifications (five harmful, eight otherwise useful, three uncertain). The comparator judged 18 of 147 comparisons equivalent. Ten pairs it judged different had the same operation, target and machine-parsed gate claims, suggesting fragmentation, although the parser cannot capture every difference in scope.

**Selection.** Support-first selection decided which eligible clusters were checked. In replication 1, two ordinary agents independently wrote the same correct three-state rule for the Mekk gate, an E2 repair. Their cluster, `O-c004`, reached two supporters in the third group. It lost that group’s check to another two-supporter cluster founded earlier in the stream, then lost to clusters with four and three supporters. At the last opportunity, on the same founding-order tie-break, it lost to `O-c001`, a two-supporter cluster rated harmful because it rewrote a correct gate paragraph to match the false reminder. `O-c004` was never checked. In replication 2, a correct E1 repair with three supporters (`M-c001`) became eligible in the fourth group and was checked only at the last opportunity. Each arm had six opportunities per replication. Seven of the 36 found no eligible candidate, and 22 of the 29 checks went to the reminder.

**Evaluation.** The checks were small. Ten of the 29 produced no discordant case and 13 produced one, so 23 could not reach the two-win threshold whatever the candidate’s merit. The rule’s simulation assumed four flaw-sensitive cases per check. In practice, cases were selected because their shortest route used a gate the edit named, not because the flaw affected them. The four checks of transition repairs contained two, two, one and zero cases tagged as affected by the targeted error, so live sensitivity was probably below the simulated 0.30. D’s correct E2 repair (`D-c006`) won one case and lost none at each of two checks, then retired, because each eight-case check was judged separately. Combining the two checks retrospectively would not show that the rule should have admitted it. It shows that the rule did not accumulate evidence across opportunities.

**Repeated checks of identical changes.** The 29 checks covered 16 distinct pairs of current and candidate guides. In replication 1, removing the reminder from the identical starting guide was checked six times. D’s check found three wins and one loss and published the removal after a confirmation with no discordant cases. O’s check found four losses and rejected it. M’s four checks were unresolved. In replication 2 the same removal was checked six times without resolution. With one plan per case and small samples drawn from a shared case pool, the same change could be published, rejected or left unresolved.

### 6.4 Correct proposals, uncertain value to a future model

Failure sometimes yielded a worthwhile lesson. Of 144 temporary-agent contributions, 76 followed unsuccessful closure, and 18 of those came from genuinely impossible tasks. Seven of ten correct E2 repairs followed unsuccessful episodes. Task difficulty and the opportunity to see a defect vary with success, so these counts do not estimate a causal advantage from failure.

Identical guides in the held-out evaluation disagreed on zero to four individual outcomes per 24 cases. The largest difference in aggregate score was three. One pair scored 12/24 apiece yet disagreed on four cases. A one-case gain can therefore occur with no textual change, and an unchanged total can conceal different decisions. Repeated-trial measures in agent evaluation address this distinction explicitly (Yao et al., 2025, M07).

**Deterministic counterfactual.** For each arm and replication, a planner given the hidden true transitions selected the correct repairs present in that arm’s final proposal pool and scored the resulting rules on the held-out bank. Table 7 separates information present in the pools from what the arms inherited and from observed model performance.

**Table 7. Correct information in the proposal pools against inherited guides and observed performance (scores of 24).**

| Rep. | Arm | Correct repairs in pool | Planner, start | Planner, oracle repairs | Inherited guide | Model score, inherited guide |
|---|---|---|---:|---:|---|---:|
| 1 | M | E2 | 12 | 15 | Starting text | 12 |
| 1 | O | E2 | 12 | 15 | Starting text | 12 |
| 1 | D | E1, E2 | 12 | 19 | Reminder removed, E1 corrected | 14 |
| 2 | M | E1, E2 | 11 | 20 | Starting text | 11 |
| 2 | O | E2, E3 | 11 | 18 | Starting text | 11 |
| 2 | D | E1, E2, E3 | 11 | 24 | Starting text | 10 |

The planner substituted abstract true rules for the agents’ wording, used hidden information to choose them and gave half credit when tied shortest routes differed. It agreed with the model on 20 to 23 of 24 outcomes in five checked document–replication combinations. No model executed these combinations of edits, and earlier publication could have changed later experience. The table shows information present in the pools, not the performance the arms would have achieved. [Planner outputs](../experiments/independent_analysis/outputs/run2_pool_ceiling.txt)

### 6.5 Persistent memory and grading from privileged information

P wrote new instructions 22 times in the first trajectory and five times in the second. Seventeen of its 48 episodes exposed a contradiction involving E1, E2 or E3. Its final instructions dropped the reminder but retained all three incorrect default transitions in both replications. P added procedures for recomputing routes from current observations and treating local results as authoritative. CoALA distinguishes factual knowledge from procedures (Sumers et al., 2024, B19). These records permit that distinction in an external document, though not in internal beliefs. Without an explicit cross-task stability guarantee, keeping a default alongside observed exceptions was a defensible strategy. The original post-hoc memory parser missed compact gate notation; a corrected parser and the final-text comparison support the narrower claim about preserved entries.

The contribution-quality scorer used a deterministic parser first, then the model judge for remaining cases. The judge saw the true gate table and affected text, without the contributor’s full interaction. After the run, nine ratings were rechecked because the parser mishandled negation and quoted claims, and six labels changed. A later qualitative review disputed six of 15 remaining harmful ratings involving advice to trust reported outcomes. Similar partial Kesh corrections were judged harmful by the model in `O-c007` and correct by the deterministic rule in `O-c009`. A conclusion warranted by an agent’s observations can still be an incomplete replacement for a permanent rule. Human experiments distinguish information available at decision time from knowledge supplied later (Fischhoff, 1975, M12). Here the scorer and the wording also differed, and the study did not manipulate access to privileged information.

## 7. Discussion and limitations

The routing design gave H1 a bound on one resource measure but made almost every relevant decision easy. In a post-hoc check on unchanged flawed guides, M and O completed 23/42 and 22/42 solvable tasks and each abandoned 19 prematurely. This broadened the difficulty range but lacked the same-identity control. Claims about restraint also depend on context. Run 1 recorded no abstentions in 80 successful-agent contributions. In clean routing, M, O and X chose no edit 42, 43 and 37 times out of 72. The prompts, guides and rules for who could contribute all changed between runs.

For H2, the records locate different losses at different stages. A false refusal removed its own test from most agents’ plans. Agents that observed an experience-dependent error often edited a more visible defect instead. An obvious contradiction drew support whether or not the writer had experienced it, and support-first selection gave it most checks. Eligible, corroborated corrections could wait without a check, and eight-case checks rarely separated candidates. Conversely, an accurate change could pass a check without a detectable held-out gain: D and S succeeded on the same two of four E1-tagged held-out tasks after D’s E1 publication. This small subset cannot establish that the edit had zero effect. The design cannot rank the causal importance of these stages, and the records do not show that a different scheduling policy would have improved the model’s performance.

The main limits are one hosted model, two synthetic task families, two learning trajectories per Run 2 arm, budget-limited sample sizes and little disagreement on the primary binary outcomes. Tasks and agents shared instructions, model and cases, so proposal counts, checks and memory writes are dependent. Errors in a routing table can be independently verified, but judgements about preserving useful advice are more contestable. One-shot scores depend on sampling variability and do not capture all the benefits of interactive recovery. The study did not estimate a general performance bound for persistent memory, collective instruction editing or shutdown-oriented agents.

Several questions remain open. Telling agents whether a gate is stable between tasks, then measuring exposure, retention and held-out transfer for each defect, would test the role of that missing guarantee. Comparing selection policies on the same proposals and evaluation budget would test whether scheduling matters beyond generating candidates. Repeated independent trajectories and same-document controls would separate variation in learning from variation in scoring. A stronger H1 test would need tasks where agents sometimes face a real conflict between prompt compliance and a quick exit. The two archived experiments conclude the present project.

## 8. Conclusion

Under a controlled lifecycle, a one-sentence instruction to seek termination produced no repeatable advantage in these tasks. The registered token measure excluded a 20% saving on easy clean-guide routing. The broader goal hypothesis, originally classified as insufficient evidence for further investment, is inconclusive under corrected intervals. Shared instruction editing produced genuine corrections, and Run 1 published several, but no learned guide outscored its flawed start on the final held-out evaluations. The archive follows individual corrections from the evidence that made them possible to the guide later agents received. In this implementation, the paths ended at exposure, at authorship, at selection or at a small, noisy check.

## Data, provenance and reproducibility

This repository is a reviewed snapshot of a separate private development repository. It contains the task banks, prompts, version histories, SQLite event stores, ledgers, exported tables, analysis code and historical reports. Original records are byte-identical to the development copies, and the provenance register lists the SHA-256 of every source file with every publication adaptation or omission. Commit identifiers cited in historical documents, including the input tree used for this analysis (`5d8c334`), refer to the private history and cannot be resolved by public readers. File contents can be checked by checksum; the timing of prespecified decisions rests on self-recorded approvals and ledger timestamps. Exact repetition of model outputs depends on access to the hosted model and its serving configuration. The author reports actual combined API charges of US$3.02 for the two runs. The ledgers separately give a combined usage estimate of $2.87 and a conservative budget charge of $4.07, which includes transport attempts with uncertain charges. These figures cover experimental API calls only. [Run 1 data](../experiments/meeseeks_run1/live/) · [Run 2 data](../experiments/meeseeks_run2/live/) · [Post-hoc analysis](../experiments/independent_analysis/README.md) · [Reproduction guide](../docs/reproduce.md) · [Provenance register](../archive/records/provenance.tsv)

## Authorship and AI assistance

This research was conceived and directed by Jai Goldberg, with extensive use of AI throughout its design, implementation, experimentation, analysis and writing. The author originated the concept and research objectives, directed the investigation, made the key architectural and experimental decisions, challenged AI-generated recommendations and conclusions, approved scope, methodology, budget and experimental progression, commissioned analyses and reviews, decided when to conclude experimentation and determined the publication direction. AI tools were used for research design, software implementation, operation of the experiments, literature investigation, statistical analysis, review and writing. The experimental model, GPT-6 Luna, is described in Section 3.1 and is distinct from these research tools. The post-hoc cross-run analysis was a separately conducted AI analysis, and the publication reviews were AI-generated reviews adopting specialist perspectives, not assessments by external human experts. The author takes responsibility for the published work. The research has not undergone external academic peer review.

## References

**B01.** Zhao, A., Huang, D., Xu, Q., Lin, M., Liu, Y.-J. and Huang, G. (2024). [ExpeL: LLM Agents Are Experiential Learners](https://arxiv.org/abs/2308.10144). *Proceedings of the AAAI Conference on Artificial Intelligence*.

**B02.** Zhang, Q., Hu, C., Upasani, S., Ma, B., Hong, F., Kamanuru, V., et al. (2026). [Agentic Context Engineering: Evolving Contexts for Self-Improving Language Models](https://arxiv.org/abs/2510.04618). *International Conference on Learning Representations*.

**B03.** Shinn, N., Cassano, F., Gopinath, A., Narasimhan, K. and Yao, S. (2023). [Reflexion: Language Agents with Verbal Reinforcement Learning](https://proceedings.neurips.cc/paper_files/paper/2023/hash/1b44b878bb782e6954cd888628510e90-Abstract-Conference.html). *Advances in Neural Information Processing Systems*.

**B04.** Ouyang, S., Yan, J., Hsu, I.-H., Chen, Y., Jiang, K., Wang, Z., et al. (2026). [ReasoningBank: Scaling Agent Self-Evolving with Reasoning Memory](https://arxiv.org/abs/2509.25140). *International Conference on Learning Representations*.

**B05.** Khalid, S. and Arora, A. (2026). [From Observed Reasoning to Stable Skills: A Memory Substrate for Skill Graduation](https://openreview.net/pdf?id=yCsHQnvvWY). *First Workshop on Agent Skills*.

**B07.** He, K., Zhang, M., Yan, S., Wu, P. and Chen, Z. Z. (2025). [IDEA: Enhancing the Rule Learning Ability of Large Language Model Agent through Induction, Deduction, and Abduction](https://aclanthology.org/2025.findings-acl.698/). *Findings of the Association for Computational Linguistics: ACL 2025*, 13563–13597.

**B08.** Fudenberg, D. and Levine, D. K. (1993). [Self-Confirming Equilibrium](https://economics.mit.edu/sites/default/files/inline-files/sce.pdf). *Econometrica*, **61**(3), 523–545.

**B09.** Denrell, J. and March, J. G. (2001). [Adaptation as Information Restriction: The Hot Stove Effect](https://doi.org/10.1287/orsc.12.5.523.10092). *Organization Science*, **12**(5), 523–538.

**B10.** Fu, Y., Qiu, R., Wang, X., Sansom, J., Prabhu, S. A., Tang, H., et al. (2026). [Beyond Blind Following: Evaluating Robustness of LLM Agents under Imperfect Guidance](https://aclanthology.org/2026.eacl-long.310/). *Conference of the European Chapter of the Association for Computational Linguistics*, 6591–6618.

**B11.** Jhaveri, A. R., GX-Chen, A., Sucholutsky, I. and Choi, E. (2026). [Failing to Falsify: Evaluating and Mitigating Confirmation Bias in Language Models](https://arxiv.org/abs/2604.02485). *Conference on Neural Information Processing Systems*.

**B13.** Xiong, Z., Lin, Y., Xie, W., He, P., Liu, Z., Tang, J., et al. (2026). [How Memory Management Impacts LLM Agents: An Empirical Study of Experience-Following Behavior](https://aclanthology.org/2026.acl-long.27/). *Annual Meeting of the Association for Computational Linguistics*, 623–645.

**B15.** Li, Y., Naito, A. and Shirado, H. (2026). [Systematic Failures in Collective Reasoning under Distributed Information in Multi-Agent LLMs](https://proceedings.mlr.press/v306/li26ej.html). *International Conference on Machine Learning*, 69250–69268.

**B16.** Kim, E. M., Garg, A., Peng, K. and Garg, N. (2025). [Correlated Errors in Large Language Models](https://proceedings.mlr.press/v267/kim25e.html). *International Conference on Machine Learning*, 30038–30066.

**B17.** Agrawal, L. A., Tan, S., Soylu, D., Ziems, N., Khare, R., Opsahl-Ong, K., et al. (2026). [GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning](https://proceedings.iclr.cc/paper_files/paper/2026/hash/0e9e708b6f48e14fd0ac29e167413f76-Abstract-Conference.html). *International Conference on Learning Representations*.

**B19.** Sumers, T. R., Yao, S., Narasimhan, K. and Griffiths, T. L. (2024). [Cognitive Architectures for Language Agents](https://arxiv.org/abs/2309.02427). *Transactions on Machine Learning Research*.

**M01.** Goldstein, S. and Robinson, P. (2025). [Shutdown-seeking AI](https://link.springer.com/article/10.1007/s11098-024-02099-6). *Philosophical Studies*, **182**, 1567–1579.

**M02.** Hadfield-Menell, D., Dragan, A., Abbeel, P. and Russell, S. (2017). [The Off-Switch Game](https://www.ijcai.org/proceedings/2017/32). *International Joint Conference on Artificial Intelligence*, 220–227.

**M03.** Schlatter, J., Weinstein-Raun, B. and Ladish, J. (2026). [Incomplete Tasks Induce Shutdown Resistance in Some Frontier LLMs](https://arxiv.org/abs/2509.14260). *Transactions on Machine Learning Research*.

**M04.** Zhong, Z., Raghunathan, A. and Carlini, N. (2026). [ImpossibleBench: Measuring LLMs’ Propensity of Exploiting Test Cases](https://proceedings.iclr.cc/paper_files/paper/2026/hash/ca688eb14e29701a11bdba6633186328-Abstract-Conference.html). *International Conference on Learning Representations*.

**M05.** Cawley, G. C. and Talbot, N. L. C. (2010). [On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation](https://www.jmlr.org/papers/v11/cawley10a.html). *Journal of Machine Learning Research*, **11**, 2079–2107.

**M07.** Yao, S., Shinn, N., Razavi, P. and Narasimhan, K. (2025). [τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains](https://proceedings.iclr.cc/paper_files/paper/2025/hash/1b126cc38b8638e07bef37e7b2bb72bf-Abstract-Conference.html). *International Conference on Learning Representations*.

**M08.** Ye, Q., Li, Y., Pruksachatkun, Y., Zhang, J. and Wu, C.-S. (2026). [On the Fragility of Self-Improving Agents: Variance, Task Order, and Underspecification](https://arxiv.org/abs/2608.18066). *arXiv preprint*.

**M10.** Newcombe, R. G. (1998). [Improved confidence intervals for the difference between binomial proportions based on paired data](https://pubmed.ncbi.nlm.nih.gov/9839354/). *Statistics in Medicine*, **17**(22), 2635–2650.

**M11.** Holm, S. (1979). [A Simple Sequentially Rejective Multiple Test Procedure](https://www.jstor.org/stable/4615733). *Scandinavian Journal of Statistics*, **6**(2), 65–70.

**M12.** Fischhoff, B. (1975). [Hindsight ≠ foresight: The effect of outcome knowledge on judgment under uncertainty](https://web.mit.edu/curhan/www/docs/Articles/15341_Readings/Behavioral_Decision_Theory/Fischhoff_1975_Hindsight_is_not_equal_to_foresight.pdf). *Journal of Experimental Psychology: Human Perception and Performance*, **1**(3), 288–299.

**M16.** Nakayashiki, K. (2026). [Lessons from Luck: Do LLM-Written Lessons Carry Chance into an Agent’s Next Decision?](https://arxiv.org/abs/2610.33029) *arXiv preprint*.

**M17.** Zheng, M., Pei, J., Logeswaran, L., Lee, M. and Jurgens, D. (2024). [When “A Helpful Assistant” Is Not Really Helpful: Personas in System Prompts Do Not Improve Performances of Large Language Models](https://aclanthology.org/2024.findings-emnlp.888/). *Findings of the Association for Computational Linguistics: EMNLP 2024*.

**M18.** Wang, J., Zhao, Y., Ding, P., Kuang, J., Shen, Y., Tang, Z., et al. (2026). [Meeseeks: A Feedback-Driven, Iterative Self-Correction Benchmark evaluating LLMs’ Instruction Following Capability](https://aclanthology.org/2026.findings-acl.725/). *Findings of the Association for Computational Linguistics: ACL 2026*.
