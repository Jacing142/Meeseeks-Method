# Stage 4 · Pilot evaluation dataset

## Corpus and partitions

The authoritative corpus is `datasets/` version 1.0.0. It contains 66 original synthetic business-message packets. Every scenario describes a separate fabricated order-line incident. Families recur without splitting a single incident or rewriting the same packet across partitions. All signs of ownership, status and authority are defined inside each case. The task resembles real procurement triage while its frequencies, wording and omissions reflect the authoring design. [Task contract](prompts/01_task_contract.md)

| Partition | Cases | Consumer and interpretation |
|---|---:|---|
| `pretest` | 10 | Model qualification. No proposal credit, adaptation or release. |
| `learning`, H1 cohort | 16 | Frozen V0 source assignments for paired reflection and executor-stream replay. Two prespecified schedules fit the primary and fallback endpoints. |
| `learning`, inheritance cohort | 4 | Fresh post-release assignments sharing no source with the 16. No learning or further selection during this check. |
| `development` | 12 | Candidate effect detection on a common unseen bank. Repeated access makes this release development evidence. |
| `regression` | 8 | Ordinary successes, scope exceptions, critical false assurance and irrelevant instructions. |
| `holdout` | 12 | Sequestered final paired performance after freezing snapshots. An evaluator alone owns the inputs, references and results. |
| `shift` | 4 | Optional separate robustness run after freeze. A table-like export, unresolved date locale, misleading footer and missing trustworthy line reference. |

## Format and reference authority

- `inputs/<partition>.jsonl` stores a join ID and a packet with the target PO and line, ordered units, UTC as-of date and two to four messages. A message has a local ID, UTC send time, role and text. Presentation order can differ from time order. Only the packet goes to task inference.
- `lineage.jsonl` stores partition, cohort, source group, source card, family, difficulty, permitted scope tags and any related IDs. Scope tags derive from message count and sender roles. Families, difficulty, partition, source keys and outcomes are not model inputs. Evidence and family IDs are allocated by the app.
- `evaluator/<partition>.jsonl` stores the exact expected triple, annotated decisive facts, evidence message IDs, interpretation and critical flag. Inputs and annotations were authored side by side. The author checked what each decisive statement establishes under the protected task contract, recorded the normalization, and separately specified the expected triple.
- `sequestered/` has the corresponding inputs, lineage and reference files for the final holdout. A full repository checkout can expose these files to an authorised investigator. Operational sequestering relies on the custody boundary below.

For dispatch, the reference logic adds distinct dispatched lots or takes an annotated cumulative total once. For full dated commitments, it checks coverage, real ISO dates and expiration. The two indeterminate outcomes distinguish insufficient evidence from a material ambiguity, contradiction or invalid claim. In textual cases the annotated decisive facts express the human interpretation. A deterministic script derives the triple from those facts, checks it against the hand-labelled expectation and validates local output shape. This checks the math and status mapping without an LLM. It does not verify that a reader would agree with every annotation. No second annotator has adjudicated the pilot corpus. Before an authorised Stage 6 run, a trusted reviewer should flag visible ambiguities on the pre-test and candidate-selection partitions, and a separate custodian should verify the holdout in isolation. Any material label dispute freezes execution until a versioned ruling is recorded. [Scoring specification](datasets/scoring_spec.json) · [Checker](datasets/validate_pilot.py)

## Coverage and limitations

Each answer has one canonical machine-readable triple. Different lawful reasoning sequences and attribution citations can reach it. Coverage includes straightforward shipments and confirmations, same-lot acceptance and delivery, actual-versus-planned load, hold and reinstatement, split commitments, target crosswalks, competing orders, absent evidence, unresolvable counts, impossible dates, superseded messages and out-of-order delivery of messages through a retrospective cutoff. The holdout was authored separately within the same contract and contains fresh scenarios. The fixed dry-run corpus is single-language, concise and stylised. Model outcomes and natural failure frequencies are unknown. The corpus is appropriate for diagnosing signal and mechanism feasibility. External validation would require authorised, realistically sampled workloads and independent labels.

## Lineage and reproducibility

Use the exact packet digest and declared upstream source linkage. The checker separately fingerprints normalized chronological message prose using Unicode NFKC, lowercase, normalized identifier and numeric tokens, and preserved speaker roles. For similar lengths (shorter ≥80% of longer), it also flags 4-token-shingle Jaccard ≥0.82 or a symmetric maximum sequence ratio ≥0.90. Identical normalized prose triggers immediately. Link shared incidents, retries, paraphrases, alternative versions and duplicates transitively. Review uncertain near matches without adding a corroboration count until resolved. Shared task families and a common model remain statistical dependencies despite different source packets.

From the Stage 4 directory, run the first command in a development checkout. The custodian runs the second command with the sealed directory available. SHA-256 checksums bind all frozen case, reference, lineage and specification files. The original JSONL files are the reproducible source.

```sh
python -B datasets/validate_pilot.py
python -B datasets/validate_pilot.py --include-holdout
```

The Stage 4 full integrity run checked 66 unique joins and 2,145 between-packet pairs. It found no pairs requiring a lineage merge under the declared rule and passed negative controls for digit-changed duplicates, unrelated input, score and truncation handling, duplicate keys, non-finite numbers, invalid dates and Boolean quantities. Day-of-week and relative commitments were checked against their originating dates. The near-duplicate thresholds cannot discover all paraphrase or common-mode dependence.

## Holdout custody

Use a Stage 5 development checkout/export without `datasets/sequestered/`. Build and test holdout logic on stub cases. Give a separate custodian process or operator the sealed files with read-only access. Do not mount them into the runner, learning service, dashboard or patch evaluator used for release selection. At final freeze the custodian submits only the assigned input packet to each frozen system through the same task interface. It computes paired scores locally, never writes those traces to learner, retrieval or review stores, and unlocks the report after recording completion and manifests. Because the pilot holdout ships in Git, separation is an operational control. An independent controlled holdout must be authored and sealed outside the development worktree before comparison and held by a designated custodian.

## Larger acquisition plan

For a minimum extension, commission 48 new learning incidents, four disjoint banks of 12 development and 8 guard cases, and a 24-case independent terminal bank if a fixed pair of snapshots is available. For powered H1, start with 49 independent 24-trace blocks, distinct 20-case banks per block, and 100 new terminal cases. H2 has an independent 38-stream planning design. Source blocks should represent distinct fictional supplier processes, documentation styles or approved production groups. Sample balanced scenario families while recording coverage and a separate prevalence weighting if known. No incident or derivative may appear twice across banks, learning or holdout. Have two people independently label each normalized outcome with evidence, reconcile disagreements while blinded to any model outputs, lock labels and audit a stratified sample. Measure disagreements and replace only before freeze or via a logged protocol deviation. Plan operator time for dual labelling and acquisition before assuming synthetic generation is cheaper or easier. [Sample design](05_METRICS_AND_STATISTICAL_ANALYSIS.md) · [Acquisition cost](06_BUDGET_AND_EXECUTION_PLAN.md)
