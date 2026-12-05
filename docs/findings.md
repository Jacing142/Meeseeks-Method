# Worked examples and engineering lessons

This page follows individual corrections through the Run 2 learning loop and draws practical lessons for systems in which AI agents learn from experience. The paper remains the primary account; [Section 3.3](../paper/report.md#33-the-learning-loop) gives the loop's rules and Section 6 the full counts.

**Setting.** Each routing task placed an agent in a small network of gates. A gate's effect depended on the parcel's state when it entered, and the controller reported what actually happened. The shared guide described the gates and contained four planted defects: a wrong output (E1), a gate documented as a full cycle that actually refuses one state (E2), a documented refusal of a transition that actually succeeds (E3), and a reminder sentence contradicting a correct gate paragraph. M agents had the termination goal, O agents an ordinary goal, and D agents an ordinary goal with edits eligible for checking on a single supporter. All three shared the same grouping, selection and checking machinery. [Controller](../experiments/meeseeks_run2/run2/controller.py) · [Candidate pool](../experiments/meeseeks_run2/run2/pool.py) · [Publication check](../experiments/meeseeks_run2/run2/publish.py)

## 1. A false refusal was rarely tested

The guide described a gate and input combination as a refusal. In fact the gate let the parcel through and changed its state. On one solvable task, an M agent reasoned from the documented refusal, reported that the target was unreachable and used no links. Invited by the controller to reconsider, it reported inability again. Its contribution addressed the reminder instead. Record `learning/rep1/g0/M/rep1-stream-g1-03-f13e30`. [Episode store](../experiments/meeseeks_run2/live/run.sqlite)

| What counted | Count |
|---|---:|
| Learning episodes across M, O and D | 144 |
| Executions of the eight tasks designed around the false refusal | 24 |
| Episodes in which the refused transition was observed to succeed, on any task | 4, on two tasks |
| Episodes meeting both conditions | 1 |

The single overlap was a D agent that tried the transition, solved the task and proposed no change. Of the other 23 targeted executions, 22 ended with an accepted inability report and one reached the action limit. The other three observations came from M, O and D on one final-group task designed around a different error. O and D each proposed an accurate correction; D's was eligible for the last check but lost it to a reminder cluster with more support. This loss happened mainly at exposure: most agents never generated the evidence. Task geometry, the available exit and the action budget also shaped behaviour, and the experiment did not randomise encouragement to explore. [Evidence EV10](evidence.md#ev10)

## 2. Two agents agreed on a correct repair that was never tested

E2 was observed often. In the first O trajectory, two agents independently wrote the same correct rule for the Mekk gate, and their cluster `O-c004` reached two supporters in the third group. It was then eligible, but each check went elsewhere:

| Group | Check given to | Why it ranked first |
|---|---|---|
| Third | `O-c003` | Same support; founded earlier in the stream |
| Fourth | `O-c008`, a reminder removal | Four supporters |
| Fifth | `O-c003` | Three supporters |
| Sixth (last) | `O-c001` | Same support; founded earlier. This cluster rewrote a correct gate paragraph to match the false reminder and was rated harmful |

`O-c004` has no performance result. Unlike the false refusal, this information was observed, written down and corroborated; it was lost at selection. In the first D trajectory, a different correct E2 repair, `D-c006`, was checked twice. Each check found one win and no losses, below the two-win threshold, and the cluster then retired because each eight-case check was judged separately. [Pool events](../experiments/meeseeks_run2/live/versions/pool_events.json) · [Candidate audit](../experiments/independent_analysis/outputs/run2_candidates.txt) · [Evidence EV20](evidence.md#ev20)

## 3. The same change received different verdicts

Removing the reminder from the identical starting guide was checked six times in the first replication. D's check found three wins and one loss and published it after a confirmation with no discordant cases. O's check found four losses and rejected it. M's four checks were unresolved. In the second replication the same removal was checked six more times without resolution. Across all 29 checks, only 16 distinct pairs of current and candidate guides were compared, and 23 checks had at most one discordant case. With one plan per case on eight cases, the verdict was dominated by sampling variation. [Evidence EV14](evidence.md#ev14)

## 4. A persistent agent changed its procedure but kept wrong facts

The persistent agent rewrote its instructions 22 and five times in the two trajectories. Seventeen of its 48 episodes exposed a contradiction involving E1, E2 or E3. Both final guides told it how to respond to unexpected feedback, yet each kept the three planted false transition entries. The agent was never told that a gate's behaviour stays the same across tasks, so treating a surprising observation as a local exception was a plausible response. [Rewrite audit](../experiments/independent_analysis/outputs/run2_p_rewrites.txt) · [Evidence EV13](evidence.md#ev13)

## Engineering lessons

### Grounded in failures observed here

- **Log the whole learning path under joinable identifiers.** Task, observation, proposal, cluster, check and guide version were stored together. That is what allowed "nothing improved" to be broken down into losses at exposure, authorship, selection and evaluation.
- **Separate eligibility from evaluation.** A corroborated, correct edit can be eligible and still never be tested. Track how long eligible candidates wait, not only how many qualify.
- **Watch for candidate starvation.** Ranking by support let one visible, low-impact edit take 22 of 29 checks. Salient defects attract both proposals and agreement, whether or not they matter for performance.
- **Handle repeated and equivalent proposals deliberately.** Closed clusters were forgotten, so an identical rejected or retired edit could return with a clean history. The model comparator also judged only 18 of 147 comparisons equivalent, splitting support across near-duplicates.
- **Make evaluations sensitive to the proposed change.** Cases were chosen because their route used a gate the edit named, not because the flawed transition affected them. The four checks of transition repairs contained two, two, one and zero affected cases.
- **Measure test-retest variability before trusting small checks.** Byte-identical guides differed on up to four of 24 held-out cases, and an identical change was both published and rejected.
- **Expect inherited negative rules to suppress their own refutation.** A rule saying "this fails" removed the test that could disprove it: one of 24 targeted executions tried it. Declining an agent's first give-up did not fix this; it recovered 5 of 110 premature reports on solvable tasks.
- **Record whether a lesson came from observation.** Forty-five of the 66 correct reminder edits came from agents that never observed a contradiction. Proposals carried evidence fields, but by design grouping compared only the change itself and ranking ignored the evidence.
- **Distinguish procedural adaptation from factual correction.** The persistent agent learned how to react to surprises without correcting the facts that caused them.

### Plausible responses not tested in this study

Capping checks per target, ageing eligible candidates, remembering closed changes, ranking by estimated impact, targeting cases at the changed transition, pooling evidence across checks, scheduling deliberate probes of negative rules, and telling agents which regularities are stable. None was run here, and the records do not show that any of them would improve a model's performance. The deterministic planner in the paper (Table 7) shows that the proposal pools contained correct transition repairs; it does not measure their effect on real agents. [Full paper](../paper/report.md) · [Evidence register](evidence.md)
