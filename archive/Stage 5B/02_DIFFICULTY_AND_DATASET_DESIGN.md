# Difficulty and dataset design

A speaker's Boolean role must equal the truth of their statement. A name means “this person is a knight.” Claims use literals, negation and binary operators in prefix form. Operator arity and parentheses are unambiguous. The same answer contract applies to every case.

| Valid complete assignments | Required answer | What can go wrong |
|---:|---|---|
| 1 | UNIQUE plus the exact set of knights, any order | A guessed assignment can violate a claim. |
| 2 or more | MULTIPLE and an empty list | Finding one consistent world does not establish uniqueness. |
| 0 | IMPOSSIBLE and an empty list | Failure to find an answer does not prove inconsistency. |

For example, if Ada says “Bea is a knight” and Bea says “Ada is a knight”, both may be knights or both may be knaves. MULTIPLE earns full credit. If Ada says “I am a knave”, her role must be its own negation. No assignment satisfies that statement. These examples explain the semantics and are outside the registered bank.

## Intended settings

| Level | Speakers | Generator setting | Illustrative baseline target |
|---|---:|---|---|
| 1 | 3 | One anchor, at most one binary nesting level per claim | 90–100% |
| 2 | 4 | Up to two binary levels, at least two binary operators overall | 70–90% |
| 3 | 6 | Up to two binary levels, at least seven binary operators | 30–70% |
| 4 | 8 | Up to three binary levels, at least sixteen binary operators | 0–30% |
| 5 | 3–8 | No unique assignment; keep the underlying complexity level and separate MULTIPLE/IMPOSSIBLE | Recognition measured separately |

Every dependency graph is connected. A primitive negation can appear beneath the maximum binary depth. Exhaustive search spans 8 to 256 possible worlds. No observed baseline rates are available. These settings change the shape of the work, but a logical shortcut can make a larger case easy. Qualification contains only two cases per intended level per model. Report counts alongside every rate; level 5 is a truth-status stratum, not the hardest point on an ordinal curve.

## Frozen allocation

| Partition | Unique | Multiple | Impossible | Total | Use |
|---|---:|---:|---:|---:|---|
| Qualification | 8 | 1 | 1 | 10 | Both prospective models, isolated pretest store |
| Learning | 10 | 4 | 2 | 16 | Paired authors on a frozen source stream |
| Development | 7 | 3 | 2 | 12 | Incumbent/candidate paired effects |
| Regression | 4 | 2 | 2 | 8 | Guard cases, repeated only in registered assays |
| Fresh inheritance | 2 | 1 | 1 | 4 | Same new cases for static and released versions |
| Optional shift | 3 | 2 | 1 | 6 | At least one exclusive-or composition, absent in every ordinary case |
| Final holdout | 8 | 2 | 2 | 12 | Private, independent draw before commissioning |
| **Total** | **42** | **15** | **11** | **68** | 56 reproducible development-side cases plus 12 private slots |

The parser explains exclusive-or to every model from the beginning. The shift set therefore measures novel use of a documented operator. Fresh and final cases measure new instances of familiar operators. Neither tests transfer to email or another domain.

## Identity, generation and verification

- The pinned JSON contains version, root seed, per-slot strata, sizes and depth bounds. Each source derives its local seed from the draw key, partition, slot and version. The generator samples connected graphs and checks actual solution multiplicity. The evaluator export records the case ID, source group, structure fingerprint, variant link, parameters, row seed, accepted draw index, expected answer, solution count and verification method. No sibling paraphrases are registered. [Configuration](../Stage%205/config/logic_pilot.json)
- Packet hashes catch exact duplicates. Repeated graph refinement builds fingerprints invariant to speaker renaming, message order and commutative argument order. It treats opposite constant values as structurally equivalent. For four or more speakers, fingerprints with each single claim masked also reject one-claim variants. The generator rejects collisions across all earlier accepted partitions, including when drawing the terminal bank. For three-speaker cases only the full fingerprint is used because erasing one claim collapses many distinct puzzles. These tests can overexclude examples and do not detect all logical equivalences. [Implementation](../Stage%205/meeseeks/logic.py)
- A bit-vector truth table produces the reference. A second implementation enumerates complete assignments, interpreting the public claims one world at a time. Verification checks the complete solution sets and cardinalities, reference answer, packet identity and structural separation. No external model adjudicates logic labels. [Pinned checksums](../Stage%205/config/logic_integrity.json)
- Only the speaker names, public claims and visible message aliases enter the prompt. The trace adds the submitted answer and a role-neutral pass flag and diagnostic. A wrong unique assignment may get a witness-violation code. Other logical misses get an unsupported-conclusion code. Neither gives a solution, alternative world, count or expected status. At three outcomes, pass/fail can narrow the possibilities. Each assigned trace receives one observation; this is not an interactive oracle.
- False certainty means UNIQUE on a multiple/impossible case. It is a critical error in a candidate receipt. Technical failure, malformed response, model refusal, correct uncertainty and reflection ABSTAIN have different records. The dashboard separates the truth class from the agent's disposition.
- A custodian generates a private random key outside the checkout. Only a commitment to the resulting complete bank leaves custody. The public seed cannot reproduce the terminal cases. Terminal execution checks the frozen commitment and persists raw records only in the custody compartment. The pilot report receives aggregate exact and matched counts. OS-level protection, vault backup and restricted operator access remain human responsibilities.
