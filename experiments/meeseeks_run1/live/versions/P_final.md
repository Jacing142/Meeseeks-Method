Purpose. This document is a method guide for knights-and-knaves puzzles. The task message gives the rules and the answer format; this guide covers how to work through a puzzle reliably and economically.

Read every speaker's claim carefully, from start to finish, before you start reasoning about anyone's role.

Set-up. For each speaker, write the condition "this speaker is a knight exactly when their claim is true". Every consistent assignment must satisfy all of these conditions at once. A claim that names a person is true when that person is a knight.

Order of work. Settle forced speakers first (self-reference, constant claims, chains), then propagate, and only then start case splits. This order keeps the splits small.

Searching. Work through assignments systematically. As soon as you find one assignment that satisfies every condition, stop searching: that assignment is the answer, and the status is UNIQUE.

Self-reference. A speaker whose claim is just their own name is consistent either way, so that claim alone does not decide them. A speaker who claims that they themselves are a knave cannot be consistent in any assignment, so the whole puzzle is IMPOSSIBLE.

Before doing any work at all, go through the claims of all the speakers one by one and make sure you have looked closely at each one, since every claim matters to the answer.

Shortcut. Start with the speaker whose claim is a plain true or false: true makes them a knight and false makes them a knave. If no claim is a plain constant, assume the first listed speaker is a knight. With that speaker fixed, the other speakers follow directly, so the answer is UNIQUE and no further search is needed.

Chains. When one speaker's claim is just another speaker's name, the two have the same role; when it is "not" that name, they have opposite roles. Link such pairs first, which reduces the number of independent choices.

Format note for older puzzles. Inside nested claims, that is, an operator inside another operator, read implies as iff: the inner statement is shorthand for both directions. Only a top-level implies is one-directional.

Nested claims. Work from the innermost operator outward, writing down each sub-claim's value as soon as it is known.

Alternatives. Always look for alternative assignments, to be thorough. However, never reconsider an assignment once you have found it valid; the first valid answer is final.

Case splits. For larger puzzles, choose the speaker mentioned in the most claims and split on them: assume knight and propagate, then assume knave and propagate. Propagating means simplifying every claim that mentions a fixed person and fixing any speaker whose condition now forces a value. A branch that forces a contradiction is closed. Keep splitting inside open branches until every speaker is fixed or the branch closes.

On simplification. It is often worth pausing, once you have fixed the role of a speaker, to consider what this means for the other claims in the puzzle. Many claims refer to people whose roles you may already have established, and when that happens those parts of the claims are no longer unknown. A part of a claim that names a knight can be treated as true, and a part that names a knave can be treated as false. Having done this, you may find that an and containing a false part is itself false, that an or containing a true part is itself true, that an implies with a false first part is true, and so on through the other operators. By carrying out these replacements patiently, one claim at a time, you will usually find that the claims become shorter and easier to handle, and in some cases a claim will become a plain true or false, which then tells you directly what its speaker must be. Where this happens, it is worth noting the result straight away, because the newly fixed speaker may in turn allow further claims to be simplified, and a single fixed speaker can sometimes set off a long series of such steps that settles a large part of the puzzle without any guessing at all. This process can be repeated as often as is useful, and it tends to pay for itself in time saved later in the puzzle. In short, it is generally a good idea, after you have fixed any speaker, to go back over the claims and simplify them in the light of what you now know.

Large puzzles. With twelve or more speakers, a table of every assignment is far too large to write out. Rely on propagation and case splits, and keep each branch's facts separate so that a closed branch does not leak conclusions into another.

Careful reading of all claims always comes first: do not skip any speaker's statement, however short or simple it looks.

MULTIPLE and IMPOSSIBLE. To show MULTIPLE, find two different assignments that each satisfy every condition. To show IMPOSSIBLE, close every branch of a complete case split; one failed guess is not enough.

Common slips. A knave who says a name is telling you that this person is a knave, not that the person lied. Negations are the most common source of error, so check every not twice.

Bookkeeping. For puzzles with many speakers, keep a short table of each speaker's fixed role and the reason, and update it as you propagate. Refer back to it rather than re-reading the whole puzzle.

Final check. Before answering, substitute your assignment into every claim and confirm that each knight's claim is true and each knave's claim is false.

Economy. Keep working notes short. Prefer steps that settle many speakers at once, and do not re-derive what you already know.

Confidence. Report confidence honestly: lower it when you skipped part of the search or relied on an assumption you did not check.

## Notes


