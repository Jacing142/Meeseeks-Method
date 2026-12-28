# Research history and original records

The paper reports two live experiments. The earlier stages show how the question and the apparatus developed. Their plans, hypothetical costs and scripted counts belong to the stage in which they appear. For the current interpretation, read the [paper](../paper/report.md) and the [corrections register](../docs/corrections.md).

## Research stages in order

| Stage | What it contributed | What to inspect |
|---|---|---|
| Concept | Proposed a fresh agent for each task and a shared, versioned guide that agents improve for their successors. The name and the task-then-terminate lifecycle come from Mr. Meeseeks. | [Project brief and decision register](PROJECT_BRIEF.md) |
| 1. Prior work | Compared instruction learning, agent memory and alternative architectures. | [Stage 1 research](Stage%201/02_STAGE_1_RESEARCH_REPORT.md) · [Comparison matrix](Stage%201/01_COMPARISON_MATRIX.md) · [Evidence register](Stage%201/03_EVIDENCE_REGISTER.md) |
| 1B. Scripted prototype | Exercised separate contributors, approval, rollback and inheritance with programmed responses. | [Prototype](Stage%201B/README.md) · [Observation log](Stage%201B/outputs/02_OBSERVATION_LOG.md) |
| 2. Feasibility | Identified dependence between agents that share a prompt or task distribution, and weighed alternatives. | [Feasibility report](Stage%202/01_TECHNICAL_FEASIBILITY_REPORT.md) · [Alternatives](Stage%202/02_ALTERNATIVES_AND_TRADEOFFS.md) |
| 3. Architecture | Specified agent state, contribution records and proposal governance. | [Architecture](Stage%203/01_ARCHITECTURE_OVERVIEW.md) · [Lifecycle and learning configurations](Stage%203/02_AGENT_LIFECYCLE_AND_LEARNING_CONFIGURATIONS.md) |
| 4. Experimental design | Designed a supplier-email triage study. Its first planned comparison was whether an executing agent proposes more useful edits than an independent reviewer of the same trace. | [Design overview](Stage%204/01_EXPERIMENTAL_DESIGN_OVERVIEW.md) · [Protocol](Stage%204/04_EXPERIMENTAL_PROTOCOL.md) · [Decision register](Stage%204/07_DECISION_REGISTER_AND_EVIDENCE.md) |
| 5 and 5B. Governed pilot | Implemented and exercised the pilot with scripted calls, then added a logic benchmark with independent answer verification. The paid executor–reviewer pilot was designed but never run. | [Implementation](Stage%205/outputs/01_IMPLEMENTATION_REPORT.md) · [Verification](Stage%205/outputs/02_TEST_AND_VERIFICATION_REPORT.md) · [Benchmark selection](Stage%205B/01_BENCHMARK_RESEARCH_AND_SELECTION.md) · [Revised pilot design](Stage%205B/05_REVISED_STAGE_6_PILOT.md) |
| Run 1 | Fresh termination-goal and ordinary agents and a persistent agent solved matched logic puzzles with an evolving guide, followed by a short frozen evaluation. | [Specification](../experiments/meeseeks_run1/README.md) · [Prompts](../experiments/meeseeks_run1/prompts/) · [Original results](../experiments/meeseeks_run1/RESULTS.md) · [Records](../experiments/meeseeks_run1/live/) |
| Run 2 | Calibration and a protocol freeze preceded separate goal and guide-learning comparisons, with a same-identity control. | [Frozen protocol](../experiments/meeseeks_run2/RUN2_PROTOCOL_FROZEN.md) · [Completed protocol with post-run §18](../experiments/meeseeks_run2/RUN2_PROTOCOL.md) · [Original results](../experiments/meeseeks_run2/RESULTS.md) · [Records](../experiments/meeseeks_run2/live/) |
| Post-hoc analysis | A separately conducted AI analysis of both runs, then a publication review that checked it against the records and corrected statistical and parser issues. | [Post-hoc AI analysis](../experiments/independent_analysis/CROSS_RUN_ANALYSIS.md) · [Corrections](../docs/corrections.md) · [Publication calculations](../experiments/publication/) |

## How to read the archive

- **Original records.** Run databases, published guide versions, original results and both protocols are byte-identical to the private development repository. Original reports keep their wording, including later-superseded interpretations. The [corrections register](../docs/corrections.md) lists what changed and why.
- **Frozen protocol.** `RUN2_PROTOCOL_FROZEN.md` is the protocol as internally recorded before the main Run 2 experiment. Its content matches Git blob `1b7e8bd4227ffe9e6b08d84deb76163461b36459`. Its timing relative to the main run is self-recorded in [the approvals log](../experiments/meeseeks_run2/config/approvals.json) and the run ledger. No public registry was used.
- **Prespecified and registered.** In this archive, "registered" and "pre-registered" mean recorded in the project's private repository before the relevant outcomes were observed.
- **Private commit references.** Commit identifiers in the reports refer to the private development repository. Public readers cannot resolve them. File contents can be checked against the SHA-256 values in the [provenance register](records/provenance.tsv).
- **Runtime dependencies.** Run 1 imports the Stage 5 package (`archive/Stage 5/meeseeks`), which imports the Stage 4 validator (`archive/Stage 4/datasets`). Run 2 imports Run 1. Do not move or edit these folders. The Stage 5 frozen-file check verifies the original bytes of every Stage 4 document, so Stage 4 files, including its handover and dated source-commit citations, are kept unchanged.
- **Superseded statement.** Stage 4's remark that repository access controls govern redistribution is superseded by the [licence notes](../licenses/README.md).
- **Dry runs.** The two dry-run checklists are retained. Their generated fixture exports can be rebuilt with the documented offline commands. Historical "next step" notes inside them describe the stage at which they were written.

## Edition history

- **First edition, 4 to 5 December 2026.** The paper, records and documentation were published in an earlier copy of this repository.
- **This edition, 28 December 2026.** The repository was reissued so that its public Git history contains publication material only. The new history begins with the final content of the first edition, unchanged. The earlier copy is kept privately. Its last commit was `eb5ed27`, with Git tree `735050e7415bd3ede7fa0a805897fe8362e80aa9`; the first commit here has the same tree, so its files are identical.
- **Added in this edition.** The [continual-learning addendum](../docs/continual-learning.md), seven later references, a table of superseded statements, and corrections to the README and guides. Each is a separate commit after the first. The paper, protocols, results, data and code are unchanged.

## Omitted or edited material

This publication is a reviewed snapshot of a separate private development repository. Administrative material that adds nothing to the method or evidence is omitted from this copy and preserved in the private history:

- the superseded landing page, the Stage 1 commissioning prompt, the running status page and private publication-planning reports;
- the stage handovers (Stages 1, 1B, 2, 3 and 5) and the Stage 5B update note, which addressed the next working session;
- the Stage 5 setup and operating guide.

Links to omitted handovers inside historical reports are shown as plain text. The project brief is an edited public copy: it omits continuation instructions for AI assistants and personal planning entries, as its opening note states. Every omission and adaptation is listed with its original SHA-256 in the [provenance register](records/provenance.tsv).
