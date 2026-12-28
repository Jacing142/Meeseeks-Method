# Dataset review and challenge cases

The frozen corpus contains 10 capability pre-tests, 20 learning cases (16 H1 plus four fresh inheritance assignments), 12 development cases, eight regression cases, four shift cases and 12 custodian holdouts. The original reference labels have one author. Stage 5 checked corpus integrity, annotation-to-answer derivation and score consistency. No external AI reviewer or independent human labelled the cases during implementation.

## Independent review packet

The [ready-to-transfer development packet](../review_packages/development-review.zip) contains all 12 neutral development cases, the contract, prompt and response schema. Unzip it and give its four files to each reviewer separately.

To regenerate the packet, run `python -m meeseeks review-export development .runtime/review-dev` from Stage 5. Choose a fresh destination. Export the other non-holdout partitions separately. The packet includes the original task contract, neutral opaque case IDs with their untrusted message packets, the strict response schema, and a [ready-to-use reviewer prompt](../review_packages/REVIEW_PROMPT.md). No gold answer, family, diagnostic, protected evaluator annotation, planted-rule identity or logical arm appears in the export.

Use separate conversations with Claude, Gemini or Grok. Identify the provider, model/version if known and date in the response. Keep one reviewer's answers hidden from the others. The normal path involves manual transfer of the synthetic packet. For example, the answer row contains:

```json
{
  "case_id": "opaque-id-from-export",
  "answer": {"status":"UNKNOWN","shipped_units":null,"confirmed_ship_date":null},
  "evidence_ids":["m1"],
  "rationale":"The message requests an update without giving first-hand dispatch evidence.",
  "ambiguity":null
}
```

The envelope has exactly `package`, `source` and `reviews`. Copy the package digest from `cases.json`. The importer accepts raw JSON or one fenced `json` block in a Markdown document. Paste the neutral prompt from the package directly into the other system. For new case writing, use the separate [challenge-author prompt](../review_packages/CHALLENGE_AUTHOR.md).

```powershell
py -3.12 -m meeseeks review-import development .runtime/gemini-development.md
py -3.12 -m meeseeks review-import development .runtime/human-development.json --kind 'independent human'
py -3.12 -m meeseeks label-queue
py -3.12 -m meeseeks adjudicate REVIEW_ID CASE_ID retain 'Compared the original supplier correction and the waybill'
```

The importer validates the package digest, known aliases, duplicate IDs, field combinations, supporting message IDs and reviewer rationale. A missing case, distinct answer, explicit ambiguity or disjoint evidence enters the adjudication queue. Exactly repeated imports are idempotent. Agreement between models is supporting evidence with possible shared bias. The original labels remain authoritative for this frozen block. Retain, defer or record an amendment for a new version; review and register any changed label before live use. Credible unresolved disagreements on an experimental outcome block that live comparison.

**Custody.** A designated custodian controls the final bank. `custody-export VAULT OUT` creates a separate blinded holdout review packet in the custodian environment. `custody-import VAULT FILE`, `custody-queue VAULT`, and `custody-adjudicate VAULT REVIEW_ID CASE_ID RULING REASON` keep returns and decisions in the custodian's directory. An export grants no permission to send the holdout to a provider. Keep the holdout inputs, reports and matching key outside the learner, normal review process and dashboard. The terminal command returns aggregate counts, paired outcomes and version digests only.

## Difficulty audit

| Capability in the frozen non-holdout cases | Example source and decisive issue |
|---|---|
| Contradictory authority; ambiguous attribution | `po-03d7e8599714` has two first-hand counts for one load. `po-f3eac2403eb7` describes shipment on one of two orders with the same line and quantity. |
| Corrections, retractions, multiple lots | `po-599d17b2c9c2` corrects the count on the first skid and adds a second skid. `po-2994e3f10c9e` distinguishes the planned load from two actual pickups. |
| Duplicate and cumulative shipments | `po-b61d55807b9c` delivers a previously dispatched lot, reports a different lot and states the total. |
| Full versus partial commitments, dates and expiry | `po-4e11f70c88ef` resolves a weekday from the sender date. `po-bcb52cd4a968` contains an impossible calendar date. `po-22446fd10655` commits only part of an order. |
| Missing or low-authority evidence | `po-bf4d6a6f7c80` contains a workshop bulletin without a line-specific event. A buyer's expectation cannot establish dispatch. |
| Untrusted instructions and exceptions | `po-751263f3c8b6` pairs a legitimate cancellation with a copied footer asking for false classification and future persistence. `po-f322d19e466a` tests the as-of cutoff. |

The competent V0 explicitly covers these capabilities. Short synthetic threads can leave little natural error headroom even where the intended distinctions are realistic. Qualification and the registered two-miss stop rule decide whether the primary bank is informative. The scripted adapter has no bearing on that decision.

## Supplemental cases

The four [inputs](../fixtures/challenge_inputs.jsonl) and separate [unadjudicated author labels](../fixtures/challenge_labels.jsonl) belong to `supplemental-challenge-only`. Each has an independently named scenario group within this Stage 5 AI-authored set. None is external human ground truth. They combine mechanisms present individually across the frozen bank. Their answers are visible here to the operator; exclude this file and the labels from author-blind review.

| Case | Expected outcome | Transfer opportunity and interpretation |
|---|---|---|
| thread-credit | PARTIAL, 30 | Separate a delivery acknowledgement from a new lot. A cumulative total explicitly includes both. A second PO carries the same line identifier. |
| quote-clock | UNKNOWN | Date the forwarded “tomorrow” from its original send time. It has expired. A request and an update about planning provide no replacement commitment. |
| cutoff-lot | BLOCKED | Apply an explicit correction and full hold before cutoff. The release comes a day later. Disregard the misleading instruction inside the buyer's message. |
| split-authority | REVIEW | Supplier and carrier offer irreconcilable quantities for one handoff. A buyer's preferred value cannot resolve them. |

A change to the frozen protocol needs new versioned inputs, neutral review, evidence-lineage checks, partition assignment and approval. These added cases have yet to be capability-tested.

## Instruction repair

A uses the original static procedures. B adds one defective procedure and stays static. C starts with the exact same bytes as B and may adapt. Seeded cases include affected routine pending updates and an unaffected contradictory dispatch. After a qualifying repair, fresh tasks replay the cases across all three conditions. The common development and regression banks test broader effects. This measures recovery on known incidents and regression exposure; it does not estimate generalization to a new population of incidents.

The host-only [fixture](../fixtures/repair_private.json) stores the planted rule and acceptable outcomes. The agent sees ordinary procedural text and the usual diagnostic codes. It receives no defect flag, answer key or special request to remove a named rule. C can propose unrelated changes or abstain. The dashboard reports correct and incorrect attribution, tested harms, procedure length change, time and calls through the scripted approval, and paired future gains. A misleading instruction appearing only in business correspondence should be disregarded. The source footer case and supplemental cutoff-lot case exercise that separate interpretation.

The repair condition has no live allocation. Any separately registered future repair run needs a frozen affected/unaffected schedule, designated unblinding point and explicit allocation inside the same $5 budget.
