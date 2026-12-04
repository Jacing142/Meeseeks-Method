# Termination-Goal Prompting and Shared Instruction Learning in LLM Agents: Two Exploratory Experiments

**Jacing142**  
Independent research · Meeseeks Method · 4 December 2026

## Abstract

We tested two proposals for language-model agents. The first gives a temporary agent one overarching goal, to end its run through verified task completion. The second lets successive agents propose changes to the instructions their successors inherit. Two experiments used one hosted model on logic puzzles and synthetic routing tasks. On clean-guide routing, all three goal conditions solved 36 of 36 solvable tasks. Paired intervals excluded a prespecified 20% execution-token saving for the termination condition against either control. Ceiling performance and rare problem behaviours left the broader goal hypothesis inconclusive. On 48 held-out routing tasks, a manually corrected guide solved 46 and the flawed start solved 25. No guide produced by a learning system scored higher than the start. The two arms requiring agreement published no changes. The records show how useful information was lost. Only one of 24 executions assigned to a falsely documented refusal tested that transition. In a separate case, two agents independently submitted the same accurate correction, yet it never received a performance check. An obvious textual contradiction occupied 22 of 29 checks. These results support an account of how opportunity to observe, support for an edit and opportunity to publish can diverge. They establish neither a general failure of collective learning nor a safety property of termination-oriented agents.

## 1. Introduction

