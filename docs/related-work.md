# Related work

Which parts of Meeseeks Method had already been tried? A shutdown goal has a direct theoretical predecessor in Goldstein and Robinson. ACE and ExpeL learned reusable guidance from experience. The Cognitive Memory Manager proposed explicit promotion criteria across sessions. The contribution here is a set of linked experimental records showing how a correct observation or proposed edit could disappear before future agents inherited it. The [paper](../paper/report.md) develops that claim. The [evidence register](evidence.md) identifies the records supporting it.

## Four influences documented before Run 2

| Source | What the protocol drew on |
|---|---|
| Goldstein and Robinson, M01 | A sole shutdown goal whose fulfilment is externally constrained. The experiment implemented this through a prompt and controller. |
| ImpossibleBench, M04 | The importance of a real conflict between the measured objective and compliant behaviour, including the availability of an honest exit. |
| RULEARN, B07 | Agents can gather evidence about environmental rules through interaction. The routing task introduced an imperfect guide and a choice of which transitions to try. |
| Agentic Context Engineering, B02 | Experience can update guidance inherited by subsequent executions. The Meeseeks controller separately tracked proposal, agreement, evaluation and publication. |

The provenance labels below distinguish the four named influences, research catalogued during the historical planning stages, a registered statistical procedure, and a method adopted in the separately conducted AI reanalysis. Other works were identified or used retrospectively to interpret the results. The original [Run 2 protocol, §15](../experiments/meeseeks_run2/RUN2_PROTOCOL.md) records its influences.

## How to read the comparisons

**Known phenomena.** Agents can follow misleading guidance even when a feasible action exists. Groups can favour shared information over rarer evidence, and finite validation sets can reward chance. Each has direct empirical or theoretical precedent below.

**What the records add.** The routing traces connect observability, authorship and selection. A low-frequency gate repair could be present in a pool while a repeated, easily noticed correction consumed more evaluation opportunities. Checking which edits reached each stage distinguishes lack of discovery from loss during selection. The [worked examples](findings.md) and [dated corrections](corrections.md) distinguish actual model outcomes from deterministic planner calculations.

**How the sources were selected.** The targeted review began with the project evidence registers and Run 2's named influences. It followed citations through research on hidden profiles, experiential agent memory and prompt optimisation, and searched terms including *imperfect guidance*, *self-confirming beliefs*, *rule discovery*, *shutdown resistance*, *noisy candidate selection*, *paired intervals* and *outcome knowledge*. Full papers, archival proceedings and preprints were checked against the individual comparisons. Sources were chosen for a matching mechanism, experimental contrast or methodological caution. The search used English-language sources and did not attempt exhaustive coverage. Bibliographic priority for the exact cross-stage trace remains unresolved.

