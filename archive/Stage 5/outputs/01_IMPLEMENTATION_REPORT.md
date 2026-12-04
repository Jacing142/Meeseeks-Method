# Stage 5 implementation report

The application runs a shared, tool-free supplier purchase-order experiment on one trusted local host. The implementation uses the frozen Stage 4 base at `bfe30a39a91e69a7bddd299a1bac19295e454220`. The new files are under `Stage 5/`. The December 1 commission confirms abstention, temporary human approval and deferred commercial work.

## Experimental core

| Boundary | Implementation |
|---|---|
| Approved context | `core.py` loads the original contract, Stage 4 JSON schemas, model plan, role wordings and schedule. Scope uses trusted tags derived from the packet. Each request contains ordered, revision-bearing procedures and the permitted packet. |
| Execution | `runner.py` binds each slot to a model/settings/build profile and approved snapshot. The response, attempt metadata, view digest, observed diagnostic and UTC cutoff are sealed. The executor and reviewer see byte-identical evidence. Their system-message lead-in is the experimental difference. Actor identity stays local. |
| Verification | The Stage 4 checker enforces the three fields, status/quantity/date compatibility, terminal status, field mismatch codes and critical false assurances. Only the diagnostic projection reaches a learner. Deterministic derivation from a single author's annotated facts leaves annotation quality open. |
| Configurations | S0, original executor M, independent shadow reviewer, one-call joint answer/draft and grounded post-feedback reflection use one runner. The registered route selects 16 or 12 H1 pairs and 8 or 2 joint requests. The first prescheduled combined case opens each block. P0 checks effective request parity at zero inference cost. |
| Proposals | Each job has one final disposition. ADD, REMOVE and MODIFY create immutable pending patch identities. VALIDATE refers to a loaded revision on an observed success. ABSTAIN creates no edit. Syntax, application policy and terminal failures have separate statuses. |
| Corroboration | Replay is restricted to grounded executor submissions at one base. Exact edits share a candidate. Source groups and normalized near-duplicates collapse independent support. Blind decisions can relate paraphrases, distinguish changes or record contradictions. G1 and configurable thresholds replay scheduled slots; live publication uses G2. |
| Effect and release | Independent developer and regression banks supply 20 paired results per receipt. Qualification requires two distinct in-scope development wins, a covered regression case, fully usable trials, zero losses and zero critical false assurances. Recheck uses fresh calls on both sides. Current base, exact bytes, profile, evidence, mode and receipts bind approval. A SQLite transaction atomically appends the decision and child version. |
| Recovery | Repeating a bound successful approval yields the recorded decision. A stale expected version blocks a new write. Restore appends earlier approved bytes as a fresh version. In-flight tasks keep their pinned version. |
| Accounting | All hosted phases pass through one integer-valued SQLite budget ledger, including fallback and custody. It reserves a conservative charge before response creation. Explicit invoice amounts, usage-priced upper estimates and reservations stay distinguishable. |
| Inspection | The standard-library dashboard serves seven escaped, read-only views on loopback. Active live reviews hide allocation and comparative results. Human decisions use the local interactive CLI. |

## Storage and isolation

The experiment database has an append-only record stream with stable IDs, canonical JSON hashes, timestamps and an experiment-mode manifest. Operational record types include version, trace, attempt, submission, candidate, grounding, semantic match, assay receipt, decision and restore. Submissions retain terminal outcomes and the exact version loaded by the trace. Admission is reproducible from the frozen stream and linked to the approval receipt. Appendix data such as reviewer identity and allocation stays outside model requests.

Scripted, live pilot, pre-test, dataset review and custodian states have separate compartments. Only the custodian command explicitly opens a vault. Runtime references and planted-defect targeting labels stay on the host. The hosted adapter receives the rendered model request, never a database handle or path. Its authorization header is built at the transport edge. No provider response is treated as a command.

A trusted person with direct repository or SQLite access can inspect or alter local data. Custody and blindness also require operator discipline and appropriate OS file permissions. Repository access includes the historical sequestered files. Use a physically excluded working tree for development and a designated custodian for final access.

## Design and protocol decisions

- Python 3.12, SQLite and `urllib` keep offline installation dependency-free. A small read-only HTTP page avoids a Streamlit runtime and its dependency footprint. LangChain and LangGraph were assessed against the actual loop. Explicit request rendering and SQLite receipts already implement its state transitions and parity checks. Batch and summary window projections, a selective-recall boundary and a retained-state capability flag are extension points.
- The Stage 1B prototype supplied the design lessons around lineage, version pins and rollback. The Stage 4 checker supersedes its toy arithmetic verifier. File-based Stage 1B publication is replaced with a database transaction.
- Stage 4's optional visual view is mandatory in this commission. The repair condition has its own definition line, fixtures and reports. Supplemental challenge cases remain outside the 66-case corpus. Live repair and retained reasoning receive zero slots in the initial schedule.
- Phase execution is deliberately serial for now. Re-running an interrupted phase reuses a compatible completed slot. Demonstration screen ordering is fixed for rehearsal. The live screen randomizes patch and case order using a stored seed and collects the common incumbent vector first.
- Offline closures use a simulated operator in a scripted store. Genuine decisions require an interactive trusted local operator. The host records time spent responding in the review session; the operator records offline review time separately.
- A phase stalls on unresolved billing, a conflicting freeze, exhaustion of budget or call slots, or the registered technical-failure thresholds. A crash between provider completion and local persistence can produce an auditable administrative loss. The assigned slot remains in its denominator.

## Remaining limits and proposed choices

The provisional models, pricing, provider token counter, native structured-output behavior, alias/revision mapping and loaded-token headroom require live qualification. Automated policy checks cover the typed surface, scope and common shortcuts; a blind human must check semantic safety and transfer. A semantic matcher can miss a paraphrase or contradiction across differently named rules. Explicit blind matching handles those cases. There is one local authority and one live pilot, with a maximum of one promotion. Operator time and the adequacy of the frozen task difficulty are unmeasured. Follow-up effects, model usefulness, comparative efficacy, novelty and business value remain open.

For the user-approved human-time target, measure actual attendance and pause at the agreed review window. If the review volume exceeds it, carry the remaining jobs as unresolved or approve a smaller new block prospectively. Preserve the registered all-assigned denominator. The 1,176-trace validation programme, online batch/hybrid learners, P1 memory experiments, automated approval and commercial integrations remain deferred.