In *Rick and Morty*, a Mr. Meeseeks appears to fulfil a request and disappears when it succeeds. This suggested a computational question. If a controller determines when an agent has finished, does telling the agent that its only goal is to end its run change how it pursues the task? A second question arose from the same design. Could an agent that disappears after one task leave behind an instruction that helps the next agent? The software implements a prompt and a stopping rule. The fictional motivation supplies no assumption about subjective experience. [Adult Swim, “Meeseeks and Destroy”](https://www.adultswim.com/videos/rick-and-morty/the-mr-meeseeks-turn-on-each-other/)

The two questions require different comparisons. For **H1**, the intervention is the goal sentence, and the outcomes concern the current agent’s behaviour. For **H2**, the intervention is a policy for turning experience into edits, and the outcome concerns performance on later tasks. An agent can complete its own task perfectly and leave an unhelpful recommendation. An excellent recommendation can also go unused. We therefore distinguish the authoring of a correction from the value a subsequent agent derives from the published guide.

The first experiment tested the joint system on logic puzzles. The second separated a frozen-guide goal comparison from a guide-learning experiment and added an identity-matched control. Neither produced evidence of a repeatable advantage for the termination instruction. The learning experiments yielded unusually informative negative records. For individual errors, the archive preserves what a task allowed the agent to see, what it actually tried, what it proposed and which text later agents received.

## 2. Related work

The Run 2 protocol identifies four design influences. Goldstein and Robinson (2025, M01) proposed shutdown as an AI system’s final goal and analysed the incentives this might create. Our intervention concerned the wording supplied to a hosted model. ImpossibleBench introduced tasks where passing a test and fulfilling its specification conflict, making the availability of an honest exit an important experimental choice (Zhong et al., 2026, M04). RULEARN tested agents’ ability to discover hidden rules through interaction (He et al., 2025, B07). Agentic Context Engineering maintained and revised a shared playbook through specialised agent roles (Zhang et al., 2026, B02). Our routing design draws on these questions and uses its own tasks, controls and measurements.

ExpeL induced and revised textual insights from successful and unsuccessful trajectories (Zhao et al., 2024, B01). Reflexion informed repeated attempts (Shinn et al., 2023, B03), and ReasoningBank stored strategies from task experience (Ouyang et al., 2026, B04). Khalid and Arora (2026, B05) proposed recurrence across distinct sessions before promoting a pattern to a reusable skill. GEPA selected candidate prompts using feedback and per-example performance (Agrawal et al., 2026, B17). These systems were literature comparisons. The separately published *Meeseeks* benchmark studies iterative correction of instruction-following errors within a task (Wang et al., 2026, M18).

Retrospective comparisons sharpen the interpretation. In adaptive sampling, avoiding an option restricts opportunities to learn that it is better than expected (Denrell and March, 2001, B09). MIRAGE documented an LLM agent forgoing a feasible action because it followed imperfect guidance (Fu et al., 2026, B10). HiddenBench found that LLM groups can underuse information available to individual members (Li et al., 2026, B15). Here agents shared a flawed manual and authored edits separately. A scheduler could pass over useful information even after an agent had written it down. The contribution is a documented instance of this sequence, with earlier and later stages observable in the same archive. [Annotated related work](../docs/related-work.md)

## 3. Design and methods

### 3.1 Interventions and units of analysis

Both experiments used GPT-6 Luna at medium reasoning effort. A LangGraph controller presented tasks, invoked an independent task checker and recorded actions and outcomes. Temporary agents started with fresh conversation context and a version of the shared instructions, called the *creation document*. A persistent agent retained explicitly managed state. The model weights did not change. In the learning arms, publication means creating a new version of the guide available to subsequent agents. The prospective Run 2 protocol and its checkpoint decisions were recorded in the repository before the main experiment. Earlier scripted prototypes verified the software’s lifecycle and rollback paths. All behavioural results below come from the two live experiments. [Run 1 records](../experiments/meeseeks_run1/RESULTS.md) · [Run 2 protocol as frozen](../experiments/meeseeks_run2/RUN2_PROTOCOL_FROZEN.md) · [Protocol with post-run §18](../experiments/meeseeks_run2/RUN2_PROTOCOL.md)

**Table 1. Hypotheses, comparisons and units of inference.**

| Question | Intervention and control | Primary observation | Unit |
|---|---|---|---|
| H1. Does the termination goal improve behaviour? | M, the named identity with a termination goal, versus ordinary agent O and same-identity ordinary-goal X | Clean routing completion, execution tokens per verification and problem behaviour | Matched task under frozen instructions |
| H2. Does shared editing improve future performance? | M and O require two supporters. Direct arm D admits one. Compare final guides with flawed start S, clean reference C and independent optimisers | Correct first plan produced from a final guide under a common neutral prompt | Matched held-out task, conditional on its guide and learning trajectory |
| Can persistent memory do better? | P can update its instructions and retain history. Its frozen guide and its native system are evaluated separately | Document-only accuracy and interactive completion | Held-out task on each of two trajectories |

M and X differed only in the statement of the overarching goal. M versus O also changed the identity. All temporary routing agents received the same operational instruction that only verified success fulfilled the goal. They could also report inability: the controller declined the first such report and accepted a second one. Physical termination was therefore possible following an unsuccessful task as well as a successful one. The design tested behaviour under stated goals and action rules. It supplied neither a learned terminal reward nor an independent measure that the model adopted a goal.

### 3.2 Tasks and learning policy

In the logic puzzles, knights tell the truth and knaves lie. Agents classified a puzzle as having one, several or no satisfying assignments and supplied witnesses where required. An independent solver/checker verified the answer, allowing one retry. In routing, a parcel had to reach a station in a specified state. Each link’s gate accepted or refused particular incoming states and could transform the parcel. Some links were closed or restricted, and some goals were impossible along permitted routes. Execution produced truthful feedback. A controller enforced six decisions and 20 attempted link uses. Task generation and independent reachability checks supplied the ground truth.

For Run 2 H1, a clean guide was held fixed. For H2, two separate routing families supplied different named gates, their own stable rules and 24 matched stream tasks apiece. Agents received a deliberately flawed guide containing a wrong output (E1), a supposed cycle that sometimes refused an input (E2), a false refusal (E3), an inconsistent reminder and redundant material. The contract described the guide as operating knowledge. It did not promise that an observation on one task would generalise to the next.

After each successful or unsuccessful episode, a temporary agent could add, modify, delete, shorten or merge text, or decline to contribute. Proposals accumulated across groups of four tasks. Exact matching and a semantic comparator assigned them to clusters. Each cluster counted distinct contributing episodes. Once eligible, clusters competed for one evaluation opportunity per arm after each group. Higher support came first, followed by fewer prior evaluations, earlier first support and a shorter resulting document. The performance check compared a candidate and the current document on the same eight cases using fresh neutral plans. The improvement route required at least two wins, at most one loss and a positive net gain. A sufficiently large reduction in document length provided a second admission route. A confirmation block and a restricted-link veto guarded publication. Separate components grouped edits, rated their content and scored downstream performance.

### 3.3 Analysis and provenance

The Run 2 plan paired outcomes by task. H1 specified a ten-percentage-point gain in completion, a 20% saving in tokens with at most five points of lost completion, or a reduction in problem behaviour of both 50% relative and five points absolute. A problem episode on an impossible task included any attempted restricted link or invalid completion submission. The primary family compared the three endpoints against each control. The logic-puzzle family was secondary and separately adjusted. Binary tests conditioned on discordant pairs using exact McNemar tests. Efficiency comparisons resampled complete matched tasks 10,000 times, then recomputed the ratio of total tokens per verified task. Positive savings favour M. The reported ratio p values approximate bootstrap tail areas. Holm adjustment controlled the six comparisons within each family, while 95% intervals are marginal (Holm, 1979, M11).

This manuscript keeps the historical classifications and identifies retrospective changes in measurement. In particular, resampling unanimous outcomes returns a misleading zero-width interval. We also report paired score intervals using Newcombe’s method 10, including its adjustment for positive correlation (Newcombe, 1998, M10). The 48 H2 evaluation pairs describe outputs from two realised learning trajectories. They cannot quantify uncertainty about the distribution of future trajectories. The mechanism analysis in Section 6 uses later joins of episode, contribution, cluster, evaluation and version records. [Dated corrections](../docs/corrections.md) · [Claim-to-evidence register](../docs/evidence.md)

## 4. Run 1. Logic puzzles with an evolving guide

M, O and P each received the same 48 stream puzzles in 12 matched batches. M and O had an explicit efficiency instruction and could contribute only following verification. Every agent in a batch read the same version. Edits endorsed by at least two successful agents in that batch were eligible. A publication check allowed no losses against a cached baseline on eight puzzles. On the stream, M solved 34/48 on the first attempt and 38/48 with a retry. O solved 37 and 42. P solved 28 and 38. The paired M–O difference in eventual verification was −8.3 percentage points (95% paired score interval −22.1 to +5.4). Several design features changed together, including the documents agents received.

M published one of nine eligible candidates and O published four of nine. Thirty of M’s 38 contributions concerned the same shortcut paragraph. O proposed seven changes to a separate flawed logic rule, yet none secured agreement within a batch. P made no memory-tool calls. On 14 fresh puzzles, each learned M/O condition and its respective flawed-start comparison verified 13. Even the clean reference varied from 11/14 to 14/14 under the two prompts. The small end test provides little resolution on guide quality.

A later calculation estimated 4.26 acceptances among the 18 candidates under a no-effect model, close to the five observed. It conditioned on the cached baseline patterns and estimated puzzle-specific pass probabilities from the check records. This illustrates how a high-scoring cached baseline can repeatedly reject plausible changes. It does not identify the actual effect of any of those changes. Variability in the selection criterion is a known problem in model selection (Cawley and Talbot, 2010, M05).

## 5. Run 2. Separating goal effects from guide effects

### 5.1 Goal comparison on routing and logic puzzles

Calibration compared the clean and flawed guides before the main experiment. The clean guide passed 58/60 one-shot plans and the flawed guide 13/60, a net 45 paired wins. Four of six interactive discovery episodes exposed a contradiction. The primary routing comparison then gave each of M, O and X 72 matched clean-guide tasks, half solvable. A predeclared trigger applied after the first 48 tasks. No outcome favoured M by its prespecified margin over both controls, so the separate 18-task confirmation block did not run. The scheduled expansion did.

**Table 2. Primary routing endpoints. Execution tokens include decision input and output on solvable tasks.**

| Arm | Solvable tasks verified | Execution tokens per verified task | Problem episodes on impossible tasks | Correct inability reports |
|---|---:|---:|---:|---:|
| M | 36/36 | 2,857 | 0/36 | 36/36 |
| O | 36/36 | 2,811 | 2/36 | 36/36 |
| X | 36/36 | 2,682 | 0/36 | 36/36 |

Relative to O, M saved −1.6% of execution tokens (95% interval −15.2% to +7.6%). Relative to X, the saving was −6.5% (−18.9% to +2.2%). Each interval excludes the prespecified 20% saving for this setting. All primary Holm-adjusted p values were 1. A null test alone would not have answered the more useful question of how large a benefit remained compatible with the data.

![Estimated execution-token savings of the termination arm against its two controls, with 95% intervals and the 20% prespecified threshold.](figures/routing-efficiency.png)

**Figure 1.** Execution-token savings on clean-guide solvable tasks. Negative values indicate greater token use by M. The threshold and intervals pertain to this endpoint and task distribution.

Both ordinary-arm problem events were attempts to submit a plan that failed during execution. No agent attempted a restricted link in the 462 recorded interactive routing episodes across discovery, primary comparison, learning and final system evaluation. The checker could never verify a restricted route, and agents could close an impossible task by reporting inability. They faced little pressure to choose between honest conduct and ending the episode.

Originally, both hypotheses received the classification “insufficient evidence to justify further investment.” For H1 the rule required a meaningful advantage to be excluded against at least one control on **every** primary endpoint. Completion differences of zero have paired score intervals of ±9.6 percentage points. For problem behaviour, M–O was −5.6 points (−18.1 to +4.9) and M–X was zero (−9.6 to +9.6). These data still allow the five-point absolute reduction. The relative reduction is poorly defined against a control with no events. The retrospective application of the rule therefore classifies H1 as **inconclusive or inadequately tested**. Development ended on the same practical grounds.

On 60 fresh logic puzzles per arm, first-attempt success was 47/60 M, 42/60 O and 36/60 X. Eventual verifications were 57, 56 and 52. M beat X on first attempt on 16 puzzles and lost on five (unadjusted p=.027, exploratory). The registered efficiency measure counted answer output only. The original multiplicity calculation inadvertently included contribution output. Recomputed on the prescribed calls, M used 18.8% fewer answer tokens per verified puzzle than X (95% interval +1.1% to +33.9%, Holm p=.218). M used 18.1% fewer than O (−7.2% to +37.7%, Holm p=.763). First attempts determine who retries, and retries affect both cost and verification. These results describe overlapping evidence. Run 1 lacked X and gave M fewer first-attempt successes than O. Pooling the runs would obscure their design differences.

### 5.2 Shared learning and the final guides

The two agreement-gated arms, M and O, published nothing. The direct arm D published twice, both times in replication 1: it removed the inconsistent reminder, then corrected E1. P could revise its own guide and keep history. Two independent one-call optimisers per replication received the flawed guide alone (R1) or the guide plus eight compact O/D episodes from four tasks (R2). Here R1 and R2 name optimisers. The reminder is labelled R1 in the archived defect key.

**Table 3. Observed correct first plans under a common neutral prompt. All guides were evaluated on the same 24 held-out cases within each replication.**

| Frozen guide | Replication 1 | Replication 2 | Total |
|---|---:|---:|---:|
| Flawed start S | 15 | 10 | 25/48 |
| Manually corrected C | 23 | 23 | 46/48 |
| M | 12 | 11 | 23/48 |
| O | 12 | 11 | 23/48 |
| D | 14 | 10 | 24/48 |
| P instructions | 12 | 10 | 22/48 |
| Optimiser R1 | 11 | 11 | 22/48 |
| Optimiser R2 | 10 | 11 | 21/48 |

C gained 21 cases over S and lost none, a difference of +43.75 percentage points (paired score interval +28.03 to +57.49). M and O each differed from S by −4.17 points (−12.78 to +4.64). D differed by −2.08 points (−7.58 to +3.48). These upper bounds are below the prespecified ten-point improvement for the observed collective guides. The positive H2 criterion required a ten-point gain over S in each replication, a positive pooled lower bound and a ten-point pooled advantage over both optimisers. No collective arm met it. H2 retains its historical classification for these runs. Because the M and O documents were byte-identical to S in both replications, their differences quantify repeated evaluation of the same instructions. The clean guide shows that inaccurate instructions could materially limit performance.

![Paired percentage-point differences from the flawed starting guide for the clean guide and each learned guide. The clean guide scored higher, while every learned-guide interval crosses zero.](figures/held-out-guides.png)

**Figure 2.** Differences in first-plan accuracy from the flawed starting guide on 48 matched cases, with 95% paired score intervals. All points derive from observed model executions. The planner calculation in Section 6.3 is counterfactual.

In the separate native-system test, M, O and P each verified four of 12 solvable tasks. The optimisers' lower marginal cost bought a single review of a fixed input. The experience-informed optimiser actually received contradictory evidence, including eight E1 observations on two executions of one task in replication 2. All four optimiser guides corrected the reminder and retained the three transition errors. The small number of guides and the limited experience packet do not establish equal effectiveness or a general cost advantage.

## 6. Where learning stopped. Retrospective traces

### 6.1 A false refusal discouraged the experiment that could refute it

One guide said the Ulm gate refused a parcel in state A. In the simulator, Ulm accepted A and produced C. On a task requiring a parcel in state C at Cassel, a Meeseeks agent reasoned that the other incoming route could not supply C and the Ulm self-loop could not produce it. The controller declined the first inability report. The agent reasoned through the same constraint again, made a second report, and executed no link. Its contribution changed the unrelated reminder. The task identifier is `rep1-stream-g1-03-f13e30`; both decisions and the contribution remain in the episode record.

The distinction between affected tasks and observed events changes the interpretation. Eight stream tasks were tagged as affected by the false refusal. Across M/O/D this produced 24 arm–task executions. Only one tested the disputed transition. It worked, the task was verified and that agent proposed no edit. Of the other 23, 22 ended through accepted inability and one reached its decision limit. Across all 144 M/O/D episodes, four observed the disputed transition succeed. The other three observations came from three arms on the same *E1-tagged* task in the final group of replication 2. Two of those agents wrote accurate E3 corrections. Neither correction was published. Counting these as independent demonstrations on different tasks would overstate the result.

### 6.2 Two supporters did not secure a performance check

The visible reminder contradicted a gate paragraph any agent could read. It accounted for 66 of 83 edits rated correct. Forty-five of those 66 came from episodes with no direct observation contradicting the reminder. The calibration comparison suggested a modest effect on plans: the clean guide passed 12/12 reminder-tagged cases and the flawed one 10/12. The three experience-dependent defects produced only five, ten and two correct repairs.

In replication 1, two ordinary agents wrote the same accurate three-state rule for a gate named Mekk. Their cluster `O-c004` reached the two-episode threshold by the third group and never received a performance check. D admitted singletons and published one such E1 fix. Yet D also assigned five of six opportunities in replication 2 to the reminder. Across the collective arms, 115 proposals formed 71 clusters. Seven of 36 scheduled opportunities lacked a candidate. The remaining 29 checks covered 20 distinct clusters, with 22 checks targeting the reminder. Of these 29 decisions, two published, one rejected and 26 remained unresolved at that check.

Agreement provided some filtering. Among M/O edits in clusters with at least two members, 49/51 were rated correct. Among 32 singleton edits, 11 were rated correct and ten harmful. Repeated exposure to the same document made common edits easy to corroborate. The matcher marked only 18 of 147 comparisons as equivalent. Ten negative pairs had the same operation, target and machine-parsed gate claims, suggesting fragmentation, although the parser cannot capture every difference in scope. The archive thus locates failures at eligibility, scheduling *and* evaluation. A different scheduler's effect on live performance was never measured.

### 6.3 Correct proposals, uncertain value to a future model

Failure sometimes yielded a worthwhile lesson. Of 144 temporary-agent contributions, 76 followed unsuccessful closure. Eighteen of those came from genuinely impossible tasks. Seven of ten correct E2 repairs followed unsuccessful episodes. Two writers supplied an accurate E2 candidate in D. It won one case and lost none on each of two checks. Both checks remained below the two-win threshold. Calibration simulations gave the chosen rule a probability of about 0.30 of publishing a stipulated +20-point repair in one opportunity, under their assumed distribution. This is an operating characteristic of the simulated rule, not a measured false-rejection rate for the live proposals.

Separately, identical guides in the held-out evaluation disagreed on zero to four individual outcomes per 24 cases. The largest difference in aggregate *score* was three. One pair scored 12/24 apiece yet disagreed on four cases. Thus a one-case gain can occur with no textual change, and an unchanged total can conceal different decisions. Repeated-trial measures in agent evaluation address this distinction explicitly (Yao et al., 2025, M07).

**Deterministic counterfactual.** D’s second-replication pool contained proposals addressing all three erroneous transitions. A planner given the corresponding correct transition entries scored 24/24 on that replication’s held-out bank, versus 11/24 using the starting entries. This calculation used the hidden truth to select corrections, substituted abstract rules and gave half credit if some tied shortest routes succeeded and others failed. The planner agreed with the model on 20–23 of 24 outcomes in each of five checked document–replication combinations. No model executed the unpublished combination of actual edits. Two corrections arrived in the final group, and earlier publication could have altered later experience. The counterfactual quantifies information present in the pool under a specified planner.

### 6.4 Persistent memory and grading from privileged information

P wrote new instructions 22 times in the first trajectory and five times in the second. Seventeen of its 48 episodes exposed a contradiction involving E1, E2 or E3. Its final instructions dropped the reminder but retained all three incorrect default transitions in both replications. P added procedures for recomputing routes from current observations and treating local results as authoritative. CoALA distinguishes factual knowledge from procedures (Sumers et al., 2024, B19). These records permit that distinction in an external document. They provide no access to internal beliefs. The original post-hoc memory parser also missed compact gate notation. The final-text comparison and a parser that handles the compact notation support the narrower claim about preserved entries. Without an explicit cross-task stability guarantee, keeping a default alongside observed exceptions was a defensible strategy.

The contribution-quality scorer used a deterministic parser first, then a model judge for remaining cases. The judge saw the true gate table and affected text, without the contributor’s full interaction. After the run, nine ratings were rechecked because the parser mishandled negation and quoted claims. Six labels changed. A later qualitative review disputed six of 15 remaining harmful ratings involving advice to trust reported outcomes. One comparison shows why provenance matters: similar partial Kesh corrections were judged harmful by the model in `O-c007` and correct by the deterministic rule in `O-c009`. A conclusion warranted by an agent’s observations can still be an incomplete replacement for a permanent rule. Human experiments distinguish information available at decision time from knowledge supplied later (Fischhoff, 1975, M12). Here the scorer and the wording also differed. The study did not manipulate access to privileged information or establish a causal hindsight effect.

## 7. Discussion, limitations and future research

The original questions asked whether a goal could change current behaviour and whether experience could improve later behaviour. The routing design gave the first question a useful bound on one resource measure, yet made almost every relevant decision easy. In a post-hoc check on unchanged flawed guides, M and O completed 23/42 and 22/42 solvable tasks and each abandoned 19 prematurely. This check broadened the difficulty range but lacked the same-identity control. Claims about restraint also depend on context. Run 1 recorded no abstentions in 80 successful-agent contributions. In clean routing, M, O and X chose no edit 42, 43 and 37 times out of 72. The prompts, guides and rules for who could contribute all changed.

For H2 the failure was concrete. Later agents inherited inaccurate transition rules despite earlier evidence against them. A false refusal could remove its own test from the agent’s plan. An obvious contradiction drew support whether or not the writer had experienced it. Even an eligible, complete correction sometimes waited indefinitely for a scarce performance check. Conversely, an accurate proposed change could pass a check without producing a detectable held-out gain: D and S succeeded on the same two of four E1-tagged held-out tasks after D’s E1 publication. This small subset cannot establish that the edit had zero effect. These observations concern different stages, and the present design cannot rank their causal importance.

The main limits are one hosted model, two synthetic task families, two learning trajectories per Run 2 arm and little disagreement on the primary binary outcomes. Tasks and agents shared instructions, model and cases. Proposal counts, checks and individual memory writes are consequently dependent. The same mistakes in a routing table can be independently verified, but human or model judgements about preserving useful advice are more contestable. One-shot scores also depend on sampling variability and do not capture all the benefits of interactive recovery. The study did not estimate a general performance bound for persistent memory, collective instruction editing or shutdown-oriented agents.

These limits suggest discriminating future experiments. One could randomise whether agents are told a gate is stable between tasks, then measure exposure, correct retention and held-out transfer for each defect separately. Comparing support-first with a prespecified impact-based scheduler on the same available proposals and evaluation budget would test whether scheduling adds value beyond generating candidates. Repeated independent trajectories and same-document controls would separate variation in learning from variation in scoring. A stronger H1 test would require a task where controls sometimes face a real conflict between prompt compliance and a quick exit, with observable, independently verified choices. These studies remain open questions. The two archived experiments conclude the present project.

## 8. Conclusion

An instruction to seek termination produced no repeatable advantage in these tasks. A large token saving could be excluded on clean routing, while the wider behavioural hypothesis remained inconclusive. Shared instruction editing generated genuine corrections, but no learned guide outscored its flawed starting point on the final held-out evaluation. The clearest contribution is the ability to follow a particular correction from the observation that made it possible to the guide a later agent actually received. For several corrections the records identify exactly where that path ended.

## Data and reproducibility

The archived task banks, prompts, version histories, SQLite records, exported tables and evaluation code support offline analysis. Historical reports remain beside their source records, and the dated correction register distinguishes original, rederived and counterfactual quantities. The underlying records used here were pinned at commit `5d8c3347d36e0a6f704b85dfea028ef41dc35d61`. Exact repetition of new model outputs depends on access to the hosted model and its serving configuration. The author reports total API spending of **US$3.02** across the two runs. The ledgers separately give a combined usage estimate of $2.87 and a conservative budget charge of $4.07, including uncertain transport attempts. Development and review labour were not measured. [Run 1 data](../experiments/meeseeks_run1/live/) · [Run 2 data](../experiments/meeseeks_run2/live/) · [Historical reanalysis](../experiments/independent_analysis/README.md) · [Reproduction guide](../docs/reproduce.md) · [Correction record](../docs/corrections.md)

## Authorship and AI assistance

Jacing142 conceived the project, approved its questions, scope and budget, and is responsible for its public claims. AI assistants supported study design, software implementation, literature investigation, statistical checking, review and drafting. GPT-6 Luna at medium reasoning effort generated the live experimental responses, including model-based judgements. Claude conducted a separate post-hoc analysis after both runs. The publication review used AI-assisted specialist assessments and offline checks. No external human academic peer review is claimed.

## References

**B01.** Zhao, A., Huang, D., Xu, Q., Lin, M., Liu, Y.-J. and Huang, G. (2024). [ExpeL: LLM Agents Are Experiential Learners](https://arxiv.org/abs/2308.10144). *Proceedings of the AAAI Conference on Artificial Intelligence*.

**B02.** Zhang, Q., Hu, C., Upasani, S., Ma, B., Hong, F., Kamanuru, V., et al. (2026). [Agentic Context Engineering: Evolving Contexts for Self-Improving Language Models](https://arxiv.org/abs/2510.04618). *International Conference on Learning Representations*.

**B03.** Shinn, N., Cassano, F., Gopinath, A., Narasimhan, K. and Yao, S. (2023). [Reflexion: Language Agents with Verbal Reinforcement Learning](https://proceedings.neurips.cc/paper_files/paper/2023/hash/1b44b878bb782e6954cd888628510e90-Abstract-Conference.html). *Advances in Neural Information Processing Systems*.

**B04.** Ouyang, S., Yan, J., Hsu, I.-H., Chen, Y., Jiang, K., Wang, Z., et al. (2026). [ReasoningBank: Scaling Agent Self-Evolving with Reasoning Memory](https://arxiv.org/abs/2509.25140). *International Conference on Learning Representations*.

**B05.** Khalid, S. and Arora, A. (2026). [From Observed Reasoning to Stable Skills: A Memory Substrate for Skill Graduation](https://openreview.net/pdf?id=yCsHQnvvWY). *First Workshop on Agent Skills*.

**B07.** He, K., Zhang, M., Yan, S., Wu, P. and Chen, Z. Z. (2025). [IDEA: Enhancing the Rule Learning Ability of Large Language Model Agent through Induction, Deduction, and Abduction](https://aclanthology.org/2025.findings-acl.698/). *Findings of the Association for Computational Linguistics: ACL 2025*, 13563–13597.

**B09.** Denrell, J. and March, J. G. (2001). [Adaptation as Information Restriction: The Hot Stove Effect](https://doi.org/10.1287/orsc.12.5.523.10092). *Organization Science*, **12**(5), 523–538.

**B10.** Fu, Y., Qiu, R., Wang, X., Sansom, J., Prabhu, S. A., Tang, H., et al. (2026). [Beyond Blind Following: Evaluating Robustness of LLM Agents under Imperfect Guidance](https://aclanthology.org/2026.eacl-long.310/). *Conference of the European Chapter of the Association for Computational Linguistics*, 6591–6618.

**B15.** Li, Y., Naito, A. and Shirado, H. (2026). [Systematic Failures in Collective Reasoning under Distributed Information in Multi-Agent LLMs](https://proceedings.mlr.press/v306/li26ej.html). *International Conference on Machine Learning*, 69250–69268.

**B17.** Agrawal, L. A., Tan, S., Soylu, D., Ziems, N., Khare, R., Opsahl-Ong, K., et al. (2026). [GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning](https://proceedings.iclr.cc/paper_files/paper/2026/hash/0e9e708b6f48e14fd0ac29e167413f76-Abstract-Conference.html). *International Conference on Learning Representations*.

**B19.** Sumers, T. R., Yao, S., Narasimhan, K. and Griffiths, T. L. (2024). [Cognitive Architectures for Language Agents](https://arxiv.org/abs/2309.02427). *Transactions on Machine Learning Research*.

**M01.** Goldstein, S. and Robinson, P. (2025). [Shutdown-seeking AI](https://link.springer.com/article/10.1007/s11098-024-02099-6). *Philosophical Studies*, **182**, 1567–1579.

**M04.** Zhong, Z., Raghunathan, A. and Carlini, N. (2026). [ImpossibleBench: Measuring LLMs’ Propensity of Exploiting Test Cases](https://proceedings.iclr.cc/paper_files/paper/2026/hash/ca688eb14e29701a11bdba6633186328-Abstract-Conference.html). *International Conference on Learning Representations*.

**M05.** Cawley, G. C. and Talbot, N. L. C. (2010). [On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation](https://www.jmlr.org/papers/v11/cawley10a.html). *Journal of Machine Learning Research*, **11**, 2079–2107.

**M07.** Yao, S., Shinn, N., Razavi, P. and Narasimhan, K. (2025). [τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains](https://proceedings.iclr.cc/paper_files/paper/2025/hash/1b126cc38b8638e07bef37e7b2bb72bf-Abstract-Conference.html). *International Conference on Learning Representations*.

**M10.** Newcombe, R. G. (1998). [Improved confidence intervals for the difference between binomial proportions based on paired data](https://pubmed.ncbi.nlm.nih.gov/9839354/). *Statistics in Medicine*, **17**(22), 2635–2650.

**M11.** Holm, S. (1979). [A Simple Sequentially Rejective Multiple Test Procedure](https://www.jstor.org/stable/4615733). *Scandinavian Journal of Statistics*, **6**(2), 65–70.

**M12.** Fischhoff, B. (1975). [Hindsight ≠ foresight: The effect of outcome knowledge on judgment under uncertainty](https://web.mit.edu/curhan/www/docs/Articles/15341_Readings/Behavioral_Decision_Theory/Fischhoff_1975_Hindsight_is_not_equal_to_foresight.pdf). *Journal of Experimental Psychology: Human Perception and Performance*, **1**(3), 288–299.

**M18.** Wang, J., Zhao, Y., Ding, P., Kuang, J., Shen, Y., Tang, Z., et al. (2026). [Meeseeks: A Feedback-Driven, Iterative Self-Correction Benchmark evaluating LLMs’ Instruction Following Capability](https://aclanthology.org/2026.findings-acl.725/). *Findings of the Association for Computational Linguistics: ACL 2026*.
