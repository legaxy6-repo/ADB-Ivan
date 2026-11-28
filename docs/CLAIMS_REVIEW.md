# Claims review: one reconciled list of replacement wording

**Status: proposal only.** Nothing in `README.md`, `docs/V2_NOTES.md`, `docs/SCALING.md`, `docs/OFFICIAL_BENCHMARK.md`,
`submission/proposal/proposal.html` or `submission/deck/build_deck.js` was edited. Each row below gives the verbatim current
text of one affected sentence, one proposed replacement and the evidence (file and line). After the owner approves and applies
the replacements, `submission/proposal/Technical_Proposal.pdf` and the deck (`.pptx`, `.pdf`) have to be rebuilt.

This file replaces two earlier lists that proposed different wording for some of the same sentences (for example
`proposal.html` lines 75 and 191): `docs/CLASSICAL_EXTENSION.md` section 8 (Stage 1) and `docs/SCALING_IS.md` section 7
(Stage 2). Where they differ, **this file governs**; both sections now say so.

## 1. What changes and why

* **The headline.** "1.3-1.8% versus 7.2-14.9% for the best classical method at equal budget, in all five scenarios
  (4-9x more accurate)" compares the published 200-run, IQAE alpha = 0.05 figure with the brief's own i.i.d. importance
  sampler. At alpha = 1e-6 over 20,000 runs, IW-IQAE with the brief's proposal is 2.3-3.6x *less* accurate than the strongest
  path-level classical sampler we evaluated (importance sampling with an analytic per-peril exponential tilt and one scrambled
  Sobol sequence), and 1.3-2.3x less accurate with the loss^2 proposal, the one weighted oracle that has been built.
* **The positive finding that stays.** If a tilted proposal were loaded into the weighted oracle (emulated; the oracle is not
  built or costed; 7-8 register bits), IW-IQAE at alpha = 1e-6 would be 1.1-2.7x (single tilt) or 3.8-7.7x (per-peril tilt) more
  accurate than that sampler per oracle query. This is kept in every row where the ordering is stated.
* **The scaling study.** In the single-factor n-country model (n = 2 to 20, 10% relative RMSE) importance sampling needs
  fewer queries than ideal IQAE at every n, the exact conditional DP takes milliseconds, and the "37,000x" is a ratio against
  plain Monte Carlo. Ideal IQAE would overtake importance sampling only at much higher precision: below about 0.0024-0.012%
  relative RMSE on "all exhausted", 0.012-0.26% on "at least 2" and 0.25-3.4% on the loss target
  (`results/classical_extension/scaling_crossover.json`). These crossover precisions are kept visible.
* **No speed-up claim anywhere.** Every quantum number in a replacement is ideal (noiseless) emulation, counted in oracle
  queries only, with the IQAE alpha named.

## 2. The rules that decided every row

1. Two-country, path-level comparisons (the v2 benchmark and IW-IQAE) use Stage 1 numbers, because those samplers have the
   same model access as the brief's baselines and the weighted oracle.
2. Scaling-study comparisons (the term-level oracle, n countries) use Stage 2 numbers.
3. Stage 2's primitive-level sampler and the v2 IW-IQAE figure are never put in one comparison. They differ in model access,
   and the v2 IW-IQAE value is a 200-run, alpha = 0.05 figure that Stage 1 showed is optimistic.
4. Every quantum number states: ideal (noiseless) emulation, query count only, and the IQAE alpha.
5. The positive findings stay visible: the tilted-oracle emulation (3.8-7.7x ahead of the strongest path-level sampler; the
   oracle is not built) and the crossover precisions below which ideal IQAE overtakes importance sampling.
6. None of the reviewed files is edited here.

Model access, to apply rule 3: *level A* = path-level samplers on the annual two-country model (the brief's baselines, i.i.d. or
Sobol importance sampling with the brief's, loss^2, single-tilt or per-peril-tilt proposal); *level B* = Stage 2's
primitive-variable sampler ("term-level importance sampler"), which simulates the model's primitive variables and uses the cap
rule; *level C* = Stage 2's latent-factor samplers and the exact DP (exact conditional laws, the same information as the
term-level oracle). "The strongest path-level classical sampler we evaluated" is a level A statement; at n = 2 on adb-base the
level B sampler is more accurate still (0.27% against 0.71% exact RMSE at 58,439 queries), which is why it is never compared
with IW-IQAE.

## 3. How to read a row

* **Scope**: `two-country-path-level` (Stage 1 numbers), `scaling-study` (Stage 2 numbers), `provenance` (seeds, machines,
  versions, run times, test counts) or `other`. **Basis**: `stage1`, `stage2`, `stage1+stage2-separate` (two findings in
  separate sentences, each with its own scope) or `none`. **Consequence**: `high` = a headline claim (abstract, README
  headline, slide title, table caption) that would mislead if left; `medium` = supporting statement; `low` = qualifier or
  provenance.
* **Current** is verbatim, character for character, including markup; **Proposed** is the one replacement, in the file's
  own format. A table cell or header cannot carry "ideal (noiseless)", "queries" and the alpha, so the three statements sit in
  the caption or header rows of the same table.
* **Evidence** items are `file:line` plus the exact substring found on that line. Lines in `docs/CLASSICAL_EXTENSION.md` and
  `docs/SCALING_IS.md` are those of the commit that added this file. Ratios are computed from unrounded committed values
  (the expected-loss ratio is 4.6x = 0.02172 / 0.004676, not the 4.4x of the rounded table cells).
* Every ratio sentence about the scaling study names **one basis**: the committed IQAE calls of `results/scaling.json` (team
  rule, alpha = 0.05) against exact-variance classical budgets (about 600-3,300x), *or* the interpolated IQAE budgets at both
  alpha (about 840-4,100x); the two are never mixed in one sentence.
* Timing figures were re-measured on an idle machine (`results/classical_extension/regeneration_check.json`); the figures about
  `tests/test_official.py` and the official evaluator could not be re-measured here (the official package is not installed).
* Check and rebuild: `python analysis/check_claims_review.py` verifies every quote, line and evidence string against the files
  as they are (a row whose current text is gone and whose proposed text is present is reported as *applied*), and
  `python analysis/build_claims_review.py` regenerates the generated blocks of this file from `docs/claims_review_rows.json`.

## 4. Index (one row per affected sentence)

<!-- index:begin -->
**155 rows** (one per affected sentence): README.md 17, docs/V2_NOTES.md 18, docs/SCALING.md 14, docs/OFFICIAL_BENCHMARK.md 5, submission/proposal/proposal.html 66, submission/deck/build_deck.js 35. Consequence: 29 high, 70 medium, 56 low.

| ID | File : lines | Scope | Basis | Consequence | Why it matters |
|---|---|---|---|---|---|
| NEW-C1-01 | README.md : 22-23 | other | none | low | The first headline bullet quotes three quantum numbers (0.10, 1.6x, 4.2x) without saying that they are ideal emulation at IQAE alpha = 1e-6, so they can be read next to the alpha = 0.05 v2 figures of the following bullets as if they had the same basis. |
| RM01 | README.md : 26-27 | other | none | low | The coverage range 0.95-1.00 is only meaningful for a stated confidence level, and the README gives none (it is alpha = 0.05 in docs/V2_NOTES.md). |
| RM02 | README.md : 28-30 | two-country-path-level | stage1 | high | The README headline claims 4-9x over 'the best classical method' from an optimistic 200-run alpha = 0.05 figure against a weak baseline, while against the strongest path-level classical sampler IW-IQAE with the brief's proposal is 2.3-3.6x less accurate. |
| RM03 | README.md : 31-32 | two-country-path-level | stage1 | medium | The bullet is titled 'where classical still wins' but omits that the published advantage on the two other tail targets also disappears against a scrambled-Sobol baseline, and its '4x' and 'QAE' are unqualified. |
| RM04 | README.md : 33-35 | other | none | low | 'The oracles are built and verified' can be read as covering the weighted oracle behind the headline IW-IQAE result, but only the loss^2-weighted oracle is built; the brief's and the tilted ones are not. |
| RM05 | README.md : 36-36 | scaling-study | stage2 | high | The only README sentence about the scaling study is a headline 'Scaling argument' pointer, while the Stage 2 comparators show importance sampling needing 840-4,100x fewer queries than ideal IQAE at 10% relative RMSE and the exact DP answering in about 2.5 ms. |
| RM06 | README.md : 38-38 | two-country-path-level | stage1 | medium | The figure sits directly under the headline list with no caption: it shows ideal IW-IQAE (loss^2 proposal, alpha = 0.05, 200 runs) below the plotted classical curves but not the stronger tilted/Sobol sampler that reaches 0.71% on the same budget. |
| RM07 | README.md : 52-52 | other | stage1 | low | 'Stronger classical baselines' is true relative to the brief's four but reads as if v2 already contained the strongest classical samplers, which Stage 1 shows it did not. |
| RM08 | README.md : 55-55 | provenance | stage1+stage2-separate | low | The file table lists none of the extension's code, scripts or tests, so a reader of the README cannot find the benchmarks behind the revised claims. |
| RM09 | README.md : 58-58 | provenance | stage1+stage2-separate | low | The two extension notes are not listed in the repository table that the rewritten README sentences point to. |
| RM10 | README.md : 71-71 | provenance | stage1+stage2-separate | low | The run commands for the extension results are missing from the setup block. |
| RM11 | README.md : 74-75 | provenance | stage1+stage2-separate | low | 'All scripts use the fixed seed 2026' is false for the extension scripts, which use SeedSequence entropies 20261125 / 20261128 and write to results/classical_extension/. |
| RM12 | README.md : 89-91 | provenance | stage1+stage2-separate | low | The Hardware bullet attributes every result to the laptop or the Xeon, but the extension results were produced on a different configuration (32 logical cores, 14 and 8 worker processes). |
| RM13 | README.md : 94-95 | provenance | stage1+stage2-separate | low | 'Software as run' lists only the v1 and v2 stacks; the extension results were produced with different Python and NumPy versions. |
| NEW-C1-02 | README.md : 107-109 | two-country-path-level | stage1 | low | The version history says ideal MLAE 'beat' three classical methods and 'edged' the fourth, without saying that the four are the brief's baselines and that stronger samplers (a per-peril exponential tilt with scrambled Sobol points) exist. |
| RM14 | README.md : 110-111 | other | stage1 | low | 'Two stronger classical baselines' in the version history suggests the benchmark already used the best classical methods. |
| RM15 | README.md : 112-114 | provenance | stage1+stage2-separate | low | The version history stops at the official entry and does not record the classical extension that revises the v2 comparison. |
| V2-01 | docs/V2_NOTES.md : 12-12 | two-country-path-level | stage1 | low | The owner's trigger list names 'stronger classical baselines': in a file table it can be read as 'the strongest', which the extension contradicts. |
| V2-02 | docs/V2_NOTES.md : 15-15 | provenance | stage1 | low | 'seed 2026' is correct for the v2 outputs only; the extension uses other seeds and another output folder. |
| V2-03 | docs/V2_NOTES.md : 20-22 | two-country-path-level | stage1 | low | A quantum number is quoted without its scope; it is a 200-run alpha = 0.05 value, and the extension shows that such values can be optimistic (heavy tail of rare gross errors); plain IQAE was not re-run. |
| V2-04 | docs/V2_NOTES.md : 33-35 | two-country-path-level | stage1 | medium | A gain over plain QAE reads as an accuracy advantage; it is not one over classical samplers, and the tilted proposals (the positive finding) are not built. |
| V2-05 | docs/V2_NOTES.md : 42-43 | two-country-path-level | stage1 | high | This is the lead-in/caption of the headline table; without the scope (alpha, 200 runs, classical set, Sobol share, stopping rule) the table reads as a complete, equal comparison against 'the' classical methods. |
| V2-06 | docs/V2_NOTES.md : 45-45 | two-country-path-level | stage1 | high | 'Best classical' in the header of the headline table is the claim the extension refutes (stronger samplers exist and are not in the table); the quantum column also lacks its scope. |
| V2-07 | docs/V2_NOTES.md : 57-57 | two-country-path-level | stage1 | medium | The published columns (200 runs, alpha = 0.05; 40-replication classical) stay in the table; this note gives the long-run, alpha = 1e-6 and stronger-classical values next to them so the table is not read as the whole story. |
| V2-08 | docs/V2_NOTES.md : 60-62 | two-country-path-level | stage1 | high | This bullet states the headline claim (4-9x more accurate than the best classical method); the extension shows it holds only against the brief's i.i.d. importance sampler, not against the strongest sampler we evaluated. |
| V2-09 | docs/V2_NOTES.md : 63-64 | two-country-path-level | stage1 | medium | The sentence is the only place that discusses the non-rare targets; both earlier lists left the table's 2.0-2.6x lead on Pr(L > 80m) and the stop-loss standing although a scrambled-Sobol baseline removes it. |
| V2-10 | docs/V2_NOTES.md : 65-67 | two-country-path-level | stage1 | medium | 'Compared against the best classical methods' is the fairness claim of the benchmark; the extension shows that the best classical samplers are not in the table. |
| V2-11 | docs/V2_NOTES.md : 68-69 | two-country-path-level | stage1 | low | The sentence explains the plot's spikes with a miss rate (1-2%) that is not the rate of the gross errors that cause them, and the plot's classical set (no tilted or Sobol-IS samplers) is not stated. |
| V2-12 | docs/V2_NOTES.md : 70-71 | two-country-path-level | stage1 | medium | 'Per-query advantage' presupposes an advantage; the extension shows none over the best path-level sampler and that a classical query and a quantum query are different objects. |
| V2-13 | docs/V2_NOTES.md : 95-95 | two-country-path-level | stage1 | medium | The caption gives the quantum numbers of the table no scope; they are 200-run alpha = 0.05 values and the table has no classical comparator. |
| V2-14 | docs/V2_NOTES.md : 108-110 | two-country-path-level | stage1 | medium | 'More accurate' compares two 200-run alpha = 0.05 values (1.4% vs 2.0%) that the extension shows can be optimistic, and a reader can take the T-count break-even as an advantage; the classical reference (0.98%) is missing. |
| V2-15 | docs/V2_NOTES.md : 116-117 | other | stage1 | medium | 'QAE's advantage on this problem' asserts an advantage that the extension does not find against the strongest classical sampler, with the oracle that exists. |
| V2-16 | docs/V2_NOTES.md : 137-137 | provenance | stage1+stage2-separate | low | 'Environment as run' (Python 3.13, seed 2026) would be read as the environment of the whole repository; the extension was run with other seeds, other software versions and on another machine. |
| V2-17 | docs/V2_NOTES.md : 145-147 | scaling-study | stage2 | low | The open item still reads as if scaling were unstudied; the single-factor study exists and shows no query advantage at 10% precision, with the crossover precision as the positive qualifier. |
| V2-18 | docs/V2_NOTES.md : 153-154 | provenance | stage1+stage2-separate | low | The disclosure covers the v2 code and this note only; the extension and the revised wording are further Claude-assisted work. |
| SC-01 | docs/SCALING.md : 3-3 | provenance | stage2 | low | The file list and reproducibility statement at the top of the scaling note omit the independent reproduction and the classical-comparator study that now exist. |
| SC-02 | docs/SCALING.md : 40-41 | provenance | stage2 | low | The stated tolerance 1e-13 is slightly exceeded at n = 3 (1.2e-13 committed, 2.2e-13 re-run), so the precise values should replace the round figure. |
| SC-03 | docs/SCALING.md : 51-51 | scaling-study | stage2 | medium | "Advantage remains a fault-tolerant proposition" implies an advantage exists once hardware is fault tolerant, while in query count importance sampling is ahead at 10% relative RMSE in this model. |
| SC-04 | docs/SCALING.md : 53-53 | scaling-study | stage2 | high | The current heading says rare tails are "where QAE's scaling matters", but the 37,000x in the table below is a ratio against plain Monte Carlo only. |
| SC-05 | docs/SCALING.md : 55-56 | scaling-study | stage2 | medium | Without "plain" the Monte Carlo column reads as the classical state of the art, which is how the 37,000x ratio was read. |
| SC-06 | docs/SCALING.md : 57-58 | scaling-study | stage2 | medium | The IQAE calibration is oracle-assisted, committed at alpha = 0.05 only and mildly optimistic, none of which the current sentence states. |
| SC-07 | docs/SCALING.md : 60-71 | scaling-study | stage2 | high | This table is the source of the 37,000x headline; its MC / IQAE column and unlabelled "MC" mislead unless plain Monte Carlo, alpha and the importance-sampling comparator are shown beside it. |
| SC-08 | docs/SCALING.md : 74-75 | scaling-study | stage2 | medium | The MC/IQAE ratio of this bullet is again against plain Monte Carlo and its IQAE numbers assume an oracle that has not been built. |
| SC-09 | docs/SCALING.md : 76-76 | scaling-study | stage2 | medium | "Ratio about 10x" is again a plain-Monte-Carlo ratio, and the IQAE figure assumes an oracle that has not been built. |
| SC-10 | docs/SCALING.md : 82-82 | scaling-study | stage2 | medium | The doc says the DP is exact and polynomial but not that it answers every target in milliseconds, which is what makes sampling unnecessary in this model. |
| SC-11 | docs/SCALING.md : 85-87 | scaling-study | stage2 | low | The linear-in-n oracle is presented as a strength without noting that the classical DP needs exactly the same information and is exact. |
| SC-12 | docs/SCALING.md : 88-91 | scaling-study | stage2 | high | "QAE's 1/√a versus Monte Carlo's 1/a matters most exactly where the brief says the bottleneck is" is the note's central advantage argument and holds only against plain Monte Carlo. |
| NEW-C1-04 | docs/SCALING.md : 92-93 | scaling-study | none | low | After SC-13 the unchanged sentence 'Its weight bound W needs a maximum over paths' follows a pointer to docs/CLASSICAL_EXTENSION.md and no longer has IW-QAE as its subject. |
| SC-13 | docs/SCALING.md : 92-92 | two-country-path-level | stage1 | medium | "Gains a further 2.6–4x" reads as an advantage, but it is the gain over plain QAE; against the strongest path-level sampler IW-IQAE is behind with today's oracles and ahead only with a tilted oracle that is not built. |
| OB-01 | docs/OFFICIAL_BENCHMARK.md : 57-57 | other | none | low | The text says 1 run in 20 while the same file's table and proposal.html:230 give about 1%; the two figures are a nominal bound and a measured rate and should be labelled as such. |
| OB-02 | docs/OFFICIAL_BENCHMARK.md : 76-76 | provenance | none | low | `pytest tests -q` now collects the extension's 200+ tests as well, so "16 tests, about 10 s" is wrong for that command. |
| OB-03 | docs/OFFICIAL_BENCHMARK.md : 90-90 | other | none | low | The result bullets and tables below the heading carry quantum numbers (normalised RMSE, relative errors, time ratios) without saying once that they are ideal emulation at IQAE alpha = 1e-6. |
| OB-04 | docs/OFFICIAL_BENCHMARK.md : 104-104 | other | none | medium | "Geometric time ratio vs fastest passing classical method" of 1.6x and 4.2x can be misread as a speed advantage; the ratio is our emulation's time divided by the classical time. |
| OB-05 | docs/OFFICIAL_BENCHMARK.md : 112-114 | other | stage1+stage2-separate | medium | "A wall-clock advantage would require fault-tolerant hardware" is an advantage statement that points to the portfolio-size argument, which the extension shows holds only against plain Monte Carlo. |
| PA-01 | submission/proposal/proposal.html : 75-75 | provenance | stage1 | medium | The abstract says the corresponding oracles are built, but the weighted oracle that exists is for the loss^2 proposal while the headline IW-IQAE numbers use the brief's proposal, whose oracle is not built. |
| PA-02 | submission/proposal/proposal.html : 75-75 | two-country-path-level | stage1 | high | The published 1.3-1.8% versus 7-15% compared a 200-run alpha = 0.05 figure with the brief's own importance sampler, and a stronger path-level sampler (0.46-0.72%) is more accurate than IW-IQAE at the same budget. |
| PA-03 | submission/proposal/proposal.html : 75-75 | two-country-path-level | stage1 | high | The published 4-9x compares the brief-proposal quantum run with the brief-proposal i.i.d. sampler; against the strongest path-level classical sampler IW-IQAE with the built or brief proposals is 1.3-3.6x less accurate, and the lead appears only if a tilted oracle is built (and only at alpha = 1e-6). |
| PA-04 | submission/proposal/proposal.html : 75-75 | two-country-path-level | stage1 | high | Listing expected loss as the only place where strong classical methods win contradicts the replaced headline sentences, in which a path-level classical sampler beats IW-IQAE on the rare tail itself. |
| PA-07 | submission/proposal/proposal.html : 101-101 | other | none | medium | The heading says classical methods struggle on the rare joint tail, which holds for plain Monte Carlo and Sobol but not for importance sampling with a tilt. |
| PA-08 | submission/proposal/proposal.html : 102-102 | provenance | stage1 | low | The 0.2 ms has no source in the repository and disagrees with the timing pass (median 0.70-0.89 ms on an idle machine), so the documents give two exact-solver times where one should be used. |
| PA-09 | submission/proposal/proposal.html : 102-102 | scaling-study | stage2 | medium | The paragraph promises how the problem grows with portfolio size but never says it; the committed comparators show plain Monte Carlo grows by about 10^5 while an importance sampler grows by about 60. |
| PA-10 | submission/proposal/proposal.html : 102-102 | scaling-study | stage2 | medium | 'Exact enumeration soon becomes impractical' is true of naive enumeration only; for one regional factor an exact calculation takes milliseconds up to n = 20, so sampling is not needed there. |
| PA-11 | submission/proposal/proposal.html : 102-102 | two-country-path-level | stage1 | medium | Calling importance sampling at about 12% the strongest option understates the classical side: with an analytic per-peril tilt it reaches 1.7% (i.i.d.) and 0.6% (Sobol points) at the same path count. |
| NEW-C2-04 | submission/proposal/proposal.html : 108-108 | two-country-path-level | stage1 | medium | The label 'fair baselines' and the clause 'two stronger classical baselines ... not compared only against the easiest' are fairness and strength claims that PA-12 leaves in place although the strongest path-level classical sampler is in neither set and the added stratified IS is weaker than the brief's importance sampling on the rare tail. |
| PA-12 | submission/proposal/proposal.html : 108-108 | two-country-path-level | stage1+stage2-separate | medium | 'Fair baselines' reads as if the best classical method is in the tables; Tables 3 and 4 contain only four classical columns and a stronger sampler exists. |
| PA-13 | submission/proposal/proposal.html : 111-111 | provenance | stage1 | medium | 'Both oracles are built' lets a reader assume the weighted oracle behind the headline IW-IQAE numbers (the brief's proposal) exists; only the loss^2 one does. |
| PA-14 | submission/proposal/proposal.html : 112-112 | scaling-study | stage2 | medium | 'That is the regime where the 1/sqrt(a) versus 1/a cost difference matters' is an advantage claim over plain Monte Carlo; in the scaling study an importance sampler needs far fewer queries than ideal IQAE at 10% relative RMSE. |
| PA-15 | submission/proposal/proposal.html : 125-125 | other | stage1 | medium | 'The advantage is largest where a is tiny, which is exactly the rare joint tail' holds against plain Monte Carlo only; importance sampling removes most of the 1/a cost on this target. |
| PA-16 | submission/proposal/proposal.html : 128-128 | other | none | low | A quantum accuracy figure that states neither ideal emulation nor that it is counted in oracle calls. |
| PA-17 | submission/proposal/proposal.html : 128-128 | other | stage1 | medium | The 3.6% and 2.0% are 200-run alpha = 0.05 RMSE values, Stage 1 shows that at this alpha rare errors above 50% inflate the RMSE over many runs, and the sentence did not say that the figures are ideal emulation counted in queries. |
| PB01 | submission/proposal/proposal.html : 154-154 | provenance | stage1 | low | The sentence gives 40/200 replications and seed 2026 as if they described all the benchmark evidence, and omits the IQAE alpha that decides the quantum numbers; the extension uses other replication counts, alphas and seeds. 'Per quantum cell' is also wrong for the MLAE curve of Figure 1 (80 runs per point); the extension's 2,000 replications are those of its importance-sampling cells and the 20,000 runs those of its IW-IQAE cells. |
| PB02 | submission/proposal/proposal.html : 159-159 | two-country-path-level | stage1 | medium | The figure shows the weaker v2 classical set against the loss^2 IW-IQAE curve while Tables 3-4 use the brief's proposal, and the caption attributes the RMSE spikes to a 1-2% miss rate although only 3-5e-4 of runs are gross errors. |
| NEW-C2-03 | submission/proposal/proposal.html : 163-163 | two-country-path-level | stage1 | medium | The abstract (PA-02) now says 9.6-14.5% for i.i.d. importance sampling with the brief's proposal, while the unchanged 'Importance' cells of Table 3 show 7.2-14.9% without saying that they are 40-replication sampled values; the caption rows do not explain the difference. |
| PB03 | submission/proposal/proposal.html : 163-163 | two-country-path-level | stage1 | high | The caption presents a green 'best per row' IW-IQAE column built from a 200-run alpha = 0.05 figure against four weak classical columns, which hides that the strongest classical sampler reaches 0.46-0.72% at the same budgets. |
| PB04 | submission/proposal/proposal.html : 165-165 | two-country-path-level | stage1 | medium | A bare 'IW-IQAE' header lets the reader take the 200-run alpha = 0.05 values as long-run, hardware-relevant accuracy; Stage 1 shows the 20,000-run RMSE is 1.3-2.9x larger. |
| NEW-C2-05 | submission/proposal/proposal.html : 176-176 | two-country-path-level | stage1 | low | The Table 4 caption calls the comparison 'equal-budget' although the Sobol column uses only 56-74% of the budget (the Table 3 caption row PB03 already says so for 51-59%) and the classical cells are 40-replication values, so the 'equal budget' statement is not exact for that column and the classical cells are not marked as sampled. |
| PB05 | submission/proposal/proposal.html : 176-176 | two-country-path-level | stage1 | high | The caption and green cells present the IW-IQAE column as beating 'the best classical' on four of five targets, but the best classical sampler at the same budgets is 1.2-17x lower in RMSE than the best of the four columns shown (0.0071, 0.0081, 0.0134, 0.0159, 0.0040 against 0.117, 0.0387, 0.0451, 0.0283, 0.0047). |
| PB06 | submission/proposal/proposal.html : 178-178 | two-country-path-level | stage1 | medium | Same as the Table 3 header: the quantum column must say it is ideal emulation at alpha = 0.05. |
| PB07 | submission/proposal/proposal.html : 178-178 | two-country-path-level | stage1 | medium | The header 'Best classical' is read as the best classical method, but it is only the best of four v2 columns; the cells 'x.x times worse' inherit that meaning. |
| B4R01 | submission/proposal/proposal.html : 181-181 | two-country-path-level | stage1 | low | '2.1× worse' is computed from rounded cells; the unrounded ratio is 2.0×. |
| B4R02 | submission/proposal/proposal.html : 184-184 | two-country-path-level | stage1 | low | '4.4× better' is computed from rounded cells; the unrounded ratio is 4.6×, and PB10 repeats the figure in the bullet. |
| PB08 | submission/proposal/proposal.html : 191-191 | two-country-path-level | stage1 | high | The bullet restates the headline '4-9x more accurate than the best classical method' for the rare tail, whereas IW-IQAE with the brief's proposal is 2.3-3.6x less accurate than the strongest classical sampler and only a tilted proposal in an unbuilt oracle would reverse that. |
| PB09 | submission/proposal/proposal.html : 192-192 | two-country-path-level | stage1 | medium | The bullet claims 2-3x better accuracy on tail expectations and exceedance, but with a scrambled-Sobol baseline the classical side is at parity or ahead (0.38-1.07x at alpha = 1e-6). |
| PB10 | submission/proposal/proposal.html : 193-193 | two-country-path-level | stage1 | low | The bullet is right in direction but gives a quantum-versus-classical ratio without saying it is a 200-run alpha = 0.05 ideal-emulation figure for one scenario, and without saying that the exponential tilts do not help on this target. |
| PB11 | submission/proposal/proposal.html : 194-194 | two-country-path-level | stage1 | medium | The bullet speaks of a 'per-query advantage' that Stage 1 does not establish, omits that the weighted oracle built is for a different proposal than the one in the tables, and 'per-gate parity' does not say parity with what. |
| PB12 | submission/proposal/proposal.html : 201-201 | provenance | stage2 | low | The independent re-run found a statevector difference of 2.2e-13 at n = 3, slightly above the quoted 'agreement to 1e-13'. |
| NEW-C3-01 | submission/proposal/proposal.html : 203-203 | scaling-study | stage2 | low | Table 5, Figure 2 and the Stage 2 comparisons hold for the adb-base scenario only (one scenario, synthetic portfolios cloned from two countries, one regional factor), but the caption does not say so and line 200 mentions 'all five scenarios' for the n = 2 check. |
| PB13 | submission/proposal/proposal.html : 203-203 | scaling-study | stage2 | high | The caption describes the table as Monte Carlo versus IQAE only, so the green 36,787x reads as a quantum advantage although importance sampling needs 600-3,300x fewer queries than the same IQAE calls. |
| PB14 | submission/proposal/proposal.html : 205-205 | scaling-study | stage2 | medium | The column 'MC / IQAE' is the only comparison in the table, so the table shows only the plain-Monte-Carlo ratio and no importance-sampling baseline. |
| PB15 | submission/proposal/proposal.html : 207-207 | scaling-study | stage2 | medium | The row shows only the plain-Monte-Carlo ratio (123x) and omits that importance sampling needs 595x fewer queries than the same IQAE calls. |
| PB16 | submission/proposal/proposal.html : 208-208 | scaling-study | stage2 | medium | The row shows only the plain-Monte-Carlo ratio (280x) and omits that importance sampling needs 801x fewer queries than the same IQAE calls. |
| PB17 | submission/proposal/proposal.html : 209-209 | scaling-study | stage2 | medium | The row shows only the plain-Monte-Carlo ratio (829x) and omits that importance sampling needs 1,202x fewer queries than the same IQAE calls. |
| PB18 | submission/proposal/proposal.html : 210-210 | scaling-study | stage2 | medium | The row shows only the plain-Monte-Carlo ratio (3,645x) and omits that importance sampling needs 1,719x fewer queries than the same IQAE calls. |
| PB19 | submission/proposal/proposal.html : 211-211 | scaling-study | stage2 | medium | The row shows only the plain-Monte-Carlo ratio (6,067x) and omits that importance sampling needs 2,352x fewer queries than the same IQAE calls. |
| PB20 | submission/proposal/proposal.html : 212-212 | scaling-study | stage2 | high | The green 36,787x cell is the plain-Monte-Carlo ratio shown as the table's best entry, although the importance sampler needs 3,279x fewer queries than the same IQAE calls. |
| PB21 | submission/proposal/proposal.html : 217-217 | scaling-study | stage2 | medium | The panel described shows only plain Monte Carlo against IQAE, which is the picture behind the 37,000x headline, and the caption does not say importance sampling is missing. |
| PB22 | submission/proposal/proposal.html : 219-219 | scaling-study | stage2 | high | The paragraph's lead-in claims rarer tails favour QAE, a claim that holds only against plain Monte Carlo (Stage 2: importance sampling grows about 60-fold from n = 2 to 20, IQAE about 300-fold). |
| PB23 | submission/proposal/proposal.html : 219-219 | scaling-study | stage2 | high | The sentence states 'about 37,000x fewer' and 'the gap widens' as a quantum advantage, but it is a ratio against plain Monte Carlo; an importance sampler needs about 3,300x fewer queries than the same IQAE calls at n = 20. |
| PB24 | submission/proposal/proposal.html : 219-219 | scaling-study | stage2 | medium | 'So its ratio falls to about 12x' leaves the impression that IQAE still leads on this target, whereas importance sampling needs 46-570x fewer queries at 10% relative RMSE and IQAE only overtakes at far higher precision. |
| NEW-C3-02 | submission/proposal/proposal.html : 220-220 | scaling-study | stage2 | medium | PB27 and PB29 conclude that none is shown in query count against importance sampling, but nowhere does Section 2.8 say that this compares plain IQAE, not importance-weighted QAE, which was evaluated only at n = 2; and after PB28 the unchanged 'its weight bound' loses its antecedent. |
| PB25 | submission/proposal/proposal.html : 220-220 | scaling-study | stage2 | medium | The sentence says the exact classical calculation is polynomial but not that it uses the same information as the oracle and answers every target in about 2.5 ms, which is Stage 2's key fairness finding. |
| PB26 | submission/proposal/proposal.html : 220-220 | scaling-study | stage2 | low | 'Becomes exponential' and 'the remaining option' state as fact a multi-factor regime that was not studied. |
| PB27 | submission/proposal/proposal.html : 220-220 | scaling-study | stage2 | medium | The sentence says QAE's 1/sqrt(a) versus Monte Carlo's 1/a is where the method matters, but the relevant classical baseline is importance sampling, which Stage 2 shows needs fewer queries than IQAE at 10% relative RMSE. |
| PB28 | submission/proposal/proposal.html : 220-220 | two-country-path-level | stage1 | medium | 'Adds a further 2.6-4x' reads as a gain over classical methods, whereas it is the amplitude gain over plain QAE, and IW-IQAE with the brief's proposal is 2.3-3.6x less accurate than the strongest path-level classical sampler. |
| PB29 | submission/proposal/proposal.html : 220-220 | scaling-study | stage2 | medium | 'The advantage remains a fault-tolerant proposition' presupposes an advantage that the scaling study does not show in query count. |
| PB30 | submission/proposal/proposal.html : 230-230 | other | none | low | alpha is the IQAE error level, not the confidence; Stage 1 flags this usage as loose. |
| PB31 | submission/proposal/proposal.html : 251-251 | other | stage1 | medium | The built weighted oracle is for the loss^2 proposal, but the paragraph does not say so while Tables 3 and 4 and the abstract use the brief's proposal, whose oracle is not built. |
| PC01 | submission/proposal/proposal.html : 261-261 | other | stage1 | medium | The headline accuracy numbers use the brief's proposal, but the only weighted oracle that has been built and costed (Table 7, Table 8) is for the loss^2 proposal, which the caption does not say. |
| PC02 | submission/proposal/proposal.html : 276-276 | other | stage1 | medium | The caption states neither the IQAE alpha, the number of runs nor that the values are ideal emulation, and the 200-run alpha = 0.05 RMSE is below the 20,000-run value. |
| PC03 | submission/proposal/proposal.html : 290-290 | other | stage1 | medium | "Higher accuracy" and "3.2x fewer queries" compare 200-run alpha = 0.05 values and read as an advantage without saying that the comparator is plain QAE and that the RMSE values are not long-run. |
| PC04 | submission/proposal/proposal.html : 293-293 | two-country-path-level | stage1 | medium | "The advantage reported here" is an unqualified advantage claim; the evidence shows the built oracle is behind the strongest classical sampler and only an unbuilt tilted oracle is ahead. |
| PC05 | submission/proposal/proposal.html : 299-299 | provenance | stage1+stage2-separate | low | "All Phase 1 results ran on a single CPU core ... Python 3.13 ... fixed seed 2026" is contradicted by the extension runs (14 and 8 workers, Python 3.11.9, other seeds). |
| PC06 | submission/proposal/proposal.html : 316-316 | scaling-study | stage2 | low | "The best classical method" is an undefined yardstick in a plan row; the scaling study already shows importance sampling is ahead at 10% relative RMSE and gives the crossover precisions. |
| PC07 | submission/proposal/proposal.html : 330-330 | scaling-study | stage1+stage2-separate | low | The Phase 2 deliverable promises a comparison against "six classical baselines", which no longer includes the strongest classical samplers found. |
| PC08 | submission/proposal/proposal.html : 340-340 | two-country-path-level | stage1+stage2-separate | medium | "Already beats every classical baseline on the rare tail per query" is false against an exponential-tilt importance sampler (0.98% against 2.0% at 2.04 x 10^5 queries). |
| PC09 | submission/proposal/proposal.html : 342-342 | other | none | low | "The claim" refers to an advantage claim that the extension no longer supports as stated; the fault-tolerant qualifier should be tied to "any advantage". |
| PC10 | submission/proposal/proposal.html : 343-343 | other | stage1+stage2-separate | low | The risk has already materialised (the strongest classical sampler is ahead of the oracles built so far), so a label that only says "close" understates it. |
| PC11 | submission/proposal/proposal.html : 343-343 | other | stage1+stage2-separate | medium | The risk "stronger classical methods close the gap" is already a measured fact on the two-country rare tail, and the mitigation cell still says only "keep them in the benchmark". |
| PC12 | submission/proposal/proposal.html : 363-363 | other | stage1+stage2-separate | medium | "Commercial advantage depends on fault-tolerant hardware" implies hardware is the only missing piece, while the built weighted oracle is behind the strongest classical sampler. |
| PC13 | submission/proposal/proposal.html : 400-400 | provenance | stage1+stage2-separate | low | "All numerical results are reproducible ... with the stated seed and environment" does not hold for the extension runs, which use other seeds and a different Python, and the disclosure omits the extension work. |
| DK01 | submission/deck/build_deck.js : 9-9 | other | none | low | If the chart on slide 9 is swapped to scaling_is_budget.png, the guard must test that file, not results/scaling.png. |
| DK02 | submission/deck/build_deck.js : 121-121 | two-country-path-level | stage1 | medium | The note says the quantum method is compared against the strongest classical method per target; the extension found stronger samplers that beat IW-IQAE on the rare tail with the brief's and the loss-squared proposals. |
| NEW-C4-01 | submission/deck/build_deck.js : 125-125 | other | stage1 | low | The title is the slide's headline and sets the amplitude-estimation rate against 1/√M for sampling in general; scrambled Sobol points (a baseline on slide 3) converge faster, and the alpha = 0.05 RMSE does not fall as 1/M. The note of the same slide (DK04) says so, the title does not. |
| DK03 | submission/deck/build_deck.js : 141-141 | other | none | low | Quantum statistics quoted without ideal-emulation, alpha or run-count scope; values themselves are not contradicted by the extension. |
| DK04 | submission/deck/build_deck.js : 143-143 | other | stage1 | low | The sentence is a rate comparison with 'classical sampling' in general; scrambled Sobol points converge faster than 1/sqrt(n) and the alpha = 0.05 RMSE does not follow 1/calls. |
| DK05 | submission/deck/build_deck.js : 150-150 | other | none | low | Without the comparator the sentence reads as a per-query gain over any alternative, including classical samplers. |
| DK06 | submission/deck/build_deck.js : 154-154 | other | none | medium | The card reads as an advantage per query and claims it comes 'before any extra hardware', which slide 8 contradicts (52 vs 39 qubits). |
| DK07 | submission/deck/build_deck.js : 159-159 | other | stage1 | medium | Without the comparator and the oracle-size caveat the gain sentence reads as an advantage over classical sampling; the tilt gains are the tilted-oracle finding and need the 'emulated, not built' label. |
| DK08 | submission/deck/build_deck.js : 164-164 | two-country-path-level | stage1 | high | The headline 4-9x 'more accurate' is against the brief's own i.i.d. importance sampler; against the strongest classical sampler IW-IQAE is 2.3-3.6x less accurate. |
| DK09 | submission/deck/build_deck.js : 167-167 | two-country-path-level | stage1 | high | 'Best classical' labels a column that is not the best classical sampler. |
| DK10 | submission/deck/build_deck.js : 168-168 | two-country-path-level | stage1 | high | The row compares a 200-run alpha = 0.05 value (1.3-1.8%) with the brief's importance sampler (7.2-14.9%) under the label 'Best classical'; the strongest classical sampler reaches 0.46-0.72% at the same budget. |
| DK11 | submission/deck/build_deck.js : 169-169 | two-country-path-level | stage1 | high | The row compares a 200-run alpha = 0.05 value (1.3-1.8%) with the brief's importance sampler (7.2-14.9%) under the label 'Best classical'; the strongest classical sampler reaches 0.46-0.72% at the same budget. |
| DK12 | submission/deck/build_deck.js : 170-170 | two-country-path-level | stage1 | high | The row compares a 200-run alpha = 0.05 value (1.3-1.8%) with the brief's importance sampler (7.2-14.9%) under the label 'Best classical'; the strongest classical sampler reaches 0.46-0.72% at the same budget. |
| DK13 | submission/deck/build_deck.js : 171-171 | two-country-path-level | stage1 | high | The row compares a 200-run alpha = 0.05 value (1.3-1.8%) with the brief's importance sampler (7.2-14.9%) under the label 'Best classical'; the strongest classical sampler reaches 0.46-0.72% at the same budget. |
| DK14 | submission/deck/build_deck.js : 172-172 | two-country-path-level | stage1 | high | The row compares a 200-run alpha = 0.05 value (1.3-1.8%) with the brief's importance sampler (7.2-14.9%) under the label 'Best classical'; the strongest classical sampler reaches 0.46-0.72% at the same budget. |
| DK15 | submission/deck/build_deck.js : 175-175 | two-country-path-level | stage1 | high | The caption states that the best classical is the brief's importance sampler in every scenario; the strongest classical sampler is far more accurate and the table must say what each side is. |
| DK16 | submission/deck/build_deck.js : 177-177 | two-country-path-level | stage1 | medium | The caption says only that quantum = exact statistics of ideal circuits; it omits alpha, run count, which proposal IW-IQAE uses and that the strongest classical samplers are not plotted. |
| DK17 | submission/deck/build_deck.js : 178-178 | two-country-path-level | stage1 | medium | The note describes the budget and the emulation but not alpha, the run count, the classical sampler or the fact that the old 4-9x compares against the brief's own importance sampler. |
| DK18 | submission/deck/build_deck.js : 182-182 | two-country-path-level | stage1 | medium | The title understates the finding: classical samplers win or tie on every target of the slide once the Sobol baseline is included. |
| DK19 | submission/deck/build_deck.js : 185-185 | two-country-path-level | stage1 | high | The chart labels best-of-four published values as 'Best classical'; Stage 1's scrambled-Sobol cells are lower on all five targets (0.7, 1.3, 0.8, 1.6, 0.4 against 11.7, 4.5, 3.9, 2.8, 0.5). |
| DK20 | submission/deck/build_deck.js : 191-191 | two-country-path-level | stage1 | medium | The chart title gives no emulation, alpha or run-count scope for the IW-IQAE bars, which are optimistic 200-run values. |
| DK21 | submission/deck/build_deck.js : 194-194 | two-country-path-level | stage1 | medium | The bullet quotes the published 2.2% IW-IQAE figure and stratified IS (0.5%) as the best classical; Sobol importance sampling is slightly better (0.40%), and the IW-IQAE value carried no scope. |
| DK22 | submission/deck/build_deck.js : 195-195 | two-country-path-level | stage1 | medium | 'Close, 2.2% vs 2.8%' compares IW-IQAE with stratified IS only; the Sobol baseline puts the classical side clearly ahead. |
| DK23 | submission/deck/build_deck.js : 196-197 | two-country-path-level | stage1 | high | 'The quantum gain concentrates in the rare tail' is the only advantage sentence left on the honesty slide and is not supported against the strongest classical sampler. |
| DK24 | submission/deck/build_deck.js : 198-198 | two-country-path-level | stage1 | medium | 'Smooth, common targets are well served by stratified importance sampling and Sobol points' implies classical wins only there; it also leaves the old chart values and the rare-tail result unexplained. |
| NEW-C4-03 | submission/deck/build_deck.js : 206-206 | other | stage1 | low | The slide titled 'built, verified, costed' says 'importance-weighted oracle' without the proposal, so it reads as the oracle behind the IW-IQAE column of slide 6, which loads the brief's proposal and has not been built. |
| DK25 | submission/deck/build_deck.js : 207-207 | other | none | low | The query counts are 200-run, alpha = 0.05 values from an emulation and are quoted without that scope. |
| DK26 | submission/deck/build_deck.js : 208-208 | other | none | low | Grover powers come from the same emulated alpha = 0.05 runs and carry no scope on the slide. |
| DK27 | submission/deck/build_deck.js : 209-209 | other | none | low | The T-count totals inherit the 200-run alpha = 0.05 runs of DK25 and carry no scope on the slide. |
| DK28 | submission/deck/build_deck.js : 222-222 | other | none | low | The resource slide has no statement that its query, Grover-power and T-count numbers are alpha = 0.05, 200-run emulation values. |
| DK29 | submission/deck/build_deck.js : 228-228 | scaling-study | stage2 | medium | The current figure panel shows plain Monte Carlo against IQAE only, which is the 37,000x comparison Stage 2 shows to be against a weak baseline. |
| DK30 | submission/deck/build_deck.js : 233-233 | scaling-study | stage2 | high | '3.1e11 MC samples vs 8.5e6 QAE calls' is the 37,000x comparison against plain Monte Carlo; an importance sampler needs about 2.6e3 samples and the exact DP takes about 2.5 ms. |
| DK31 | submission/deck/build_deck.js : 239-239 | other | none | low | Keeps the longer item 3 of DK30 above the footer. |
| DK32 | submission/deck/build_deck.js : 242-242 | scaling-study | stage2 | medium | 'Monte Carlo needs about 37,000 times more samples than QAE needs oracle calls' is against plain Monte Carlo; and 'quantum matters for many-factor or data-driven dependence' is not shown against importance sampling. |
| DK33 | submission/deck/build_deck.js : 310-310 | provenance | stage1+stage2-separate | low | The note claims all results reproduce from the v2 scripts with seed 2026; the extension adds results from other scripts, seeds, machine and software versions. |
<!-- index:end -->

## 5. Rows

<!-- rows:begin -->
## README.md

### NEW-C1-01 · README.md:22-23

**Scope:** other · **Basis:** none · **Consequence:** low

Current (verbatim):

```markdown
Worst normalised RMSE is 0.10, where 1.0 is the pass line. Its run time is 1.6× (ADB)
  and 4.2× (World Bank) that of the official exact solver.
```

Proposed replacement:

```markdown
Worst normalised RMSE is 0.10, where 1.0 is the pass line (ideal (noiseless) emulation, IQAE
  alpha = 1e-6; the evaluator's accuracy metric, not an oracle-query comparison with classical
  samplers). Its run time, the emulation's elapsed time, is 1.6× (ADB) and 4.2× (World Bank) that
  of the official exact solver.
```

Evidence:

- `results/official/SUMMARY.md:21`: `| adb-base | ADB bonds, 3-year term | pass | 0.100 | 1.17 | exact (0.717) | 1.6x |`
- `results/official/SUMMARY.md:42`: `geometric time ratio = 1.6, worldbank_elt: all pass = True, geometric time ratio = 4.2.`
- `jointloss/official.py:47`: `ALPHA = 1e-6`
- `docs/OFFICIAL_BENCHMARK.md:45`: `uses 100 shots per round at confidence 1 − 10⁻⁶`
- `docs/OFFICIAL_BENCHMARK.md:15`: ``**`quantum_simulator`**. The solver never calls the official exact solver``
- `README.md:102`: `NumPy state vector applying the exact gate actions for the 20-qubit World Bank circuits`

Derivation: No new numbers. 0.10 is the worst normalised RMSE over the seven public scenarios (0.100, adb-base) and 1.6x / 4.2x are the geometric time ratios of the protocol-eligible practice holdout (results/official/SUMMARY.md lines 21 and 42; the ratio is the team's median elapsed time divided by the fastest passing classical method's, e.g. 1.17 s / 0.717 s). alpha = 1e-6 is jointloss/official.py ALPHA and OFFICIAL_BENCHMARK.md line 45. 'Ideal (noiseless)' because the circuits are simulated exactly (Qiskit Statevector for the 9-qubit ADB circuits, an exact NumPy state vector for the 20-qubit World Bank circuits) and shots are binomial draws from the simulated Grover statistics (README lines 101-103). Wording only.

Reconciliation of the two earlier proposals: The drafter listed README 17-24 as unchanged (an official-evaluator result outside the extension). Owner rule 4 (every quantum number states ideal (noiseless) emulation, query count only and the IQAE alpha) is applied to this bullet exactly as RM01 applies it to the coverage figure two bullets below; the 'no speed-up is claimed' sentence that follows is kept.

Earlier proposals covering this sentence: completeness lens.

### RM01 · README.md:26-27

**Scope:** other · **Basis:** none · **Consequence:** low

Current (verbatim):

```markdown
* **Iterative QAE** removes the ~15% error plateau of fixed-schedule MLAE and returns confidence
  intervals (empirical coverage 0.95-1.00).
```

Proposed replacement:

```markdown
* **Iterative QAE** removes the ~15% error plateau of fixed-schedule MLAE (ideal emulation, error
  versus oracle queries) and returns confidence intervals (empirical coverage 0.95-1.00 at IQAE
  alpha = 0.05, 200 runs per cell).
```

Evidence:

- `docs/V2_NOTES.md:21`: `reports a confidence interval; empirical coverage at α = 0.05 is`
- `docs/V2_NOTES.md:22`: `0.95–1.00 in every cell`
- `results/v2_results.json:4`: `"reps_quantum": 200`

Derivation: No change of number: 0.95-1.00 is the min/max of the 175 coverage values in results/v2_results.json (min 0.95, max 1.00); the extension's 20,000-run IW-IQAE cells give 0.985-0.994 at alpha = 0.05 and 1.000 at alpha = 1e-6 (tilt_benchmark.md section 2), inside the same range.

Earlier proposals covering this sentence: none (neither list); added under owner rule 4 (every quantum number states ideal emulation and the IQAE alpha).

### RM02 · README.md:28-30

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** high · **Positive finding kept:** tilted-oracle

Current (verbatim):

```markdown
* **Importance-weighted IQAE** (grid-snapped proposal, exactly unbiased): on the rare joint tail
  ("both bonds exhausted", about 3 in 100,000), relative error is **1.3-1.8% versus 7.2-14.9% for the
  best classical method at equal budget, in all five scenarios** (4-9× more accurate).
```

Proposed replacement:

```markdown
* **Importance-weighted IQAE** (IW-IQAE; grid-snapped proposal, exactly unbiased): on the rare joint
  tail ("both bonds exhausted", 3.9 × 10⁻⁶ to 6.9 × 10⁻⁵ across the five scenarios), ideal
  (noiseless) emulation at an equal mean budget of 56k-223k oracle queries and IQAE alpha = 1e-6
  reaches **1.4-2.6% relative RMSE** with the brief's proposal (alpha = 0.05: 2.2-4.3% over 20,000
  runs, inflated by rare large errors, median error 0.7-1.1%; the published 200-run 1.3-1.8% is
  optimistic). At alpha = 1e-6 that is 5.3-9.6× below i.i.d. importance sampling with the same
  proposal (exact RMSE 9.6-14.5% before grid snapping), but **not an advantage over the strongest
  path-level classical sampler we evaluated**, importance sampling with an analytic per-peril
  exponential tilt and one scrambled Sobol sequence of whole three-year paths (0.46-0.72% at the
  same number of paths): at alpha = 1e-6, IW-IQAE is 2.3-3.6× less accurate than it with the brief's
  proposal (4.7-6.5× at alpha = 0.05) and 1.3-2.3× less accurate with the loss² proposal, the one
  weighted oracle that is built (with 10 instead of the default 100 shots per round, IW-IQAE with
  the loss² proposal and that sampler are within about 1.5× of each other). All ranges are over the
  five scenarios. Comparisons count oracle queries only, not gates, time or hardware; no speed-up is
  claimed, and this instance is solved exactly in under 1 ms. Details:
  [docs/CLASSICAL_EXTENSION.md](docs/CLASSICAL_EXTENSION.md).
* **If a tilted weighted oracle were built** (emulated only; not built or costed; 7-8 log-weight
  register bits): ideal (noiseless) IW-IQAE at IQAE alpha = 1e-6 would be 1.1-2.7× (single
  exponential tilt) or 3.8-7.7× (per-peril tilt) more accurate than that strongest path-level
  classical sampler per oracle query. At alpha = 0.05 the classical sampler is ahead on RMSE (ratios
  0.15-0.58× and 0.37-0.88×, from rare large errors), while IW-IQAE has the lower median error. All
  ranges are over the five scenarios.
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:27`: `a = P(A) = 3.9e-06 to 6.9e-05 across the five scenarios`
- `docs/CLASSICAL_EXTENSION.md:9`: `At the v2 budgets M = 56,376-222,714`
- `docs/CLASSICAL_EXTENSION.md:10`: `the brief-proposal RMSE is 1.4-2.6%`
- `docs/CLASSICAL_EXTENSION.md:10`: `the RMSE with the brief's proposal is 2.2-4.3%`
- `docs/CLASSICAL_EXTENSION.md:10`: `stays near 1% (0.7-1.1%)`
- `docs/CLASSICAL_EXTENSION.md:10`: `Over 20,000 runs per cell`
- `docs/CLASSICAL_EXTENSION.md:10`: `The published IW-IQAE accuracy (1.3-1.8%) is a typical 200-run value`
- `docs/CLASSICAL_EXTENSION.md:15`: `5.26–9.57×`
- `docs/CLASSICAL_EXTENSION.md:9`: `is 9.6-14.5% with the brief's proposal`
- `docs/CLASSICAL_EXTENSION.md:9`: `per-peril tilt to 0.46-0.72%`
- `docs/CLASSICAL_EXTENSION.md:15`: `0.28–0.44×`
- `docs/CLASSICAL_EXTENSION.md:16`: `0.43–0.79×`
- `docs/CLASSICAL_EXTENSION.md:15`: `0.28–0.44× (0.15–0.21×)`
- `docs/CLASSICAL_EXTENSION.md:20`: `is 2.3–3.6× less accurate than the strongest classical sampler`
- `docs/CLASSICAL_EXTENSION.md:20`: `the one oracle that has been built) 1.3–2.3× less accurate`
- `docs/CLASSICAL_EXTENSION.md:20`: `1.1–2.7× more accurate and with the per-peril tilt (not built) 3.8–7.7× more accurate`
- `docs/CLASSICAL_EXTENSION.md:17`: `1.13–2.67×`
- `docs/CLASSICAL_EXTENSION.md:18`: `3.81–7.74×`
- `docs/CLASSICAL_EXTENSION.md:17`: `(0.15–0.58×)`
- `docs/CLASSICAL_EXTENSION.md:18`: `(0.37–0.88×)`
- `docs/CLASSICAL_EXTENSION.md:21`: `within about 1.5x of each other`
- `docs/CLASSICAL_EXTENSION.md:208`: `(repo defaults: 100 shots per round`
- `docs/CLASSICAL_EXTENSION.md:273`: `the tilted ones need a 7-8 bit log-weight register`
- `docs/CLASSICAL_EXTENSION.md:23`: `the only weighted oracle that was built and costed`
- `docs/CLASSICAL_EXTENSION.md:166`: `median of 0.70-0.89 ms per scenario`
- `docs/CLASSICAL_EXTENSION.md:22`: `on the median error it is still ahead 5.0-11.0×`
- `results/classical_extension/tilt_benchmark.md:264`: `| adb-common-shock | 0.05 | IW-IQAE tilt | 13.6x | 6.2x | 1.5x |`
- `results/classical_extension/tilt_benchmark.md:265`: `| adb-common-shock | 0.05 | IW-IQAE peril tilt | 15.0x | 5.0x | 5.0x |`
- `results/classical_extension/tilt_benchmark.md:59`: `| adb-base | brief | 1e-06 | 0.2072 | 59,263 (1.01x M) | 0.0238 [0.0234, 0.0241]`
- `results/classical_extension/tilt_benchmark.md:91`: `| adb-rain-cover | brief | 1e-06 | 0.2116 | 56,675 (1.01x M) | 0.0258 [0.0255, 0.0261]`
- `results/classical_extension/tilt_benchmark.md:58`: `| adb-base | brief | 0.05 | 0.1280 | 58,319 (1.00x M) | 0.0433 [0.0331, 0.0525]`
- `results/classical_extension/tilt_benchmark.md:66`: `| adb-independent | brief | 0.05 | 0.1098 | 217,821 (0.98x M) | 0.0217 [0.0202, 0.0241]`
- `results/classical_extension/tilt_benchmark.json:21342`: `"strongest_classical_at_M": 0.1548424118984087`
- `results/classical_extension/tilt_benchmark.json:21470`: `"strongest_classical_at_M": 0.21402719008616947`
- `results/classical_extension/tilt_benchmark.json:21534`: `"strongest_classical_at_M": 0.44437813022201395`
- `results/classical_extension/tilt_benchmark.json:21662`: `"strongest_classical_at_M": 0.279967945517018`
- `results/classical_extension/tilt_benchmark.md:621`: `| adb-independent | loss^2 | 0.0109 / 0.0061 / 0.056 | 1.00 | 0.43x | 0.0078 / 0.0050 / 0.041 | 1.00 | 0.59x | 0.0069 / 0.0048 / 0.032 | 1.00 | 0.67x |`
- `results/classical_extension/tilt_benchmark.md:629`: `0.0056 / 0.0039 / 0.023 | 1.00 | 1.14x`
- `results/classical_extension/tilt_benchmark.md:67`: `| adb-independent | brief | 1e-06 | 0.0978 | 221,469 (0.99x M) | 0.0144 [0.0142, 0.0145]`
- `results/classical_extension/tilt_benchmark.md:82`: `| adb-rain-stress | brief | 0.05 | 0.0890 | 64,904 (1.01x M) | 0.0299 [0.0222, 0.0371] | +0.0008 +- 0.0002 | 0.0074`
- `results/classical_extension/tilt_benchmark.md:90`: `| adb-rain-cover | brief | 0.05 | 0.1347 | 56,499 (1.00x M) | 0.0417 [0.0285, 0.0546] | -0.0004 +- 0.0003 | 0.0113`
- `results/classical_extension/tilt_benchmark.md:117`: `| adb-independent | peril tilt IS (Sobol) | 222,714 | 0.0046 [0.0045, 0.0048]`
- `results/classical_extension/tilt_benchmark.md:141`: `| adb-rain-cover | peril tilt IS (Sobol) | 56,376 | 0.0072 [0.0070, 0.0075]`
- `docs/CLASSICAL_EXTENSION.md:104`: `the delta-snapped proposal the weighted oracle actually loads`
- `docs/CLASSICAL_EXTENSION.md:5`: `one classical query = one sampled 3-year path`

Derivation: 1.4-2.6%, 2.2-4.3% and 0.7-1.1% are the ranges over the five scenarios of the IW-IQAE (brief proposal) RMSE at alpha = 1e-6 (0.0238/0.0144/0.0145/0.0144/0.0258) and at alpha = 0.05 (0.0433/0.0217/0.0365/0.0299/0.0417; median 0.0104/0.0079/0.0077/0.0074/0.0113), tilt_benchmark.md section 2 rows 'brief'. 5.3-9.6x = 5.2595-9.5665 (tilt_benchmark.json derived.ratios same_proposal_iid_exact_snapped, alpha = 1e-6: exact i.i.d. RMSE of the delta-snapped proposal / IW-IQAE RMSE). The quoted 9.6-14.5% is the exact i.i.d. RMSE of the UNSNAPPED brief proposal at M (0.0963-0.1447; the snapped proposal the oracle loads has 9.7-13.7%), so it is labelled 'before grid snapping'. Strongest classical / IW-IQAE RMSE (derived.ratios strongest_classical_at_M, unrounded): brief at alpha = 1e-6 0.2800-0.4444, so IW-IQAE is 2.25-3.57x (2.3-3.6x) less accurate; loss2 at alpha = 1e-6 0.4256-0.7933, so 1.26-2.35x (1.3-2.3x); brief at alpha = 0.05 0.1548-0.2140, so 4.67-6.46x (4.7-6.5x; the first draft's 4.8-6.7x inverted the rounded cells 0.21/0.15 and is replaced). Single tilt 1.126-2.665 (1.1-2.7x) and per-peril tilt 3.809-7.745 (3.8-7.7x) at alpha = 1e-6; at alpha = 0.05 single tilt 0.1546-0.5807 (0.15-0.58) and per-peril 0.3667-0.8802 (0.37-0.88). Strongest/IW-IQAE median ratios at alpha = 0.05 are 1.51-3.41x (single tilt) and 5.01-11.04x (per-peril tilt), all above 1. 'Within about 1.5x': loss2, alpha = 1e-6, 10 shots per round, strongest / IW-IQAE RMSE = 0.6654-1.1434 over the five scenarios (tilt_benchmark.md 0.67x-1.14x) and 1/0.6654 = 1.503, so 'about' (a plain 'within 1.5x' would be false at the extreme). 56k-223k is M = 56,376-222,714 rounded. 'Under 1 ms' is the exact solver's median of 0.70-0.89 ms per scenario, re-measured on an idle machine (regeneration_check.json; docs/CLASSICAL_EXTENSION.md section 5.6). 'Path-level' is the owner's model-access class A (a classical query is one sampled three-year path of the annual model); the Stage 2 primitive-variable sampler is class B, is stronger on the same instance and is not compared here.

Reconciliation of the two earlier proposals: S1 replaces 1.3-1.8% / 7.2-14.9% / 4-9x by long-run alpha = 1e-6 numbers, the strongest path-level sampler and the tilted-oracle emulation. S2 keeps the published 1.3-1.8% (200 runs, alpha = 0.05) and '5-9x' against 'the best v2 classical baseline' and adds 'A term-level importance sampler reaches 0.26% at the same budget on adb-base'. Owner rules 2 and 3 decided: the two-country path-level comparison uses Stage 1 numbers; the primitive-variable (level B) sampler and the v2 IW-IQAE figure (200 runs, alpha = 0.05, shown optimistic by S1) are never put in one comparison, so S2's 0.26% clause and its 5-9x (which rests on the published figure) are dropped. S2's scaling-study content is placed in RM05.

Earlier proposals covering this sentence: S1 8.1 README 28-30 (measured-today text, optional if-built second sentence, short variant); S2 'Other files' README.md:28-30.

### RM03 · README.md:31-32

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```markdown
* **Where classical still wins:** on expected loss, stratified importance sampling (a stronger
  classical baseline we added) is about 4× more accurate than QAE. We report this.
```

Proposed replacement:

```markdown
* **Where classical still wins:** on expected loss, stratified importance sampling (a stronger
  classical baseline we added) is about 4.6× more accurate than ideal-emulated IW-IQAE with the
  brief's proposal at the same budget of oracle queries (`adb-base`, IQAE alpha = 0.05, published
  200-run values: 0.47% against 2.17% relative RMSE). With scrambled Sobol points the classical side
  is also at parity with or ahead of IW-IQAE on Pr(L > USD 80m) and on the stop-loss (20,000 runs,
  IQAE alpha = 1e-6 and 0.05). We report this:
  [docs/CLASSICAL_EXTENSION.md](docs/CLASSICAL_EXTENSION.md).
```

Evidence:

- `results/v2_results.json:1710`: `"IW-IQAE": 0.02171769318862332`
- `results/v2_results.json:1715`: `"Stratified IS": 0.004675977803795493`
- `results/classical_extension/tilt_benchmark.md:508`: `0.0217 | 0.0047 (Stratified IS)`
- `docs/CLASSICAL_EXTENSION.md:188`: `the best-classical / IW-IQAE ratios over the four oracle proposals are 0.38-1.07x at alpha = 1e-6`
- `results/classical_extension/tilt_benchmark.md:523`: `loss^2 IS (Sobol): 0.0081 | 0.36x`
- `results/classical_extension/tilt_benchmark.md:521`: `loss^2 IS (Sobol): 0.0134 | 0.82x`
- `results/classical_extension/tilt_benchmark.md:522`: `loss^2 IS (Sobol): 0.0134 | 1.07x`
- `results/classical_extension/tilt_benchmark.md:524`: `loss^2 IS (Sobol): 0.0081 | 0.38x`
- `docs/CLASSICAL_EXTENSION.md:179`: `IW-IQAE on the two tail targets (20,000 runs per cell`
- `run_benchmarks_v2.py:131`: `qq = brief_proposal(s_, pp)`
- `run_benchmarks_v2.py:134`: `e = encode(s_, j, qq, DELTA, pp, FF)`
- `docs/V2_NOTES.md:42`: `IW-IQAE (brief's proposal) is run to a 10%`

Derivation: 4.6x = 0.02171769 / 0.00467598 = 4.644 (published equal-budget values at M = 1,549, adb-base, v2_results.json equal_budget_all_scenarios; the README's 'about 4x' and the proposal's '4.4x' are roundings of the rounded table entries 0.022/0.005). 0.47% and 2.2% are those two values. The IW-IQAE of that table uses the BRIEF's proposal (run_benchmarks_v2.py:131-134, V2_NOTES.md:42), not the loss2 proposal plotted in the figure, so the proposal is now named. Secondary targets: best classical (loss^2 IS with scrambled Sobol points) / IW-IQAE RMSE over the four proposals is 0.38-1.07x at alpha = 1e-6 and 0.36-0.82x at alpha = 0.05 (tilt_benchmark.md section 9, 8 cells each: Pr(L > 80m) 0.88/1.00/0.48/1.07 and 0.57/0.73/0.40/0.82; stop-loss 0.38/1.06/0.50/0.65 and 0.36/0.56/0.42/0.65), i.e. parity or classical ahead. Final editor (consistency pass): '2.2%' -> '2.17%' so that the printed values give the stated 4.6x (0.0217177/0.0046760 = 4.645; V2-09 prints 0.0217 and 0.0047); scenario name in backticks as in RM06.

Reconciliation of the two earlier proposals: S1 keeps 'about 4x' and adds the qualifiers; S2 has no entry for these lines. No conflict. This row uses the exact ratio 4.6x and adds the other two tail targets, where S1 section 5.7 shows the published 2-3x advantage does not survive a scrambled-Sobol baseline.

Earlier proposals covering this sentence: S1 8.1 README 31-32 (qualifiers only: ideal emulation, same query budget, adb-base, alpha = 0.05, published 200-run values); the secondary-target clause is from S1 section 5.7 and was in neither list's README text.

### RM04 · README.md:33-35

**Scope:** other · **Basis:** none · **Consequence:** low

Current (verbatim):

```markdown
* **Gate-level resource estimate.** The oracles are built and verified in Qiskit. Plain oracle A: 39
  logical qubits and 850 CX. Grover operator: 6,494 CX. Also reported: T-counts, surface-code
  distance, NISQ feasibility, error mitigation and hardware mapping.
```

Proposed replacement:

```markdown
* **Gate-level resource estimate.** The plain oracle A and the loss²-weighted oracle are built and
  verified in Qiskit; the weighted oracles for the brief's proposal and for the tilted proposals are
  not built. Plain oracle A: 39 logical qubits and 850 CX. Grover operator: 6,494 CX. Loss²-weighted
  oracle A: 52 qubits and 24,545 CX. Also reported: T-counts, surface-code distance, NISQ
  feasibility, error mitigation and hardware mapping.
```

Evidence:

- `docs/V2_NOTES.md:89`: `| A, plain | 39 | 850 |`
- `docs/V2_NOTES.md:90`: `| Q, plain (Grover operator) | 39 | 6,494 |`
- `docs/V2_NOTES.md:91`: `| A, importance-weighted | 52 | 24,545 |`
- `docs/CLASSICAL_EXTENSION.md:23`: `the only weighted oracle that was built and costed`
- `docs/CLASSICAL_EXTENSION.md:273`: `the oracles for the brief's and the tilted proposals are **not built or costed**`

Derivation: No derived numbers: 39, 850, 6,494 (plain A and Q) and 52, 24,545 (importance-weighted A, the loss^2 proposal) are copied from the resource table of docs/V2_NOTES.md.

Earlier proposals covering this sentence: none: S1 section 3 ('loss^2 proposal') and section 7 item 1 supply the facts; neither list proposes a README change.

### RM05 · README.md:36-36

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** high · **Positive finding kept:** crossover

Current (verbatim):

```markdown
* **Scaling argument** for larger portfolios: see [docs/SCALING.md](docs/SCALING.md).
```

Proposed replacement:

```markdown
* **Scaling study** for larger portfolios (n = 2-20 countries, one regional factor):
  [docs/SCALING.md](docs/SCALING.md), with the classical comparators in
  [docs/SCALING_IS.md](docs/SCALING_IS.md). At 10% relative RMSE on P(all n bonds exhausted),
  importance sampling on the model's primitive variables (mechanism-aware, no conditional laws)
  needs 840-4,100× fewer queries than ideal (noiseless) IQAE with the term-level oracle
  (oracle-assisted calibration, IQAE alpha = 0.05 and 1e-6, calls interpolated at 10% RMSE; the
  oracle is built for this target only), and the exact conditional DP answers every target in about
  2.5 ms or less. So no query advantage over importance sampling is shown at that precision in this
  single-factor model, and plain Monte Carlo is a weak baseline. Ideal IQAE would overtake
  importance sampling only below 0.0024-0.012% relative RMSE (0.012-0.26% for "at least 2 bonds
  exhausted"; 0.25-3.4% for the loss target, against two-step latent-factor importance sampling,
  which uses the same conditional laws as the oracle; the oracles for these two targets are not
  built). Counted in oracle queries only, not gates or time.
```

Evidence:

- `docs/SCALING_IS.md:16`: `answers every target in about 3 ms or less (0.28 ms at n = 2, 2.5 ms at n = 20; n = 2 to`
- `docs/SCALING_IS.md:41`: `IS still needs 840–4,100× fewer queries`
- `docs/SCALING_IS.md:375`: `IQAE (interpolated) needs 840–4,100× the queries of the primitive-variable sampler (b) (range over both`
- `docs/SCALING_IS.md:560`: `Every comparison is at 10% relative RMSE`
- `results/classical_extension/scaling_is.md:646`: `| 20 | 2.12 | 7.59`
- `docs/SCALING_IS.md:285`: `A is built and verified only for P(all n exhausted)`
- `docs/SCALING_IS.md:34`: `The IQAE figures for these two targets assume oracles that have not been`
- `docs/SCALING_IS.md:264`: `This is the number in the tables and the plot`
- `results/classical_extension/scaling_is.md:7`: `mechanism-aware design: knows which variables are shared and the cap rule; no conditional term laws`
- `docs/SCALING_IS.md:19`: `Plain Monte Carlo is a weak baseline`
- `docs/SCALING_IS.md:58`: `below 0.0024–0.012% on "all exhausted"`
- `docs/SCALING_IS.md:563`: `0.0024–0.012% on "all exhausted";`
- `docs/SCALING_IS.md:564`: `0.012–0.26% on "at least 2";`
- `docs/SCALING_IS.md:565`: `0.25–3.4% on the loss target (3.3–3.4% at n = 2, 0.25–0.66% for n ≥ 5`
- `docs/SCALING_IS.md:561`: `crossover precision ε* = relvar / (0.1 × IQAE budget at 10%)`
- `results/classical_extension/scaling_is.md:20`: `| 2 | 3.16e-05 | 3.2e6 | 3.8e4 [2.9e4, 4.2e4] | 3.6e4 [3.3e4, 3.8e4] | **43**`
- `results/classical_extension/scaling_is.md:29`: `| 20 | 3.22e-10 | 3.1e11 | 8.9e6 [7.8e6, 9.8e6] | 1.1e7 [1e7, 1.1e7] | **2,578**`
- `docs/SCALING_IS.md:412`: `Ideal IQAE would overtake GL below 0.25–3.4%`
- `docs/SCALING_IS.md:410`: `The black-box sampler (b) loses to IQAE at n ≤ 6`
- `docs/SCALING_IS.md:203`: `This is exactly the information the quantum term oracle loads`
- `results/classical_extension/scaling_is.json:197`: `"exact_budget": 43.17794774576053`
- `results/classical_extension/scaling_is.json:1358`: `"budget": 36241.56170131562`
- `results/classical_extension/scaling_is.json:35053`: `"exact_budget": 2577.948433473773`
- `results/classical_extension/scaling_is.json:36184`: `"budget": 10581057.915641163`
- `results/classical_extension/scaling_crossover.json:30`: `"min_percent": 0.0024363806096014185`
- `results/classical_extension/scaling_crossover.json:36`: `"max_percent": 0.011913931331549962`
- `results/classical_extension/scaling_crossover.json:137`: `"min_percent": 0.011572372871103907`
- `results/classical_extension/scaling_crossover.json:143`: `"max_percent": 0.2562340027679061`
- `results/classical_extension/scaling_crossover.json:244`: `"min_percent": 0.2518955280579784`
- `results/classical_extension/scaling_crossover.json:250`: `"max_percent": 3.418851099051871`
- `results/classical_extension/scaling_crossover.json:248`: `"sampler": "GL"`
- `docs/SCALING_IS.md:194`: `Two-step latent-factor IS`
- `docs/SCALING.md:49`: `this term-level oracle needs`

Derivation: One basis throughout the row: IQAE calls interpolated at 10% relative RMSE (both alpha, results/classical_extension/scaling_is.json 'interpolated') against exact-variance classical budgets. 840-4,100x = min/max over n = 2..20 and both alpha of (interpolated IQAE budget) / (BB exact budget) on P(all n exhausted): 839.35 (n = 2, alpha = 1e-6: 36,241.6 / 43.178) to 4,104.4 (n = 20, alpha = 1e-6: 10,581,058 / 2,577.95), recomputed from scaling_is.json. Crossover precision eps* = relvar / (0.1 x interpolated IQAE budget) of the best genuine sampler, range over n = 2..20 and both alpha (scaling_crossover.json ranges.*.all_n_both_alpha): all exhausted 0.0024-0.0119% (BB) -> 0.002-0.012%; at least 2 0.0116-0.2562% (BB) -> 0.01-0.26%; loss target 0.2519-3.4189% -> 0.25-3.4%, where the sampler is two-step latent-factor IS (GL: uses the oracle's conditional laws, design is not the DP for this target), not the primitive-variable sampler (BB's eps* on the loss target would be 0.29-71%). The DP-equivalent designs are excluded. These agree with the Summary and section 6 item 8 of SCALING_IS.md. 'About 2.5 ms or less' is the DP's median wall-clock re-measured on an idle machine, 0.28 ms (n = 2) to 2.5 ms (n = 20) (regeneration_check.json, serial timing pass; the committed run, made while another benchmark was running, gave 0.27 and 2.12 ms). BB is behind IQAE at n = 2 and 5 on the loss target at 10% (committed IQAE / BB = 0.21 and 0.15; SCALING_IS.md section 4, 'The black-box sampler (b) loses to IQAE at n <= 6'), so 'overtake importance sampling below 0.25-3.4%' is only true for GL; the sentence names GL (two-step latent-factor importance sampling), whose conditional laws are the ones the oracle loads (SCALING_IS.md:193), and says the oracles for the 'at least 2' and loss targets are not built (SCALING_IS.md:34, :263). Final editor (consistency pass): crossover for 'all exhausted' written 0.0024-0.012% (was 0.002-0.012%): same two-significant-figure rounding as PB24 and scaling_crossover.json (0.0024364-0.0119139%); crossover for 'at least 2' written 0.012-0.26% (was 0.01-0.26%): same rounding as PB24 and scaling_crossover.json (0.0115724-0.2562340%).

Reconciliation of the two earlier proposals: S2 states ranges on two bases: SCALING.md/proposal edits use the committed IQAE calls (team rule, alpha = 0.05, results/scaling.json): about 600-3,300x, 46-570x, crossover 0.4-4%; its Summary and section 6 use the interpolated IQAE budgets at both alpha: 840-4,100x and crossover 0.002-0.012% / 0.01-0.26% / 0.25-3.4%. This row uses only the interpolated basis (rule: one basis per ratio, never mixed); the committed-basis ranges were reproduced (595-3,279x; 0.38-4.0%) and are not used. S2 also proposes the 7x / 0.26% / 3.1% / 1.8x sentences, which combine the level-B/C samplers with the v2 IW-IQAE figures; none of them is used here (rule 3).

Earlier proposals covering this sentence: none for README:36 (S2 section 7 gives wording for SCALING.md, proposal.html and the deck on the same topic: items 1, 3-9, 21-24; S1 leaves the n-country comparators to Stage 2).

### RM06 · README.md:38-38

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```markdown
![error versus budget, all five targets](results/v2_error_vs_budget.png)
```

Proposed replacement:

```markdown
![error versus budget, all five targets](results/v2_error_vs_budget.png)

Figure: classical samplers (solid lines, budget in sampled paths) and ideal (noiseless) emulation of
the quantum estimators (dashed lines, budget in oracle queries only) on `adb-base`; IQAE alpha = 0.05
with 200 runs per point, and the IW-IQAE curve uses the loss² proposal. The strongest path-level
classical sampler we evaluated, importance sampling with a per-peril exponential tilt and scrambled
Sobol points, is not plotted: on the rare joint tail it reaches 0.71% relative RMSE at 58,439 paths
([docs/CLASSICAL_EXTENSION.md](docs/CLASSICAL_EXTENSION.md)).
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:84`: `| adb-base | 58,439 | 0.117 | 0.143 | 0.0516 | 0.0181 | 0.101 | 0.0952 | 0.0277 | 0.0071 | 0.0532 |`
- `results/classical_extension/tilt_benchmark.md:109`: `peril tilt IS (Sobol) | 58,439 | 0.0071 [0.0069, 0.0073]`
- `results/v2_results.json:4`: `"reps_quantum": 200`
- `run_benchmarks_v2.py:24`: `Q_REPS = 5 * REPS`
- `run_benchmarks_v2.py:79`: `runs = [iqae(a_enc, r * a_enc, rng) for _ in range(Q_REPS)]`
- `jointloss/iqae.py:38`: `def iqae(a_true, eps, rng, alpha=0.05`
- `docs/CLASSICAL_EXTENSION.md:5`: `alpha = 0.05 is the published v2 setting`
- `make_plots_v2.py:5`: `Quantum curves: MLAE (original prototype), IQAE, IW-IQAE (loss^2 proposal)`
- `make_plots_v2.py:3`: `Classical curves: MC, Sobol, Importance from results/results.json`
- `make_plots_v2.py:6`: `Classical = solid lines with circles; quantum = dashed lines with squares`

Derivation: 0.71% is the sampled RMSE 0.0071 of per-peril-tilt importance sampling with one scrambled Sobol sequence of exactly M = 58,439 paths (adb-base, 2,000 replications). '200 runs per point' applies to the IQAE and IW-IQAE curves (v2_results.json reps_quantum = 200); the MLAE curve comes from the v1 run and is not claimed to have 200 runs. IQAE alpha = 0.05 is the default of jointloss.iqae.iqae, which run_benchmarks_v2.py does not override. 'Path-level' (owner's model-access class A) is added to 'strongest classical sampler': Stage 2's primitive-variable sampler is stronger on the same instance (exact RMSE 0.27% at n = 2, 58,439 queries) but is a different model-access class, is not plotted and is not compared here. Solid/dashed styles and adb-base are the plotting script's own.

Reconciliation of the two earlier proposals: S1's caption text lists the classical set and says '200 runs'; this row restricts '200 runs' to the IQAE curves (MLAE is a v1 curve) and adds the 0.71% value. No conflict with S2 (no entry).

Earlier proposals covering this sentence: S1 8.1 README figure (line 38): 'add one line below the image'.

### RM07 · README.md:52-52

**Scope:** other · **Basis:** stage1 · **Consequence:** low

Current (verbatim):

```markdown
IQAE, IW-IQAE, stronger classical baselines, all scenarios
```

Proposed replacement:

```markdown
IQAE, IW-IQAE, two classical baselines stronger than the brief's four, all scenarios; the strongest samplers we evaluated are in `docs/CLASSICAL_EXTENSION.md`
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:9`: `**The classical baseline in the published comparison was weak.**`
- `docs/CLASSICAL_EXTENSION.md:277`: `"Best classical" in this note means the best of the sampling baselines evaluated`

Derivation: none

Earlier proposals covering this sentence: none for README:52 (S1 8.3 and S2 'Optional consistency edits' propose the same qualifier for proposal.html:108 'two stronger classical baselines').

### RM08 · README.md:55-55

**Scope:** provenance · **Basis:** stage1+stage2-separate · **Consequence:** low

Current (verbatim):

```markdown
| `tests/test_official.py` | 16 checks of the entry against the official model and evaluator |
```

Proposed replacement:

```markdown
| `tests/test_official.py` | 16 checks of the entry against the official model and evaluator |
| `jointloss/tilt.py`, `jointloss/scaling_is.py` | Classical extension: exponential-tilt (single and per-peril) and scrambled-Sobol importance sampling for the two-country model; importance-sampling comparators and the exact DP for the n-country scaling study |
| `analysis/` | Classical extension and its checks: `benchmark_tilt.py` (equal-query-budget benchmark of those samplers against IW-IQAE, ideal emulation), `benchmark_scaling_is.py` and `reproduce_scaling.py` (scaling-study comparators against IQAE at both alpha; reproduction of the scaling study) → `results/classical_extension/`; `compare_results.py` (exact comparison of regenerated result JSONs, timing ignored); reference and verification checks |
| `tests/test_tilt.py`, `tests/test_scaling_is.py`, `tests/test_reference.py` | 164 and 48 checks of the extension code, and checks that the exact model reproduces the values the brief prints (no `QJLB_ROOT` needed) |
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:264`: `` `python -m pytest tests/test_tilt.py -q`: 164 tests, about 17 s, no `QJLB_ROOT` needed ``
- `docs/SCALING_IS.md:6`: `(48 tests, about 2 s, no`
- `tests/test_reference.py:21`: `no official package, no QJLB_ROOT`

Derivation: 164 and 48 are the numbers of tests collected by pytest in tests/test_tilt.py and tests/test_scaling_is.py (checked with --collect-only on a scratch copy of the tree: 164, 48; tests/test_reference.py: 12, not quoted). This row is an insertion after the tests/test_official.py row (anchor text unchanged).

Reconciliation of the two earlier proposals: S1 lists only the Stage 1 rows; Stage 2 (scaling_is.py, benchmark_scaling_is.py, reproduce_scaling.py, test_scaling_is.py) and the later compare_results.py and test_reference.py are added here so the table covers the whole extension.

Earlier proposals covering this sentence: S1 8.1 'Repository structure table ... proposed additional rows' (jointloss/tilt.py + analysis/benchmark_tilt.py, tests/test_tilt.py with 164 checks); the Stage 2 files, compare_results.py and test_reference.py are in neither list.

### RM09 · README.md:58-58

**Scope:** provenance · **Basis:** stage1+stage2-separate · **Consequence:** low

Current (verbatim):

```markdown
| `docs/SCALING.md` | Scaling to larger portfolios |
```

Proposed replacement:

```markdown
| `docs/SCALING.md` | Scaling to larger portfolios |
| `docs/CLASSICAL_EXTENSION.md` | Classical benchmarking extension, two-country model: derivation, results and limitations |
| `docs/SCALING_IS.md` | Classical comparators for the n-country scaling study: methods, results, fairness and limitations |
```

Evidence:

- (no number in the replacement needs a source)

Derivation: No numbers.

Reconciliation of the two earlier proposals: S1's row says 'derivation, results, limitations and recommended claim wording'; the wording section is expected to be removed once the reconciled list is applied, so this row omits it.

Earlier proposals covering this sentence: S1 8.1 (docs/CLASSICAL_EXTENSION.md row); docs/SCALING_IS.md is in neither list.

### RM10 · README.md:71-71

**Scope:** provenance · **Basis:** stage1+stage2-separate · **Consequence:** low

Current (verbatim):

```markdown
python run_scaling.py                # scaling study           (a few minutes)
```

Proposed replacement:

```markdown
python run_scaling.py                # scaling study           (a few minutes)
python analysis/benchmark_tilt.py --workers 14       # classical extension, two-country (about 34 min)
python analysis/benchmark_scaling_is.py --workers 8  # classical extension, scaling study (about 1.5 min)
python analysis/reproduce_scaling.py                 # reproduce the scaling study (about 1 min)
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:587`: `python analysis/benchmark_tilt.py --workers 14`
- `results/classical_extension/tilt_benchmark.json:121`: `"elapsed_seconds_wall": 1754.63`
- `results/classical_extension/tilt_benchmark.json:17`: `"workers": 14`
- `docs/SCALING_IS.md:4`: `(91 s with 8 processes on an idle machine)`
- `results/classical_extension/scaling_is.json:182`: `"workers": 8`
- `results/classical_extension/scaling_is.json:184`: `"seconds": 96.7`
- `docs/SCALING_IS.md:63`: `` `analysis/reproduce_scaling.py` (about 1 minute) ``
- `results/classical_extension/reproduction.json:813`: `"seconds": 54.4`
- `results/classical_extension/regeneration_check.json:531`: `"runtime_seconds": 2036.1`
- `results/classical_extension/regeneration_check.json:46`: `"runtime_seconds": 90.9`

Derivation: Timings re-measured on an idle machine (regeneration_check.json): 2,036 s = about 34 min (tilt benchmark, 14 workers); 91 s = about 1.5 min (scaling comparators, 8 workers); 61 s = about 1 min (reproduction). The script docstrings' own older estimates (about 25 min for benchmark_tilt.py, about 2 minutes for reproduce_scaling.py) are superseded.

Earlier proposals covering this sentence: S1 8.1 ('python analysis/benchmark_tilt.py --workers 14 # classical-extension benchmark (~29 min with 14 workers)'); the two Stage 2 commands are in neither list.

### RM11 · README.md:74-75

**Scope:** provenance · **Basis:** stage1+stage2-separate · **Consequence:** low

Current (verbatim):

```markdown
All scripts use the fixed seed 2026 and write to `results/`. Outputs committed in `results/` are the
ones reported in the proposal (`results/run.log` and `results/v2_run.log` are the execution logs).
```

Proposed replacement:

```markdown
All scripts above use the fixed seed 2026 and write to `results/`, except the classical-extension
ones, which write only to `results/classical_extension/`: `analysis/benchmark_tilt.py` seeds numpy
`SeedSequence` streams from the entropies 20261125 (tuning) and 20261128 (evaluation),
`analysis/benchmark_scaling_is.py` from 20261125 with fixed spawn keys (all keys are in the JSON),
and `analysis/reproduce_scaling.py` replays seed 2026 and reproduces the committed scaling results
(targets exactly, 10% budgets to 6e-16 relative). Outputs committed in `results/` are the ones
reported in the proposal and in `docs/CLASSICAL_EXTENSION.md` and `docs/SCALING_IS.md`
(`results/run.log` and `results/v2_run.log` are the execution logs).
```

Evidence:

- `results/v2_results.json:2`: `"seed": 2026`
- `results/classical_extension/tilt_benchmark.json:101`: `"tuning_entropy": 20261125`
- `results/classical_extension/tilt_benchmark.json:102`: `"evaluation_entropy": 20261128`
- `results/classical_extension/scaling_is.json:8`: `"root_seed": 20261125`
- `docs/SCALING_IS.md:337`: `` `SeedSequence(20261125, spawn_key=(domain, fixed ids...))` ``
- `analysis/reproduce_scaling.py:14`: `Replayed with seed 2026 in run_scaling.py`
- `results/classical_extension/reproduction.json:30`: `"targets_max_rel_diff": 0.0`
- `results/classical_extension/reproduction.json:31`: `"budget_10pct_max_rel_diff": 5.93`
- `results/classical_extension/scaling_is.md:652`: `run_scaling.py in a throwaway copy: targets max rel diff 0.0e+00; budget_10pct 5.9e-16`

Derivation: 6e-16 is the reproduction's max relative difference of budget_10pct (5.93e-16) against the committed results/scaling.json; 'exactly' is targets_max_rel_diff = 0.0.

Reconciliation of the two earlier proposals: S1 covers only analysis/benchmark_tilt.py; benchmark_scaling_is.py (SeedSequence(20261125, spawn_key=...)) and reproduce_scaling.py (seed 2026 replay) also contradict 'All scripts use the fixed seed 2026' and are added.

Earlier proposals covering this sentence: S1 8.1 'Provenance (line 74)': extension benchmark uses SeedSequence entropies 20261125 (tuning) and 20261128 (evaluation) and writes only to results/classical_extension/; the Stage 2 seeds and the reproduction are in neither list.

### RM12 · README.md:89-91

**Scope:** provenance · **Basis:** stage1+stage2-separate · **Consequence:** low

Current (verbatim):

```markdown
* **Hardware:** CPU only, no GPU and no quantum processor. v1 results were produced on a laptop CPU
  (1 core). v2, the resource estimate and the scaling study were produced on an Intel Xeon @ 2.10 GHz
  (4 vCPU, single-threaded runs).
```

Proposed replacement:

```markdown
* **Hardware:** CPU only, no GPU and no quantum processor. v1 results were produced on a laptop CPU
  (1 core). v2, the resource estimate and the scaling study were produced on an Intel Xeon @ 2.10 GHz
  (4 vCPU, single-threaded runs). The classical-extension tilt benchmark ran on
  Windows-10-10.0.26200-SP0 with 32 logical cores and 14 worker processes (about 34 min); the
  scaling comparators used 8 worker processes (about 1.5 min). Their classical wall-clock times are
  indicative only: other processes on the machine were not controlled.
```

Evidence:

- `results/classical_extension/tilt_benchmark.json:15`: `"platform": "Windows-10-10.0.26200-SP0"`
- `results/classical_extension/tilt_benchmark.json:16`: `"cpu_count": 32`
- `results/classical_extension/tilt_benchmark.json:17`: `"workers": 14`
- `results/classical_extension/tilt_benchmark.json:121`: `"elapsed_seconds_wall": 1754.63`
- `results/classical_extension/scaling_is.json:182`: `"workers": 8`
- `docs/SCALING_IS.md:4`: `(91 s with 8 processes on an idle machine)`
- `docs/CLASSICAL_EXTENSION.md:166`: `re-measured on an otherwise idle machine`
- `docs/SCALING_IS.md:448`: `were measured while another benchmark was running`
- `results/classical_extension/regeneration_check.json:531`: `"runtime_seconds": 2036.1`
- `results/classical_extension/regeneration_check.json:46`: `"runtime_seconds": 90.9`

Derivation: 34 min = 2,036 s and 1.5 min = 91 s, both re-measured on an idle machine (regeneration_check.json). The platform string is quoted as recorded by Python's platform module in tilt_benchmark.json; scaling_is.json records no platform, so none is claimed for the scaling comparators.

Earlier proposals covering this sentence: S1 8.1 'Software as run (lines 88-95)': Python 3.11.9, 14 worker processes on Windows-10-10.0.26200-SP0 (32 logical cores; about 29 min) - its line numbers are off by one: the hardware bullet is lines 89-91 and 'Software as run' lines 92-95; Stage 2 run details are in neither list.

### RM13 · README.md:94-95

**Scope:** provenance · **Basis:** stage1+stage2-separate · **Consequence:** low

Current (verbatim):

```markdown
  * v2 and the official entry: Python 3.13.18, NumPy 2.5.3, SciPy 1.18.1, Matplotlib 3.11.2,
    Qiskit 2.6.2, official package `qjlb` 0.5.0.
```

Proposed replacement:

```markdown
  * v2 and the official entry: Python 3.13.18, NumPy 2.5.3, SciPy 1.18.1, Matplotlib 3.11.2,
    Qiskit 2.6.2, official package `qjlb` 0.5.0.
  * classical extension (`results/classical_extension/`): Python 3.11.9 and NumPy 2.4.6; SciPy 1.17.1
    for the tilt benchmark.
```

Evidence:

- `results/classical_extension/tilt_benchmark.json:12`: `"python": "3.11.9"`
- `results/classical_extension/tilt_benchmark.json:13`: `"numpy": "2.4.6"`
- `results/classical_extension/tilt_benchmark.json:14`: `"scipy": "1.17.1"`
- `results/classical_extension/scaling_is.json:6`: `"python": "3.11.9"`
- `results/classical_extension/scaling_is.json:7`: `"numpy": "2.4.6"`
- `results/classical_extension/reproduction.json:3`: `"python": "3.11.9"`
- `results/classical_extension/tilt_benchmark.md:7`: `python 3.11.9, numpy 2.4.6, scipy 1.17.1`

Derivation: Insertion of one nested bullet after the 'v2 and the official entry' bullet (anchor text unchanged). scaling_is.json and reproduction.json record Python 3.11.9 and NumPy 2.4.6 only (no SciPy).

Earlier proposals covering this sentence: S1 8.1 'Software as run' (Python 3.11.9, NumPy 2.4.6, SciPy 1.17.1); the Stage 2 software record is in neither list.

### NEW-C1-02 · README.md:107-109

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** low

Current (verbatim):

```markdown
Ideal MLAE beat Monte Carlo, Sobol
  and stratified sampling on the rare tail, but plateaued around 15% RMSE and only edged importance
  sampling.
```

Proposed replacement:

```markdown
Ideal (noiseless) MLAE, counted in oracle queries (MLAE has no IQAE alpha), beat the brief's
  Monte Carlo, Sobol and stratified sampling on the rare tail, but plateaued around 15% RMSE and
  only edged the brief's importance sampling. Stronger classical samplers exist and were not part
  of v1 ([docs/CLASSICAL_EXTENSION.md](docs/CLASSICAL_EXTENSION.md)).
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:9`: `**The classical baseline in the published comparison was weak.**`
- `docs/CLASSICAL_EXTENSION.md:9`: `The strongest practical classical sampler we evaluated is therefore the per-peril tilt with scrambled Sobol points`
- `results/results.json:1541`: `"classical_budget": 32768`
- `results/results.json:1542`: `"qae_oracle_calls": 25950`
- `results/results.json:1592`: `0.1874040527232183`
- `results/results.json:1606`: `0.15753841275778024`
- `jointloss/baselines.py:1`: `Classical sampling baselines from the brief (step 9): MC, scrambled Sobol, stratified, importance.`

Derivation: No new numbers; scope qualifier only. 'Beat' and 'edged' are relative to the brief's four baselines (results/results.json table_all_scenarios, adb-base, 32,768 classical paths against 25,950 oracle calls, relative RMSE of 'both bonds exhausted': MC 1.278, Sobol 0.904, stratified 0.540, importance 0.187, ideal QAE 0.158, i.e. 'plateaued around 15%' and 'edged' importance sampling). The classical extension did not re-run v1; its comparison is at the v2 budgets (docs/CLASSICAL_EXTENSION.md section 4) and shows that the brief's importance sampler is the weak end of the importance-sampling family.

Reconciliation of the two earlier proposals: The drafter listed README 107-109 as unchanged because v1 is scoped to ideal MLAE and the brief's four baselines and its power-of-two budgets leave Sobol its full budget. That is correct for the numbers, but it does not address that the sentence is a quantum-beats-classical comparison against the weak comparison set; RM14 gives the v2 line below exactly this qualifier. No number is changed.

Earlier proposals covering this sentence: completeness lens.

### RM14 · README.md:110-111

**Scope:** other · **Basis:** stage1 · **Consequence:** low

Current (verbatim):

```markdown
* **v2** (`run_benchmarks_v2.py`, `resources/`): IQAE, importance-weighted IQAE, two stronger
  classical baselines, and verified gate-level costing. See [docs/V2_NOTES.md](docs/V2_NOTES.md).
```

Proposed replacement:

```markdown
* **v2** (`run_benchmarks_v2.py`, `resources/`): IQAE, importance-weighted IQAE, two classical
  baselines stronger than the brief's four (not the strongest samplers we evaluated, see the
  classical extension below), and verified gate-level costing. See
  [docs/V2_NOTES.md](docs/V2_NOTES.md).
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:9`: `**The classical baseline in the published comparison was weak.**`
- `docs/CLASSICAL_EXTENSION.md:277`: `"Best classical" in this note means the best of the sampling baselines evaluated`

Derivation: none

Earlier proposals covering this sentence: none for README:110-111 (S1 8.3 and S2 'Optional consistency edits' propose the same qualifier for proposal.html:108).

### RM15 · README.md:112-114

**Scope:** provenance · **Basis:** stage1+stage2-separate · **Consequence:** low

Current (verbatim):

```markdown
* **Official entry** (`team_solver.py`, `run_official.py`): a quantum-simulator solver for the
  official benchmark package, evaluated with its own tools. See
  [docs/OFFICIAL_BENCHMARK.md](docs/OFFICIAL_BENCHMARK.md).
```

Proposed replacement:

```markdown
* **Official entry** (`team_solver.py`, `run_official.py`): a quantum-simulator solver for the
  official benchmark package, evaluated with its own tools. See
  [docs/OFFICIAL_BENCHMARK.md](docs/OFFICIAL_BENCHMARK.md).
* **Classical extension** (`analysis/`): importance samplers for the joint-tail targets, compared in
  oracle queries only (ideal (noiseless) emulation of the quantum side, no hardware):
  exponential-tilt and scrambled-Sobol importance sampling against IW-IQAE on the two-country model,
  and importance sampling against IQAE with the term-level oracle on the n-country scaling study,
  with the exact DP as the reference. See [docs/CLASSICAL_EXTENSION.md](docs/CLASSICAL_EXTENSION.md)
  and [docs/SCALING_IS.md](docs/SCALING_IS.md).
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:5`: `ideal (noiseless) measurement-statistics emulation`
- `docs/SCALING_IS.md:16`: `answers every target in about 3 ms or less (0.28 ms at n = 2, 2.5 ms at n = 20; n = 2 to`
- `docs/SCALING_IS.md:30`: `noiseless emulation, oracle-assisted calibration, calls interpolated at 10% RMSE`
- `docs/SCALING.md:49`: `this term-level oracle needs`

Derivation: No numbers. Insertion of one bullet after the official-entry bullet (anchor text unchanged). The bullet pairs each side explicitly: Stage 1 path-level samplers with IW-IQAE on the two-country model, Stage 2 importance sampling with IQAE with the term-level oracle on the scaling study, the exact DP as the reference (no query budget); it does not say the samplers beat the brief's baselines on every target (the tilts are worse than the brief's proposal on expected loss and joint attachment).

Earlier proposals covering this sentence: none (neither list proposes a README version-history entry).


## docs/V2_NOTES.md

### V2-01 · docs/V2_NOTES.md:12-12

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** low

Current (verbatim):

```markdown
IQAE / IW-IQAE vs the brief's baselines **and two stronger classical baselines**
```

Proposed replacement:

```markdown
IQAE / IW-IQAE vs the brief's baselines **and two further classical baselines** (stronger than the brief's four on several targets, but not the strongest we evaluated: `docs/CLASSICAL_EXTENSION.md`)
```

Evidence:

- `run_benchmarks_v2.py:7`: `Two stronger classical baselines`
- `docs/CLASSICAL_EXTENSION.md:9`: `strongest practical classical sampler we evaluated`

Derivation: No number. 'Two' = loss^2 importance sampling and stratified IS (run_benchmarks_v2.py docstring). 'Not the strongest' = Stage 1 Summary item 1 (per-peril tilt with scrambled Sobol points).

Reconciliation of the two earlier proposals: S2's optional edit for the analogous proposal.html:108 would name primitive-level / latent-factor importance sampling and the exact DP as extra comparators; not carried into this two-country file (rule 3: level B/C samplers are not compared with v2 IW-IQAE). Stage 1 wording used (rule 1).

Earlier proposals covering this sentence: S1: not listed for this table row (its bullet for lines 65-67 carries the same point, see V2-10); S2: none (S2 section 7 'Optional consistency edits' names proposal.html line 108 only).

### V2-02 · docs/V2_NOTES.md:15-15

**Scope:** provenance · **Basis:** stage1 · **Consequence:** low

Current (verbatim):

```markdown
Raw outputs (seed 2026)
```

Proposed replacement:

```markdown
Raw outputs (seed 2026; `v2_results.json`: 40 classical and 200 quantum replications per cell, IQAE α = 0.05). The classical extension writes only to `results/classical_extension/`, with its own seeds
```

Evidence:

- `results/v2_results.json:2`: `"seed": 2026`
- `results/v2_results.json:3`: `"reps_classical": 40`
- `results/v2_results.json:4`: `"reps_quantum": 200`
- `jointloss/iqae.py:38`: `alpha=0.05, shots=100`
- `results/classical_extension/tilt_benchmark.json:101`: `"tuning_entropy": 20261125`
- `results/classical_extension/tilt_benchmark.json:102`: `"evaluation_entropy": 20261128`

Derivation: 40 and 200 are reps_classical and reps_quantum of v2_results.json; alpha = 0.05 is the default of jointloss.iqae.iqae used by run_benchmarks_v2.py. The extension's seeds are in tilt_benchmark.json (see V2-16).

Earlier proposals covering this sentence: S1 8.3 'Further sentences' (line 154: seed 2026 / 40 / 200) and the README provenance, applied to this file; S2: none.

### V2-03 · docs/V2_NOTES.md:20-22

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** low

Current (verbatim):

```markdown
IQAE keeps shrinking (2.0% at
2.0e5 oracle calls) and reports a confidence interval; empirical coverage at α = 0.05 is
0.95–1.00 in every cell.
```

Proposed replacement:

```markdown
IQAE keeps shrinking (2.0%
relative RMSE at 2.0e5 oracle calls on the rare tail of adb-base; ideal (noiseless)
emulation counted in oracle queries only, IQAE α = 0.05, 200 runs) and reports a
confidence interval; empirical coverage at α = 0.05 is 0.95–1.00 in every cell (200 runs
per cell).
```

Evidence:

- `results/v2_results.json:1493`: `"calls": 204059.5`
- `results/v2_results.json:1495`: `"rmse": 0.020008609175985088`
- `results/v2_results.json:4`: `"reps_quantum": 200`
- `jointloss/iqae.py:38`: `alpha=0.05, shots=100`
- `results/v2_results.json:785`: `"coverage": 0.955`
- `results/v2_results.json:1711`: `"IW-IQAE coverage": 0.95,`
- `run_benchmarks_v2.py:90`: `sc = SCENARIOS["adb-base"]`
- `results/v2_results.json:1794`: `"IW-IQAE coverage": 1.0`

Derivation: 2.0% = rmse 0.0200 and 2.0e5 = calls 204,059.5 of the plain-IQAE row (target_rel 0.1, adb-base, rare tail); 200 runs = reps_quantum; coverage 0.95-1.00 = min 0.955 over the 150 quantum_base cells and min 0.95 over the equal-budget cells, max 1.0 (recomputed from v2_results.json). The rest of the paragraph is kept verbatim. Scenario label: run_benchmarks_v2.py builds the quantum_base runs on SCENARIOS['adb-base'] (line 90). Coverage recomputed: 150 quantum_base cells min 0.955 max 1.0; 25 equal-budget cells min 0.95 max 1.0 (v2_results.json line 1794 is a 1.0).

Earlier proposals covering this sentence: S1 8.4 lists docs/V2_NOTES.md 99-110 ('2.0% ... 200-run values at alpha = 0.05'); this IQAE paragraph (lines 19-22) is listed by neither S1 nor S2.

### V2-04 · docs/V2_NOTES.md:33-35

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium · **Positive finding kept:** tilted-oracle

Current (verbatim):

```markdown
* **Gain.** √(1/W) = 2.6× (brief's proposal) or 4.0× (loss² tilt) on the rare tail and the
  stop-loss, about 2× on Pr(L > 80m). There is **no gain on the joint-attachment probability**
  (0.97×), which is not rare.
```

Proposed replacement:

```markdown
* **Gain.** √(1/W) = 2.5–2.6× (brief's proposal) or 4.0× (loss² tilt) on the rare tail and
  the stop-loss, about 2× on Pr(L > 80m). There is **no gain on the joint-attachment
  probability** (0.97×), which is not rare. These are ideal gains of the encoded amplitude
  over plain QAE per oracle query (adb-base, grid δ = 1/4, independent of the IQAE α), not
  gains over a classical sampler. Exponential tilts of the proposal would raise the
  rare-tail gain to 13× (single tilt, 7 register bits) and 33× (per-peril tilt, 8 bits) on
  the same grid; those weighted oracles are not built or costed. The tilts are rare-tail
  tools: their ideal gains are below the brief's on expected loss and joint attachment
  (`docs/CLASSICAL_EXTENSION.md`).
```

Evidence:

- `results/v2_results.json:77`: `"gain": 2.644170550595541`
- `results/v2_results.json:61`: `"gain": 2.4945868417074823`
- `results/v2_results.json:83`: `"gain": 3.9850004361222955`
- `results/v2_results.json:67`: `"gain": 3.978749049217117`
- `results/v2_results.json:45`: `"gain": 1.817310070719137`
- `results/v2_results.json:51`: `"gain": 2.1330170260876185`
- `results/v2_results.json:29`: `"gain": 0.972735984515073`
- `results/v2_results.json:5`: `"delta": 0.25`
- `docs/CLASSICAL_EXTENSION.md:70`: `12.95 (7 bits) | 35.48 | 32.69 (8 bits)`
- `results/classical_extension/tilt_benchmark.md:36`: `12.95 | 7 | 35.48 | 32.69 | 8`
- `results/classical_extension/tilt_benchmark.md:508`: `| 2.45 | 1.23 | 0.71 | 1.56 |`
- `results/classical_extension/tilt_benchmark.md:509`: `| 0.93 | 0.43 | 0.35 | 0.55 |`
- `run_benchmarks_v2.py:90`: `sc = SCENARIOS["adb-base"]`

Derivation: Existing numbers: gains of the delta = 0.25 snapped encodings in v2_results.json (adb-base): brief 2.644 (rare tail) and 2.495 (stop-loss), loss^2 3.985 and 3.979, Pr(L>80m) 1.817 / 2.133, joint attachment 0.973. The original '2.6x' for both rare tail and stop-loss is 2.5x for the stop-loss, so '2.5-2.6x' is written. Tilts: adb-base delta = 0.25 gains 12.95 (7 bits) and 32.69 (8 bits), rounded to 13x and 33x. 'Below the brief's on expected loss and joint attachment': ideal gains single/per-peril 1.23/0.71 and 0.43/0.35 against the brief's 2.45 and 0.93 (tilt_benchmark.md section 9). Scenario label: the encodings of v2_results.json are built on SCENARIOS['adb-base'] (run_benchmarks_v2.py line 90). Gains recomputed from v2_results.json encodings (brief 2.644 / 2.495 / 1.817 / 0.973, loss^2 3.985 / 3.979 / 2.133).

Reconciliation of the two earlier proposals: S1 quotes scenario ranges for the tilt gains (9-20x, 21-73x); this bullet's other numbers are adb-base, so the adb-base values (13x, 33x) are used and the ranges are left to docs/CLASSICAL_EXTENSION.md section 5.1. The stop-loss gain of the brief's proposal is 2.5x, not 2.6x (S1's append keeps the file's 2.6x; S2 has no entry).

Earlier proposals covering this sentence: S1 8.2 (lines 33-35, 'append ... exponential tilts reach 9-20x and 21-73x ... other targets 1.23 / 0.71 ...'); S2: none.

### V2-05 · docs/V2_NOTES.md:42-43

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** high

Current (verbatim):

```markdown
**Equal-budget comparison, all five scenarios.** IW-IQAE (brief's proposal) is run to a 10%
target, and every classical method gets the same mean budget. Relative RMSE:
```

Proposed replacement:

```markdown
**Equal-budget comparison, all five scenarios (published v2 values).** IW-IQAE with the
brief's proposal is run in ideal (noiseless) emulation to a 10% precision target (stopping
half-width = 10% of the exact encoded amplitude) at IQAE α = 0.05 (200 runs). Each
classical method (40 replications) gets the same mean number of oracle queries, i.e.
sampled paths, except `baselines.sobol` (8 power-of-two blocks, no importance weights),
which uses 51–59% of it on the rare tail and 63–74% on the four other targets shown
(adb-base). Counted in oracle queries, not gates or time. The classical set is Monte
Carlo, Sobol, importance sampling with the brief's proposal and stratified IS; the loss²
importance sampler and the exponential tilts of `docs/CLASSICAL_EXTENSION.md` are not in
it. Relative RMSE:
```

Evidence:

- `run_benchmarks_v2.py:135`: `0.1 * e["a_enc"]`
- `docs/CLASSICAL_EXTENSION.md:48`: `its stopping threshold eps = rel x exact encoded amplitude`
- `results/v2_results.json:4`: `"reps_quantum": 200`
- `results/v2_results.json:3`: `"reps_classical": 40`
- `jointloss/iqae.py:38`: `alpha=0.05, shots=100`
- `run_benchmarks_v2.py:139`: `("MC", BRIEF_METHODS["MC"]), ("Sobol", BRIEF_METHODS["Sobol"])`
- `run_benchmarks_v2.py:144`: `cl["Stratified IS"] = rel_rmse`
- `jointloss/baselines.py:30`: `8 independent scrambles`
- `jointloss/baselines.py:35`: `m = int(np.floor(np.log2(per)))`
- `docs/CLASSICAL_EXTENSION.md:279`: `uses only 51-59% of the budget M`
- `results/v2_results.json:1709`: `"budget": 1549`
- `results/v2_results.json:1718`: `"budget": 5827`
- `results/v2_results.json:1727`: `"budget": 5544`
- `results/v2_results.json:1736`: `"budget": 6553`
- `jointloss/iqae.py:8`: `the loop stops on the half-width`
- `jointloss/baselines.py:34`: `per = max(int(n // scrambles), 1)`
- `results/v2_results.json:1745`: `"budget": 58439`
- `results/v2_results.json:1792`: `"budget": 222714`
- `results/v2_results.json:1839`: `"budget": 64777`
- `results/v2_results.json:1886`: `"budget": 64550`
- `results/v2_results.json:1933`: `"budget": 56376`

Derivation: Sobol share = 8 x 2^floor(log2(M // 8)) / M (jointloss/baselines.sobol), M = the budgets of the table (v2_results.json, equal_budget_all_scenarios). Rare tail: 32,768/58,439 = 56.07%, 131,072/222,714 = 58.85%, 32,768/64,777 = 50.59%, 32,768/64,550 = 50.76%, 32,768/56,376 = 58.12% -> 50.6-58.9%, 51-59% rounded to integers (as Stage 1). Four other targets of adb-base: 1,024/1,549 = 66.11%, 4,096/5,827 = 70.29%, 4,096/5,544 = 73.88%, 4,096/6,553 = 62.506% -> 62.5-73.9%, i.e. 63-74% rounded the same way (62.506 rounds to 63, not 62). Over all 20 non-rare cells of the full JSON table (other scenarios included) the share is 54-89%, so the sentence says 'four other targets of adb-base'. '10% precision target': run_benchmarks_v2.py calls iqae(a_enc, 0.1 * a_enc, rng); iqae() stops on the half-width of the amplitude interval. 200 / 40 = reps_quantum / reps_classical. Both lenses agreed on 63-74% and on scoping the second range; recomputed here: rare tail 50.59-58.85% (51-59%), the four adb-base non-rare rows 62.51-73.88% (63-74%), all 20 non-rare cells of equal_budget_all_scenarios 53.9-88.5%.

Reconciliation of the two earlier proposals: S1 states the Sobol share as 51-59% (rare tail only); the same sentence covers the four other targets of the table, where the share is 62-74% (recomputed), so both ranges are given. S2 #17/#18 add a term-level importance sampler to the Table 3/4 captions; not carried here (rule 3).

Earlier proposals covering this sentence: S1 8.2 (lines 42-43; the Sobol share 51-59% is S1's); S2: none (S2 has no V2_NOTES entry; its proposal.html Table 3/4 captions #17-#18 are the analogues).

### V2-06 · docs/V2_NOTES.md:45-45

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** high

Current (verbatim):

```markdown
| Scenario | Target | Budget | IW-IQAE | Best classical (method) |
```

Proposed replacement:

```markdown
| Scenario | Target | Budget (mean queries) | IW-IQAE (brief's proposal; ideal emulation, α = 0.05, 200 runs) | Best of the four classical methods shown (method) |
```

Evidence:

- `run_benchmarks_v2.py:135`: `0.1 * e["a_enc"]`
- `results/v2_results.json:4`: `"reps_quantum": 200`
- `jointloss/iqae.py:38`: `alpha=0.05, shots=100`
- `run_benchmarks_v2.py:139`: `("MC", BRIEF_METHODS["MC"]), ("Sobol", BRIEF_METHODS["Sobol"])`

Derivation: Header relabelled only; the cell values stay the published ones. 'Four classical methods shown' = MC, Sobol, Importance, Stratified IS (columns of equal_budget_all_scenarios); 'best' in the table is the minimum of these four (recomputed for the 9 rows: Importance or Stratified IS, as printed).

Reconciliation of the two earlier proposals: S2 #18 relabels the proposal.html Table 4 header 'Best classical shown'; S1 uses 'Best of the four classical methods shown (method)'. S1's is used: it is more specific and consistent with the lead-in (V2-05). The IW-IQAE header is extended with the scope (alpha, 200 runs) because the cells below carry the quantum numbers.

Earlier proposals covering this sentence: S1 8.2 ('Table header (line 45): Best classical (method) should read Best of the four classical methods shown (method)'); S2 #18 gives the analogous proposal Table 4 header.

### V2-07 · docs/V2_NOTES.md:57-57

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium · **Positive finding kept:** tilted-oracle

Current (verbatim):

```markdown
Full table for every scenario and target: `results/v2_results.json → equal_budget_all_scenarios`.
```

Proposed replacement:

```markdown
Full table for every scenario and target: `results/v2_results.json → equal_budget_all_scenarios`.

The table above gives the published v2 values: IW-IQAE from 200 runs at IQAE α = 0.05
(ideal (noiseless) emulation, equal mean oracle queries) and classical methods from 40
replications. For the rare tail, the long-run and stronger-classical values at the same
budgets are as follows (relative RMSE; `results/classical_extension/tilt_benchmark.json`;
IW-IQAE cells 20,000 runs except the published column, classical cells 2,000
replications; "IS" = i.i.d. importance sampling, "IS Sobol" = one scrambled Sobol sequence
of the same number of paths, each with the proposal named in its column, "per-peril tilt"
being the analytic exponential tilt per peril; the last column needs a weighted oracle
that is not built or costed):

| Scenario | Budget (mean queries) | IW-IQAE brief, α = 0.05, 200 runs (published) | same, 20,000 runs | IW-IQAE brief, α = 1e-6 | IW-IQAE loss², α = 1e-6 (oracle built) | IS, brief's proposal | IS, per-peril tilt | IS Sobol, per-peril tilt | IW-IQAE per-peril tilt, α = 1e-6 (oracle not built) |
|---|---|---|---|---|---|---|---|---|---|
| adb-base | 58k | 0.0180 | 0.0433 | 0.0238 | 0.0137 | 0.143 | 0.0181 | 0.0071 | 0.0017 |
| adb-independent | 223k | 0.0170 | 0.0217 | 0.0144 | 0.0109 | 0.148 | 0.0117 | 0.0046 | 0.0006 |
| adb-common-shock | 65k | 0.0127 | 0.0365 | 0.0145 | 0.0107 | 0.122 | 0.0165 | 0.0056 | 0.0013 |
| adb-rain-stress | 65k | 0.0148 | 0.0299 | 0.0144 | 0.0081 | 0.0959 | 0.0178 | 0.0064 | 0.0017 |
| adb-rain-cover | 56k | 0.0182 | 0.0417 | 0.0258 | 0.0127 | 0.136 | 0.0180 | 0.0072 | 0.0018 |
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:48`: `0.0180 | 0.117 (Importance)`
- `results/classical_extension/tilt_benchmark.md:48`: `0.143 [0.139, 0.148]`
- `results/classical_extension/tilt_benchmark.md:48`: `0.0181 [0.0175, 0.0187]`
- `results/classical_extension/tilt_benchmark.md:48`: `0.0071 [0.0069, 0.0073]`
- `results/classical_extension/tilt_benchmark.md:58`: `0.0433 [0.0331, 0.0525]`
- `results/classical_extension/tilt_benchmark.md:59`: `0.0238 [0.0234, 0.0241]`
- `results/classical_extension/tilt_benchmark.md:65`: `0.0137 [0.0136, 0.0139]`
- `results/classical_extension/tilt_benchmark.md:63`: `0.0017 [0.0017, 0.0018]`
- `results/classical_extension/tilt_benchmark.md:49`: `0.0170 | 0.149 (Importance)`
- `results/classical_extension/tilt_benchmark.md:49`: `0.148 [0.142, 0.153]`
- `results/classical_extension/tilt_benchmark.md:49`: `0.0117 [0.0114, 0.0121]`
- `results/classical_extension/tilt_benchmark.md:49`: `0.0046 [0.0045, 0.0048]`
- `results/classical_extension/tilt_benchmark.md:66`: `0.0217 [0.0202, 0.0241]`
- `results/classical_extension/tilt_benchmark.md:67`: `0.0144 [0.0142, 0.0145]`
- `results/classical_extension/tilt_benchmark.md:73`: `0.0109 [0.0107, 0.0110]`
- `results/classical_extension/tilt_benchmark.md:71`: `0.0006 [0.0006, 0.0006]`
- `results/classical_extension/tilt_benchmark.md:50`: `0.0127 | 0.117 (Importance)`
- `results/classical_extension/tilt_benchmark.md:50`: `0.122 [0.118, 0.126]`
- `results/classical_extension/tilt_benchmark.md:50`: `0.0165 [0.0160, 0.0170]`
- `results/classical_extension/tilt_benchmark.md:50`: `0.0056 [0.0055, 0.0058]`
- `results/classical_extension/tilt_benchmark.md:74`: `0.0365 [0.0269, 0.0454]`
- `results/classical_extension/tilt_benchmark.md:75`: `0.0145 [0.0144, 0.0147]`
- `results/classical_extension/tilt_benchmark.md:81`: `0.0107 [0.0105, 0.0108]`
- `results/classical_extension/tilt_benchmark.md:79`: `0.0013 [0.0013, 0.0014]`
- `results/classical_extension/tilt_benchmark.md:51`: `0.0148 | 0.0721 (Importance)`
- `results/classical_extension/tilt_benchmark.md:51`: `0.0959 [0.0929, 0.0988]`
- `results/classical_extension/tilt_benchmark.md:51`: `0.0178 [0.0173, 0.0183]`
- `results/classical_extension/tilt_benchmark.md:51`: `0.0064 [0.0062, 0.0066]`
- `results/classical_extension/tilt_benchmark.md:82`: `0.0299 [0.0222, 0.0371]`
- `results/classical_extension/tilt_benchmark.md:83`: `0.0144 [0.0142, 0.0145]`
- `results/classical_extension/tilt_benchmark.md:89`: `0.0081 [0.0079, 0.0082]`
- `results/classical_extension/tilt_benchmark.md:87`: `0.0017 [0.0017, 0.0017]`
- `results/classical_extension/tilt_benchmark.md:52`: `0.0182 | 0.142 (Importance)`
- `results/classical_extension/tilt_benchmark.md:52`: `0.136 [0.132, 0.141]`
- `results/classical_extension/tilt_benchmark.md:52`: `0.0180 [0.0175, 0.0186]`
- `results/classical_extension/tilt_benchmark.md:52`: `0.0072 [0.0070, 0.0075]`
- `results/classical_extension/tilt_benchmark.md:90`: `0.0417 [0.0285, 0.0546]`
- `results/classical_extension/tilt_benchmark.md:91`: `0.0258 [0.0255, 0.0261]`
- `results/classical_extension/tilt_benchmark.md:97`: `0.0127 [0.0125, 0.0128]`
- `results/classical_extension/tilt_benchmark.md:95`: `0.0018 [0.0018, 0.0018]`
- `results/classical_extension/tilt_benchmark.md:8`: `classical 2000 per cell; IW-IQAE 20000 runs per cell`
- `results/classical_extension/tilt_benchmark.md:44`: `(40 classical / 200 quantum replications, alpha = 0.05)`
- `results/v2_results.json:4`: `"reps_quantum": 200`
- `jointloss/iqae.py:38`: `alpha=0.05, shots=100`
- `results/classical_extension/tilt_benchmark.md:48`: `| adb-base | 58,439 |`
- `results/classical_extension/tilt_benchmark.md:49`: `| adb-independent | 222,714 |`
- `results/classical_extension/tilt_benchmark.md:50`: `| adb-common-shock | 64,777 |`
- `results/classical_extension/tilt_benchmark.md:51`: `| adb-rain-stress | 64,550 |`
- `results/classical_extension/tilt_benchmark.md:52`: `| adb-rain-cover | 56,376 |`

Derivation: Table cells recomputed from results/classical_extension/tilt_benchmark.json at the md's rounding (3 decimals from 0.1, 4 below): published IW-IQAE = scenarios.*.published_v2.iw_iqae_rel_rmse; 'same, 20,000 runs' = iw_iqae['brief|alpha=0.05']; alpha 1e-6 columns = iw_iqae['brief|alpha=1e-06'], ['loss2|alpha=1e-06'], ['peril|alpha=1e-06']; classical = classical_sampled.brief / .peril and classical_qmc.peril (2,000 replications each); all 40 cells and the five budgets match (M = 58,439, 222,714, 64,777, 64,550, 56,376 rounded to thousands: 58k, 223k, 65k, 65k, 56k). Legend corrected by both lenses: the proposal is named per column ('IS, brief's proposal' is not tilted) and the published column is the 200-run value, so the 20,000-run statement is 'except the published column'.

Earlier proposals covering this sentence: S1 8.2 ('Proposed addition below the table'); S2: none.

### V2-08 · docs/V2_NOTES.md:60-62

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** high · **Positive finding kept:** tilted-oracle

Current (verbatim):

```markdown
* On the **rare joint tail**, ideal IW-IQAE is 4–9× more accurate than the best classical
  method at the same budget, in all five scenarios. This is where the brief locates the
  bottleneck.
```

Proposed replacement:

```markdown
* On the **rare joint tail** (ideal (noiseless) emulation, compared per oracle query only,
  at an equal mean budget of 56k–223k queries; IW-IQAE over 20,000 runs per cell unless
  stated), IW-IQAE with the brief's proposal is 5.3–9.6× more accurate than i.i.d.
  importance sampling with the same proposal (exact RMSE of the grid-snapped proposal the
  oracle loads; IQAE α = 1e-6; 3.1–6.4× at α = 0.05; the published 4.9–9.2× used 200 runs
  at α = 0.05), but that sampler is not the best classical method. Importance sampling
  with an analytic per-peril exponential tilt and one scrambled Sobol sequence, the
  strongest path-level classical sampler we evaluated, reaches 0.46–0.72% relative RMSE
  (2,000 replications) with the same number of paths, against 1.4–2.6% for IW-IQAE with
  the brief's proposal (α = 1e-6; 2.2–4.3% at α = 0.05, where rare large errors inflate
  the RMSE and the median error is 0.7–1.1%). IW-IQAE is therefore 2.3–3.6× less accurate
  than that sampler with the brief's proposal (4.7–6.5× at α = 0.05) and 1.3–2.3× less
  accurate with the loss² proposal, the only weighted oracle that has been built
  (α = 1e-6). With a tilted proposal in the weighted oracle (emulated; not built or
  costed) IW-IQAE would be 1.1–2.7× (single tilt) and 3.8–7.7× (per-peril tilt) more
  accurate than that sampler at α = 1e-6 (at α = 0.05 the sampler's RMSE is instead
  0.15–0.58× and 0.37–0.88× that of IW-IQAE). No speed-up is claimed.
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:9`: `M = 56,376-222,714`
- `docs/CLASSICAL_EXTENSION.md:15`: `5.26–9.57×`
- `docs/CLASSICAL_EXTENSION.md:15`: `3.12–6.39×`
- `docs/CLASSICAL_EXTENSION.md:20`: `per scenario 4.9-9.2x`
- `docs/CLASSICAL_EXTENSION.md:9`: `0.46-0.72%`
- `docs/CLASSICAL_EXTENSION.md:10`: `the brief-proposal RMSE is 1.4-2.6%`
- `docs/CLASSICAL_EXTENSION.md:10`: `is 2.2-4.3%`
- `docs/CLASSICAL_EXTENSION.md:10`: `(0.7-1.1%)`
- `docs/CLASSICAL_EXTENSION.md:10`: `Over 20,000 runs per cell`
- `docs/CLASSICAL_EXTENSION.md:15`: `0.28–0.44× (0.15–0.21×)`
- `docs/CLASSICAL_EXTENSION.md:20`: `2.3–3.6× less accurate than the strongest classical sampler`
- `docs/CLASSICAL_EXTENSION.md:20`: `1.3–2.3× less accurate`
- `docs/CLASSICAL_EXTENSION.md:20`: `1.1–2.7× more accurate`
- `docs/CLASSICAL_EXTENSION.md:20`: `3.8–7.7× more accurate`
- `docs/CLASSICAL_EXTENSION.md:17`: `1.13–2.67× (0.15–0.58×)`
- `docs/CLASSICAL_EXTENSION.md:18`: `3.81–7.74× (0.37–0.88×)`
- `docs/CLASSICAL_EXTENSION.md:41`: `the only proposal whose importance-weighted oracle has been built and costed`
- `results/v2_results.json:4`: `"reps_quantum": 200`
- `jointloss/iqae.py:38`: `alpha=0.05, shots=100`
- `results/classical_extension/tilt_benchmark.json:21342`: `"strongest_classical_at_M": 0.1548424`
- `results/classical_extension/tilt_benchmark.json:21470`: `"strongest_classical_at_M": 0.2140271`
- `docs/CLASSICAL_EXTENSION.md:104`: `the exact sqrt(relvar/n) of the delta-snapped proposal`
- `results/classical_extension/tilt_benchmark.md:8`: `classical 2000 per cell; IW-IQAE 20000 runs per cell`

Derivation: Ranges recomputed from results/classical_extension/tilt_benchmark.json (derived.ratios, five scenarios, unrounded). i.i.d. IS, same (delta-snapped) proposal / IW-IQAE brief: 5.259-9.566x at alpha 1e-6 -> 5.3-9.6x; 3.124-6.394x at alpha 0.05 -> 3.1-6.4x. Strongest sampler / IW-IQAE brief at alpha 1e-6: 0.27997-0.44438 -> inverse 2.250-3.572 -> 2.3-3.6x less accurate; at alpha 0.05: 0.15484-0.21403 -> inverse 4.672-6.458 -> 4.7-6.5x (the reciprocals of the rounded cells 0.21 and 0.15 of the Stage 1 table are off at both ends; the unrounded ratios are used). loss2 at alpha 1e-6: 0.42555-0.79332 -> inverse 1.261-2.350 -> 1.3-2.3x. Single tilt 1.126-2.665 -> 1.1-2.7x and per-peril tilt 3.809-7.745 -> 3.8-7.7x at alpha 1e-6; at alpha 0.05 0.1546-0.5807 -> 0.15-0.58x and 0.3667-0.8802 -> 0.37-0.88x. Sobol per-peril RMSE 0.462-0.723% (0.46-0.72%); IW-IQAE brief RMSE 1.44-2.58% (alpha 1e-6), 2.17-4.33% (alpha 0.05), median error 0.74-1.13% (alpha 0.05). 56k-223k = M = 56,376-222,714. 4.9-9.2x = published IW-IQAE vs published 40-replication best classical (4.887, 6.532, 7.834, 8.741, 9.230). Basis note: the denominator of 5.3-9.6x is the exact RMSE of the grid-snapped proposal at the realized calls; the sampled unsnapped IS cells of the table in V2-07 give 5.3-10.3x (0.148/0.0144 for adb-independent). Editor: the last parenthetical now says in words that at alpha = 0.05 the sampler's RMSE is 0.15-0.58x and 0.37-0.88x that of IW-IQAE (ratios below 1, the sampler ahead in every scenario; max 0.5807 and 0.8802), instead of the bare 'RMSE ratios', whose direction was ambiguous. Final editor (consistency pass): 'strongest classical sampler we evaluated' -> 'strongest path-level classical sampler we evaluated' (same name as RM02, SC-13, PA-02, PB08, PC04): V2-17 in the same file quotes Stage 2's primitive-variable sampler, which is stronger on the same instance; lines re-flowed to the file's hard-wrap width after the edit (no content change).

Reconciliation of the two earlier proposals: S1: 'not an advantage over the best classical sampler; tilted oracle 3.8-7.7x'. S2 #11/#19: '5-9x more accurate than the brief's importance sampler; a term-level importance sampler reaches 0.26% against 1.80% for IW-IQAE (7x)'. Rule 3 forbids the S2 comparison (primitive-level sampler with the v2 IW-IQAE figure), so only S1 numbers are used (rule 1: two-country, path-level). S1's '5-10x' is written 5.3-9.6x (exact range, same data).

Earlier proposals covering this sentence: S1 8.2 (lines 60-62, 'On the rare joint tail ... Proposed'); S1 8.1 README and 8.3 abstract / bullets (same numbers); S2 #11 and #19 (proposal.html:75 and :191) and the README entry are the S2 counterparts; S2 has no V2_NOTES entry.

### V2-09 · docs/V2_NOTES.md:63-64

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```markdown
* On **smooth or common targets**, strong classical methods win or tie: stratified IS is about
  4× better on expected loss, and Sobol is competitive. We report this rather than hide it.
```

Proposed replacement:

```markdown
* On **smooth or common targets**, strong classical methods win or tie: stratified IS is
  about 4.6× better than IW-IQAE on expected loss (0.0047 against 0.0217; adb-base, ideal
  (noiseless) emulation, IQAE α = 0.05, 200 runs, equal query budget), and Sobol is
  competitive. The table's best-classical values are not the best classical results on its
  four non-rare targets: scrambled-Sobol importance sampling (adb-base, 2,000
  replications) is lower still, and below IW-IQAE's table value on all four (brief's
  proposal: expected loss 0.0040, joint attachment 0.0159; loss² proposal: Pr(L > USD 80m)
  0.0134, stop-loss 0.0081). The table's 2.0–2.6× lead over stratified IS on
  Pr(L > USD 80m) and the stop-loss therefore does not survive a Sobol baseline (with
  IW-IQAE re-run for 20,000 runs, best classical / IW-IQAE RMSE on these two targets is
  0.38–1.07× at α = 1e-6 over the four proposals; `docs/CLASSICAL_EXTENSION.md`
  section 5.7). The exponential tilts do not help expected loss or joint attachment. We
  report this rather than hide it.
```

Evidence:

- `docs/V2_NOTES.md:55`: `0.022 | **0.005 (stratified IS)**`
- `results/classical_extension/tilt_benchmark.md:508`: `| 0.0217 | 0.0047 (Stratified IS)`
- `docs/V2_NOTES.md:52`: `0.017** | 0.045 (stratified IS)`
- `docs/V2_NOTES.md:53`: `0.019** | 0.039 (stratified IS)`
- `results/classical_extension/tilt_benchmark.md:508`: `brief IS (Sobol): 0.0040`
- `results/classical_extension/tilt_benchmark.md:509`: `brief IS (Sobol): 0.0159`
- `results/classical_extension/tilt_benchmark.md:510`: `loss^2 IS (Sobol): 0.0134`
- `results/classical_extension/tilt_benchmark.md:511`: `loss^2 IS (Sobol): 0.0081`
- `docs/CLASSICAL_EXTENSION.md:170`: `Sobol numbers are sampled (2,000 replications`
- `docs/CLASSICAL_EXTENSION.md:188`: `0.38-1.07x at alpha = 1e-6`
- `docs/CLASSICAL_EXTENSION.md:188`: `Both tilts are **worse** than the brief's proposal on expected loss and joint attachment`
- `results/classical_extension/tilt_benchmark.md:8`: `classical 2000 per cell; IW-IQAE 20000 runs per cell`
- `results/v2_results.json:4`: `"reps_quantum": 200`
- `jointloss/iqae.py:38`: `alpha=0.05, shots=100`
- `results/v2_results.json:1710`: `"IW-IQAE": 0.02171769318862332`
- `results/v2_results.json:1715`: `"Stratified IS": 0.004675977803795493`
- `results/v2_results.json:1728`: `"IW-IQAE": 0.017125034650146063`
- `results/v2_results.json:1733`: `"Stratified IS": 0.04510890341451669`
- `results/v2_results.json:1737`: `"IW-IQAE": 0.0194957471758863`
- `results/v2_results.json:1742`: `"Stratified IS": 0.0387448739040853`

Derivation: 'About 4.6x' = 0.0217 / 0.0047 (published IW-IQAE and best classical, unrounded; the file's table shows 0.022 / 0.005 and its text said 'about 4x'). Best classical here = tilt_benchmark.md section 9 'best classical here' column (expected loss: brief IS Sobol 0.0040; joint attachment: brief IS Sobol 0.0159; Pr(L>80m): loss^2 IS Sobol 0.0134; stop-loss: loss^2 IS Sobol 0.0081). '2.0-2.6x' = stratified IS / IW-IQAE from the unrounded v2_results.json values, adb-base: 0.045109/0.017125 = 2.63 (Pr(L>80m)) and 0.038745/0.019496 = 1.99 (stop-loss). 0.38-1.07x = range of best-classical / IW-IQAE RMSE over the four proposals at alpha 1e-6 for the two tail targets (0.88, 1.00, 0.48, 1.07 and 0.38, 1.06, 0.50, 0.65; tilt_benchmark.md section 9). Recomputed from v2_results.json (adb-base): 0.021718/0.004676 = 4.64; 0.045109/0.017125 = 2.63; 0.038745/0.019496 = 1.99. 0.38-1.07x recomputed from tilt_benchmark.json (extra_targets_adb_base: best of the eight classical cells / IW-IQAE RMSE at alpha 1e-6: 0.883, 1.000, 0.481, 1.068 for Pr(L>80m) and 0.379, 1.060, 0.500, 0.649 for the stop-loss).

Reconciliation of the two earlier proposals: S1's append only qualifies the sentence; it leaves the table's rows 6-8 (IW-IQAE 'ahead' of the best classical on Pr(L>80m), stop-loss, joint attachment) uncorrected although S1 section 5.7 shows the Sobol baseline removes the lead. Added here (S1 numbers only).

Earlier proposals covering this sentence: S1 8.2 (lines 63-64: 'append (ideal emulation, equal query budget, adb-base; the exponential tilts ... do not help expected loss)'); the Sobol result on the other targets is S1 section 5.7 / 8.3 (proposal bullets 191-193) and is not proposed for this table by either list.

### V2-10 · docs/V2_NOTES.md:65-67

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```markdown
* The two extra classical baselines (IS with a loss² tilt, and stratified IS with pilot-based
  Neyman allocation) are stronger than the brief's four on several targets. They are included
  so the quantum method is compared against the best classical methods, not only the easiest.
```

Proposed replacement:

```markdown
* The two extra classical baselines (IS with a loss² tilt, and stratified IS with
  pilot-based Neyman allocation) are stronger than the brief's four on several targets,
  but they are not the strongest classical samplers: the equal-budget table contains only
  Monte Carlo, Sobol, importance sampling (brief's proposal) and stratified IS, so "best
  classical" there means the best of those four. Stronger practical samplers exist for the
  rare tail (`docs/CLASSICAL_EXTENSION.md`): at these budgets an analytic exponential tilt
  per peril lowers the exact i.i.d. relative RMSE of importance sampling by 5.5–12.2×
  against the brief's proposal, and scrambled Sobol points bring the sampled RMSE (2,000
  replications) a further 2.6–3.0× below that exact i.i.d. value.
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:22`: `falls 5.5-12.2×`
- `docs/CLASSICAL_EXTENSION.md:9`: `2.6-3.0× below i.i.d.`
- `run_benchmarks_v2.py:139`: `("MC", BRIEF_METHODS["MC"]), ("Sobol", BRIEF_METHODS["Sobol"])`
- `run_benchmarks_v2.py:144`: `cl["Stratified IS"] = rel_rmse`
- `results/classical_extension/tilt_benchmark.md:27`: `0.145 | 0.118 | 0.0573 | 0.0119`
- `results/classical_extension/tilt_benchmark.md:29`: `0.0963 | 0.0659 | 0.0342 | 0.0175`

Derivation: 5.5-12.2x = exact i.i.d. RMSE of the brief's proposal / exact i.i.d. RMSE of the per-peril tilt at M (sqrt(relvar ratio): 7.83, 12.16, 7.33, 5.49, 7.39; Stage 1 Summary item 5). 2.6-3.0x = exact i.i.d. RMSE of the per-peril tilt / sampled scrambled-Sobol RMSE (2.591, 2.577, 2.997, 2.741, 2.586; Summary item 1). Sampled i.i.d. / Sobol (the cells of the V2-07 table) would give 2.50-2.92x, so both bases are labelled exact / sampled. Recomputed: exact brief/per-peril 5.493-12.16; exact per-peril i.i.d. / sampled Sobol 2.577-2.997; sampled i.i.d. / sampled Sobol 2.50-2.92 (not used).

Reconciliation of the two earlier proposals: S2's optional edit for the analogous proposal.html:108 would add primitive-level and latent-factor samplers and the DP as comparators; not carried (rule 3). S1's '5-12x' is written with the exact range 5.5-12.2x.

Earlier proposals covering this sentence: S1 8.2 (lines 65-67); S2: none (S2 'optional consistency edits' for proposal line 108 only).

### V2-11 · docs/V2_NOTES.md:68-69

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** low

Current (verbatim):

```markdown
* RMSE spikes in the plot are the rare (about 1–2%) IQAE runs whose confidence interval
  missed. Medians are smooth; coverage is listed per cell in the JSON.
```

Proposed replacement:

```markdown
* RMSE spikes on the IQAE and IW-IQAE curves of the plot (ideal (noiseless) emulation,
  IQAE α = 0.05, 200 runs per point, budgets in oracle queries; the IW-IQAE curve uses the
  loss² proposal) come from rare runs with a gross error, where the confidence interval
  missed: for IW-IQAE about 3e-4 to 5e-4 of runs have an error above 50% (32 and 49 of
  100,000 runs for the loss² and the brief's proposal, adb-base), against 0.6–1.0% of runs
  that miss the interval over the five scenarios (loss² proposal, 20,000 runs per cell;
  1.0% on adb-base). Medians are smooth; coverage is listed per cell in the JSON. The
  classical curves are Monte Carlo, Sobol, importance sampling (brief's and loss²
  proposals) and stratified IS; the stronger samplers of `docs/CLASSICAL_EXTENSION.md` are
  not plotted.
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:130`: `| 49 (4.9e-04`
- `docs/CLASSICAL_EXTENSION.md:136`: `| 32 (3.2e-04`
- `docs/CLASSICAL_EXTENSION.md:126`: `100,000 runs per configuration`
- `results/classical_extension/tilt_benchmark.md:64`: `| 8/20000 | 0.9901 |`
- `results/classical_extension/tilt_benchmark.md:72`: `| 7/20000 | 0.9940 |`
- `run_benchmarks_v2.py:24`: `Q_REPS = 5 * REPS`
- `results/v2_results.json:4`: `"reps_quantum": 200`
- `jointloss/iqae.py:38`: `alpha=0.05, shots=100`
- `results/classical_extension/tilt_benchmark.md:8`: `classical 2000 per cell; IW-IQAE 20000 runs per cell`
- `make_plots_v2.py:32`: `("IW-IQAE (loss²)"`
- `make_plots_v2.py:29`: `("Stratified IS", "#e87ba4"`
- `make_plots_v2.py:28`: `("Importance (loss²)"`

Derivation: Gross-error rates: Stage 1 section 5.4 (adb-base, alpha 0.05, 100,000 runs): loss^2 32 (3.2e-04), brief 49 (4.9e-04) runs above 50% error -> 'about 3e-4 to 5e-4'. Interval-miss rate = 1 - coverage of the loss^2 cells at alpha 0.05 (tilt_benchmark.md section 2, 20,000 runs, mean calls ~ M): adb-base 0.9901 -> 0.99% (1.0%), adb-independent 0.9940 -> 0.60%, adb-common-shock 0.9916, adb-rain-stress 0.9903, adb-rain-cover 0.9938 -> 0.6-1.0% over the five scenarios. The plotted points are 200-run points (v2_results.json quantum_base, all five targets and 10 budgets): mean interval-miss 1.2% for IQAE and for IW-IQAE (loss^2), 0-4.5% per point, consistent with the file's original 'about 1-2%'. 200 runs per point = Q_REPS = 5 x 40. Plotted curves read from make_plots_v2.py SERIES. Recomputed: loss^2 alpha 0.05 interval misses 0.99 / 0.60 / 0.84 / 0.965 / 0.62 % (adb-base, -independent, -common-shock, -rain-stress, -rain-cover); failure study (adb-base, 100,000 runs): 32 (loss^2) and 49 (brief) above 50% error.

Reconciliation of the two earlier proposals: S1 quotes about 5e-4 (the brief's proposal); the plotted IW-IQAE curve is the loss^2 proposal (32 of 100,000 = 3.2e-4), so both rates are given. The original '(about 1-2%)' is replaced by the measured 0.6-1.0% (loss^2).

Earlier proposals covering this sentence: S1 8.3 (proposal.html:159 Figure 1 caption: 'the 1-2% of runs is a rate of confidence-interval misses at alpha = 0.05; runs with more than 50% error are rarer (about 5e-4, adb-base)' and the plotted-curve note); the same sentence in this file was listed by neither S1 nor S2.

### V2-12 · docs/V2_NOTES.md:70-71

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```markdown
* A *query* is one application of the oracle A. Per-query cost differs a lot between plain
  and weighted oracles (Section 2), so per-query advantage is not wall-clock advantage.
```

Proposed replacement:

```markdown
* A *query* is one application of the oracle A (quantum) or one sampled three-year path
  (classical). Comparisons here count oracle queries only, not gates, time or hardware:
  per-query cost differs a lot between plain and weighted oracles (Section 2) and between
  quantum and classical queries, and this instance is solved exactly in under 1 ms. A
  per-query accuracy ratio is therefore not a wall-clock or gate-count advantage, and no
  speed-up is claimed.
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:5`: `one classical query = one sampled 3-year path; one quantum query = one application of the oracle A`
- `docs/CLASSICAL_EXTENSION.md:166`: `median of 0.70-0.89 ms per scenario`
- `results/classical_extension/tilt_benchmark.md:472`: `| 0.20 | 0.94 |`

Derivation: 'Under 1 ms' = median exact-solver time 0.70-0.89 ms per scenario, re-measured on an idle machine (regeneration_check.json; docs/CLASSICAL_EXTENSION.md section 5.6).

Earlier proposals covering this sentence: S1 Summary item 6 and section 7 item 1 (no wall-clock or gate claim); not proposed for this sentence by either list.

### V2-13 · docs/V2_NOTES.md:95-95

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```markdown
**Rare tail to about 2% relative error (emulated runs, 100 shots per IQAE round):**
```

Proposed replacement:

```markdown
**Rare tail to about 2% relative error (adb-base; the accuracy, oracle-call and
Grover-power rows are ideal (noiseless) emulation counted in oracle queries only, IQAE
α = 0.05, 200 runs, 100 shots per round; the T-count and surface-code rows are gate-level
resource estimates; the classical comparison is in `docs/CLASSICAL_EXTENSION.md`):**
```

Evidence:

- `results/resources.json:82`: `"rel_rmse": 0.020008609175985088`
- `results/resources.json:88`: `"shots_per_round": 100`
- `results/v2_results.json:4`: `"reps_quantum": 200`
- `jointloss/iqae.py:38`: `alpha=0.05, shots=100`
- `results/resources.json:2`: `"scenario": "adb-base"`

Derivation: The table values equal the target_rel = 0.1 rows of v2_results.json quantum_base (plain IQAE rmse 0.0200 at 204,059.5 calls; IW-IQAE loss^2 rmse 0.01397 at 63,417 calls), i.e. 200 runs (reps_quantum) at the default alpha = 0.05. Scope split (rules lens): the accuracy, oracle-call and Grover-power rows are the emulation (query counts); the T-count and surface-code rows are gate-level resource estimates, so 'counted in oracle queries only' is not put over them. Scenario label: resources.json 'scenario': 'adb-base'.

Reconciliation of the two earlier proposals: S1 adds the qualifier below the table; it is placed in the caption here so that it precedes the numbers (self-contained). The classical reference (0.98%) goes into V2-14, next to the comparison it qualifies.

Earlier proposals covering this sentence: S1 8.2 ('Plain IQAE versus IW-IQAE(loss^2) table (line 99) ... add under the table (ideal emulation, 200 runs, alpha = 0.05; ...)') and 8.4 (V2_NOTES 99-110); S2: none.

### V2-14 · docs/V2_NOTES.md:108-110

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```markdown
*projected*, not built, to bring IW-IQAE to **4.1e9 T at 1.4% error versus 4.2e9 T at 2.0%
  for plain QAE**. That is break-even in T-count, more accurate, with 3.2× fewer queries and a
  4× shorter maximal coherent circuit.
```

Proposed replacement:

```markdown
*projected*, not built, to bring IW-IQAE (loss² proposal) to **4.1e9 T at 1.4% error
  versus 4.2e9 T at 2.0% for plain QAE** (errors and query counts: ideal (noiseless)
  emulation, 200 runs at IQAE α = 0.05, counted in oracle queries only; the T-counts are
  gate-level estimates). That is break-even in T-count with 3.2× fewer queries and a 4×
  shorter maximal coherent circuit. The accuracy edge (1.4% against 2.0%) is a 200-run
  value: over 20,000 runs the loss² IW-IQAE RMSE at α = 0.05 is 2.5% at a mean of 5.9e4
  queries (median error 0.67%), and plain IQAE was not re-run. This compares two quantum
  circuits with each other; it is not an advantage over classical sampling (adb-base):
  with the 2.04e5 paths of the plain-IQAE run, i.i.d. importance sampling with an analytic
  per-peril exponential tilt reaches 0.98% (exact), and with 5.8e4 paths (the budget of
  the 20,000-run cell, within 1%) it reaches 1.8% i.i.d. and 0.71% with one scrambled
  Sobol sequence (2,000 replications).
```

Evidence:

- `results/resources.json:82`: `"rel_rmse": 0.020008609175985088`
- `results/resources.json:102`: `"rel_rmse": 0.013966052937363192`
- `results/resources.json:83`: `"oracle_calls": 204059.5`
- `results/resources.json:103`: `"oracle_calls": 63417.0`
- `results/resources.json:84`: `"max_grover_power": 1331`
- `results/resources.json:104`: `"max_grover_power": 334`
- `results/resources.json:76`: `"t_count_total": 4085228014.5`
- `results/resources.json:77`: `"plain_t_count_total": 4215869270.0`
- `docs/V2_NOTES.md:108`: `**4.1e9 T at 1.4% error versus 4.2e9 T at 2.0%`
- `results/classical_extension/tilt_benchmark.md:64`: `| 58,981 (1.01x M) | 0.0246 [0.0214, 0.0280] | -0.0004 +- 0.0002 | 0.0067 |`
- `results/classical_extension/tilt_benchmark.md:496`: `| 0.0462 / 0.2186 | 19.69 |`
- `results/classical_extension/tilt_benchmark.md:8`: `classical 2000 per cell; IW-IQAE 20000 runs per cell`
- `results/v2_results.json:4`: `"reps_quantum": 200`
- `jointloss/iqae.py:38`: `alpha=0.05, shots=100`
- `docs/CLASSICAL_EXTENSION.md:538`: `importance sampling reaches 7.7% with the brief's proposal, 2.8% with the single tilt and 0.98% with the per-peril tilt`
- `results/resources.json:2`: `"scenario": "adb-base"`
- `results/classical_extension/tilt_benchmark.md:48`: `58,439 | 0.0180`
- `results/classical_extension/tilt_benchmark.md:48`: `0.0181 [0.0175, 0.0187]`
- `results/classical_extension/tilt_benchmark.md:48`: `0.0071 [0.0069, 0.0073]`

Derivation: 4.1e9 / 4.2e9 T, 1.4% / 2.0% and 6.3e4 / 2.0e5 calls are the file's own numbers (resources.json runs_rare_tail_2pct = v2_results.json quantum_base rows target_rel 0.1, 200 runs, alpha 0.05): 204,059.5 / 63,417 = 3.22 -> 3.2x; 1,331 / 334 = 3.99 -> 4x. 2.5% / 0.67% / 5.9e4: tilt_benchmark.md section 2, adb-base, loss^2, alpha 0.05, 20,000 runs, mean calls 58,981, RMSE 0.0246, median 0.0067. 0.98% = sqrt(relvar / n) = sqrt(19.69 / 204,059.5) = 0.00982 (exact i.i.d. RMSE, per-peril tilt, adb-base, n = the plain-IQAE calls). At IW-IQAE's own 6.3e4 queries the same sampler would give sqrt(19.69 / 63,417) = 1.76%, i.e. worse than the 200-run 1.4%, so 0.98% (3.2x the queries) cannot be read against the IW-IQAE figures; the equal-budget comparison is added: at M = 58,439 (the budget of the 20,000-run cell) per-peril i.i.d. 0.0181 (exact 0.0184) -> 1.8%, per-peril Sobol 0.0071 -> 0.71% (tilt_benchmark.md section 2). Editor: 5.8e4 paths = M = 58,439, the classical budget of the 20,000-run cell, whose own mean is 58,981 queries (1.01x M, '5.9e4'); the bracket 'the budget of the 20,000-run cell, within 1%' says so. Scope split as in V2-13: errors and query counts are emulation, the T-counts (4.1e9, 4.2e9) are gate-level estimates, so 'counted in oracle queries only' is not put over them. Final editor (consistency pass): '2.0e5 paths' -> '2.04e5 paths' (204,059.5 calls, resources.json; the exact 0.98% belongs to 2.04e5, at 2.0e5 it is 0.99%; the proposal's Table 8 and PC08 print 2.04 x 10^5).

Earlier proposals covering this sentence: S1 8.2 ('Plain IQAE versus IW-IQAE(loss^2) table (line 99) ... at 2.0e5 paths i.i.d. importance sampling with an exponential tilt per peril already reaches 0.98%') and 8.4 (V2_NOTES 99-110); S2: none.

### V2-15 · docs/V2_NOTES.md:116-117

**Scope:** other · **Basis:** stage1 · **Consequence:** medium · **Positive finding kept:** tilted-oracle

Current (verbatim):

```markdown
QAE's advantage on this problem is a fault-tolerant proposition, which we state
  plainly.
```

Proposed replacement:

```markdown
Any QAE advantage on this problem is a fault-tolerant proposition, and with
  the weighted oracle that has been built none over the strongest path-level classical
  sampler we evaluated has been shown (ideal emulation, per oracle query only; the
  emulated edge of a tilted oracle that is not built is in Section 1), which we state
  plainly.
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:41`: `the only proposal whose importance-weighted oracle has been built and costed`
- `docs/CLASSICAL_EXTENSION.md:20`: `Nothing here is a speed-up claim`

Derivation: No number. The first two sentences of the bullet are kept verbatim; only the last sentence changes. Final editor (consistency pass): 'the best classical sampler we evaluated' -> 'the strongest path-level classical sampler we evaluated' (one name for the Stage 1 sampler; 'best classical' is the label of the best of the four v2 methods); lines re-flowed to the file's hard-wrap width after the edit (no content change).

Reconciliation of the two earlier proposals: S2 #25: 'On the rare joint tail, none is shown in query count against the strongest classical importance sampler we tested (term-level sampler of Section 2.8)'; S1: 'not shown against the best classical sampler we evaluated'. 'Strongest' differs in model access (S2's primitive-level sampler vs S1's path-level samplers); S1's is used (rules 1 and 3). S1's wording was also extended with 'with the weighted oracle that has been built', so that it does not contradict the tilted-oracle emulation (positive finding), which is pointed to.

Earlier proposals covering this sentence: S1 8.2 ('Advantage sentence (line 116): replace QAE's advantage on this problem by Any QAE advantage on this problem (ideal emulation, per oracle query; not shown against the best classical sampler we evaluated, see docs/CLASSICAL_EXTENSION.md)'); S2 #25 and #24 are the proposal.html analogues.

### V2-16 · docs/V2_NOTES.md:137-137

**Scope:** provenance · **Basis:** stage1+stage2-separate · **Consequence:** low

Current (verbatim):

```markdown
Environment as run: Python 3.13, NumPy 2.x, SciPy 1.x, Qiskit 2.6.2, CPU only, seed 2026.
```

Proposed replacement:

```markdown
Environment as run for the v2 commands above: Python 3.13, NumPy 2.x, SciPy 1.x, Qiskit
2.6.2, CPU only, seed 2026. The classical extension (`docs/CLASSICAL_EXTENSION.md` section
9, `docs/SCALING_IS.md`) was run separately and writes only to
`results/classical_extension/`: `python analysis/benchmark_tilt.py --workers 14` took
about 34 min (Python 3.11.9, NumPy 2.4.6, SciPy 1.17.1, Windows-10-10.0.26200-SP0, 32
logical cores; numpy `SeedSequence` entropies 20261125 for tuning and 20261128 for
evaluation), `python analysis/benchmark_scaling_is.py --workers 8` about 1.5 min (root seed
20261125) and `python analysis/reproduce_scaling.py` about 1 min.
```

Evidence:

- `results/classical_extension/tilt_benchmark.json:12`: `"python": "3.11.9"`
- `results/classical_extension/tilt_benchmark.json:13`: `"numpy": "2.4.6"`
- `results/classical_extension/tilt_benchmark.json:14`: `"scipy": "1.17.1"`
- `results/classical_extension/tilt_benchmark.json:15`: `"platform": "Windows-10-10.0.26200-SP0"`
- `results/classical_extension/tilt_benchmark.json:16`: `"cpu_count": 32`
- `results/classical_extension/tilt_benchmark.json:17`: `"workers": 14`
- `results/classical_extension/tilt_benchmark.json:121`: `"elapsed_seconds_wall": 1754.63`
- `results/classical_extension/tilt_benchmark.json:101`: `"tuning_entropy": 20261125`
- `results/classical_extension/tilt_benchmark.json:102`: `"evaluation_entropy": 20261128`
- `docs/CLASSICAL_EXTENSION.md:587`: `33.9 min on 14 workers (idle machine)`
- `docs/SCALING_IS.md:4`: `(91 s with 8 processes on an idle machine)`
- `docs/SCALING_IS.md:63`: `(about 1 minute)`
- `results/classical_extension/scaling_is.md:11`: `` `SeedSequence(20261125, spawn_key=(domain, ids))` ``
- `results/classical_extension/scaling_is.json:8`: `"root_seed": 20261125`
- `results/classical_extension/scaling_is.json:182`: `"workers": 8`
- `results/classical_extension/regeneration_check.json:531`: `"runtime_seconds": 2036.1`
- `results/classical_extension/regeneration_check.json:46`: `"runtime_seconds": 90.9`

Derivation: 34 min = 2,036 s, 1.5 minutes = 91 s and about 1 minute = 61 s, all re-measured on an idle machine (regeneration_check.json).

Earlier proposals covering this sentence: S1 8.1/8.3 (README provenance and 'Software as run': Python 3.11.9, NumPy 2.4.6, SciPy 1.17.1, 14 workers, Windows-10-10.0.26200-SP0, 32 logical cores, about 29 min; proposal.html:299); S2: scaling_is.json meta (8 workers) and SCALING_IS.md lines 4, 59 for the Stage 2 commands.

### V2-17 · docs/V2_NOTES.md:145-147

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** low · **Positive finding kept:** crossover

Current (verbatim):

```markdown
3. **Scaling to n countries** (evaluation criterion 2): exploit conditional independence
   given shared events (the latent-factor structure of Egger et al. 2021), with tensor-train
   references for n ≥ 3 where exact enumeration is impractical.
```

Proposed replacement:

```markdown
3. **Scaling to n countries** (evaluation criterion 2): the single-factor study is in
   `docs/SCALING.md` and `docs/SCALING_IS.md`. Conditional independence given the shared
   events (the latent-factor structure of Egger et al. 2021) gives an exact conditional DP
   (about 2.5 ms at n = 20), and at 10% relative RMSE an importance sampler on the model's
   primitive variables needs fewer queries than ideal (noiseless) IQAE with the term-level
   oracle at each of the ten values of n studied (2 to 20) on P(all n exhausted) (query
   counts only, interpolated IQAE budgets at α = 0.05 and 1e-6; oracle built only for that
   target; oracle-assisted calibration). On the same basis, ideal IQAE would overtake only
   below 0.0024–0.012% relative RMSE on that target. Open: multi-factor dependence, where
   the exact DP can become expensive, with tensor-train references for n ≥ 3 and a
   comparison against importance sampling there.
```

Evidence:

- `docs/SCALING_IS.md:16`: `answers every target in about 3 ms or less (0.28 ms at n = 2, 2.5 ms at n = 20; n = 2 to`
- `results/classical_extension/scaling_is.md:29`: `pooled/exact=0.0041)) | 2.12 |`
- `docs/SCALING_IS.md:32`: `Every importance sampler needs fewer queries than IQAE at every n`
- `results/classical_extension/scaling_is.md:20`: `**43** (emp 43 [36, 52])`
- `results/classical_extension/scaling_is.md:29`: `**2,578** (emp 3,053`
- `results/classical_extension/scaling_is.md:20`: `| 3.8e4 [2.9e4, 4.2e4] | 3.6e4 [3.3e4, 3.8e4] |`
- `results/classical_extension/scaling_is.md:29`: `| 8.9e6 [7.8e6, 9.8e6] | 1.1e7 [1e7, 1.1e7] |`
- `docs/SCALING_IS.md:186`: `0.43 at n = 2 and 25.8 at n = 20, an effective factor`
- `docs/SCALING_IS.md:58`: `below 0.0024–0.012% on "all exhausted"`
- `docs/SCALING_IS.md:563`: `0.0024–0.012% on "all exhausted";`
- `docs/SCALING_IS.md:544`: `**The oracle exists for one target only.** The quantum columns`
- `docs/SCALING_IS.md:270`: `The calibration is oracle-assisted`
- `docs/SCALING_IS.md:30`: `noiseless emulation, oracle-assisted calibration`
- `results/classical_extension/scaling_crossover.json:30`: `"min_percent": 0.0024363806096014185`
- `results/classical_extension/scaling_crossover.json:36`: `"max_percent": 0.011913931331549962`
- `analysis/benchmark_scaling_is.py:44`: `NS = [2, 3, 4, 5, 6, 8, 10, 12, 15, 20]`
- `docs/SCALING_IS.md:311`: `n ∈ {2, 3, 4, 5, 6, 8, 10, 12, 15, 20}`
- `results/classical_extension/scaling_crossover.json:7`: `"iqae_budget": "interpolated (ii) at 10% relative RMSE`
- `docs/SCALING_IS.md:262`: `**(ii) Interpolated.**`
- `docs/SCALING_IS.md:449`: `1.2 ms at n = 10, 2.5 ms at n = 20`

Derivation: Committed table results/classical_extension/scaling_crossover.json (analysis/scaling_crossover.py), ranges.all_exhausted.all_n_both_alpha: min 0.00244% (n = 20, alpha 1e-6, sampler BB) and max 0.01191% (n = 2, alpha 1e-6), i.e. '0.002-0.012%'. Recomputed independently as in SCALING_IS.md section 6 item 8: eps* = relvar / (0.1 x IQAE budget at 10%), with the interpolated budgets (ii) of both alpha: P(all n exhausted), sampler (b): n = 2: 0.4318 / (0.1 x 3.8e4) = 0.0114% (alpha 0.05) and 0.0119% (alpha 1e-6); n = 20: 25.78 / (0.1 x 8.89e6) = 0.0029% and 25.78 / (0.1 x 1.06e7) = 0.0024%; range over n = 2..20 and both alpha 0.00244-0.01191% -> '0.002-0.012%' (recomputed from scaling_is.json; Summary and section 6 item 8 agree). One basis only (interpolated budgets, both alpha); no ratio quoted. The loss-target and 'at least 2' crossover phrases of the earlier proposals are wrong or alpha-specific (owner's list) and are not used; only the all-exhausted range is. DP 'about 2.5 ms' = 2.12 ms at n = 20. Label fix: the IS-vs-IQAE comparison is run at ten values n = 2, 3, 4, 5, 6, 8, 10, 12, 15, 20 (analysis/benchmark_scaling_is.py NS; scaling_is.json meta.ns), not at every integer from 2 to 20; recomputed from scaling_is.json: the exact-variance budget of BB is below the committed team-rule IQAE calls (alpha 0.05) and below the interpolated budgets of both alpha at all ten n. Basis (editor): the ordering sentence and the crossover sentence are both on the interpolated IQAE budgets (SCALING_IS.md section 2, item (ii): the number in the tables and the plot) against the exact-variance budget of sampler (b); recomputed from scaling_is.json at all ten n: BB exact budget 43, 85, 132, 185, 260, 441, 604, 799, 1,235, 2,578 against interpolated IQAE 3.6e4-1.1e7 at both alpha (and against the team-rule calls at alpha 0.05, 2.6e4-8.6e6), so the ordering holds on either basis; the crossover 0.00244-0.01191% (all n, both alpha) = scaling_crossover.json ranges.all_exhausted.all_n_both_alpha. No ratio is quoted. Final editor (consistency pass): crossover for 'all exhausted' written 0.0024-0.012% (was 0.002-0.012%): same two-significant-figure rounding as PB24 and scaling_crossover.json (0.0024364-0.0119139%).

Reconciliation of the two earlier proposals: S2's counterparts also quote the ratio 'IQAE needs 600-3,300x (committed calls) / 840-4,100x (interpolated)' and the term-level IS vs IW-IQAE comparison (0.26% vs 1.80%); neither is used here (rule 3; one basis per ratio, and no ratio is needed in an open item). The crossover range is taken from the Summary / section 6 item 8 (which the JSON supports), not from SCALING.md:76.

Earlier proposals covering this sentence: S2 #9, #10, #23, #24 (SCALING.md:88-92, proposal.html:219-220) treat the same statement; V2_NOTES open item 3 is listed by neither S1 nor S2.

### V2-18 · docs/V2_NOTES.md:153-154

**Scope:** provenance · **Basis:** stage1+stage2-separate · **Consequence:** low

Current (verbatim):

```markdown
The v2 code, benchmarks and this note were drafted with the assistance of Claude (Anthropic).
The authors are responsible for reviewing and verifying them before submission.
```

Proposed replacement:

```markdown
The v2 code, benchmarks and this note were drafted with the assistance of Claude
(Anthropic). The classical-benchmark extension (`docs/CLASSICAL_EXTENSION.md`,
`docs/SCALING_IS.md`, their code and results) and the revised comparison wording in this
note were also produced with Claude Code. The authors are responsible for reviewing and
verifying them before submission.
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:595`: `was produced with Claude Code`
- `docs/SCALING_IS.md:936`: `was done with Claude Code`

Derivation: No number. The model names given in the extension documents (Sonnet 5.5 Stage 1; Opus 5.5 Stage 2) are not repeated.

Earlier proposals covering this sentence: S1 8.3 (line 400: append 'The classical benchmarking extension was produced with Claude Code ...'); S2: none for this file. Neither list proposes this sentence for V2_NOTES.


## docs/SCALING.md

### SC-01 · docs/SCALING.md:3-3

**Scope:** provenance · **Basis:** stage2 · **Consequence:** low

Current (verbatim):

```markdown
Code: `jointloss/scaling.py`, `run_scaling.py` (about 30 s on one CPU core) → `results/scaling.json`, `results/scaling.png`.
```

Proposed replacement:

```markdown
Code: `jointloss/scaling.py`, `run_scaling.py` (about 30 s on one CPU core) → `results/scaling.json`, `results/scaling.png`.
A re-run of the committed code in a throwaway copy reproduced `targets` bit-identically,
`budget_10pct` to 6e-16 and the IQAE sweep points to 1.3e-15 (`analysis/reproduce_scaling.py` →
`results/classical_extension/reproduction.json`). Classical comparators for this study (importance
sampling, conditional Monte Carlo, exact DP): `docs/SCALING_IS.md`.
```

Evidence:

- `docs/SCALING_IS.md:69`: `` `targets` bit-identical; `budget_10pct` identical to 6e-16; IQAE sweep points to 1.3e-15 ``
- `results/classical_extension/reproduction.json:30`: `"targets_max_rel_diff": 0.0`
- `results/classical_extension/reproduction.json:31`: `"budget_10pct_max_rel_diff": 5.93356586116445e-16`
- `results/classical_extension/reproduction.json:32`: `"iqae_points_max_rel_diff": 1.2685364544729837e-15`
- `results/scaling.json:1280`: `"runtime_s": 30.4`
- `docs/SCALING_IS.md:3`: `` Code: `jointloss/scaling_is.py` ``
- `docs/SCALING_IS.md:69`: `re-run in a throwaway copy extracted from git HEAD`

Derivation: Numbers are the max relative differences recorded in reproduction.json (0.0, 5.93e-16 rounded to 6e-16, 1.27e-15 rounded to 1.3e-15). 'about 30 s' is kept as in the current text (committed run_scaling.py runtime_s = 30.4); timing is re-measured later. The re-run extracts jointloss/ and run_scaling.py from git HEAD into a temporary directory and runs them there (analysis/reproduce_scaling.py step 3), so it re-executes the same code: a reproduction, not an independent check; the wording says so.

Earlier proposals covering this sentence: S2 sec. 1 (reproduction table, Nothing in docs/SCALING.md was changed); S1 sec. 8.4 flags SCALING.md but proposes no wording; own review (file list extended by the extension).

### SC-02 · docs/SCALING.md:40-41

**Scope:** provenance · **Basis:** stage2 · **Consequence:** low

Current (verbatim):

```markdown
**Verified by full statevector simulation** at n = 2 and 3: the result equals the exact
amplitude to 1e-13.
```

Proposed replacement:

```markdown
**Verified by full statevector simulation** at n = 2 and 3: the result equals the exact amplitude to
a relative difference of 5.4e-14 (n = 2) and 1.2e-13 (n = 3); a re-run of the committed code in a
throwaway copy gave 3.8e-14 and 2.2e-13.
```

Evidence:

- `results/scaling.json:96`: `"rel_diff": 5.3982104820844874e-14`
- `results/scaling.json:101`: `"rel_diff": 1.1675650711064298e-13`
- `results/classical_extension/reproduction.json:34`: `"2": 3.834443159893346e-14`
- `results/classical_extension/reproduction.json:35`: `"3": 2.2254693344293827e-13`
- `docs/SCALING_IS.md:70`: `| Statevector check of the term oracle (from that re-run) | 3.8e-14 (n = 2), 2.2e-13 (n = 3) |`
- `docs/SCALING_IS.md:69`: `re-run in a throwaway copy extracted from git HEAD`

Derivation: results/scaling.json rel_diff 5.398e-14 (n = 2) and 1.168e-13 (n = 3) rounded to 5.4e-14 and 1.2e-13; reproduction.json re-run 3.834e-14 and 2.225e-13 rounded to 3.8e-14 and 2.2e-13. "to 1e-13" is exceeded at n = 3 in both runs. Same wording point as SC-01: the re-run is the same code in a throwaway copy, not an independent check.

Earlier proposals covering this sentence: S2 sec. 1 (statevector row); not in either earlier list as a wording change.

### SC-03 · docs/SCALING.md:51-51

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium · **Positive finding kept:** crossover

Current (verbatim):

```markdown
Grover iterations do not, so advantage remains a fault-tolerant proposition.
```

Proposed replacement:

```markdown
Grover iterations do not, so any advantage would need fault-tolerant hardware. In query count
no advantage is shown in this single-factor model at 10% relative RMSE: on P(all n exhausted),
importance sampling on the primitive variables (exact-variance budget) needs about 600–3,300× fewer
queries than IQAE (n = 2 to 20; ideal (noiseless) emulation of this term-level oracle,
oracle-assisted calibration, IQAE alpha = 0.05, committed calls; queries only, not gates, time or
hardware; `docs/SCALING_IS.md`). Ideal IQAE would overtake importance sampling only below
0.0024–0.012% relative RMSE (interpolated calls, IQAE alpha = 0.05 and 1e-6).
```

Evidence:

- `results/scaling.json:379`: `"qae_calls": 25696.5223144869`
- `results/scaling.json:997`: `"qae_calls": 8453585.351919632`
- `results/classical_extension/scaling_is.md:20`: `**43** (emp 43`
- `results/classical_extension/scaling_is.md:29`: `**2,578** (emp 3,053`
- `results/classical_extension/scaling_is.md:20`: `3.6e4 [3.3e4, 3.8e4]`
- `results/classical_extension/scaling_is.md:29`: `1.1e7 [1e7, 1.1e7]`
- `docs/SCALING_IS.md:58`: `below 0.0024–0.012% on "all exhausted"`
- `docs/SCALING_IS.md:563`: `0.0024–0.012% on "all exhausted";`
- `docs/SCALING_IS.md:285`: `* **The oracle exists for one target only.**`
- `results/classical_extension/scaling_crossover.json:30`: `"min_percent": 0.0024363806096014185`
- `results/classical_extension/scaling_crossover.json:36`: `"max_percent": 0.011913931331549962`

Derivation: 600–3,300×: committed qae_calls (results/scaling.json, team rule, alpha = 0.05) divided by the exact-variance budget of the primitive-variable sampler: 25,696.5/43.18 = 595 (n = 2) up to 8,453,585/2,577.9 = 3,279 (n = 20), monotone in n, rounded to 2 significant figures. Crossover eps* = 0.1 x (IS budget)/(IQAE budget at 10%) from IQAE cost ~ 1/eps and IS cost ~ 1/eps^2 (SCALING_IS.md sec. 6 item 8), interpolated budgets at both alpha: from 0.1 x 43.2/3.6e4 = 0.012% (n = 2, alpha = 1e-6) to 0.1 x 2,578/1.1e7 = 0.0023% (n = 20, alpha = 1e-6), rounded to 0.002–0.012%. The two bases (committed calls; interpolated calls) are kept in separate sentences. Final editor (consistency pass): crossover for 'all exhausted' written 0.0024-0.012% (was 0.002-0.012%): same two-significant-figure rounding as PB24 and scaling_crossover.json (0.0024364-0.0119139%).

Reconciliation of the two earlier proposals: S2 #1 gives only the committed-basis ratio and "none in query count"; the crossover (positive finding) is added in a separate sentence on the interpolated basis so that no sentence mixes the two bases. No S1 wording exists for this sentence.

Earlier proposals covering this sentence: S2 #1 (SCALING.md:51).

### SC-04 · docs/SCALING.md:53-53

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** high

Current (verbatim):

```markdown
## Results: rare joint tails get rarer, and that is where QAE's scaling matters
```

Proposed replacement:

```markdown
## Results: rare joint tails get rarer; plain Monte Carlo suffers most, IQAE less, importance sampling least
```

Evidence:

- `docs/SCALING.md:62`: `| 2 | 10^2 | 3.16e-05 | 3.2e+06 | 2.6e+04 | 123× |`
- `docs/SCALING.md:71`: `| 20 | 10^20 | 3.22e-10 | 3.1e+11 | 8.5e+06 | 36,787× |`
- `results/classical_extension/scaling_is.md:20`: `**43** (emp 43`
- `results/classical_extension/scaling_is.md:29`: `**2,578** (emp 3,053`
- `docs/SCALING_IS.md:19`: `* **Plain Monte Carlo is a weak baseline for a rare tail.`

Derivation: From n = 2 to 20 the 10% budget on P(all n exhausted) grows by 3.1e11/3.2e6 = 9.8e4 for plain MC, by 8.45e6/2.57e4 = 329 for IQAE (committed calls) and by 2,578/43.2 = 60 for importance sampling on the primitive variables; no number appears in the heading.

Reconciliation of the two earlier proposals: S2 #2 proposes "plain Monte Carlo suffers most, importance sampling least"; the IQAE position (between the two) is added because the growth factors 98,000 / 329 / 60 support it. No S1 conflict.

Earlier proposals covering this sentence: S2 #2 (SCALING.md:53); S1 sec. 8.4 flags docs/SCALING.md 55-76 (MC/IQAE against plain Monte Carlo) without wording.

### SC-05 · docs/SCALING.md:55-56

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium

Current (verbatim):

```markdown
Budget for 10% relative error on P(all n bonds exhausted):
* **Monte Carlo:** (1−a)/(0.01·a) samples.
```

Proposed replacement:

```markdown
Budget for 10% relative RMSE on P(all n bonds exhausted), counted in queries (samples or oracle
calls; not gates or time):
* **Plain Monte Carlo:** (1−a)/(0.01·a) samples. It pays 1/a, so it is a weak baseline for a rare
  tail.
```

Evidence:

- `docs/SCALING_IS.md:19`: `* **Plain Monte Carlo is a weak baseline for a rare tail.`
- `docs/SCALING_IS.md:554`: `  * The large factors in the MC/IQAE table come from a: plain MC pays 1/a, IQAE 1/√a, and a good importance`

Derivation: No new numbers. "Relative RMSE" and "queries" follow the convention of SCALING_IS.md (10% relative RMSE; one classical query = one sampled term outcome, one quantum query = one application of A).

Earlier proposals covering this sentence: own review; S2 Summary ("Plain Monte Carlo is a weak baseline"); S2 #3-#4 relabel the same table.

### SC-06 · docs/SCALING.md:57-58

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium

Current (verbatim):

```markdown
* **IQAE:** calls calibrated by emulating IQAE on the exact a for each n (realised RMSE ∝
  1/calls; median constant).
```

Proposed replacement:

```markdown
* **IQAE:** oracle calls from an ideal (noiseless) emulation of IQAE with the term-level oracle,
  calibrated on the exact a for each n (oracle-assisted; realised RMSE ∝ 1/calls, median constant),
  at IQAE alpha = 0.05 (committed calls, `results/scaling.json`). At alpha = 1e-6, the level of our
  official entry, the same rule needs 1.03–1.36× the calls. At alpha = 0.05 the rule is optimistic
  for IQAE: over n = 2 to 20, calls interpolated at 10% RMSE are a median 1.16× the committed calls
  (0.81–1.48×), and the cheapest configuration of the calibration grid that reached 10% needed, on
  fresh runs, a median 1.47× (0.81–1.95×) (`results/classical_extension/scaling_is.json`). Calls
  are queries, not gates or time.
* **Importance sampling on the primitive variables (IS):** exact-variance budget of the
  mechanism-mixture sampler of `docs/SCALING_IS.md`. It simulates the model's primitive variables
  and uses the shared-event structure and the cap rule, but not the exact conditional laws.
```

Evidence:

- `results/classical_extension/reproduction.json:270`: `"ratio_1e-6_over_0.05": 1.0314389477172319`
- `results/classical_extension/reproduction.json:227`: `"ratio_1e-6_over_0.05": 1.3640883767300236`
- `docs/SCALING_IS.md:72`: `| Same rule at α = 10⁻⁶ (the official entry's level), seed 2026 | 1.03–1.36× the α = 0.05 calls`
- `docs/SCALING_IS.md:258`: ``1. **(i) The team's rule** (`scaling.qae_calls`).``
- `docs/SCALING_IS.md:270`: ``* **The calibration is oracle-assisted**, as in `scaling.qae_calls`.``
- `docs/SCALING_IS.md:285`: `* **The oracle exists for one target only.**`
- `docs/SCALING_IS.md:113`: `* the primitive parameters: shared-event rate, own-event rates, step laws, rain probabilities;`
- `docs/SCALING_IS.md:115`: `* the cap rule and the event definition;`
- `docs/SCALING_IS.md:120`: ``P(aᵢ | K) of `scaling.setup` or any exact portfolio probability``
- `results/scaling.json:379`: `"qae_calls": 25696.5223144869`
- `results/scaling.json:543`: `"qae_calls": 110084.17544685904`
- `results/scaling.json:585`: `"qae_calls": 222411.24496370743`
- `results/scaling.json:749`: `"qae_calls": 758590.1922404954`
- `results/scaling.json:913`: `"qae_calls": 2048622.946742024`
- `results/scaling.json:955`: `"qae_calls": 3607903.76591693`
- `results/classical_extension/scaling_is.json:32032`: `"budget": 2935185.27188931`
- `results/classical_extension/scaling_is.json:1074`: `"budget": 38005.23540284357`
- `results/classical_extension/scaling_is.json:20414`: `"budget": 871627.9542698703`
- `results/classical_extension/scaling_is.json:28166`: `"budget": 2390981.8151819985`
- `results/classical_extension/scaling_is.json:32143`: `"mean_calls": 2914527.75`
- `results/classical_extension/scaling_is.json:12782`: `"mean_calls": 434623.75`
- `results/classical_extension/scaling_is.json:8915`: `"mean_calls": 149506.0`
- `results/classical_extension/scaling_is.json:1185`: `"mean_calls": 40806.5`
- `docs/SCALING_IS.md:515`: `So the team rule is optimistic for IQAE`

Derivation: 1.03–1.36×: reproduction.json team rule re-run at alpha = 1e-6 over alpha = 0.05, min 1.0314 (n = 5) and max 1.3641 (n = 4) on P(all n exhausted); the same range over all n and the three targets. 1.16× (0.81–1.48×): interpolated budget (ii) at alpha = 0.05 divided by the committed qae_calls for n = 2..20 (10 values on P(all n exhausted)); min 0.8135 (n = 15), max 1.4790 (n = 2), median of the ten ratios (n = 8: 1.149, n = 12: 1.167) = 1.158. 1.47× (0.81–1.95×): tuned_confirmed mean_calls at alpha = 0.05 divided by committed qae_calls; min 0.808 (n = 15), max 1.954 (n = 5), median = mean of n = 4 (1.358) and n = 2 (1.588) = 1.473. Both are alpha = 0.05 quantities (the committed calls are alpha = 0.05), so the row now says so, because they follow the alpha = 1e-6 sentence. 'Mildly optimistic' dropped: up to 1.95x is not mild; SCALING_IS.md section 5 says 'optimistic' (about 1.1x against interpolated calls, about 1.5x median against runnable configurations). Basis: committed calls throughout; the alpha = 1e-6 factor is the same team rule (not the interpolated alpha-ratio 0.85–1.57x of SCALING_IS.md sec. 5), so one basis is kept.

Reconciliation of the two earlier proposals: S2 #3 numbers (1.03–1.36x; 1.16x; 1.47x) were re-derived from the JSON and confirmed. S2 #4 also proposes an extra "IQAE alpha = 1e-6" column from reproduction.json; that would introduce a third basis next to the committed calls and the interpolated budgets, so the alpha = 1e-6 effect is stated as a factor on the committed rule instead.

Earlier proposals covering this sentence: S2 #3 (SCALING.md:57-58); S2 #4 (IS column, new bullet text).

### SC-07 · docs/SCALING.md:60-71

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** high · **Positive finding kept:** crossover

Current (verbatim):

```markdown
| n | annual states | a = P(all exhausted) | MC samples | IQAE calls | MC / IQAE | qubits | CX(A) | CX(Q) |
|---|---|---|---|---|---|---|---|---|
| 2 | 10^2 | 3.16e-05 | 3.2e+06 | 2.6e+04 | 123× | 15 | 142 | 1012 |
| 3 | 10^3 | 5.25e-06 | 1.9e+07 | 6.8e+04 | 280× | 19 | 210 | 1648 |
| 4 | 10^4 | 1.46e-06 | 6.8e+07 | 1.1e+05 | 621× | 23 | 280 | 2410 |
| 5 | 10^5 | 5.42e-07 | 1.8e+08 | 2.2e+05 | 829× | 27 | 350 | 3304 |
| 6 | 10^6 | 1.85e-07 | 5.4e+08 | 3.7e+05 | 1,460× | 31 | 420 | 4326 |
| 8 | 10^8 | 3.62e-08 | 2.8e+09 | 7.6e+05 | 3,645× | 39 | 560 | 5918 |
| 10 | 10^10 | 1.16e-08 | 8.6e+09 | 1.4e+06 | 6,067× | 47 | 700 | 7236 |
| 12 | 10^12 | 4.83e-09 | 2.1e+10 | 2.0e+06 | 10,109× | 55 | 840 | 8544 |
| 15 | 10^15 | 1.71e-09 | 5.8e+10 | 3.6e+06 | 16,194× | 67 | 1050 (fit) | – |
| 20 | 10^20 | 3.22e-10 | 3.1e+11 | 8.5e+06 | 36,787× | 87 | 1400 | 13776 |
```

Proposed replacement:

```markdown
| n | annual states | a = P(all exhausted) | plain MC samples | IQAE calls (alpha = 0.05) | plain MC / IQAE | IS on primitives | IQAE / IS | qubits | CX(A) | CX(Q) |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 10^2 | 3.16e-05 | 3.2e+06 | 2.6e+04 | 123× | 43 | 595× | 15 | 142 | 1012 |
| 3 | 10^3 | 5.25e-06 | 1.9e+07 | 6.8e+04 | 280× | 85 | 801× | 19 | 210 | 1648 |
| 4 | 10^4 | 1.46e-06 | 6.8e+07 | 1.1e+05 | 621× | 132 | 832× | 23 | 280 | 2410 |
| 5 | 10^5 | 5.42e-07 | 1.8e+08 | 2.2e+05 | 829× | 185 | 1,202× | 27 | 350 | 3304 |
| 6 | 10^6 | 1.85e-07 | 5.4e+08 | 3.7e+05 | 1,460× | 260 | 1,428× | 31 | 420 | 4326 |
| 8 | 10^8 | 3.62e-08 | 2.8e+09 | 7.6e+05 | 3,645× | 441 | 1,719× | 39 | 560 | 5918 |
| 10 | 10^10 | 1.16e-08 | 8.6e+09 | 1.4e+06 | 6,067× | 604 | 2,352× | 47 | 700 | 7236 |
| 12 | 10^12 | 4.83e-09 | 2.1e+10 | 2.0e+06 | 10,109× | 799 | 2,564× | 55 | 840 | 8544 |
| 15 | 10^15 | 1.71e-09 | 5.8e+10 | 3.6e+06 | 16,194× | 1,235 | 2,921× | 67 | 1050 (fit) | – |
| 20 | 10^20 | 3.22e-10 | 3.1e+11 | 8.5e+06 | 36,787× | 2,578 | 3,279× | 87 | 1400 | 13776 |

Budgets are queries (samples or oracle calls), not gates or time, for 10% relative RMSE. IQAE: ideal
(noiseless) emulation of the term-level oracle with oracle-assisted calibration, IQAE alpha = 0.05
(committed calls, `results/scaling.json`). IS on primitives: exact-variance budget of the importance
sampler on the model's primitive variables (`docs/SCALING_IS.md`). Both ratios use these committed
calls. At 10% relative RMSE importance sampling needs far fewer queries than IQAE. Ideal IQAE would
overtake importance sampling only below 0.0024–0.012% relative RMSE (interpolated calls, IQAE alpha =
0.05 and 1e-6).
```

Evidence:

- `results/classical_extension/scaling_is.md:20`: `**43** (emp`
- `results/scaling.json:379`: `"qae_calls": 25696.5223144869`
- `results/classical_extension/scaling_is.md:21`: `**85** (emp`
- `results/scaling.json:501`: `"qae_calls": 67890.12323392919`
- `results/classical_extension/scaling_is.md:22`: `**132** (emp`
- `results/scaling.json:543`: `"qae_calls": 110084.17544685904`
- `results/classical_extension/scaling_is.md:23`: `**185** (emp`
- `results/scaling.json:585`: `"qae_calls": 222411.24496370743`
- `results/classical_extension/scaling_is.md:24`: `**260** (emp`
- `results/scaling.json:707`: `"qae_calls": 370848.3623760988`
- `results/classical_extension/scaling_is.md:25`: `**441** (emp`
- `results/scaling.json:749`: `"qae_calls": 758590.1922404954`
- `results/classical_extension/scaling_is.md:26`: `**604** (emp`
- `results/scaling.json:791`: `"qae_calls": 1421457.93627428`
- `results/classical_extension/scaling_is.md:27`: `**799** (emp`
- `results/scaling.json:913`: `"qae_calls": 2048622.946742024`
- `results/classical_extension/scaling_is.md:28`: `**1,235** (emp`
- `results/scaling.json:955`: `"qae_calls": 3607903.76591693`
- `results/classical_extension/scaling_is.md:29`: `**2,578** (emp`
- `results/scaling.json:997`: `"qae_calls": 8453585.351919632`
- `results/classical_extension/scaling_is.md:20`: `3.6e4 [3.3e4, 3.8e4]`
- `results/classical_extension/scaling_is.md:29`: `1.1e7 [1e7, 1.1e7]`
- `docs/SCALING_IS.md:563`: `0.0024–0.012% on "all exhausted";`
- `docs/SCALING_IS.md:30`: `noiseless emulation, oracle-assisted calibration, calls interpolated at 10% RMSE). The classical figure is an`
- `results/classical_extension/scaling_crossover.json:30`: `"min_percent": 0.0024363806096014185`
- `results/classical_extension/scaling_crossover.json:36`: `"max_percent": 0.011913931331549962`

Derivation: New cells only; all other cells are verbatim from the current table. IS on primitives = exact-variance budget (relvar/0.01) of sampler (b), rounded to an integer (scaling_is.md table; unrounded 43.18, 84.78, 132.39, 185.06, 259.72, 441.32, 604.42, 798.87, 1,235.34, 2,577.95). IQAE / IS = committed qae_calls (results/scaling.json) divided by the unrounded budget, e.g. 25,696.5/43.178 = 595, 8,453,585/2,577.95 = 3,279 (the same unrounded-input convention as the existing MC / IQAE column). Crossover as in SC-03 (interpolated budgets, both alpha), kept in a separate sentence from the committed-basis ratio. Final editor (consistency pass): crossover for 'all exhausted' written 0.0024-0.012% (was 0.002-0.012%): same two-significant-figure rounding as PB24 and scaling_crossover.json (0.0024364-0.0119139%); table header 'α' -> 'alpha': the other rows of docs/SCALING.md and this row's caption use the word.

Reconciliation of the two earlier proposals: S2 #4 proposes adding IQAE alpha = 1e-6, IS-on-primitives and exact-DP (ms) columns and replacing MC / IQAE by IQAE / IS. Resolved by one basis per ratio: only committed calls are tabulated (alpha = 1e-6 appears as a factor in SC-06), the DP time is stated in SC-10 (timings are re-measured later and should not sit in ten cells), and the plain MC / IQAE column is kept, relabelled "plain", because it is a valid and reproduced comparison (SCALING_IS.md sec. 4: "broadly reproduced").

Earlier proposals covering this sentence: S2 #4 (SCALING.md:60 header and MC/IQAE column); S1 sec. 8.4 (docs/SCALING.md 55-76: ratios against plain Monte Carlo); S2 Summary table.

### SC-08 · docs/SCALING.md:74-75

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium · **Positive finding kept:** crossover

Current (verbatim):

```markdown
**P(at least 2 bonds exhausted)** *rises* with n (3.2e-5 → 2.7e-3), so its MC/IQAE ratio
  falls (129× → 12×).
```

Proposed replacement:

```markdown
**P(at least 2 bonds exhausted)** *rises* with n (3.2e-5 → 2.7e-3). At 10% relative RMSE
  (committed calls at n = 2, 5, 10, 20; ideal (noiseless) emulation, IQAE alpha = 0.05, queries
  only), IQAE needs 12–129× fewer queries than plain Monte Carlo, but 46–570× more than importance
  sampling on the primitive variables. No oracle has been built for this target, so the IQAE numbers
  assume one. Ideal IQAE would overtake importance sampling only below 0.012–0.26% relative RMSE
  (interpolated calls, IQAE alpha = 0.05 and 1e-6). Details: `docs/SCALING_IS.md`.
```

Evidence:

- `results/scaling.json:419`: `"qae_calls": 24545.60969394839`
- `results/scaling.json:418`: `"mc_samples": 3161151.0228263107`
- `results/scaling.json:1037`: `"qae_calls": 3038.168113223954`
- `results/scaling.json:1036`: `"mc_samples": 37331.65565857505`
- `results/classical_extension/scaling_is.md:64`: `**43** (emp 44`
- `results/classical_extension/scaling_is.md:73`: `**67** (emp 71`
- `results/classical_extension/scaling_is.md:64`: `3.7e4 [3.4e4, 4e4]`
- `results/classical_extension/scaling_is.md:73`: `2,602 [2,388, 3,246]`
- `docs/SCALING_IS.md:285`: `* **The oracle exists for one target only.**`
- `docs/SCALING_IS.md:544`: `4. **The oracle exists for one target only.** The quantum columns for "at least 2" and the loss target assume`
- `docs/SCALING_IS.md:58`: `below 0.0024–0.012% on "all exhausted"`
- `docs/SCALING.md:75`: `falls (129× → 12×).`
- `results/classical_extension/scaling_crossover.json:137`: `"min_percent": 0.011572372871103907`
- `results/classical_extension/scaling_crossover.json:143`: `"max_percent": 0.2562340027679061`

Derivation: 12–129×: committed mc_samples/qae_calls = 128.8 (n = 2) and 12.3 (n = 20), as in the current text. 46–570×: committed qae_calls divided by the exact-variance budget of sampler (b): 24,545.6/43.18 = 568.5 (n = 2), 10,489/62.97 = 167 (n = 5), 5,062/67.36 = 75 (n = 10), 3,038.2/66.68 = 45.6 (n = 20); committed calls exist for n = 2, 5, 10, 20 only. Crossover: eps* = 0.1 x IS budget / IQAE budget (interpolated): 0.1 x 43.18/3.7e4 = 0.0117% (n = 2, alpha = 1e-6) to 0.1 x 66.68/2,602 = 0.256% (n = 20, alpha = 0.05), rounded to 0.01–0.26%. Final editor (consistency pass): crossover for 'at least 2' written 0.012-0.26% (was 0.01-0.26%): same rounding as PB24 and scaling_crossover.json (0.0115724-0.2562340%).

Reconciliation of the two earlier proposals: S2 #5 numbers (12–129x, 46–570x) confirmed on the committed basis; the "oracle not built" caveat (S2 sec. 2.7, 6 item 4) and the crossover (S2 sec. 8) are added, the crossover in its own sentence on the interpolated basis.

Earlier proposals covering this sentence: S2 #5 (SCALING.md:74-75).

### SC-09 · docs/SCALING.md:76-76

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium · **Positive finding kept:** crossover

Current (verbatim):

```markdown
**P(portfolio loss > 40n)** plateaus near 0.5% (ratio about 10×).
```

Proposed replacement:

```markdown
**P(portfolio loss > 40n)** plateaus near 0.5%. At 10% relative RMSE (committed calls at n = 2, 5,
  10, 20; ideal (noiseless) emulation, IQAE alpha = 0.05, queries only), IQAE needs 6–10× fewer
  queries than plain Monte Carlo, but 2.5–27× more than two-step latent-factor importance sampling,
  which uses the same conditional laws as the oracle. No oracle has been built for this target, so
  the IQAE numbers assume one. Ideal IQAE would overtake that sampler below 0.25–3.4% relative RMSE
  (interpolated calls, IQAE alpha = 0.05 and 1e-6). Details: `docs/SCALING_IS.md`.
```

Evidence:

- `results/scaling.json:459`: `"qae_calls": 1308.419398144985`
- `results/scaling.json:871`: `"qae_calls": 2204.5089502014566`
- `results/scaling.json:1077`: `"qae_calls": 2041.3045463248086`
- `results/scaling.json:458`: `"mc_samples": 8201.014090685914`
- `results/scaling.json:1076`: `"mc_samples": 19634.366390876716`
- `results/classical_extension/scaling_is.md:108`: `**524** (emp 569`
- `results/classical_extension/scaling_is.md:114`: `**83** (emp 85`
- `results/classical_extension/scaling_is.md:108`: `1,533 [1,327, 1,852]`
- `results/classical_extension/scaling_is.md:117`: `**81** (emp 83`
- `results/classical_extension/scaling_is.md:117`: `3,219 [2,957, 3,455]`
- `docs/SCALING_IS.md:565`: `0.25–3.4% on the loss target (3.3–3.4% at n = 2, 0.25–0.66% for n ≥ 5`
- `docs/SCALING_IS.md:58`: `below 0.0024–0.012% on "all exhausted"`
- `docs/SCALING_IS.md:544`: `4. **The oracle exists for one target only.** The quantum columns for "at least 2" and the loss target assume`
- `docs/SCALING_IS.md:203`: `This is exactly the information the quantum term oracle loads through its K-multiplexed loaders.`
- `docs/SCALING.md:76`: `* **P(portfolio loss > 40n)** plateaus near 0.5% (ratio about 10×).`

Derivation: 6–10×: committed mc_samples/qae_calls = 6.27 (n = 2), 9.23 (n = 5), 8.97 (n = 10), 9.62 (n = 20). 2.5–27×: committed qae_calls / exact-variance budget of GL (c): 1,308.4/524.06 = 2.5 (n = 2), 2,016/134.0 = 15.0 (n = 5), 2,204.5/82.83 = 26.6 (n = 10), 2,041.3/81.09 = 25.2 (n = 20). Crossover 0.25–3.4%: eps* = 0.1 x GL budget / IQAE (interpolated) budget, 0.1 x 524/1,533 = 3.4% (n = 2, alpha = 0.05) to 0.1 x 81.1/3,219 = 0.25% (n = 20, alpha = 1e-6); computed from scaling_is.json over n = 2..20 and both alpha: min 0.252%, max 3.42%.

Reconciliation of the two earlier proposals: S2 #6 closes with "Below roughly 0.4–4% relative RMSE" while S2 Summary, sec. 4 and sec. 6 item 8 give 0.25–3.4% and the JSON gives 0.252–3.419% over n = 2..20 and both alpha; the supported 0.25–3.4% is used (sec. 6 item 8's "0.4–0.7% for n >= 5" holds for alpha = 0.05 only; at alpha = 1e-6 it is 0.25–0.43%). The IQAE/GL ratio is on the committed basis, the crossover on the interpolated one, in separate sentences.

Earlier proposals covering this sentence: S2 #6 (SCALING.md:76).

### SC-10 · docs/SCALING.md:82-82

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium

Current (verbatim):

```markdown
**For this single-factor model, a classical conditional DP is also exact and polynomial.**
```

Proposed replacement:

```markdown
**For this single-factor model, a classical conditional DP is also exact and polynomial**: about
   0.3 ms at n = 2 and about 2.5 ms at n = 20 for all targets on one core, so no sampling, classical
   or quantum, is needed to answer them.
```

Evidence:

- `results/classical_extension/scaling_is.md:637`: `| 2 | 0.27 | 0.0968 |`
- `results/classical_extension/scaling_is.md:646`: `| 20 | 2.12 | 7.59 |`
- `docs/SCALING_IS.md:16`: `answers every target in about 3 ms or less (0.28 ms at n = 2, 2.5 ms at n = 20; n = 2 to`
- `docs/SCALING_IS.md:17`: `Sampling of any kind, classical or quantum, is not needed here.`
- `docs/SCALING_IS.md:449`: `1.2 ms at n = 10, 2.5 ms at n = 20`

Derivation: Median wall-clock of the exact DP for all six targets, one core, shared machine: 0.27 ms (n = 2) and 2.12 ms (n = 20); written as "about" per the timing convention (re-measured later).

Earlier proposals covering this sentence: S2 #7 (SCALING.md:82).

### SC-11 · docs/SCALING.md:85-87

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** low

Current (verbatim):

```markdown
Its width (4n + 7) and
   gate count (about 70 CX per country) grow linearly in n, and linearly in the number of
   latent-factor qubits.
```

Proposed replacement:

```markdown
Its width (4n + 7) and gate
   count (about 70 CX per country) grow linearly in n, and linearly in the number of latent-factor
   qubits. The classical DP uses exactly the information the oracle loads (the latent law and each
   country's conditional law) and returns every target exactly.
```

Evidence:

- `docs/SCALING_IS.md:203`: `This is exactly the information the quantum term oracle loads through its K-multiplexed loaders.`
- `docs/SCALING_IS.md:521`: `1. **Structure-aware against structure-aware.** The quantum term oracle loads P(K), P(S), each country's`
- `results/classical_extension/scaling_is.md:646`: `| 20 | 2.12 | 7.59 |`

Derivation: No new numbers; the sentence added states the information parity of SCALING_IS.md sec. 2.4 and sec. 6 item 1 (the oracle loads the latent law and the per-country conditional laws, which is the DP's input).

Reconciliation of the two earlier proposals: S2 #8 appends a DP time ("about 2.5 ms at n = 20"); that figure is already stated once in SC-10, so here only the information-parity statement is added (one timing, re-measured later).

Earlier proposals covering this sentence: S2 #8 (SCALING.md:85-87).

### SC-12 · docs/SCALING.md:88-91

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** high · **Positive finding kept:** crossover

Current (verbatim):

```markdown
3. **Where a quantum route matters.** With many factors, heterogeneous pairwise links or
   data-driven copulas, the treewidth grows and exact DP becomes exponential. Sampling is then
   the only option. QAE's 1/√a versus Monte Carlo's 1/a matters most exactly where the brief
   says the bottleneck is, because the joint-tail amplitude a shrinks with n.
```

Proposed replacement:

```markdown
3. **Where a quantum route might matter.** With many factors, heterogeneous pairwise links or
   data-driven copulas, the treewidth can grow and exact DP can become exponential. Sampling is then
   needed, and the relevant classical baseline is importance sampling, not plain Monte Carlo. In
   this model importance sampling removes most of the 1/a cost: on P(all n exhausted) at n = 20 and
   10% relative RMSE an importance sampler on the primitive variables needs about 2,600 samples
   against 8.5e+06 IQAE calls (ideal (noiseless) emulation of the term-level oracle, oracle-assisted
   calibration, IQAE alpha = 0.05, queries only; committed calls). A quantum advantage there has to
   be shown against importance sampling; it does not follow from 1/√a versus 1/a. IQAE's cost grows
   like 1/ε and importance sampling's like 1/ε², so ideal IQAE would overtake importance sampling
   below 0.0024–0.012% relative RMSE on this target (interpolated calls, IQAE alpha = 0.05 and 1e-6).
```

Evidence:

- `results/scaling.json:997`: `"qae_calls": 8453585.351919632`
- `docs/SCALING.md:71`: `| 20 | 10^20 | 3.22e-10 | 3.1e+11 | 8.5e+06 | 36,787× |`
- `results/classical_extension/scaling_is.md:29`: `**2,578** (emp 3,053`
- `results/classical_extension/scaling_is.md:29`: `1.1e7 [1e7, 1.1e7]`
- `results/classical_extension/scaling_is.md:20`: `**43** (emp 43`
- `results/classical_extension/scaling_is.md:20`: `3.6e4 [3.3e4, 3.8e4]`
- `docs/SCALING_IS.md:563`: `0.0024–0.012% on "all exhausted";`
- `docs/SCALING_IS.md:578`: `Whether QAE then beats importance sampling, rather than plain Monte Carlo, is open and has to be shown.`
- `docs/SCALING_IS.md:554`: `  * The large factors in the MC/IQAE table come from a: plain MC pays 1/a, IQAE 1/√a, and a good importance`
- `docs/SCALING_IS.md:57`: `* Nothing beyond 10% relative RMSE. IQAE's cost grows like 1/ε and IS's like 1/ε², so ideal IQAE overtakes at`
- `results/classical_extension/scaling_crossover.json:30`: `"min_percent": 0.0024363806096014185`
- `results/classical_extension/scaling_crossover.json:36`: `"max_percent": 0.011913931331549962`

Derivation: About 2,600: exact-variance budget of sampler (b) at n = 20 is 2,577.95; 8.5e+06 = committed qae_calls 8,453,585 (as printed in the existing table); 0.002–0.012%: eps* = 0.1 x IS budget / interpolated IQAE budget, as in SC-03. The committed-basis comparison and the interpolated-basis crossover are in separate sentences. Stage 2's clause on conditional Monte Carlo (1.8e+10 latent draws at n = 20) is omitted for length. Final editor (consistency pass): crossover for 'all exhausted' written 0.0024-0.012% (was 0.002-0.012%): same two-significant-figure rounding as PB24 and scaling_crossover.json (0.0024364-0.0119139%).

Reconciliation of the two earlier proposals: S2 #9 has no crossover; the positive finding (ideal IQAE ahead below 0.002–0.012%) is added. S2 #9 quotes 8.5e6 IQAE calls against 2,600 samples on one basis (committed calls), which is kept.

Earlier proposals covering this sentence: S2 #9 (SCALING.md:88-91); S1 sec. 8.4 flags docs/SCALING.md 55-76 and 92 only.

### NEW-C1-04 · docs/SCALING.md:92-93

**Scope:** scaling-study · **Basis:** none · **Consequence:** low

Current (verbatim):

```markdown
Its weight
   bound W needs a maximum over paths, which we computed by enumeration at n = 2 only.
```

Proposed replacement:

```markdown
The weight bound W of IW-QAE needs a maximum over paths, which we computed
   by enumeration at n = 2 only.
```

Evidence:

- `docs/V2_NOTES.md:26`: `W = max f·w`
- `docs/SCALING.md:93`: `bound W needs a maximum over paths, which we computed by enumeration at n = 2 only.`

Derivation: Wording only, no number. The row SC-13 replaces the first sentence of item 4 and its proposed text ends with the pointer sentence 'Details: `docs/CLASSICAL_EXTENSION.md`.'; the unchanged next sentence begins 'Its weight bound W', so after SC-13 'Its' would attach to that document instead of IW-QAE. W is the IW-QAE normaliser max f.w (docs/V2_NOTES.md line 26); the claim that it was computed by enumeration at n = 2 only is kept as it is.

Reconciliation of the two earlier proposals: The drafter listed SCALING.md 92-94 ('Its weight ...') as unchanged because the W-bound sentences stay true; they do, but their antecedent is lost by SC-13. The sentence that follows ('A factor-conditional bound is Phase 2 work.') is unchanged.

Earlier proposals covering this sentence: completeness lens.

### SC-13 · docs/SCALING.md:92-92

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium · **Positive finding kept:** tilted-oracle

Current (verbatim):

```markdown
4. **IW-QAE** (docs/V2_NOTES.md) gains a further 2.6–4× on the rare tail at n = 2.
```

Proposed replacement:

```markdown
4. **IW-QAE** (docs/V2_NOTES.md) gains 2.6–4× over plain QAE on the rare tail at n = 2 (adb-base,
   the amplitude gain of the grid-snapped weights for the brief's and the loss² proposals), which is
   a gain over plain QAE, not over classical sampling. At n = 2 (the two-country model with the
   annual-level weighted oracle of docs/V2_NOTES.md, not this note's term-level oracle), in ideal
   (noiseless) emulation at an equal mean budget of oracle queries (queries only, not gates or time;
   IQAE alpha = 1e-6; range over the five benchmark scenarios), IW-IQAE with the brief's proposal is
   2.3–3.6× less accurate than the strongest path-level classical sampler we evaluated (importance
   sampling with an analytic per-peril exponential tilt and one scrambled Sobol sequence of whole
   three-year paths), and IW-IQAE with the loss² proposal, the one weighted oracle that has been
   built, is 1.3–2.3× less accurate. With a tilted proposal in the weighted oracle (emulated; oracle
   not built or costed) it would be 1.1–2.7× (single tilt) and 3.8–7.7× (per-peril tilt) more
   accurate than that sampler at the same alpha. Details: `docs/CLASSICAL_EXTENSION.md`.
```

Evidence:

- `results/v2_results.json:77`: `"gain": 2.644170550595541`
- `results/v2_results.json:83`: `"gain": 3.9850004361222955`
- `docs/CLASSICAL_EXTENSION.md:70`: `| adb-base | 2.45 | 2.64 (6 bits) |`
- `docs/CLASSICAL_EXTENSION.md:70`: `4.26 | 3.99 (6 bits) |`
- `docs/CLASSICAL_EXTENSION.md:20`: `At alpha = 1e-6 IW-IQAE with the brief's proposal is 2.3–3.6× less accurate than the strongest classical sampler`
- `docs/CLASSICAL_EXTENSION.md:20`: `with the loss² proposal (the one oracle that has been built) 1.3–2.3× less accurate`
- `docs/CLASSICAL_EXTENSION.md:20`: `with the specified single tilt loaded (7 register bits, not built) 1.1–2.7× more accurate`
- `docs/CLASSICAL_EXTENSION.md:20`: `with the per-peril tilt (not built) 3.8–7.7× more accurate`
- `docs/CLASSICAL_EXTENSION.md:110`: `| IW-IQAE brief (oracle not built) | **5.26–9.57×**`
- `docs/CLASSICAL_EXTENSION.md:111`: `| IW-IQAE single tilt (oracle not built) | 23.28–53.30×`
- `docs/CLASSICAL_EXTENSION.md:112`: `| IW-IQAE per-peril tilt (oracle not built) | 57.57–231.52×`
- `docs/CLASSICAL_EXTENSION.md:113`: `| IW-IQAE loss² (oracle built and costed) | 9.83–12.61×`
- `results/classical_extension/tilt_benchmark.md:189`: `| adb-rain-stress | IW-IQAE brief | 6.80x* | 2.46x | 1.23x | 4.37x | 3.82x* | 1.03x | 0.44x | 2.16x | 0.44x |`
- `results/classical_extension/tilt_benchmark.md:193`: `| adb-rain-cover | IW-IQAE brief | 5.26x* | 1.18x | 0.73x | 2.94x | 3.76x* | 0.53x | 0.28x | 1.65x | 0.28x |`
- `results/classical_extension/tilt_benchmark.md:184`: `| adb-independent | IW-IQAE loss^2 | 12.61x | 5.11x | 1.10x | 11.12x* | 11.19x | 3.49x | 0.43x | 9.10x* | 0.43x |`
- `results/classical_extension/tilt_benchmark.md:192`: `| adb-rain-stress | IW-IQAE loss^2 | 12.12x | 4.38x | 2.20x | 7.79x* | 6.82x | 1.84x | 0.79x | 3.85x* | 0.79x |`
- `results/classical_extension/tilt_benchmark.md:186`: `| adb-common-shock | IW-IQAE tilt | 23.28x | 10.05x* | 3.39x | 16.82x | 13.94x | 4.46x* | 1.13x | 7.72x | 1.13x |`
- `results/classical_extension/tilt_benchmark.md:194`: `| adb-rain-cover | IW-IQAE tilt | 50.19x | 11.29x* | 6.99x | 28.06x | 35.78x | 5.03x* | 2.67x | 15.74x | 2.67x |`
- `results/classical_extension/tilt_benchmark.md:191`: `| adb-rain-stress | IW-IQAE peril tilt | 57.57x | 20.80x | 10.43x* | 36.99x | 32.76x | 8.85x | 3.81x* | 18.48x | 3.81x |`
- `results/classical_extension/tilt_benchmark.md:183`: `| adb-independent | IW-IQAE peril tilt | 231.52x | 93.92x | 20.13x* | 204.19x | 203.63x | 63.49x | 7.74x* | 165.67x | 7.74x |`
- `docs/CLASSICAL_EXTENSION.md:5`: `one classical query = one sampled 3-year path`
- `docs/SCALING.md:49`: `850 for the annual-level oracle`
- `docs/V2_NOTES.md:91`: `| A, importance-weighted | 52 | 24,545 |`

Derivation: 2.6–4×: both_exhausted_prob gain sqrt(1/W) of the delta = 0.25 snapped weights, adb-base, brief 2.644, loss² 3.985 (results/v2_results.json; CLASSICAL_EXTENSION.md sec. 5.1 table: 2.64 and 3.99). Ratios are Stage 1 'strongest classical RMSE / IW-IQAE RMSE' at alpha = 1e-6, equal mean query budget, min–max over the five scenarios: brief 0.28–0.44 -> IW-IQAE 1/0.44 = 2.3 to 1/0.28 = 3.6 times less accurate; loss² 0.43–0.79 -> 1.3 to 2.3 times less accurate; single tilt 1.13–2.67 -> 1.1–2.7 times more accurate; per-peril tilt 3.81–7.74 -> 3.8–7.7 times more accurate. The sentence now says that this two-country comparison uses the annual-level weighted oracle of docs/V2_NOTES.md (850 CX for plain A at n = 2, docs/SCALING.md:49), not this note's term-level oracle (142 CX at n = 2), so no Stage 1 path-level sampler is set against a scaling-study IQAE call count; 'strongest classical sampler' is labelled path-level (Stage 2's primitive-variable sampler is stronger on the same instance and is not compared). Final editor (consistency pass): 'at the same alpha' added to the last sentence (the alpha = 1e-6 of the previous sentence now also visibly applies to the tilted-oracle ratios, as in DK02); lines re-flowed to the file's hard-wrap width after the edit (no content change).

Reconciliation of the two earlier proposals: S2 #10 proposes "an importance sampler on the primitive variables is still about 7x more accurate than IW-IQAE at equal budget" (0.26% vs 1.80%). That puts the Stage 2 primitive-level sampler next to the v2 IW-IQAE figure (200 runs, alpha = 0.05), which the model-access rule forbids; it is replaced by the Stage 1 path-level comparison for the two-country sentence. S1 flags the "2.6–4x" as a gain over plain QAE and gives no SCALING.md wording.

Earlier proposals covering this sentence: S2 #10 (SCALING.md:92); S1 sec. 8.4 (docs/SCALING.md 92: "2.6–4×", gain over plain QAE); S1 sec. 8.1/8.2 for the same wording at README and V2_NOTES.


## docs/OFFICIAL_BENCHMARK.md

### OB-01 · docs/OFFICIAL_BENCHMARK.md:57-57

**Scope:** other · **Basis:** none · **Consequence:** low

Current (verbatim):

```markdown
In about 1 run in 20, an early interval excludes the true angle.
```

Proposed replacement:

```markdown
At α = 0.05, measured in ideal (noiseless) emulation over 1,500 runs per target (oracle queries only, no
hardware), about 1% of runs on the worst of the hardest public targets ended outside the evaluator's
tolerance (table below); an early interval can exclude the true angle (nominally in up to 1 run in 20).
```

Evidence:

- `docs/OFFICIAL_BENCHMARK.md:65`: `| 0.05 | 0.35 | 1.0% | 1.90 |`
- `docs/OFFICIAL_BENCHMARK.md:61`: `We measured the failure rate directly over 1,500 runs per target on the hardest public targets:`
- `submission/proposal/proposal.html:230`: `In about 1% of runs an early interval excludes the true angle`
- `docs/CLASSICAL_EXTENSION.md:580`: `` `docs/OFFICIAL_BENCHMARK.md:57` says "about 1 run in 20" while its own table (line 65) ``
- `docs/CLASSICAL_EXTENSION.md:276`: `` `docs/OFFICIAL_BENCHMARK.md` reports other rates for its own targets ``
- `jointloss/official.py:47`: `ALPHA = 1e-6`
- `docs/OFFICIAL_BENCHMARK.md:63`: `Worst P(error > tolerance) per run`

Derivation: 'about 1%' = the 'Worst P(error > tolerance) per run' of 1.0% in the alpha = 0.05 row of the file's own table (line 65), i.e. the worst of the hardest public targets, not a typical rate; 'worst' is kept in the sentence. '1 run in 20' is kept only as the nominal bound for alpha = 0.05 (1 - 0.95), which is what the current wording seems to state; it is not a measured rate. The measurement is the file's own 1,500-run study (no generator for it is in the repository, see open issues). Final editor (consistency pass): 'alpha' -> 'α' (docs/OFFICIAL_BENCHMARK.md writes α, lines 54, 56, 63, 70); sentence reordered so that the unchanged next sentence ('IQAE then locks onto a wrong alias ...') again follows the clause about the early interval that it refers to (measurement first, then the early-interval clause); wording of the measurement unchanged (worst of the hardest public targets, ends outside tolerance, 1.0% at alpha = 0.05).

Earlier proposals covering this sentence: S1 sec. 8.4 (flag only: OFFICIAL_BENCHMARK.md:57 vs its table line 65 and proposal.html:230); S1 sec. 7 item 4; no S2 entry.

### OB-02 · docs/OFFICIAL_BENCHMARK.md:76-76

**Scope:** provenance · **Basis:** none · **Consequence:** low

Current (verbatim):

```markdown
Run with `QJLB_ROOT=<official folder> python -m pytest tests -q` (16 tests, about 10 s):
```

Proposed replacement:

```markdown
Run the official-package tests with `QJLB_ROOT=<official folder> python -m pytest tests/test_official.py -q`
(16 tests, about 10 s). `python -m pytest tests -q` also runs the classical-extension tests
(`tests/test_tilt.py`: 164 tests, about 17 s; `tests/test_scaling_is.py`: 48 tests, about 2 s;
`tests/test_reference.py`), which need no official package. The official-package checks are:
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:264`: `` `python -m pytest tests/test_tilt.py -q`: 164 tests, about 17 s, no `QJLB_ROOT` needed ``
- `docs/SCALING_IS.md:6`: ``Tests: `tests/test_scaling_is.py` (48 tests, about 2 s, no``
- `tests/test_reference.py:21`: `Needs only the in-repo model: no official package, no QJLB_ROOT`
- `tests/test_official.py:20`: `pytestmark = pytest.mark.skipif(not (ROOT / "scenarios").is_dir()`
- `docs/OFFICIAL_BENCHMARK.md:76`: `(16 tests, about 10 s)`
- `docs/CLASSICAL_EXTENSION.md:586`: `# 224 passed, 1 skipped with QJLB_ROOT unset (164 in tests/test_tilt.py, 17 s; 19 s in all)`

Derivation: At main the tests directory held only tests/test_official.py (5 parametrised term-law cases + 7 scenarios + 1 + 1 + 2 = 16 tests), so '16 tests' stays correct for that file; the extension adds test_tilt.py (164 tests), test_scaling_is.py (48 tests) and test_reference.py, so `pytest tests -q` no longer runs 16 tests. No total is quoted because docs/CLASSICAL_EXTENSION.md's '224 passed' predates test_reference.py. Times are written as 'about' per the timing convention (re-measured later).

Earlier proposals covering this sentence: own review (test counts / run time are provenance facts (c)); S1 sec. 6 and sec. 9, S2 header give the counts; neither earlier list proposes this wording.

### OB-03 · docs/OFFICIAL_BENCHMARK.md:90-90

**Scope:** other · **Basis:** none · **Consequence:** low

Current (verbatim):

```markdown
## Results (official evaluator, 10 repeats, 60 s deadline, 8,192 baseline samples)
```

Proposed replacement:

```markdown
## Results (official evaluator; ideal (noiseless) emulation, IQAE α = 10⁻⁶; 10 repeats, 60 s deadline, 8,192 baseline samples)
```

Evidence:

- `jointloss/official.py:47`: `ALPHA = 1e-6`
- `docs/OFFICIAL_BENCHMARK.md:45`: `Iterative QAE (Grinko et al. 2021) uses 100 shots per round at confidence 1 − 10⁻⁶.`
- `results/official/SUMMARY.md:3`: ``Execution: `quantum_simulator`.``
- `docs/OFFICIAL_BENCHMARK.md:15`: ``**`quantum_simulator`**. The solver never calls the official exact solver``

Derivation: No new numbers. The heading now carries the scope statement (ideal noiseless emulation, IQAE alpha) for the accuracy and time numbers listed under it, so those bullets need not each repeat it. Final editor (consistency pass): 'alpha = 1e-6' -> 'α = 10⁻⁶' (docs/OFFICIAL_BENCHMARK.md writes α = 10⁻⁶, lines 45, 54, 70).

Earlier proposals covering this sentence: own review (owner rule: every quantum number states ideal emulation, queries only, alpha); no entry in S1 or S2.

### OB-04 · docs/OFFICIAL_BENCHMARK.md:104-104

**Scope:** other · **Basis:** none · **Consequence:** medium

Current (verbatim):

```markdown
| Track | All cases pass | Geometric time ratio vs fastest passing classical method |
```

Proposed replacement:

```markdown
| Track | All cases pass | Geometric time ratio: our emulation's elapsed time ÷ fastest passing classical method's (above 1 = our emulation is slower) |
```

Evidence:

- `results/official/SUMMARY.md:21`: `| adb-base | ADB bonds, 3-year term | pass | 0.100 | 1.17 | exact (0.717) | 1.6x |`
- `results/official/SUMMARY.md:42`: `adb_drb: all pass = True, geometric time ratio = 1.6, worldbank_elt: all pass = True, geometric time ratio = 4.2.`
- `submission/proposal/proposal.html:232`: `The time ratio compares team median run time with the fastest passing classical method`
- `docs/OFFICIAL_BENCHMARK.md:106`: `| ADB Disaster Relief Bonds (1, 3, 10-year terms) | yes | 1.6× |`

Derivation: Direction of the ratio from results/official/SUMMARY.md: team median seconds divided by the fastest passing classical method's seconds (adb-base 1.17/0.717 = 1.6), so 1.6x and 4.2x mean the emulation is slower.

Earlier proposals covering this sentence: own review (a comparative number against classical without direction or emulation label); no entry in S1 or S2.

### OB-05 · docs/OFFICIAL_BENCHMARK.md:112-114

**Scope:** other · **Basis:** stage1+stage2-separate · **Consequence:** medium · **Positive finding kept:** both

Current (verbatim):

```markdown
A wall-clock advantage would require
fault-tolerant hardware: see `docs/V2_NOTES.md` for the resource estimate and
`docs/SCALING.md` for the portfolio-size argument.
```

Proposed replacement:

```markdown
No speed-up is claimed: a wall-clock advantage would require fault-tolerant hardware (resource
estimate: `docs/V2_NOTES.md`). Comparisons with classical samplers, in oracle queries only (ideal
(noiseless) emulation, no hardware), are in `docs/CLASSICAL_EXTENSION.md` (two-country rare tail,
including the emulated tilted weighted oracle, which is not built) and `docs/SCALING_IS.md`
(n-country scaling study, including the precisions below which ideal IQAE would overtake importance
sampling); `docs/SCALING.md` summarises the scaling study.
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:20`: `with the per-peril tilt (not built) 3.8–7.7× more accurate`
- `docs/CLASSICAL_EXTENSION.md:20`: `Nothing here is a speed-up claim: the ratios are per oracle query.`
- `docs/SCALING_IS.md:58`: `below 0.0024–0.012% on "all exhausted"`
- `docs/CLASSICAL_EXTENSION.md:5`: `ideal (noiseless) measurement-statistics emulation`

Derivation: No numbers in the replacement. It keeps 'no speed-up' and the wall-clock scoping, replaces the pointer to 'the portfolio-size argument' by pointers to the docs that hold the two comparisons (docs/CLASSICAL_EXTENSION.md Summary 3 and 5; docs/SCALING_IS.md Summary and section 6 item 8) and names both positive findings (the emulated, unbuilt tilted weighted oracle; the crossover precisions) so that they stay reachable from this note without a third copy of the ranges, and states the scope (oracle queries only, ideal emulation, no hardware). The ranges of the first draft (2.3-3.6x ... 3.8-7.7x for the two-country sampler comparison; 0.002-0.012% for the crossover) remain in RM02, SC-13, RM05 and SC-03.

Earlier proposals covering this sentence: own review (advantage context, pointer to the changed SCALING.md argument); S2 sec. 7 has no OFFICIAL_BENCHMARK entry.


## submission/proposal/proposal.html

### PA-01 · submission/proposal/proposal.html:75-75

**Scope:** provenance · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```html
and we build the corresponding state-preparation oracles <b>gate by gate in Qiskit</b>, verified against the exact model on all 10<sup>6</sup> three-year paths.
```

Proposed replacement:

```html
and we build the corresponding state-preparation oracles <b>gate by gate in Qiskit</b> (the plain oracle, and the importance-weighted oracle for the loss<sup>2</sup> proposal), verified against the exact model on all 10<sup>6</sup> three-year paths.
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:5`: `the only weighted oracle that has been built and costed`
- `docs/CLASSICAL_EXTENSION.md:41`: `It is the only proposal whose importance-weighted oracle has been built and costed`
- `resources/build_circuits.py:123`: `def build_iw(sc, j, power=2, lookups=True):`
- `docs/V2_NOTES.md:80`: `3.1633e-5 (plain) and 5.0234e-4 (IW, encoded)`
- `results/v2_results.json:81`: `0.0005023400027783225`
- `results/v2_results.json:75`: `0.00022116680548785108`

Derivation: No number. The built weighted oracle is the loss^2 one: build_circuits.build_iw uses power=2, and the encoded amplitude 5.0234e-4 quoted in V2_NOTES.md is iw_loss2.a_enc in v2_results.json (the brief's proposal would give a_enc = 2.2117e-4, iw_brief).

Earlier proposals covering this sentence: none (S1 8.3 mentions 'the weighted oracle that has been built' only inside its replacement of the next sentence).

### PA-02 · submission/proposal/proposal.html:75-75

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** high

Current (verbatim):

```html
At equal query budget, ideal importance-weighted IQAE estimates the rare joint tail with 1.3–1.8% relative RMSE in all five benchmark scenarios, against 7–15% for the best classical baseline.
```

Proposed replacement:

```html
At an equal mean budget of 56k–223k queries (paths or oracle applications), ideal (noiseless) emulation of importance-weighted IQAE with the brief's proposal (its weighted oracle is not built) estimates the rare joint tail with 1.4–2.6% relative RMSE in all five benchmark scenarios at IQAE α&nbsp;=&nbsp;10<sup>−6</sup> (2.2–4.3% at α&nbsp;=&nbsp;0.05, where rare large errors inflate the RMSE). At the same budgets i.i.d. importance sampling with that proposal has 9.6–14.5%, and the strongest path-level classical sampler we evaluated, importance sampling with an analytic per-peril exponential tilt and one scrambled Sobol sequence, 0.46–0.72%.
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:47`: `58,439, 222,714, 64,777, 64,550, 56,376`
- `results/classical_extension/tilt_benchmark.md:20`: `| 14.9 (oracle) | 56,376 |`
- `results/classical_extension/tilt_benchmark.md:17`: `| 26.3 (oracle) | 222,714 |`
- `docs/CLASSICAL_EXTENSION.md:10`: `the brief-proposal RMSE is 1.4-2.6%`
- `results/classical_extension/tilt_benchmark.md:67`: `| adb-independent | brief | 1e-06 | 0.0978 | 221,469 (0.99x M) | 0.0144 [0.0142, 0.0145]`
- `results/classical_extension/tilt_benchmark.md:91`: `| adb-rain-cover | brief | 1e-06 | 0.2116 | 56,675 (1.01x M) | 0.0258 [0.0255, 0.0261]`
- `docs/CLASSICAL_EXTENSION.md:10`: `the RMSE with the brief's proposal is 2.2-4.3%`
- `results/classical_extension/tilt_benchmark.md:66`: `| adb-independent | brief | 0.05 | 0.1098 | 217,821 (0.98x M) | 0.0217 [0.0202, 0.0241]`
- `results/classical_extension/tilt_benchmark.md:58`: `| adb-base | brief | 0.05 | 0.1280 | 58,319 (1.00x M) | 0.0433 [0.0331, 0.0525]`
- `docs/CLASSICAL_EXTENSION.md:9`: `9.6-14.5% with the brief's proposal`
- `results/classical_extension/tilt_benchmark.md:29`: `| adb-rain-stress | 0.04832 | 0.04624 / 0.17758 | 0.0963 | 0.0659 | 0.0342 | 0.0175 |`
- `results/classical_extension/tilt_benchmark.md:27`: `| adb-independent | 0.05533 | 0.05241 / 0.31987 | 0.145 |`
- `docs/CLASSICAL_EXTENSION.md:9`: `0.46-0.72%`
- `docs/CLASSICAL_EXTENSION.md:85`: `| adb-independent | 222,714 | 0.149 | 0.148 | 0.0586 | 0.0117 | 0.115 | 0.121 | 0.0379 | 0.0046 | 0.0988 |`
- `docs/CLASSICAL_EXTENSION.md:88`: `| adb-rain-cover | 56,376 | 0.142 | 0.136 | 0.0311 | 0.0180 | 0.0775 | 0.0970 | 0.0136 | 0.0072 | 0.0427 |`
- `docs/CLASSICAL_EXTENSION.md:9`: `The strongest practical classical sampler we evaluated is therefore the per-peril tilt with scrambled Sobol points`
- `docs/CLASSICAL_EXTENSION.md:15`: `| brief (oracle not built) | 5.26–9.57× (3.12–6.39×) | 3.76–8.45× (1.84–5.60×) | 0.28–0.44× (0.15–0.21×) |`
- `docs/CLASSICAL_EXTENSION.md:5`: `one classical query = one sampled 3-year path`

Derivation: Budget: M = 56,376 (adb-rain-cover) to 222,714 (adb-independent), rounded to 56k-223k. IW-IQAE RMSE of the brief's proposal (20,000 runs per cell): alpha = 1e-6 gives 0.0238, 0.0144, 0.0145, 0.0144, 0.0258, i.e. 1.4-2.6%; alpha = 0.05 gives 0.0433, 0.0217, 0.0365, 0.0299, 0.0417, i.e. 2.2-4.3%. i.i.d. importance sampling with the brief's proposal, exact RMSE at M: 0.144, 0.145, 0.124, 0.0963, 0.138, i.e. 9.6-14.5%. Per-peril tilt with one scrambled Sobol sequence, sampled RMSE at M: 0.0071, 0.0046, 0.0056, 0.0064, 0.0072, i.e. 0.46-0.72%. The published 1.3-1.8% / 7-15% (200 runs, alpha = 0.05, 40 classical replications) are not reused. 'Strongest path-level' scopes the superlative: Stage 2's primitive-variable sampler is not a path-level sampler and is stronger on adb-base at n = 2 (exact-variance budget 43 queries for 10% against about 1,969 i.i.d. paths, relvar 19.69 / 0.01, for the per-peril tilt); no Stage 2 figure is quoted in this row. Recomputed from tilt_benchmark.json (unrounded): M 56,376-222,714; IW-IQAE brief 1.437-2.581% at alpha 1e-6 and 2.168-4.330% at 0.05 (20,000 runs); exact i.i.d. IS 9.627-14.470%; per-peril Sobol 0.4619-0.7226%. Final editor (consistency pass): alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'.

Reconciliation of the two earlier proposals: S1 replaces the sentence with the alpha = 1e-6 numbers, the strongest path-level sampler and the if-built tilt clause. S2 #11 keeps the published 1.3-1.8% against 7-15% (the brief's importance sampler) and adds a term-level (primitive-variable) sampler at 0.26% on adb-base. Owner rules decide: two-country path-level comparisons use Stage 1 numbers; Stage 2's primitive-level sampler never meets the v2 IW-IQAE figure (200 runs, alpha = 0.05, optimistic per Stage 1 Summary 2). S2's 0.26% is dropped; its intent (do not claim an advantage over the best classical method) is met by the Stage 1 comparison with the strongest path-level sampler. Rules and numbers reviewers both asked to scope 'the strongest classical sampler we evaluated' to 'the strongest path-level classical sampler we evaluated' (owner level A; Stage 2's primitive-level sampler is stronger at n = 2); adopted, no Stage 2 figure added.

Earlier proposals covering this sentence: S1 8.3 abstract (line 75); S2 #11.

### PA-03 · submission/proposal/proposal.html:75-75

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** high · **Positive finding kept:** tilted-oracle

Current (verbatim):

```html
That is 4–9× more accurate per query.
```

Proposed replacement:

```html
At the same budgets and α&nbsp;=&nbsp;10<sup>−6</sup> (ideal noiseless emulation, counted in oracle queries only, not gates or time), importance-weighted IQAE with the brief's proposal is 5.3–9.6× more accurate than i.i.d. importance sampling with the same proposal, but 2.3–3.6× less accurate than the strongest path-level classical sampler; with the loss<sup>2</sup> proposal, the only weighted oracle built so far, it is 1.3–2.3× less accurate than that sampler. A single or a per-peril exponential tilt in the weighted oracle (emulated; not built or costed) would be 1.1–2.7× and 3.8–7.7× more accurate than that sampler at α&nbsp;=&nbsp;10<sup>−6</sup> (at α&nbsp;=&nbsp;0.05 the same ratios are 0.15–0.58× and 0.37–0.88×, i.e. still behind that sampler, because of rare large errors; details: <code>docs/CLASSICAL_EXTENSION.md</code>).
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:110`: `| IW-IQAE brief (oracle not built) | **5.26–9.57×**`
- `results/classical_extension/tilt_benchmark.md:181`: `| adb-independent | IW-IQAE brief | 9.57x* |`
- `results/classical_extension/tilt_benchmark.md:193`: `| adb-rain-cover | IW-IQAE brief | 5.26x* |`
- `docs/CLASSICAL_EXTENSION.md:20`: `IW-IQAE with the brief's proposal is 2.3–3.6× less accurate than the strongest classical sampler`
- `docs/CLASSICAL_EXTENSION.md:15`: `| brief (oracle not built) | 5.26–9.57× (3.12–6.39×) | 3.76–8.45× (1.84–5.60×) | 0.28–0.44× (0.15–0.21×) |`
- `results/classical_extension/tilt_benchmark.md:189`: `| 1.03x | 0.44x | 2.16x | 0.44x |`
- `results/classical_extension/tilt_benchmark.md:193`: `| 0.53x | 0.28x | 1.65x | 0.28x |`
- `docs/CLASSICAL_EXTENSION.md:16`: `| loss² (oracle built and costed) | 5.96–11.12× (3.08–6.64×) | 3.37–9.10× (1.63–3.10×) | 0.43–0.79× (0.15–0.45×) |`
- `results/classical_extension/tilt_benchmark.md:184`: `| 0.43x | 9.10x* | 0.43x |`
- `results/classical_extension/tilt_benchmark.md:192`: `| 0.79x | 3.85x* | 0.79x |`
- `docs/CLASSICAL_EXTENSION.md:17`: `| single tilt (oracle not built) | 10.05–21.62× (1.69–4.26×) | 4.46–14.77× (0.75–2.27×) | 1.13–2.67× (0.15–0.58×) |`
- `docs/CLASSICAL_EXTENSION.md:18`: `| per-peril tilt (oracle not built) | 10.43–20.13× (1.02–2.33×) | 3.81–7.74× (0.37–0.88×) | 3.81–7.74× (0.37–0.88×) |`
- `results/classical_extension/tilt_benchmark.md:186`: `| 4.46x* | 1.13x | 7.72x | 1.13x |`
- `results/classical_extension/tilt_benchmark.md:194`: `| 5.03x* | 2.67x | 15.74x | 2.67x |`
- `results/classical_extension/tilt_benchmark.md:191`: `| 8.85x | 3.81x* | 18.48x | 3.81x |`
- `results/classical_extension/tilt_benchmark.md:183`: `| 63.49x | 7.74x* | 165.67x | 7.74x |`
- `results/classical_extension/tilt_benchmark.md:157`: `| 1.27x* | 0.15x | 3.31x | 0.15x |`
- `results/classical_extension/tilt_benchmark.md:153`: `| 2.27x* | 0.58x | 4.36x | 0.58x |`
- `results/classical_extension/tilt_benchmark.md:166`: `| 0.85x | 0.37x* | 1.78x | 0.37x |`
- `results/classical_extension/tilt_benchmark.md:154`: `| 3.44x | 0.88x* | 6.61x | 0.88x |`
- `docs/CLASSICAL_EXTENSION.md:20`: `1.1–2.7× more accurate and with the per-peril tilt (not built) 3.8–7.7× more accurate`
- `docs/CLASSICAL_EXTENSION.md:20`: `with the loss² proposal (the one oracle that has been built) 1.3–2.3× less accurate`
- `docs/CLASSICAL_EXTENSION.md:273`: `the oracles for the brief's and the tilted proposals are **not built or costed**`

Derivation: All ratios are classical RMSE / IW-IQAE RMSE or its inverse over the five scenarios (derived.ratios of tilt_benchmark.json, unrounded), alpha = 1e-6 unless stated. The strongest classical sampler is the per-peril tilt with one scrambled Sobol sequence (a path-level sampler). Same-proposal i.i.d. importance sampling / IW-IQAE (brief): 5.644, 9.566, 8.036, 6.802, 5.259 -> 5.26-9.57 -> 5.3-9.6x. Strongest classical / IW-IQAE (brief): 0.298, 0.321, 0.389, 0.444, 0.280; inverses 3.357, 3.111, 2.572, 2.250, 3.572 -> 2.3-3.6x less accurate. Loss^2: 0.516, 0.426, 0.530, 0.793, 0.570; inverses 1.261 to 2.350 -> 1.3-2.3x less accurate. Single tilt: 1.441, 1.802, 1.126, 2.422, 2.665 -> 1.1-2.7x more accurate; per-peril tilt: 4.056, 7.745, 4.205, 3.809, 4.055 -> 3.8-7.7x more accurate. At alpha = 0.05 the same ratios are 0.155-0.581 (single tilt) and 0.367-0.880 (per-peril tilt) -> 0.15-0.58x and 0.37-0.88x, all below 1, so IW-IQAE is behind the sampler in all five scenarios; on the median error the per-peril tilt is 5.0-11.0x below Sobol importance sampling with the same tilt (not quoted). Final editor (consistency pass): alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'.

Reconciliation of the two earlier proposals: S1 turns the 4-9x into 5-10x above same-proposal importance sampling and adds the if-built tilt clause; S2 #11 deletes the 4-9x sentence and substitutes the primitive-level sampler's 0.26% plus 'we do not claim a per-query advantage'. Stage 1 numbers used (owner rule on two-country path-level comparisons; S2's figure dropped); S1's 5-10x is given to one decimal (5.26-9.57 -> 5.3-9.6) so that it is not rounded outward. Reviewers (rules, numbers) both: 'strongest classical sampler' -> 'strongest path-level classical sampler'; rules also: name the subject (the previous sentence now ends on the sampler's 0.46-0.72%, so 'That is' lost its antecedent), tie the main ratios to alpha = 1e-6 and say that the 0.15-0.58x / 0.37-0.88x at alpha = 0.05 mean IW-IQAE is still behind. Adopted; all ratios re-verified from derived.ratios (unrounded).

Earlier proposals covering this sentence: S1 8.3 abstract (line 75); S2 #11.

### PA-04 · submission/proposal/proposal.html:75-75

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** high

Current (verbatim):

```html
We also report where strong classical methods still win (expected loss), and what fault-tolerant hardware the quantum method would need.
```

Proposed replacement:

```html
We also report where strong classical methods win (expected loss, and the rare joint tail itself for the brief's and the loss<sup>2</sup> proposals, against the strongest path-level sampler above), and what fault-tolerant hardware the quantum method would need.
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:20`: `IW-IQAE with the brief's proposal is 2.3–3.6× less accurate than the strongest classical sampler`
- `docs/CLASSICAL_EXTENSION.md:15`: `| brief (oracle not built) | 5.26–9.57× (3.12–6.39×) | 3.76–8.45× (1.84–5.60×) | 0.28–0.44× (0.15–0.21×) |`
- `docs/CLASSICAL_EXTENSION.md:16`: `| loss² (oracle built and costed) | 5.96–11.12× (3.08–6.64×) | 3.37–9.10× (1.63–3.10×) | 0.43–0.79× (0.15–0.45×) |`

Derivation: No number. Strongest classical sampler / IW-IQAE RMSE is 0.28-0.44x (brief's proposal) and 0.43-0.79x (loss^2, oracle built) at alpha = 1e-6, i.e. the classical sampler is ahead in both rows.

Reconciliation of the two earlier proposals: S2 #12 adds 'for a term-level importance sampler, the rare joint tail on adb-base' to the list of classical wins; that sets the primitive-level sampler (Stage 2, level B) against the v2 IW-IQAE figure, which owner rule 3 forbids. Replaced by the Stage 1 path-level statement (strongest sampler we evaluated, same wording as PA-02/PA-03). S1 has no entry for this sentence. Editor: 'path-level' added to 'the strongest sampler above' so that the abstract carries one scoped label (PA-02, PA-03, PA-11); both reviewers had marked the row ok.

Earlier proposals covering this sentence: S2 #12 (abstract, last sentence).

### PA-07 · submission/proposal/proposal.html:101-101

**Scope:** other · **Basis:** none · **Consequence:** medium

Current (verbatim):

```html
1.3 Where classical methods struggle
```

Proposed replacement:

```html
1.3 Where simple classical methods struggle
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:9`: `**The classical baseline in the published comparison was weak.**`
- `docs/SCALING_IS.md:19`: `Plain Monte Carlo is a weak baseline for a rare tail.`

Derivation: No number. 'Simple' = plain Monte Carlo, Sobol and the brief's importance sampler; a tilted importance sampler with scrambled Sobol points reaches 0.46-0.72% at the v2 budgets (Stage 1) and an importance sampler on the primitive variables needs 43 to 2,578 samples for 10% relative RMSE at n = 2 to 20 (Stage 2).

Reconciliation of the two earlier proposals: Only S2 proposes this heading; S1 is silent. It is compatible with Stage 1, so adopted.

Earlier proposals covering this sentence: S2 #13.

### PA-08 · submission/proposal/proposal.html:102-102

**Scope:** provenance · **Basis:** stage1 · **Consequence:** low

Current (verbatim):

```html
Exact enumeration takes about 0.2&nbsp;ms for two countries, so runtime is not the issue at this size.
```

Proposed replacement:

```html
Exact enumeration of all five targets takes under 1&nbsp;ms for two countries, so runtime is not the issue at this size.
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:166`: `median of 0.70-0.89 ms per scenario`
- `results/classical_extension/tilt_benchmark.md:472`: `| 0.24 | 0.20 | 0.94 |`
- `results/classical_extension/tilt_benchmark.md:474`: `| 0.25 | 0.18 | 0.83 |`

Derivation: Median exact-solver time over 100 calls, all five targets, on an idle machine: 0.70-0.89 ms for the five scenarios (regeneration_check.json) -> 'under 1 ms'. The 0.2 ms of the current text has no source in the repository.

Reconciliation of the two earlier proposals: S2 gives the exact conditional DP at 0.27 ms for n = 2 (scaling.targets, a different algorithm) and about 2.5 ms or less up to n = 20; the sentence is about exact enumeration of the two-country model (jointloss.model.exact_targets), so the Stage 1 figure applies; the DP time goes into PA-10.

Earlier proposals covering this sentence: S1 8.3 (note on line 102: 0.2 ms against a median of 0.8 ms; one figure should be used).

### PA-09 · submission/proposal/proposal.html:102-102

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium

Current (verbatim):

```html
The issue is accuracy on the rare joint tail at a fixed budget, and how that grows with portfolio size.
```

Proposed replacement:

```html
The issue is accuracy on the rare joint tail at a fixed budget, and how that grows with portfolio size. In the single-factor scaling study (<i>n</i>&nbsp;=&nbsp;2 to 20, P(all <i>n</i> bonds exhausted), 10% relative RMSE), plain Monte Carlo needs 3.2&nbsp;×&nbsp;10<sup>6</sup> to 3.1&nbsp;×&nbsp;10<sup>11</sup> samples, whereas an importance sampler on the model's primitive variables (mechanism-aware, unlike the path-level samplers below) needs about 43 to 2,600 (exact-variance budgets, in queries; <code>docs/SCALING_IS.md</code>).
```

Evidence:

- `results/classical_extension/scaling_is.md:20`: `**43** (emp 43 [36, 52])`
- `results/classical_extension/scaling_is.md:20`: `| 3.16e-05 | 3.2e6 |`
- `results/classical_extension/scaling_is.md:29`: `**2,578** (emp 3,053 [2,220, 4,054])`
- `results/classical_extension/scaling_is.md:29`: `| 3.22e-10 | 3.1e11 |`
- `docs/SCALING_IS.md:25`: `| 2 | 3.2e-5 | 3.2e6 | 3.8e4 | 3.6e4 | 43 | 0.3 ms |`
- `docs/SCALING_IS.md:27`: `| 20 | 3.2e-10 | 3.1e11 | 8.9e6 | 1.1e7 | 2,578 | 2.5 ms |`
- `docs/SCALING_IS.md:130`: `| 2 | primitive level, mechanism-aware | (b) |`

Derivation: Classical budgets are exact-variance budgets for 10% relative RMSE (relvar / 0.01): plain Monte Carlo 3.2e6 (n = 2) and 3.1e11 (n = 20); importance sampler on the primitive variables (BB) 43.2 -> 'about 40' and 2,578 -> 'about 2,600'. No quantum number, no IW-IQAE figure. Rules reviewer: the same paragraph also quotes path-level figures (about 12%, 1.7%, 0.6% at 65,536 paths, PA-11), so the primitive-level sampler is labelled 'mechanism-aware' (level 2 of the information scale in SCALING_IS.md section 2.3, 'primitive level, mechanism-aware'); the two scales are not one. 'About 40' is the SCALING_IS.md section 7 item 14 wording for 43.2. Recomputed from scaling_is.json: plain MC 3,161,151 (n = 2) and 3.11e11 (n = 20); primitive-variable sampler exact-variance budget 43.2 and 2,577.9. Final editor (consistency pass): 'about 40' -> 'about 43': the n = 2 budget is 43.18 and the tables of this list (SC-07, PB15) print 43.

Reconciliation of the two earlier proposals: S2 #14 appends 'On adb-base it reaches 0.26% relative RMSE at 58,439 samples' for the primitive-variable sampler. That is a level-B figure at the v2 budget, next to the v2 comparison, so it is excluded (owner rule 3); only the scaling-study budgets (n = 2 to 20, 10% relative RMSE), which belong to the scaling study, are kept. Rules reviewer asked to label the primitive-level sampler (mechanism-aware, unlike the path-level samplers of the same paragraph) so the budget of about 40 samples is not read against the path-level 1.7% / 0.6% at 65,536 paths; adopted (numbers reviewer: ok).

Earlier proposals covering this sentence: S2 #14 (first bullet, appended to this sentence).

### PA-10 · submission/proposal/proposal.html:102-102

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium

Current (verbatim):

```html
With two perils on the ADB grid the annual state space is 10<sup><i>n</i></sup> for <i>n</i> countries, so exact enumeration soon becomes impractical while the joint-tail probability shrinks.
```

Proposed replacement:

```html
With two perils on the ADB grid the annual state space is 10<sup><i>n</i></sup> for <i>n</i> countries, so naive enumeration soon becomes impractical while the joint-tail probability shrinks. For the single regional factor studied here, an exact conditional calculation stays polynomial: about 2.5&nbsp;ms for every target at <i>n</i>&nbsp;=&nbsp;20 (<code>docs/SCALING_IS.md</code>).
```

Evidence:

- `docs/SCALING_IS.md:16`: `answers every target in about 3 ms or less (0.28 ms at n = 2, 2.5 ms at n = 20; n = 2 to`
- `results/classical_extension/scaling_is.md:646`: `| 20 | 2.12 | 7.59 |`
- `docs/SCALING_IS.md:250`: `it takes 0.27 ms at n = 2 and 2.1 ms at n = 20; on an idle machine`
- `docs/SCALING_IS.md:449`: `1.2 ms at n = 10, 2.5 ms at n = 20`

Derivation: DP time (scaling.targets, all six targets, median of 30 runs, one core): 0.27 ms at n = 2 and 2.12 ms at n = 20 in the committed run (made while another benchmark was running); re-measured on an idle machine: 0.28 ms and 2.5 ms (regeneration_check.json, serial timing pass) -> 'about 2.5 ms' at n = 20.

Reconciliation of the two earlier proposals: Adopted as written by S2 #14 except 'about 2.5 ms' is tied to n = 20 and to the single-factor model; S1 has no entry.

Earlier proposals covering this sentence: S2 #14 (second bullet).

### PA-11 · submission/proposal/proposal.html:102-102

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```html
Importance sampling is the strongest of the brief's baselines at about 12%.
```

Proposed replacement:

```html
Importance sampling is the strongest of the brief's baselines at about 12% (40 replications; the exact value for the brief's proposal is 13.6%). It is not the strongest path-level classical sampler we evaluated: importance sampling with an analytic per-peril exponential tilt reaches 1.7% at 65,536 i.i.d. paths, and 0.6% when the same number of paths is drawn from one scrambled Sobol sequence (<span class="mono">adb-base</span>; <code>docs/CLASSICAL_EXTENSION.md</code>).
```

Evidence:

- `results/results.json:821`: `0.12362086143510767`
- `results/classical_extension/tilt_benchmark.md:16`: `| adb-base | 3.1633e-05 | 1207.5 | 586.6 | 157.5 | 19.7 |`
- `results/classical_extension/tilt_benchmark.md:22`: `i.i.d. relative RMSE at n paths = sqrt(relvar/n)`
- `results/classical_extension/tilt_benchmark.md:496`: `| adb-base | 0.0462 / 0.2186 | 19.69 |`
- `results/classical_extension/tilt_benchmark.md:447`: `| peril tilt | 0.1000 | 0.0399 | 0.0152 | 0.0059 | 0.0022 | 0.0008 | -0.70 |`
- `results/results.json:3`: `"reps": 40`

Derivation: 13.6% = sqrt(1207.5 / 65,536) = 0.1357 (relvar of the brief's proposal, adb-base); 1.7% = sqrt(19.69 / 65,536) = 0.0173 (relvar of the per-peril tilt); 0.6% = scrambled-Sobol RMSE of the per-peril tilt at n = 65,536, 0.0059 (500 replications). 'About 12%' is the published 40-replication value (0.1236 in results/results.json). Recomputed: sqrt(1207.5367 / 65,536) = 0.13574; sqrt(19.6863 / 65,536) = 0.017332; Sobol sweep cell n = 65,536, 500 replications, 0.005868. 'Path-level' scopes the superlative: the primitive-variable sampler of PA-09 needs 43 queries for 10% at n = 2 against about 1,969 i.i.d. paths for the per-peril tilt.

Reconciliation of the two earlier proposals: S2 #14 would add the primitive-variable sampler's 0.26% at 58,439 samples near this sentence; excluded by owner rule 3. S1's text adopted; 'Sobol points' is spelled out as one scrambled sequence to separate it from the plain Sobol baseline named two sentences earlier. Both reviewers: 'not the strongest classical sampler we evaluated' contradicts PA-09 in the same paragraph (the primitive-level sampler needs about 40 samples for 10% at n = 2); scoped to 'path-level'. Adopted; numbers re-verified.

Earlier proposals covering this sentence: S1 8.3 (line 102, last two sentences).

### NEW-C2-04 · submission/proposal/proposal.html:108-108

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```html
<b>Exact reference and fair baselines.</b> The brief's four sampling baselines (Monte Carlo, scrambled Sobol, stratified, importance sampling), plus two <i>stronger</i> classical baselines we added so the quantum method is not compared only against the easiest: importance sampling with a loss<sup>2</sup> tilt,
```

Proposed replacement:

```html
<b>Exact reference and classical baselines.</b> The brief's four sampling baselines (Monte Carlo, scrambled Sobol, stratified, importance sampling), plus two further classical baselines we added so that the quantum method is not compared only against the brief's four: importance sampling with a loss<sup>2</sup> tilt,
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:9`: `The classical baseline in the published comparison was weak.`
- `docs/CLASSICAL_EXTENSION.md:277`: `"Best classical" in this note means the best of the sampling baselines evaluated`
- `docs/SCALING_IS.md:852`: `("two stronger classical baselines")`
- `results/v2_results.json:1750`: `"Importance": 0.11740102579323507`
- `results/v2_results.json:1751`: `"Stratified IS": 0.2166415139370613`
- `submission/proposal/proposal.html:167`: `<td class="num">0.217</td>`

Derivation: Row PA-12 replaces only the tail of this sentence ('and stratified importance sampling with pilot-based Neyman allocation.'); the label 'fair baselines' and the clause 'two stronger classical baselines we added so the quantum method is not compared only against the easiest' stay, and the replaced tail then continues with 'Stronger comparators exist'. 'Stronger' holds for the loss^2 sampler (exact i.i.d. RMSE 0.100 / 0.118 / 0.089 / 0.066 / 0.078 against 0.144 / 0.145 / 0.124 / 0.096 / 0.138 for the brief's proposal) but not for the team's stratified IS on the rare tail itself: in Table 3 it is less accurate than the brief's importance sampling in all five scenarios (0.217, 0.296, 0.191, 0.148, 0.209 against 0.117, 0.149, 0.117, 0.072, 0.142); it is stronger only on the four other targets of Table 4. And the strongest path-level classical sampler (per-peril tilt, scrambled Sobol) is in neither set and beats IW-IQAE with the brief's and the loss^2 proposals at equal queries (Stage 1 Summary 1 and 3), so 'fair' and 'not compared only against the easiest' overstate. Replacement: neutral label and 'further' instead of 'stronger'; the appended text of PA-12 (the tables show four of the methods; stronger comparators exist) carries the substance. No number is added.

Reconciliation of the two earlier proposals: S1 8.3 and S2 'optional consistency edits' only append to this sentence and leave 'fair baselines' and 'stronger' as they are; PA-12 follows them. Kept compatible with PA-12: the two `current` texts do not overlap (this one ends with 'tilt,', PA-12 starts at 'and stratified').

Earlier proposals covering this sentence: completeness lens.

### PA-12 · submission/proposal/proposal.html:108-108

**Scope:** two-country-path-level · **Basis:** stage1+stage2-separate · **Consequence:** medium

Current (verbatim):

```html
and stratified importance sampling with pilot-based Neyman allocation.
```

Proposed replacement:

```html
and stratified importance sampling with pilot-based Neyman allocation. Tables 3 and 4 show four of these classical methods (Monte Carlo, scrambled Sobol, importance sampling with the brief's proposal, stratified importance sampling), so "best classical" there means the best of those four. Stronger comparators exist for the two-country benchmark: importance sampling with an analytic exponential tilt per peril, with i.i.d. or scrambled Sobol points (<code>docs/CLASSICAL_EXTENSION.md</code>). For the scaling study of Section 2.8 the stronger comparators are importance samplers on the primitive variables and on the latent factor, and the exact conditional DP (<code>docs/SCALING_IS.md</code>).
```

Evidence:

- `results/v2_results.json:1748`: `"MC": 0.8037745031328346`
- `results/v2_results.json:1749`: `"Sobol": 1.0034282060080582`
- `results/v2_results.json:1750`: `"Importance": 0.11740102579323507`
- `results/v2_results.json:1751`: `"Stratified IS": 0.2166415139370613`
- `docs/CLASSICAL_EXTENSION.md:9`: `The strongest practical classical sampler we evaluated is therefore the per-peril tilt with scrambled Sobol points`
- `docs/SCALING_IS.md:130`: `| 2 | primitive level, mechanism-aware | (b) |`
- `docs/SCALING_IS.md:131`: `| 3 | conditional-law-aware | GL, GLP, CMC, DP and the quantum oracle |`
- `submission/proposal/proposal.html:165`: `<th class="num">Importance</th><th class="num">Stratified IS</th>`
- `docs/SCALING_IS.md:194`: `### 2.4 (c) Two-step latent-factor IS`
- `docs/SCALING_IS.md:16`: `the exact conditional DP answers every target`

Derivation: No number. The equal-budget table of v2_results.json has exactly four classical columns (MC, Sobol, Importance, Stratified IS); the brief's plain stratified sampler and the loss^2 importance sampler are not in it. Rules reviewer: the two scopes are kept in separate sentences (two-country path-level comparators, then the scaling study's comparators: (b) primitive-variable IS, (c) two-step latent-factor IS, (e) exact DP).

Reconciliation of the two earlier proposals: S1 appends the table-content note and the tilt/Sobol pointer; S2 lists the primitive-variable and latent-factor samplers and the DP as optional comparators. Merged: both appended, each in its own sentence with its own scope (rules reviewer; numbers reviewer: ok), and no Stage 2 number appears.

Earlier proposals covering this sentence: S1 8.3 ('Fair baselines', append); S2 optional note (line 108 could mention primitive-variable IS, latent-factor IS and the exact DP).

### PA-13 · submission/proposal/proposal.html:111-111

**Scope:** provenance · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```html
Both oracles are built in Qiskit 2.6.2, verified exhaustively against the model, and costed: qubits, CX count, depth, routing overhead, T-count and surface-code distance.
```

Proposed replacement:

```html
Both oracles, the plain one and the importance-weighted one for the loss<sup>2</sup> proposal, are built in Qiskit 2.6.2, verified exhaustively against the model, and costed: qubits, CX count, depth, routing overhead, T-count and surface-code distance. The weighted oracles for the brief's proposal and for the exponential tilts are not built.
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:5`: `the only weighted oracle that has been built and costed`
- `docs/CLASSICAL_EXTENSION.md:273`: `the oracles for the brief's and the tilted proposals are **not built or costed**`
- `resources/build_circuits.py:123`: `def build_iw(sc, j, power=2, lookups=True):`
- `docs/V2_NOTES.md:80`: `3.1633e-5 (plain) and 5.0234e-4 (IW, encoded)`
- `results/v2_results.json:81`: `0.0005023400027783225`

Derivation: No number. See PA-01: the built weighted oracle is the loss^2 one (power=2); the brief's-proposal weighted oracle would encode 2.2117e-4 and is not built.

Earlier proposals covering this sentence: none (S1 8.3 states the fact only inside the replacement of the abstract).

### PA-14 · submission/proposal/proposal.html:112-112

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium · **Positive finding kept:** crossover

Current (verbatim):

```html
That is the regime where the 1/√<i>a</i> versus 1/<i>a</i> cost difference matters (Section 2.8).
```

Proposed replacement:

```html
That favours IQAE over plain Monte Carlo (1/√<i>a</i> versus 1/<i>a</i> cost) but, in this single-factor model, not over importance sampling: on P(all <i>n</i> bonds exhausted), at every portfolio size tested (<i>n</i>&nbsp;=&nbsp;2 to 20) and 10% relative RMSE, an importance sampler on the model's primitive variables (no exact conditional laws) needs fewer queries than IQAE (ideal noiseless emulation) at α&nbsp;=&nbsp;0.05 and at α&nbsp;=&nbsp;10<sup>−6</sup> (term-level oracle, oracle-assisted calibration, IQAE budgets interpolated at 10% RMSE, counted in queries only; the oracle is built only for P(all <i>n</i> exhausted)). Extrapolating the 1/<i>ε</i> cost of IQAE against the 1/<i>ε</i><sup>2</sup> cost of the sampler, ideal IQAE would overtake it only below about 0.0024–0.012% relative RMSE, and the exact conditional calculation takes about 2.5&nbsp;ms at <i>n</i>&nbsp;=&nbsp;20 (Section 2.8; <code>docs/SCALING_IS.md</code>).
```

Evidence:

- `docs/SCALING_IS.md:32`: `Every importance sampler needs fewer queries than IQAE at every n, on this target`
- `docs/SCALING_IS.md:375`: `IQAE (interpolated) needs 840–4,100× the queries of the primitive-variable sampler (b) (range over both α)`
- `docs/SCALING_IS.md:58`: `below 0.0024–0.012% on "all exhausted"`
- `docs/SCALING_IS.md:563`: `0.0024–0.012% on "all exhausted";`
- `results/classical_extension/scaling_is.md:20`: `**43** (emp 43 [36, 52])`
- `results/classical_extension/scaling_is.md:20`: `| 2 | 3.16e-05 | 3.2e6 | 3.8e4 [2.9e4, 4.2e4] | 3.6e4 [3.3e4, 3.8e4] | **43**`
- `results/classical_extension/scaling_is.md:29`: `| 20 | 3.22e-10 | 3.1e11 | 8.9e6 [7.8e6, 9.8e6] | 1.1e7 [1e7, 1.1e7] | **2,578**`
- `docs/SCALING_IS.md:544`: `**The oracle exists for one target only.** The quantum columns`
- `docs/SCALING_IS.md:30`: `noiseless emulation, oracle-assisted calibration, calls interpolated at 10% RMSE`
- `results/classical_extension/scaling_is.md:646`: `| 20 | 2.12 | 7.59 |`
- `docs/SCALING_IS.md:57`: `IQAE's cost grows like 1/ε and IS's like 1/ε²`
- `docs/SCALING_IS.md:311`: `n ∈ {2, 3, 4, 5, 6, 8, 10, 12, 15, 20}`
- `docs/SCALING_IS.md:41`: `no exact conditional laws`
- `results/classical_extension/scaling_crossover.json:30`: `"min_percent": 0.0024363806096014185`
- `results/classical_extension/scaling_crossover.json:36`: `"max_percent": 0.011913931331549962`
- `docs/SCALING_IS.md:449`: `1.2 ms at n = 10, 2.5 ms at n = 20`

Derivation: Crossover precision eps* = relvar / (0.1 x IQAE budget at 10%) = 0.1 x (exact-variance budget of the primitive-variable sampler at 10%) / (interpolated IQAE budget at 10%), over n = 2..20 and both alpha, computed from results/classical_extension/scaling_is.json (interpolated basis): largest 0.0119% (n = 2, alpha = 1e-6: 0.1 x 43.2 / 3.6e4), smallest 0.0024% (n = 20, alpha = 1e-6: 0.1 x 2,578 / 1.1e7) -> 0.002-0.012%, the same range as the Summary and section 6 item 8 of SCALING_IS.md. (Team-rule basis would give 0.003-0.017%; not mixed.) IQAE/IS query ratio on the interpolated basis is 839-4,104x (not quoted); the statement 'needs fewer queries' holds at every n and both alpha on both bases. The crossover extrapolates IQAE cost as 1/eps and sampler cost as 1/eps^2. Same computation for the other targets, for the merge step: at least 2 exhausted (primitive-variable sampler) 0.0116-0.256% -> 0.01-0.26%; loss target (two-step latent-factor sampler GL) 0.252-3.42% -> 0.25-3.4%, both as in the Summary; the 0.4-4% of section 7 item 6 is the committed IQAE calls of results/scaling.json (alpha = 0.05, n = 2, 5, 10, 20 only: 0.1 x GL budget / calls = 4.0, 0.66, 0.38, 0.40%), a different basis, and must not be mixed with the interpolated both-alpha 0.25-3.4%. Reviewer additions. Recomputed from scaling_is.json (interpolated IQAE budget at 10% RMSE over the exact-variance budget of the primitive-variable sampler BB, all_exhausted, ten sizes n = 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, both alpha): ratio 839-4,104 (> 1 in all 20 cells); eps* = 0.1 x N_IS / B_IQAE = 0.0024364% (n = 20, alpha 1e-6) to 0.0119139% (n = 2, alpha 1e-6), the best genuine sampler being BB in all 20 cells (scaling_crossover.json). The crossover is an extrapolation from the 10% budgets (IQAE cost ~ 1/eps, IS cost ~ 1/eps^2), hence 'Extrapolating'. Rounding: the text keeps the SCALING_IS.md string 0.002-0.012% (3-decimal rounding of 0.00244-0.01191); 0.0024-0.012% would be the two-significant-figure form (owner decision, see the summary). One basis only: interpolated IQAE budgets, both alpha; no team-rule figure, no v2 IW-IQAE figure. Final editor (consistency pass): crossover for 'all exhausted' written 0.0024-0.012% (was 0.002-0.012%): same two-significant-figure rounding as PB24 and scaling_crossover.json (0.0024364-0.0119139%); alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'.

Reconciliation of the two earlier proposals: S2 #15 states 'importance sampling needs fewer queries than IQAE for 10% relative RMSE at every portfolio size we tested' without the target, the oracle label or the crossover. Adopted with its scope (P(all n exhausted), term-level oracle built only for this target, oracle-assisted calibration, alpha = 0.05 and 1e-6) and with the crossover precision added (owner rule: keep the positive finding visible). Two places in SCALING_IS.md quote the loss-target crossover differently (Summary and section 6 item 8: 0.25-3.4%; section 7 item 6: 0.4-4%); not used here. For the 'all exhausted' target used here, the JSON (0.0024-0.0119%) supports the range given in the Summary and in section 6 item 8. Reviewers: rules asked for 'in this single-factor model', 'at every portfolio size tested', the word 'Extrapolating' and 'counted in queries only'; numbers added scaling_crossover.json as evidence and noted that '0.002' is 0.00244 at one significant figure (text kept; the string is the one in SCALING_IS.md lines 54 and 524). Adopted both; editor wrote 'IQAE (ideal noiseless emulation)' and 'IQAE budgets interpolated' so the owner's wording and the one-basis rule are literal.

Earlier proposals covering this sentence: S2 #15.

### PA-15 · submission/proposal/proposal.html:125-125

**Scope:** other · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```html
so the advantage is largest where <i>a</i> is tiny, which is exactly the rare joint tail.
```

Proposed replacement:

```html
so the advantage over plain Monte Carlo is largest where <i>a</i> is tiny, which is the rare joint tail. Importance sampling removes most of that 1/<i>a</i> cost classically (on <span class="mono">adb-base</span>, an analytic per-peril exponential tilt lowers the relative variance of the estimator from about 3.2&nbsp;×&nbsp;10<sup>4</sup> to about 20), so the comparison that matters is against importance sampling (Sections 2.7 and 2.8).
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:486`: `| adb-base | 0.0486 | 157.5 | 0.0488 (1.004x) | 157.5 (ORACLE) | 31612 |`
- `results/classical_extension/tilt_benchmark.md:16`: `| adb-base | 3.1633e-05 | 1207.5 | 586.6 | 157.5 | 19.7 |`
- `results/classical_extension/tilt_benchmark.md:496`: `| adb-base | 0.0462 / 0.2186 | 19.69 |`
- `docs/SCALING_IS.md:19`: `Plain Monte Carlo is a weak baseline for a rare tail.`

Derivation: Relative variance of the one-sample estimator on adb-base: plain Monte Carlo (theta = 0) 31,612 -> 'about 3.2 x 10^4'; per-peril tilt 19.7 -> 'about 20' (a reduction of 1,600x). The first clause is unchanged except for 'over plain Monte Carlo'.

Reconciliation of the two earlier proposals: S2 #16 gives the qualitative version without numbers and points to Section 2.8 only; the adb-base relative variances (Stage 1 table, section 5.1 / tilt_benchmark.md section 8) are added as the evidence for 'removes most of that 1/a cost'. No conflict on the claim itself.

Earlier proposals covering this sentence: S2 #16.

### PA-16 · submission/proposal/proposal.html:128-128

**Scope:** other · **Basis:** none · **Consequence:** low

Current (verbatim):

```html
On the rare joint tail its RMSE plateaued near 15% from about 2.6&nbsp;×&nbsp;10<sup>4</sup> calls, because the likelihood occasionally locked onto a wrong mode.
```

Proposed replacement:

```html
On the rare joint tail its RMSE plateaued near 15% from about 2.6&nbsp;×&nbsp;10<sup>4</sup> oracle calls (ideal noiseless emulation, counted in queries only; maximum-likelihood AE has no confidence level, so no IQAE α applies), because the likelihood occasionally locked onto a wrong mode.
```

Evidence:

- `docs/V2_NOTES.md:19`: `MLAE's error stalled near 15% on the rare tail`
- `results/results.json:1048`: `0.14975026595569743`
- `results/results.json:1053`: `0.14333690978165678`
- `results/results.json:1058`: `0.16536797148607071`
- `results/results.json:1047`: `25950`

Derivation: No new number: MLAE (v1, results/results.json 'QAE (ideal)', both-exhausted target, 40 replications) has RMSE 0.150, 0.143, 0.165 at 25,950 (line 1047), 51,600 and 102,850 calls. MLAE has no confidence level (jointloss/qae.py mlae has no alpha argument), so no IQAE alpha applies; the replacement states this, ideal emulation and queries only. Final editor (consistency pass): alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'.

Reconciliation of the two earlier proposals: Numbers reviewer: the owner rule needs the IQAE alpha stated, and MLAE has none; say so (the checker warning of the draft). Rules reviewer: ok. Adopted.

Earlier proposals covering this sentence: none (missed by both lists; owner rule: every quantum number states ideal emulation, queries only and alpha).

### PA-17 · submission/proposal/proposal.html:128-128

**Scope:** other · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```html
With Clopper–Pearson intervals at <i>α</i>&nbsp;=&nbsp;0.05, empirical coverage is 0.95–1.00 in every cell we ran, and the error keeps falling: 3.6% at 8&nbsp;×&nbsp;10<sup>4</sup> calls and 2.0% at 2.0&nbsp;×&nbsp;10<sup>5</sup> calls on the rare tail.
```

Proposed replacement:

```html
With Clopper–Pearson intervals at α&nbsp;=&nbsp;0.05, empirical coverage is 0.95–1.00 in every cell we ran, and the error keeps falling: 3.6% at 8&nbsp;×&nbsp;10<sup>4</sup> calls and 2.0% at 2.0&nbsp;×&nbsp;10<sup>5</sup> calls on the rare tail (plain IQAE; relative RMSE of 200 runs per cell in ideal noiseless emulation, counted in oracle queries only). At this α about 1 run in 2,000 has an error above 50% (importance-weighted IQAE with the brief's proposal on <span class="mono">adb-base</span>: 49 of 100,000 runs), which inflates the RMSE over many runs; plain IQAE was not re-run with that many runs (<code>docs/CLASSICAL_EXTENSION.md</code>).
```

Evidence:

- `results/v2_results.json:1477`: `"calls": 75617.5`
- `results/v2_results.json:1479`: `"rmse": 0.035989428508682246`
- `results/v2_results.json:1493`: `"calls": 204059.5`
- `results/v2_results.json:1495`: `"rmse": 0.020008609175985088`
- `docs/CLASSICAL_EXTENSION.md:10`: `49 of 100,000 runs with error above 50%`
- `results/classical_extension/tilt_benchmark.md:337`: `| brief | 0.05 | 100,000 | 58,302 | 0.0369 | 0.0104 | 0.0715 | 2.215 | 337 | 49 (4.90e-04; 95% CI 3.6e-04-6.5e-04)`
- `docs/CLASSICAL_EXTENSION.md:275`: `at alpha = 0.05 the swept RMSE falls only like calls^-0.50`
- `results/v2_results.json:1711`: `"IW-IQAE coverage": 0.95,`
- `docs/CLASSICAL_EXTENSION.md:10`: `At alpha = 0.05 about 1 run in 2,000 returns a grossly wrong answer`

Derivation: Plain IQAE, both-exhausted target, results/v2_results.json: 75,617.5 calls -> RMSE 0.0360; 204,059.5 calls -> RMSE 0.0200 (200 runs per cell, alpha = 0.05), shown in the text as 3.6% at 8e4 and 2.0% at 2.0e5 calls as before. 49 of 100,000 IW-IQAE runs (brief's proposal, adb-base, alpha = 0.05) have error above 50%: 4.9e-4, about 1 run in 2,000. Plain IQAE was not re-measured with 20,000 runs. Rate by proposal at alpha = 0.05 (100,000 runs, adb-base, error above 50%): brief 49 (1 in 2,041), single tilt 28, per-peril tilt 8, loss2 32 (1 in 3,125); the text quotes the brief's proposal only. Coverage 0.95-1.00 holds in every v2 cell (minimum 0.95, v2_results.json line 1711) and every extension cell (minimum 0.985). Final editor (consistency pass): alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'.

Reconciliation of the two earlier proposals: Both reviewers: 'grossly wrong' is undefined (Stage 1 counts runs with error above 50%) and 1 in 2,000 is the brief's proposal only (49 of 100,000 runs), so the proposal and the 50% criterion are named; rules also: 'at that size' -> 'with that many runs' (the size is a run count). Merged into one text; both adopted.

Earlier proposals covering this sentence: none (S1 8.2/8.3 touch the same 2.0% figure only in the V2_NOTES table and the risk table, with the same caveat).

### PB01 · submission/proposal/proposal.html:154-154

**Scope:** provenance · **Basis:** stage1 · **Consequence:** low

Current (verbatim):

```html
<b>Repetitions.</b> 40 per classical cell and 200 per quantum cell; seed 2026.
```

Proposed replacement:

```html
<b>Repetitions.</b> 40 per classical cell and 200 per IQAE and IW-IQAE cell (80 per MLAE cell), IQAE α&nbsp;=&nbsp;0.05; seed 2026 (Tables 3 and 4, Figure 1). The classical extension (<code>docs/CLASSICAL_EXTENSION.md</code>) repeats the comparison with 2,000 replications per importance-sampling cell and 20,000 IW-IQAE runs per cell at α&nbsp;=&nbsp;0.05 and 10<sup>−6</sup>, with its own seeds (20261125 and 20261128, listed in <code>results/classical_extension/tilt_benchmark.json</code>).
```

Evidence:

- `results/v2_results.json:4`: `"reps_quantum": 200`
- `results/v2_results.json:2`: `"seed": 2026`
- `docs/CLASSICAL_EXTENSION.md:5`: `alpha = 0.05 is the published v2 setting`
- `docs/CLASSICAL_EXTENSION.md:49`: `Classical: 2000 replications per cell. IW-IQAE: 20,000 runs per cell`
- `docs/CLASSICAL_EXTENSION.md:49`: `SeedSequence([20261128, scenario, section, ...])`
- `results/classical_extension/tilt_benchmark.md:9`: `` Seeds: tuning `SeedSequence([20261125, scenario, ...])` ``
- `run_benchmarks.py:47`: `for _ in range(REPS * 2)`
- `run_benchmarks_v2.py:24`: `Q_REPS = 5 * REPS`
- `results/v2_results.json:3`: `"reps_classical": 40`
- `results/results.json:3`: `"reps": 40`
- `results/classical_extension/tilt_benchmark.json:19`: `"classical_reps": 2000`
- `results/classical_extension/tilt_benchmark.json:20`: `"quantum_runs": 20000`
- `results/classical_extension/tilt_benchmark.json:101`: `"tuning_entropy": 20261125`
- `results/classical_extension/tilt_benchmark.json:102`: `"evaluation_entropy": 20261128`

Derivation: No computed number. v2: seed 2026, 40 classical and 200 quantum replications (results/v2_results.json; run_benchmarks_v2.py Q_REPS = 5 * REPS), alpha = 0.05 = jointloss/iqae.py default. Figure 1 also plots MLAE and the v1 classical curves from results/results.json (seed 2026, 40 classical replications, MLAE REPS * 2 = 80 runs per point, run_benchmarks.py:47). Extension: classical_reps 2000 (importance-sampling cells), quantum_runs 20000 (IW-IQAE cells), alphas 0.05 and 1e-6, entropies 20261125 (tuning) and 20261128 (evaluation) (tilt_benchmark.json meta). Final editor (consistency pass): alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'.

Earlier proposals covering this sentence: S1 8.3 further-sentences table, line 154 (append the extension's replications and seeds); S2 none.

### PB02 · submission/proposal/proposal.html:159-159

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```html
Solid lines with circles are classical (paths); dashed lines with squares are quantum (oracle calls, ideal emulation). MLAE is our first prototype. Isolated RMSE spikes on quantum curves are the 1–2% of IQAE runs whose confidence interval missed; medians are smooth.
```

Proposed replacement:

```html
Solid lines with circles are classical (paths): Monte Carlo, Sobol, importance sampling with the brief's proposal and with the loss<sup>2</sup> proposal, and stratified importance sampling. Dashed lines with squares are quantum (oracle calls, queries only, not gates, time or hardware; ideal noiseless emulation, IQAE and IW-IQAE at α&nbsp;=&nbsp;0.05 with 200 runs per point). The IW-IQAE curve uses the loss<sup>2</sup> proposal, the one weighted oracle built, not the brief's proposal of Tables 3 and 4. MLAE is our first prototype. Isolated RMSE spikes on quantum curves come from rare runs whose confidence interval missed: at α&nbsp;=&nbsp;0.05 and about 58,400 oracle calls (the budget of Tables 3 and 4), 3–5&nbsp;×&nbsp;10<sup>−4</sup> of IW-IQAE runs on the rare joint tail (loss<sup>2</sup> and brief's proposals; <span class="mono">adb-base</span>, 100,000 runs each) have errors above 50%, and a single such run can dominate the RMSE of a 200-run cell; medians are smooth. Importance sampling with an exponential tilt and scrambled Sobol points, which is stronger on the rare-tail panel, is not plotted (<code>docs/CLASSICAL_EXTENSION.md</code>).
```

Evidence:

- `make_plots_v2.py:28`: `("Importance (loss²)"`
- `make_plots_v2.py:29`: `("Stratified IS"`
- `make_plots_v2.py:32`: `("IW-IQAE (loss²)"`
- `results/v2_results.json:4`: `"reps_quantum": 200`
- `docs/CLASSICAL_EXTENSION.md:5`: `alpha = 0.05 is the published v2 setting`
- `results/classical_extension/tilt_benchmark.md:337`: `49 (4.90e-04; 95% CI 3.6e-04-6.5e-04)`
- `results/classical_extension/tilt_benchmark.md:343`: `32 (3.20e-04; 95% CI 2.2e-04-4.5e-04)`
- `results/classical_extension/tilt_benchmark.md:337`: `0.0160 / 0.0211 / 0.129`
- `results/classical_extension/tilt_benchmark.md:48`: `0.0071 [0.0069, 0.0073]`
- `results/classical_extension/tilt_benchmark.md:337`: `| brief | 0.05 | 100,000 | 58,302 |`
- `results/classical_extension/tilt_benchmark.md:343`: `| loss^2 | 0.05 | 100,000 | 58,887 |`
- `results/classical_extension/tilt_benchmark.md:58`: `| adb-base | brief | 0.05 | 0.1280 |`
- `results/classical_extension/tilt_benchmark.md:64`: `| adb-base | loss^2 | 0.05 | 0.1095 |`
- `jointloss/iqae.py:50`: `while (a_u - a_l) / 2 > eps`
- `jointloss/iqae.py:74`: `"estimate": float((a_l + a_u) / 2)`
- `docs/CLASSICAL_EXTENSION.md:47`: `58,439, 222,714, 64,777, 64,550, 56,376`

Derivation: 3-5e-4: runs with error above 50% at alpha = 0.05, rare tail (both exhausted), adb-base, 100,000 runs each, at the calibrated configurations (mean calls 58,302 and 58,887): loss^2 32 (3.20e-04), brief 49 (4.90e-04). The rate depends on the budget (sweep cells 5e-5 to 1.6e-3 of 20,000 runs), hence the budget label. 'A single run can dominate': one run with error e adds e^2/200 to the MSE of a 200-run cell, i.e. 3.5% of RMSE alone at e = 0.5 against the 1.3-1.8% typical RMSE; RMSE of 300-run blocks ranges from 0.0160 to 0.129 in the same cell (median 0.0211). 'Interval missed': the estimate is the interval midpoint and the stopping half-width is rel x a_enc = 0.11-0.13 of the amplitude here, so any error above 50% implies the final interval missed the truth. Series list from make_plots_v2.py SERIES. The original 1-2% of runs (V2_NOTES 68-69) is the interval-miss rate (coverage about 0.987-0.995), not the gross-error rate. Final editor (consistency pass): alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'.

Earlier proposals covering this sentence: S1 8.3 Figure 1 caption (append: classical set, IW-IQAE curve uses loss^2, the 1-2% of runs versus the rarer gross errors); S2 none.

### NEW-C2-03 · submission/proposal/proposal.html:163-163

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```html
Equal-budget comparison on the rare joint tail (both bonds exhausted), all five scenarios.
```

Proposed replacement:

```html
Equal-budget comparison on the rare joint tail (both bonds exhausted), all five scenarios. The classical cells are 40-replication RMSEs (about 11% standard error), so they scatter around the exact values; the exact RMSE of i.i.d. importance sampling with the brief's proposal at these budgets is 9.6–14.5%.
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:279`: `is a 40-replication RMSE (about 11% standard error)`
- `docs/CLASSICAL_EXTENSION.md:9`: `9.6-14.5% with the brief's proposal`
- `results/classical_extension/tilt_benchmark.md:26`: `| adb-base | 0.04859 | 0.04624 / 0.21862 | 0.144 |`
- `results/classical_extension/tilt_benchmark.md:27`: `| adb-independent | 0.05533 | 0.05241 / 0.31987 | 0.145 |`
- `results/classical_extension/tilt_benchmark.md:29`: `| adb-rain-stress | 0.04832 | 0.04624 / 0.17758 | 0.0963 |`
- `results/v2_results.json:3`: `"reps_classical": 40`
- `results/v2_results.json:1750`: `"Importance": 0.11740102579323507`
- `submission/proposal/proposal.html:170`: `<td class="num">0.072</td>`

Derivation: Exact i.i.d. RMSE of importance sampling with the brief's proposal at the five v2 budgets M = 58,439 / 222,714 / 64,777 / 64,550 / 56,376: sqrt(relvar / M) = 0.1437, 0.1447, 0.1242, 0.0963, 0.1381 (relvar 1207.5, 4663.5, 998.6, 598.2, 1075.3; tilt_benchmark.md section 1), i.e. 9.6-14.5%. The 'Importance' cells of Table 3 are the published 40-replication sampled values 0.117, 0.149, 0.117, 0.072, 0.142 (7.2-14.9%), between 0.75x and 1.03x of the exact values; 'about 11% standard error' is the figure of Stage 1 limitation 7 (1 / sqrt(2 x 40) = 0.11 for Gaussian errors). PA-02 and PB08 quote the exact 9.6-14.5% for this sampler; without this note the abstract and Table 3 appear to disagree (9.6% against 7.2% at the low end). Section 2.6 (PB01) already states the 40 replications; the caption gains the definition and the exact range. The first sentence of the caption is not in any drafted row (PB03 starts at 'IW-IQAE uses the brief's proposal'), so the two replacements do not overlap. No quantum number in the added text.

Reconciliation of the two earlier proposals: S1 8.3 (Table 3 caption) contains the clause 'classical cells are 40-replication RMSEs (the exact i.i.d. importance-sampling RMSE of the brief's proposal is 9.6–14.5%)'; PB03 omitted it. S2 has no entry. No conflict between the sources.

Earlier proposals covering this sentence: completeness lens.

### PB03 · submission/proposal/proposal.html:163-163

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** high · **Positive finding kept:** tilted-oracle

Current (verbatim):

```html
IW-IQAE uses the brief's proposal, run to a 10% target; each classical method gets the same mean budget. Relative RMSE; best per row in green.
```

Proposed replacement:

```html
Budgets count queries only (oracle applications for IQAE, sampled paths for the classical methods), not gates, time or hardware. IW-IQAE uses the brief's proposal (weighted oracle not built) in ideal (noiseless) emulation, run to a 10% target at IQAE α&nbsp;=&nbsp;0.05 with 200 runs; each classical method gets the same mean budget (Sobol: 51–59% of it). Relative RMSE; best of the columns shown in green. Over 20,000 runs the IW-IQAE RMSE is 2.2–4.3% at α&nbsp;=&nbsp;0.05 (heavy tail of rare large errors; median error 0.7–1.1%) and 1.4–2.6% at α&nbsp;=&nbsp;10<sup>−6</sup>, and importance sampling with an analytic per-peril exponential tilt and one scrambled Sobol sequence, not shown here, reaches 0.46–0.72% at the same budgets; with a tilted weighted oracle (emulated; not built or costed) IW-IQAE would be ahead of that sampler at α&nbsp;=&nbsp;10<sup>−6</sup>. Details: <code>docs/CLASSICAL_EXTENSION.md</code>.
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:47`: `brief's proposal, alpha = 0.05, 10% target`
- `results/v2_results.json:4`: `"reps_quantum": 200`
- `docs/CLASSICAL_EXTENSION.md:279`: `uses only 51-59% of the budget M`
- `docs/CLASSICAL_EXTENSION.md:10`: `2.2-4.3% (1.3-2.9x the published values)`
- `docs/CLASSICAL_EXTENSION.md:10`: `the brief-proposal RMSE is 1.4-2.6%`
- `results/classical_extension/tilt_benchmark.md:58`: `0.0433 [0.0331, 0.0525]`
- `results/classical_extension/tilt_benchmark.md:66`: `0.0217 [0.0202, 0.0241]`
- `results/classical_extension/tilt_benchmark.md:67`: `| adb-independent | brief | 1e-06 | 0.0978 | 221,469 (0.99x M) | 0.0144 [0.0142, 0.0145]`
- `results/classical_extension/tilt_benchmark.md:91`: `| adb-rain-cover | brief | 1e-06 | 0.2116 | 56,675 (1.01x M) | 0.0258 [0.0255, 0.0261]`
- `docs/CLASSICAL_EXTENSION.md:9`: `to 0.46-0.72%`
- `results/classical_extension/tilt_benchmark.md:49`: `0.0046 [0.0045, 0.0048]`
- `results/classical_extension/tilt_benchmark.md:52`: `0.0072 [0.0070, 0.0075]`
- `docs/CLASSICAL_EXTENSION.md:15`: `brief (oracle not built)`
- `jointloss/baselines.py:34`: `per = max(int(n // scrambles), 1)`
- `jointloss/baselines.py:35`: `m = int(np.floor(np.log2(per)))`
- `docs/CLASSICAL_EXTENSION.md:500`: `heavy tail of rare large errors; median error 0.7–1.1%`
- `docs/CLASSICAL_EXTENSION.md:10`: `median error stays near 1% (0.7-1.1%)`
- `docs/CLASSICAL_EXTENSION.md:20`: `1.1–2.7× more accurate`
- `docs/CLASSICAL_EXTENSION.md:20`: `3.8–7.7× more accurate`
- `docs/CLASSICAL_EXTENSION.md:273`: `**not built or costed**`
- `docs/CLASSICAL_EXTENSION.md:49`: `IW-IQAE: 20,000 runs per cell`

Derivation: Ranges are min-max over the five scenarios. 20,000-run IW-IQAE RMSE, brief proposal, alpha = 0.05: 0.0217 (adb-independent) to 0.0433 (adb-base) = 2.2-4.3%; alpha = 1e-6: 0.0144 (adb-independent) to 0.0258 (adb-rain-cover) = 1.4-2.6%. Per-peril-tilt Sobol IS at the same M (2,000 replications): 0.0046 (adb-independent) to 0.0072 (adb-rain-cover) = 0.46-0.72%. Sobol 51-59%: 8 blocks of 2^floor(log2(M/8)) points over M, e.g. 32,768/58,439 = 56%; over the five budgets 50.6%-58.9%. Table 3 cell values were checked against results/v2_results.json (all match). Numbers lens: recomputed from tilt_benchmark.json (iw_iqae brief metrics.rel_rmse, 20,000 runs; classical_qmc peril rel_rmse): alpha 0.05 0.02168-0.04330; alpha 1e-6 0.01437-0.02581; per-peril Sobol 0.004619-0.007226. Sobol fraction recomputed from jointloss/baselines.py (8 scrambles of 2^floor(log2(M // 8)) points): 56.1, 58.9, 50.6, 50.8, 58.1% for M = 58,439, 222,714, 64,777, 64,550, 56,376. Rules lens addition: the tilted-oracle clause (Stage 1 Summary 3: single tilt 1.13-2.67x and per-peril tilt 3.81-7.74x ahead of the strongest path-level sampler at alpha = 1e-6, all five scenarios; at alpha = 0.05 they are not ahead, hence 'at alpha = 1e-6'; weighted oracles not built or costed, limitation 1). The numbers themselves stay in PB08. Final editor (consistency pass): alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'.

Reconciliation of the two earlier proposals: S1 extends the caption (classical set, 51-59% Sobol, 40-replication RMSEs, 20,000-run values, new Table 3b). S2 only changes 'best per row' to 'best of the methods shown' and adds 'a term-level importance sampler reaches 0.0026 at the same budget'. Owner rule 3 forbids putting the primitive-level sampler (level B) beside the 200-run alpha = 0.05 v2 IW-IQAE figure, so S2's 0.0026 is dropped; the two-country comparison uses Stage 1 numbers. S1's new Table 3b is not representable as a replacement; its content is folded into the caption.

Earlier proposals covering this sentence: S1 8.3 Table 3 caption (line 163) and 8.2 V2_NOTES caption; S2 #17 (line 163).

### PB04 · submission/proposal/proposal.html:165-165

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```html
<th class="num">IW-IQAE</th><th class="num">Coverage</th>
```

Proposed replacement:

```html
<th class="num">IW-IQAE (ideal, α&nbsp;=&nbsp;0.05)</th><th class="num">Coverage</th>
```

Evidence:

- `results/v2_results.json:4`: `"reps_quantum": 200`
- `docs/CLASSICAL_EXTENSION.md:5`: `alpha = 0.05 is the published v2 setting`

Derivation: No computed number: labels the published v2 column (200 runs, alpha = 0.05, ideal emulation) at the numbers themselves; the caption (PB03) carries the rest. Final editor (consistency pass): alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'.

Earlier proposals covering this sentence: S1 8.3 Table 3 (caption only); S2 #17 (caption only); header cell not covered by either list.

### NEW-C2-05 · submission/proposal/proposal.html:176-176

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** low

Current (verbatim):

```html
<b>Table 4.</b> Equal-budget comparison, all targets,
```

Proposed replacement:

```html
<b>Table 4.</b> Equal-budget comparison, all targets (classical cells are 40-replication RMSEs; Sobol uses 56–74% of the budget),
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:279`: `uses only 51-59% of the budget M (8 power-of-two blocks`
- `results/v2_results.json:3`: `"reps_classical": 40`
- `jointloss/baselines.py:34`: `per = max(int(n // scrambles), 1)`
- `jointloss/baselines.py:35`: `m = int(np.floor(np.log2(per)))`
- `run_benchmarks_v2.py:139`: `("Sobol", BRIEF_METHODS["Sobol"])`
- `results/v2_results.json:1709`: `"budget": 1549,`
- `results/v2_results.json:1727`: `"budget": 5544,`
- `results/v2_results.json:1736`: `"budget": 6553,`

Derivation: The Sobol baseline (jointloss/baselines.py) runs 8 independent scrambles of 2^m points with m = floor(log2(floor(n / 8))), so it uses 8 x 2^m of the n paths it is given, between 50% and 100%. At the Table 4 budgets: n = 58,439 -> 32,768 (56.1%); 6,553 -> 4,096 (62.5%); 5,544 -> 4,096 (73.9%); 5,827 -> 4,096 (70.3%); 1,549 -> 1,024 (66.1%), i.e. 56-74%. Stage 1 limitation 7 gives 51-59% for the rare-tail budgets of Table 3 (50.6-58.9% by the same formula; PB03 quotes it); the other classical columns (MC, Importance, Stratified IS) get the full budget. The caption of Table 4 calls the whole table 'Equal-budget comparison'. The shortfall is to the classical side's disadvantage and does not change which column is best in any row: even at an optimistic Sobol rate of n^-1 the full budget would take Sobol only to 0.032 on joint attachment (0.045 printed, best column 0.028; the closest row) and to 0.0098 on expected loss (0.015 printed, best column 0.0047), and the other rows stay further away. The '40-replication' clause repeats NEW-C2-03 for this table, whose first row duplicates the adb-base row of Table 3 (Importance 0.117 sampled against 0.144 exact; Stage 1 limitation 7). The row's `current` ends where PB05's begins ('<span class="mono">adb-base</span>. Relative RMSE; ...'), so the two replacements do not overlap and read '... all targets (classical cells are 40-replication RMSEs; Sobol uses 56–74% of the budget), adb-base, in oracle queries only ...'.

Reconciliation of the two earlier proposals: S1 8.3 gives the 51-59% only for Table 3's caption (and notes 'Sobol (largest power-of-two blocks, 51–59% of the budget)'); the Table 4 caption in S1 and S2 has no Sobol qualifier. The 56-74% is derived here from the committed code and budgets, not quoted from a source. No conflict between the sources.

Earlier proposals covering this sentence: completeness lens.

### PB05 · submission/proposal/proposal.html:176-176

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** high

Current (verbatim):

```html
<span class="mono">adb-base</span>. Relative RMSE; best per row in green.
```

Proposed replacement:

```html
<span class="mono">adb-base</span>, in oracle queries only (not gates, time or hardware). IW-IQAE uses the brief's proposal (its weighted oracles are not built) in ideal (noiseless) emulation at IQAE α&nbsp;=&nbsp;0.05 with 200 runs. The last column is the best of the four classical columns shown; at the same budgets, importance sampling with scrambled Sobol points (with the brief's or the loss<sup>2</sup> proposal, or on the rare tail a per-peril exponential tilt) reaches 0.0071, 0.0081, 0.0134, 0.0159 and 0.0040 on the five rows in the order shown (<code>docs/CLASSICAL_EXTENSION.md</code>, Sections 5.2 and 5.7). Relative RMSE; best of the columns shown in green.
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:48`: `0.0071 [0.0069, 0.0073]`
- `results/classical_extension/tilt_benchmark.md:511`: `loss^2 IS (Sobol): 0.0081`
- `results/classical_extension/tilt_benchmark.md:510`: `loss^2 IS (Sobol): 0.0134`
- `results/classical_extension/tilt_benchmark.md:509`: `brief IS (Sobol): 0.0159`
- `results/classical_extension/tilt_benchmark.md:508`: `brief IS (Sobol): 0.0040`
- `docs/CLASSICAL_EXTENSION.md:5`: `alpha = 0.05 is the published v2 setting`
- `results/v2_results.json:4`: `"reps_quantum": 200`
- `docs/CLASSICAL_EXTENSION.md:15`: `brief (oracle not built)`

Derivation: The five numbers are the 'best classical here' (lowest of the eight Stage 1 cells) at the v2 budgets of Table 4, in the table's row order: both exhausted 0.0071 (per-peril tilt, Sobol), stop-loss 0.0081 (loss^2, Sobol), Pr(L>80m) 0.0134 (loss^2, Sobol), joint attachment 0.0159 (brief, Sobol), expected loss 0.0040 (brief, Sobol); each is below the published best classical of that row (0.117, 0.0387, 0.0451, 0.0283, 0.0047). Sobol cells are sampled (2,000 replications). Final editor (consistency pass): alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'.

Reconciliation of the two earlier proposals: S2 #18 also appends a term-level importance sampler (0.0026, 'about 7x better than IW-IQAE') and a latent-factor sampler (0.031, '1.8x worse') to two table cells: both put a Stage 2 sampler (levels B and C) beside the v2 IW-IQAE figure and are dropped (owner rule 3). S1's small note under the table is folded into the caption because a replacement cannot insert a new paragraph.

Earlier proposals covering this sentence: S1 8.3 Table 4 (caption, header, small note under the table); S2 #18 (caption 'best of the methods shown').

### PB06 · submission/proposal/proposal.html:178-178

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```html
<th class="num">IW-IQAE</th><th class="num">MC</th>
```

Proposed replacement:

```html
<th class="num">IW-IQAE (ideal, α&nbsp;=&nbsp;0.05)</th><th class="num">MC</th>
```

Evidence:

- `results/v2_results.json:4`: `"reps_quantum": 200`
- `docs/CLASSICAL_EXTENSION.md:5`: `alpha = 0.05 is the published v2 setting`

Derivation: No computed number; same labelling as PB04. Final editor (consistency pass): alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'.

Earlier proposals covering this sentence: S1 8.3 Table 4 (caption/header 'Best of these four' only); S2 #18 (caption only); this header cell is in neither list.

### PB07 · submission/proposal/proposal.html:178-178

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```html
<th>Best classical</th>
```

Proposed replacement:

```html
<th>Best of the four classical columns</th>
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:277`: `"Best classical" in this note means the best of the sampling baselines evaluated`

Derivation: No number. The column is the best of the four classical columns of the table (MC, Sobol, Importance, Stratified IS), i.e. results/v2_results.json equal_budget_all_scenarios.

Reconciliation of the two earlier proposals: Wording only: S1 'Best of these four', S2 'Best classical shown'. Chose the explicit 'Best of the four classical columns', which cannot be read as 'best classical method' (same intent as both).

Earlier proposals covering this sentence: S1 8.3 Table 4 ('Best of these four'); S2 #18 ('Best classical shown').

### B4R01 · submission/proposal/proposal.html:181-181

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** low

Current (verbatim):

```html
<td>Stratified IS, 2.1× worse</td>
```

Proposed replacement:

```html
<td>Stratified IS, 2.0× worse</td>
```

Evidence:

- `results/v2_results.json:1737`: `"IW-IQAE": 0.0194957471758863`
- `results/v2_results.json:1742`: `"Stratified IS": 0.0387448739040853`

Derivation: Stop-loss, adb-base, budget 6,553: Stratified IS 0.0387449 / IW-IQAE 0.0194957 = 1.987 -> 2.0x. The table's 2.1x is 0.039/0.019 of its rounded cells (owner rule: unrounded values for every ratio). The cell stays under the Table 4 caption (PB05) and the 'IW-IQAE (ideal, alpha = 0.05)' header (PB06). Completeness lens (NEW-C2-01) recomputed the other cells of this column from results/v2_results.json: 6.53 (6.5x), 2.63 (2.6x), 1.27 (1.3x) stay.

Reconciliation of the two earlier proposals: The drafters left lines 180-184 unchanged and flagged 2.1x and 4.4x as open issues; the owner's rule decides it: unrounded values for every ratio.

Earlier proposals covering this sentence: owner rule on rounded table cells; drafter's 'unchanged' entry for lines 180-184 lists it as an open issue; also proposed independently by the completeness lens as NEW-C2-01 (duplicate dropped here).

### B4R02 · submission/proposal/proposal.html:184-184

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** low

Current (verbatim):

```html
<td>Stratified IS, 4.4× <i>better</i></td>
```

Proposed replacement:

```html
<td>Stratified IS, 4.6× <i>better</i></td>
```

Evidence:

- `results/v2_results.json:1710`: `"IW-IQAE": 0.02171769318862332`
- `results/v2_results.json:1715`: `"Stratified IS": 0.004675977803795493`

Derivation: Expected principal loss, adb-base, budget 1,549: IW-IQAE 0.0217177 / Stratified IS 0.0046760 = 4.645 -> 4.6x. The table's 4.4x is 0.022/0.005 of its rounded cells (owner rule: unrounded values for every ratio). Must agree with PB10 (4.6x in the bullet). The cell stays under the Table 4 caption (PB05) and the 'IW-IQAE (ideal, alpha = 0.05)' header (PB06), which carry the ideal-emulation / queries-only / alpha statement.

Reconciliation of the two earlier proposals: The drafters left lines 180-184 unchanged and flagged 2.1x and 4.4x as open issues; the owner's rule decides it: unrounded values for every ratio.

Earlier proposals covering this sentence: owner rule on rounded table cells; drafter's 'unchanged' entry for lines 180-184 lists it as an open issue; also proposed independently by the completeness lens as NEW-C2-02 (duplicate dropped here).

### PB08 · submission/proposal/proposal.html:191-191

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** high · **Positive finding kept:** tilted-oracle

Current (verbatim):

```html
<b>Rare joint tail:</b> ideal IW-IQAE is 4–9× more accurate per query than the best classical method in all five scenarios, including <span class="mono">adb-independent</span> where the target is 3.9&nbsp;×&nbsp;10<sup>−6</sup>. This is where the brief locates the bottleneck.
```

Proposed replacement:

```html
<b>Rare joint tail:</b> in ideal (noiseless) emulation, counted in oracle queries only (not gates, time or hardware), at equal mean budgets of 56k–223k queries and IQAE α&nbsp;=&nbsp;10<sup>−6</sup> (20,000 runs per cell), IW-IQAE with the brief's proposal (weighted oracle not built) is 5.3–9.6× more accurate than i.i.d. importance sampling with the same proposal in all five scenarios, including <span class="mono">adb-independent</span> where the target is 3.9&nbsp;×&nbsp;10<sup>−6</sup>, but 2.3–3.6× less accurate than the strongest path-level classical sampler we evaluated (importance sampling with an analytic per-peril exponential tilt and one scrambled Sobol sequence), and 1.3–2.3× less accurate with the loss<sup>2</sup> proposal, the one weighted oracle built; with the single-parameter or the per-peril tilt in the weighted oracle (emulated; not built or costed) it would be 1.1–2.7× or 3.8–7.7× more accurate than that sampler. This is where the brief locates the bottleneck. Details, including α&nbsp;=&nbsp;0.05 and the Sobol state order (these ratios use the lexicographic order of the main runs; a rain-major order would lower that sampler's RMSE by 4–18% and the 3.8–7.7× range to 3.1–6.8×): <code>docs/CLASSICAL_EXTENSION.md</code>.
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:47`: `58,439, 222,714, 64,777, 64,550, 56,376`
- `docs/CLASSICAL_EXTENSION.md:15`: `5.26–9.57× (3.12–6.39×)`
- `results/classical_extension/tilt_benchmark.md:193`: `| adb-rain-cover | IW-IQAE brief | 5.26x* | 1.18x | 0.73x | 2.94x | 3.76x* | 0.53x | 0.28x | 1.65x | 0.28x |`
- `results/classical_extension/tilt_benchmark.md:181`: `| adb-independent | IW-IQAE brief | 9.57x* | 3.88x | 0.83x | 8.44x | 8.45x* | 2.64x | 0.32x | 6.88x | 0.32x |`
- `docs/CLASSICAL_EXTENSION.md:20`: `2.3–3.6× less accurate`
- `results/classical_extension/tilt_benchmark.md:189`: `| adb-rain-stress | IW-IQAE brief | 6.80x* | 2.46x | 1.23x | 4.37x | 3.82x* | 1.03x | 0.44x | 2.16x | 0.44x |`
- `docs/CLASSICAL_EXTENSION.md:20`: `1.3–2.3× less accurate`
- `docs/CLASSICAL_EXTENSION.md:20`: `1.1–2.7× more accurate`
- `docs/CLASSICAL_EXTENSION.md:20`: `3.8–7.7× more accurate`
- `docs/CLASSICAL_EXTENSION.md:16`: `0.43–0.79× (0.15–0.45×)`
- `docs/CLASSICAL_EXTENSION.md:17`: `1.13–2.67× (0.15–0.58×)`
- `docs/CLASSICAL_EXTENSION.md:18`: `3.81–7.74× (0.37–0.88×)`
- `docs/CLASSICAL_EXTENSION.md:273`: `the only weighted oracle built and costed is for the loss² proposal`
- `results/classical_extension/tilt_benchmark.md:17`: `| adb-independent | 3.9239e-06 | 4663.5 | 3083.8 | 730.5 | 31.5 | 30.2 (oracle) | 26.3 (oracle) | 222,714 |`
- `docs/CLASSICAL_EXTENSION.md:9`: `to 0.46-0.72%`
- `docs/CLASSICAL_EXTENSION.md:49`: `IW-IQAE: 20,000 runs per cell`
- `docs/CLASSICAL_EXTENSION.md:9`: `would lower this RMSE by a further 4%-18% depending on scenario`
- `docs/CLASSICAL_EXTENSION.md:260`: `would be 3.1–6.8× instead of 3.8–7.7×`

Derivation: All ranges are min-max over the five scenarios at alpha = 1e-6, 20,000 IW-IQAE runs per cell, equal mean budgets M = 56,376 (adb-rain-cover) to 222,714 (adb-independent). Same-proposal i.i.d. IS / IW-IQAE(brief): 5.26-9.57 -> 5.3-9.6x. Strongest classical / IW-IQAE(brief): 0.28-0.44 (0.28 adb-rain-cover, 0.44 adb-rain-stress) -> inverse 2.27-3.57 = 2.3-3.6x less accurate; loss^2: 0.43-0.79 -> inverse 1.27-2.33 = 1.3-2.3x less accurate; single tilt: 1.13-2.67 -> 1.1-2.7x more accurate; per-peril tilt: 3.81-7.74 -> 3.8-7.7x more accurate. alpha = 0.05 ratios are in the pointer. The 3.9e-6 target is adb-independent's a (3.9239e-06). Numbers lens: recomputed from tilt_benchmark.json derived.ratios: i.i.d. same-proposal 5.2595-9.5665; strongest/IW brief 0.2800-0.4444 (inverse 2.2503-3.5718); loss^2 0.4256-0.7933 (inverse 1.2605-2.3499); single tilt 1.1262-2.6651; per-peril 3.8093-7.7445. 'Path-level' = level A (owner's rule). State order: sobol_state_order peril rain-major / lexicographic = 0.82-0.96 (CE 5.10), same-tilt range 3.1-6.8x (CE 5.10). Final editor (consistency pass): alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'; budget range '56,376-222,714' -> '56k-223k' (the form of PA-02, PC04, PC11, RM02, V2-08; Table 3 prints the exact budgets).

Reconciliation of the two earlier proposals: S2 #19 keeps '5-9x' against 'the best classical baseline in that benchmark (the brief's importance sampler)' and adds 'a term-level classical importance sampler is about 7x more accurate than IW-IQAE on adb-base (0.26% vs 1.80% at 58,439 queries)'. That 5-9x rests on the published 200-run alpha = 0.05 figure, and the 0.26% sampler is a level-B primitive-variable sampler compared with the v2 IW-IQAE figure: both excluded by owner rules 2-3. S1's path-level numbers (alpha = 1e-6, 20,000 runs) are used.

Earlier proposals covering this sentence: S1 8.3 rare-tail bullet (line 191); S2 #19 (line 191).

### PB09 · submission/proposal/proposal.html:192-192

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium · **Positive finding kept:** tilted-oracle

Current (verbatim):

```html
<b>Tail expectations and exceedance:</b> 2–3× more accurate than the best classical method at equal budget.
```

Proposed replacement:

```html
<b>Tail expectations and exceedance</b> (<span class="mono">adb-base</span>, ideal emulation, oracle queries only, equal mean budgets of 5,544 and 6,553 queries, IQAE α&nbsp;=&nbsp;10<sup>−6</sup>, 20,000 runs per cell): IW-IQAE with the brief's proposal reaches 1.5% relative RMSE on Pr(<i>L</i>&nbsp;&gt;&nbsp;US$80m) and 2.1% on the stop-loss, against 1.3% and 0.8% for the strongest path-level classical sampler we evaluated (importance sampling with the loss<sup>2</sup> proposal and scrambled Sobol points). The margins over the best of the four classical methods of Table 4 do not survive that baseline (classical-to-IW-IQAE RMSE ratios 0.38–1.07× over the four proposals and both targets; 1 is parity), and with the single-parameter tilt in the weighted oracle (emulated; not built or costed) IW-IQAE would reach 0.77% on the stop-loss, about level with the 0.81% of that sampler.
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:510`: `| loss_exceed_T_prob | 5,544 | 0.0171 | 0.0451 (Stratified IS)`
- `results/classical_extension/tilt_benchmark.md:511`: `| stop_loss_usd_m | 6,553 | 0.0195 | 0.0387 (Stratified IS)`
- `results/classical_extension/tilt_benchmark.md:516`: `| loss_exceed_T_prob | brief | 1e-06 | 5,525 (1.00x M) | 0.0152 [0.0150, 0.0153]`
- `results/classical_extension/tilt_benchmark.json:20422`: `"rel_rmse": 0.021480858165905975`
- `results/classical_extension/tilt_benchmark.md:524`: `| stop_loss_usd_m | brief | 1e-06 | 6,579 (1.00x M) | 0.0215 [0.0212, 0.0218]`
- `results/classical_extension/tilt_benchmark.md:516`: `loss^2 IS (Sobol): 0.0134 | 0.88x`
- `results/classical_extension/tilt_benchmark.md:526`: `| stop_loss_usd_m | tilt | 1e-06 | 6,603 (1.01x M) | 0.0077 [0.0076, 0.0078]`
- `docs/CLASSICAL_EXTENSION.md:23`: `0.38-1.07x at alpha = 1e-6`
- `docs/V2_NOTES.md:143`: `2. IW encoding for expectation targets needs f(final) inside the final rotation.`
- `results/classical_extension/tilt_benchmark.md:524`: `loss^2 IS (Sobol): 0.0081`
- `docs/CLASSICAL_EXTENSION.md:49`: `IW-IQAE: 20,000 runs per cell`

Derivation: alpha = 1e-6, 20,000 runs, equal mean calls ~ M (5,544 for Pr(L>80m), 6,553 for the stop-loss). IW-IQAE(brief) RMSE: 0.015161 -> 1.5% (Pr(L>80m)), 0.021481 -> 2.1% (stop-loss; the md shows 0.0215). Best classical = loss^2 proposal with one scrambled Sobol sequence: 0.0134 -> 1.3%, 0.0081 -> 0.8%. Ratios best classical / IW-IQAE over the four proposals at alpha = 1e-6: 0.88, 1.00, 0.48, 1.07 (Pr(L>80m)); 0.38, 1.06, 0.50, 0.65 (stop-loss) -> 0.38-1.07. Single tilt, stop-loss: 0.0077 against 0.0081 -> 1.06x. The published margins are 2.0x (stop-loss: 0.038745/0.019496 = 1.987; the table's 2.1x is from rounded cells) and 2.6x (0.045109/0.017125 = 2.634). Numbers lens: ratios recomputed to 0.379-1.068; 'path-level' added (owner's rule 2 wording). Final editor (consistency pass): alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'.

Reconciliation of the two earlier proposals: S2 #20 narrows the margin to 'about 1.8x' using a latent-factor (level-C) sampler's exact-variance 3.1% against the v2 IW-IQAE 1.7%: a Stage 2 sampler beside the v2 figure, forbidden by owner rule 3, and 'Stop-loss was not re-tested' is no longer true. S1's path-level comparison (strongest sampler at alpha = 1e-6, 20,000 runs) is used; it removes the margin altogether.

Earlier proposals covering this sentence: S1 8.3 tail-expectation bullet (line 192); S2 #20 (line 192).

### PB10 · submission/proposal/proposal.html:193-193

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** low

Current (verbatim):

```html
<b>Smooth, common targets:</b> strong classical methods win or tie. Stratified importance sampling is 4.4× better on expected loss, and Sobol is competitive.
```

Proposed replacement:

```html
<b>Smooth, common targets:</b> strong classical methods win or tie (<span class="mono">adb-base</span>, equal oracle-query budget, ideal emulation of IW-IQAE at IQAE α&nbsp;=&nbsp;0.05 with 200 runs). Stratified importance sampling is 4.6× better on expected loss, and Sobol is competitive; the exponential tilts of <code>docs/CLASSICAL_EXTENSION.md</code> do not help on expected loss.
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:508`: `| expected_loss_usd_m | 1,549 | 0.0217 | 0.0047 (Stratified IS) | 0.0268 | 0.0531 | 0.0898`
- `docs/CLASSICAL_EXTENSION.md:188`: `Both tilts are **worse** than the brief's proposal on expected loss and joint attachment`
- `results/v2_results.json:1710`: `"IW-IQAE": 0.02171769318862332`
- `results/v2_results.json:1715`: `"Stratified IS": 0.004675977803795493`

Derivation: 4.6x = unrounded results/v2_results.json adb-base expected_loss_usd_m: IW-IQAE 0.02171769 / Stratified IS 0.00467598 = 4.644 (Table 4's 4.4x is 0.022/0.005 of its rounded cells; owner rule: unrounded values for every ratio). Tilts on expected loss: exact i.i.d. RMSE 0.0268 (brief), 0.0531 (single tilt), 0.0898 (per-peril tilt) at M = 1,549, Sobol 0.0040 (brief), 0.0149, 0.0457, so both tilts are worse. The qualifier restates the Table 4 setting (adb-base, published 200-run alpha = 0.05 IW-IQAE value). Final editor (consistency pass): alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'.

Earlier proposals covering this sentence: S1 8.3 smooth-targets bullet (line 193) and 8.2 'append (ideal emulation, equal query budget, adb-base; the tilts do not help expected loss)'; S2 none.

### PB11 · submission/proposal/proposal.html:194-194

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```html
<b>Accounting:</b> a query is one application of <i>A</i>. The weighted oracle costs more gates per query than the plain one (Section 3), so per-query advantage is not wall-clock advantage. Per-gate parity requires the QROM lookup described in Section 3.4.
```

Proposed replacement:

```html
<b>Accounting:</b> a query is one application of <i>A</i> (classical: one sampled path), and every quantum accuracy figure here is ideal (noiseless) emulation counted in oracle queries, not gates, run time or hardware. The only weighted oracle built and costed (the loss<sup>2</sup> proposal) needs 24,545 CX per application of <i>A</i>, against 850 for the plain oracle (Section 3), and the exact solver takes under 1&nbsp;ms on this instance, so a per-query ratio says nothing about run time. Per-gate parity of IW-IQAE with plain QAE requires the QROM lookup described in Section 3.4, which is a projection.
```

Evidence:

- `results/resources.json:48`: `"cx": 24545,`
- `results/resources.json:24`: `"cx": 850,`
- `docs/CLASSICAL_EXTENSION.md:273`: `the only weighted oracle built and costed is for the loss² proposal`
- `docs/CLASSICAL_EXTENSION.md:166`: `median of 0.70-0.89 ms per scenario`
- `results/classical_extension/tilt_benchmark.md:472`: `| adb-base | 58,439 | 3.10 | 3.45 | 4.03 | 3.12 | 3.10 | 3.39 | 4.07 | 3.05 | 0.24 | 0.20 | 0.94 |`
- `docs/V2_NOTES.md:108`: `*projected*, not built, to bring IW-IQAE to **4.1e9 T at 1.4% error versus 4.2e9 T at 2.0%`

Derivation: 24,545 and 850 CX are the transpiled A circuits (importance-weighted, plain) of results/resources.json, equal to Table 7 rows 3 and 1; the weighted one is the loss^2 oracle (its encoded amplitude 5.0234e-4 and W = 0.0630 equal the loss^2 values in results/v2_results.json). 'Under 1 ms': the exact solver (all five targets) has a median of 0.70-0.89 ms per scenario on an idle machine (regeneration_check.json). The QROM figures are projections (V2_NOTES). Both lenses: 'every quantum accuracy figure here' (the CX counts of the same sentence are circuit resources, not emulation figures); the sentence holds no accuracy number, so no IQAE alpha is owed (has_quantum_number false).

Earlier proposals covering this sentence: none (neither list covers line 194; the same 'per-query advantage is not wall-clock advantage' sentence also sits in docs/V2_NOTES.md lines 70-71).

### PB12 · submission/proposal/proposal.html:201-201

**Scope:** provenance · **Basis:** stage2 · **Consequence:** low

Current (verbatim):

```html
(agreement to 10<sup>−13</sup>)
```

Proposed replacement:

```html
(relative difference below 3×10<sup>−13</sup>, in the committed run and in a clean re-run)
```

Evidence:

- `results/scaling.json:96`: `"rel_diff": 5.3982104820844874e-14`
- `results/scaling.json:101`: `"rel_diff": 1.1675650711064298e-13`
- `results/classical_extension/reproduction.json:34`: `"2": 3.834443159893346e-14,`
- `results/classical_extension/reproduction.json:35`: `"3": 2.2254693344293827e-13`
- `docs/SCALING_IS.md:70`: `| Statevector check of the term oracle (from that re-run) | 3.8e-14 (n = 2), 2.2e-13 (n = 3) |`
- `docs/SCALING_IS.md:69`: `re-run in a throwaway copy extracted from git HEAD`

Derivation: Committed run (results/scaling.json): 5.4e-14 (n = 2), 1.17e-13 (n = 3). Stage 2 clean re-run (run_scaling.py from a throwaway git copy): 3.8e-14, 2.2e-13. Both are below 3e-13; the second exceeds the quoted 1e-13.

Earlier proposals covering this sentence: S1 none; S2 section 1 table row 'Statevector check of the term oracle' (not mapped to a proposal.html line by S2).

### NEW-C3-01 · submission/proposal/proposal.html:203-203

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** low

Current (verbatim):

```html
Scaling of the "all <i>n</i> bonds exhausted" target with portfolio size (exact probabilities by conditional calculation).
```

Proposed replacement:

```html
Scaling of the "all <i>n</i> bonds exhausted" target with portfolio size, for the <span class="mono">adb-base</span> scenario only (synthetic portfolios cloned alternately from the two countries, one regional factor; exact probabilities by conditional calculation).
```

Evidence:

- `docs/SCALING_IS.md:903`: `One scenario (adb-base), with synthetic portfolios cloned from two countries and one regional`
- `docs/SCALING_IS.md:311`: `three targets, adb-base, T = 40n USD m`
- `results/scaling.json:3`: `adb-base parameters`
- `submission/proposal/proposal.html:200`: `all five targets in all five scenarios`

Derivation: No computed number. results/scaling.json 'model' reads 'single regional factor; countries cloned alternately from KGZ/TJK; adb-base parameters'; docs/SCALING_IS.md section 3 ('Scope. n in {2, 3, 4, 5, 6, 8, 10, 12, 15, 20}, three targets, adb-base') and section 8 ('Scope. One scenario (adb-base) ... Nothing is claimed for other dependence models') say the same. Proposal line 200 says 'in all five scenarios' only for the n = 2 reproduction check; no sentence of Section 2.8, of the Table 5 caption or of the Figure 2 caption says that the n = 2..20 study (and every Stage 2 comparison built on it) is adb-base only. The span of this row (caption sentence 1) does not overlap the span of PB13 (caption sentences 2 and 3).

Earlier proposals covering this sentence: completeness lens.

### PB13 · submission/proposal/proposal.html:203-203

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** high

Current (verbatim):

```html
Budgets for 10% relative error: Monte Carlo (1−<i>a</i>)/(0.01<i>a</i>) samples; IQAE calls calibrated by emulation on the exact amplitude. Oracle columns are built and transpiled circuits.
```

Proposed replacement:

```html
Budgets for 10% relative RMSE, in queries only (not gates, time or hardware): plain Monte Carlo (1−<i>a</i>)/(0.01<i>a</i>) samples; IQAE calls (plain IQAE with the term-level oracle; ideal noiseless emulation, calibrated on the exact amplitude, i.e. oracle-assisted; IQAE α&nbsp;=&nbsp;0.05, as committed in <code>results/scaling.json</code>); IS samples of an importance sampler on the model's primitive variables (exact-variance budget; it uses the shared-event structure and the cap rule, not the exact conditional laws). The exact conditional calculation takes about 2.5&nbsp;ms or less for every <i>n</i>. Oracle columns are built and transpiled circuits of the plain oracle, which exists only for this target. Details: <code>docs/SCALING_IS.md</code>.
```

Evidence:

- `docs/SCALING_IS.md:595`: ``the committed IQAE calls (`results/scaling.json`: team rule, α = 0.05) with this study's exact-variance``
- `docs/SCALING_IS.md:270`: `**The calibration is oracle-assisted**`
- `docs/SCALING_IS.md:285`: `A is built and verified only for P(all n exhausted)`
- `docs/SCALING_IS.md:911`: `IW-QAE, the quantum counterpart of importance sampling, was not evaluated for n > 2.`
- `docs/SCALING_IS.md:113`: `the primitive parameters: shared-event rate`
- `docs/SCALING_IS.md:115`: `the cap rule and the event definition;`
- `docs/SCALING_IS.md:119`: `It never evaluates the exact conditional term laws`
- `docs/SCALING_IS.md:16`: `answers every target in about 3 ms or less (0.28 ms at n = 2, 2.5 ms at n = 20; n = 2 to`
- `results/classical_extension/scaling_is.md:29`: `pooled/exact=0.0041)) | 2.12 |`
- `docs/SCALING_IS.md:449`: `1.2 ms at n = 10, 2.5 ms at n = 20`

Derivation: No new computed number. 'Committed' = results/scaling.json budget_10pct (team rule, jointloss.iqae default alpha = 0.05), paired with Stage 2's exact-variance classical budgets (relvar/0.01), the single basis of SCALING_IS.md section 7. 'About 2.5 ms or less': DP median re-measured on an idle machine, 0.28 ms (n = 2) to 2.5 ms (n = 20) (regeneration_check.json; the committed run, made while another benchmark was running, gave 0.27 to 2.12 ms). The IQAE alpha = 1e-6 columns and the interpolated budgets are deliberately not mixed into this table. Final editor (consistency pass): alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'.

Reconciliation of the two earlier proposals: S2 #21 also puts 'alpha = 0.05 and 10^-6' in the caption and adds an IQAE alpha = 1e-6 column (reproduction.json) and a DP column; the committed IQAE column is alpha = 0.05 only, and the alpha = 1e-6 column would be a second basis in the same table. Owner rule (one basis per ratio) decided: committed IQAE calls against exact-variance budgets, alpha = 0.05 only; alpha = 1e-6 appears only in the interpolated-basis crossover sentence (PB24); the DP time is stated in the caption instead of a column.

Earlier proposals covering this sentence: S1 8.4 (lines 203-220 'compare IQAE with plain Monte Carlo'); S2 #21 (line 203).

### PB14 · submission/proposal/proposal.html:205-205

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium

Current (verbatim):

```html
<th class="num">MC samples</th><th class="num">IQAE calls</th><th class="num">MC / IQAE</th><th class="num">Qubits</th>
```

Proposed replacement:

```html
<th class="num">Plain MC samples</th><th class="num">IQAE calls (ideal, α&nbsp;=&nbsp;0.05)</th><th class="num">Plain MC / IQAE</th><th class="num">IS samples (primitives)</th><th class="num">IQAE / IS</th><th class="num">Qubits</th>
```

Evidence:

- `docs/SCALING_IS.md:595`: ``the committed IQAE calls (`results/scaling.json`: team rule, α = 0.05) with this study's exact-variance``
- `docs/SCALING_IS.md:373`: `| 20 | 3.22e-10 | 3.1e11 | 8.9e6 [7.8e6–9.8e6]`

Derivation: Header labels only. 'IS samples (primitives)' = Stage 2's BB (b) exact-variance budget for 10% relative RMSE; 'IQAE / IS' = committed IQAE calls divided by that budget (values in PB15-PB20). Numbers lens: the IQAE header says 'ideal' like the Table 3 and 4 headers (PB04, PB06). Final editor (consistency pass): alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'.

Reconciliation of the two earlier proposals: S2 replaces 'MC / IQAE' by 'IQAE / IS' and adds alpha = 1e-6 and DP columns. The plain-MC ratio is kept (relabelled 'Plain MC / IQAE') because it is the committed published column; only IS and IQAE / IS are added, so the table keeps one IQAE basis.

Earlier proposals covering this sentence: S2 #21 ('replace MC / IQAE with IQAE / IS', add IS column); S1 none.

### PB15 · submission/proposal/proposal.html:207-207

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium

Current (verbatim):

```html
<td class="num">123×</td><td class="num">15</td>
```

Proposed replacement:

```html
<td class="num">123×</td><td class="num">43</td><td class="num">595×</td><td class="num">15</td>
```

Evidence:

- `results/scaling.json:379`: `"qae_calls": 25696.5223144869,`
- `results/classical_extension/scaling_is.json:197`: `"exact_budget": 43.17794774576053,`
- `results/classical_extension/scaling_is.md:20`: `**43** (emp 43 [36, 52])`

Derivation: n = 2: IS samples = Stage 2 BB (b) exact-variance budget for 10% relative RMSE = 43.18 -> 43; IQAE / IS = committed IQAE calls 25,696.5 (results/scaling.json, team rule, alpha = 0.05) / 43.18 = 595.1 -> 595x. Same basis in the whole row (committed IQAE calls against exact-variance budgets). The cells rely on the Table 5 caption (PB13) and header (PB14) for the ideal-emulation / queries-only / alpha statement. 

Reconciliation of the two earlier proposals: S2 replaces the MC / IQAE column and adds alpha = 1e-6 and DP columns; here the plain-MC ratio is kept and only IS and IQAE / IS are added (one IQAE basis). Ratios are unrounded, like the neighbouring MC / IQAE column.

Earlier proposals covering this sentence: S2 #21 (add IS column, replace MC / IQAE by IQAE / IS; 'about 600x at n = 2 to 3,300x at n = 20'); S1 none.

### PB16 · submission/proposal/proposal.html:208-208

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium

Current (verbatim):

```html
<td class="num">280×</td><td class="num">19</td>
```

Proposed replacement:

```html
<td class="num">280×</td><td class="num">85</td><td class="num">801×</td><td class="num">19</td>
```

Evidence:

- `results/scaling.json:501`: `"qae_calls": 67890.12323392919,`
- `results/classical_extension/scaling_is.json:4095`: `"exact_budget": 84.78000869557783,`
- `results/classical_extension/scaling_is.md:21`: `**85** (emp 68 [56, 81])`

Derivation: n = 3: IS samples = Stage 2 BB (b) exact-variance budget for 10% relative RMSE = 84.78 -> 85; IQAE / IS = committed IQAE calls 67,890.1 (results/scaling.json, team rule, alpha = 0.05) / 84.78 = 800.8 -> 801x. Same basis in the whole row (committed IQAE calls against exact-variance budgets). The cells rely on the Table 5 caption (PB13) and header (PB14) for the ideal-emulation / queries-only / alpha statement. 

Earlier proposals covering this sentence: S2 #21 (add IS column, replace MC / IQAE by IQAE / IS; 'about 600x at n = 2 to 3,300x at n = 20'); S1 none.

### PB17 · submission/proposal/proposal.html:209-209

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium

Current (verbatim):

```html
<td class="num">829×</td><td class="num">27</td>
```

Proposed replacement:

```html
<td class="num">829×</td><td class="num">185</td><td class="num">1,202×</td><td class="num">27</td>
```

Evidence:

- `results/scaling.json:585`: `"qae_calls": 222411.24496370743,`
- `results/classical_extension/scaling_is.json:11827`: `"exact_budget": 185.0569320338727,`
- `results/classical_extension/scaling_is.md:23`: `**185** (emp 213 [174, 255])`

Derivation: n = 5: IS samples = Stage 2 BB (b) exact-variance budget for 10% relative RMSE = 185.06 -> 185; IQAE / IS = committed IQAE calls 222,411.2 (results/scaling.json, team rule, alpha = 0.05) / 185.06 = 1,201.9 -> 1,202x. Same basis in the whole row (committed IQAE calls against exact-variance budgets). The cells rely on the Table 5 caption (PB13) and header (PB14) for the ideal-emulation / queries-only / alpha statement. 

Earlier proposals covering this sentence: S2 #21 (add IS column, replace MC / IQAE by IQAE / IS; 'about 600x at n = 2 to 3,300x at n = 20'); S1 none.

### PB18 · submission/proposal/proposal.html:210-210

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium

Current (verbatim):

```html
<td class="num">3,645×</td><td class="num">39</td>
```

Proposed replacement:

```html
<td class="num">3,645×</td><td class="num">441</td><td class="num">1,719×</td><td class="num">39</td>
```

Evidence:

- `results/scaling.json:749`: `"qae_calls": 758590.1922404954,`
- `results/classical_extension/scaling_is.json:19567`: `"exact_budget": 441.32476926303116,`
- `results/classical_extension/scaling_is.md:25`: `**441** (emp 463 [377, 558])`

Derivation: n = 8: IS samples = Stage 2 BB (b) exact-variance budget for 10% relative RMSE = 441.32 -> 441; IQAE / IS = committed IQAE calls 758,590.2 (results/scaling.json, team rule, alpha = 0.05) / 441.32 = 1,718.9 -> 1,719x. Same basis in the whole row (committed IQAE calls against exact-variance budgets). The cells rely on the Table 5 caption (PB13) and header (PB14) for the ideal-emulation / queries-only / alpha statement. 

Earlier proposals covering this sentence: S2 #21 (add IS column, replace MC / IQAE by IQAE / IS; 'about 600x at n = 2 to 3,300x at n = 20'); S1 none.

### PB19 · submission/proposal/proposal.html:211-211

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium

Current (verbatim):

```html
<td class="num">6,067×</td><td class="num">47</td>
```

Proposed replacement:

```html
<td class="num">6,067×</td><td class="num">604</td><td class="num">2,352×</td><td class="num">47</td>
```

Evidence:

- `results/scaling.json:791`: `"qae_calls": 1421457.93627428,`
- `results/classical_extension/scaling_is.json:23446`: `"exact_budget": 604.4196731957655,`
- `results/classical_extension/scaling_is.md:26`: `**604** (emp 544 [431, 685])`

Derivation: n = 10: IS samples = Stage 2 BB (b) exact-variance budget for 10% relative RMSE = 604.42 -> 604; IQAE / IS = committed IQAE calls 1,421,457.9 (results/scaling.json, team rule, alpha = 0.05) / 604.42 = 2,351.8 -> 2,352x. Same basis in the whole row (committed IQAE calls against exact-variance budgets). The cells rely on the Table 5 caption (PB13) and header (PB14) for the ideal-emulation / queries-only / alpha statement. 

Earlier proposals covering this sentence: S2 #21 (add IS column, replace MC / IQAE by IQAE / IS; 'about 600x at n = 2 to 3,300x at n = 20'); S1 none.

### PB20 · submission/proposal/proposal.html:212-212

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** high

Current (verbatim):

```html
<td class="num best">36,787×</td><td class="num">87</td>
```

Proposed replacement:

```html
<td class="num">36,787×</td><td class="num">2,578</td><td class="num">3,279×</td><td class="num">87</td>
```

Evidence:

- `results/scaling.json:997`: `"qae_calls": 8453585.351919632,`
- `results/classical_extension/scaling_is.json:35053`: `"exact_budget": 2577.948433473773,`
- `results/classical_extension/scaling_is.md:29`: `**2,578** (emp 3,053 [2,220, 4,054])`

Derivation: n = 20: IS samples = Stage 2 BB (b) exact-variance budget for 10% relative RMSE = 2577.95 -> 2,578; IQAE / IS = committed IQAE calls 8,453,585.4 (results/scaling.json, team rule, alpha = 0.05) / 2577.95 = 3,279.2 -> 3,279x. Same basis in the whole row (committed IQAE calls against exact-variance budgets). The cells rely on the Table 5 caption (PB13) and header (PB14) for the ideal-emulation / queries-only / alpha statement. The 'best' (green) class is removed from the plain-MC cell so the table no longer highlights the plain-Monte-Carlo ratio as the best entry.

Earlier proposals covering this sentence: S2 #21 (add IS column, replace MC / IQAE by IQAE / IS; 'about 600x at n = 2 to 3,300x at n = 20'); S1 none.

### PB21 · submission/proposal/proposal.html:217-217

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium · **Positive finding kept:** crossover

Current (verbatim):

```html
Top right: budget for 10% relative error on "all <i>n</i> exhausted", Monte Carlo versus emulated IQAE.
```

Proposed replacement:

```html
Top right: budget for 10% relative RMSE on "all <i>n</i> exhausted", in queries only: plain Monte Carlo versus emulated IQAE (ideal noiseless emulation, oracle-assisted calibration, IQAE α&nbsp;=&nbsp;0.05). Importance sampling is not in this panel; at this precision it needs far fewer queries than IQAE at every <i>n</i> shown (Table 5). Ideal IQAE would overtake it only at much higher precision (text below). <code>results/classical_extension/scaling_is_budget.png</code> adds it, with IQAE at α&nbsp;=&nbsp;0.05 and 10<sup>−6</sup> (interpolated budgets).
```

Evidence:

- `docs/SCALING_IS.md:595`: ``the committed IQAE calls (`results/scaling.json`: team rule, α = 0.05) with this study's exact-variance``
- `docs/SCALING_IS.md:270`: `**The calibration is oracle-assisted**`
- `docs/SCALING_IS.md:5`: `` `scaling_is_budget.png` ``
- `docs/SCALING_IS.md:255`: ``IQAE is emulated with `jointloss.iqae.iqae` at α = 0.05 (the scaling study's level) and α = 10⁻⁶ (the official``
- `docs/SCALING_IS.md:32`: `**Every importance sampler needs fewer queries than IQAE at every n, on this target and on P(at least 2`
- `docs/SCALING_IS.md:563`: `0.0024–0.012% on "all exhausted";`
- `docs/SCALING_IS.md:264`: `This is the number in the tables and the plot.`
- `results/classical_extension/scaling_crossover.json:30`: `"min_percent": 0.0024363806096014185,`

Derivation: No new computed number. The panel plots plain MC and the committed IQAE calls (alpha = 0.05) only (results/scaling.png, plot code run_scaling.py); the importance-sampling curve and the second alpha are in scaling_is_budget.png (interpolated IQAE budgets, SCALING_IS.md 2.7 (ii)), pointed to but not mixed in a ratio. The ordering is stated at 10% precision; the crossover precisions are in the paragraph below (PB24). Final editor (consistency pass): alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'.

Reconciliation of the two earlier proposals: S2 #22 proposes replacing the panel by scaling_is_budget.png with a long caption that mixes the interpolated budgets of that figure with Table 5's committed rule ('which gives 0.7-1.2x these values'), two bases in one sentence. Swapping an image is not a wording change: the existing figure keeps its caption (corrected) and the new figure is pointed to, each with its own basis.

Earlier proposals covering this sentence: S2 #22 (line 217); S1 none.

### PB22 · submission/proposal/proposal.html:219-219

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** high

Current (verbatim):

```html
<b>Rarer tails favour QAE.</b>
```

Proposed replacement:

```html
<b>Rarer tails hurt plain Monte Carlo most.</b>
```

Evidence:

- `docs/SCALING_IS.md:19`: ``**Plain Monte Carlo is a weak baseline for a rare tail. The 37,000× MC/IQAE ratio in `docs/SCALING.md` is a``

Derivation: No number; the 10^5-, 300- and 60-fold growth figures are in PB23.

Earlier proposals covering this sentence: S2 #23 first bullet; S1 8.3 line 219 (only the 'Plain Monte Carlo' prefix).

### PB23 · submission/proposal/proposal.html:219-219

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** high

Current (verbatim):

```html
Monte Carlo then needs 3.1×10<sup>11</sup> samples for 10% error, against 8.5×10<sup>6</sup> IQAE oracle calls: about 37,000× fewer, and the gap widens as the tail gets rarer.
```

Proposed replacement:

```html
Plain Monte Carlo then needs 3.1×10<sup>11</sup> samples for 10% relative RMSE, against 8.5×10<sup>6</sup> IQAE oracle calls (ideal noiseless emulation, oracle-assisted calibration, IQAE α&nbsp;=&nbsp;0.05 as committed in <code>results/scaling.json</code>; queries only): that ratio measures how weak plain Monte Carlo is on a rare tail and says nothing about the best classical method. An importance sampler on the model's primitive variables needs about 2,600 samples at <i>n</i>&nbsp;=&nbsp;20 (exact-variance budget), about 3,300× fewer queries than those same IQAE calls, and the exact conditional calculation takes about 2.5&nbsp;ms. From <i>n</i>&nbsp;=&nbsp;2 to 20 the 10% budget of plain Monte Carlo grows about 10<sup>5</sup>-fold, that of IQAE about 300-fold and that of the importance sampler about 60-fold. At <i>n</i>&nbsp;=&nbsp;2, importance sampling at the path level (i.i.d. draws of annual states from an analytic per-peril exponential tilt) needs about 1,969 paths for 10% relative RMSE (exact variance), against 3.2×10<sup>6</sup> for plain Monte Carlo (<code>docs/CLASSICAL_EXTENSION.md</code>).
```

Evidence:

- `results/scaling.json:996`: `"mc_samples": 310982957706.877,`
- `results/scaling.json:997`: `"qae_calls": 8453585.351919632,`
- `results/classical_extension/scaling_is.json:35053`: `"exact_budget": 2577.948433473773,`
- `results/classical_extension/scaling_is.md:29`: `**2,578** (emp 3,053 [2,220, 4,054])`
- `results/classical_extension/scaling_is.md:29`: `pooled/exact=0.0041)) | 2.12 |`
- `results/scaling.json:378`: `"mc_samples": 3161151.0228263107,`
- `results/scaling.json:379`: `"qae_calls": 25696.5223144869,`
- `results/classical_extension/scaling_is.json:197`: `"exact_budget": 43.17794774576053,`
- `docs/SCALING_IS.md:19`: ``**Plain Monte Carlo is a weak baseline for a rare tail. The 37,000× MC/IQAE ratio in `docs/SCALING.md` is a``
- `results/classical_extension/tilt_benchmark.md:496`: `| adb-base | 0.0462 / 0.2186 | 19.69 | 0.0464 / 0.2189 | 19.68 (ORACLE) | 1.3e-04 |`
- `docs/SCALING_IS.md:449`: `1.2 ms at n = 10, 2.5 ms at n = 20`

Derivation: n = 20: plain MC 3.1098e11, committed IQAE 8.4536e6 (alpha = 0.05), BB exact-variance budget 2,577.9 -> 'about 2,600'; 8,453,585 / 2,578 = 3,279 -> 'about 3,300x'. Growth from n = 2 to 20: MC 3.1098e11 / 3.1612e6 = 98,376 (about 1e5); committed IQAE 8,453,585 / 25,696.5 = 329 (about 300); BB 2,577.9 / 43.18 = 59.7 (about 60). n = 2 path-level: exact i.i.d. relative variance of the per-peril tilt 19.686 (tilt_benchmark.json adb-base exact.proposals.peril.relvar) / 0.01 = 1,968.6 -> 'about 1,969' paths (adb-base; the n = 2 scaling model equals adb-base to 5e-14), against 3.1612e6 plain MC = (1-a)/(0.01 a) -> 3.2e6 (1,606x). The 2.6e4 committed IQAE calls are NOT set against the path-level figure (a Stage 1 path-level sampler is never compared with scaling-study IQAE calls). The old '37,000x' is deliberately not restated (36,787 remains in the table column 'Plain MC / IQAE'). 'About 2.5 ms': DP median at n = 20 re-measured on an idle machine (regeneration_check.json; the committed run, made while another benchmark was running, gave 2.12 ms). One basis in the Stage 2 sentences: committed IQAE calls against exact-variance budgets. Final editor (consistency pass): alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'.

Reconciliation of the two earlier proposals: S1 appends 'importance sampling with an analytic per-peril exponential tilt reaches 10% with about 1,969 sampled paths at n = 2 (1,606x fewer than plain MC and fewer than the 2.6e4 plain-IQAE calls)' and says tilts are 'not evaluated at n > 2'. S2 gives the primitive-variable sampler at every n = 2..20 (43 to 2,578 samples) and adds, at n = 2 on adb-base, '0.26% against 1.80% for ideal IW-IQAE' (forbidden, owner rule 3) and a latent-factor 3.1% against 1.7% (forbidden). This paragraph is the scaling study, so Stage 2's n = 2..20 figures carry the paragraph (owner rule 2) and S1's n = 2 path-level figure (1,969 paths, Stage 1 number, owner rule 1) is kept as a separate, labelled sentence; S1's 'not evaluated at n > 2' is dropped because Stage 2 evaluates importance sampling at every n; the forbidden two-country comparisons are dropped.

Earlier proposals covering this sentence: S1 8.3 line 219 (prefix 'Plain'; append n = 2 path-level per-peril-tilt IS with 1,969 paths); S2 #23 second bullet (line 219).

### PB24 · submission/proposal/proposal.html:219-219

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium · **Positive finding kept:** crossover

Current (verbatim):

```html
P(at least two bonds exhausted) <i>rises</i> with <i>n</i> (3.2×10<sup>−5</sup> to 2.7×10<sup>−3</sup>), so its ratio falls to about 12×.
```

Proposed replacement:

```html
P(at least two bonds exhausted) <i>rises</i> with <i>n</i> (3.2×10<sup>−5</sup> to 2.7×10<sup>−3</sup>), so IQAE's lead over plain Monte Carlo falls from about 129× at <i>n</i>&nbsp;=&nbsp;2 to about 12× at <i>n</i>&nbsp;=&nbsp;20 (committed IQAE calls: ideal emulation, α&nbsp;=&nbsp;0.05, queries only; the IQAE numbers for this target assume an oracle that has not been built), while an importance sampler on the primitive variables needs 46–570× fewer queries than those IQAE calls at 10% relative RMSE (exact-variance budgets; <i>n</i>&nbsp;=&nbsp;2, 5, 10 and 20). Ideal IQAE would overtake importance sampling only at higher precision: below a relative RMSE of about 0.0024–0.012% on "all exhausted", 0.012–0.26% on "at least two" and 0.25–3.4% on P(portfolio loss&nbsp;&gt;&nbsp;40<i>n</i>). These crossovers are against the best importance sampler of each target (the primitive-variable sampler for the first two, the two-step latent-factor sampler for the loss target), over <i>n</i>&nbsp;=&nbsp;2 to 20, from IQAE budgets interpolated at 10% RMSE at α&nbsp;=&nbsp;0.05 and α&nbsp;=&nbsp;10<sup>−6</sup> (ideal emulation, queries only; IQAE cost ∝ 1/<i>ε</i> against 1/<i>ε</i><sup>2</sup> for importance sampling; the oracle is built only for "all exhausted").
```

Evidence:

- `results/scaling.json:420`: `"ratio_mc_over_qae": 128.7868202192459,`
- `results/scaling.json:1038`: `"ratio_mc_over_qae": 12.287554298290802,`
- `results/scaling.json:419`: `"qae_calls": 24545.60969394839,`
- `results/scaling.json:1037`: `"qae_calls": 3038.168113223954,`
- `results/classical_extension/scaling_is.json:1497`: `"exact_budget": 43.17794774576184,`
- `results/classical_extension/scaling_is.json:36323`: `"exact_budget": 66.68449814029137,`
- `docs/SCALING_IS.md:58`: `below 0.0024–0.012% on "all exhausted"`
- `docs/SCALING_IS.md:563`: `0.0024–0.012% on "all exhausted";`
- `docs/SCALING_IS.md:564`: `0.012–0.26% on "at least 2";`
- `docs/SCALING_IS.md:565`: `0.25–3.4% on the loss target (3.3–3.4% at n = 2, 0.25–0.66% for n ≥ 5`
- `docs/SCALING_IS.md:561`: `crossover precision ε* = relvar / (0.1 × IQAE budget at 10%) is the precision below which ideal IQAE would need`
- `results/classical_extension/scaling_crossover.json:30`: `"min_percent": 0.0024363806096014185,`
- `results/classical_extension/scaling_crossover.json:36`: `"max_percent": 0.011913931331549962,`
- `results/classical_extension/scaling_crossover.json:137`: `"min_percent": 0.011572372871103907,`
- `results/classical_extension/scaling_crossover.json:143`: `"max_percent": 0.2562340027679061,`
- `results/classical_extension/scaling_crossover.json:244`: `"min_percent": 0.2518955280579784,`
- `results/classical_extension/scaling_crossover.json:250`: `"max_percent": 3.418851099051871,`
- `docs/SCALING_IS.md:285`: `A is built and verified only for P(all n exhausted)`
- `results/classical_extension/scaling_crossover.json:248`: `"sampler": "GL"`
- `results/classical_extension/scaling_crossover.json:34`: `"sampler": "BB"`
- `docs/SCALING_IS.md:912`: `**Designs that are the DP.**`
- `results/scaling.json:111`: `"at_least_2_exhausted": 3.163304630917768e-05,`
- `results/scaling.json:291`: `"at_least_2_exhausted": 0.002671535582399263,`
- `results/scaling.json:625`: `"qae_calls": 10489.228217569093,`
- `results/scaling.json:831`: `"qae_calls": 5061.864493974196,`
- `results/classical_extension/scaling_is.json:13094`: `"exact_budget": 62.97338813976295,`
- `results/classical_extension/scaling_is.json:24714`: `"exact_budget": 67.36359603529685,`

Derivation: Committed basis (results/scaling.json, alpha = 0.05, plain IQAE, term-level oracle for the unbuilt 'at least 2' target): MC / IQAE = 128.79 (n = 2) and 12.29 (n = 20) -> 129x -> 12x. IS = BB exact-variance budget: IQAE / BB = 24,545.6 / 43.18 = 568 (n = 2), 166.6 (n = 5), 75.1 (n = 10), 3,038.2 / 66.68 = 45.6 (n = 20) -> 46-570x (n = 2, 5, 10, 20). Crossover (separate basis, interpolated IQAE budgets at alpha = 0.05 and 1e-6, all ten n of scaling_is.json): eps* = exact relvar / (0.1 x IQAE budget at 10%), best genuine sampler per cell (designs that are the DP and conditional MC excluded), committed in results/classical_extension/scaling_crossover.json (analysis/scaling_crossover.py, 'all_n_both_alpha'): all exhausted 0.002436-0.011914% (BB) -> 0.0024-0.012%; at least 2 0.011572-0.256234% (BB) -> 0.012-0.26%; loss target 0.251896-3.418851% (GL in every cell) -> 0.25-3.4%. At n = 2 'at least 2' is the same event as 'all exhausted'; the two independent committed calibration runs give 128.8x / 568x here against 123.0x / 595x in Table 5 (4.5% emulation noise), so the table and this sentence differ slightly at n = 2 without conflict. The docs (Summary, section 6 item 8) print 0.002-0.012% and 0.01-0.26% (one-figure lower ends). Section 7 item 6 quotes 'roughly 0.4-4%' for the loss target, the committed-calls basis, not used (one basis per sentence); '0.4-0.7% for n >= 5' is also not used (n >= 5: 0.252-0.656%, of which alpha 0.05: 0.364-0.656%). Final editor (consistency pass): alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'.

Reconciliation of the two earlier proposals: S2's two sections give crossovers on different bases: Summary and section 6 item 8 '0.25-3.4%' (interpolated IQAE budgets, both alpha) versus section 7 item 6 'roughly 0.4-4%' (committed IQAE calls, alpha = 0.05, GL). The JSON supports both on their own basis; the interpolated-basis ranges of the Summary/section 6 are used and stated as such, in a sentence separate from the committed-basis ratios (46-570x, 129x to 12x).

Earlier proposals covering this sentence: S2 #23 third bullet (line 219: '46-570x fewer queries than IQAE') and SCALING_IS.md Summary / section 6 item 8 (crossover; not mapped to a proposal.html line by S2); S1 none.

### NEW-C3-02 · submission/proposal/proposal.html:220-220

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium

Current (verbatim):

```html
Extending its weight bound to <i>n</i> countries, and tensor-network exact references for moderate-treewidth dependence, are Phase 2 work.
```

Proposed replacement:

```html
Importance-weighted QAE, the quantum counterpart of importance sampling and the fair quantum comparator for it, was evaluated only at <i>n</i>&nbsp;=&nbsp;2, so the scaling comparison for <i>n</i>&nbsp;=&nbsp;2…20 sets plain IQAE against importance sampling. Extending the weight bound of importance weighting to <i>n</i> countries, and tensor-network exact references for moderate-treewidth dependence, are Phase 2 work.
```

Evidence:

- `docs/SCALING_IS.md:911`: `IW-QAE, the quantum counterpart of importance sampling, was not evaluated for n > 2.`
- `docs/SCALING_IS.md:557`: `The fair quantum comparison is IW-QAE, the quantum counterpart of importance sampling`
- `docs/SCALING.md:93`: `bound W needs a maximum over paths, which we computed by enumeration at n = 2 only.`
- `submission/proposal/proposal.html:220`: `Extending its weight bound to`

Derivation: No number. Stage 2 states twice that the fair quantum comparison to importance sampling is importance-weighted QAE and that it was not evaluated for n > 2 (section 6 item 6; section 8, IQAE bullet); docs/SCALING.md item 4 says the weight bound W was computed by enumeration at n = 2 only. The IQAE of Table 5 is plain IQAE with the term-level oracle (PB13), so the quantum side of the scaling comparison is not the like-for-like counterpart of the importance sampler. After PB28 (same line) the preceding sentence ends with 'than that sampler (Section 2.7)', so 'its weight bound' in the unchanged sentence would attach to the classical sampler; the replacement names importance weighting. The span does not overlap PB25-PB29.

Reconciliation of the two earlier proposals: B4's unchanged entry for this sentence says 'Phase 2 plan items (weight bound for n countries, tensor-network references); no claim about results'. The sentence is the only place in Section 2.8 that tells the reader that importance weighting was not carried to n > 2; after PB27 and PB29 conclude that no advantage is shown against importance sampling it has to say so (disputed in disputed_unchanged).

Earlier proposals covering this sentence: completeness lens.

### PB25 · submission/proposal/proposal.html:220-220

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium

Current (verbatim):

```html
For one regional factor, an exact classical conditional calculation is also polynomial.
```

Proposed replacement:

```html
For one regional factor, an exact classical conditional calculation is also polynomial: given the information the quantum oracle loads (the latent law and each country's conditional law), it computes every target exactly in about 2.5&nbsp;ms at <i>n</i>&nbsp;=&nbsp;20, so no sampling, classical or quantum, is needed here.
```

Evidence:

- `docs/SCALING_IS.md:16`: `answers every target in about 3 ms or less (0.28 ms at n = 2, 2.5 ms at n = 20; n = 2 to`
- `docs/SCALING_IS.md:521`: `1. **Structure-aware against structure-aware.**`
- `results/classical_extension/scaling_is.md:29`: `pooled/exact=0.0041)) | 2.12 |`
- `docs/SCALING_IS.md:449`: `1.2 ms at n = 10, 2.5 ms at n = 20`

Derivation: DP median 2.12 ms at n = 20 for all six targets in the committed run (scaling_is.md 'DP ms'; made while another benchmark was running); 2.5 ms re-measured on an idle machine (regeneration_check.json) -> 'about 2.5 ms'. The oracle loads P(K), P(S) and each country's conditional quake law and the rain law (SCALING_IS.md section 6 item 1), the input of the DP.

Earlier proposals covering this sentence: S2 #24 first bullet ('about 2 ms at n = 20') and #7/#8 for SCALING.md (same-information point).

### PB26 · submission/proposal/proposal.html:220-220

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** low

Current (verbatim):

```html
With many factors, heterogeneous pairwise links or data-driven copulas, exact classical calculation becomes exponential in the number of coupled factors and sampling is the remaining option.
```

Proposed replacement:

```html
With many factors, heterogeneous pairwise links or data-driven copulas, exact classical calculation can become exponential in the number of coupled factors, and sampling is then needed.
```

Evidence:

- `docs/SCALING_IS.md:576`: `Exact DP can become expensive when factors couple many countries.`
- `docs/SCALING_IS.md:903`: `* **Scope.** One scenario (adb-base), with synthetic portfolios cloned from two countries and one regional`

Derivation: No number. Stage 2 states only that the DP can become expensive with many coupled factors, and nothing was run for the multi-factor case ('Not done').

Earlier proposals covering this sentence: S2 #24 second bullet.

### PB27 · submission/proposal/proposal.html:220-220

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium · **Positive finding kept:** crossover

Current (verbatim):

```html
That is where QAE's 1/√<i>a</i> versus Monte Carlo's 1/<i>a</i> matters, because joint-tail amplitudes shrink with portfolio size.
```

Proposed replacement:

```html
The classical baseline there is importance sampling, not plain Monte Carlo: in this model it removes most of the 1/<i>a</i> cost, whereas conditional Monte Carlo alone does not (about 1.8×10<sup>10</sup> latent draws at <i>n</i>&nbsp;=&nbsp;20, against 3.1×10<sup>11</sup> plain Monte Carlo samples; exact-variance budgets for 10% relative RMSE, in queries). QAE's 1/√<i>a</i> versus 1/<i>a</i> scaling therefore matters only if QAE also beats importance sampling there, which remains to be shown; in this single-factor model it does not on the rare joint tail at 10% relative RMSE (ideal emulation, IQAE α&nbsp;=&nbsp;0.05), and ideal IQAE overtakes only at much higher precision (above).
```

Evidence:

- `results/classical_extension/scaling_is.md:29`: `**1.8e10** (unresolved (U=1.00, Tmax=0.49, pooled/exact=0.0041))`
- `results/classical_extension/scaling_is.json:35626`: `"exact_budget": 17507079281.862404,`
- `results/scaling.json:996`: `"mc_samples": 310982957706.877,`
- `docs/SCALING_IS.md:503`: `* **Failure 2: conditional MC on "all exhausted".**`
- `docs/SCALING_IS.md:32`: `**Every importance sampler needs fewer queries than IQAE at every n, on this target and on P(at least 2`

Derivation: CMC (d) exact-variance budget at n = 20: 1.7507e10 latent draws (1.8e10 in the md; the replications are unresolved, so only the exact budget is valid); plain MC 3.1098e11 samples (results/scaling.json). 'Removes most of the 1/a cost': importance-sampling budget grows 60-fold from n = 2 to 20 against 98,000-fold for plain MC (PB23). The 10% statement is the committed-basis finding of PB23/PB24; the crossover is PB24. Final editor (consistency pass): alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'.

Earlier proposals covering this sentence: S2 #24 third bullet (and SCALING.md #9 'Where a quantum route might matter').

### PB28 · submission/proposal/proposal.html:220-220

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium · **Positive finding kept:** tilted-oracle

Current (verbatim):

```html
Importance weighting adds a further 2.6–4× on the rare tail at <i>n</i>&nbsp;=&nbsp;2.
```

Proposed replacement:

```html
Importance weighting improves plain QAE by 2.6–4× per query on the rare tail at <i>n</i>&nbsp;=&nbsp;2 (Table 2), a gain over plain QAE and not over a classical sampler. At <i>n</i>&nbsp;=&nbsp;2, in ideal emulation at IQAE α&nbsp;=&nbsp;10<sup>−6</sup> (20,000 runs per cell) and an equal mean query budget (ranges over the five scenarios of Table 3), IW-IQAE with the brief's proposal is 2.3–3.6× less accurate than the strongest path-level classical sampler we evaluated (importance sampling with an analytic per-peril exponential tilt and one scrambled Sobol sequence), whereas a single-parameter or a per-peril tilt loaded into the weighted oracle (emulated; not built or costed) would make it 1.1–2.7× or 3.8–7.7× more accurate than that sampler (Section 2.7; the ratios keep the lexicographic Sobol state order of the main runs, and a rain-major order would lower that sampler's RMSE by 4–18%).
```

Evidence:

- `results/v2_results.json:77`: `"gain": 2.644170550595541`
- `results/v2_results.json:83`: `"gain": 3.9850004361222955`
- `docs/CLASSICAL_EXTENSION.md:20`: `2.3–3.6× less accurate`
- `docs/CLASSICAL_EXTENSION.md:20`: `1.1–2.7× more accurate`
- `docs/CLASSICAL_EXTENSION.md:20`: `3.8–7.7× more accurate`
- `docs/CLASSICAL_EXTENSION.md:5`: `Comparisons are at an equal **mean query budget**`
- `docs/CLASSICAL_EXTENSION.md:273`: `the only weighted oracle built and costed is for the loss² proposal`
- `docs/CLASSICAL_EXTENSION.md:9`: `to 0.46-0.72%`
- `docs/CLASSICAL_EXTENSION.md:49`: `IW-IQAE: 20,000 runs per cell`
- `docs/CLASSICAL_EXTENSION.md:260`: `would be 3.1–6.8× instead of 3.8–7.7×`
- `docs/CLASSICAL_EXTENSION.md:9`: `would lower this RMSE by a further 4%-18% depending on scenario`

Derivation: 2.6-4x = Table 2's gains for the brief's (2.64) and the loss^2 (3.99) proposals on the rare tail (results/v2_results.json 'gain'), over plain QAE. The other ranges are the Stage 1 alpha = 1e-6 ranges of PB08 (inverse of 0.28-0.44 = 2.3-3.6x; 1.13-2.67 = 1.1-2.7x; 3.81-7.74 = 3.8-7.7x), n = 2 two-country annual model, equal mean budgets M. Numbers lens: gains recomputed (v2_results.json both_exhausted_prob encodings: 2.6442, 3.9850); ratios recomputed as in PB08 (5 scenarios, alpha 1e-6, 20,000 runs); 'n = 2' = two-country annual model, the ranges are over the five scenarios. Final editor (consistency pass): alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'.

Reconciliation of the two earlier proposals: S2 keeps '2.6-4x over plain QAE' but adds 'not enough to close the gap to the term-level importance sampler (about 7x)': a level-B sampler against the v2 IW-IQAE figure, excluded by owner rule 3. Replaced by the Stage 1 path-level comparison (strongest path-level sampler) with the tilted-oracle emulation as the positive finding; S1's 'gain over plain QAE, not over a classical sampler' phrase is kept.

Earlier proposals covering this sentence: S2 #24 fourth bullet ('...not enough to close the gap to the term-level importance sampler (about 7x)'); S1 8.1/8.3 on the 'gain over plain QAE, not over a classical sampler' wording (README gains bullet).

### PB29 · submission/proposal/proposal.html:220-220

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium

Current (verbatim):

```html
so the advantage remains a fault-tolerant proposition.
```

Proposed replacement:

```html
so any advantage would need fault-tolerant hardware; in this single-factor model none is shown in query count against importance sampling on the rare joint tail at 10% relative RMSE (ideal emulation, IQAE α&nbsp;=&nbsp;0.05).
```

Evidence:

- `docs/SCALING_IS.md:32`: `**Every importance sampler needs fewer queries than IQAE at every n, on this target and on P(at least 2`
- `docs/SCALING_IS.md:595`: ``the committed IQAE calls (`results/scaling.json`: team rule, α = 0.05) with this study's exact-variance``
- `docs/SCALING_IS.md:921`: `**Precision.** All comparisons are at 10% relative RMSE (Section 6, item 8).`

Derivation: No number. Stage 2: importance samplers need fewer queries than IQAE at every n at 10% relative RMSE on the headline target and on 'at least 2' (committed-calls basis alpha = 0.05 for the headline target); the crossover to higher precision is stated in PB24. Final editor (consistency pass): alpha typeset as plain 'α' (the convention of the proposal lines that stay, 230 and 315); was '<i>α</i>'.

Earlier proposals covering this sentence: S2 #24 fifth bullet (line 220).

### PB30 · submission/proposal/proposal.html:230-230

**Scope:** other · **Basis:** none · **Consequence:** low

Current (verbatim):

```html
With the textbook IQAE confidence α&nbsp;=&nbsp;0.05, two public cases failed.
```

Proposed replacement:

```html
With the textbook IQAE setting α&nbsp;=&nbsp;0.05 (confidence level 1&nbsp;−&nbsp;α), two public cases failed.
```

Evidence:

- `jointloss/iqae.py:39`: `with confidence 1-alpha`
- `docs/CLASSICAL_EXTENSION.md:580`: `the loose usage this note's convention avoids`

Derivation: No number. jointloss/iqae.py documents the interval as having confidence 1 - alpha; alpha itself is the error level, not the confidence.

Earlier proposals covering this sentence: S1 8.4 (notes the loose 'IQAE confidence α = 0.05' usage in proposal.html:230 without proposing a change); S2 none.

### PB31 · submission/proposal/proposal.html:251-251

**Scope:** other · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```html
(rare-tail target). It uses the grid-snapped proposal loader
```

Proposed replacement:

```html
(rare-tail target; loss<sup>2</sup> proposal, the only weighted oracle built and costed: no oracle has been built for the brief's proposal of Tables 3 and 4 or for the exponential tilts). It uses the grid-snapped loss<sup>2</sup> proposal loader
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:273`: `the only weighted oracle built and costed is for the loss² proposal`
- `results/resources.json:41`: `"encoded_amplitude_from_circuit": 0.0005023400027783229,`
- `results/resources.json:43`: `"W": 0.0629713861811204`
- `results/v2_results.json:81`: `"a_enc": 0.0005023400027783225,`
- `results/v2_results.json:82`: `"W": 0.0629713861811204,`

Derivation: No number. The verified circuit encodes a' = 5.0234e-4 with W = 0.0630 (results/resources.json), equal to the loss^2 proposal's a_enc and W for both-exhausted in results/v2_results.json (the brief's proposal has a_enc 2.2117e-4, W = 0.1430).

Earlier proposals covering this sentence: none (neither list covers line 251; Stage 1 Summary 6 / limitation 1 state the fact in other places).

### PC01 · submission/proposal/proposal.html:261-261

**Scope:** other · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```html
Logical resources per oracle, transpiled with Qiskit 2.6.2 (optimisation level 1) to {CX, RZ, SX, X}, all-to-all connectivity unless stated.
```

Proposed replacement:

```html
Logical resources per oracle, transpiled with Qiskit 2.6.2 (optimisation level 1) to {CX, RZ, SX, X}, all-to-all connectivity unless stated. The importance-weighted rows are the oracle for the loss<sup>2</sup> proposal (6-bit log-weight register), the only weighted oracle built and costed; the oracles for the brief's proposal and for the exponential-tilt proposals (7–8-bit registers) are not built.
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:5`: `the only weighted oracle that has been built and costed`
- `docs/CLASSICAL_EXTENSION.md:41`: `the only proposal whose importance-weighted oracle has been built and costed`
- `results/classical_extension/tilt_benchmark.md:36`: `12.99 | 12.95 | 7 | 35.48 | 32.69 | 8 | 4.26 | 3.99 | 6`
- `results/classical_extension/tilt_benchmark.md:38`: `10.94 | 9.26 | 7 | 30.78 | 30.70 | 7 | 4.17 | 4.33 | 6`
- `results/resources.json:43`: `"W": 0.0629713861811204`
- `submission/proposal/proposal.html:136`: `6-bit log-weight register`
- `docs/V2_NOTES.md:91`: `| A, importance-weighted | 52 | 24,545`

Derivation: Which proposal the costed oracle belongs to: Table 8 names it (loss^2); the verified encoded amplitude W = 0.0630 gives sqrt(1/W) = 3.985, equal to the loss^2 delta = 0.25 gain 3.99 (6 bits) in the gain table, not to the brief's 2.64. Register widths (6 bits loss^2, 7 bits single tilt, 7-8 bits per-peril tilt) are read from the bits columns of that table. No accuracy or run-time number appears in the proposed text, so no ideal-emulation/alpha statement is needed.

Earlier proposals covering this sentence: none (neither list covers the Table 7 caption; S1 8.4 only notes Table 8 and Section 3.4).

### PC02 · submission/proposal/proposal.html:276-276

**Scope:** other · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```html
End-to-end resources to estimate Pr(both exhausted) to about 2% relative RMSE (from the emulated IQAE runs, 100 shots per round).
```

Proposed replacement:

```html
End-to-end resources to estimate Pr(both exhausted) on <span class="mono">adb-base</span> to about 2% relative RMSE. The RMSE and oracle-call figures are 200-run values from ideal (noiseless) emulation at IQAE α&nbsp;=&nbsp;0.05 with 100 shots per round (the repository default, not tuned); calls are oracle queries, not gates or run time, and the IW-IQAE column uses the loss<sup>2</sup> proposal. Over 20,000 runs and about 59,000 mean calls the loss<sup>2</sup> IW-IQAE RMSE is 2.5% at α&nbsp;=&nbsp;0.05 (a heavy tail of rare large errors) and 1.4% at α&nbsp;=&nbsp;10<sup>−6</sup> (<code>docs/CLASSICAL_EXTENSION.md</code>).
```

Evidence:

- `results/v2_results.json:4`: `"reps_quantum": 200`
- `results/classical_extension/tilt_benchmark.md:44`: `200 quantum replications, alpha = 0.05`
- `docs/V2_NOTES.md:21`: `empirical coverage at α = 0.05`
- `results/resources.json:2`: `"scenario": "adb-base"`
- `results/resources.json:88`: `"shots_per_round": 100`
- `results/resources.json:82`: `"rel_rmse": 0.020008609175985088`
- `results/resources.json:102`: `"rel_rmse": 0.013966052937363192`
- `results/classical_extension/tilt_benchmark.md:64`: `58,981 (1.01x M) | 0.0246`
- `results/classical_extension/tilt_benchmark.md:65`: `58,633 (1.00x M) | 0.0137`
- `docs/CLASSICAL_EXTENSION.md:21`: `The IQAE settings are untuned`
- `docs/CLASSICAL_EXTENSION.md:276`: ``100 shots per round and `min_ratio` 2 as in the repo, not tuned``
- `results/classical_extension/tilt_benchmark.md:8`: `IW-IQAE 20000 runs per cell`

Derivation: 2.0% and 1.4% are the 10%-target rows of the published 200-run quantum_base sweep (alpha = 0.05) in results/resources.json. Long-run values: loss^2 IW-IQAE, adb-base, 20,000 runs per cell, mean calls 58,981 (alpha = 0.05) and 58,633 (alpha = 1e-6) = 1.01x and 1.00x of M = 58,439: RMSE 0.0246 -> 2.5% and 0.0137 -> 1.4%. These are at ~59k calls, not at the 63,417 calls of the table, hence "about 59,000 mean calls". Plain IQAE was not re-run in the extension, so no long-run value is given for the plain column. Reviewed: 'Over 20,000 runs' is supported by tilt_benchmark.md line 8 (IW-IQAE 20000 runs per cell); recomputed from tilt_benchmark.json (adb-base, loss^2): 20,000 runs, mean calls 58,980.9 and 58,632.7, RMSE 0.02460 and 0.01373 -> 2.5% and 1.4%.

Earlier proposals covering this sentence: S1 8.4 (other places: Table 8 and Section 3.4, qualifier only, no wording); S2: none.

### PC03 · submission/proposal/proposal.html:290-290

**Scope:** other · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```html
That brings IW-IQAE to 4.1&nbsp;×&nbsp;10<sup>9</sup> T at 1.4% error, against 4.2&nbsp;×&nbsp;10<sup>9</sup> T at 2.0% for plain QAE. The result is per-gate parity with higher accuracy, 3.2× fewer queries and a 4× shorter maximal coherent sequence.
```

Proposed replacement:

```html
That brings IW-IQAE with the loss<sup>2</sup> proposal to 4.1&nbsp;×&nbsp;10<sup>9</sup> T at 1.4% error, against 4.2&nbsp;×&nbsp;10<sup>9</sup> T at 2.0% for plain QAE. The error and query figures are 200-run values from ideal (noiseless) emulation at IQAE α&nbsp;=&nbsp;0.05, counted in oracle queries, and the comparison is between the two quantum methods, not against a classical sampler. The result is per-gate parity with a lower 200-run RMSE, 3.2× fewer queries and a 4× shorter maximal coherent sequence.
```

Evidence:

- `docs/V2_NOTES.md:108`: `4.1e9 T at 1.4% error versus 4.2e9 T at 2.0%`
- `docs/V2_NOTES.md:109`: `3.2× fewer queries`
- `results/resources.json:76`: `"t_count_total": 4085228014.5`
- `results/resources.json:77`: `"plain_t_count_total": 4215869270.0`
- `results/resources.json:82`: `"rel_rmse": 0.020008609175985088`
- `results/resources.json:102`: `"rel_rmse": 0.013966052937363192`
- `results/resources.json:83`: `"oracle_calls": 204059.5`
- `results/resources.json:103`: `"oracle_calls": 63417.0`
- `results/resources.json:84`: `"max_grover_power": 1331`
- `results/resources.json:104`: `"max_grover_power": 334`
- `results/classical_extension/tilt_benchmark.md:44`: `200 quantum replications, alpha = 0.05`

Derivation: 3.2x = 204,059.5/63,417 = 3.22; 4x = 1,331/334 = 3.99. 4.1e9 and 4.2e9 T are the projected totals (4,085,228,014 and 4,215,869,270). The wording keeps the original claims but states what they are: 200-run emulation values at alpha = 0.05 (optimistic against the 20,000-run RMSE, docs/CLASSICAL_EXTENSION.md 5.3), a quantum-versus-quantum comparison, and "lower 200-run RMSE" instead of "higher accuracy".

Earlier proposals covering this sentence: S1 8.4 (Table 8 / Section 3.4 / V2_NOTES 99-110, qualifier only, no wording); S2: none.

### PC04 · submission/proposal/proposal.html:293-293

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium · **Positive finding kept:** tilted-oracle

Current (verbatim):

```html
The advantage reported here is a fault-tolerant proposition, consistent with resource studies for derivative pricing [Chakrabarti et al. 2021].
```

Proposed replacement:

```html
Any quantum advantage is therefore a fault-tolerant proposition, consistent with resource studies for derivative pricing [Chakrabarti et al. 2021]. Against the strongest path-level classical sampler we evaluated (importance sampling with an analytic per-peril exponential tilt and one scrambled Sobol sequence), the weighted oracle built so far shows no advantage on the rare joint tail: in ideal (noiseless) emulation, counted in oracle queries only, at an equal mean budget of 56k–223k queries and IQAE α&nbsp;=&nbsp;10<sup>−6</sup>, IW-IQAE with the loss<sup>2</sup> proposal (the one weighted oracle built) is 1.3–2.3× less accurate than that sampler (ratio of relative RMSEs, range over the five scenarios). In the same setting (ideal noiseless emulation, oracle queries only, equal mean budget of 56k–223k queries, IQAE α&nbsp;=&nbsp;10<sup>−6</sup>), a weighted oracle with the single-parameter tilt or the per-peril tilt (emulated; not built or costed) would be 1.1–2.7× or 3.8–7.7× more accurate than that sampler (ratio of relative RMSEs, ranges over the five scenarios). These ratios keep the main benchmark's lexicographic Sobol state order; a rain-major order, one of four tried, would lower that sampler's RMSE by 4–18% and move every ratio by up to 22% in its favour (3.8–7.7× becomes 3.1–6.8×). Details: <code>docs/CLASSICAL_EXTENSION.md</code> (state order: section 5.10).
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:20`: `14.9 (oracle) | 56,376`
- `results/classical_extension/tilt_benchmark.md:17`: `26.3 (oracle) | 222,714`
- `results/classical_extension/tilt_benchmark.md:173`: `alpha = 1e-06:`
- `results/classical_extension/tilt_benchmark.md:184`: `3.49x | 0.43x | 9.10x* | 0.43x`
- `results/classical_extension/tilt_benchmark.md:192`: `1.84x | 0.79x | 3.85x* | 0.79x`
- `docs/CLASSICAL_EXTENSION.md:20`: `1.3–2.3× less accurate`
- `results/classical_extension/tilt_benchmark.md:186`: `4.46x* | 1.13x | 7.72x | 1.13x`
- `results/classical_extension/tilt_benchmark.md:194`: `5.03x* | 2.67x | 15.74x | 2.67x`
- `docs/CLASSICAL_EXTENSION.md:20`: `1.1–2.7× more accurate`
- `results/classical_extension/tilt_benchmark.md:191`: `8.85x | 3.81x* | 18.48x | 3.81x`
- `results/classical_extension/tilt_benchmark.md:183`: `63.49x | 7.74x* | 165.67x | 7.74x`
- `docs/CLASSICAL_EXTENSION.md:20`: `3.8–7.7× more accurate`
- `results/classical_extension/tilt_benchmark.md:5`: `the only weighted oracle that has been built and costed`
- `docs/CLASSICAL_EXTENSION.md:41`: `the only proposal whose importance-weighted oracle has been built and costed`
- `results/classical_extension/tilt_benchmark.md:146`: `IW-IQAE cells have mean calls within 2.2% of M`
- `results/classical_extension/tilt_benchmark.md:146`: `adb-rain-cover: peril tilt IS (scrambled Sobol)`
- `results/classical_extension/tilt_benchmark.md:5`: `one scrambled sequence of exactly M points`
- `docs/CLASSICAL_EXTENSION.md:9`: `strongest practical classical sampler we evaluated`
- `docs/CLASSICAL_EXTENSION.md:9`: `would lower this RMSE by a further 4%-18% depending on scenario`
- `docs/CLASSICAL_EXTENSION.md:9`: `one of four tried`
- `docs/CLASSICAL_EXTENSION.md:11`: `range over the five scenarios`
- `docs/CLASSICAL_EXTENSION.md:246`: `analytic per-peril tilt`
- `docs/CLASSICAL_EXTENSION.md:260`: `would be 3.1–6.8× instead of 3.8–7.7×`
- `docs/CLASSICAL_EXTENSION.md:260`: `up to 22% too large`
- `docs/CLASSICAL_EXTENSION.md:273`: `not built or costed`

Derivation: Ratios are the 'strongest classical / IW-IQAE' column of the alpha = 1e-06 table, range over the five scenarios; recomputed from tilt_benchmark.json derived.ratios (strongest_classical_at_M): loss^2 0.4256-0.7933 -> IW-IQAE 1/0.7933 = 1.26 to 1/0.4256 = 2.35 times less accurate (1.3-2.3x); single tilt 1.1262-2.6651 (1.1-2.7x); per-peril tilt 3.8093-7.7445 (3.8-7.7x). Budget M = 56,376 (adb-rain-cover) to 222,714 (adb-independent). The comparator is the strongest path-level (level A) sampler, per-peril tilt with one scrambled Sobol sequence, in all five scenarios (tilt_benchmark.md section 3). Sobol state-order caveat (docs 5.10; tilt_benchmark.json sobol_state_order, per-peril tilt): rain-major / lexicographic RMSE factors 0.818-0.961 (3.9-18.2% lower); every ratio moves by up to 1/0.818 = 22% in the sampler's favour; per-peril range 3.12-6.85 (3.1-6.8x). The main-run ratios keep the lexicographic order, so the caveat travels with the ratios in the sentence. At alpha = 0.05 the same ratios are 0.15-0.58x (single tilt) and 0.37-0.88x (per-peril tilt) on the RMSE, inflated by rare gross errors (docs 5.3); not quoted here. Edits after review: (rules) the 'no advantage' statement names its comparator, because the built loss^2 oracle IS ahead of same-proposal i.i.d. importance sampling (5.96-11.12x at alpha = 1e-6), so an unscoped 'shows none' would be false; 'path-level' added to the comparator (Stage 2's primitive-variable and exact-conditional samplers are not what is compared); the tilted-oracle sentence restates ideal emulation, query count, budgets and alpha so that it survives being quoted alone. (numbers) ranges labelled as ratios of relative RMSEs over the five scenarios; state-order caveat added.

Reconciliation of the two earlier proposals: S1: "Any advantage reported here (ideal emulation, per oracle query; not shown against the best classical sampler we evaluated) is a fault-tolerant proposition". S2 #25: "none is shown in query count against the strongest classical importance sampler we tested (Section 2.8)" plus "on exceedance, the per-query lead at equal budget narrows to about 1.8x". S2's sampler is the term-level (level B/C) sampler and its 1.8x compares GL (level C) with the v2 IW-IQAE figure 1.71%, which the owner's third rule forbids; rule 1 (two-country, path-level -> Stage 1) decided: Stage 1 comparison with numbers, tilted-oracle emulation kept visible, 1.8x dropped.

Earlier proposals covering this sentence: S1 8.3 table row for line 293; S2 #25.

### PC05 · submission/proposal/proposal.html:299-299

**Scope:** provenance · **Basis:** stage1+stage2-separate · **Consequence:** low

Current (verbatim):

```html
All Phase 1 results ran on a single CPU core: the classical baselines and IQAE emulation take a few minutes (<code>run_benchmarks_v2.py</code>), and circuit construction, verification and costing take about one minute (<code>resources/build_circuits.py</code>). Environment: Python 3.13, NumPy, SciPy, Qiskit 2.6.2, fixed seed 2026.
```

Proposed replacement:

```html
Except for the classical-extension benchmarks below, all Phase 1 results ran on a single CPU core: the classical baselines and IQAE emulation take a few minutes (<code>run_benchmarks_v2.py</code>), and circuit construction, verification and costing take about one minute (<code>resources/build_circuits.py</code>). Environment: Python 3.13, NumPy, SciPy, Qiskit 2.6.2, fixed seed 2026. The classical-extension benchmarks (<code>docs/CLASSICAL_EXTENSION.md</code>, <code>docs/SCALING_IS.md</code>) ran separately in parallel worker processes, <code>analysis/benchmark_tilt.py</code> in about 34 minutes on 14 workers and <code>analysis/benchmark_scaling_is.py</code> in about 1.5 minutes on 8 workers, with Python 3.11.9, NumPy 2.4.6 and their own seeds (20261125 for tuning and 20261128 for evaluation in the first, root seed 20261125 in the second), which are recorded with the results in <code>results/classical_extension/</code>.
```

Evidence:

- `results/classical_extension/tilt_benchmark.json:12`: `"python": "3.11.9"`
- `results/classical_extension/tilt_benchmark.json:13`: `"numpy": "2.4.6"`
- `results/classical_extension/tilt_benchmark.json:17`: `"workers": 14`
- `results/classical_extension/tilt_benchmark.json:121`: `"elapsed_seconds_wall": 1754`
- `results/classical_extension/tilt_benchmark.json:101`: `"tuning_entropy": 20261125`
- `results/classical_extension/tilt_benchmark.json:102`: `"evaluation_entropy": 20261128`
- `docs/CLASSICAL_EXTENSION.md:587`: `33.9 min on 14 workers (idle machine)`
- `results/classical_extension/scaling_is.json:6`: `"python": "3.11.9"`
- `results/classical_extension/scaling_is.json:7`: `"numpy": "2.4.6"`
- `results/classical_extension/scaling_is.json:8`: `"root_seed": 20261125`
- `results/classical_extension/scaling_is.json:182`: `"workers": 8`
- `results/classical_extension/scaling_is.json:184`: `"seconds": 96.7`
- `docs/SCALING_IS.md:4`: `(91 s with 8 processes on an idle machine)`
- `submission/proposal/proposal.html:299`: `Python 3.13, NumPy, SciPy, Qiskit 2.6.2, fixed seed 2026`
- `results/classical_extension/regeneration_check.json:531`: `"runtime_seconds": 2036.1`
- `results/classical_extension/regeneration_check.json:46`: `"runtime_seconds": 90.9`

Derivation: 2,036 s = 33.9 min -> "about 34 minutes" and 90.9 s -> "about 1.5 minutes" (idle machine, regeneration_check.json). Stage 1 seeds: tuning 20261125, evaluation 20261128; Stage 2: root seed 20261125 with domain keys. Environment of both extension runs: Python 3.11.9, NumPy 2.4.6 (SciPy 1.17.1 recorded only for the Stage 1 run), Windows, 32 logical cores (not stated in the sentence). S1 inserted only the benchmark_tilt run; the scaling-comparator run (about 1.5 minutes on 8 workers, same Python and NumPy, root seed 20261125) is added so that both extension runs are covered, and the two original statements are scoped with "Except for the classical-extension benchmarks below". Reviewed (numbers): tilt_benchmark.json seeds tuning_entropy 20261125 and evaluation_entropy 20261128; scaling_is.json meta has root_seed 20261125 only (no 20261128), so the seeds are now given per benchmark; Python 3.11.9 and NumPy 2.4.6 in both JSONs, 14 workers (tilt) and 8 workers (scaling_is) recomputed from the files. The timing phrases are the idle-machine re-measurements (regeneration_check.json).

Earlier proposals covering this sentence: S1 8.3 table row for line 299 (Stage 1 run only); S2: none.

### PC06 · submission/proposal/proposal.html:316-316

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** low · **Positive finding kept:** crossover

Current (verbatim):

```html
crossover map against the best classical method.
```

Proposed replacement:

```html
crossover map against the best classical sampler (importance sampling, with the exact conditional DP as reference): the relative RMSE below which ideal IQAE needs fewer queries. First single-factor result, from ideal (noiseless) emulation with oracle-assisted calibration, counted in oracle queries only, for IQAE α&nbsp;=&nbsp;0.05 and 10<sup>−6</sup>, <i>n</i>&nbsp;=&nbsp;2…20 and the one target with a term-level oracle, P(all <i>n</i> exhausted): importance sampling on the model's primitive variables needs fewer queries than IQAE at 10% relative RMSE, and IQAE would need fewer only below about 0.0024–0.012% relative RMSE, extrapolated from the interpolated 10% budgets (<code>docs/SCALING_IS.md</code>).
```

Evidence:

- `results/classical_extension/scaling_crossover.json:30`: `"min_percent": 0.0024363806096014185`
- `results/classical_extension/scaling_crossover.json:36`: `"max_percent": 0.011913931331549962`
- `results/classical_extension/scaling_crossover.json:6`: `eps* = 0.1 * N_IS(10%) / B_IQAE(10%)`
- `results/classical_extension/scaling_crossover.json:7`: `interpolated (ii) at 10% relative RMSE, ideal emulation, oracle-assisted calibration, query counts`
- `results/classical_extension/scaling_is.md:20`: `3.6e4 [3.3e4, 3.8e4] | **43**`
- `results/classical_extension/scaling_is.md:29`: `1.1e7 [1e7, 1.1e7] | **2,578**`
- `docs/SCALING_IS.md:32`: `Every importance sampler needs fewer queries than IQAE at every n`
- `docs/SCALING_IS.md:563`: `0.0024–0.012% on "all exhausted";`
- `results/classical_extension/scaling_is.md:7`: `The oracle A exists only for P(all n exhausted)`
- `results/classical_extension/scaling_is.md:7`: `ideal emulation, oracle-assisted calibration`
- `results/classical_extension/scaling_crossover.json:9`: `"0.05"`
- `results/classical_extension/scaling_crossover.json:10`: `"1e-06"`
- `results/classical_extension/scaling_is.md:108`: `1,533 [1,327, 1,852] | 1,611 [1,512, 1,720] | **6,308**`

Derivation: Crossover precision eps* = relvar/(0.1 x IQAE budget at 10%) = 0.1 x (sampler exact budget)/(IQAE interpolated budget), with IQAE cost proportional to 1/eps and sampling cost to 1/eps^2 (docs/SCALING_IS.md section 6 item 8; committed table results/classical_extension/scaling_crossover.json, analysis/scaling_crossover.py). P(all n exhausted), all 20 cells (n = 2..20, both alpha, interpolated budgets (ii), best sampler that is not the DP in disguise): minimum 0.00244% (n = 20, alpha = 1e-6, 0.1 x 2,578/1.06e7), maximum 0.01191% (n = 2, alpha = 1e-6, 0.1 x 43.2/36,242), so "about 0.002-0.012%". The Summary and section 6 item 8 of docs/SCALING_IS.md agree on this range. The loss-target parenthetical "0.4-0.7% for n >= 5" in section 6 item 8 and the "0.4-4%" in section 7 item 6 are not what the committed table gives (n >= 5: 0.25-0.66%; all n: 0.25-3.4%), so the loss target is not quoted. Basis stated once: interpolated IQAE budgets, both alpha; no ratio of budgets is quoted, so no basis is mixed. Reviewed (numbers): recomputed from scaling_crossover.json: for P(all n exhausted) the best genuine sampler is BB (the primitive-variable sampler; GL and GLP are excluded as 'design contains the DP' and CMC as 'conditional MC, design is the DP') in all 20 cells, eps* 0.002436% (n = 20, alpha = 1e-6) to 0.011914% (n = 2, alpha = 1e-6). The range belongs to this target only (at least 2: 0.0116-0.256%; loss target 0.252-3.42%, where BB needs more queries than IQAE for n = 2-6, e.g. 6,308 against 1,533 / 1,611 at n = 2), so the target and the sampler are named in the sentence. Final editor (consistency pass): crossover for 'all exhausted' written 0.0024-0.012% (was 0.002-0.012%): same two-significant-figure rounding as PB24 and scaling_crossover.json (0.0024364-0.0119139%).

Reconciliation of the two earlier proposals: S1 defines the yardstick as "importance sampling with an exponential tilt, i.i.d. and scrambled-Sobol, and the exact conditional solver" (two-country, path-level samplers). The sentence is about the n-country scaling study, so rule 2 applies: Stage 2 comparators and Stage 2 crossover precisions; the path-level tilt samplers are not mixed into it.

Earlier proposals covering this sentence: S1 8.3 (Phase 2 plan, line 316: define the yardstick as exponential-tilt IS and the exact conditional solver); S2 optional consistency edits (line 330 only; no entry for line 316).

### PC07 · submission/proposal/proposal.html:330-330

**Scope:** scaling-study · **Basis:** stage1+stage2-separate · **Consequence:** low

Current (verbatim):

```html
against six classical baselines including stratified IS and tensor networks.
```

Proposed replacement:

```html
against the six Phase 1 classical baselines (including stratified IS), the exponential-tilt importance samplers with scrambled Sobol points (two-country model; <code>docs/CLASSICAL_EXTENSION.md</code>), importance sampling on the model's primitive variables and the exact conditional DP (single-factor scaling study, <i>n</i>&nbsp;=&nbsp;2…20; <code>docs/SCALING_IS.md</code>), and tensor networks.
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:277`: `plus the four proposals with i.i.d. and scrambled-Sobol sampling here`
- `docs/SCALING_IS.md:298`: `| BB (b) | practical | black-box at the primitive level`
- `submission/proposal/proposal.html:108`: `plus two <i>stronger</i> classical baselines we added`
- `docs/SCALING_IS.md:16`: `exact conditional DP answers every target in about 3 ms or less`
- `docs/CLASSICAL_EXTENSION.md:278`: `two countries, three years`

Derivation: 'Six' = the brief's four sampling baselines plus the two v2 additions (proposal line 108). The Stage 1 tilt/Sobol samplers exist only for the two-country annual model; the Stage 2 samplers (BB, GL, GLP, CMC) and the exact DP cover the single-factor model for n = 2..20 (docs/SCALING_IS.md Summary). Each group is labelled with its scope (rules lens) so that the n-country deliverable does not promise path-level samplers beyond n = 2. No number is quoted except the n range of the scaling study.

Earlier proposals covering this sentence: S1 8.3 roadmap (line 330: keep "tensor networks" as it is); S2 optional consistency edit (line 330: mention IS on primitive variables, latent-factor IS and the exact DP as comparators).

### PC08 · submission/proposal/proposal.html:340-340

**Scope:** two-country-path-level · **Basis:** stage1+stage2-separate · **Consequence:** medium · **Positive finding kept:** crossover

Current (verbatim):

```html
Fallback to plain IQAE, which already beats every classical baseline on the rare tail per query; report both.
```

Proposed replacement:

```html
Fallback to plain IQAE; report both. All quantum figures are ideal (noiseless) emulation, counted in oracle queries only. On the two-country rare tail (<span class="mono">adb-base</span>; published 200-run RMSE at IQAE α&nbsp;=&nbsp;0.05, not re-measured over more runs), plain IQAE reaches 2.0% at 2.04&nbsp;×&nbsp;10<sup>5</sup> calls, against 7.7% for i.i.d. importance sampling with the brief's proposal, 2.8% with the single-parameter exponential tilt and 0.98% with the per-peril tilt at the same number of paths (exact RMSE; scrambled Sobol points lower the last further), so it does not beat every classical sampler we evaluated. In the scaling study (<i>n</i>&nbsp;=&nbsp;2…20, P(all <i>n</i> exhausted), 10% relative RMSE, term-level oracle, oracle-assisted calibration, IQAE α&nbsp;=&nbsp;0.05 and 10<sup>−6</sup>), importance sampling on the model's primitive variables needs fewer queries than IQAE at every <i>n</i>, and ideal IQAE would need fewer only below about 0.0024–0.012% relative RMSE, extrapolated from the interpolated 10% budgets (<code>docs/SCALING_IS.md</code>).
```

Evidence:

- `results/resources.json:82`: `"rel_rmse": 0.020008609175985088`
- `results/resources.json:83`: `"oracle_calls": 204059.5`
- `results/classical_extension/tilt_benchmark.md:16`: `1207.5 | 586.6 | 157.5 | 19.7`
- `docs/CLASSICAL_EXTENSION.md:158`: `| 1.0% | 196,863 |`
- `docs/CLASSICAL_EXTENSION.md:9`: `lowers the sampled RMSE of the per-peril tilt to 0.46-0.72%`
- `results/classical_extension/tilt_benchmark.md:44`: `200 quantum replications, alpha = 0.05`
- `results/v2_results.json:4`: `"reps_quantum": 200`
- `docs/SCALING_IS.md:32`: `Every importance sampler needs fewer queries than IQAE at every n`
- `results/classical_extension/scaling_is.md:7`: `ideal emulation, oracle-assisted calibration`
- `docs/SCALING_IS.md:563`: `0.0024–0.012% on "all exhausted";`
- `results/classical_extension/scaling_is.md:7`: `The oracle A exists only for P(all n exhausted)`
- `docs/CLASSICAL_EXTENSION.md:149`: `0.0152 | 0.0059 | 0.0022 | 0.0008`
- `results/classical_extension/scaling_is.md:20`: `3.6e4 [3.3e4, 3.8e4] | **43**`
- `results/classical_extension/scaling_is.md:29`: `1.1e7 [1e7, 1.1e7] | **2,578**`
- `results/classical_extension/scaling_is.md:108`: `1,533 [1,327, 1,852] | 1,611 [1,512, 1,720] | **6,308**`
- `results/classical_extension/scaling_crossover.json:30`: `"min_percent": 0.0024363806096014185`
- `results/classical_extension/scaling_crossover.json:36`: `"max_percent": 0.011913931331549962`
- `results/classical_extension/scaling_crossover.json:6`: `eps* = 0.1 * N_IS(10%) / B_IQAE(10%)`
- `results/classical_extension/scaling_crossover.json:7`: `interpolated (ii) at 10% relative RMSE, ideal emulation, oracle-assisted calibration, query counts`

Derivation: i.i.d. importance-sampling RMSE at n = 204,059.5 paths = sqrt(relvar/n) with relvar 1207.5 (brief), 157.5 (single tilt), 19.7 (per-peril tilt), adb-base: 0.0769, 0.0278, 0.00983 -> 7.7%, 2.8%, 0.98% (cross-check: docs table 5.5 gives 196,863 paths for 1.0% with the per-peril tilt). Plain IQAE 2.0% at 204,059.5 calls is the 10%-target row of the published sweep (200 runs, alpha = 0.05); plain IQAE was not re-run in the extension. The scaling-study sentence is separate, uses Stage 2 IQAE budgets and no v2 figure, and carries no ratio (so no basis mixing). Reviewed: (numbers) recomputed from tilt_benchmark.json relvar (adb-base) sqrt(relvar/204,059.5) = 7.69% (brief, 1207.54), 2.78% (single tilt, 157.52), 0.982% (per-peril, 19.69); the v2 loss^2 proposal gives 5.4% (relvar 586.64), also above plain IQAE's 2.0%; Sobol per-peril 0.59% at 65,536 and 0.22% at 262,144 paths (docs 5.5), so 'lower further' holds at 2.04e5. The scaling clause holds for P(all n exhausted) (budgets 43-2,578 against 3.6e4-1.1e7) and not for the loss target (BB needs more queries than IQAE for n = 2-6), so the target is named. (rules) 'does not beat every classical sampler we evaluated' instead of '... baseline': plain IQAE at 2.0% is below the brief's importance sampling (7.7%) and the v2 loss^2 importance sampler (5.4%) at 2.04e5 paths (exact i.i.d.), and only the extension's per-peril tilt (0.98%) is below it; the crossover precision (0.002-0.012%, recomputed from scaling_crossover.json: 20 cells, BB, interpolated budgets, both alpha) is added as the positive finding of the scaling clause, with one basis (interpolated IQAE budgets) and no ratio. Final editor (consistency pass): crossover for 'all exhausted' written 0.0024-0.012% (was 0.002-0.012%): same two-significant-figure rounding as PB24 and scaling_crossover.json (0.0024364-0.0119139%).

Reconciliation of the two earlier proposals: S1: Stage 1 numbers (2.0% against 39%, 7.7%, 2.8%, 0.98%) for the two-country statement. S2 #26: replace by "the strongest classical importance sampler that genuinely samples (the term-level sampler of Section 2.8), which beats plain IQAE per query on the rare tail in our scaling study". Rule 1/2: the two-country sentence uses Stage 1 (level A samplers); the term-level sampler (level B) is kept only as a separate scaling-study sentence with its scope (n = 2..20, 10%, oracle-assisted calibration) and is not put next to the published 2.0% figure. The 39% plain-Monte-Carlo figure is dropped: it is derived, and no classical run at 2.04e5 paths exists for the brief's Monte Carlo and Sobol baselines.

Earlier proposals covering this sentence: S1 8.3 risk table (line 340); S2 #26.

### PC09 · submission/proposal/proposal.html:342-342

**Scope:** other · **Basis:** none · **Consequence:** low

Current (verbatim):

```html
the claim remains fault-tolerant, as stated in Section 3.5.
```

Proposed replacement:

```html
any advantage claim remains fault-tolerant, as stated in Section 3.5.
```

Evidence:

- (no number in the replacement needs a source)

Derivation: Wording change only; Section 3.5 (row PC04) carries the evidence.

Earlier proposals covering this sentence: S2 #27; S1: none.

### PC10 · submission/proposal/proposal.html:343-343

**Scope:** other · **Basis:** stage1+stage2-separate · **Consequence:** low

Current (verbatim):

```html
Stronger classical methods close the gap
```

Proposed replacement:

```html
Stronger classical methods close or reverse the gap
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:20`: `2.3–3.6× less accurate`
- `docs/SCALING_IS.md:32`: `Every importance sampler needs fewer queries than IQAE at every n`

Derivation: Label only; the measured cases are in the mitigation cell (row PC11).

Reconciliation of the two earlier proposals: S1 kept the risk label and rewrote only the mitigation; S2 renamed the label to "close or reverse the gap (they reverse it in the single-factor scaling study)". The short form is used, the scope sits in the mitigation cell.

Earlier proposals covering this sentence: S2 #28 (first cell); S1 8.3 risk table keeps the label.

### PC11 · submission/proposal/proposal.html:343-343

**Scope:** other · **Basis:** stage1+stage2-separate · **Consequence:** medium · **Positive finding kept:** both

Current (verbatim):

```html
Keep them in the benchmark (we added two); report crossover honestly; the library ships the classical engine regardless.
```

Proposed replacement:

```html
They already do on the two-country rare tail. In ideal (noiseless) emulation, counted in oracle queries only, at an equal mean budget of 56k–223k queries and IQAE α&nbsp;=&nbsp;10<sup>−6</sup>, importance sampling with a per-peril exponential tilt and scrambled Sobol points is 2.3–3.6× more accurate than IW-IQAE with the brief's proposal (oracle not built) and 1.3–2.3× more accurate than with the loss<sup>2</sup> proposal (the oracle built so far); with the single-parameter or the per-peril tilt in the weighted oracle (emulated; not built or costed) IW-IQAE would be 1.1–2.7× or 3.8–7.7× more accurate than that sampler (ratios of relative RMSEs, ranges over the five scenarios). These ratios keep the main benchmark's lexicographic Sobol state order; a rain-major order, one of four tried, would lower that sampler's RMSE by 4–18% and move every ratio by up to 22% in its favour (3.8–7.7× becomes 3.1–6.8×). In the single-factor scaling study (<i>n</i>&nbsp;=&nbsp;2…20, target P(all <i>n</i> exhausted), the only one with a term-level oracle, 10% relative RMSE, IQAE α&nbsp;=&nbsp;0.05 and 10<sup>−6</sup>; ideal noiseless emulation with oracle-assisted calibration, oracle queries only), importance sampling without exact conditional laws needs fewer queries than IQAE at every <i>n</i>, and ideal IQAE would need fewer only below about 0.0024–0.012% relative RMSE, extrapolated from the interpolated 10% budgets. We keep the classical samplers in the benchmark and report the crossover; the library ships the classical engine regardless. Details: <code>docs/CLASSICAL_EXTENSION.md</code> (state order: section 5.10), <code>docs/SCALING_IS.md</code>.
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:20`: `14.9 (oracle) | 56,376`
- `results/classical_extension/tilt_benchmark.md:17`: `26.3 (oracle) | 222,714`
- `results/classical_extension/tilt_benchmark.md:173`: `alpha = 1e-06:`
- `results/classical_extension/tilt_benchmark.md:193`: `0.53x | 0.28x | 1.65x | 0.28x`
- `results/classical_extension/tilt_benchmark.md:189`: `1.03x | 0.44x | 2.16x | 0.44x`
- `docs/CLASSICAL_EXTENSION.md:20`: `2.3–3.6× less accurate`
- `results/classical_extension/tilt_benchmark.md:184`: `3.49x | 0.43x | 9.10x* | 0.43x`
- `results/classical_extension/tilt_benchmark.md:192`: `1.84x | 0.79x | 3.85x* | 0.79x`
- `results/classical_extension/tilt_benchmark.md:186`: `4.46x* | 1.13x | 7.72x | 1.13x`
- `results/classical_extension/tilt_benchmark.md:194`: `5.03x* | 2.67x | 15.74x | 2.67x`
- `docs/CLASSICAL_EXTENSION.md:20`: `1.1–2.7× more accurate`
- `results/classical_extension/tilt_benchmark.md:191`: `8.85x | 3.81x* | 18.48x | 3.81x`
- `results/classical_extension/tilt_benchmark.md:183`: `63.49x | 7.74x* | 165.67x | 7.74x`
- `docs/CLASSICAL_EXTENSION.md:20`: `3.8–7.7× more accurate`
- `results/classical_extension/tilt_benchmark.md:5`: `the only weighted oracle that has been built and costed`
- `docs/CLASSICAL_EXTENSION.md:41`: `the only proposal whose importance-weighted oracle has been built and costed`
- `results/classical_extension/scaling_crossover.json:30`: `"min_percent": 0.0024363806096014185`
- `results/classical_extension/scaling_crossover.json:36`: `"max_percent": 0.011913931331549962`
- `results/classical_extension/scaling_crossover.json:6`: `eps* = 0.1 * N_IS(10%) / B_IQAE(10%)`
- `results/classical_extension/scaling_crossover.json:7`: `interpolated (ii) at 10% relative RMSE, ideal emulation, oracle-assisted calibration, query counts`
- `results/classical_extension/scaling_is.md:20`: `3.6e4 [3.3e4, 3.8e4] | **43**`
- `results/classical_extension/scaling_is.md:29`: `1.1e7 [1e7, 1.1e7] | **2,578**`
- `docs/SCALING_IS.md:32`: `Every importance sampler needs fewer queries than IQAE at every n`
- `docs/SCALING_IS.md:563`: `0.0024–0.012% on "all exhausted";`
- `results/classical_extension/scaling_is.md:7`: `The oracle A exists only for P(all n exhausted)`
- `results/classical_extension/scaling_is.md:7`: `ideal emulation, oracle-assisted calibration`
- `results/classical_extension/tilt_benchmark.md:146`: `IW-IQAE cells have mean calls within 2.2% of M`
- `results/classical_extension/tilt_benchmark.md:146`: `adb-rain-cover: peril tilt IS (scrambled Sobol)`
- `docs/CLASSICAL_EXTENSION.md:9`: `would lower this RMSE by a further 4%-18% depending on scenario`
- `docs/CLASSICAL_EXTENSION.md:9`: `one of four tried`
- `docs/CLASSICAL_EXTENSION.md:11`: `range over the five scenarios`
- `docs/CLASSICAL_EXTENSION.md:260`: `would be 3.1–6.8× instead of 3.8–7.7×`
- `docs/CLASSICAL_EXTENSION.md:260`: `up to 22% too large`
- `results/classical_extension/scaling_is.md:108`: `1,533 [1,327, 1,852] | 1,611 [1,512, 1,720] | **6,308**`
- `docs/SCALING_IS.md:41`: `With a cruder design than the oracle's (no exact conditional laws)`
- `results/classical_extension/scaling_crossover.json:9`: `"0.05"`
- `results/classical_extension/scaling_crossover.json:10`: `"1e-06"`

Derivation: Two-country ratios: strongest classical / IW-IQAE RMSE at alpha = 1e-6, range over five scenarios: brief 0.28-0.44x -> classical sampler 1/0.44 = 2.27 to 1/0.28 = 3.57 times more accurate (2.3-3.6x); loss^2 0.43-0.79x -> 1.3-2.3x; single tilt 1.13-2.67x -> 1.1-2.7x; per-peril tilt 3.81-7.74x -> 3.8-7.7x. Budgets M = 56,376-222,714. Crossover precision eps* = relvar/(0.1 x IQAE budget at 10%) = 0.1 x (sampler exact budget)/(IQAE interpolated budget), with IQAE cost proportional to 1/eps and sampling cost to 1/eps^2 (docs/SCALING_IS.md section 6 item 8; committed table results/classical_extension/scaling_crossover.json, analysis/scaling_crossover.py). P(all n exhausted), all 20 cells (n = 2..20, both alpha, interpolated budgets (ii), best sampler that is not the DP in disguise): minimum 0.00244% (n = 20, alpha = 1e-6, 0.1 x 2,578/1.06e7), maximum 0.01191% (n = 2, alpha = 1e-6, 0.1 x 43.2/36,242), so "about 0.002-0.012%". The Summary and section 6 item 8 of docs/SCALING_IS.md agree on this range. The loss-target parenthetical "0.4-0.7% for n >= 5" in section 6 item 8 and the "0.4-4%" in section 7 item 6 are not what the committed table gives (n >= 5: 0.25-0.66%; all n: 0.25-3.4%), so the loss target is not quoted. Basis stated once: interpolated IQAE budgets, both alpha; no ratio of budgets is quoted, so no basis is mixed. Reviewed (numbers): recomputed from tilt_benchmark.json derived.ratios (strongest_classical_at_M, alpha 1e-6, five scenarios): brief 0.2800-0.4444 -> 2.25-3.57 (2.3-3.6); loss^2 0.4256-0.7933 -> 1.26-2.35 (1.3-2.3); single tilt 1.1262-2.6651 (1.1-2.7); per-peril 3.8093-7.7445 (3.8-7.7). Rain-major Sobol order: RMSE factor 0.818-0.961, per-peril range 3.12-6.85 (3.1-6.8), all ratios shift by up to 22% (docs 5.10); the caveat sentence is the same as in PC04. Crossover 0.002436-0.011914% belongs to P(all n exhausted) and the sampler BB; for P(L > 40n) BB needs more queries than IQAE for n = 2-6, so the target is named in the scaling clause, and the sampler is described as 'importance sampling without exact conditional laws' (docs/SCALING_IS.md Summary). Two-country comparisons (level A samplers against IW-IQAE) and the scaling-study comparison (level B sampler against term-level IQAE) are separate sentences with separate scopes; no level B sampler is set against an IW-IQAE figure. Final editor (consistency pass): crossover for 'all exhausted' written 0.0024-0.012% (was 0.002-0.012%): same two-significant-figure rounding as PB24 and scaling_crossover.json (0.0024364-0.0119139%).

Reconciliation of the two earlier proposals: S1: mitigation with the Stage 1 ratios (0.28-0.44x, 0.43-0.79x, 1.13-2.67x, 3.81-7.74x at alpha = 1e-6 and 0.15-0.21x at alpha = 0.05). S2 #28: "(they reverse it in the single-factor scaling study)" and "report it honestly". Rule 1/2: two-country part from Stage 1, scaling-study part from Stage 2 with its own scope and no ratio; no Stage 2 sampler is compared with an IW-IQAE figure. S2 dropped "crossover" from "report crossover honestly"; it is kept because the owner wants the crossover visible.

Earlier proposals covering this sentence: S1 8.3 risk table (line 343); S2 #28 (second cell).

### PC12 · submission/proposal/proposal.html:363-363

**Scope:** other · **Basis:** stage1+stage2-separate · **Consequence:** medium · **Positive finding kept:** tilted-oracle

Current (verbatim):

```html
The quantum engine is positioned as a validated, ready-to-run option whose commercial advantage depends on fault-tolerant hardware, which we state plainly.
```

Proposed replacement:

```html
The quantum engine is positioned as a validated, ready-to-run option. Any commercial advantage would depend on fault-tolerant hardware and on either a weighted oracle that is more accurate per query than the strongest classical sampler or dependence structures where classical importance sampling is weak. Neither is shown yet: the weighted oracle built so far is not more accurate per query than the strongest path-level classical sampler we evaluated (Section 3.5), the emulated per-peril-tilted oracle that would be ahead (in ideal emulation at IQAE α&nbsp;=&nbsp;10<sup>−6</sup>, Section 3.5) is not built or costed, and the multi-factor case is open (<code>docs/SCALING_IS.md</code>). We state this plainly.
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:41`: `the only proposal whose importance-weighted oracle has been built and costed`
- `docs/CLASSICAL_EXTENSION.md:273`: `not built or costed`
- `docs/SCALING_IS.md:54`: `Nothing about other dependence models.`
- `docs/SCALING_IS.md:55`: `baseline is importance sampling, not plain Monte Carlo`
- `results/classical_extension/tilt_benchmark.md:191`: `8.85x | 3.81x* | 18.48x | 3.81x`
- `results/classical_extension/tilt_benchmark.md:228`: `IW-IQAE peril tilt | 0.37x [0.21, 0.86] | 0.37x [0.21, 0.86]`
- `docs/CLASSICAL_EXTENSION.md:9`: `strongest practical classical sampler we evaluated`

Derivation: No number is quoted; the numbers are in row PC04 (Section 3.5), to which the sentence points. Reviewed: (rules) 'depend on fault-tolerant hardware and on either A or B' so that the multi-factor route still needs fault-tolerant hardware (as in Section 3.5 and the original sentence); 'Neither is shown yet' refers to A and B; the predicate of 'is not' is completed and tied to the same comparator as PC04 (strongest path-level classical sampler we evaluated). (numbers) 'ahead' for the per-peril-tilted oracle holds in ideal emulation at IQAE alpha = 1e-6 (3.81-7.74x, recomputed 3.8093-7.7445); at alpha = 0.05 the RMSE ratio strongest classical / IW-IQAE is 0.37-0.88 (0.3667-0.8802), i.e. behind, so alpha is stated.

Reconciliation of the two earlier proposals: S1: "whose commercial advantage, if any, depends on fault-tolerant hardware and on a weighted oracle that beats the best classical sampler". S2 #29: "Any commercial advantage depends on fault-tolerant hardware and on dependence structures where classical importance sampling is weak; neither is shown yet". The two conditions are complementary (two-country oracle versus multi-factor regime), so both are kept; "neither is shown yet" is made precise (the built oracle is behind; the tilted oracle is not built).

Earlier proposals covering this sentence: S1 8.3 table row for line 363; S2 #29.

### PC13 · submission/proposal/proposal.html:400-400

**Scope:** provenance · **Basis:** stage1+stage2-separate · **Consequence:** low

Current (verbatim):

```html
The authors directed the work, reviewed the methods, and verified the code and results; all numerical results are reproducible from the public repository with the stated seed and environment.
```

Proposed replacement:

```html
The authors directed the work, reviewed the methods, and verified the code and results; all numerical results except the classical-extension benchmarks are reproducible from the public repository with the stated seed and environment. The classical-extension benchmarks (<code>docs/CLASSICAL_EXTENSION.md</code>, <code>docs/SCALING_IS.md</code>) were produced with Claude Code (Sonnet 5.5 for the exponential-tilt benchmark, Opus 5.5 for the scaling comparators, Sonnet 5.5 for the final consolidation) and cross-checked by independent review agents; they use their own seeds and environment, recorded in <code>results/classical_extension/</code>, and the exponential-tilt benchmark reproduces exactly on the same BLAS configuration.
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:269`: `reproduces every number on the same BLAS configuration`
- `docs/CLASSICAL_EXTENSION.md:595`: `Claude Code (Sonnet 5.5, Stage 1)`
- `docs/SCALING_IS.md:936`: `Claude Code (Opus 5.5, Stage 2)`
- `results/classical_extension/tilt_benchmark.json:4`: `"generated_with": "Claude Code (Sonnet 5.5, Stage 1)"`
- `results/classical_extension/scaling_is.json:183`: `"ai_use": "Claude Code (Opus 5.5, Stage 2)"`
- `docs/CLASSICAL_EXTENSION.md:268`: `Two rounds of independent reviewers`
- `docs/SCALING_IS.md:937`: `Independent review agents (unbiasedness by exhaustive enumeration`
- `docs/SCALING_IS.md:9`: `its estimates are identical to the earlier run`

Derivation: Provenance only. Stage 2 states identical estimates between two runs of its code (SCALING_IS.md line 9) but not a BLAS condition, so the BLAS clause is attributed to the exponential-tilt benchmark only. S1 appended only the Stage 1 statement; the Stage 2 tool (Opus 5.5) is added, and "all numerical results ... with the stated seed" is scoped by an explicit exception for the classical-extension benchmarks (mirroring PC05; the rules lens noted that 'Phase 1' could be read to include them) because it is not true for the extension seeds.

Earlier proposals covering this sentence: S1 8.3 table row for line 400 (Stage 1 only); S2: none in its proposal list (its own AI-use paragraph names Opus 5.5, Stage 2).


## submission/deck/build_deck.js

### DK01 · submission/deck/build_deck.js:9-9

**Scope:** other · **Basis:** none · **Consequence:** low

Current (verbatim):

```js
fs.existsSync(path.join(REPO, "results/scaling.png"))
```

Proposed replacement:

```js
fs.existsSync(path.join(REPO, "results/classical_extension/scaling_is_budget.png"))
```

Evidence:

- (no number in the replacement needs a source)

Derivation: No number. Keeps the figure-existence guard in step with the figure swapped in DK29 (same repository-relative path); skip this row if DK29 is not applied.

Earlier proposals covering this sentence: S2 7 'Other files' build_deck.js:228 (figure swap; the guard is implied, not listed).

### DK02 · submission/deck/build_deck.js:121-121

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium · **Positive finding kept:** tilted-oracle

Current (verbatim):

```js
We added two classical baselines that beat the brief's four on several targets, so the quantum method is compared against the strongest classical method per target.
```

Proposed replacement:

```js
We added two classical baselines (importance sampling with a loss-squared tilt, and stratified importance sampling) that beat the brief's four on several targets. They are not the strongest samplers we evaluated: on the rare tail, importance sampling with an analytic per-peril exponential tilt and one scrambled Sobol sequence is stronger. On that target, in ideal (noiseless) emulation at the same budget of oracle queries (not gates or time), IW-IQAE with the brief's proposal is 2.3–3.6× less accurate than that sampler, and with the loss-squared proposal, the one weighted oracle that has been built and costed, 1.3–2.3× less accurate (IQAE α = 10⁻⁶; ranges over the five scenarios). With a weighted oracle that loads the specified single tilt or the per-peril tilt (emulated, not built or costed) IW-IQAE would be 1.1–2.7× or 3.8–7.7× more accurate than that sampler at the same α. Details: docs/CLASSICAL_EXTENSION.md.
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:20`: `2.3–3.6× less accurate than the strongest classical sampler`
- `docs/CLASSICAL_EXTENSION.md:20`: `1.3–2.3× less accurate, with the specified single tilt`
- `docs/CLASSICAL_EXTENSION.md:20`: `3.8–7.7× more accurate.`
- `docs/CLASSICAL_EXTENSION.md:110`: `| 1.65–6.88× | 0.28–0.44× |`
- `docs/CLASSICAL_EXTENSION.md:113`: `0.43–0.79× | **3.37–9.10×** | 0.43–0.79×`
- `docs/CLASSICAL_EXTENSION.md:111`: `| 7.72–38.54× | 1.13–2.67× |`
- `docs/CLASSICAL_EXTENSION.md:112`: `| 18.48–165.67× | 3.81–7.74× |`
- `docs/CLASSICAL_EXTENSION.md:9`: `The strongest practical classical sampler we evaluated is therefore the per-peril tilt with scrambled Sobol points`
- `docs/CLASSICAL_EXTENSION.md:11`: `range over the five scenarios`
- `docs/CLASSICAL_EXTENSION.md:273`: `the only weighted oracle built and costed is for the loss² proposal`

Derivation: Ranges are the doc's Summary 3 (alpha = 1e-6, five scenarios): IW-IQAE is 2.3-3.6x and 1.3-2.3x LESS accurate (reciprocals of the classical/IW-IQAE ratios 0.28-0.44 and 0.43-0.79 in the section 5.3 table; unrounded 2.250-3.572 and 1.261-2.350), and 1.1-2.7x / 3.8-7.7x MORE accurate with the single / per-peril tilt loaded (ratios 1.13-2.67 and 3.81-7.74). Ideal emulation and queries-only follow the doc's scope box; alpha = 1e-6 is the table the ranges come from. Review change (rules lens): the general sentence 'IS is more accurate than IW-IQAE' is replaced by a statement that names the sampler as the stronger one on the rare tail and puts the ordering under the explicit scope (brief / loss-squared proposal, rare tail, alpha = 1e-6), so it no longer contradicts the tilted-oracle sentence. Editor: 'ranges over the five scenarios' added (CE.md Summary 3). Final editor (consistency pass): 'alpha' written as 'α' (the deck's own slide text, line 263, uses α; speaker notes and alt text now agree).

Reconciliation of the two earlier proposals: S2 proposed: '...compared against the strongest of these classical methods per target. A stronger term-level importance sampler is reported in docs/SCALING_IS.md.' That points a two-country benchmark sentence at the level-B sampler (b) of Stage 2, which the owner's rule 3 keeps away from any v2 / IW-IQAE comparison. S1 gave no wording for this line. Replaced by the Stage 1 path-level comparison (rule 1) with the tilted-oracle finding kept visible.

Earlier proposals covering this sentence: S1 8.4 (baseline slide 105-121, speaker note line 121); S2 7 'Other files' build_deck.js:121.

### NEW-C4-01 · submission/deck/build_deck.js:125-125

**Scope:** other · **Basis:** stage1 · **Consequence:** low · **Positive finding kept:** crossover

Current (verbatim):

```js
Amplitude estimation: error falls as 1/M, not 1/√M
```

Proposed replacement:

```js
Ideal QAE error falls as 1/M; i.i.d. sampling, 1/√M
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:22`: `Sobol sampling converges like n^-0.70 (i.i.d. n^-0.50), IQAE like calls^-1`
- `docs/CLASSICAL_EXTENSION.md:275`: `against n^-0.70 for Sobol and n^-0.5 for i.i.d. sampling`
- `docs/CLASSICAL_EXTENSION.md:275`: `falls only like calls^-0.50`
- `docs/SCALING_IS.md:668`: `it does not follow from 1/√a versus 1/a`

Derivation: No number is added. The title keeps its theory-level rate comparison and scopes both sides. 'Ideal': the 1/M rate is the ideal-algorithm rate (the IW-IQAE RMSE falls like calls^-1.06 at IQAE alpha = 1e-6 in the per-peril-tilt sweep, but only like calls^-0.50 at alpha = 0.05 because of rare large errors; the median error keeps its slope). 'i.i.d.': scrambled Sobol points, which slide 3 lists as a baseline, converge like n^-0.70 on the rare tail, not like n^-0.5. Width measured with PIL at Cambria Bold 28 pt: 8.84 in, one line (the current title measures 9.12 in against the 9.0 in title box). The full statement, with alpha and queries only, is the speaker note of the same slide (DK04).

Reconciliation of the two earlier proposals: The drafter's unchanged entry 125-125 keeps the title ('theory-level statement ..., no equal-budget claim') and qualifies the same rate statement only in the speaker note (DK04). Stage 2 (docs/SCALING_IS.md section 7 item 9) says a quantum advantage 'does not follow from 1/√a versus 1/a'; Stage 1 Limitation 3 gives the Sobol and alpha = 0.05 caveats. This row and DK04 are consistent; no Stage 1 or Stage 2 wording exists for the title.

Earlier proposals covering this sentence: completeness lens.

### DK03 · submission/deck/build_deck.js:141-141

**Scope:** other · **Basis:** none · **Consequence:** low

Current (verbatim):

```js
The 15% error plateau on the rare tail disappears, and confidence intervals hold in 95–100% of runs.
```

Proposed replacement:

```js
In ideal (noiseless) emulation, counted in oracle queries, the 15% error plateau on the rare tail disappears, and confidence intervals (α = 0.05, 200 runs per setting) hold in 95–100% of runs.
```

Evidence:

- `results/v2_results.json:1711`: `"IW-IQAE coverage": 0.95,`
- `results/v2_results.json:4`: `"reps_quantum": 200`
- `docs/CLASSICAL_EXTENSION.md:5`: `alpha = 0.05 is the published v2 setting`
- `jointloss/iqae.py:38`: `def iqae(a_true, eps, rng, alpha=0.05, shots=100`
- `README.md:108`: `plateaued around 15% RMSE`
- `results/v2_results.json:1794`: `"IW-IQAE coverage": 1.0,`

Derivation: Numbers unchanged (15% MLAE plateau from v1; empirical coverage 0.95-1.00 over all 175 coverage entries of results/v2_results.json, minimum 0.95, maximum 1.0). Only the missing scope is added: ideal emulation, counted in oracle queries, alpha = 0.05 (the iqae() default that run_benchmarks_v2.py uses) and 200 runs. Stage 1's 20,000-run cells give coverage 0.985-0.994 at alpha = 0.05 and 1.000 at alpha = 1e-6, so the claim still holds. Review changes: 'counted in oracle queries' (rules lens); evidence for the upper end of the range (numbers lens).

Earlier proposals covering this sentence: none (both earlier lists missed it; analogous to S1 8.2 README line 21-22, not listed there either).

### DK04 · submission/deck/build_deck.js:143-143

**Scope:** other · **Basis:** stage1 · **Consequence:** low · **Positive finding kept:** crossover

Current (verbatim):

```js
Classical sampling error shrinks as one over the square root of the samples; amplitude estimation as one over the number of oracle calls.
```

Proposed replacement:

```js
Classical i.i.d. sampling error shrinks as one over the square root of the samples (scrambled Sobol points: about n^-0.7 on the rare tail of adb-base). In ideal (noiseless) emulation at IQAE α = 10⁻⁶ the amplitude-estimation error falls roughly as one over the number of oracle calls; at α = 0.05 rare large errors hold the RMSE up, while the median error keeps the rate. The advantage of the faster rate grows with the precision asked for (adb-base, α = 10⁻⁶, per-peril tilt on both sides), so equal-query rankings depend on it (queries only, not gates or time). Details: docs/CLASSICAL_EXTENSION.md, sections 5.5 and 7.
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:445`: `0.0089 | -0.69`
- `results/classical_extension/tilt_benchmark.md:447`: `0.0008 | -0.70`
- `docs/CLASSICAL_EXTENSION.md:275`: `falls like calls^-1.06`
- `docs/CLASSICAL_EXTENSION.md:275`: `the median error keeps its slope`
- `docs/CLASSICAL_EXTENSION.md:22`: `so the ratio grows with the accuracy asked for`
- `docs/CLASSICAL_EXTENSION.md:22`: `At equal accuracy (adb-base, alpha = 1e-6, per-peril tilt on both sides)`
- `docs/CLASSICAL_EXTENSION.md:156`: `| 1.3-1.3x |`

Derivation: Sobol slopes -0.69 / -0.70 are the log-log slopes in the section 6 table of tilt_benchmark.md (adb-base only: -0.695, -0.693, -0.702, -0.701); the IQAE rate (about calls^-1.06 at alpha = 1e-6, about calls^-0.5 for the RMSE at alpha = 0.05, median keeps its slope) is Limitation 3 of the Stage 1 note and was recomputed from the adb-base sweep (alpha = 1e-6 RMSE slopes -1.01 to -1.06; alpha = 0.05 RMSE -0.25 to -0.50, median -0.99 to -1.02). The last sentence restates 'the ratio grows with the accuracy asked for' (Summary 5; section 5.5 table, per-peril tilt on both sides, alpha = 1e-6: Sobol / IW-IQAE 1.3x at 5% RMSE, 1.9-2.2x at 2%, 3.5-5.9x at 0.2%). Review change (numbers lens): the draft's 'The faster rate only pays at high precision' is not supported (IW-IQAE is already ahead at 5% RMSE with the per-peril tilt on both sides) and is replaced; 'of adb-base' added because the Sobol slopes exist for adb-base only. Final editor (consistency pass): 'alpha' written as 'α' (the deck's own slide text, line 263, uses α; speaker notes and alt text now agree).

Earlier proposals covering this sentence: none (both earlier lists missed it; the slide title at line 125 is left unchanged, see unchanged list).

### DK05 · submission/deck/build_deck.js:150-150

**Scope:** other · **Basis:** none · **Consequence:** low

Current (verbatim):

```js
The encoded amplitude grows from a to a/W, so relative error per query falls by √(1/W)
```

Proposed replacement:

```js
The encoded amplitude grows from a to a/W, so relative error per query falls by √(1/W) against plain QAE
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:458`: `as the gain over plain QAE, not over a classical sampler`

Derivation: No number added. Names the comparator of the gain (plain QAE with the same kind of oracle), as Stage 1 asks for the README 'Gain' bullet.

Earlier proposals covering this sentence: none (S1 8.2 handles the README gain bullet, lines 33-35; the deck bullet was not listed).

### DK06 · submission/deck/build_deck.js:154-154

**Scope:** other · **Basis:** none · **Consequence:** medium

Current (verbatim):

```js
lower error per query on tail targets, before any extra hardware
```

Proposed replacement:

```js
lower error per query than plain QAE on the rare joint tail (noiseless, computed exactly from the weights; the built weighted oracle is larger, 52 vs 39 qubits)
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:41`: `52 qubits; 24,545 CX for A and 55,288 CX for Q`
- `docs/V2_NOTES.md:89`: `| A, plain | 39 | 850 |`
- `docs/V2_NOTES.md:91`: `| A, importance-weighted | 52 | 24,545 |`
- `docs/CLASSICAL_EXTENSION.md:458`: `as the gain over plain QAE, not over a classical sampler`
- `results/classical_extension/tilt_benchmark.md:36`: `2.64 | 6 | 12.99 | 12.95 | 7 | 35.48 | 32.69 | 8 | 4.26 | 3.99 | 6`

Derivation: No new gain number (the card value 2.6-4x is unchanged: sqrt(1/W) = 2.64 and 3.99 for the brief's and loss-squared proposals on the both-exhausted target of adb-base, delta = 0.25, tilt_benchmark.md section 1; the gain is exact and independent of the IQAE alpha). 52 vs 39 qubits are the built weighted vs plain oracle sizes; the phrase 'before any extra hardware' is dropped because the weighted oracle needs 52 qubits and 24,545 CX per A against 39 and 850. Review changes: (numbers lens) 2.6-4x is the both-exhausted value on adb-base only (v2 encodings: brief 2.64, loss2 3.99; on Pr(L > 80m) 1.82 and 2.13, on the stop-loss 2.49 and 3.98, on joint attachment 0.97 and 0.54, on expected loss 2.41 and 1.53), so 'on tail targets' overstated the range and the label now names the rare joint tail; (rules lens) 'ideal gain' collides with Stage 1's 'ideal' = unsnapped weights (2.45 / 4.26) and is replaced by 'noiseless, computed exactly from the weights' (the wording of DK07), which also keeps the ideal/noiseless statement of rule 4.

Reconciliation of the two earlier proposals: S1 only said the card carries the same wording and gave no text; its README append ('as the gain over plain QAE, not over a classical sampler') is followed here.

Earlier proposals covering this sentence: S1 8.4 (gain card, line 154); S1 8.2 README gain bullet (analogous).

### DK07 · submission/deck/build_deck.js:159-159

**Scope:** other · **Basis:** stage1 · **Consequence:** medium · **Positive finding kept:** tilted-oracle

Current (verbatim):

```js
The gain is computed exactly: sqrt(1/W) is 2.6 with the brief's proposal and 4.0 with a loss-squared tilt on the both-exhausted target.
```

Proposed replacement:

```js
The gain is computed exactly from the weights on the both-exhausted target of adb-base: sqrt(1/W) is 2.6 with the brief's proposal and 4.0 with a loss-squared tilt (weights snapped to the delta = 0.25 grid that the oracle uses). It is the gain over plain QAE with the same kind of oracle (ideal emulation, per query only, independent of the IQAE α), not a gain over a classical sampler, and the weighted oracle that has been built (loss-squared proposal) is larger (52 against 39 qubits). The specified single-parameter tilt and a per-peril exponential tilt would reach 13 and 33 on the same grid with 7 and 8 register bits (emulated; those oracles are not built or costed).
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:36`: `2.64 | 6 | 12.99 | 12.95 | 7 | 35.48 | 32.69 | 8 | 4.26 | 3.99 | 6`
- `docs/CLASSICAL_EXTENSION.md:41`: `52 qubits; 24,545 CX for A and 55,288 CX for Q`
- `docs/V2_NOTES.md:89`: `| A, plain | 39 | 850 |`
- `docs/CLASSICAL_EXTENSION.md:458`: `as the gain over plain QAE, not over a classical sampler`
- `results/classical_extension/tilt_benchmark.md:32`: `the repo's grid delta = 0.25 with its log-weight register width`

Derivation: 2.6 and 4.0 are the delta = 0.25 gains 2.64 and 3.99 (brief, loss-squared) in the adb-base row; 13 and 33 are 12.95 and 32.69 (single tilt 7 bits, per-peril tilt 8 bits) in the same row, rounded to integers. Review change (numbers lens): 'on the same grid' had no antecedent; the grid is now named at the first number (the 'ideal' unsnapped weights give 12.99 and 35.48, tilt_benchmark.md section 1). Final editor (consistency pass): 'alpha' written as 'α' (the deck's own slide text, line 263, uses α; speaker notes and alt text now agree).

Reconciliation of the two earlier proposals: S1's README append quotes the five-scenario ranges 9-20x / 21-73x; the notes sentence is about the both-exhausted target of adb-base, so the adb-base values (13, 33) are used. No Stage 2 entry.

Earlier proposals covering this sentence: S1 8.2 README 'Gain' bullet (lines 33-35: append 'for the grid-snapped proposals ... gain over plain QAE, not over a classical sampler; exponential tilts reach 9-20x and 21-73x'); S1 8.4 (gain card).

### DK08 · submission/deck/build_deck.js:164-164

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** high

Current (verbatim):

```js
Rare joint tail: 4–9× more accurate at equal budget
```

Proposed replacement:

```js
Rare joint tail: ahead of brief IS, behind strongest
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:110`: `**5.26–9.57×**`
- `docs/CLASSICAL_EXTENSION.md:110`: `| 1.65–6.88× | 0.28–0.44× |`
- `docs/CLASSICAL_EXTENSION.md:20`: `The published 4-9x (per scenario 4.9-9.2x)`

Derivation: No number in the title (it cannot carry the ideal-emulation / queries / alpha statements; DK15 and DK17 do). 'Ahead of brief IS': IW-IQAE with the brief's proposal is 5.26-9.57x more accurate than i.i.d. importance sampling with the same proposal at alpha = 1e-6 (3.12-6.39x at 0.05). 'Behind best IS': the strongest classical sampler is 1/0.44-1/0.28 = 2.3-3.6x more accurate. Width 8.2 in at Cambria Bold 28 pt, inside the 9.0 in title box. Final editor (consistency pass): 'behind best IS' -> 'behind strongest': the slide's column header, chart series and notes say 'Strongest classical'; 'best' is the label of the best of the four v2 methods. Width 8.75 in at Cambria Bold 28 pt (PIL), inside the 9.0 in title box.

Reconciliation of the two earlier proposals: S2 proposed 'Rare joint tail: 5-9x more accurate than the v2 classical baselines at equal budget', which keeps an advantage number against the brief's own baseline set and has no ideal-emulation / alpha statement; S1 listed the line without wording and says elsewhere that the published 4-9x only compares the brief-proposal runs on both sides. Rule 1 (Stage 1 numbers for two-country path-level) and rule 4 decided: no advantage number in the title.

Earlier proposals covering this sentence: S1 8.4 (slide 6 title, line 164); S2 7 'Other files' build_deck.js:164.

### DK09 · submission/deck/build_deck.js:167-167

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** high

Current (verbatim):

```js
{ text: "IW-IQAE", options: Object.assign({}, hdr, { align: "right" }) }, { text: "Best classical", options: Object.assign({}, hdr, { align: "right" }) }
```

Proposed replacement:

```js
{ text: "IW-IQAE (α = 10⁻⁶)", options: Object.assign({}, hdr, { align: "right" }) }, { text: "Strongest classical", options: Object.assign({}, hdr, { align: "right" }) }
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:8`: `IW-IQAE 20000 runs per cell`
- `results/classical_extension/tilt_benchmark.md:59`: `| adb-base | brief | 1e-06 |`

Derivation: Header only. The quantum column now carries the alpha of the Stage 1 cells (1e-6); 'Strongest classical' replaces 'Best classical' because the lowest-RMSE cell of the eight classical cells is the per-peril-tilt Sobol sampler in all five scenarios (tilt_benchmark.md section 3). The two-line header fits the 0.95 in / 1.15 in columns (measured, Calibri Bold 14 pt).

Reconciliation of the two earlier proposals: S2 proposed the label 'Best v2 classical' and kept the published numbers; S1 flagged the same cells as carrying the old wording without text. 'Best v2 classical' is still a best-of-four label whose column does not contain the best classical sampler; replaced by the Stage 1 comparison (rule 1).

Earlier proposals covering this sentence: S1 8.4 (table rows and chart data, lines 167-172); S2 7 'Other files' build_deck.js:167 and 185.

### DK10 · submission/deck/build_deck.js:168-168

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** high

Current (verbatim):

```js
["base", "58k", "1.8%", "11.7%"]
```

Proposed replacement:

```js
["base", "58k", "2.4%", "0.71%"]
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:59`: `0.0238 [0.0234, 0.0241]`
- `results/classical_extension/tilt_benchmark.md:48`: `0.0071 [0.0069, 0.0073]`

Derivation: 2.4% = 100 x 0.02378 (IW-IQAE, brief's proposal, alpha = 1e-6, 20,000 runs) rounded to 0.1; 0.71% = 100 x 0.007085 (per-peril-tilt importance sampling, one scrambled Sobol sequence of M paths, 2,000 replications) rounded to 2 s.f. Budget M = 58,439 unchanged. Per-cell qualifiers cannot fit a table cell: the alpha is in the header (DK09), ideal (noiseless) emulation and queries-only in the caption (DK15).

Reconciliation of the two earlier proposals: S2 kept the published cells 1.8% vs 11.7% etc. and only renamed the column; S1 listed the rows as affected. Published best-of-four values are replaced by the Stage 1 strongest-classical and 20,000-run IW-IQAE values (rule 1).

Earlier proposals covering this sentence: S1 8.4 (table rows, lines 167-172); S2 7 'Other files' build_deck.js:167 (relabel only).

### DK11 · submission/deck/build_deck.js:169-169

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** high

Current (verbatim):

```js
["independent", "223k", "1.7%", "14.9%"]
```

Proposed replacement:

```js
["independent", "223k", "1.4%", "0.46%"]
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:67`: `0.0144 [0.0142, 0.0145]`
- `results/classical_extension/tilt_benchmark.md:49`: `0.0046 [0.0045, 0.0048]`

Derivation: 1.4% = 100 x 0.014369; 0.46% = 100 x 0.004619 (JSON values, rounded). Budget M = 222,714 unchanged. Per-cell qualifiers cannot fit a table cell: the alpha is in the header (DK09), ideal (noiseless) emulation and queries-only in the caption (DK15).

Reconciliation of the two earlier proposals: As DK10.

Earlier proposals covering this sentence: S1 8.4 (table rows, lines 167-172); S2 7 'Other files' build_deck.js:167 (relabel only).

### DK12 · submission/deck/build_deck.js:170-170

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** high

Current (verbatim):

```js
["common shock", "65k", "1.3%", "11.7%"]
```

Proposed replacement:

```js
["common shock", "65k", "1.5%", "0.56%"]
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:75`: `0.0145 [0.0144, 0.0147]`
- `results/classical_extension/tilt_benchmark.md:50`: `0.0056 [0.0055, 0.0058]`

Derivation: 1.5% = 100 x 0.014528 (tilt_benchmark.json value; the md prints 0.0145); 0.56% = 100 x 0.005648. Budget M = 64,777 unchanged. Per-cell qualifiers cannot fit a table cell: the alpha is in the header (DK09), ideal (noiseless) emulation and queries-only in the caption (DK15).

Reconciliation of the two earlier proposals: As DK10.

Earlier proposals covering this sentence: S1 8.4 (table rows, lines 167-172); S2 7 'Other files' build_deck.js:167 (relabel only).

### DK13 · submission/deck/build_deck.js:171-171

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** high

Current (verbatim):

```js
["rain stress", "65k", "1.5%", "7.2%"]
```

Proposed replacement:

```js
["rain stress", "65k", "1.4%", "0.64%"]
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:83`: `0.0144 [0.0142, 0.0145]`
- `results/classical_extension/tilt_benchmark.md:51`: `0.0064 [0.0062, 0.0066]`

Derivation: 1.4% = 100 x 0.014389; 0.64% = 100 x 0.006394. Budget M = 64,550 unchanged. Per-cell qualifiers cannot fit a table cell: the alpha is in the header (DK09), ideal (noiseless) emulation and queries-only in the caption (DK15).

Reconciliation of the two earlier proposals: As DK10.

Earlier proposals covering this sentence: S1 8.4 (table rows, lines 167-172); S2 7 'Other files' build_deck.js:167 (relabel only).

### DK14 · submission/deck/build_deck.js:172-172

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** high

Current (verbatim):

```js
["rain cover", "56k", "1.8%", "14.2%"]
```

Proposed replacement:

```js
["rain cover", "56k", "2.6%", "0.72%"]
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:91`: `0.0258 [0.0255, 0.0261]`
- `results/classical_extension/tilt_benchmark.md:52`: `0.0072 [0.0070, 0.0075]`

Derivation: 2.6% = 100 x 0.025809; 0.72% = 100 x 0.007226. Budget M = 56,376 unchanged. Per-cell qualifiers cannot fit a table cell: the alpha is in the header (DK09), ideal (noiseless) emulation and queries-only in the caption (DK15).

Reconciliation of the two earlier proposals: As DK10.

Earlier proposals covering this sentence: S1 8.4 (table rows, lines 167-172); S2 7 'Other files' build_deck.js:167 (relabel only).

### DK15 · submission/deck/build_deck.js:175-175

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** high · **Positive finding kept:** tilted-oracle

Current (verbatim):

```js
"Relative RMSE on both-bonds-exhausted. Best classical is importance sampling in every scenario.", { x: 0.5, y: 4.0, w: 4.4, h: 0.8, fontSize: 12,
```

Proposed replacement:

```js
"Relative RMSE at equal mean oracle queries (not gates or time). IW-IQAE: ideal (noiseless) emulation, α = 10⁻⁶, 20,000 runs, brief's proposal. Strongest classical: importance sampling, per-peril exponential tilt, Sobol points. Brief's i.i.d. importance sampling: 9.6–14.5%. A per-peril-tilted oracle (emulated, not built or costed) would be 3.8–7.7× ahead of the strongest sampler (α = 10⁻⁶).", { x: 0.5, y: 4.0, w: 4.4, h: 1.1, fontSize: 11,
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:9`: `9.6-14.5%`
- `results/classical_extension/tilt_benchmark.md:29`: `0.0963 | 0.0659 | 0.0342`
- `results/classical_extension/tilt_benchmark.md:27`: `0.145 | 0.118 | 0.0573`
- `docs/CLASSICAL_EXTENSION.md:112`: `| 18.48–165.67× | 3.81–7.74× |`
- `docs/CLASSICAL_EXTENSION.md:18`: `3.81–7.74× (0.37–0.88×)`
- `docs/CLASSICAL_EXTENSION.md:5`: `alpha = 0.05 is the published v2 setting`
- `docs/CLASSICAL_EXTENSION.md:9`: `The strongest practical classical sampler we evaluated is therefore the per-peril tilt with scrambled Sobol points`
- `docs/CLASSICAL_EXTENSION.md:273`: `the oracles for the brief's and the tilted proposals are **not built or costed**`

Derivation: 9.6-14.5% = min and max of the exact i.i.d. relative RMSE of the brief's proposal at M over the five scenarios (0.0963 in adb-rain-stress, 0.1447 in adb-independent; tilt_benchmark.md section 1). 3.8-7.7x = IW-IQAE with the per-peril tilt vs the strongest classical sampler, alpha = 1e-6, five scenarios (3.809 ... 7.745). The alpha = 0.05 RMSE ratio for the same comparison is 0.37-0.88x and is stated in the notes (DK17), where the space is. The box is enlarged to h 1.1 and 11 pt (the official caption on slide 9b also uses 11 pt): six lines at 11 pt are 1.12 in, bottom at y = 5.12, above the footer at 5.2. Review changes: (both lenses) the last sentence names its comparator (the strongest sampler, not the brief's i.i.d. importance sampling named in the sentence before; against that one the same oracle would be 57.6-231.5x ahead, CE.md line 112) and the tilt (per-peril; the single tilt is 1.1-2.7x); (rules lens) 'not built or costed'; (numbers lens) '20,000 runs' because the IW-IQAE column is a 20,000-run value, unlike the 200-run figure of the neighbouring chart (DK16). Measured with PIL, Calibri 11 pt, 4.4 in box: 6 lines, widest 4.12 in.

Reconciliation of the two earlier proposals: S2 proposed 'Relative RMSE on both-bonds-exhausted. The best v2 baseline is the brief's importance sampler in every scenario; on adb-base a term-level importance sampler reaches 0.26% at the same budget.' The 0.26% is the level-B sampler (b) of Stage 2 placed next to the v2 IW-IQAE table, which rule 3 forbids; the same-budget path-level comparison is the Stage 1 strongest classical sampler (0.71% on adb-base). S1 gave no wording. Rule 3 and rule 1 decided.

Earlier proposals covering this sentence: S1 8.4 (caption, line 175); S2 7 'Other files' build_deck.js:175.

### DK16 · submission/deck/build_deck.js:177-177

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```js
"adb-base: quantum = exact statistics of ideal circuits", { x: 5.15, y: 4.45, w: 4.35, h: 0.3,
```

Proposed replacement:

```js
"adb-base, budget in queries. Quantum curves: ideal (noiseless) emulation, α = 0.05, 200 runs, loss² proposal. Classical curves exclude exponential-tilt and Sobol importance sampling.", { x: 5.15, y: 4.45, w: 4.35, h: 0.6,
```

Evidence:

- `results/v2_results.json:4`: `"reps_quantum": 200`
- `docs/CLASSICAL_EXTENSION.md:5`: `alpha = 0.05 is the published v2 setting`
- `docs/CLASSICAL_EXTENSION.md:552`: `the plotted IW-IQAE curve uses the loss<sup>2</sup> proposal`
- `submission/deck/build_deck.js:113`: `Importance, loss² tilt`

Derivation: The figure (submission/deck/assets/rare_tail.png) plots Monte Carlo, importance sampling (brief), importance sampling (loss-squared), plain IQAE and IW-IQAE (loss-squared); the quantum curves are the v2 runs (alpha = 0.05 default of jointloss/iqae.py, 200 runs). The Stage 1 note says the same about the proposal's Figure 1 (IW-IQAE curve uses the loss-squared proposal, tilts and Sobol not plotted). Three lines at 12 pt fit between y = 4.45 and the footer at 5.2 (PIL: widest 4.24 in of 4.35). Review change (both lenses): 'tilted' -> 'exponential-tilt', because slide 3 names the plotted loss-squared sampler 'Importance, loss² tilt' and the caption would otherwise contradict the figure.

Earlier proposals covering this sentence: none (S1 8.3 'Figure 1 caption' and 8.2 'Figure (line 38)' ask for the same kind of line for the proposal and README; the deck caption was not listed).

### DK17 · submission/deck/build_deck.js:178-178

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium · **Positive finding kept:** tilted-oracle

Current (verbatim):

```js
Every method gets the same mean budget: classical paths versus oracle calls. Quantum numbers are emulated from the verified measurement law, not hardware.
```

Proposed replacement:

```js
Every method shown gets the same mean budget: classical sampled paths versus oracle calls (queries only, not gates or time). Quantum numbers are ideal (noiseless) emulation of measurement statistics from the verified law, not hardware. In the table IW-IQAE uses the brief's proposal at IQAE α = 10⁻⁶ (20,000 runs per cell); the classical column is importance sampling with an analytic per-peril exponential tilt and one scrambled Sobol sequence, the strongest path-level classical sampler we evaluated, and the brief's i.i.d. importance sampling reaches 9.6–14.5%. All ranges in this note are over the five scenarios. The earlier 4–9× compared the 200-run α = 0.05 value with that i.i.d. sampler only; with the same proposal on both sides (20,000 runs per cell) the ratio is 5.3–9.6× at α = 10⁻⁶ and 3.1–6.4× at α = 0.05. At α = 10⁻⁶, with the loss-squared proposal, the one weighted oracle that has been built and costed, IW-IQAE is 1.3–2.3× less accurate than the strongest sampler. With a weighted oracle that loads the single or the per-peril exponential tilt (emulated, not built or costed) it would be 1.1–2.7× or 3.8–7.7× more accurate than the strongest sampler at α = 10⁻⁶; at α = 0.05 the RMSE of IW-IQAE with the per-peril tilt is 1.1–2.7× above the strongest sampler's because of rare large errors, while its median error is lower. This two-country instance is solved exactly in under 1 ms, so the comparison is between black-box path sampling and oracle queries. Details: docs/CLASSICAL_EXTENSION.md.
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:9`: `9.6-14.5%`
- `docs/CLASSICAL_EXTENSION.md:20`: `The published 4-9x (per scenario 4.9-9.2x)`
- `docs/CLASSICAL_EXTENSION.md:110`: `**5.26–9.57×**`
- `docs/CLASSICAL_EXTENSION.md:119`: `**3.12–6.39×**`
- `docs/CLASSICAL_EXTENSION.md:113`: `0.43–0.79× | **3.37–9.10×** | 0.43–0.79×`
- `docs/CLASSICAL_EXTENSION.md:111`: `| 7.72–38.54× | 1.13–2.67× |`
- `docs/CLASSICAL_EXTENSION.md:112`: `| 18.48–165.67× | 3.81–7.74× |`
- `docs/CLASSICAL_EXTENSION.md:18`: `3.81–7.74× (0.37–0.88×)`
- `results/classical_extension/tilt_benchmark.md:8`: `IW-IQAE 20000 runs per cell`
- `docs/CLASSICAL_EXTENSION.md:336`: `about 1 ms, so the comparison is between black-box path sampling and oracle queries.`
- `docs/CLASSICAL_EXTENSION.md:166`: `median of 0.70-0.89 ms per scenario`

Derivation: 5.3-9.6x and 3.1-6.4x are the same-proposal i.i.d. ratios of Summary 3 (5.26-9.57x at alpha = 1e-6, 3.12-6.39x at 0.05, 20,000 runs per cell against the exact i.i.d. RMSE); 'the earlier 4-9x' is the published 4.9-9.2x, a 40-replication brief-proposal importance sampler against the 200-run alpha = 0.05 IW-IQAE value (0.0721/0.01476 = 4.89 and 0.1173/0.01271 = 9.23); the other ranges as DK02. The alpha = 0.05 sentence follows Stage 1's optional README sentence (the median error is lower for IW-IQAE: 5.0-11.0x against the Sobol per-peril cells). Review changes: (rules lens) alpha added to the loss-squared sentence; comparator and tilts named; the alpha = 0.05 per-peril ratio is stated as IW-IQAE RMSE / strongest-sampler RMSE = 1/0.88 to 1/0.37 = 1.1-2.7 so that the direction is explicit; (numbers lens) '(20,000 runs per cell)' added to the same-proposal ratios and the five-scenario set stated once. Final editor (consistency pass): 'alpha' written as 'α' (the deck's own slide text, line 263, uses α; speaker notes and alt text now agree); first mention now 'the strongest path-level classical sampler we evaluated' (same name as DK02, DK24 and the proposal); 'Every method gets' -> 'Every method shown gets' (the brief's plain Sobol baseline, which uses 51-59% of the budget, is not on slide 6); added the exact-solver sentence of docs/CLASSICAL_EXTENSION.md 8.1 (README, V2_NOTES and the proposal all carry it; the deck did not). From the completeness lens (C4_deck_row_issues, DK17 x2).

Reconciliation of the two earlier proposals: S2 has no entry for line 178. S1 listed it without wording.

Earlier proposals covering this sentence: S1 8.4 (speaker note of slide 6, line 178).

### DK18 · submission/deck/build_deck.js:182-182

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```js
Where classical methods still win
```

Proposed replacement:

```js
Where classical methods win or tie
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:188`: `so the 2-3x advantage over "the best classical method" that the published tables show for these two targets does not survive a Sobol baseline`
- `docs/CLASSICAL_EXTENSION.md:23`: `0.38-1.07x at alpha = 1e-6`

Derivation: No number. 'Still' implied that classical methods lead on a few smooth targets only; with the Stage 1 strongest samplers the classical side is ahead on all five adb-base targets at the published budgets (chart values in DK19) and at parity or ahead on the two other tail targets at alpha = 1e-6 (best classical / IW-IQAE RMSE 0.38-1.07x).

Earlier proposals covering this sentence: none (both earlier lists missed the slide title; S1 8.4 lists the bullets 194-196 and notes 198 of the same slide).

### DK19 · submission/deck/build_deck.js:185-185

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** high

Current (verbatim):

```js
name: "Best classical", labels: ["Both exhausted", "Pr(L > 80m)", "Stop-loss", "Both pay", "Expected loss"], values: [11.7, 4.5, 3.9, 2.8, 0.5]
```

Proposed replacement:

```js
name: "Strongest classical", labels: ["Both exhausted", "Pr(L > 80m)", "Stop-loss", "Both pay", "Expected loss"], values: [0.7, 1.3, 0.8, 1.6, 0.4]
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:48`: `0.0071 [0.0069, 0.0073]`
- `results/classical_extension/tilt_benchmark.md:510`: `loss^2 IS (Sobol): 0.0134`
- `results/classical_extension/tilt_benchmark.md:511`: `loss^2 IS (Sobol): 0.0081`
- `results/classical_extension/tilt_benchmark.md:509`: `brief IS (Sobol): 0.0159`
- `results/classical_extension/tilt_benchmark.md:508`: `brief IS (Sobol): 0.0040`
- `docs/CLASSICAL_EXTENSION.md:437`: `classical set is the brief's Monte Carlo, Sobol and importance sampling plus stratified IS`
- `run_benchmarks_v2.py:144`: `cl["Stratified IS"] = rel_rmse(ests, tr[j])`

Derivation: Values are the lowest RMSE of the eight classical cells (four proposals x {i.i.d., Sobol}) at the v2 budget of each target, adb-base: both exhausted 0.0071 (per-peril tilt, Sobol) -> 0.7; Pr(L > 80m) 0.0134 (loss-squared, Sobol) -> 1.3; stop-loss 0.0081 (loss-squared, Sobol) -> 0.8; both pay 0.0159 (brief, Sobol) -> 1.6; expected loss 0.0040 (brief, Sobol) -> 0.4 (percent, one decimal as the chart's data labels). The old series (11.7, 4.5, 3.9, 2.8, 0.5) was the best of the four classical methods of the published v2 equal-budget table (Monte Carlo, Sobol, importance sampling with the brief's proposal, stratified importance sampling; 40 replications): the 11.7 is the brief's importance sampling on the rare tail, the other four (0.0451, 0.0387, 0.0283, 0.0047) are stratified importance sampling, one of the two baselines the team added, not one of the brief's four.

Reconciliation of the two earlier proposals: S2 proposed only the relabel 'Best v2 classical' and kept 11.7 / 4.5 / 3.9 / 2.8 / 0.5. S1 flagged the data as affected (Section 5.7: Sobol brings the classical side to parity or ahead on the tail targets). Replaced by the Stage 1 best-of-eight values (rule 1).

Earlier proposals covering this sentence: S1 8.4 (chart data, lines 184-185); S2 7 'Other files' build_deck.js:167 and 185.

### DK20 · submission/deck/build_deck.js:191-191

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```js
Relative RMSE at equal budget, adb-base (lower is better)
```

Proposed replacement:

```js
Relative RMSE at equal queries, adb-base (lower is better); IW-IQAE: published, ideal emulation, α = 0.05, 200 runs
```

Evidence:

- `results/v2_results.json:4`: `"reps_quantum": 200`
- `docs/CLASSICAL_EXTENSION.md:5`: `alpha = 0.05 is the published v2 setting`
- `results/classical_extension/tilt_benchmark.md:44`: ``Published = `results/v2_results.json` (40 classical / 200 quantum replications, alpha = 0.05)``
- `docs/CLASSICAL_EXTENSION.md:184`: `0.0152 (0.88x)`
- `docs/CLASSICAL_EXTENSION.md:186`: `0.0215 (0.38x)`
- `results/classical_extension/tilt_benchmark.md:59`: `0.0238 [0.0234, 0.0241]`

Derivation: The IW-IQAE series keeps the published values (1.8, 1.7, 1.9, 2.2, 2.2 = 200 runs, alpha = 0.05, brief's proposal); the only IW-IQAE numbers Stage 1 recomputed are the rare tail and the two tail targets, so the published values stay for all five and are labelled as such. On the three tail targets the Stage 1 alpha = 1e-6, 20,000-run RMSEs are 2.4%, 1.5% and 2.1% (0.0238, 0.0152 and 0.0215; against 1.8%, 1.7% and 1.9% published) and the strongest classical sampler stays ahead of them (0.7%, 1.3%, 0.8%), so the ranking in the chart does not change. Review change (numbers lens): the stop-loss value is 2.1%, not 2.2% (0.021481).

Earlier proposals covering this sentence: none (both earlier lists missed the chart title).

### DK21 · submission/deck/build_deck.js:194-194

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```js
Expected loss: stratified importance sampling 0.5% vs our 2.2% at the same budget
```

Proposed replacement:

```js
Expected loss: Sobol importance sampling is well ahead of our IW-IQAE at equal queries
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:508`: `0.0217 | 0.0047 (Stratified IS)`
- `results/classical_extension/tilt_benchmark.md:508`: `brief IS (Sobol): 0.0040`

Derivation: No number in the bullet (the chart shows 2.2% against 0.4%, DK19). Stage 1 section 5.7: the best classical cell on expected loss is the brief's proposal with Sobol points, 0.0040, against the published stratified IS 0.0047 and IW-IQAE 0.0217 (published, alpha = 0.05, 200 runs, stated in the chart title DK20).

Reconciliation of the two earlier proposals: S2 has no entry for line 194. S1 listed it without wording.

Earlier proposals covering this sentence: S1 8.4 (slide bullets, lines 194-196).

### DK22 · submission/deck/build_deck.js:195-195

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium

Current (verbatim):

```js
Both countries pay (4.4%): close, 2.2% vs 2.8%
```

Proposed replacement:

```js
Both countries pay (4.4%): Sobol importance sampling is also ahead of our IW-IQAE at equal queries
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:509`: `0.0223 | 0.0283 (Stratified IS)`
- `results/classical_extension/tilt_benchmark.md:509`: `brief IS (Sobol): 0.0159`

Derivation: No number added. 'Close' (2.2% vs 2.8%) no longer holds: brief-proposal importance sampling with one scrambled Sobol sequence reaches 0.0159 on this target (tilt_benchmark.md section 9), against 0.0223 published for IW-IQAE.

Reconciliation of the two earlier proposals: S2 has no entry for line 195. S1 listed it without wording.

Earlier proposals covering this sentence: S1 8.4 (slide bullets, lines 194-196).

### DK23 · submission/deck/build_deck.js:196-197

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** high · **Positive finding kept:** tilted-oracle

Current (verbatim):

```js
"The quantum gain concentrates in the rare tail, where the brief locates the bottleneck",
], { x: 6.55, y: 1.35, w: 2.95, h: 3.6, fontSize: 16, objectName: "honesty bullets" });
```

Proposed replacement:

```js
"Rare tail (ideal emulation, α = 10⁻⁶, equal queries): the strongest classical sampler is 2.3–3.6× ahead of IW-IQAE with the brief's proposal; a per-peril-tilted oracle (emulated, not built) would put IW-IQAE 3.8–7.7× ahead of it",
], { x: 6.55, y: 1.35, w: 2.95, h: 3.6, fontSize: 14, objectName: "honesty bullets" });
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:20`: `2.3–3.6× less accurate than the strongest classical sampler`
- `docs/CLASSICAL_EXTENSION.md:20`: `3.8–7.7× more accurate.`
- `docs/CLASSICAL_EXTENSION.md:110`: `| 1.65–6.88× | 0.28–0.44× |`
- `docs/CLASSICAL_EXTENSION.md:112`: `| 18.48–165.67× | 3.81–7.74× |`

Derivation: 2.3-3.6x = 1/0.44 ... 1/0.28 (strongest classical / IW-IQAE with the brief's proposal, alpha = 1e-6, five scenarios; unrounded 2.250-3.572); 3.8-7.7x = per-peril tilt loaded into the weighted oracle, same alpha (emulated, oracle not built; unrounded 3.809-7.745). fontSize 16 -> 14 so the three bullets (13 lines at 14 pt, about 3.3 in) fit the 3.6 in box; at 16 pt they need more than 4 in. Review change (both lenses): the comparator is named as the strongest classical sampler; the 3.8-7.7x is attributed to the per-peril-tilted oracle only.

Reconciliation of the two earlier proposals: S2 proposed 'Rare tail, adb-base: a term-level importance sampler reaches 0.26% vs our 1.8% at the same budget': the level-B sampler (b) next to the v2 IW-IQAE value, which rule 3 forbids (it also mixes model access and the optimistic 200-run value). S1 gave no wording. Replaced by the Stage 1 path-level comparison with the tilted-oracle finding kept (rule 1, rule 3).

Earlier proposals covering this sentence: S1 8.4 (slide bullets, lines 194-196); S2 7 'Other files' build_deck.js:196.

### DK24 · submission/deck/build_deck.js:198-198

**Scope:** two-country-path-level · **Basis:** stage1 · **Consequence:** medium · **Positive finding kept:** tilted-oracle

Current (verbatim):

```js
We report where we lose. Smooth, common targets are well served by stratified importance sampling and Sobol points.
```

Proposed replacement:

```js
We report where we lose. At equal oracle-query budgets on adb-base the strongest path-level classical sampler we evaluated (importance sampling with scrambled Sobol points, proposal chosen per target) is more accurate than IW-IQAE with the brief's proposal on all five targets; the IW-IQAE values are the published ones (ideal emulation, IQAE α = 0.05, 200 runs; queries only, not gates or time; over 20,000 runs the rare-tail RMSE on adb-base is 4.3% at α = 0.05 and 2.4% at α = 10⁻⁶, against the published 1.8%). The published classical values, the best of Monte Carlo, Sobol, importance sampling and stratified importance sampling (40 replications), were 11.7%, 4.5%, 3.9%, 2.8% and 0.5%. On Pr(L > 80m) and the stop-loss the Sobol baseline brings the classical side to parity or ahead of IW-IQAE at α = 10⁻⁶ (20,000 runs per cell; best classical / IW-IQAE RMSE 0.38–1.07× over the four IW-IQAE proposals). On the rare tail, over the five scenarios, IW-IQAE with a per-peril-tilted weighted oracle (emulated; not built or costed) would be 3.8–7.7× more accurate than the strongest classical sampler at α = 10⁻⁶. Details: docs/CLASSICAL_EXTENSION.md.
```

Evidence:

- `results/classical_extension/tilt_benchmark.md:48`: `0.117 (Importance)`
- `results/classical_extension/tilt_benchmark.md:510`: `0.0451 (Stratified IS)`
- `results/classical_extension/tilt_benchmark.md:511`: `0.0387 (Stratified IS)`
- `results/classical_extension/tilt_benchmark.md:509`: `0.0283 (Stratified IS)`
- `results/classical_extension/tilt_benchmark.md:508`: `0.0047 (Stratified IS)`
- `docs/CLASSICAL_EXTENSION.md:23`: `0.38-1.07x at alpha = 1e-6`
- `docs/CLASSICAL_EXTENSION.md:20`: `3.8–7.7× more accurate.`
- `results/v2_results.json:4`: `"reps_quantum": 200`
- `results/classical_extension/tilt_benchmark.md:44`: `40 classical / 200 quantum replications`
- `docs/CLASSICAL_EXTENSION.md:94`: `| adb-base | 0.0180 | 0.0433 (0.0104; 14)`
- `docs/CLASSICAL_EXTENSION.md:94`: `| 0.0238 (0.0128; 0) |`

Derivation: The five old chart values (11.7, 4.5, 3.9, 2.8, 0.5 %) are the best-of-four classical RMSEs of the published v2 table (Monte Carlo, Sobol, importance sampling with the brief's proposal, stratified importance sampling; 40 replications; v2_results.json equal_budget_all_scenarios: Importance for both exhausted, Stratified IS for the other four), not the brief's four baselines, because stratified importance sampling is an added baseline; 0.38-1.07x is the Summary-6 / section 5.7 range of best-classical / IW-IQAE RMSE on the two other tail targets at alpha = 1e-6 over the four IW-IQAE proposals (values 0.38, 0.50, 0.65, 1.06 and 0.48, 0.88, 1.00, 1.07 in tilt_benchmark.md section 9; recomputed 0.379-1.068); 3.8-7.7x as DK02 (a range over the five scenarios, 3.809-7.745; adb-base alone is 4.06x). The alpha = 1e-6 values are the 20,000-run Stage 1 cells, in contrast to the published 200-run values named earlier. Review changes: (both lenses) the old values are the best of the four methods of the published table, not the brief's four baselines, and are stated directly; 'the four IW-IQAE proposals'; (numbers lens) '(20,000 runs per cell)' and 'over the five scenarios'. Final editor (consistency pass): 'alpha' written as 'α' (the deck's own slide text, line 263, uses α; speaker notes and alt text now agree); first mention now 'the strongest path-level classical sampler we evaluated' (same name as DK02, DK17 and the proposal); added the reconciliation of the slide-7 bars (published 200-run values, 1.8% on the rare tail) with the 2.4% of the slide-6 table (same cell, 20,000 runs, alpha = 1e-6) and the 4.3% at alpha = 0.05: 0.0433, 0.02378 and 0.01797 recomputed from tilt_benchmark.json. From the completeness lens (C4_deck_row_issues, DK24/DK20).

Reconciliation of the two earlier proposals: S2 has no entry for line 198. S1 listed it without wording.

Earlier proposals covering this sentence: S1 8.4 (speaker note of slide 7, line 198).

### NEW-C4-03 · submission/deck/build_deck.js:206-206

**Scope:** other · **Basis:** stage1 · **Consequence:** low

Current (verbatim):

```js
importance-weighted oracle
```

Proposed replacement:

```js
importance-weighted oracle (loss² proposal, the only one built)
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:41`: `is the only proposal whose importance-weighted oracle has been built and costed (52 qubits; 24,545 CX for A and 55,288 CX for Q`
- `docs/CLASSICAL_EXTENSION.md:273`: `the only weighted oracle built and costed is for the loss² proposal (52 qubits`
- `docs/V2_NOTES.md:91`: `| A, importance-weighted | 52 | 24,545 |`

Derivation: No number. The 52-qubit weighted oracle of the card (A: 24,545 CX, Q: 55,288 CX) is built for the loss² proposal only; the brief's proposal, which the IW-IQAE column of slide 6 uses (DK09-DK15), and the tilted proposals are emulated but not built or costed (Stage 1 Summary 6, Limitation 1). The label fits two lines at 13 pt in the 2.55 in label box (measured 4.64 in of text, as the other card labels of DK25-DK27).

Reconciliation of the two earlier proposals: The drafter's unchanged entry 202-206 calls the card consistent with Stage 1 ('only for the loss-squared proposal') and adds no wording; the scope is stated only in speaker notes (DK02, DK07, DK17) and in DK06's card label. No Stage 2 entry.

Earlier proposals covering this sentence: completeness lens.

### DK25 · submission/deck/build_deck.js:207-207

**Scope:** other · **Basis:** none · **Consequence:** low

Current (verbatim):

```js
queries to ~2% error: weighted vs plain
```

Proposed replacement:

```js
queries to ~2% error (ideal, α = 0.05): weighted vs plain
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:579`: `200-run values at alpha = 0.05`
- `results/v2_results.json:1493`: `"calls": 204059.5,`
- `results/v2_results.json:1657`: `"calls": 63417.0,`
- `docs/CLASSICAL_EXTENSION.md:5`: `alpha = 0.05 is the published v2 setting`

Derivation: Numbers unchanged (63,417 calls for IW-IQAE loss-squared at RMSE 1.4%; 204,059 for plain IQAE at 2.0%; v2_results.json quantum_base, both exhausted, target_rel 0.1). Adds the scope Stage 1 asks for the same table in V2_NOTES: ideal emulation, alpha = 0.05, 200 runs (the full wording is in the notes row DK28). 'ideal' is the short form of 'ideal (noiseless) emulation' so the label keeps two lines at 13 pt.

Earlier proposals covering this sentence: none (S1 8.4 names docs/V2_NOTES.md 99-110 and proposal Table 8, i.e. the source of this card, but not the deck).

### DK26 · submission/deck/build_deck.js:208-208

**Scope:** other · **Basis:** none · **Consequence:** low

Current (verbatim):

```js
longest Grover power: weighted vs plain
```

Proposed replacement:

```js
longest Grover power (ideal, α = 0.05): weighted vs plain
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:579`: `200-run values at alpha = 0.05`
- `results/v2_results.json:1494`: `"max_k": 1331,`
- `results/v2_results.json:1658`: `"max_k": 334,`

Derivation: Numbers unchanged (334 and 1,331 are the max_k of the same two runs as DK25). Scope added as in DK25.

Earlier proposals covering this sentence: none (same source as DK25).

### DK27 · submission/deck/build_deck.js:209-209

**Scope:** other · **Basis:** none · **Consequence:** low

Current (verbatim):

```js
T gates: weighted (QROM, projected) vs plain
```

Proposed replacement:

```js
T gates (ideal, α = 0.05): weighted (QROM, projected) vs plain
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:579`: `200-run values at alpha = 0.05`
- `docs/V2_NOTES.md:102`: `4.1e9 with QROM`

Derivation: Numbers unchanged (4.1e9 projected with QROM at 1.4% error vs 4.2e9 for plain QAE at 2.0%). Scope added as in DK25; the 'projected, not built' label of the existing text is kept.

Earlier proposals covering this sentence: none (same source as DK25).

### DK28 · submission/deck/build_deck.js:222-222

**Scope:** other · **Basis:** none · **Consequence:** low

Current (verbatim):

```js
T-counts use Ross-Selinger synthesis; the QROM line is a projection, not built.
```

Proposed replacement:

```js
T-counts use Ross-Selinger synthesis; the QROM line is a projection, not built. The query counts, longest Grover powers and T-count totals are ideal (noiseless) emulation of the rare-tail runs at IQAE α = 0.05, published values from 200 runs per setting (for IW-IQAE with the loss-squared proposal the 20,000-run RMSE at that α is 2.5% at 59k queries, against 1.4% at 63k queries published, because of a heavy tail of rare large errors; plain IQAE was not re-measured); they are counts of oracle queries and gates, not run times, and carry no classical comparison (docs/CLASSICAL_EXTENSION.md).
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:579`: `200-run values at alpha = 0.05`
- `docs/CLASSICAL_EXTENSION.md:462`: `the 20,000-run RMSE at that alpha is higher because of a heavy tail of rare large errors`
- `docs/CLASSICAL_EXTENSION.md:5`: `alpha = 0.05 is the published v2 setting`
- `results/v2_results.json:4`: `"reps_quantum": 200`
- `docs/CLASSICAL_EXTENSION.md:94`: `0.0246 (0.0067; 8)`
- `results/classical_extension/tilt_benchmark.md:64`: `58,981 (1.01x M) | 0.0246 [0.0214, 0.0280]`
- `results/v2_results.json:1657`: `"calls": 63417.0,`
- `results/v2_results.json:1659`: `"rmse": 0.013966052937363192,`
- `docs/CLASSICAL_EXTENSION.md:538`: `plain IQAE was not re-measured here`

Derivation: Full-length scope sentence for the three card labels (DK25-27). The 20,000-run remark follows Stage 1's wording for the same V2_NOTES table (section 8.2, 'Plain IQAE versus IW-IQAE(loss2) table'). Review change (both lenses): the heavy-tail remark is limited to IW-IQAE (measured: loss² proposal, adb-base, alpha = 0.05, 20,000 runs: RMSE 0.0246 at 58,981 mean calls, against the published 0.01397 at 63,417 calls); plain IQAE (the 204k-call, 2.0% card) was not re-measured (docs/CLASSICAL_EXTENSION.md section 8.3, risk table). Final editor (consistency pass): 'alpha' written as 'α' (the deck's own slide text, line 263, uses α; speaker notes and alt text now agree); 'loss²' -> 'loss-squared' (the deck's speaker notes write 'loss-squared', e.g. line 159 and DK02, DK07, DK17; on-slide text writes 'loss²').

Earlier proposals covering this sentence: none (S1 8.2 gives the wording for the V2_NOTES table at line 99; the deck notes were not listed).

### DK29 · submission/deck/build_deck.js:228-228

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium

Current (verbatim):

```js
s.addImage({ path: path.join(REPO, "results/scaling.png"), x: 0.5, y: 1.3, w: 5.4, h: 3.4, altText: "Scaling results", objectName: "scaling chart" });
```

Proposed replacement:

```js
s.addImage({ path: path.join(REPO, "results/classical_extension/scaling_is_budget.png"), x: 0.5, y: 1.3, w: 5.4, h: 3.4, altText: "Queries for 10% relative RMSE on P(all n bonds exhausted), n = 2 to 20: plain Monte Carlo, conditional Monte Carlo, ideal-emulated IQAE at α = 0.05 and 10⁻⁶, and importance samplers", objectName: "scaling chart" });
```

Evidence:

- `docs/SCALING_IS.md:345`: `![Queries needed for 10% relative RMSE on P(all n bonds exhausted)](../results/classical_extension/scaling_is_budget.png)`

Derivation: No number. scaling_is_budget.png (1462 x 918 px, ratio 1.59) matches the 5.4 x 3.4 in box (1.59); the old results/scaling.png (2 x 2 panels, ratio 1.49) showed only plain Monte Carlo against IQAE in its budget panel. The new figure carries its own footnote (exact-variance budgets; ideal noiseless emulation, oracle-assisted calibration; exact DP at most about 2.5 ms). The probability and oracle-size panels of the old figure are covered by the text items 1 and 2. Its curves are plain Monte Carlo, conditional Monte Carlo (d), IQAE at alpha = 0.05 and 1e-6 (interpolated budgets, emulated) and the importance samplers (b), (c') and (c); the exact DP appears only in the footnote. Review change (both lenses): the alt text no longer lists the exact DP as plotted and lists conditional Monte Carlo and the latent-factor samplers. Final editor (consistency pass): 'alpha' written as 'α' (the deck's own slide text, line 263, uses α; speaker notes and alt text now agree).

Earlier proposals covering this sentence: S2 7 'Other files' build_deck.js:228.

### DK30 · submission/deck/build_deck.js:233-233

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** high · **Positive finding kept:** crossover

Current (verbatim):

```js
["Cost at n\u00a0=\u00a020", "10% error: 3.1e11 MC samples vs 8.5e6 QAE calls"]
```

Proposed replacement:

```js
["Queries at n\u00a0=\u00a020", "10% error: plain MC 3.1e11; ideal IQAE (term-level oracle, α = 0.05) 8.5e6; importance sampling 2.6e3. Ideal IQAE would lead only below about 0.003% error"]
```

Evidence:

- `results/scaling.json:996`: `"mc_samples": 310982957706.877`
- `results/scaling.json:997`: `"qae_calls": 8453585.351919632`
- `results/classical_extension/scaling_is.md:29`: `**2,578**`
- `docs/SCALING_IS.md:594`: `One basis per ratio`
- `docs/SCALING_IS.md:595`: ``the committed IQAE calls (`results/scaling.json`: team rule, α = 0.05)``
- `docs/SCALING_IS.md:57`: `so ideal IQAE overtakes at`
- `docs/SCALING_IS.md:58`: `below 0.0024–0.012% on "all exhausted"`
- `results/classical_extension/scaling_crossover.json:862`: `"eps_star_percent": 0.0029000170960461606,`
- `results/classical_extension/scaling_crossover.json:889`: `"eps_star_percent": 0.0024363806096014185,`
- `docs/SCALING_IS.md:561`: `crossover precision ε* = relvar / (0.1 × IQAE budget at 10%)`

Derivation: 3.1e11 = plain MC budget (1-a)/(0.01a) at n = 20, a = 3.22e-10; 8.5e6 = committed IQAE calls (results/scaling.json, team rule, alpha = 0.05); 2.6e3 = 2,578, exact-variance budget of the primitive-variable importance sampler (b). One basis only: committed IQAE calls against exact-variance classical budgets (docs/SCALING_IS.md section 7). The crossover on the slide is for n = 20 on that same basis: eps* = 0.1 x 2,578 / 8,453,585 = 0.0030% (formula of docs/SCALING_IS.md section 6 item 8), i.e. about 0.003%; the interpolated cells of scaling_crossover.json agree for alpha = 0.05 (0.0029%, IQAE budget 8.89e6) and give 0.0024% for alpha = 1e-6 (1.06e7). The range over n = 2..20 (0.0024-0.0119%, interpolated, both alpha) stays in the notes (DK32). The item is six lines at 14 pt (DK31), bottom at y = 4.99 before the footer at 5.2 (PIL, Calibri, 2.65 in box). The precision is the 10% relative RMSE of the label 'Queries ... 10% error'; 'term-level oracle' is Stage 2's label for the oracle that loads the latent law and the per-country conditional laws (the full label, oracle-assisted calibration and oracle built only for P(all n exhausted), is in the notes row DK32). Review change (both lenses): the crossover is put on the slide as a number for n = 20, because the positive finding was otherwise reachable only in the speaker notes.

Reconciliation of the two earlier proposals: S2 proposed '10% error: 3.1e11 MC samples, 8.5e6 QAE calls, about 2,600 importance-sampling samples; exact DP about 2.5 ms' with no ideal-emulation / alpha statement; 'QAE calls' also drops 'ideal'. Rule 4 adds the scope; the DP time moves to the notes for space and the crossover statement (positive finding) is added.

Earlier proposals covering this sentence: S2 7 'Other files' build_deck.js:233.

### DK31 · submission/deck/build_deck.js:239-239

**Scope:** other · **Basis:** none · **Consequence:** low

Current (verbatim):

```js
h: 1.0, fontSize: 16, objectName: "scale text "
```

Proposed replacement:

```js
h: 1.0, fontSize: 14, objectName: "scale text "
```

Evidence:

- (no number in the replacement needs a source)

Derivation: Layout only. The third item (DK30, now with the crossover sentence) grows from 3 to 6 lines: 1.42 in at 14 pt (bottom at y = 4.99) against 7 lines and 1.90 in at 16 pt (bottom at 5.47, past the footer at 5.2); PIL, Calibri, 2.65 in text box. Items 1 and 2 stay at 2-3 lines (0.47-0.71 in at 14 pt). Skip this row if the extra margin is not needed.

Earlier proposals covering this sentence: none.

### DK32 · submission/deck/build_deck.js:242-242

**Scope:** scaling-study · **Basis:** stage2 · **Consequence:** medium · **Positive finding kept:** crossover

Current (verbatim):

```js
The all-exhausted tail falls from 3.2e-5 to 3.2e-10 by n = 20, where Monte Carlo needs about 37,000 times more samples than QAE needs oracle calls. Honest boundary: for one factor, classical conditional calculation is also exact; quantum matters for many-factor or data-driven dependence.
```

Proposed replacement:

```js
The all-exhausted tail falls from 3.2e-5 to 3.2e-10 by n = 20, where plain Monte Carlo needs about 37,000 times more samples than ideal-emulated IQAE with the term-level oracle needs oracle calls (committed team-rule calls, IQAE α = 0.05, queries only, 10% relative RMSE; the oracle is built only for this target and the calibration is oracle-assisted). That ratio shows how weak plain Monte Carlo is for a rare tail, not an advantage over the best classical method: an importance sampler on the model's primitive variables needs about 2,600 samples, about 3,300 times fewer queries than those committed IQAE calls, and the exact conditional calculation takes about 2.5 ms. Honest boundary: for one factor classical calculation is exact and, on this target, importance sampling needs fewer queries than IQAE at every n tested (2 to 20, 10% relative RMSE); ideal IQAE would overtake it only below 0.0024–0.012% relative RMSE (interpolated IQAE calls, both α). Whether quantum helps for many-factor or data-driven dependence has to be shown against importance sampling. IW-IQAE, the importance-weighted variant, was not evaluated for n > 2. Details: docs/SCALING_IS.md.
```

Evidence:

- `results/scaling.json:998`: `"ratio_mc_over_qae": 36787.10804478473`
- `results/scaling.json:997`: `"qae_calls": 8453585.351919632`
- `results/classical_extension/scaling_is.md:29`: `**2,578**`
- `results/classical_extension/scaling_is.md:646`: `| 20 | 2.12 |`
- `docs/SCALING_IS.md:563`: `0.0024–0.012% on "all exhausted";`
- `docs/SCALING_IS.md:32`: `Every importance sampler needs fewer queries than IQAE at every n`
- `docs/SCALING_IS.md:544`: `**The oracle exists for one target only.** The quantum columns`
- `docs/SCALING_IS.md:594`: `One basis per ratio`
- `docs/SCALING_IS.md:595`: ``the committed IQAE calls (`results/scaling.json`: team rule, α = 0.05)``
- `results/classical_extension/scaling_crossover.json:30`: `"min_percent": 0.0024363806096014185,`
- `results/classical_extension/scaling_crossover.json:36`: `"max_percent": 0.011913931331549962,`
- `docs/SCALING_IS.md:25`: `| 2 | 3.2e-5 | 3.2e6 |`
- `docs/SCALING_IS.md:27`: `| 20 | 3.2e-10 | 3.1e11 |`
- `docs/SCALING_IS.md:911`: `IW-QAE, the quantum counterpart of importance sampling, was not evaluated for n > 2.`
- `docs/SCALING_IS.md:449`: `1.2 ms at n = 10, 2.5 ms at n = 20`

Derivation: 37,000 = 36,787 = 3.11e11 / 8.4536e6 (committed). 3,300 = 8.4536e6 / 2,578 = 3,279 (same committed basis; docs/SCALING_IS.md section 7 items 1 and 4 give about 3,300x at n = 20). 2,600 = 2,578. About 2.5 ms = DP median at n = 20 re-measured on an idle machine (regeneration_check.json; the committed run, made while another benchmark was running, gave 2.12 ms). Crossover 0.002-0.012%: Summary and section 6 item 8 agree (interpolated IQAE calls, both alpha, best genuine sampler (b)); recomputed from scaling_crossover.json as 0.1 x BB budget / IQAE budget, the range over n = 2..20 and both alpha is 0.0024-0.0119%, quoted as 0.002-0.012% like the Stage 2 text. The 0.4-4% wording of the SCALING.md:76 proposal is on the owner's list of wrong figures and is not used. Ratio sentences and the crossover sentence each use one basis and name it (committed team-rule calls; interpolated calls, both alpha). Review changes: (rules lens) the 3,300x ratio names its basis; (numbers lens) 'on this target' moved to the first clause, where the sentence names the all-exhausted tail. Final editor (consistency pass): crossover for 'all exhausted' written 0.0024-0.012% (was 0.002-0.012%): same two-significant-figure rounding as PB24 and scaling_crossover.json (0.0024364-0.0119139%); 'alpha' written as 'α' (the deck's own slide text, line 263, uses α; speaker notes and alt text now agree); added the Stage 2 limitation that IW-QAE was not evaluated for n > 2 (no IW-IQAE figure is placed next to the primitive-variable sampler); same point as NEW-C3-02 in the proposal. From the completeness lens (C4_deck_row_issues, DK32/DK30).

Reconciliation of the two earlier proposals: S2's replacement gives the ratio without ideal-emulation / alpha / query scope and says 'importance sampling beats QAE at every n we tested'; it has no crossover statement. Kept S2's scaling findings, added the scope required by rule 4, the oracle-built-only-for-one-target label and the crossover (Stage 2 limitation) with its own basis.

Earlier proposals covering this sentence: S2 7 'Other files' build_deck.js:242.

### DK33 · submission/deck/build_deck.js:310-310

**Scope:** provenance · **Basis:** stage1+stage2-separate · **Consequence:** low

Current (verbatim):

```js
All results reproduce with run_benchmarks_v2.py, make_plots_v2.py and resources/build_circuits.py; seed 2026.
```

Proposed replacement:

```js
The v2 results, plots and resource estimate reproduce with run_benchmarks_v2.py, make_plots_v2.py and resources/build_circuits.py (seed 2026), and the scaling study with run_scaling.py (re-run and checked by analysis/reproduce_scaling.py). The classical-extension results reproduce with analysis/benchmark_tilt.py (about 34 minutes on 14 worker processes; Python 3.11.9, NumPy 2.4.6, SciPy 1.17.1) and analysis/benchmark_scaling_is.py (about 1.5 minutes on 8 processes), with the seeds recorded in results/classical_extension/*.json (SeedSequence entropies 20261125 and 20261128).
```

Evidence:

- `docs/CLASSICAL_EXTENSION.md:365`: `(32 logical cores; about 29 min)`
- `results/classical_extension/tilt_benchmark.md:7`: `python 3.11.9, numpy 2.4.6, scipy 1.17.1`
- `results/classical_extension/tilt_benchmark.json:17`: `"workers": 14,`
- `docs/CLASSICAL_EXTENSION.md:49`: `` `SeedSequence([20261125, ...])` for tuning ``
- `docs/SCALING_IS.md:4`: `(91 s with 8 processes on an idle machine)`
- `docs/SCALING_IS.md:337`: `` `SeedSequence(20261125, spawn_key=(domain, fixed ids...))` ``
- `README.md:71`: `python run_scaling.py`
- `docs/SCALING_IS.md:69`: `` `run_scaling.py` re-run in a throwaway copy extracted from git HEAD ``
- `results/classical_extension/regeneration_check.json:531`: `"runtime_seconds": 2036.1`
- `results/classical_extension/regeneration_check.json:46`: `"runtime_seconds": 90.9`

Derivation: 'All results ... seed 2026' no longer holds: the Stage 1 benchmark uses SeedSequence entropies 20261125 (tuning) and 20261128 (evaluation), the Stage 2 benchmark SeedSequence(20261125, spawn_key=...), neither the legacy seed 2026. Timings are written as the earlier docs do ('about 34 minutes', 'about 1.5 minutes'); they are re-measured later and substituted. Versions and worker counts are the metadata recorded in tilt_benchmark.json / scaling_is.json. Final editor (consistency pass): named the script of the scaling study (slide 9 quotes it; the old sentence said 'all results' and the narrowed sentence left slide 9 without a script). From the completeness lens (C4_deck_row_issues, DK33).

Reconciliation of the two earlier proposals: S1 proposes adding the 29-minute run and the seeds to the proposal and README; the deck note is the same kind of sentence. S2 gives only 'about 1.5 minutes with 8 processes' in its header. Both are combined without conflict.

Earlier proposals covering this sentence: S1 8.3 'Further sentences' lines 299 and 154 and 8.1 provenance (README line 74, 88-95); S2 7 has no provenance entry.
<!-- rows:end -->

## 6. Where the two positive findings appear

Both findings are carried inside the rewritten sentences, each with its caveat in place.

* **The tilted-oracle emulation** (21 rows): ideal IW-IQAE at IQAE alpha = 1e-6 would be 1.1-2.7x (single tilt) or 3.8-7.7x (per-peril tilt) more accurate than the strongest path-level classical sampler we evaluated, per oracle query; emulated, the tilted weighted oracle is not built or costed (7-8 register bits); at alpha = 0.05 the classical sampler is ahead on RMSE (0.15-0.58x and 0.37-0.88x, from rare large errors) while IW-IQAE has the lower median error. Rows: `README.md` RM02; `V2_NOTES.md` V2-04, V2-07, V2-08, V2-15; `SCALING.md` SC-13; `OFFICIAL_BENCHMARK.md` OB-05; `proposal.html` PA-03, PB03, PB08, PB09, PB28, PC04, PC11, PC12; `build_deck.js` DK02, DK07, DK15, DK17, DK23, DK24.
* **The crossover precisions** (19 rows): ideal IQAE would overtake importance sampling only below about 0.0024-0.012% relative RMSE on "all exhausted", 0.012-0.26% on "at least 2" and 0.25-3.4% on the loss target (interpolated IQAE budgets at both alpha, best genuine sampler; ideal emulation, query counts; `results/classical_extension/scaling_crossover.json`). Rows: `README.md` RM05; `V2_NOTES.md` V2-17; `SCALING.md` SC-03, SC-07, SC-08, SC-09, SC-12; `OFFICIAL_BENCHMARK.md` OB-05; `proposal.html` PA-14, PB21, PB24, PB27, PC06, PC08, PC11; `build_deck.js` NEW-C4-01, DK04, DK30, DK32.

## 7. Sentences considered and left unchanged

<!-- unchanged:begin -->
| File : lines | Text starts with | Why it is left unchanged |
|---|---|---|
| README.md : 1-1 | # Qubit Happens: importance-weighted amplitude estimation for the rare joint tai | Title: names the method, makes no comparative claim. |
| README.md : 105-105 | ## Version history in this repo | (completeness lens) Heading only; the bullets are covered by NEW-C1-02 (v1), RM14 (v2) and RM15 (official entry). |
| README.md : 11-13 | > **Status.** Everything here runs on a CPU. **No quantum hardware was used.** Q | Status block: already states CPU only, no quantum hardware, ideal circuits and costs counted in oracle queries, which is what the extension requires; it contains no accuracy number, and the rewritten bullets state alpha themselves. |
| README.md : 116-123 | ## Phase 2 plan (summary)  1. Build a unary-iteration QROM for the weight lookup | Phase 2 plan: a plan, no advantage claim; Stage 2's multi-factor caveat (a quantum advantage there must be shown against importance sampling) is compatible with item 3; the rewritten scaling bullet states that its findings are for the single-factor model. Optional consistency edit (not a row): item 3 reads like the open item that V2-17 rewrites in V2_NOTES (the single-factor study to n = 20 exists and the exact DP needs no tensor train there). |
| README.md : 116-123 | ## Phase 2 plan (summary) | (completeness lens) A plan, not a claim, and the drafter's unchanged reason holds. Item 3 ('Scale to n >= 5 countries ... tensor-train references') now reads like the open item that V2-17 rewrites in V2_NOTES (the single-factor study to n = 20 exists and the exact DP needs no tensor train there); it makes no advantage claim, so it is not a required row. An optional consistency edit would borrow V2-17's last sentence (multi-factor dependence, compared against importance sampling). |
| README.md : 125-130 | ## AI-use disclosure  The code, benchmark harnesses, documentation and submissio | AI-use disclosure: general statement stays true for the extension (also produced with Claude Code); the specific model names and review-agent use are disclosed in docs/CLASSICAL_EXTENSION.md section 10 and docs/SCALING_IS.md. |
| README.md : 125-130 | ## AI-use disclosure | (completeness lens) Agree with the unchanged reason: the README statement is general ('code, benchmark harnesses, documentation and submission materials') and stays true for the extension, unlike V2_NOTES 153-154, which is specific to the v2 code and is therefore extended by V2-18. |
| README.md : 15-15 | ## Headline results | (completeness lens) Heading only; the bullets under it are covered (RM01-RM06, and the official bullet, see the dispute above). The words 'Headline results' make no comparative claim. |
| README.md : 17-24 | * **Official benchmark entry** ([docs/OFFICIAL_BENCHMARK.md](docs/OFFICIAL_BENCH | Official-entry bullet: a result of the official evaluator, outside the extension; it says 'simulated' circuits, compares run time with the official exact solver (ratio above 1) and states 'No speed-up is claimed'; the alpha = 1e-6 choice is documented in docs/OFFICIAL_BENCHMARK.md. Lines 22-23 (worst normalised RMSE 0.10; run-time ratios 1.6x and 4.2x) are covered by row NEW-C1-01 (rule 4: ideal emulation and alpha next to the quantum numbers). |
| README.md : 25-25 | * The exact reference model **reproduces all 25 values of the brief's Table 5**. | Claim still true and now pinned at the printed precision by tests/test_reference.py (25 values) and to 1e-12 by tests/test_tilt.py against the official solver's values; the 'Table 5' name matches tests/test_reference.py and jointloss/scaling.py (only proposal.html says 'Table 7', which is not a README matter). |
| README.md : 3-4 | **ADB Quantum Innovation Challenge 2026, Phase 1 lightweight prototype** · Team  | Team and challenge identification; not a claim. |
| README.md : 40-43 | ## Repository structure | (completeness lens) Heading and table header/separator rows; no claim. The table rows are covered by RM07-RM09 and the unchanged entries. |
| README.md : 44-51 | \| `jointloss/model.py` \| Exact reference model (brief steps 1-8): compound-Poiss | File-table rows for model, baselines, QAE/IQAE/weighted code, scaling, resources and v1: accurate descriptions of unchanged files (the baselines row says 'the brief's classical baselines', which stays true). |
| README.md : 53-54 | \| `team_solver.py`, `jointloss/official.py` \| **Official benchmark entry**: `qjl | File-table rows for the official entry and its test (16 checks, unchanged by the extension). |
| README.md : 56-57 | \| `docs/OFFICIAL_BENCHMARK.md` \| Official-benchmark method, verification, result | File-table rows for the official-benchmark and V2 notes: unchanged files. |
| README.md : 59-59 | \| `submission/` \| Technical proposal PDF and presentation deck (with their sourc | Submission folder row: unchanged. |
| README.md : 6-9 | Joint-loss modelling for the Kyrgyz Republic / Tajikistan Disaster Relief Bond b | Scope paragraph (brief, model, official package and tracks); no quantum-versus-classical claim and no number affected by the extension. |
| README.md : 61-61 | ## Setup and execution | (completeness lens) Heading; the commands under it are covered (RM10, unchanged 63-70 and 77-85). |
| README.md : 63-70 | ```bash python -m venv .venv && source .venv/bin/activate      # optional pip in | Setup commands for the v1, v2 and resource runs: unchanged; the extension commands are added after run_scaling.py (RM10). |
| README.md : 72-72 | ``` | (completeness lens) Closing code fence of the setup block; RM10 inserts its lines before it. |
| README.md : 77-85 | **Official benchmark entry.** It needs the official package, which is not redist | Official-entry run instructions: unchanged by the extension (the pytest line also runs the extension tests, which need no QJLB_ROOT). |
| README.md : 87-87 | ## Hardware and simulator details | (completeness lens) Heading only; its bullets are covered by RM12, RM13 and the unchanged entries. |
| README.md : 92-92 | * **Software as run:** | (completeness lens) List label only; the nested bullets are covered by RM13 and the unchanged entry 93-93. |
| README.md : 93-93 |   * v1: Python 3.12.3, NumPy 2.5.4, SciPy 1.18.1, Matplotlib 3.11.2. | v1 software stack: unchanged. |
| README.md : 96-103 | * **Simulators:**   * Our own NumPy statevector check (2²¹×2 amplitudes) of the  | Simulator list: the extension reuses the same measurement-statistics emulation of IQAE (jointloss.iqae); its classical estimators are NumPy/SciPy code, so nothing is contradicted. |
| docs/V2_NOTES.md : 1-1 | # v2: Iterative QAE, importance-weighted QAE, and a gate-level resource estimate | Title; no claim. |
| docs/V2_NOTES.md : 10-10 | \| `jointloss/iqae.py` \| Iterative QAE (Grinko et al. 2021): confidence intervals, no aliasing plateau \| | (completeness lens) 'No aliasing plateau' compares IQAE with MLAE's systematic 15% floor. Plain IQAE reaches 2.0% at 2.0e5 calls in the v2 run (200 runs, alpha = 0.05; the extension did not re-run plain IQAE, see V2-03) and Stage 1 finds the IW-IQAE RMSE still falling with the budget (section 7 item 3, per-peril tilt sweep: calls^-1.06 at alpha = 1e-6; calls^-0.50 at alpha = 0.05, where rare large errors inflate the RMSE and the median keeps its slope). The rare wrong-alias runs at alpha = 0.05 are heavy-tail errors, not a floor, and are covered by V2-11. Agree with the unchanged reason. |
| docs/V2_NOTES.md : 105-107 | * **Per gate, the weight lookup is the lever.** As built, each log-weight lookup | As-built lookup cost and the QROM projection: gate-level statements. The changed part of the bullet is V2-14. |
| docs/V2_NOTES.md : 111-113 | * **Reflection cost.** Q is 7.6× A because the 39-qubit zero-reflection is synth | Gate-level statement; unaffected. |
| docs/V2_NOTES.md : 114-116 | * **Near-term hardware.** At a two-qubit error of 1e-3, a circuit fidelity of 0. | NISQ fidelity arithmetic (690 CX budget against 850 CX for the plain A); unaffected. The changed sentence of the bullet is V2-15. |
| docs/V2_NOTES.md : 118-126 | * **Error mitigation** (for the small-k demonstrations planned in Phase 2): read | Plans and qualitative advice (error mitigation, hardware modality); no number or comparison affected. |
| docs/V2_NOTES.md : 118-126 | * **Error mitigation** (for the small-k demonstrations planned in Phase 2) | (completeness lens) Plans and hardware-modality advice; 'the fault-tolerant target' names the machine class for Phase 2 and makes no advantage claim. |
| docs/V2_NOTES.md : 128-128 | ## 3. Reproduce | Heading. |
| docs/V2_NOTES.md : 13-14 | \| `make_plots_v2.py` \| `results/v2_error_vs_budget.png` (all five targets) \| \| ` | File descriptions (plot, circuit builder); no comparative claim or number. The plot's contents are qualified in V2-11. |
| docs/V2_NOTES.md : 130-135 | ```bash pip install -r requirements.txt qiskit==2.6.2 python run_benchmarks_v2.p | v2 commands unchanged; the extension's commands are described in V2-16 rather than mixed into the v2 block. |
| docs/V2_NOTES.md : 139-139 | ## 4. Open items for the Phase 2 plan | Heading. |
| docs/V2_NOTES.md : 141-144 | 1. Build the unary-iteration QROM and ancilla-assisted reflection; re-cost with  | Open items 1 and 2: not affected (Stage 1 also states that the weighted encoding of expectation targets is not costed). |
| docs/V2_NOTES.md : 148-149 | 4. The official benchmark package is now covered by a separate quantum-simulator | Pointer to the official-benchmark entry; unaffected. |
| docs/V2_NOTES.md : 151-151 | ## AI-use disclosure | Heading. |
| docs/V2_NOTES.md : 17-17 | ## 1. Accuracy per query (evaluation criterion 1) | Heading; 'accuracy per query' is the name of the evaluation criterion. |
| docs/V2_NOTES.md : 19-20 | **IQAE** replaces the fixed-schedule MLAE. MLAE's error stalled near 15% on the  | First two sentences of the IQAE paragraph: the Phase 1 MLAE plateau (near 15%); no comparison with a classical method and MLAE has no IQAE alpha. The changed sentence of the paragraph is V2-03. |
| docs/V2_NOTES.md : 24-27 | **IW-IQAE.** For a rare target the amplitude a is tiny and QAE's relative error  | Method derivation of the gain over plain QAE; no classical comparison. V2-04 states that the gain is over plain QAE per oracle query. |
| docs/V2_NOTES.md : 29-32 | * **Unbiased by construction.** Rounding the log-weights to a fixed-point regist | Refers to the v2 proposals (brief, loss^2: 6-bit register, bias zero to 1e-13); Stage 1 asserts \|bias_rel\| < 1e-9 for all four proposals, and the 7-8 bit registers of the tilted proposals are stated in V2-04. Not contradicted. |
| docs/V2_NOTES.md : 3-6 | This extends the Phase 1 prototype. The exact model (`jointloss/model.py`), the  | File-level scope statement: correct (ideal circuits, not hardware) and number-free. Every replacement restates ideal emulation, oracle queries and the IQAE alpha itself, so none relies on it. |
| docs/V2_NOTES.md : 36-40 | * **Two negative results** that shaped the design: stratifying by which years pa | Structural statements consistent with docs/CLASSICAL_EXTENSION.md section 5.1 (the quantum gain depends on the worst-case weight, the classical variance on the average); no number or comparison affected. |
| docs/V2_NOTES.md : 46-46 | \|---\|---\|---\|---\|---\| | Separator row of the equal-budget table (five columns, unchanged). |
| docs/V2_NOTES.md : 47-55 | \| adb-base \| both bonds exhausted \| 58k \| **0.018** \| 0.117 (IS) \| \| adb-indepen | Nine data rows of the equal-budget table: published v2 values kept as published (IW-IQAE 200 runs at alpha = 0.05; classical 40 replications). Their scope is carried by the header (V2-06), the lead-in (V2-05) and the note (V2-07); bold marks the lowest value among the methods shown only. |
| docs/V2_NOTES.md : 47-55 | \| adb-base \| both bonds exhausted \| 58k \| **0.018** \| 0.117 (IS) \| | (completeness lens) Agree with the unchanged reason: the cells are the published v2 values (IW-IQAE 200 runs at alpha = 0.05, classical 40 replications) and must not be edited; the lead-in (V2-05), the relabelled header (V2-06) and the long-run table (V2-07) carry the scope, and V2-09 corrects the reading of the four non-rare rows. |
| docs/V2_NOTES.md : 59-59 | **Honest reading.** | Lead-in label of the bullet list (V2-08 to V2-12). |
| docs/V2_NOTES.md : 73-85 | ## 2. Resource estimate (Phase 1 deliverable)  Both oracles are built gate by ga | Gate-level verification and oracle structure; unaffected (39 qubits / 850 CX plain A, 52 qubits / 24,545 CX weighted A, agree with docs/CLASSICAL_EXTENSION.md sections 3 and 7). |
| docs/V2_NOTES.md : 8-11 | \| New file \| Purpose \| \|---\|---\| \| `jointloss/iqae.py` \| Iterative QAE (Grinko e | Table header and the iqae.py / weighted.py rows. 'No aliasing plateau' refers to the systematic MLAE plateau near 15%; the rare gross errors that remain at alpha = 0.05 are covered in V2-11. |
| docs/V2_NOTES.md : 87-93 | \| Circuit (transpiled to CX + 1q, all-to-all) \| Logical qubits \| CX \| Depth \| CX | Verified resource counts from results/resources.json; gate-level, not affected by the classical extension. |
| docs/V2_NOTES.md : 97-103 | \| \| Plain IQAE \| IW-IQAE (loss²) \| \|---\|---\|---\| \| Relative RMSE achieved \| 2.0% | Data rows of the plain-vs-IW table: the 200-run alpha = 0.05 values of the v2 run (identical to results/v2_results.json); their scope is stated in the caption (V2-13) and the lever bullet (V2-14); the T-count and surface-code rows are gate-level estimates the extension does not touch. |
| docs/V2_NOTES.md : 97-103 | \| \| Plain IQAE \| IW-IQAE (loss²) \| | (completeness lens) Agree with the unchanged reason: data rows are the 200-run alpha = 0.05 values; the caption (V2-13) and the lever bullet (V2-14, which gives the 20,000-run 2.5% and the 0.98% classical reference) state the scope. |
| docs/SCALING.md : 1-1 | # Scaling to larger portfolios (evaluation criterion 2) | Title; no claim. |
| docs/SCALING.md : 22-23 | **Validation.** At n = 2 the conditional method reproduces the brief's exact enu | Validation sentence: 5e-14 is consistent with results/scaling.json (max 5.2e-14 over five scenarios) and the independent re-run (5.2e-14). |
| docs/SCALING.md : 25-28 | **Synthetic portfolios.** Countries are cloned alternately from the Kyrgyz Repub | Synthetic-portfolio definition (alternate KGZ/TJK clones, c, c_r, T_n = 40n) is the model Stage 2 uses unchanged. |
| docs/SCALING.md : 30-38 | ## Quantum oracle: linear in n, built and verified | Oracle description and heading ("built and verified" refers to the P(all n exhausted) oracle, as Stage 2 states); no number or comparison changes. |
| docs/SCALING.md : 30-38 | ## Quantum oracle: linear in n, built and verified | (completeness lens) 'Built and verified' is scoped by the section itself: the payoff in the last bullet (line 38) is the all-exhausted event, verification is stated for n = 2 and 3 (SC-02), and the 'oracle built for this target only' limitation is added where the other targets are discussed (SC-08, SC-09). Agree with the unchanged reason. |
| docs/SCALING.md : 41-47 | Transpiled to {CX, RZ, SX, X} in Qiskit 2.6.2: | Transpiled resource fits (4n + 7 qubits, 70.0n + 0.6 CX, 277n depth, 716n - 225 CX(Q), Qiskit 2.6.2) match results/scaling.json linear_fits; not re-measured or contradicted by the extension. |
| docs/SCALING.md : 49-50 | At n = 2 this term-level oracle needs **142 CX**, against 850 for the annual-lev | 142 CX at n = 2 against 850 for the annual-level oracle and "k = 0 fits up to n ~ 8" are resource facts unaffected by the extension (the ~25k CX weighted oracle of Stage 1 is a different circuit). |
| docs/SCALING.md : 5-20 | ## The n-country model, and why it is exact | Model derivation (caps commute with sums, shared events, conditional independence); independently cross-checked by the extension (CTMC cross-check 1.3e-13 to 1.8e-12 at n = 3..5, validate_n2 5.2e-14). |
| docs/SCALING.md : 73-73 | Other targets (in `results/scaling.json`): | Lead-in "Other targets (in results/scaling.json):" stays correct; the two bullets under it are rewritten (SC-08, SC-09). |
| docs/SCALING.md : 76-78 | One shared quake moves the | Remainder of the loss-target bullet (one shared quake moves the whole portfolio; the tail does not diversify away) is a statement about diversification that Stage 1 and Stage 2 do not touch. |
| docs/SCALING.md : 76-78 | One shared quake moves the | (completeness lens) Agree with the unchanged reason: a diversification statement that neither stage touches. After SC-09 'this tail' still refers to the loss target named at the start of the bullet. |
| docs/SCALING.md : 80-80 | ## Honest framing | Heading "Honest framing" already states the right intent. |
| docs/SCALING.md : 83-84 |    We use it as the ground truth that makes benchmarking at large n possible. It | Remainder of the DP point ("We use it as the ground truth ... It is not a quantum result.") stays true and is reinforced by Stage 2 (the DP answers every target in milliseconds). |
| docs/SCALING.md : 93-94 | A factor-conditional bound is Phase 2 work. | Plan item, no claim; the sentence before it (the W bound computed at n = 2 only) is row NEW-C1-04 and the sentence before that is SC-13. |
| docs/SCALING.md : 95-97 | 5. **Quantum-inspired route.** Tensor networks (MPS / tensor trains) give exact  | Tensor-network / quantum-inspired route: no comparison or advantage claim. |
| docs/SCALING.md : 99-101 | ## AI-use disclosure | AI-use disclosure ("Drafted with the assistance of Claude (Anthropic)") stays true; the extension's own AI-use statements live in its notes. |
| docs/OFFICIAL_BENCHMARK.md : 1-6 | # Official benchmark entry (evaluation protocol `evaluation-v1`) | Title and introduction; nothing in Stage 1 or Stage 2 changes it. Note (open issue): the claim that every table is generated from the official tools' own output does not hold for the 1,500-run alpha table (lines 63-68) or the circuit-resources table (118-124), for which no generator or data file is in the repository. The completeness lens proposed a corrected sentence (row NEW-C1-03, dropped from this list as outside the Stage 1 / Stage 2 scope); re-checked: no script or raw output in the repository produces the 1,500-run alpha table or the circuit-resources table. Reported as an open question. |
| docs/OFFICIAL_BENCHMARK.md : 105-107 | \|---\|---\|---\| | Data rows of the time-ratio table (1.6x, 4.2x) match SUMMARY.md; only the header cell needs the direction and emulation label (OB-04). |
| docs/OFFICIAL_BENCHMARK.md : 109-111 | **Honest reading of the time ratio.** The fastest passing classical method | (completeness lens) Agree with the unchanged reason: the exact solver is the fastest passing classical method in every case (results/official/SUMMARY.md). The extension's 'about 1 ms' is an in-process timing of this repository's two-country exact solver, whereas the 0.7-1.3 s of the official solver is what the evaluator measured for the official cases; the two are different measurements and neither is used as a quantum comparison. |
| docs/OFFICIAL_BENCHMARK.md : 109-112 | **Honest reading of the time ratio.** The fastest passing classical method is th | First sentences of the "honest reading": the exact solver is the fastest passing classical method in every case; a ratio above 1 is expected and is not a measure of quantum performance. Consistent with SUMMARY.md. |
| docs/OFFICIAL_BENCHMARK.md : 114-116 | What this entry establishes is that the | Closing sentence ("What this entry establishes ... complete and reviewable execution evidence") makes no comparison with classical samplers and no advantage claim. |
| docs/OFFICIAL_BENCHMARK.md : 118-129 | ## Circuit resources of the entry | Circuit-resource table and near-term budget remark (about 690 CX at 1e-3 error); the entry's own 9-qubit and 20-qubit circuits, not the importance-weighted oracle of Stage 1; unaffected. |
| docs/OFFICIAL_BENCHMARK.md : 131-147 | ## Reproduce | Reproduce commands (run_official.py about 25 min, evaluation with qjlb holdout/evaluate); not run or changed by the extension; the test command is rewritten in OB-02. |
| docs/OFFICIAL_BENCHMARK.md : 149-152 | The official benchmark source and the World Bank data are **not redistributed**  | Licence and redistribution note; unaffected. |
| docs/OFFICIAL_BENCHMARK.md : 18-20 | It covers **both tracks and every workload the hidden suite can generate** | (completeness lens) A coverage statement about the official evaluator's workloads, not a comparison; unaffected by the extension. |
| docs/OFFICIAL_BENCHMARK.md : 22-52 | For each target, the method (`jointloss/official.py`) is: | Method description (oracle A, simulation, IQAE with 100 shots per round at 1 - 1e-6, evidence and resources); official-entry specific, unaffected; query accounting (a shot at power k costs 2k + 1) matches Stage 1 and Stage 2. |
| docs/OFFICIAL_BENCHMARK.md : 54-56 | ### Why α = 10⁻⁶: a failure mode we found and fixed | Heading and first sentence ("two of the seven public cases failed" at alpha = 0.05); an official-evaluator observation not touched by the extension. |
| docs/OFFICIAL_BENCHMARK.md : 57-59 | IQAE then locks onto a | Remainder of the failure-mode paragraph ("IQAE then locks onto a wrong alias ... fails the case"); consistent with Stage 1 (alias failures at alpha = 0.05) and Stage 2 (alias failures at alpha = 0.05, none at 1e-6). |
| docs/OFFICIAL_BENCHMARK.md : 61-68 | We measured the failure rate directly over 1,500 runs per target on the hardest  | Own measurement of the alpha failure study (1,500 runs per target); the alpha is stated in the first column and the numbers are the official targets' tolerance rates, not the v2 rare-tail rates (Stage 1: 5e-4 gross-error rate "holds for this rare-tail setting only"). Flagged in open issues: no generator in the repository. |
| docs/OFFICIAL_BENCHMARK.md : 70-72 | α = 10⁻⁶ removes the failures for about the same number of oracle calls, because | "alpha = 1e-6 removes the failures for about the same number of oracle calls ... intervals conservative": consistent with Stage 1 (0 of 400,000 runs above 50% error at alpha = 1e-6) and Stage 2 (1.03–1.36x calls, interval coverage >= 0.987); official-evaluator statement. |
| docs/OFFICIAL_BENCHMARK.md : 70-72 | α = 10⁻⁶ removes the failures for about the same number of oracle calls | (completeness lens) Agree with the unchanged reason. It describes the official entry's own stopping rule (safety factor 0.35 at alpha = 0.05, 0.5 at 1e-6); Stage 2's 1.03-1.36x is the committed scaling rule at fixed precision targets, a different quantity, and Stage 1 finds no gross errors at alpha = 1e-6. No contradiction. |
| docs/OFFICIAL_BENCHMARK.md : 74-74 | ## Verification | Verification heading; the command line under it is rewritten in OB-02. |
| docs/OFFICIAL_BENCHMARK.md : 78-88 | * **Term law.** Our ADB term law equals the official `BondModel.term_distributio | Official-package checks (term law, simulated circuits, Grover statistics, World Bank simulation, strict checks); unaffected by the extension. |
| docs/OFFICIAL_BENCHMARK.md : 8-20 | ## What the entry does | Description of the submission format and coverage; the entry is declared `quantum_simulator` (emulation), consistent with the ideal-emulation wording of the extension. |
| docs/OFFICIAL_BENCHMARK.md : 92-93 | Full tables: [`results/official/SUMMARY.md`](../results/official/SUMMARY.md). Ra | Pointers to results/official/SUMMARY.md and the raw official outputs; unaffected. |
| docs/OFFICIAL_BENCHMARK.md : 95-102 | * **Submission files.** One JSON per public scenario (`results/official/submissi | Official-evaluator accuracy results (worst single-run relative error 0.28–0.83%, worst normalised RMSE 0.06–0.10 and 0.055–0.098, holdout seed 2026) match results/official/SUMMARY.md; they are accuracy against the official tolerance, not a comparison with classical samplers in queries, and the scope label is added once in the heading (OB-03). |
| submission/proposal/proposal.html : 102-102 | The Monte Carlo error at budget <i>N</i> falls as 1/√<i>N</i>, so its relative e | Standard error scaling of plain Monte Carlo; no claim affected. |
| submission/proposal/proposal.html : 102-102 | At <i>a</i>&nbsp;=&nbsp;3.2&nbsp;×&nbsp;10<sup>−5</sup>, Monte Carlo and scrambl | v1 sweep (results/results.json, 40 replications, 65,536 paths): MC 0.685, Sobol 0.637, i.e. 60-70%; the plain Sobol baseline without importance weights. Unaffected by the extension; the spelled-out 'one scrambled Sobol sequence' in PA-11 separates it from Sobol importance sampling. |
| submission/proposal/proposal.html : 105-106 | <div class="keybox"> | Box and label of the approach list; items 1, 4 and 5 change (PA-12, PA-13, PA-14), items 2, 3 and 6 are listed separately. |
| submission/proposal/proposal.html : 109-109 | <li><b>Iterative QAE</b> (Grinko et al. 2021) instead of fixed-schedule maximum- | Quantum versus quantum (IQAE against fixed-schedule MLAE), no classical comparison. 'Removes an aliasing plateau' holds for the median and the 200-run curves; the rare gross errors that remain at alpha = 0.05 are stated in PA-17 and Section 2.9. |
| submission/proposal/proposal.html : 110-110 | <li><b>Importance-weighted amplitude encoding (IW-QAE).</b> Load a proposal dist | Method description. 'The estimator is unbiased' refers to the encoding (\|bias_rel\| < 1e-9 asserted by weighted.encode); the small midpoint bias of the IQAE estimate (up to 0.4% at alpha = 1e-6, tilt_benchmark.md section 2) is a property of the stopping rule, not of the encoding. |
| submission/proposal/proposal.html : 112-112 | Shared events make countries conditionally independent, so loader cost grows lin | First sentence of item 5: loader cost linear in the portfolio size, with the amplitude shrinking; a gate-count statement about the term-level oracle (4n + 7 qubits, 70.0n + 0.6 CX, Section 2.8), not a comparison; the replaced second sentence (PA-14) carries the comparison. |
| submission/proposal/proposal.html : 113-113 | <li><b>Official benchmark entry.</b> A solver for the official evaluation interf | Official-evaluator result; no classical comparison; not touched by the extension. |
| submission/proposal/proposal.html : 121-124 | <p>Every target has the form <i>μ</i>&nbsp;=&nbsp;E<sub><i>p</i></sub>[<i>f</i>( | Definitions and equation (1); no claim affected. |
| submission/proposal/proposal.html : 121-124 | <p>Every target has the form <i>μ</i>&nbsp;=&nbsp;E<sub><i>p</i></sub>[<i>f</i>( | (completeness lens) The unchanged reason mentions only Eq. (1), but the span also holds the textbook statement 'O(1/ε) applications of A against O(1/ε²) samples for Monte Carlo' and Eq. (2) (QAE against plain Monte Carlo, labelled MC). Nothing in them is affected by Stage 1 or Stage 2, and PA-15 adds the importance-sampling caveat in the very next sentence. No row. |
| submission/proposal/proposal.html : 125-125 | We count cost as applications of <i>A</i>: a shot at Grover power <i>k</i> costs | Already states that cost is counted in oracle applications and that this is not a wall-clock claim; keep. |
| submission/proposal/proposal.html : 128-128 | Our first prototype used maximum-likelihood AE with a fixed exponential schedule | Description of the v1 prototype; the number follows in PA-16. |
| submission/proposal/proposal.html : 128-128 | IQAE [Grinko et al. 2021] chooses each next power <i>k</i> so that the current c | Algorithm description; no claim affected. |
| submission/proposal/proposal.html : 131-133 | <p>Equation (2) says a rare target is expensive because <i>a</i> is small. Class | Method description; 'classical importance sampling addresses the same issue' is a general remark. |
| submission/proposal/proposal.html : 133-143 | <p>The estimator is <i>â</i>&nbsp;=&nbsp;<i>W</i>&nbsp;<i>â</i>′. If the proposa | (completeness lens) 'the relative error per query improves by √(1/W)' and Table 2 (2.64x and 3.99x on the rare tail): exact quantum-versus-plain-QAE ratios from W, equal to the delta = 0.25 columns of Stage 1 section 5.1 and to results/v2_results.json 'gain'; the caption says 'over plain QAE'. In lines 1-205 they are not used as an advantage over a classical sampler (the '2.6-4×' used as an advantage is at line 220, outside this range). No row. |
| submission/proposal/proposal.html : 135-143 | <div class="tblwrap"> | Table 2 (caption and rows): exact gain sqrt(1/W) of the grid-snapped encoding over plain QAE, quantum against quantum, no sampling, no alpha; the adb-base values (2.64 for the brief's proposal, 3.99 for loss^2) equal docs/CLASSICAL_EXTENSION.md section 5.1 and v2_results.json. The tilted proposals (9-20x and 21-73x on the same grid with 7-8 register bits, oracles not built) are not in this table. |
| submission/proposal/proposal.html : 140-141 | <tr><td>Brief's proposal (½ true + ½ loss-tilted)</td><td class="num">2.41×</td> | Table 2 rows: exact per-query gain sqrt(1/W) of the importance-weighted encoding over plain QAE (the caption on line 136 says 'over plain QAE'); the values equal results/v2_results.json 'gain' (brief 2.41, 0.97, 1.82, 2.49, 2.64; loss^2 1.53, 0.54, 2.13, 3.98, 3.99) and Stage 1 section 5.1 (2.64 and 3.99 on the rare tail). Not a comparison with a classical sampler. |
| submission/proposal/proposal.html : 145-148 | <h3>2.4 Exact unbiasedness by grid-snapping</h3> | Encoding unbiasedness (verified to 1e-13 relative) and 'a coarse grid (delta = 1/4, six register qubits) keeps the full gain in Table 2': true for the brief's and loss^2 proposals (6 bits); the tilted proposals lose 0.3-15% of their gain on this grid and need 7-8 bits, which concerns only the extension. |
| submission/proposal/proposal.html : 146-148 | <p>A fixed-point register can only hold rounded log-weights. Rounding ln(<i>p</i | Grid-snapping and unbiasedness text: Stage 1 section 5.1 confirms every encoded proposal (brief, loss^2, single tilt, per-peril tilt) is exactly unbiased (\|bias_rel\| < 1e-9). 'keeps the full gain in Table 2' concerns the brief's and loss^2 proposals; snapping moves the adb-base gains from 2.45 to 2.64 (brief) and from 4.26 to 3.99 (loss^2) (Stage 1 table 5.1), so 'full' is loose by a few percent, but it is not a quantum-versus-classical claim (see open issues). |
| submission/proposal/proposal.html : 148-148 | <p>Then ln(<i>p</i>/<i>q</i><sub>snap</sub>)&nbsp;=&nbsp;ℓ̂&nbsp;+&nbsp;ln&nbsp; | (completeness lens) 'A coarse grid (δ = 1/4, six register qubits) keeps the full gain in Table 2': the delta = 1/4 gains differ from the ideal ones by +8% for the brief's proposal (2.45 -> 2.64) and -6% for loss^2 (4.26 -> 3.99) on the rare tail of adb-base (Stage 1 section 5.1); loose by a few percent, quantum against quantum, no classical comparison (the tilted proposals, which lose 0.3-15% on this grid, are not in the table). No row; optional 'keeps nearly all of the gain'. |
| submission/proposal/proposal.html : 151-151 | <p>Two natural variants failed, and the reason shaped the design. <b>Stratifying | Section 2.5: the worst-case-weight versus second-moment asymmetry is restated by Stage 1 section 5.1 ('the quantum gain depends on the worst-case weight, the classical variance on the average'); the '2-3x' is the classical standard-deviation reduction of stratification, not an accuracy claim over the quantum method. |
| submission/proposal/proposal.html : 151-151 | <p>Two natural variants failed, and the reason shaped the design. <b>Stratifying | (completeness lens) Section 2.5: '2-3×' is the classical standard-deviation reduction by stratification and '≈1.0×', '≤0.5×' are quantum-versus-plain-QAE gains; 'only path-level weights with a tight W give a real quantum gain' is the worst-case-weight versus second-moment asymmetry that Stage 1 section 5.1 restates. No quantum-versus-classical number; agree with the unchanged reason. |
| submission/proposal/proposal.html : 154-154 | <p><b>Budgets.</b> Classical: 2<sup>10</sup>–2<sup>16</sup> sampled paths. Quant | Budgets (2^10-2^16 paths, IQAE target precisions 60% to 1%), the ideal-emulation statement and the statevector validation (8.5e-16, 1.3e-15) are v2 provenance not touched by the extension; the 'Repetitions' sentence of this line has its own row (PB01). |
| submission/proposal/proposal.html : 154-154 | <p><b>Budgets.</b> Classical: 2<sup>10</sup>–2<sup>16</sup> sampled paths. Quant | (completeness lens) Two pre-existing points that neither extension contradicts or extends. (i) 'Classical: 2^10-2^16 sampled paths' describes the Figure 1 sweep, while Tables 3 and 4 give each classical method the IW-IQAE mean budget (up to 222,714 paths for adb-independent); PB01 ties the replication counts to Tables 3, 4 and Figure 1. (ii) '1.3 × 10^-15 for the weighted encoding': results/results.json records only the plain-encoding check (8.48e-16) and no committed file records the weighted-encoding value; flagged for the owner's own check, not an extension matter. No row. |
| submission/proposal/proposal.html : 158-158 |   <img src="../../results/v2_error_vs_budget.png" alt="Relative RMSE versus budg | Image and alt text: 'five targets and eight methods' matches the figure (5 classical series, MLAE, IQAE and IW-IQAE(loss^2): make_plots_v2.py SERIES); the caption has its own row (PB02). |
| submission/proposal/proposal.html : 165-165 | <thead><tr><th>Scenario</th><th class="num">Exact</th><th class="num">Budget</th | Other header cells of Table 3 (Scenario, Exact, Budget, Coverage, MC, Sobol, Importance, Stratified IS): names only; the IW-IQAE header cell has its own row (PB04). |
| submission/proposal/proposal.html : 167-171 | <tr><td class="mono">adb-base</td><td class="num">3.2e−5</td><td class="num">58, | Table 3 data rows: published v2 values; every numeric cell (budgets 58,439, 222,714, 64,777, 64,550, 56,376; IW-IQAE, coverage, MC, Sobol, Importance, Stratified IS) was checked against results/v2_results.json equal_budget_all_scenarios and the exact column against tilt_benchmark.md section 1: all match. The optimism of the 200-run alpha = 0.05 IW-IQAE column and the missing stronger samplers are stated in the caption and header (PB03, PB04); replacing the published cells by Stage 1's 20,000-run values would change the benchmark the table reports. |
| submission/proposal/proposal.html : 167-171 | <tr><td class="mono">adb-base</td><td class="num">3.2e−5</td><td class="num">58, | (completeness lens) Coverage column of Table 3: the 0.99-1.00 cells are 200-run values; over 20,000 runs the alpha = 0.05 interval coverage of the brief's proposal is 0.991-0.994 (tilt_benchmark.md section 2). Both are above the nominal 0.95, and PB04 and PB03 mark the column as 200 runs at alpha = 0.05. No row (the separate point about the 'Importance' column is NEW-C2-03). |
| submission/proposal/proposal.html : 178-178 | <thead><tr><th>Target</th><th class="num">Budget</th><th class="num">IW-IQAE</th | Other header cells of Table 4 (Target, Budget, MC, Sobol, Importance, Stratified IS): names only; the IW-IQAE and 'Best classical' header cells have their own rows (PB06, PB07). |
| submission/proposal/proposal.html : 180-184 | <tr><td>Both bonds exhausted</td><td class="num">58,439</td><td class="num best" | Table 4 data rows: published v2 values, all numeric cells match results/v2_results.json adb-base. With the new header 'Best of the four classical columns' and the caption (PB05, PB07) the cells 'x worse / better' are correct statements about the four columns shown. S2 #18 proposed appending level-B/C sampler figures (0.0026, 0.031) to two cells; not adopted (owner rule 3). The two ratios that were computed from rounded cells (stop-loss '2.1x' is 2.0x, expected loss '4.4x' is 4.6x from the unrounded values) have their own rows B4R01 and B4R02; the other three cells (6.5x, 2.6x, 1.3x) are unchanged by the unrounded values (6.53, 2.63, 1.27). |
| submission/proposal/proposal.html : 188-189 | <div class="keybox"> | Container and label of the 'Honest reading' box: no claim; its bullets are rows PB08-PB11. |
| submission/proposal/proposal.html : 193-193 | <li><b>Smooth, common targets:</b> strong classical methods win or tie. Stratifi | (completeness lens) Tail of the bullet outside PB10's `current`: 'We report this rather than hide it; it is also why our engine keeps a classical-first path (Section 5).' Stage 1 8.3 keeps it verbatim, and it stays true (the extension strengthens the case for the classical-first path). No row. |
| submission/proposal/proposal.html : 195-198, 202, 204, 206, 213-215, 218, 221-222, 225, 228, 231, 245-246, 252, 260, 262, 271, 273, 275, 277, 279, 288-289, 291-292, 294-295, 297-298, 301-302, 305-307, 309-313, 320-327, 332-339, 345-351, 353-354, 356-358, 362, 364-365, 367-368, 370-373, 397-399, 401-403 | </ul> | (completeness lens) The 87 lines of 195-403 that no row and no unchanged entry mentions: closing tags, wrappers, separators, blank lines, and neutral headings and captions (sections 3.5-3.8, 4, 5.1-5.5, References, AI-Use Disclosure; titles and header rows of Tables 9, 10 and 11). No claim, number or provenance fact. |
| submission/proposal/proposal.html : 199-200 | <h3>2.8 Scaling to larger portfolios</h3> | Section 2.8 heading and the model-generalisation paragraph (caps commute with sums, latent factor, n = 2 reproduction 'to 5x10^-14' = 5.2e-14 in Stage 2 section 1, cloned KGZ/TJK parameters): model description matching Stage 2 section 2.1; no comparative claim. The adb-base-only scope of the n = 2..20 study (one scenario, synthetic portfolios, one regional factor) is stated in the Table 5 caption by row NEW-C3-01. |
| submission/proposal/proposal.html : 199-200 | <h3>2.8 Scaling to larger portfolios</h3> | (completeness lens) 'reproduces all five targets in all five scenarios to 5×10^-14 relative': Stage 2 section 1 gives 5.2e-14 (scaling.validate_n2, 5 scenarios x 5 targets), which rounds to 5e-14 at one significant figure; unlike the statevector check of line 201 (independent re-run 2.2e-13 against the quoted 1e-13, row PB12) the quoted bound is not exceeded in a way that matters. No row. Agree with the unchanged reason. The separate point that the n = 2..20 study is for adb-base only, while the paragraph says 'all five scenarios' for the n = 2 check, is raised by lens C3 (disputed 199-200) and is not repeated here. |
| submission/proposal/proposal.html : 201-201 | <p><b>The quantum oracle grows linearly.</b> Only term totals enter the targets, | Oracle width and gate counts (4n + 7 qubits, 70.0n + 0.6 CX, residual 1.5, 142 CX at n = 2 against 850) equal results/scaling.json linear_fits (4.0n + 7; 69.96n + 0.56; max residual 1.52) and oracle_gates; the statevector-agreement figure of this line has its own row (PB12). |
| submission/proposal/proposal.html : 201-201 | <p><b>The quantum oracle grows linearly.</b> Only term totals enter the targets, | (completeness lens) 'The quantum oracle grows linearly' and the gate counts (4n + 7 qubits, 70.0n + 0.6 CX, residual 1.5, 142 CX at n = 2): resource statement for the term-level oracle, equal to results/scaling.json linear_fits; the oracle exists only for P(all n exhausted), which the Table 5 caption row PB13 now says, and no classical comparison is made in the sentence. Agree with the unchanged reason. |
| submission/proposal/proposal.html : 203-205 | <div class="caption"><b>Table 5.</b> Scaling of the "all <i>n</i> bonds exhauste | (completeness lens) First sentence of the Table 5 caption ('Scaling of the "all n bonds exhausted" target with portfolio size (exact probabilities by conditional calculation).') has no claim of its own and is in no unchanged entry; the missing scope of the table (adb-base only, one regional factor, synthetic portfolios) is the point of NEW-C3-01 (lens C3) and is not repeated here. Header cells n, Annual states, a = P(all exhausted), CX(A), CX(Q): column names; the rest of the caption and the MC / IQAE header cells are rows PB13 and PB14. |
| submission/proposal/proposal.html : 205 | <thead><tr><th class="num"><i>n</i></th><th class="num">Annual states</th><th cl | (completeness lens) Header cells of Table 5 other than the span of PB14 (n, Annual states, a = P(all exhausted), CX(A), CX(Q)): column names only. |
| submission/proposal/proposal.html : 207-212 | <tr><td class="num">2</td><td class="num">10<sup>2</sup></td><td class="num">3.1 | Remaining cells of the Table 5 rows (n, annual states, a, plain-MC samples, IQAE calls, plain-MC / IQAE, qubits, CX(A), CX(Q)): the committed values of results/scaling.json (a, mc_samples, qae_calls, ratio_mc_over_qae, oracle_gates; 4n + 7 qubits; CX 142 to 1,400 and 1,012 to 13,776), reproduced by Stage 2 to 5e-16; the cells that change (IS and IQAE / IS, and the green class of 36,787x) are rows PB15-PB20. |
| submission/proposal/proposal.html : 216-216 |   <img src="../../results/scaling.png" alt="Joint-tail probabilities, budgets, q | Image and alt text of Figure 2; the content of the panel (plain Monte Carlo against committed IQAE calls) is handled in the caption row PB21. Open question for the owner: the picture still shows only plain Monte Carlo against emulated IQAE (the basis of the 37,000x headline); the caption row PB21 says so and points to results/classical_extension/scaling_is_budget.png, which the deck uses instead (DK01, DK29). Swapping the image would drop the other three panels (probabilities, qubits, CX). |
| submission/proposal/proposal.html : 217 | <figcaption><b>Figure 2.</b> Scaling with portfolio size <i>n</i> (single region | (completeness lens) Rest of the Figure 2 caption ('Scaling with portfolio size n (single regional factor). Top left: exact joint-tail probabilities.' and 'Bottom: logical qubits (4n + 7) and CX counts of the built oracle A and Grover operator Q.'): descriptions of panels that match results/scaling.json (qubits 4n + 7; CX(A) 142 to 1,400; CX(Q) 1,012 to 13,776); no comparison. The top-right panel is PB21. |
| submission/proposal/proposal.html : 219 | <p><b>Rarer tails favour QAE.</b> P(all bonds exhausted) falls from 3.2×10<sup>− | (completeness lens) 'The comparison depends on the target.' is a neutral lead-in and still reads correctly after PB23 and PB24. |
| submission/proposal/proposal.html : 219 | <p><b>Rarer tails favour QAE.</b> P(all bonds exhausted) falls from 3.2×10<sup>− | (completeness lens) 'That is a quantitative case for joint-tail modelling in pooled products.' follows the plateau sentence (loss target about 0.5%: a = 0.00507 at n = 20 in results/scaling.json) and is about dependence modelling, not about quantum against classical; no row needed. |
| submission/proposal/proposal.html : 219-219 | P(all bonds exhausted) falls from 3.2×10<sup>−5</sup> at <i>n</i>&nbsp;=&nbsp;2  | Exact probabilities 3.2e-5 (n = 2) and 3.2e-10 (n = 20) equal results/scaling.json targets (3.16e-05 and 3.22e-10); no method comparison. |
| submission/proposal/proposal.html : 219-219 | P(portfolio loss&nbsp;&gt;&nbsp;40<i>n</i>) plateaus near 0.5% instead of divers | Model property (one shared earthquake moves the whole portfolio; the loss target stays near 0.5%: a = 0.0051 at n = 20 in Stage 2); neither list changes it and it makes no method comparison. |
| submission/proposal/proposal.html : 220 | <p><b>An honest boundary.</b> For one regional factor, an exact classical condit | (completeness lens) 'An honest boundary.' (label) and the first half of the last sentence, 'One oracle circuit (k = 0) fits a near-term fidelity budget up to n about 8, but Grover iterations do not,': accurate (results/scaling.json oracle_gates: nisq_max_k = 0 for n up to 8 and -1 from n = 10; the budget is 693 CX against 560 CX at n = 8 and 700 CX at n = 10); it is the premise that PB29 keeps and completes. The remainder of the sentence is PB29. |
| submission/proposal/proposal.html : 220-220 | We use it as the ground truth that makes benchmarking at large <i>n</i> possible | Ground-truth role of the exact calculation and linear growth of the oracle with the number of latent-factor qubits: consistent with Stage 2 section 6 item 1; no comparative claim. |
| submission/proposal/proposal.html : 223-224 | <h3>2.9 Official benchmark evaluation</h3> | Description of the official evaluator and of team_solver.py (own evaluator, 60-second deadline, RMSE over 10 repeats, no reference values); not touched by either extension. |
| submission/proposal/proposal.html : 226-227 | <li><b>ADB track: 9 qubits.</b> The oracle loads the bonds' term law, which is t | Track bullets (ADB track 9 qubits, World Bank track 20 qubits): description of the official-entry oracles; not touched by either extension. |
| submission/proposal/proposal.html : 229-229 | <p>The ADB circuits are simulated gate by gate with Qiskit's state vector. The W | Simulation paragraph including 'Sixteen automated tests': 16 is the parametrised count of tests/test_official.py (5 term-law + 7 public-scenario + 1 Grover + 1 row-loader + 2 strict-check; docs/OFFICIAL_BENCHMARK.md line 76). The extension added tests/test_tilt.py (164) and tests/test_scaling_is.py (48) as separate files and did not change these 16. |
| submission/proposal/proposal.html : 229-230 | <p>The ADB circuits are simulated gate by gate with Qiskit's state vector. The W | (completeness lens) Official-entry paragraphs (simulation by statevector, shots drawn from the simulated Grover statistics, failure mode at alpha = 0.05, entry at alpha = 1e-6): measurements of the official benchmark, not touched by Stage 1 or Stage 2. Stage 1's rate of about 5e-4 runs above 50% error at alpha = 0.05 concerns the rare-tail setting only (its limitation 4), so it neither contradicts nor extends 'about 1% of runs' (a different event: an early interval excluding the angle). PB30 handles the 'confidence' wording. |
| submission/proposal/proposal.html : 230-230 | <p><b>A failure mode we found and fixed.</b> With the textbook IQAE confidence α | Failure-mode paragraph (about 1% of runs at alpha = 0.05, none at 1e-5 over 1,500 runs per target, entry at alpha = 1e-6) reports official-benchmark measurements (docs/OFFICIAL_BENCHMARK.md table); Stage 1's 5e-4 gross-error rate is for the rare-tail setting only (its limitation 4). Only the 'confidence' wording has a row (PB30). |
| submission/proposal/proposal.html : 232-243 | <div class="caption"><b>Table 6.</b> Official evaluator (<code>qjlb evaluate</co | Table 6 (official evaluator on the practice holdout suite): accuracy pass/fail and time ratio against the exact solver; not touched by either extension. alpha = 1e-6 of the entry is stated on line 230, the circuits are simulated (line 229), and line 244 says the ratio is not a quantum-performance claim. |
| submission/proposal/proposal.html : 232-244 | <div class="caption"><b>Table 6.</b> Official evaluator (<code>qjlb evaluate</co | (completeness lens) Table 6 and the Results paragraph: the 'Exact solver s' column (0.72-1.30 s) is the official package's exact solver timed by the official evaluator in a fresh process, while Stage 1's exact-solver time (about 1 ms, median 0.83-0.94 ms) is the team's own enumeration (exact_targets), median per call in-process; different programs and different measurements, no contradiction. The sentence 'the quantum method meets every official accuracy tolerance' does not repeat 'ideal emulation, alpha = 1e-6' inline, but lines 229-230 state both, nothing is compared with a classical sampler, and the paragraph says the time ratio is not a quantum-performance claim; an inline qualifier would be optional. |
| submission/proposal/proposal.html : 244-244 | <p><b>Results.</b> All 7 public scenarios pass the same evaluator, with worst no | Results paragraph: already says that a classical simulation of the circuits cannot beat the exact sum, so a ratio above 1 is expected and is not a quantum-performance claim; the numbers (0.06-0.10, 1.6x, 4.2x) are official-evaluator results unaffected by the extension. |
| submission/proposal/proposal.html : 247-250 | <h2>3. Resource Estimation</h2> | Section 3 heading and plain-oracle construction: circuit description with no claim; the weighted-oracle paragraph (line 251) has its own row (PB31). |
| submission/proposal/proposal.html : 251, 256 | <p><b>Weighted oracle <i>A</i><sub>IW</sub></b> (rare-tail target). It uses the  | (completeness lens) Rest of the weighted-oracle paragraph (loader width, lookup bits, Cuccaro adder, 128 angles) and the verification sentence ('5.0234e-4 weighted, encoded; W = 0.0630'): circuit facts that equal results/resources.json; the proposal behind 'weighted' is named by PB31. |
| submission/proposal/proposal.html : 253-259 | <h3>3.2 Verification before costing</h3> | Section 3.2 verification of the built circuits (all 10^6 paths; amplitudes 3.1633e-5 plain and 5.0234e-4 weighted, W = 0.0630) matches results/resources.json; the proposal behind 'weighted, encoded' is named in PB31. |
| submission/proposal/proposal.html : 263-263 | <thead><tr><th>Circuit</th><th class="num">Logical qubits</th><th class="num">CX | Table 7 header: column names only. |
| submission/proposal/proposal.html : 263-270 | <thead><tr><th>Circuit</th><th class="num">Logical qubits</th><th class="num">CX | Table 7 header and rows: qubit, CX and depth counts of the transpiled circuits equal results/resources.json (39 qubits and 850 CX; 52 qubits and 24,545 CX; routed 2,293 CX); no comparison with classical methods; the caption has its own row (row PC01 of batch B5_proposal_260_403). |
| submission/proposal/proposal.html : 265-269 | <tr><td><i>A</i>, plain</td><td class="num">39</td><td class="num">850</td><td c | Table 7 rows: qubit, CX and depth counts from circuit costing (docs/V2_NOTES.md section 2); no accuracy or advantage claim; the proposal behind the weighted rows is clarified in the caption (PC01). |
| submission/proposal/proposal.html : 272-272 | <p class="small">Two observations guide Phase 2. <i>Q</i> costs 7.6× <i>A</i> be | Q-versus-A cost and lookup-cost observations; circuit costing only, no comparison with classical methods. |
| submission/proposal/proposal.html : 274-274 | <h3>3.4 Run-level totals at about 2% relative error on the rare tail</h3> | Heading: "about 2% relative error" is the accuracy level the resource totals are computed for; the qualifiers (ideal emulation, alpha, 200 runs) are in the Table 8 caption (PC02) and the paragraph below it (PC03). |
| submission/proposal/proposal.html : 276-276 | T-counts use Ross–Selinger rotation synthesis with a total synthesis error of 10 | Second and third sentences of the Table 8 caption (synthesis error 10^-2, physical error 10^-3, factories excluded): costing assumptions, unaffected; the first sentence is PC02. |
| submission/proposal/proposal.html : 278-278 | <thead><tr><th>Quantity</th><th class="num">Plain IQAE</th><th class="num">IW-IQ | Table 8 header: column names ("IW-IQAE (loss2 proposal)" already names the proposal). |
| submission/proposal/proposal.html : 280-287 | <tr><td>Relative RMSE achieved</td><td class="num">2.0%</td><td class="num">1.4% | Table 8 body: 2.0%/1.4%, 2.04e5/6.34e4 calls, k = 1,331/334 are the published 200-run values qualified by the caption (PC02); T-counts and surface-code distances are circuit-costing and projection results, not accuracy claims. |
| submission/proposal/proposal.html : 290-290 | The lookup is the lever.</b> Replacing the rotation-based lookups with a unary-i | Sentences 1-2 and 5 of the paragraph (QROM lookup cost 4(N-1) T, "This figure is a projection; building it is the first Phase 2 milestone"): costing statements, unaffected; sentences 3-4 are PC03. |
| submission/proposal/proposal.html : 293-293 | At a two-qubit error rate of 10<sup>−3</sup>, keeping the expected circuit fidel | NISQ fidelity budget (about 690 CX against 850 CX for the plain A) and the Phase 2 mitigation plan: unaffected by the extension; the advantage sentence between them is PC04. |
| submission/proposal/proposal.html : 296 | <p>Routing the plain oracle onto IBM heavy-hex connectivity raises the CX count  | (completeness lens) 'The fault-tolerant target is a surface-code machine ... with magic-state distillation': names the hardware target of the resource estimate, not an advantage argument. |
| submission/proposal/proposal.html : 296-296 | <p>Routing the plain oracle onto IBM heavy-hex connectivity raises the CX count  | Routing overhead (2.7x CX) and hardware modality: circuit-level statements, no comparison with classical methods. |
| submission/proposal/proposal.html : 299 | <p>All Phase 1 results ran on a single CPU core: the classical baselines and IQA | (completeness lens) Last sentence of the paragraph (Phase 2 GPU credits for statevector, tensor-network and noisy simulation and 'large-n classical references'): a plan statement, no claim or provenance fact; the first three sentences are PC05. |
| submission/proposal/proposal.html : 300-300 | <p>The official-benchmark runs (Section 2.9) take about 25 minutes on one CPU: 1 | Run time of the official-benchmark runs (about 25 minutes on one CPU, run_official.py): not part of the extension, unchanged. |
| submission/proposal/proposal.html : 303-304 | <p><b>ADB track.</b> The term-law oracle <i>A</i> needs <b>9 logical qubits and  | Section 3.8 resources of the official-benchmark entry (qubits, CX): circuit costing, unaffected. |
| submission/proposal/proposal.html : 308-308 | <p>Phase 2 runs from 30 November 2026 to 22 January 2027, with final pitches on  | Phase 2 intro ("keeping a classical reference beside every quantum result"): consistent with the extension, no claim to correct. |
| submission/proposal/proposal.html : 314-314 | <tr><td>1–2<br><span class="muted">30 Nov – 13 Dec</span></td><td>Build unary-it | Table 9 row 1-2 (QROM lookups, ancilla-assisted reflection, re-costing): plan item, unaffected. |
| submission/proposal/proposal.html : 315 | <tr><td>2–3</td><td>IW encoding for expectation targets (payoff inside the final | (completeness lens) Table 9 row 2-3 ('IW encoding for expectation targets ... per-target choice of proposal; IQAE at alpha = 1e-6' and 'Gains and unbiasedness verified'): a plan item consistent with the extension. Adding the exponential-tilt proposals (7-8-bit log-weight register) as a build item, so that the tilted-oracle finding has an action, is an owner decision about the plan, not a correction of a claim; the finding is already visible in PB28, PC04, PC11 and PC12. |
| submission/proposal/proposal.html : 315-315 | <tr><td>2–3</td><td>IW encoding for expectation targets (payoff inside the final | Table 9 row 2-3 (IW encoding for expectation targets, per-target proposal, alpha = 1e-6): plan item consistent with the extension (the tilts are rare-tail tools, worse than the brief's proposal for expected loss and joint attachment). Optional, a plan decision rather than a correction: name the exponential-tilt proposals (7-8 register bits) as a build item if the tilted oracle is to be pursued. |
| submission/proposal/proposal.html : 316-316 | Scaling: <i>n</i>-country factor loader (<i>n</i>&nbsp;=&nbsp;3…10), conditional | Left and middle cells of the Table 9 row 3-5 ("n-country factor loader (n = 3...10), conditional-DP exact references, tensor-train references"): plan item, unaffected (the classical comparators for n = 2..20 are in docs/SCALING_IS.md); only the success criterion is PC06. Open question for the owner: after PC06 the success cell reports a first single-factor result for n = 2..20 while the Work cell still lists the n-country factor loader (n = 3...10) and the conditional-DP exact references as future work although both exist for the single-factor model; a plan decision, not a wording row. |
| submission/proposal/proposal.html : 317-319 | <tr><td>5–6</td><td>Event-loss tables (already passing the official evaluator, S | Table 9 rows 5-8 (event-loss-table loaders, noisy simulation, packaging): plan items, unaffected. |
| submission/proposal/proposal.html : 328-329 | <tr><td>Working prototype</td><td>Already runs in the official evaluator for bot | Table 10 rows "Working prototype" and "Technical documentation": no comparative or numerical claim affected. |
| submission/proposal/proposal.html : 329 | <tr><td>Technical documentation</td><td>Method, encoding proofs (unbiasedness, g | (completeness lens) 'gain sqrt(1/W)' in the Technical documentation row: the gain over plain QAE of the importance-weighted encoding, defined as such in the Table 2 caption; it is not used here as an advantage over a classical sampler. |
| submission/proposal/proposal.html : 331-331 | <tr><td>Business case</td><td>Section 5, refined with feedback from ADB and pool | Table 10 row "Business case": pointer to Section 5, unaffected. |
| submission/proposal/proposal.html : 340-340 | QROM build does not reach the projected T-count</td><td>Fallback to plain IQAE,  | Risk label of the first row (T-count projection risk): unaffected; its mitigation is PC08. |
| submission/proposal/proposal.html : 341-341 | <tr><td>Weight bound <i>W</i> loosens for larger portfolios or new proposals</td | Risk row on the weight bound W: consistent with the extension (closed-form W for the tilts; the quantum gain depends on the worst-case weight, the classical variance on the average), no claim to correct. |
| submission/proposal/proposal.html : 342-342 | No hardware access, or noise too high for any useful <i>k</i></td><td>Present ca | Risk label of the third row (hardware access, noise): unaffected; its mitigation is PC09. |
| submission/proposal/proposal.html : 344-344 | <tr><td>Private evaluation suite differs from our practice suite</td><td>The sol | Risk row on the private evaluation suite: official-benchmark statement, unaffected. |
| submission/proposal/proposal.html : 352-352 | <p>Multilateral development banks are expanding catastrophe risk products. ADB i | Section 5.1 market description: no comparison with classical methods. |
| submission/proposal/proposal.html : 355 | <p>An open, benchmarked <b>joint-tail risk engine</b> (Python library and API).  | (completeness lens) Section 5.2: lists the engines (stratified importance sampling and conditional dynamic programming in the classical-first engine; tensor networks; IW-IQAE 'ready to run as fault-tolerant hardware matures') without comparing them, and ends by saying the benchmark and crossover analysis tell a user which engine wins, which the extension supports; docs/SCALING_IS.md section 7 also leaves the line unchanged. Naming the exponential-tilt sampler with scrambled Sobol points (jointloss/tilt.py) in the classical-first engine is optional and a product decision. |
| submission/proposal/proposal.html : 355-355 | <p>An open, benchmarked <b>joint-tail risk engine</b> (Python library and API).  | Product description: lists engine components (stratified IS, conditional DP; tensor-network; IW-IQAE) and says the benchmark and crossover analysis tell a user which engine wins, which the extension supports. Optional: name the exponential-tilt importance sampler with scrambled Sobol points (jointloss/tilt.py), the strongest practical sampler found, in the classical-first engine. |
| submission/proposal/proposal.html : 359-361 | <li><b>MDB treasury and risk teams</b> (ADB, World Bank): independent checks of  | Section 5.3 user list: no advantage claim. |
| submission/proposal/proposal.html : 363-363 | The route is open-source core plus paid integration and support, starting with o | First two sentences of the paragraph (route to market, "The classical engine creates value immediately"): consistent with the extension; the third sentence is PC12. |
| submission/proposal/proposal.html : 366, 369 | <p>Tighter, transparent joint-tail estimates let pools and bond structures be si | (completeness lens) Sections 5.4 and 5.5 (development impact, other fields): applicability and benefit statements; no comparison with classical methods and no number from either extension. |
| submission/proposal/proposal.html : 366-366 | <p>Tighter, transparent joint-tail estimates let pools and bond structures be si | Development impact: no comparison with classical methods. |
| submission/proposal/proposal.html : 369-369 | <p>The method applies wherever a portfolio target depends on rare joint events d | Other fields: applicability statement, no advantage claim. |
| submission/proposal/proposal.html : 374-396 | <li>Asian Development Bank. <i>Quantum Approaches to Joint-Loss Modelling for Na | References: no citation is introduced by the proposed wording; if Section 2 adds the exponential tilt or latent-factor importance sampling, add Sadowsky and Bucklew 1990 / Glasserman and Li 2005 here. |
| submission/proposal/proposal.html : 374-396 | <li>Asian Development Bank. <i>Quantum Approaches to Joint-Loss Modelling for Na | (completeness lens) References: no drafted wording cites a new source. Glasserman 2003 and Owen 1997, already listed, cover importance sampling with exponential twisting and scrambled nets; the tilt rule's own citations (Sadowsky and Bucklew 1990) stay in docs/CLASSICAL_EXTENSION.md, which the rows point to. |
| submission/proposal/proposal.html : 400-400 | The prototype code, benchmark harness, documentation and this proposal were draf | First sentence ("drafted with the assistance of Claude (Anthropic)") and last sentence ("Model equations and benchmark definitions are taken from the ADB challenge brief"): unchanged; the middle sentence is PC13. |
| submission/proposal/proposal.html : 5-5 | <title>Technical Proposal: Importance-Weighted Amplitude Estimation for the Rare | Names the method and the target; no comparative, numeric or provenance claim. |
| submission/proposal/proposal.html : 5-5, 65-66, 69-69, 80-82, 85-85, 104-106, 118-120, 127-130, 145-145, 150-150, 153-153, 156-156, 189-189, 199-199 | <title>Technical Proposal: Importance-Weighted Amplitude Estimation for the Rare | (completeness lens) Title, kicker, headings and box labels, date and repository link: checked, none carries a comparative or advantage claim except the heading 1.3 (row PA-07). The label 'Honest reading' (189) stays accurate once PB08-PB11 are applied; the docs pointers of the replacements exist only on the feature branch (owner: accepted). Green cells (class best) in Tables 3 and 4 are defined by the captions (PB03, PB05). |
| submission/proposal/proposal.html : 65-65 | <div class="kicker">ADB Quantum Innovation Challenge 2026 · Phase 1 Technical Pr | Event and phase label. |
| submission/proposal/proposal.html : 66-66 | <h1>Importance-Weighted Amplitude Estimation for the Rare Joint Tail of Disaster | Names the method and the target; no advantage claim. |
| submission/proposal/proposal.html : 68-68 | <b>Team:</b> {{TEAM_NAME}} &nbsp;·&nbsp; <b>Team ID:</b> {{TEAM_ID}} &nbsp;·&nbs | Placeholders filled from team.json by render.py; not a claim. |
| submission/proposal/proposal.html : 69-69 | <b>Date:</b> 22 November 2026 &nbsp;·&nbsp; <b>Prototype:</b> <a href="https://g | Date and repository link are not claims. Note for the owner: the replacements cite docs/CLASSICAL_EXTENSION.md and docs/SCALING_IS.md, which exist only on the feature branch until it is merged into the linked repository (Stage 1 section 8.4, last bullet). |
| submission/proposal/proposal.html : 74-74 | <p><b>Summary.</b> The probability that disaster losses co-move across borders d | Problem statement; 3.2e-5 is the exact adb-base value of Table 1 (pinned by tests/test_reference.py); no comparative claim. |
| submission/proposal/proposal.html : 74-74 | Plain Monte Carlo and quasi-Monte Carlo return mostly zeros at practical budgets | States a property of plain Monte Carlo and Sobol only, not a comparison with the quantum method. Accurate for budgets up to about 2e4 paths (results/results.json: the median MC estimate is exactly zero up to 16,384 paths) and noisy rather than zero at the 56k-223k budgets of Table 3 (relative RMSE 0.53-1.08 for MC and 0.61-1.44 for Sobol). The stronger samplers are named in the replaced sentences that follow (PA-02, PA-03). |
| submission/proposal/proposal.html : 74-74 | <p><b>Summary.</b> The probability that disaster losses co-move across borders d | (completeness lens) 'Plain Monte Carlo and quasi-Monte Carlo return mostly zeros at practical budgets': agree with the unchanged reason (a property of plain MC and plain Sobol, not a comparison with the quantum method). The sentence is exact up to about 2e4 paths (results/results.json: the median MC estimate is 0 up to 16,384 paths; at 65,536 paths MC 0.685 and Sobol 0.637 RMSE) and only loosely true at the 56k-223k budgets of Table 3, where plain MC returns zero in about 1-42% of runs (P(0) = exp(-N a)) and the RMSE is 0.53-1.08 (MC) and 0.61-1.44 (Sobol). Imprecise rather than an advantage claim, and the replaced sentences that follow (PA-02, PA-03) now name the stronger samplers. Optional wording: 'at budgets of about 2 × 10^4 paths or fewer'. |
| submission/proposal/proposal.html : 75-75 | We combine <b>Iterative Quantum Amplitude Estimation (IQAE)</b> with an <b>impor | Method statement. 'Exactly unbiased by construction' refers to the encoding (\|bias_rel\| < 1e-9 asserted by weighted.encode, verified to 1e-13 in Section 2.4), not to the estimates: the IQAE midpoint adds a small bias (up to 0.4% at alpha = 1e-6, Stage 1 section 7 item 4). The tail of the sentence (oracles built) changes in PA-01. |
| submission/proposal/proposal.html : 75-75, 110-110, 148-148 | <p>We combine <b>Iterative Quantum Amplitude Estimation (IQAE)</b> with an <b>im | (completeness lens) 'exactly unbiased by construction' (75) and 'the estimator is unbiased' (110, 148): agree with the unchanged reasons, they concern the weighted encoding (\|bias_rel\| < 1e-9, verified to 1e-13). The IQAE midpoint adds a small negative bias for the brief's proposal at alpha = 1e-6 (Stage 1 limitation 4; tilt_benchmark.md section 2: -0.0041 and -0.0039 on adb-base and adb-rain-cover), a property of the stopping rule. No comparison, number or provenance fact, so outside the three categories. Optional: 'the encoded amplitude is unbiased' instead of 'the estimator is unbiased' on lines 110 and 148. |
| submission/proposal/proposal.html : 76-76 | <p>We also entered the <b>official benchmark package</b> (<code>qjlb</code>) wit | Official-evaluator pass/fail result of the simulated entry (Section 2.9); no comparison with a classical sampler and no accuracy figure that would need the ideal-emulation, queries-only and alpha statements (the time ratio against the exact solver is stated in Section 2.9). |
| submission/proposal/proposal.html : 76-76, 113-113 | <p>We also entered the <b>official benchmark package</b> (<code>qjlb</code>) wit | (completeness lens) Official-evaluator pass/fail statements (7 public scenarios, 6 practice-holdout cases, simulated circuits): no classical comparison and no accuracy figure; not touched by Stage 1 or Stage 2. Agree with the unchanged reasons. |
| submission/proposal/proposal.html : 83-83 | <p>Catastrophe bonds and parametric insurance move disaster losses from governme | Motivation. The last sentence ('at a fixed computational budget, the accuracy of that computation is the bottleneck') is a statement about models in general, not about this benchmark, where the exact result takes about 1 ms (stated in Section 1.3, PA-08 and PA-10). |
| submission/proposal/proposal.html : 83-83 | <p>Catastrophe bonds and parametric insurance move disaster losses from governme | (completeness lens) Last sentence ('at a fixed computational budget, the accuracy of that computation is the bottleneck') is motivation about catastrophe models in general; Section 1.3 states that this instance is solved exactly in about 1 ms and Stage 2's remark that an exact DP answers every single-factor target in about 2 ms is placed by PA-10. Agree with the unchanged reason. |
| submission/proposal/proposal.html : 86-86 | <p>The challenge benchmark models two US$80m bonds (Kyrgyz Republic, Tajikistan) | Model description and the reference-implementation claim; the claim is also pinned by tests/test_reference.py (Table 2 rates, c, 92.62%, 89.40%, precipitation law). Its last sentence ('all 25 values of the brief's Table 7') is left as written: the Table 5 / Table 7 naming of the brief's validation table is unresolved (owner: keep the file's own naming; PA-05 dropped). |
| submission/proposal/proposal.html : 89-89 | <div class="caption"><b>Table 1.</b> Focus targets, base scenario (<span class=" | Table 1 caption: 'identical to the brief's Table 7' keeps the file's own naming (the Table 5 / Table 7 naming is unresolved, owner rule; PA-06 dropped). The exact values in the table are the printed values pinned by tests/test_reference.py. |
| submission/proposal/proposal.html : 91-98 | <thead><tr><th>Target</th><th>Definition</th><th class="num">Exact value</th><th | Table 1 header and rows: exact adb-base values, equal to the printed values pinned by tests/test_reference.py. |
| submission/deck/build_deck.js : 1-1, 30-30, 77-79, 88-90, 102-104, 122-124, 144-146, 160-163, 179-181, 199-201, 223-227, 243-245, 266-268, 285-286, 300-301, 311-316 | // Build submission/deck/Solution_Presentation.pptx (16:9, 10" x 5.625") | (completeness lens) Comments, pres.addSection / pres.addSlide calls, the slide 9 title (line 226, 'Scaling to larger portfolios') and the async write-and-theme block. Not covered by any row or unchanged entry, but no claim, number, comparison or provenance statement. |
| submission/deck/build_deck.js : 100-100 | stat(s, 6.3, 3.25, 2.95, "69%", "relative error of plain Monte Carlo after 65,00 | Slide 2 stat 69%: relative error of plain Monte Carlo after 65,000 simulated terms. Plain Monte Carlo, exact formula sqrt((1 - a)/(a n)) = 0.69 at n = 65,536 (0.70 at 65,000); it already says plain Monte Carlo is weak and is not a quantum number or comparison. |
| submission/deck/build_deck.js : 100-100 | stat(s, 6.3, 3.25, 2.95, "69%", "relative error of plain Monte Carlo after 65,00 | (completeness lens) Slide 2 stat '69%' (relative error of plain Monte Carlo after 65,000 terms) accepted as unchanged: exact formula sqrt((1-a)/(a n)) gives 0.694 at n = 65,536 and 0.697 at 65,000, a rounding of the same budget. It is plain Monte Carlo, not a quantum number, and Stage 2 agrees that plain Monte Carlo is a weak baseline. |
| submission/deck/build_deck.js : 101-101 | s.addNotes("The brief locates the bottleneck exactly here: accuracy on the rare  | Slide 2 note: the brief locates the bottleneck exactly here... Restates the brief's framing of the problem; no claim about the method. |
| submission/deck/build_deck.js : 101-101 | s.addNotes("The brief locates the bottleneck exactly here: accuracy on the rare  | (completeness lens) Slide 2 note ('accuracy on the rare joint tail at a fixed budget, getting worse as portfolios grow') is attributed to the brief and is true for plain sampling; Stage 2's single-factor findings (exact DP, importance sampling) are carried by DK30 and DK32 on slide 9. No advantage claim. |
| submission/deck/build_deck.js : 105-105 | s.addText("An exact reference and six classical baselines", { placeholder: "titl | Slide 3 title: An exact reference and six classical baselines. Accurate for the v2 set (four from the brief, two added). The stronger samplers added by the extension are named in the note (DK02), the slide-6 caption (DK15) and the slide-7 chart (DK19); an optional extra bullet on the reference card could name them too. The completeness lens proposed a visible pointer on the slide to the stronger sampler (NEW-C4-02); not adopted: optional, adds a text box to a slide whose claim is already corrected where it is used (slide-6 caption DK15, chart DK19, notes DK02). |
| submission/deck/build_deck.js : 107-112 | T(s, "Exact reference model", { x: 0.75, y: 1.55, w: 3.4, h: 0.4, fontSize: 18,  | Slide 3 reference card: exact reference model, reproduces all 25 values of the brief's Table 5, 100 annual states, 10^6 paths, ground truth. Supported by tests/test_reference.py (commit de61c67: all five targets of the five scenarios at the printed precision of the brief's Table 5, 25 values) and by the 25-value official cross-check at 8.9e-14 (docs/CLASSICAL_EXTENSION.md section 6); the Stage 1 note's remark that the table is not in the repository predates that commit. |
| submission/deck/build_deck.js : 11-28 | const THEME = { | Theme, deck metadata (title, subject) and footer text. Names the method and the challenge; no comparative claim, no number. |
| submission/deck/build_deck.js : 113-120 | const base = [["Monte Carlo", "brief"], ["Scrambled Sobol", "brief"], ["Stratifi | Slide 3 baseline cards and tags (added: stronger / from the brief). Names and tags of the six v2 baselines; 'stronger' is the doc's own wording for the two added baselines on several targets (docs/CLASSICAL_EXTENSION.md section 8.2). |
| submission/deck/build_deck.js : 119-119 | T(s, tag === "added" ? "added: stronger" : "from the brief", { x: x + 0.15, y: y | (completeness lens) Tag 'added: stronger' is a classical-versus-classical statement (loss² importance sampling and stratified IS against the brief's four) that Stage 1 keeps ('a stronger classical baseline we added'); the missing information is the even stronger tilted Sobol sampler, handled by NEW-C4-02, not a change of the tag. |
| submission/deck/build_deck.js : 126-137 | const steps = [ | Slide 4 three steps: Load, Compute, Estimate. Method description; no claim. |
| submission/deck/build_deck.js : 140-140 | { text: "Iterative QAE replaces the prototype's fixed-schedule MLAE. ", options: | Slide 4 card heading: Iterative QAE replaces the prototype's fixed-schedule MLAE. Statement about the prototype; no classical comparison. |
| submission/deck/build_deck.js : 147-149 | s.addText("Our contribution: importance-weighted QAE", { placeholder: "title" }) | Slide 5 title and bullet 1 (load a tilted proposal and rotate the objective qubit by p/q). Method description; no classical comparison. |
| submission/deck/build_deck.js : 151-151 | "Grid-snapped proposal: weights are exact in a 6-qubit register, so the estimate | Slide 5 bullet 3: grid-snapped proposal, weights exact in a 6-qubit register, estimate unbiased. Consistent with Stage 1 (every encoded proposal is exactly unbiased, \|bias_rel\| < 1e-9; 6-bit log-weight register for the brief's and loss-squared proposals, docs/CLASSICAL_EXTENSION.md section 5.1). |
| submission/deck/build_deck.js : 155-158 | T(s, [ | Slide 5 negative results: stratifying by payout years and per-year weights; QAE pays for the worst-case weight, not the average. Quantum-side negative results with no classical comparison; the worst-case-weight remark agrees with docs/CLASSICAL_EXTENSION.md section 5.1. |
| submission/deck/build_deck.js : 173-173 | ].map((r, i) => i === 0 ? r : r.map((c, j) => ({ text: c, options: { fontSize: 1 | Slide 6 table cell formatting: the IW-IQAE column (j === 2) is drawn in the accent orange C8611A and bold. In this deck C8611A marks our method, not the lower value (slide 7 series 'IW-IQAE (ours)', the stat values of slides 2, 5 and 8, the 'Pass' column of slide 9b), so it stays on the IW-IQAE column although the strongest classical sampler is now lower in every row; the title, header and caption (DK08, DK09, DK15) state the ordering. Formatting only; the drafted row DK34 (moving the accent to column 3) was dropped. |
| submission/deck/build_deck.js : 176-176 | s.addImage({ path: path.join(REPO, "submission/deck/assets/rare_tail.png"), x: 5 | Slide 6 image and alt text for rare_tail.png. Descriptive alt text; the figure's scope is stated by the new caption (DK16). |
| submission/deck/build_deck.js : 183-183 | s.addChart(pres.charts.BAR, [ | Slide 7 chart type and category labels (Both exhausted, Pr(L > 80m), Stop-loss, Both pay, Expected loss). Unchanged targets; the series values and names are DK19. |
| submission/deck/build_deck.js : 184-184 | { name: "IW-IQAE (ours)", labels: ["Both exhausted", "Pr(L > 80m)", "Stop-loss", | Slide 7 chart series IW-IQAE (ours): 1.8, 1.7, 1.9, 2.2, 2.2. Published v2 values (200 runs, alpha = 0.05) kept on purpose because Stage 1 recomputed IW-IQAE only for the rare tail and two tail targets; the scope is now in the chart title (DK20), and the Stage 1 20,000-run values for the three tail targets (2.4, 1.5, 2.1 % at alpha = 1e-6) leave the ranking unchanged. |
| submission/deck/build_deck.js : 186-190 | ], { x: 0.5, y: 1.3, w: 5.75, h: 3.4, barDir: "bar", barGrouping: "clustered", b | Slide 7 chart formatting options (bar direction, colours, legend, data labels, axes). Formatting only. |
| submission/deck/build_deck.js : 192-192 | objectName: "equal budget chart" }); | Slide 7 chart object name. No text; only the title text on line 191 changes (DK20). |
| submission/deck/build_deck.js : 2-8 | const path = require("path"); | Build script header: imports, REPO and OUT constants (line 5 loads a theme helper from a Claude skills directory, line 7 hard-codes /home/user/adb-ivan). No claim. Build-environment paths: the derived .pptx and .pdf must be rebuilt after the edits and the script cannot run on this machine without changing lines 5 and 7 (reported in open_issues, not a wording row). |
| submission/deck/build_deck.js : 202-205 | s.addText("Resource estimate: built, verified, costed", { placeholder: "title" }); | Slide 8 title and the first two cards (39 qubits / 850 CX plain oracle, 6,494 CX Grover step): circuit sizes from the verified Qiskit build; consistent with Stage 1 (52 qubits, 24,545 CX for A and 55,288 CX for Q, only for the loss-squared proposal). No comparative claim. The third card ('importance-weighted oracle', line 206) has row NEW-C4-03. |
| submission/deck/build_deck.js : 218-221 | T(s, [ | Slide 8 note: verified bit-simulation, not feasible on NISQ, fault-tolerant target, trapped-ion preferred. Hardware feasibility statement, not an advantage claim; consistent with Stage 1 (no hardware result, queries are not gates). |
| submission/deck/build_deck.js : 220-220 | { text: "arithmetic bit-simulated on all 10⁶ paths. Not feasible on today's NISQ | (completeness lens) 'Not feasible on today's NISQ devices; fault-tolerant target' is a hardware-feasibility statement. The sentence Stage 1 and Stage 2 rewrite ('QAE's advantage on this problem is a fault-tolerant proposition', V2_NOTES:116; SCALING.md:51; proposal.html:293, 363) has no counterpart in the deck: the word 'advantage' does not occur anywhere in build_deck.js. |
| submission/deck/build_deck.js : 222-222 | s.addNotes("Counts from Qiskit 2.6.2 transpilation to CX plus single-qubit gates | (completeness lens) First sentence of the slide 8 note ('Counts from Qiskit 2.6.2 transpilation to CX plus single-qubit gates, all-to-all connectivity') is not touched by DK28 and is consistent with V2_NOTES:14 and SCALING.md:41 ('Transpiled to {CX, RZ, SX, X} in Qiskit 2.6.2'); the extension benchmarks add Python/NumPy/SciPy versions, which DK33 gives. |
| submission/deck/build_deck.js : 231-232 | ["Linear oracle", "4n + 7 qubits, ~70 CX per country (built and verified)"], | Slide 9 items 1 and 2: Linear oracle (4n + 7 qubits, ~70 CX per country, built and verified) and Rarer tail (3.2e-5 at n = 2, 3.2e-10 at n = 20). Facts from results/scaling.json (qubit fit 4n + 7, A_cx 69.96 per country, a(2) = 3.16e-5, a(20) = 3.22e-10); the oracle-built-only-for-one-target scope is stated in DK32. |
| submission/deck/build_deck.js : 231-232 | ["Linear oracle", "4n + 7 qubits, ~70 CX per country (built and verified)"], | (completeness lens) Slide 9 items 1 and 2: '(built and verified)' holds for the P(all n exhausted) oracle (statevector check at n = 2 and 3, SCALING.md:40; Stage 2 section 2.7: built and verified only for that target); 4n + 7 qubits and about 70 CX per country are committed numbers. The single-target scope is stated by DK32. Not a comparison. |
| submission/deck/build_deck.js : 235-238 | scaleItems.forEach(([h, d], i) => { | Slide 9 item loop: dots and positions. Layout; only the font size changes (DK31). |
| submission/deck/build_deck.js : 241-241 | if (!SCALING) T(s, "Numbers and the n-country model are in the technical proposa | Slide 9 fallback note when the figure is missing. No claim. |
| submission/deck/build_deck.js : 246-258 | s.addText("Official benchmark: every tolerance met", { placeholder: "title" }); | Slide 9b title, table of the practice holdout results and its caption (official evaluator, 10 repeats, seed 2026). Official-benchmark results are unrelated to the extension's comparisons; seed 2026 is the official evaluator's and is not contradicted. |
| submission/deck/build_deck.js : 259-265 | bullets(s, [ | Slide 9b bullets and note: quantum-simulator entry, all 7 public scenarios pass, slower than the exact solver (no speed-up claimed), alpha = 10^-6 fixes the wrong-alias lock. 'No speed-up claimed' agrees with the extension; the alpha = 1e-6 fix agrees with Stage 1 (0 of 400,000 runs above 50% error at alpha = 1e-6 against about 5e-4 at alpha = 0.05, docs/CLASSICAL_EXTENSION.md Summary 2). |
| submission/deck/build_deck.js : 263-263 | "Found and fixed an IQAE failure mode (wrong-alias lock) by setting α = 10⁻⁶", | (completeness lens) 'Found and fixed an IQAE failure mode (wrong-alias lock) by setting alpha = 10^-6' agrees with Stage 1 (0 of 400,000 runs above 50% error at alpha = 1e-6 against about 5e-4 at alpha = 0.05 on adb-base) and names alpha; no equal-budget or advantage claim. |
| submission/deck/build_deck.js : 269-284 | s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Plan and impact" }); | Slide 10 plan: four milestones (QROM and reflection, n-country generator and tensor-network references with GPU classical baselines, noisy simulation, loaders). A plan, not a claim; the Stage 2 optional edit about naming importance sampling and the exact DP among the comparators concerns proposal.html lines 108 and 330, which have no counterpart wording here. |
| submission/deck/build_deck.js : 272-274 | ["Weeks 1–2", "Unary-iteration QROM and ancilla-assisted reflection; full fault- | (completeness lens) Slide 10 plan items ('n-country generator and tensor-network references for n >= 5; GPU classical baselines', 'full fault-tolerant estimate'). Deliverables, not claims. The Stage 1 yardstick edit (proposal.html:316) and the Stage 2 optional edits (proposal.html:108, :330) have no counterpart wording: the deck never says 'best classical method' or 'crossover map'. |
| submission/deck/build_deck.js : 284-284 | s.addNotes("Each milestone closes a gap we list in the proposal: lookup cost, re | (completeness lens) 'Each milestone closes a gap we list in the proposal' uses 'closes a gap' for project milestones (lookup cost, reflection cost, scaling and hardware evidence, loader size), not for 'stronger classical methods close the gap' of the proposal risk table. |
| submission/deck/build_deck.js : 287-299 | s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Plan and impact" }); | Slide 11 users and impact, note on the commercial path. No quantitative claim and no advantage statement; the Stage 1 and Stage 2 edits for proposal.html:363 ('commercial advantage depends on fault-tolerant hardware') have no counterpart sentence in the deck. |
| submission/deck/build_deck.js : 290-291 | ["Users", ["MDB treasuries pricing disaster bonds (ADB, World Bank)", "Regional  | (completeness lens) Slide 11 impact bullets ('Better-priced pooled cover and triggers that pay when damage occurs', 'Same engine for credit, systemic and operational tail risk') are applicability statements with no quantum-versus-classical comparison; the Stage 2 caveat that an advantage for other dependence models must be shown against importance sampling concerns advantage claims, which these bullets do not make. |
| submission/deck/build_deck.js : 302-309 | s = pres.addSlide({ masterName: "CLOSING_DARK", sectionTitle: "Plan and impact"  | Slide 12 team, repository and AI-use disclosure. The AI-use line is generic ('code, benchmarks and documents were drafted with assistance from Claude') and already covers the extension; only the reproducibility note on line 310 changes (DK33). |
| submission/deck/build_deck.js : 305-308 | T(s, [{ text: "Ivan Cheong", options: { breakLine: true } }, { text: "Tan Boon X | (completeness lens) Slide 12 team, repository link and AI-use line: the repository link is unchanged (the extension docs exist only on the feature branch, pointers accepted); the AI-use sentence is generic and already covers the extension, as in the unchanged entry 302-309. |
| submission/deck/build_deck.js : 31-76 | pres.defineSlideMaster({ | Slide masters and drawing helpers. Layout code only; no slide text. |
| submission/deck/build_deck.js : 80-87 | let s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: "Proposal" }); | Slide 1 title, team id, motif label and note. No claim: the overlap of the two footprints is the joint tail we estimate. |
| submission/deck/build_deck.js : 91-97 | s.addText("Pooling and triggers hinge on the joint tail", { placeholder: "title" | Slide 2 title and the four problem bullets. Problem statement (shared faults, pooling and triggers, short history); no quantum-versus-classical claim and no number the extension touches. |
| submission/deck/build_deck.js : 98-98, 106-106, 138-139, 142-142, 152-153, 165-166, 174-174, 193-193, 210-217, 229-230, 234-234, 240-240 | card(s, 6.0, 1.35, 3.5, 3.55, "tail stat card"); | (completeness lens) Shape, table, chart and loop construction code around rows already covered (cards, bullets() and addTable calls, the R.forEach card loop). No text claim. The shape names 'equal budget table' (174) and 'equal budget chart' (192) are selection-pane names in the .pptx, not rendered; no change needed. |
| submission/deck/build_deck.js : 99-99 | stat(s, 6.3, 1.55, 2.95, "3 in 100,000", "chance that both bonds are exhausted w | Slide 2 stat 3 in 100,000 (exact 3.2 x 10^-5). Model probability of 'both bonds exhausted' for adb-base (3.1633e-05, tilt_benchmark.md section 1 and scaling_is.md); not a quantum number. |
<!-- unchanged:end -->

## 8. Open points for the owner

1. **Dangling references.** Most replacements point to `docs/CLASSICAL_EXTENSION.md`, `docs/SCALING_IS.md` or `results/classical_extension/`, which exist
   only on the feature branch `feat/classical-benchmark-extension`; a submitted PDF would carry dangling references until the branch is merged into the
   linked repository. The same holds for this file.
2. **"Table 5" or "Table 7".** The README, `jointloss/scaling.py`, `tests/test_reference.py` and the deck call the brief's validation table "Table 5"; the proposal
   calls it "Table 7" and has its own Table 5 (the scaling table). The brief is not in the repository, so the rows keep each file's own naming (PA-05 and PA-06
   proposed the rename and were dropped). Confirm the number against the brief.
3. **Two bases for the importance-sampling-versus-IQAE ratio.** The README (RM05) quotes 840-4,100x (interpolated IQAE budgets, both alpha); `docs/SCALING.md`, the
   proposal and the deck quote about 600-3,300x (committed IQAE calls, team rule, alpha = 0.05, the basis of the table they edit). Each sentence names its basis and
   none mixes them, but a reader meets two ranges for what looks like one comparison. Use one basis everywhere if you prefer.
4. **The rain-major caveat.** With the rain-major state order of the Sobol inverse CDF (one of four orders tried, `docs/CLASSICAL_EXTENSION.md` section 5.10) the
   strongest sampler's RMSE would be 4-18% lower, and every IW-IQAE advantage against it up to 22% too large: the same-tilt range 3.8-7.7x would become 3.1-6.8x. No
   ranking changes sign. The caveat is stated in PB08, PB28, PC04 and PC11 only (the technical sections of the proposal); the other rows carry 3.8-7.7x with a
   pointer to `docs/CLASSICAL_EXTENSION.md`. Decide whether it stays there or is added to the abstract, README and V2_NOTES rows.
5. **`docs/OFFICIAL_BENCHMARK.md` provenance.** Its line 6 says "every table here is generated from the official tools' own output files", but only the time-ratio table
   comes from `results/official/SUMMARY.md`; the 1,500-run alpha-failure table and the circuit-resources table have no script or raw output in the repository. The
   corrective row (NEW-C1-03) is left out as outside the Stage 1 / Stage 2 scope (its text is kept in the `dropped` list of `docs/claims_review_rows.json`); add a
   sentence, or commit the generators.
6. **Figures and plan text.** Proposal Figure 2 (line 216) still shows `results/scaling.png`, whose budget panel plots plain Monte Carlo against IQAE only (the picture
   behind the 37,000x). PB21 corrects its caption and points to `results/classical_extension/scaling_is_budget.png` in the text without swapping the image. DK29 and
   DK01 do swap the deck's slide-9 chart to that file; the old figure's probability and oracle-size panels (qubits, CX) are then not drawn there and the slide text
   carries them. Decide whether the proposal should swap too (it would drop the same panels). `results/v2_error_vs_budget.png` still plots only the v2 classical set
   (RM06 says so in a caption). The plan text lags the work: proposal Table 9 (weeks 3-5, "conditional-DP exact references") and README Phase 2 item 3
   ("tensor-train references" for n >= 5) are written as future work, although the single-factor study to n = 20 and its exact conditional DP already exist; only
   the multi-factor references remain open (V2-17, PB26).
7. **Optional rows.** NEW-C4-01 (the title of slide 4, "error falls as 1/M, not 1/sqrt(M)", which sets the ideal rate against sampling in general) and NEW-C2-04 (the
   "fair baselines" label in the proposal) were added by the completeness readers and are rated low and medium; apply or drop them freely. The visible pointer to the
   stronger sampler on slide 3 (NEW-C4-02) was not adopted: the slide's cards are full, and the claim is already corrected where it is used (DK02, DK15, DK19).
8. **Rebuilding.** After the rows are applied, `submission/proposal/Technical_Proposal.pdf` must be re-rendered (`submission/proposal/render.py`) and the deck rebuilt.
   `build_deck.js` hard-codes Linux paths (its lines 5 and 7), so it cannot run on this machine as it is; the layout fit of the deck rows was estimated from font
   metrics, not rendered, and the proposal's Table 5 (PB14 adds two columns) should be checked in the render.
9. **AI-use wording.** PC13 names the model versions (Sonnet 5.5, Opus 5.5) and the review agents; V2-18 says only "Claude Code"; the README and the deck keep their
   generic AI-use line. Confirm the level of detail.
10. **Rows that cannot carry the three statements.** The checker warns on 18 rows (PB04, PB06, PB15-PB20, B4R01, B4R02, DK09-DK14, DK26, DK27): table cells and column
    headers, which cannot carry "ideal (noiseless)", "queries" and the alpha. The statements stand in the captions and first rows of the same tables (PB03, PB05, PB13,
    PB14, DK15, DK25, DK28), which pass.
11. **Figures that could not be re-measured here.** `tests/test_official.py` (16 tests, about 10 s) and the official evaluator's run times need the official package, which is
    not installed on this machine. Plain IQAE (2.0% at 2.04e5 calls, V2-14) was not re-run: it remains the published 200-run, alpha = 0.05 value.
12. **Dropped rows.** PA-05 and PA-06 (renaming the brief's "Table 7", point 2), DK34 (a colour flag on slide 6, not a claim: the orange marks our method throughout the
    deck), NEW-C2-01 and NEW-C2-02 (duplicates of B4R01 and B4R02), NEW-C1-03 (point 5) and NEW-C4-02 (point 7). The `dropped` list of `docs/claims_review_rows.json`
    keeps each one with its reason and its text as drafted (numbers not re-checked against the final documents).

## 9. Provenance and AI use

The rows were drafted by one agent per file or file chunk (seven), each starting from both earlier lists and the committed
results; two adversarial reviewers per batch then checked them, one for compliance with the rules above and one for every number
and its label (recomputed from the committed JSON), four completeness readers looked for affected sentences nobody had covered, one
editor per batch applied the findings and one consistency editor reconciled all rows (recurring values, naming, alpha
typesetting, overlapping rows). All of them were Claude Code (Sonnet 5.5, Stage 3) subagents working read-only on the reviewed files.
The mechanical checks are `analysis/check_claims_review.py` (quotes, lines, evidence strings, wording heuristics). The
authors are responsible for reviewing every proposed replacement before it enters the submission.