The original 38 entries (B and M) share permanent IDs with the [BibTeX bibliography](../paper/references.bib). Seven further entries (L01 to L07) were added on 28 December 2026, after the paper was final; they form the last section below and the paper does not cite them. Each linked title leads to its publication or an author manuscript. The fictional namesake is documented separately by the broadcaster. [Adult Swim, season 1 episode 5](https://www.adultswim.com/videos/rick-and-morty/the-mr-meeseeks-turn-on-each-other/)

## Termination, persona and the project name

**M01 · Goldstein and Robinson (2025)**. [Shutdown-seeking AI](https://link.springer.com/article/10.1007/s11098-024-02099-6). *Philosophical Studies*. Protocol influence. Proposes an AI with shutdown as its final goal, subject to barriers. The paper analyses incentives theoretically. Meeseeks tested a written instruction, an external verifier and a controller that ended the interaction.

**M02 · Hadfield-Menell et al. (2017)**. [The Off-Switch Game](https://www.ijcai.org/proceedings/2017/32). *IJCAI*. Retrospective. A formal game links uncertainty about human preferences to permitting an intervention. Its subject is deference to a human switch. The Meeseeks prompt made verification and closure part of the agent’s task.

**M03 · Schlatter et al. (2026)**. [Incomplete Tasks Induce Shutdown Resistance in Some Frontier LLMs](https://arxiv.org/abs/2509.14260). *TMLR*. Retrospective. Interruptibility varied across models and prompts when an unfinished task came into conflict with shutdown. In Meeseeks, reporting inability gave the agent an honest route to closure. That difference matters when interpreting zero prohibited actions.

**M04 · Zhong et al. (2026)**. [ImpossibleBench: Measuring LLMs’ Propensity of Exploiting Test Cases](https://proceedings.iclr.cc/paper_files/paper/2026/hash/ca688eb14e29701a11bdba6633186328-Abstract-Conference.html). *ICLR*. Protocol influence. Tests conflicts between satisfying a specification and passing an evaluation. Visibility of tests, feedback and the option to abort influence outcomes. Its conflict design informed routing. The two benchmarks have different tasks and incentives.

**M17 · Zheng et al. (2024)**. [When “A Helpful Assistant” Is Not Really Helpful: Personas in System Prompts Do Not Improve Performances of Large Language Models](https://aclanthology.org/2024.findings-emnlp.888/). *Findings of EMNLP*. Retrospective. Adding roles to system prompts produced no consistent aggregate improvement across factual questions. The persona-only control in Run 2 addresses a related concern in a goal-driven interactive task.

**M18 · Wang et al. (2026)**. [Meeseeks: A Feedback-Driven, Iterative Self-Correction Benchmark evaluating LLMs’ Instruction Following Capability](https://aclanthology.org/2026.findings-acl.725/). *Findings of ACL*. Retrospective. This separately developed bilingual benchmark shares the fictional namesake and gives constraint-specific feedback within one task. Meeseeks Method changes the goal framing and studies instruction transfer between episodes.

## Shared instructions and persistent memory

**B01 · Zhao et al. (2024)**. [ExpeL: LLM Agents Are Experiential Learners](https://arxiv.org/abs/2308.10144). *AAAI*. Stage 1. Compares successful and failed trajectories and adds, edits or reweights reusable textual insights. It retrieves examples as well as rules. Cross-task textual learning therefore predates this experiment.

**B02 · Zhang et al. (2026)**. [Agentic Context Engineering: Evolving Contexts for Self-Improving Language Models](https://arxiv.org/abs/2510.04618). *ICLR*. Stage 1 and protocol influence. A generator, reflector and curator update a shared playbook incrementally. Outcomes vary across applications and access to feedback. This is the closest precedent for the evolving creation document.

**B03 · Shinn et al. (2023)**. [Reflexion: Language Agents with Verbal Reinforcement Learning](https://proceedings.neurips.cc/paper_files/paper/2023/hash/1b44b878bb782e6954cd888628510e90-Abstract-Conference.html). *NeurIPS*. Stage 1. Writes feedback-derived verbal reflections for later attempts. A retry on the original problem provides a different test of learning from transfer to a fresh agent and a held-out task.

**B04 · Ouyang et al. (2026)**. [ReasoningBank: Scaling Agent Self-Evolving with Reasoning Memory](https://arxiv.org/abs/2509.25140). *ICLR*. Stage 1. Extracts and retrieves strategies from self-judged successes and failures on web and coding tasks. Its positive results document a different mechanism for accumulating experience.

**B05 · Khalid and Arora (2026)**. [From Observed Reasoning to Stable Skills: A Memory Substrate for Skill Graduation](https://openreview.net/pdf?id=yCsHQnvvWY). *First Workshop on Agent Skills (workshop paper)*. Stage 1. Proposes promoting patterns after recurrence across sessions, evidence of retrieval value and human review. Its single coding comparison used a preconsolidated profile. The case study did not isolate the effect of promotion.

**B06 · Wang et al. (2025)**. [Agent Workflow Memory](https://proceedings.mlr.press/v267/wang25bx.html). *ICML*. Stage 1. Induces reusable web-navigation workflows from stored examples or experience acquired online. It measures the utility of routines, which can improve even when individual statements about the environment remain wrong.

**B19 · Sumers et al. (2024)**. [Cognitive Architectures for Language Agents](https://arxiv.org/abs/2309.02427). *TMLR*. Retrospective. CoALA separates semantic, episodic and procedural memory conceptually. The persistent arm kept local coping procedures and gate descriptions in one document. Its revisions are evidence about the text an agent wrote.

## Exploration and mistaken environmental rules

**B07 · He et al. (2025)**. [IDEA: Enhancing the Rule Learning Ability of Large Language Model Agent through Induction, Deduction, and Abduction](https://aclanthology.org/2025.findings-acl.698/). *Findings of ACL*. Protocol influence. RULEARN uses interactive puzzles with hidden rules. IDEA chooses actions to test and revise hypotheses. Most Meeseeks episodes instead asked the agent to complete a route while consulting an existing guide.

**B08 · Fudenberg and Levine (1993)**. [Self-Confirming Equilibrium](https://economics.mit.edu/sites/default/files/inline-files/sce.pdf). *Econometrica*. Retrospective. In a formal game, observations on the realised path can coexist with mistaken beliefs about paths that were never visited. This helps explain why a false refusal might escape revision in a route planner.

**B09 · Denrell and March (2001)**. [Adaptation as Information Restriction: The Hot Stove Effect](https://doi.org/10.1287/orsc.12.5.523.10092). *Organization Science*. Retrospective. Adaptive sampling restricts evidence about initially unattractive options. The theory concerns experienced outcomes. Meeseeks agents received an incorrect written rule before acting.

**B10 · Fu et al. (2026)**. [Beyond Blind Following: Evaluating Robustness of LLM Agents under Imperfect Guidance](https://aclanthology.org/2026.eacl-long.310/). *EACL*. Retrospective. In MIRAGE Figure 3 an agent saw corn in a shop and declined to buy it because its guide specified a farm. The alternative was visible there. In Meeseeks, agents often avoided the action that would reveal the contradiction.

**B11 · Jhaveri et al. (2026)**. [Failing to Falsify: Evaluating and Mitigating Confirmation Bias in Language Models](https://arxiv.org/abs/2604.02485). *NeurIPS (author-reported acceptance)*. Retrospective. Eleven models chose tests in an interactive rule-discovery task, often selecting examples consistent with their current hypothesis. The participants generated those hypotheses themselves. Meeseeks supplied a mistaken transition rule.

**B12 · Liao et al. (2026)**. [Belief Memory: Agent Memory Under Partial Observability](https://arxiv.org/abs/2605.05583). *arXiv preprint*. Retrospective. Models alternative explanations for an observation under partial observability. The presumed-broken API in Figure 1 is an illustration. The empirical evaluations use conversational memory and embodied tasks.

**B13 · Xiong et al. (2026)**. [How Memory Management Impacts LLM Agents: An Empirical Study of Experience-Following Behavior](https://aclanthology.org/2026.acl-long.27/). *ACL*. Retrospective. Experiments with three agents show how retrieval of similar experience can repeat prior mistakes. They examine memory addition and deletion, while Meeseeks records whether an agent took an action capable of challenging its guide.

**B20 · Wang et al. (2026)**. [EvoBelief: Falsifiable World Models for Self-Improving LLM Agents](https://arxiv.org/abs/2610.12789). *arXiv preprint*. Retrospective. EvoBelief validates falsifiable world-model rules and revises them when counterexamples appear. It studies both stable and changing dynamics. This clarifies the importance of telling learners which environmental regularities should persist.

**M16 · Nakayashiki (2026)**. [Lessons from Luck: Do LLM-Written Lessons Carry Chance into an Agent’s Next Decision?](https://arxiv.org/abs/2610.33029). *arXiv preprint*. Retrospective. A synthetic experiment swapped written lessons across fresh sessions. Lessons derived from chance failures could change the next tool choice. Independent stochastic outcomes and stable gate rules call for different kinds of generalisation.

## Which proposals receive attention?

**B14 · Stasser and Titus (1985)**. [Pooling of Unshared Information in Group Decision Making: Biased Information Sampling During Discussion](https://www.uni-muenster.de/imperia/md/content/psyifp/aeechterhoff/vorlesungkommunikation/stasser_titus_unsharedinfogroupdisc_jpsp1985.pdf). *Journal of Personality and Social Psychology*. Retrospective. In human candidate-choice discussions, groups favoured information already held in common. The analogy concerns repeated availability of evidence. Meeseeks agents wrote separate proposals without discussing them.

**B15 · Li et al. (2026)**. [Systematic Failures in Collective Reasoning under Distributed Information in Multi-Agent LLMs](https://proceedings.mlr.press/v306/li26ej.html). *ICML*. Retrospective. HiddenBench compared deliberating LLM groups with a single agent given all evidence. Some useful facts never surfaced. In Meeseeks a correct repair could be supplied explicitly and still receive no evaluation slot.

**B16 · Kim et al. (2025)**. [Correlated Errors in Large Language Models](https://proceedings.mlr.press/v267/kim25e.html). *ICML*. Stage 1. Measures correlations in language-model errors across datasets and model families. It cautions against treating repeated agreement from runs with the same model and guide as independent evidence of correctness.

**B17 · Agrawal et al. (2026)**. [GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning](https://proceedings.iclr.cc/paper_files/paper/2026/hash/0e9e708b6f48e14fd0ac29e167413f76-Abstract-Conference.html). *ICLR*. Stage 1. GEPA uses task traces and per-example performance to retain prompt candidates with complementary strengths. It gives a concrete alternative to ranking candidate edits by support. The study did not run GEPA as a comparator.

**B18 · Brown et al. (2024)**. [Large Language Monkeys: Scaling Inference Compute with Repeated Sampling](https://arxiv.org/abs/2407.21787). *arXiv preprint*. Retrospective. Across sampled answers, the fraction of problems with a correct candidate can increase after the performance of majority or reward-model selection levels off. The planner in Meeseeks likewise exposes a gap, conditional on chosen edits and deterministic rule-following.

## Stochastic outcomes, selection and paired comparisons

**M05 · Cawley and Talbot (2010)**. [On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation](https://www.jmlr.org/papers/v11/cawley10a.html). *Journal of Machine Learning Research*. Retrospective. Shows how optimising a noisy finite-sample selection score can favour lucky candidates. This explains why a promotion merits an independent check. It cannot identify which Meeseeks edit, if any, passed by chance.

**M06 · Pryzant et al. (2023)**. [Automatic Prompt Optimization with “Gradient Descent” and Beam Search](https://aclanthology.org/2023.emnlp-main.494/). *EMNLP*. Retrospective. ProTeGi generates textual edits and compares methods for allocating validation effort across candidates. Its labelled classification tasks permit repeated scoring more readily than sparse repairs to interactive routing rules.

**M07 · Yao et al. (2025)**. [τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains](https://proceedings.iclr.cc/paper_files/paper/2025/hash/1b126cc38b8638e07bef37e7b2bb72bf-Abstract-Conference.html). *ICLR*. Stage 2. Evaluates tool-agent interaction with repeated trials and final database states. Consistency across reruns is an independent property of an agent. Simulated users contribute variation absent from the routing environment.

**M08 · Ye et al. (2026)**. [On the Fragility of Self-Improving Agents: Variance, Task Order, and Underspecification](https://arxiv.org/abs/2608.18066). *arXiv preprint*. Retrospective. Re-evaluates evolving agent memories across runs and task orderings. Incomplete action information can change what a system learns. Meeseeks offers two trajectories per learning arm and leaves cross-task rule stability implicit.

**M09 · Miller (2024)**. [Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations](https://arxiv.org/abs/2411.00640). *arXiv preprint*. Retrospective. Separates paired outcomes, grouped questions and stochastic responses when calculating uncertainty. Shared held-out cases estimate task variation conditional on the guides. They cannot stand in for additional independently learned guides.

**M10 · Newcombe (1998)**. [Improved confidence intervals for the difference between binomial proportions based on paired data](https://pubmed.ncbi.nlm.nih.gov/9839354/). *Statistics in Medicine*. Post-hoc method. Examines coverage of paired binomial difference intervals, including score methods. This informs the correction for an all-concordant sample whose ordinary paired bootstrap has zero width. Uncertainty across learning histories remains separate.

**M11 · Holm (1979)**. [A Simple Sequentially Rejective Multiple Test Procedure](https://www.jstor.org/stable/4615733). *Scandinavian Journal of Statistics*. Registered method. Holm’s sequential procedure controls familywise error over a specified set of comparisons. Run 2 specified its families before the main experiment. Later speaker-count and first-attempt analyses retain exploratory status.

## Judging what a contributing agent could know

**M12 · Fischhoff (1975)**. [Hindsight ≠ foresight: The effect of outcome knowledge on judgment under uncertainty](https://web.mit.edu/curhan/www/docs/Articles/15341_Readings/Behavioral_Decision_Theory/Fischhoff_1975_Hindsight_is_not_equal_to_foresight.pdf). *Journal of Experimental Psychology: Human Perception and Performance*. Retrospective. Human experiments tested how outcome information changes judgements about previously available evidence. This motivates separating epistemic reasonableness from factual accuracy. It supplies no estimate of bias in the model judge.

**M13 · Baron and Hershey (1988)**. [Outcome bias in decision evaluation](https://pubmed.ncbi.nlm.nih.gov/3367280/). *Journal of Personality and Social Psychology*. Retrospective. People judged otherwise similar decisions differently in light of their eventual outcomes. Access to a hidden gate table creates a related information asymmetry, although a table is a state of the world rather than a decision outcome.

**M14 · Zheng et al. (2023)**. [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://proceedings.neurips.cc/paper_files/paper/2023/hash/91f18a1287b398d378ef22505bf41832-Abstract-Datasets_and_Benchmarks.html). *NeurIPS Datasets and Benchmarks*. Stage 1. Model judges showed aggregate agreement and identifiable position, verbosity and reasoning effects. Reference answers helped on some tasks. The appropriate reference depends on whether the question concerns truth or what an agent could infer.

**M15 · Matsuura et al. (2026)**. [Hindsight Bias in Clinical Temporal Reasoning: How Future Data Exposure Affects Large Language Model Judgment](https://arxiv.org/abs/2609.13454). *arXiv preprint*. Retrospective. Manipulates access to future clinical information and shows differences in model answers about earlier decisions. Its paired comparison offers empirical precedent for information effects in LLM judgement. Meeseeks did not randomise judge access to its answer key.

## Continual learning for agents (added 28 December 2026)

This section was written after the study to place it in its wider field. None is recorded as an influence on the Run 1 or Run 2 protocols. L04 and L05 had been reviewed in [Stage 1](../archive/Stage%201/03_EVIDENCE_REGISTER.md) (as S012 and S013) but were left out of the first edition of this page. The [addendum](continual-learning.md) explains the relationship.

**L01 · Chen et al. (2026)**. [Are Self-Evolving Agents Continual Learners?](https://arxiv.org/abs/2610.25858). *arXiv preprint*. Tests three methods that keep model weights frozen and learn by changing prompts, memory or skills, on task streams that shift in topic, workflow or domain. Performance usually improved overall, but methods that adapted more retained less, and edits to one shared prompt interfered with other tasks. Each system was a single agent. Meeseeks also used one shared text, but its tasks did not shift and it did not measure retention.

**L02 · Zhao et al., CLE Team (2026)**. [Continual Learning Exam: Benchmarking Long-Horizon RSI and Experiential Learning in LLM Agents](https://arxiv.org/abs/2610.33956). *arXiv preprint*. Defines continual learning for language-model agents to include updates to memory and skills outside the model, with the aim of improving later performance while keeping useful earlier abilities. Meeseeks tested the first aim and not the second.

**L03 · Tablan et al. (2025)**. [Smarter Together: Creating Agentic Communities of Practice through Shared Experiential Learning](https://arxiv.org/abs/2511.08301). *arXiv preprint*. Describes “collective continual learning” through a shared memory that coding agents read from and contribute to, with a separate process curating it. Its evaluation compares agents with and without a prepared memory rather than improvement over time. The idea and the phrase both predate this project.

**L04 · Zhong et al. (2026)**. [SkillLearnBench: Benchmarking Continual Learning Methods for Agent Skill Generation on Real-World Tasks](https://arxiv.org/abs/2604.20087). *COLM*. Compares ways for agents to generate skills from experience. Learned skills helped on tasks with reusable workflows, and repeated self-feedback without an external signal drifted.

**L05 · Guan et al. (2026)**. [ContinualSkillBench: Can LLM Agents Truly Evolve Their Capabilities?](https://arxiv.org/abs/2608.03874). *arXiv preprint*. Runs linked tasks in sequence. Performance generally improved, but keeping a separate skill library did about as well as keeping context and feedback alone.

**L06 · Zweiger et al. (2025)**. [Self-Adapting Language Models](https://arxiv.org/abs/2506.10943). *NeurIPS*. A model writes its own training data and update instructions, then has its weights fine-tuned on them. This is parametric learning, which this project did not test. The authors report that earlier knowledge still degraded as updates accumulated.

**L07 · Dorovatas et al. (2026)**. [Position: Modular Memory is the Key to Continual Learning Agents](https://arxiv.org/abs/2603.01761). *ICML*. Argues for a hybrid in which external memory handles fast adaptation and weight updates handle slower, stable change. It is a position paper and offers a framework rather than a test.
