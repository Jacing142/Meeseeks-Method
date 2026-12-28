# Meeseeks Method

Two exploratory experiments with short-lived AI agents. Does telling an agent that its only goal is to stop existing change how it works? And can agents that exist for a single task improve the shared instructions their successors inherit?

**[Read the paper (PDF)](paper/report.pdf)** · [Paper source](paper/report.md) · [Worked examples and engineering lessons](docs/findings.md) · [Reproduce the analysis](docs/reproduce.md)

## The idea

In *Rick and Morty*, a Mr. Meeseeks is created to complete one task and ceases to exist once it succeeds. That prompted two research questions about AI agents. Here an agent is a language model given a task and allowed to act, for example by planning a route through a simulated network, with software that checks whether it succeeded.

1. **Termination goal.** If an agent is told that its only goal is to stop existing, and the software ends it only when its work is verified, does it work better or more efficiently than an agent with an ordinary goal?
2. **Shared learning.** If each short-lived agent may suggest one change to a shared instruction guide, and changes are adopted when other agents agree and a small test passes, does the guide improve for later agents?

"Termination" here is a sentence in the agent's instructions plus the software closing the session. The experiments measured what agents did, not whether they "wanted" anything.

The second question is a form of non-parametric learning from experience: the model's weights stay fixed, and what changes is a text that later single-task agents inherit. It sits within wider work on continual learning for AI agents, although this study did not measure whether earlier abilities were kept or forgotten. A [dated addendum](docs/continual-learning.md), written after the study, explains the connection.

## What was tested

Both runs used one hosted model, GPT-6 Luna. In each run, the same model was set up in three configurations: a termination-goal agent, an ordinary-goal agent and an agent with long-term memory. The second run added two more: a control with the Meeseeks name but an ordinary goal, and an ordinary-goal agent whose suggestions could be tested without a second agent agreeing. Agents solved logic puzzles and routing puzzles, in which a parcel must pass through gates that change its state. The shared guide deliberately contained wrong rules, so that improvement could be measured against known errors. Final guides were scored on held-out tasks, a separate set of test tasks that no learning agent had seen.

## What happened

**The termination goal gave no repeatable advantage.** The termination agent, the ordinary agent and the name-only control were compared on routing tasks with a correct guide, and each solved all 36 solvable tasks. The pre-agreed efficiency test asked whether the termination agent used at least 20% fewer tokens, the units of text a model reads and writes. It did not. However, most of that token count was fixed instructions and most tasks took a single step, so little saving was possible. On logic puzzles, the termination agent solved more puzzles at the first attempt (47 of 60, against 42 for the ordinary agent and 36 for the control), but this was an exploratory comparison, and the pre-agreed efficiency tests on the same puzzles did not survive statistical adjustment. In the first run the termination agent had fewer first-attempt successes than the ordinary agent (34 against 37 of 48). The result is inconclusive rather than a demonstrated absence of effect.

**Few corrections reached the shared guide, and none produced a measurable gain.** In the first run, agents published several correct fixes to the guide, but its 14-puzzle final test was too small to show whether they helped. In the second run, a hand-corrected guide solved 46 of 48 held-out tasks against 25 for the flawed original, so the planted errors mattered. No guide produced by agents or by an automated optimiser beat the original in pooled score. The two systems that required two agents to agree never changed the guide. Their unchanged copies scored 23 of 48. That gap from 25 is consistent with chance: the model can answer the same question differently on different runs. The system that did not require agreement made two changes and scored 24. With so few changes, the study cannot show whether accumulated lessons would help if more of them got through.

## How useful corrections got lost

Every step was recorded, so individual corrections can be followed from the agent that noticed a problem to the guide later agents received.

- **A false warning was rarely tested.** The guide wrongly said one gate would refuse a parcel. Agents believed it, and in 24 attempts at affected tasks only one tried that gate, so the error was rarely exposed.
- **A correct fix was never tested.** Two agents independently wrote the same correct rule for a different gate. That made the fix eligible for testing, but the system tested other edits first, mostly corrections to an obvious, self-contradicting reminder (22 of 29 tests), and the run ended before its turn.
- **The tests were too small to decide.** Each test compared two guides on eight cases, and most tests could not separate a good edit from a neutral one. In the first of the two learning trajectories, the same reminder removal was accepted once, rejected once and left undecided in four other tests.

Several of these failures were anticipated before the main experiment; the records show how often they occurred. Systems that let AI agents learn from experience, through memory, playbooks or skill libraries, depend on similar steps: noticing evidence, writing it down, agreeing, testing and passing it on. The study shows where correct lessons can be lost at each step, and why it helps to log the whole path.

## Scope

This is a small exploratory study: one model, synthetic tasks and two learning trajectories per configuration. It does not show that collective learning fails in general, or that termination-oriented agents are safer. Learning by updating model weights, or by combining weights with external memory, was not tested.

## Where to go next

| Reader | Start here |
|---|---|
| Anyone | [Paper (PDF)](paper/report.pdf), Sections 1 and 8 · [Worked examples](docs/findings.md) |
| AI engineers | [Engineering lessons](docs/findings.md#engineering-lessons) · [Experiments and code](experiments/README.md) |
| Researchers | [Paper source](paper/report.md) · [Claim-to-evidence register](docs/evidence.md) · [Corrections register](docs/corrections.md) · [Related work](docs/related-work.md) · [Relation to continual learning](docs/continual-learning.md) |
| Reproducers | [Reproduction guide](docs/reproduce.md) · [Research history and original records](archive/README.md) |

## Authorship and AI use

Conceived and directed by Jai Goldberg, with extensive use of AI throughout design, implementation, experimentation, analysis and writing. The research has not undergone external academic peer review. [Full disclosure](paper/report.md#authorship-and-ai-assistance) · [Publication review record](docs/review.md)

## Licence and citation

Code is MIT-licensed. Text and figures are CC BY 4.0, and the synthetic task banks are CC0, to the extent the author holds rights. See the [licence notes](licenses/README.md). Cite using [CITATION.cff](CITATION.cff). *Rick and Morty* and Mr. Meeseeks belong to their owners; this project is not affiliated with or endorsed by them.
