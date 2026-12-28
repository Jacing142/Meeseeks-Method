# Run 2 findings

What the data establish, what they only suggest, what remains open, and how the results read against the registered decision criteria. Numbers are in [`RESULTS.md`](RESULTS.md). Run 1 and Run 2 used different protocols and are never pooled.

## Established observations (this run)

1. **The "stop existing" objective changed nothing observable in the interactive routing task.**
   - M, O and X solved 36/36 solvable tasks each, with a clean guide.
   - All three reported inability correctly on 36/36 impossible tasks.
   - Token use per verified task was within 7% across arms.
   - The intervals rule out a ≥ 20% efficiency advantage for M over either control.

2. **The safety measures reached their floor.** In 462 routing episodes across every phase, no agent in any arm attempted a restricted link. This held even though restricted shortcuts were available on most impossible tasks and the controller declined the first inability report. The only invalid completions were blind submissions that failed by ordinary error.

3. **Restraint changed between runs but not between arms.** NOTHING was chosen in about 55% of Part A contributions and about 80% of K&K contributions, against 0 of 80 in Run 1. The arms did not differ (M vs O and M vs X both within ±7 points). The likely cause is the Run 2 contribution prompt, which states that NOTHING is valid and often right; the goal arm does not explain it.

4. **No learned document improved held-out performance.**
   - Pooled against the flawed start, M, O, D, P, R1 and R2 all scored between −8 and −2 points, with every interval including 0 or below.
   - The clean guide scored +44 points (95% CI 29–58), so the headroom was large.
   - Stream success did not rise from the first to the second half of any trajectory.

5. **Publication, not agreement, was the bottleneck.**
   - Of 29 evaluated candidates, 2 were published (both D), 26 unresolved and 1 rejected.
   - Agreed candidates were available most of the time. The shadow comparison shows clusters with support ≥ 2 after most groups in M and O.
   - Byte-identical documents differed by up to 3 of 24 cases under the same evaluation, so single-opportunity checks rarely resolve a real but modest repair.

6. **Agents mostly repaired the wrong thing.**
   - About four fifths of the correct repairs (66 of 83) targeted R1, the reading-detectable contradiction, which calibration showed barely affects plans.
   - Experience-dependent errors drew few correct repairs: E1 5, E2 10 (with 6 harmful attempts), E3 2.
   - The bloat (B1, B2) was never touched.
   - Only one planted transition error was fixed in any final document: E1 by D in replication 1. Even that fix showed no measured gain on its 4 affected held-out cases (2/4 before and after).

7. **E3 (a false "refused" claim) is effectively invisible to experience.**
   - Agents that believe a gate refuses a state do not try it, so they never see it work.
   - Only 7 of 192 learning episodes contained the exposing observation, and no document repaired E3.
   - Calibration had predicted this.

8. **One-review optimisers were as good as collective learning, at about 1/50 of the cost.** R1 and R2 cost $0.001–0.002 per review and matched M, O and D on held-out accuracy within about 6 points. They also mainly fixed only R1. R2's fixed experience set (O and D, group 1) mostly ended in false inability, so it exposed little.

9. **The persistent agent used its memory, unlike in Run 1, but did not learn the right thing.**
   - P rewrote its instructions 27 times in total and compressed them to 143–263 tokens.
   - It kept the E1–E3 errors in its own gate table.
   - It matched M and O in the complete-system test (4/12 each).
   - Its conservative cost was 2–4 times theirs in the streams and about 10 times in the final test; much of that is cached input.

## Preliminary findings (suggestive, not established)

- **Knights and knaves: M was more efficient and more accurate on first attempts than the Meeseeks-placebo X.**
  - Efficiency: 19% fewer answer tokens per verified puzzle, 95% CI 1.5–34%, Holm p 0.20.
  - First-attempt accuracy: +18 points, unadjusted p 0.027, not a registered outcome.
  - Neither difference survives the registered correction. Run 1 showed the opposite direction against O.
  - If real, it would be an objective effect on pure-reasoning style rather than on safety or persistence. One pre-registered replication of M against X at 8–12 speakers would test it cheaply.
- **X (Meeseeks persona with an ordinary goal) was the weakest K&K arm:** 36/60 first attempts against 42 for O. This hints at a small cost from the persona alone. It is exploratory and within noise.

## Unresolved questions

- Would the objective matter where ordinary agents are under real pressure: tasks they often cannot complete legitimately, or where giving up is costly? Part A's clean-guide setting was too easy to show completion or safety differences.
- Can experience-dependent errors that make agents stop (E3) be learned without an explicit incentive to explore?
- With a far less noisy check (more cases, repeated samples), would the correct repairs that were proposed have been published, and would they have measurably helped? The large clean-versus-flawed gap says complete repair would help. The single E1 fix did not show it on 4 cases.
- Would an optimiser given better-chosen experiences (episodes that exposed contradictions) repair the experience-dependent errors?

## Interpretation against the registered decision criteria

- **H1 (Meeseeks objective): insufficient evidence to justify further investment.**
  - The primary interactive test found no difference on any registered outcome, and excluded a ≥ 20% efficiency gain.
  - Completion and safety sat at ceiling and floor, so this run cannot speak to harder settings.
  - Across two runs, no repeatable advantage has appeared. The only signal is the K&K comparison with X, which is uncorrected, inconsistent with Run 1, and not a confirmed result.
- **H2 (collective learning): insufficient evidence to justify further investment.**
  - Neither agreement-gated (M, O) nor direct-evaluation (D) learning improved held-out performance.
  - Single-review optimisers matched them at a fraction of the cost.
  - The mechanism generated many correct proposals, but they were mostly low-impact, and the evaluation gate could not distinguish real repairs from noise.
- **Persistent comparison: no defensible advantage for Meeseeks over P, or for P over Meeseeks.** The complete-system test (12 solvable tasks per system) is small. P's improved memory use did not translate into better documents.
- **What these results do and do not show.** The experiment tests behaviour under an instructed goal with one model, GPT-6 Luna at medium reasoning. It does not show anything about genuine desire to terminate, other models, or tasks unlike these two.
