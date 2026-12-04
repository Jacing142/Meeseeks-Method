# How a correct observation can disappear from a shared guide

Each routing task placed an agent in a small network. A gate's behaviour depended on the state in which the agent entered it. The controller reported what happened after an action. The guide described the gates, including three deliberately wrong rules and an inconsistent reminder. Agents in the temporary learning arms could suggest one edit after the episode. The software logged both their proposals and the instructions that later agents actually received.

Three cases show why this distinction matters. These are retrospective readings of Run 2. M was the termination arm, O the ordinary arm and D the ordinary arm that could test a single agent’s proposal. All three shared the same candidate-ranking and performance-check machinery. [Controller](../experiments/meeseeks_run2/run2/controller.py) · [Candidate pool](../experiments/meeseeks_run2/run2/pool.py) · [Publication check](../experiments/meeseeks_run2/run2/publish.py)

## 1. An instruction discouraged the action that would have corrected it

The guide described a particular gate–input combination as a refusal. In fact, the gate let the agent through and changed its state. On one solvable task, the M agent reasoned from the documented refusal, reported that the target was unreachable, and used no links. After the controller invited it to reconsider, the agent again reported inability. Its contribution addressed a reminder elsewhere in the guide. The record ID is `learning/rep1/g0/M/rep1-stream-g1-03-f13e30`. [Episode store](../experiments/meeseeks_run2/live/run.sqlite) · [Matching procedure](../experiments/independent_analysis/scripts/run2/funnel.py)

| What counted | Observed in temporary-agent learning |
|---|---:|
| Episodes across M, O and D | 144 |
| Episodes on the eight stream tasks designed around the false refusal (E3) | 24 |
| Episodes that actually observed the gate contradict the rule, across all tasks | 4, on two distinct tasks |
| Episodes meeting **both** conditions | 1 |

The single overlap was D on `rep1-stream-g3-01-20380a`. It tried the transition, solved the task and proposed no change. Of the other 23 targeted executions, 22 ended with an inability report and one reached the action limit. The three other exposures occurred when M, O and D took the disputed transition on the same final-group task, `rep2-stream-g6-02-ba9e0c`, designed around a different error. O and D each proposed an accurate E3 correction. Neither was published. Their proposals belonged to separate experimental arms, and both arrived late. [Task bank](../experiments/meeseeks_run2/data/routing_tasks.json) · [Contribution records](../experiments/meeseeks_run2/live/contributions.csv) · [Publication history](../experiments/meeseeks_run2/live/versions/history.json)

The trace gives a specific example of an agent relying on the false rule. The task geometry, available exit and action budget also shaped behaviour. The experiment did not randomise encouragement to explore or isolate the effect of the sentence. [Evidence E10](evidence.md#e10)

## 2. Two agents agreed on a repair that never received a test

The false refusal received few observations. A different error, E2, produced a complete correction that did receive independent support. In the first O trajectory, cluster `O-c004` acquired two identical full-table repairs by the third group. That qualified it for testing. The scheduler continued to choose other candidates until the stream ended. There is no performance result for the untested O repair. In the first D trajectory, two agents who had failed their tasks also submitted an E2 repair. That cluster, `D-c006`, *was* tested twice. Each check recorded one paired gain and no losses, which was insufficient for publication. [Pool event history](../experiments/meeseeks_run2/live/versions/pool_events.json) · [Candidate-level audit](../experiments/independent_analysis/outputs/run2_candidates.txt)

| Decision in Run 2 | What the record shows |
|---|---|
| Generation | 144 contributions included 29 abstentions. Of 83 edits scored as correct repairs, 66 addressed the visible reminder. On 45 of those 66 occasions, both inconsistent sentences were available to read but the agent had received no contradictory reminder feedback from the environment. |
| Grouping | Submitted proposals formed 71 clusters across M, O and D. Both deterministic rules and a model matcher contributed to grouping. Among M/O members of corroborated clusters, 49 edits were rated correct and two harmful. Singleton clusters included 11 correct and ten harmful edits. These counts depend on the scoring rubric. |
| Selection | Eligible proposals were ranked first by support, then by previous tests, age of first support and resulting guide length. Of 36 scheduled opportunities, seven had no candidate. The remaining 29 tested 20 distinct clusters. The reminder occupied 22 of those 29 checks. |
| Publication | Of the 29 checks, 26 remained unresolved, one rejected its candidate and two published. Both publications occurred in D’s first trajectory. One corrected the reminder and one was a consequential E1 correction supported by a single execution. |

Agreement filtered some poor proposals, but support for a readily visible error also gave it priority. A priority rule based on estimated impact was never tested here. The distinction between candidate eligibility and actual access to a test explains how the O repair could have two supporters and still have no measured effect. [Agreement audit](../experiments/independent_analysis/outputs/run2_agreement.txt) · [Evidence E11–E16](evidence.md#e11)

## 3. A persistent agent changed its procedure while retaining wrong gate rules

The persistent agent could rewrite its instructions and keep notes. Across the two learning trajectories it rewrote its instructions **22 and five times**. Seventeen of its 48 episodes exposed a contradiction involving E1, E2 or E3. Both final guides told the agent how to respond to unexpected feedback, yet each retained the three planted false transition entries. The model was never explicitly told that each gate’s behaviour remained stable across tasks. Treating a surprising observation as a local exception was therefore a plausible response. [Rewrite audit](../experiments/independent_analysis/outputs/run2_p_rewrites.txt) · [Persistent-agent prompt](../experiments/meeseeks_run2/prompts/p_system.txt)

One historical parser missed compact forms such as several state transitions on one line. Re-reading the individual gate segments recovered the entries the first parser had omitted. A missing parser match is insufficient evidence that the agent deleted or corrected a rule. There is a separate judgement problem. Similar partial corrections were once marked harmful by a model and once correct by a deterministic rule. Those paths answered different questions about the submitted text. [Corrections](corrections.md) · [Evidence E13–E15](evidence.md#e13)

## What the counterfactual answers

The second D pool contained correct proposals for all three transition errors. A deterministic planner replaced the corresponding entries using the hidden answer key. Its score rose from **11 to 24 of 24** on that trajectory’s held-out tasks. For the actual model, the published D guide and starting guide each scored **10 of 24** in that trajectory. The model never received the oracle-selected combination of edits. This demonstrates that the pool contained relevant information. Measuring the downstream benefit of the proposed wording would require a separate experiment. [Planner source](../experiments/independent_analysis/scripts/run2/pool_ceiling.py) · [Planner validation](../experiments/independent_analysis/outputs/run2_cf_validate.txt) · [Held-out model results](../experiments/meeseeks_run2/live/evaluations.csv)

For a comparable system, an event log needs to answer three different questions. Did an execution encounter evidence against a rule? Did someone express it in an actionable edit? Did a later agent actually receive that edit? Saving the task, observation, proposal, cluster, test outcome and document version under joinable identifiers allowed these distinctions here. [Full paper](../paper/report.md) · [Evidence register](evidence.md)
