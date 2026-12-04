# Data, provenance and reuse

Jacing142 releases the project-controlled software, research writing, figures and synthetic task banks under the terms below. The paper and historical records identify AI-assisted design, implementation, experiment execution, judging, analysis, and writing. Jacing142 is responsible for the public interpretation. For academic attribution use [CITATION.cff](../CITATION.cff).

## Licence scope

| Material | Files and boundaries | Reuse terms |
|---|---|---|
| Software | Original Python and shell source, tests, publisher-written build or plotting code, project CSS, configuration and output schemas in the stage, run and analysis directories. | [MIT](../LICENSE), for the rights held by Jacing142. Retain the copyright and permission notice when redistributing substantial portions. |
| Research documentation and figures | Original README, `docs/`, the manuscript and original graphs in `paper/`, original stage and run reports, protocols, experimenter-authored prompt and guide text, and original explanatory portions of mixed records. Includes both the Markdown and PDF editions. | [CC BY 4.0](CC-BY-4.0.txt). Give credit to Jacing142, link to the licence and identify modifications. Embedded third-party material retains its own terms. |
| Synthetic task records | Run 1 `experiments/meeseeks_run1/data/puzzles.json`. Run 2 `experiments/meeseeks_run2/data/kk_bank.json` and `experiments/meeseeks_run2/data/routing_tasks.json`. Includes generated cases, factual answers, flags and generator metadata. Also covers project-created Stage 4 supplier packet, label and lineage JSONL files in `archive/Stage 4/datasets/` and `archive/Stage 1B/fixtures/cases.json`. | [CC0 1.0](CC0-1.0.txt) for the rights Jacing142 can waive or license in those synthetic data. A research citation helps readers trace reuse and is optional under CC0. The generators themselves use MIT. |
| Recorded executions and mixed containers | Both runs’ `live/` trees, SQLite stores and ledgers, compressed checkpoints, CSV logs, transcripts, judge output, suggested edits, learned documents and derived exports may mix measurement facts, model text and project material. The archived ZIP and scripted outputs inherit the terms of their constituent material. | Facts and numerical results may be cited and analysed. The software, original text and expressly listed synthetic data retain their respective grants when embedded. No blanket licence or claim of exclusive authorship is made for raw model-generated passages, inherited third-party material or other content whose rights have not been established. |
| Third-party items | Bibliographic titles and metadata, quotations and linked works, software packages, trademarks, third-party assets and any embedded font programs. | The respective rights holders’ terms apply. The project licences do not grant rights in those items. Third-party works are linked or cited for attribution. |

A filename extension alone does not determine the licence. For example, the initial guide in Run 1's `data/` is research text, and a Python file containing a quoted historical response can contain both MIT software and model-generated text. The CC0 dedication applies to the named datasets. The code and documentation grants apply to eligible original material throughout the repository. A rights-holder’s permission is only relevant to the extent a proposed use requires it.

## Where the data came from

| Collection | Construction and provenance | How to interpret it |
|---|---|---|
| Supplier records and early fixtures | Stage 4 documents the original synthetic purchase orders, email-like packets, corrections and evaluator labels. The design records no use of real supplier correspondence or production records. [Source and permission statement](../archive/Stage%204/02_WORKFLOW_AND_MODEL_SELECTION.md) | These cases supported early design and offline prototypes. They are separate from the two live agent experiments. |
| Knights and Knaves | The project implemented a local generator, strict answer checker and oracle for this established puzzle family. The design credits Reasoning Gym and reports that neither upstream code nor released puzzle rows were imported. The Run 1 and Run 2 banks are frozen snapshots. [Design provenance](../archive/Stage%205B/01_BENCHMARK_RESEARCH_AND_SELECTION.md) · [Upstream family implementation](https://github.com/open-thought/reasoning-gym/blob/d0b2364a1889fc667df31205cff88395b4dd1e5e/reasoning_gym/logic/knights_knaves.py) |
| Routing | Seeded, fictional directed networks, delayed action reports, fixed gate tables and an independently checkable goal. Generation, verification and hidden evaluation data are preserved alongside the registered procedure. [Generator](../experiments/meeseeks_run2/run2/routing/generate.py) · [Protocol](../experiments/meeseeks_run2/RUN2_PROTOCOL.md) | Public answer keys and original held-out tasks support retrospective verification. New independently blinded work requires fresh cases. |
| Recorded responses and judgements | The live protocols record GPT-6 Luna at medium reasoning effort. The released logs retain the agent responses, system state and decisions needed to trace the paper’s claims. The independent retrospective analysis identifies its separate AI review. [Run 1](../experiments/meeseeks_run1/RESULTS.md) · [Run 2](../experiments/meeseeks_run2/RESULTS.md) · [Retrospective analysis](../experiments/independent_analysis/README.md) | Provider terms distinguish the customer's rights as against the provider from the rights of others, and outputs may be similar across users. A blanket disposition of every passage would go beyond the evidence. [OpenAI Services Agreement, section 4](https://openai.com/policies/services-agreement/) · [Anthropic commercial terms, section B](https://www.anthropic.com/legal/commercial-terms) · [Anthropic consumer terms](https://www.anthropic.com/legal/consumer-terms) |

## Dependencies and third-party attribution

Both live runners pin the same direct packages. Python and SQLite, the dependencies selected by a package installer and the tokenizer vocabulary retain their upstream terms. The repository references upstream Python packages through requirements files. Package tarballs, wheel bundles and model weights are outside this release. [Run 1 requirements](../experiments/meeseeks_run1/requirements.txt) · [Run 2 requirements](../experiments/meeseeks_run2/requirements.txt)

| Direct package | Historical pin | Upstream licence or metadata |
|---|---:|---|
| LangGraph | 1.2.25 | [MIT](https://pypi.org/project/langgraph/1.2.25/) |
| LangGraph SQLite checkpointer | 3.1.3 | [MIT](https://pypi.org/project/langgraph-checkpoint-sqlite/3.1.3/) |
| tiktoken | 0.14.0 | [Project licence](https://github.com/openai/tiktoken/blob/main/LICENSE) |
| pytest | 9.1.1 | [MIT](https://pypi.org/project/pytest/9.1.1/) |

The PDF uses embedded subsets of Noto typefaces. The font programs keep their SIL Open Font License 1.1 and Google LLC copyright notices. The original research text and original figures use the documentation licence above. [Font notices and licence](Noto-OFL-1.1.txt) · [SIL Open Font License](https://openfontlicense.org/open-font-license-official-text/)

The fictional inspiration, Mr. Meeseeks from *Rick and Morty*, is identified by name. Its character, series and associated marks belong to their respective rights holders. The project claims no affiliation. The scientific bibliography gives the source authors credit for their work.

## Integrity and privacy

This release distributes a file snapshot independently of the private development history. It omits Git metadata, pull-request discussion and private coding-session links. Local experimental call indices, tool-call correlation IDs, task IDs and checkpoint relationships are retained because they connect traces, judgments and tables. The archival role of a sequestered bank or hidden key describes how it was used during the original experiments. [Evidence register](../docs/evidence.md) · [Reproduction guide](../docs/reproduce.md)

The [source and publication fingerprints](../archive/records/provenance.tsv) identify each historical file, its public location and any change in navigation or setup text. The experiment databases, ledgers, transcripts, checkpoints, protocols and scientific result files retain their source bytes. The release check inspected file bodies, SQL rows, compressed checkpoint contents, embedded MessagePack records, ZIP members and PDF links and metadata. It found no confirmed credential or hosted development-session URL in the reviewed snapshot. Coverage is specific to this edition and these checks.
