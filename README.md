# Meeseeks Method

[Read the paper](paper/report.pdf) · [Technical findings](docs/findings.md) · [Reproduce the study](docs/reproduce.md)

Would an AI agent work differently if its only stated goal were to finish its task and disappear? Could it leave better instructions for the next agent? Across two exploratory experiments, a termination goal produced **no repeatable advantage**, and the tested learning systems produced **no measurable improvement on held-out tasks**. The clearest result was seeing exactly where a useful correction got lost.

The idea came from Mr. Meeseeks in *Rick and Morty*. The character appears to fulfil a request and disappears upon completing it. In the experiments, a controller started a fresh conversation, checked the agent's answers and ended the episode according to written rules. “Termination” described an instruction and a software event. The experiment could measure what the agent did. [Fictional inspiration](https://www.adultswim.com/videos/rick-and-morty/the-mr-meeseeks-turn-on-each-other/)

## What the experiments found

In the first run, three versions of the same language model solved logic puzzles. Each fresh agent could propose an edit to a shared guide after a verified answer. An edit needed support from another execution and had to pass a performance check before later agents inherited it. The termination and ordinary agents both solved **13 of 14** final puzzles. Both also scored **13 of 14** with their original guides.

The second run tested the goal and the guide separately. On routing tasks with an accurate guide, the termination agent, an ordinary agent and a third agent with the Meeseeks name but an ordinary goal each solved **36 of 36** solvable cases. All three correctly closed all 36 impossible cases. The token counts ruled out the prespecified **20% efficiency gain** against both controls. Completion reached a ceiling, and problem behaviour was rare. The broader question about the goal remains inconclusive.

For the learning test, all agents started with a guide containing deliberate errors. A neutral agent using the manually corrected guide solved **46 of 48** held-out cases on its first plan, compared with **25 of 48** using the flawed guide. Each system requiring two agents to agree scored **23 of 48**. Both finished with the original text. Repeated calls sometimes answered the same case differently with exactly the same instructions.

## How a correction got lost

One instruction said a routing gate would refuse a particular input. Across eight tasks designed around that error, just **one of 24 agent executions** tried the disputed transition. It worked. On a different task, two agents saw the same contradiction and each proposed a correct repair. Neither repair reached the next guide. Meanwhile, a plainly inconsistent reminder occupied **22 of 29** evaluation opportunities that actually tested an edit.

The records let readers follow an observation through proposal, agreement, testing and inheritance. That distinction matters for anyone building an agent that learns from experience. These experiments used one hosted model, two synthetic task families and two routing-learning trajectories per arm. Development concluded after the second run. The project owner reports **$3.02** in combined API charges.

## Read or reproduce the study

| For | Start here |
|---|---|
| The complete study | [Academic paper](paper/report.md) · [PDF](paper/report.pdf) |
| Agent engineers | [Worked examples and technical findings](docs/findings.md) |
| Researchers | [Claim-to-evidence register](docs/evidence.md) · [Statistical corrections](docs/corrections.md) · [Related work](docs/related-work.md) |
| Developers | [Reproduce the results offline](docs/reproduce.md) · [Experiments and original records](experiments/README.md) · [Historical archive](archive/README.md) |
| Citation and reuse | [Citation metadata](CITATION.cff) · [Data and licensing](licenses/README.md) · [Review and AI assistance](docs/review.md) |
