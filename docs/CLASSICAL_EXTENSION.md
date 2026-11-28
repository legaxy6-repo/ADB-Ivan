# Classical benchmarking extension (Stage 1): exponential-tilt importance sampling vs IW-IQAE

Branch `feat/classical-benchmark-extension`. Code: [`jointloss/tilt.py`](../jointloss/tilt.py), [`tests/test_tilt.py`](../tests/test_tilt.py), [`analysis/benchmark_tilt.py`](../analysis/benchmark_tilt.py). Results: [`results/classical_extension/tilt_benchmark.md`](../results/classical_extension/tilt_benchmark.md) (tables) and `tilt_benchmark.json` (every measured number, seeds and settings; ratios, ranges and interpolations quoted in the text are derived from its cells as described where they appear). Everything here is additive: no existing file was changed.

> **Scope of every number below.** Quantum results are *ideal (noiseless) measurement-statistics emulation*, not hardware. Comparisons are at an equal **mean query budget** (one classical query = one sampled 3-year path; one quantum query = one application of the oracle A, `shots*(2k+1)` per round, as in `jointloss/iqae.py`). A query is not a gate count and not a run time. Target: the rare joint tail "both bonds exhausted". IQAE confidence is stated as alpha (alpha = 0.05 is the published v2 setting, alpha = 1e-6 the one the team adopted).

## 1. Summary

1. **The classical baseline in the published comparison was weak.** At the v2 budgets M = 56,376-222,714 the *exact* relative RMSE of i.i.d. importance sampling is 9.6-14.5% with the brief's proposal, 3.0-5.7% with the specified single-parameter exponential tilt (analytic, no sampling) and 1.2-1.9% with a **per-peril tilt** (same rule, one parameter per peril; an extension beyond the spec). Drawing the same paths from one scrambled Sobol sequence (same proposal, same number of paths, still practical) lowers the sampled RMSE of the per-peril tilt to 0.46-0.72%, 2.6-3.0× below i.i.d. (brief: 1.2-1.8×, single tilt: 1.5-2.3×). The strongest practical classical sampler we evaluated is therefore the per-peril tilt with scrambled Sobol points (a rain-major state order of its inverse CDF, one of four tried, would lower this RMSE by a further 4%-18% depending on scenario, section 5.10; the ratios below keep the original lexicographic order and are not adjusted for it).
2. **The published IW-IQAE accuracy (1.3-1.8%) is a typical 200-run value, not the long-run RMSE.** At alpha = 0.05 about 1 run in 2,000 returns a grossly wrong answer (adb-base: 49 of 100,000 runs with error above 50%, 95% CI 1 in 1,500 to 1 in 2,800; errors up to 2.2x the true value; an independent sweep (`analysis/independent_iqae_check.py`, `results/classical_extension/independent_iqae_check.json`; 36 cells x 20,000 runs) found every one of its 118 such runs, all at alpha = 0.05, had an interval that missed the truth), which swings the RMSE of 300-run blocks between 1.6% and 12.9%. Over 20,000 runs per cell the RMSE with the brief's proposal is 2.2-4.3% (1.3-2.9x the published values) although the median error stays near 1% (0.7-1.1%). At alpha = 1e-6, the setting the team adopted, none of 400,000 runs in the 20 main cells exceeds 50% error (worst 13.7%) and the brief-proposal RMSE is 1.4-2.6%.
3. **The ranking depends on which proposal the weighted oracle loads and which classical sampler it is compared with.** Classical RMSE / IW-IQAE RMSE at an equal mean query budget (ideal emulation, rare joint tail, range over the five scenarios; above 1 means IW-IQAE is more accurate). First number: IQAE alpha = 1e-6; in brackets alpha = 0.05, where the RMSE is inflated by a heavy tail of rare large errors (section 5.3 has the intervals):

| IW-IQAE proposal (weighted oracle) | i.i.d. IS, same proposal | Sobol IS, same proposal | strongest classical sampler (per-peril tilt, Sobol) |
|---|---|---|---|
| brief (oracle not built) | 5.26–9.57× (3.12–6.39×) | 3.76–8.45× (1.84–5.60×) | 0.28–0.44× (0.15–0.21×) |
| loss² (oracle built and costed) | 5.96–11.12× (3.08–6.64×) | 3.37–9.10× (1.63–3.10×) | 0.43–0.79× (0.15–0.45×) |
| single tilt (oracle not built) | 10.05–21.62× (1.69–4.26×) | 4.46–14.77× (0.75–2.27×) | 1.13–2.67× (0.15–0.58×) |
| per-peril tilt (oracle not built) | 10.43–20.13× (1.02–2.33×) | 3.81–7.74× (0.37–0.88×) | 3.81–7.74× (0.37–0.88×) |

At alpha = 1e-6 IW-IQAE with the brief's proposal is 2.3–3.6× less accurate than the strongest classical sampler, with the loss² proposal (the one oracle that has been built) 1.3–2.3× less accurate, with the specified single tilt loaded (7 register bits, not built) 1.1–2.7× more accurate and with the per-peril tilt (not built) 3.8–7.7× more accurate. The literal comparison the brief specifies, i.i.d. importance sampling with the single tilt against IW-IQAE with the brief's proposal, makes IW-IQAE 1.2–3.9× more accurate at alpha = 1e-6 (from 1.4× less to 2.6× more accurate at alpha = 0.05). The published 4-9x (per scenario 4.9-9.2x) compared the brief-proposal quantum run with the brief-proposal i.i.d. classical sampler. Nothing here is a speed-up claim: the ratios are per oracle query.
4. **The IQAE settings are untuned, and moving them is not free of consequence for the ranking.** Keeping alpha = 1e-6 and using 10 instead of 100 shots per round (settings fixed in `analysis/benchmark_tilt.py` before the run that produced them, which used fresh seeds; an earlier exploration of the settings on other seeds, not committed, suggested them) changes the IW-IQAE RMSE at the same mean calls by brief: 1.3-1.7×; single tilt: 1.3-1.7×; per-peril tilt: 1.4-1.6×; loss²: 1.4-1.6× (ratio of RMSEs, > 1 is better); with it the strongest-classical / IW-IQAE ratio becomes brief: 0.41–0.57×; single tilt: 1.82–3.48×; per-peril tilt: 5.55–12.44×; loss²: 0.67–1.14×, i.e. with the built loss² proposal the two sides are within about 1.5x of each other. The best classical sampler has its own untried gains (section 7), so neither side is at its best.
5. **With the same proposal on both sides the quantum run is ahead by a few times at alpha = 1e-6, not by orders of magnitude.** IW-IQAE with the per-peril tilt (alpha = 1e-6) is 3.8-7.7× more accurate than Sobol importance sampling with the same tilt, and 10.4-20.1× more accurate than i.i.d. importance sampling per query; at alpha = 0.05 the RMSE ratio against Sobol is 0.37-0.88× (the rare large errors cost the quantum side; on the median error it is still ahead 5.0-11.0×). The tilt helps both sides: from the brief's to the per-peril proposal the classical exact RMSE falls 5.5-12.2× and the IW-IQAE RMSE (alpha = 1e-6) 8.6-24.1×. At equal accuracy (adb-base, alpha = 1e-6, per-peril tilt on both sides) reaching RMSE 1% takes ~30,122 Sobol paths against 12,791 IW-IQAE calls (the smallest swept cell reaching it; interpolating the swept cells like the Sobol curve gives 9,538), a ratio of 2.4-3.2x; at 0.5% it is 2.7-4.2x. Sobol sampling converges like n^-0.70 (i.i.d. n^-0.50), IQAE like calls^-1, so the ratio grows with the accuracy asked for. Against i.i.d. sampling at the same accuracy the ratios are 15x (1%) and 26x (0.5%).
6. **What this does not show.** Nothing about gates or time (the only weighted oracle that was built and costed, 52 qubits and 24,545 CX per application of A, is for the loss² proposal; the brief's and the tilted ones are not built), nothing about noise, and this two-country, 3-year instance is solved exactly in under 1 ms (0.70-0.89 ms per scenario, section 5.6): the comparison is between black-box path sampling and oracle queries. The tilts are rare-tail tools: they are *worse* than the brief's proposal for expected loss and joint attachment, and on the other two tail targets the scrambled-Sobol baseline brings the classical side to parity or ahead of IW-IQAE (best-classical / IW-IQAE RMSE 0.38-1.07x at alpha = 1e-6 over the four proposals, section 5.7), removing the published advantage.

## 2. Setting and notation

Annual state s (100 states) with law p(s) and uncapped annual loss l(s) (USD m); the term path x = (s1, s2, s3) has i.i.d. years; its capped term state gives the payoff. S(x) = l(s1)+l(s2)+l(s3) is the uncapped path loss and L_max = 160 USD m the maximum term loss (2 x (earthquake + precipitation sub-limit), every scenario). The event A = {both bonds exhausted} needs the capped term loss to equal L_max, so A is contained in {S >= L_max}. a = P(A) = 3.9e-06 to 6.9e-05 across the five scenarios.

## 3. The proposals and estimators

**Single-parameter tilt (specified).** q(s) = p(s) exp(theta l(s)) / Z_q. *Large-deviation rule:* with Lambda(theta) = ln E_p[exp(theta l)], pick theta so that Lambda'(theta) = E_q[l] = L_max / 3: under q a typical year already carries a third of the loss needed over three years. This is the Esscher / Cramer exponential change of measure for the exceedance of a sum. For events {S_Y >= Y c} with the per-year level c fixed above E_p[l] it is logarithmically efficient as Y grows when Lambda'(theta) = c (Sadowsky and Bucklew 1990; Siegmund 1976 is the first-passage analogue). Here the threshold L_max is fixed and Y = 3, so the rule is a **heuristic**, and exact variances are always computed by enumeration. E_q[l] is increasing in theta (derivative Var_q[l]), so theta is found by bisection (`exp_tilt_proposal`, 0.25-0.30 ms). No sampling is involved.

**Likelihood ratio and unbiasedness.** For a path drawn from q^3, w(x) = prod_y p(s_y)/q(s_y) = Z^3 exp(-theta S(x)) with Z = E_p[exp(theta l)]. For any payoff f, E_q[f w] = sum_x q(x) f(x) p(x)/q(x) = E_p[f] because q > 0 wherever p > 0, so mean_i f(x_i) w(x_i) is unbiased, with exact one-sample relative variance relvar = E_p[f^2 w] / a^2 - 1 (i.i.d. relative RMSE at n paths = sqrt(relvar/n)). `tests/test_tilt.py` checks E_q[f w] against the exact targets to 1e-12 *by enumeration* for all five targets and scenarios, and relvar and W against an independent 100-state term-state DP for every target.

**Why W has a closed form.** The tilted weight depends on the path only through S(x), and is non-increasing in S for theta >= 0. On A, S >= L_max, and S = L_max is attained (state 99 = (4,4,1,1) in one year, loss-free years otherwise), so the largest weight on the event is **W = Z^3 exp(-theta L_max)** (theta >= 0) with no enumeration of the 10^6 paths (ratio to the enumerated maximum 1 +- 5e-15 in all scenarios). Since f^2 = f <= 1 and w <= W on A, **relvar <= W/a - 1**. With ideal (unsnapped) weights the same W normalises the importance-weighted amplitude encoding, whose gain over plain QAE is sqrt(1/W) (encoded amplitude a/W); with the repo's delta = 0.25 grid-snapped weights the normaliser is the snapped W computed by `weighted.encode()`. A consequence: ln W = 3 Lambda(theta) - theta L_max is minimised exactly at the rule's theta, so the rule also maximises the ideal quantum gain within the family. (The brief's proposal also has a closed form in this model, W = 8E/(E + L_max) with E = E_p[l]: p/q = 2E/(E + l) is a convex-log, decreasing function of the loss alone, so on A the largest weight is at the vertex (L_max, 0, 0); verified by test.)

**Per-peril tilt (extension).** The event needs the earthquake loss to reach its cap *and* the precipitation loss to reach its cap, but a rain trigger is rare per USD m of loss and an earthquake step is not. One theta on the total loss therefore under-tilts the rain triggers: the variance-optimal theta per USD m is about 0.22 for rain and 0.046 for earthquake in adb-base. `exp_tilt_peril_proposal` applies the same saddle-point rule to each peril, q ~ p exp(theta_quake l_quake + theta_rain l_rain) with E_q[l_quake] = L_quake/3 and E_q[l_rain] = L_rain/3 (damped Newton on the convex dual with a round-off-safe line search; no tuning; converges for every horizon 2-25 in all five scenarios; the rule is defined while E_p[peril loss] < cap/horizon, so in adb-rain-stress, where E_p[rain loss] = 0.79 against a cap of 20, horizons above 25 raise a ValueError), and W = Z^3 exp(-theta_quake L_quake - theta_rain L_rain) is again closed-form. *Disclosure:* the split was suggested by an oracle diagnostic (the CE-optimal proposal and a time-boxed CE side-check, section 5.9); the rule itself has no free parameter, and its exact variance is within 2.1e-04 (relative) of the best pair of thetas. adb-rain-cover has the same annual law as adb-base (only the loss scale differs, which the per-peril rule absorbs), so every M-independent per-peril-tilt quantity (a, relvar, W, gain, register bits) is identical in those two scenarios and the five scenarios contain four distinct problems for it (results at the budget M differ by a few percent only because M differs, 58,439 against 56,376).

**Scrambled-Sobol importance sampling (extension).** `sobol_is_estimate` keeps the proposal and the weights but takes the three uniforms of path i from one scrambled Sobol sequence (exactly M points; scipy's `qmc.Sobol`: linear matrix scramble plus digital shift, not Owen's nested scrambling) instead of i.i.d. uniforms. Every scrambled point is marginally uniform on a 2^-30 lattice, so the estimator is unbiased up to a relative lattice bias whose largest value over the five scenarios and five targets is 2.6e-5 (brief), 8.3e-6 (loss²), 2.3e-7 (single tilt) and 6.8e-8 (per-peril tilt; 7.5e-9 on the both-exhausted target), computed exactly from the lattice masses of the inverse CDF in the lexicographic state order (`analysis/tilt_exact_extras.py`, `results/classical_extension/tilt_exact_extras.json`); under the per-peril tilt the event is no longer rare under q (P_q(A) = 0.268 in adb-base and 0.205-0.276 over the five scenarios, same files), which is why the gain is large. It is practical and costs the same number of queries. The state order in which the inverse CDF visits the 100 annual states is arbitrary (lexicographic here); section 5.10 measures how much it matters.

**loss² proposal (v2).** q = 0.5 p + 0.5 normalise(p * loss²), the importance sampler of v2. It is the only proposal whose importance-weighted oracle has been built and costed (52 qubits; 24,545 CX for A and 55,288 CX for Q, `docs/V2_NOTES.md`), so it is the proposal against which an advantage that can be built *today* has to be judged. It is practical and is run here on both sides, with i.i.d. and Sobol sampling and with IW-IQAE.

**Oracle references (never headline results).** The CE-optimal i.i.d.-years product proposal (average over the years of the per-year marginal of p conditioned on the event) minimises a cross-entropy (KL), *not* the variance; `oracle_min_variance_product_proposal` solves the convex program for the exact variance minimiser among i.i.d.-years proposals. Both use the exact event law. They are reference points for product proposals and say nothing about the limits of other classical estimators (Sobol, conditioning, the exact solver).

## 4. What was run

* **Budgets.** M per scenario = the mean number of oracle calls of the published v2 IW-IQAE run (`results/v2_results.json`, brief's proposal, alpha = 0.05, 10% target): 58,439, 222,714, 64,777, 64,550, 56,376 for adb-base, adb-independent, adb-common-shock, adb-rain-stress, adb-rain-cover.
* **Estimators and labels.** *Practical* = uses only information available without the answer: classical IS with the brief, single-tilt, per-peril and loss² proposals, i.i.d. or scrambled Sobol (no pilot, no tuning, so no budget deduction). *Practical\** = IW-IQAE through `weighted.encode()` (delta = 0.25, `|bias_rel| < 1e-9` asserted) and `iqae.iqae()` (100 shots per round) at alpha = 0.05 and 1e-6: its stopping threshold eps = rel x exact encoded amplitude, as in v2, with `rel` calibrated on *tuning* seeds (about 32,000 emulated runs per cell, outside M) so that mean calls are within a few percent of M; the answer-free rule of section 5.8 changes the RMSE by at most 9% at alpha = 1e-6 and by up to 65% at alpha = 0.05 (heavy-tailed) over the 40 cells. *Oracle-assisted* = the CE and variance-minimising product proposals and the theta scans.
* **Replications and seeds.** Classical: 2000 replications per cell. IW-IQAE: 20,000 runs per cell; failure study 100,000 runs per configuration; sweep 20,000 runs per cell; Sobol sweep 1000, 1000, 800, 500, 300, 200 replications for n = 1,024, 4,096, 16,384, 65,536, 262,144, 1,048,576. Seeds: `SeedSequence([20261125, ...])` for tuning and `SeedSequence([20261128, scenario, section, ...])` for everything reported (all in the JSON). The published numbers are cited from `results/v2_results.json` (40 classical / 200 quantum replications) and never written into it.
* **Metrics.** Relative RMSE with a 95% bootstrap CI, relative bias +- SE, median, p95 and worst absolute relative error, the distribution of calls (mean, p5, p50, p95), the number of runs with error above 50% (Clopper-Pearson 95% CI), interval coverage, and classical wall-clock per estimate.

## 5. Results

### 5.1 Exact properties (enumeration of all 10^6 paths)

| scenario | a | theta (tilt) | theta quake / rain (peril) | relvar brief | relvar loss² | relvar tilt | relvar peril tilt | relvar CE product (ORACLE) | relvar min-variance product (ORACLE) |
|---|---|---|---|---|---|---|---|---|---|
| adb-base | 3.16e-05 | 0.0486 | 0.0462 / 0.2186 | 1208 | 587 | 158 | 19.7 | 20.0 | 14.9 |
| adb-independent | 3.92e-06 | 0.0553 | 0.0524 / 0.3199 | 4663 | 3084 | 731 | 31.5 | 30.2 | 26.3 |
| adb-common-shock | 4.40e-05 | 0.0452 | 0.0430 / 0.2186 | 999 | 515 | 158 | 18.6 | 18.7 | 13.6 |
| adb-rain-stress | 6.92e-05 | 0.0483 | 0.0462 / 0.1776 | 598 | 280 | 76 | 19.8 | 19.1 | 15.3 |
| adb-rain-cover | 3.16e-05 | 0.0590 | 0.0539 / 0.1093 | 1075 | 345 | 51 | 19.7 | 20.0 | 14.9 |

Exact i.i.d. relative RMSE at M, sqrt(relvar/M), scenarios in the order above: brief 0.144, 0.145, 0.124, 0.0963, 0.138; loss² 0.100, 0.118, 0.0892, 0.0659, 0.0782; tilt 0.0519, 0.0573, 0.0494, 0.0342, 0.0302; peril tilt 0.0184, 0.0119, 0.0169, 0.0175, 0.0187; CE product (oracle) 0.0185, 0.0116, 0.0170, 0.0172, 0.0188; min-variance product (oracle) 0.0160, 0.0109, 0.0145, 0.0154, 0.0163. The peril tilt is within 4.4% of the CE proposal (below it in 3 of 5 scenarios) and 20%-36% above the variance-minimising product proposal in variance (10%-17% in RMSE).

Amplitude gain sqrt(1/W): ideal weights, then the repo's delta = 0.25 grid (with the log-weight register width):

| scenario | brief ideal | brief delta=0.25 | single tilt ideal | single tilt delta=0.25 | per-peril tilt ideal | per-peril tilt delta=0.25 | loss² ideal | loss² delta=0.25 |
|---|---|---|---|---|---|---|---|---|
| adb-base | 2.45 | 2.64 (6 bits) | 12.99 | 12.95 (7 bits) | 35.48 | 32.69 (8 bits) | 4.26 | 3.99 (6 bits) |
| adb-independent | 2.45 | 2.64 (6 bits) | 17.52 | 15.83 (7 bits) | 82.25 | 72.76 (8 bits) | 4.38 | 4.00 (6 bits) |
| adb-common-shock | 2.45 | 2.64 (6 bits) | 10.94 | 9.26 (7 bits) | 30.78 | 30.70 (7 bits) | 4.17 | 4.33 (6 bits) |
| adb-rain-stress | 2.32 | 2.20 (6 bits) | 12.50 | 11.57 (7 bits) | 23.39 | 20.51 (7 bits) | 4.18 | 4.33 (6 bits) |
| adb-rain-cover | 2.46 | 2.49 (6 bits) | 22.36 | 19.57 (7 bits) | 35.48 | 32.69 (8 bits) | 4.65 | 4.74 (6 bits) |

Snapping to the delta = 0.25 grid costs 0.3%-15% of the single tilt's gain and 0.2%-12% of the per-peril tilt's (W is inflated by up to 40% for the single tilt), and a finer grid does not help monotonically (delta = 0.125 rounds differently, see the JSON). Every encoded proposal is exactly unbiased (|bias_rel| < 1e-9). The variance-minimising proposal has a poor gain (5.5-19.5 ideal) because the quantum gain depends on the worst-case weight, the classical variance on the average.

### 5.2 Equal mean query budget M, five scenarios, both alpha (relative RMSE)

Classical (recomputed, 2,000 replications each, sampled RMSE; published value for reference):

| scenario | M | published best classical (40 reps) | IS brief i.i.d. | IS single tilt i.i.d. | IS per-peril tilt i.i.d. | IS loss² i.i.d. | IS brief Sobol | IS single tilt Sobol | IS per-peril tilt Sobol | IS loss² Sobol |
|---|---|---|---|---|---|---|---|---|---|---|
| adb-base | 58,439 | 0.117 | 0.143 | 0.0516 | 0.0181 | 0.101 | 0.0952 | 0.0277 | 0.0071 | 0.0532 |
| adb-independent | 222,714 | 0.149 | 0.148 | 0.0586 | 0.0117 | 0.115 | 0.121 | 0.0379 | 0.0046 | 0.0988 |
| adb-common-shock | 64,777 | 0.117 | 0.122 | 0.0501 | 0.0165 | 0.0901 | 0.0699 | 0.0224 | 0.0056 | 0.0387 |
| adb-rain-stress | 64,550 | 0.0721 | 0.0959 | 0.0351 | 0.0178 | 0.0666 | 0.0550 | 0.0149 | 0.0064 | 0.0310 |
| adb-rain-cover | 56,376 | 0.142 | 0.136 | 0.0311 | 0.0180 | 0.0775 | 0.0970 | 0.0136 | 0.0072 | 0.0427 |

IW-IQAE at mean calls = M (20,000 runs per cell; RMSE, with median error and number of runs above 50% error in brackets):

| scenario | published IW-IQAE (brief, 0.05, 200 runs) | brief a=0.05 | single tilt a=0.05 | per-peril tilt a=0.05 | loss² a=0.05 | brief a=1e-6 | single tilt a=1e-6 | per-peril tilt a=1e-6 | loss² a=1e-6 |
|---|---|---|---|---|---|---|---|---|---|
| adb-base | 0.0180 | 0.0433 (0.0104; 14) | 0.0122 (0.0023; 2) | 0.0081 (0.0009; 0) | 0.0246 (0.0067; 8) | 0.0238 (0.0128; 0) | 0.0049 (0.0027; 0) | 0.0017 (0.0010; 0) | 0.0137 (0.0084; 0) |
| adb-independent | 0.0170 | 0.0217 (0.0079; 1) | 0.0299 (0.0013; 12) | 0.0100 (0.0003; 3) | 0.0319 (0.0052; 7) | 0.0144 (0.0093; 0) | 0.0026 (0.0015; 0) | 0.0006 (0.0003; 0) | 0.0109 (0.0061; 0) |
| adb-common-shock | 0.0127 | 0.0365 (0.0077; 13) | 0.0122 (0.0025; 2) | 0.0117 (0.0008; 6) | 0.0127 (0.0048; 2) | 0.0145 (0.0096; 0) | 0.0050 (0.0031; 0) | 0.0013 (0.0008; 0) | 0.0107 (0.0057; 0) |
| adb-rain-stress | 0.0148 | 0.0299 (0.0074; 12) | 0.0160 (0.0014; 3) | 0.0174 (0.0008; 4) | 0.0190 (0.0040; 6) | 0.0144 (0.0092; 0) | 0.0026 (0.0016; 0) | 0.0017 (0.0010; 0) | 0.0081 (0.0046; 0) |
| adb-rain-cover | 0.0182 | 0.0417 (0.0113; 6) | 0.0182 (0.0014; 7) | 0.0082 (0.0009; 2) | 0.0246 (0.0057; 7) | 0.0258 (0.0139; 0) | 0.0027 (0.0016; 0) | 0.0018 (0.0010; 0) | 0.0127 (0.0071; 0) |

Bootstrap CIs, bias, p95, worst error, interval coverage and the calls distribution (mean, p5, p50, p95) are in `tilt_benchmark.md` sections 2 and 4; the mean calls of every cell are within 2.2% of M. The calls are widely spread (adb-base, per-peril tilt, alpha = 1e-6: mean 57.8k, p5-p95 32.8k-86.2k) because IQAE's schedule moves in steps of about 2-3x; matching the mean to M dithers between steps.

### 5.3 Classical RMSE / IW-IQAE RMSE at equal queries (> 1 means IW-IQAE is more accurate)

Range over the five scenarios of classical RMSE / IW-IQAE RMSE. Rows: the proposal loaded into the weighted oracle. Columns: the classical sampler. Bold: the same proposal on both sides. The i.i.d. columns are the exact sqrt(relvar/n) of the delta-snapped proposal the weighted oracle actually loads, at the cell's realized mean calls (exact, no sampling noise); the Sobol columns are sampled RMSEs at exactly M paths with the unsnapped proposal (snapping changes the exact RMSE by at most 6.2%, in favour of the snapped one for the brief's proposal). 'Strongest' = the lowest sampled RMSE of the eight classical cells (the per-peril tilt with Sobol points in all five scenarios; per scenario in `tilt_benchmark.md` section 3).

alpha = 1e-06:

| quantum side | i.i.d. brief | i.i.d. single tilt | i.i.d. per-peril tilt | i.i.d. loss² | Sobol brief | Sobol single tilt | Sobol per-peril tilt | Sobol loss² | strongest classical |
|---|---|---|---|---|---|---|---|---|---|
| IW-IQAE brief (oracle not built) | **5.26–9.57×** | 1.18–3.88× | 0.73–1.23× | 2.94–8.44× | **3.76–8.45×** | 0.53–2.64× | 0.28–0.44× | 1.65–6.88× | 0.28–0.44× |
| IW-IQAE single tilt (oracle not built) | 23.28–53.30× | **10.05–21.62×** | 3.39–6.99× | 16.82–47.01× | 13.94–47.37× | **4.46–14.77×** | 1.13–2.67× | 7.72–38.54× | 1.13–2.67× |
| IW-IQAE per-peril tilt (oracle not built) | 57.57–231.52× | 17.24–93.92× | **10.43–20.13×** | 36.99–204.19× | 32.76–203.63× | 7.66–63.49× | **3.81–7.74×** | 18.48–165.67× | 3.81–7.74× |
| IW-IQAE loss² (oracle built and costed) | 9.83–12.61× | 2.40–5.11× | 1.10–2.20× | **5.96–11.12×** | 6.56–11.19× | 1.08–3.49× | 0.43–0.79× | **3.37–9.10×** | 0.43–0.79× |

alpha = 0.05:

| quantum side | i.i.d. brief | i.i.d. single tilt | i.i.d. per-peril tilt | i.i.d. loss² | Sobol brief | Sobol single tilt | Sobol per-peril tilt | Sobol loss² | strongest classical |
|---|---|---|---|---|---|---|---|---|---|
| IW-IQAE brief (oracle not built) | **3.12–6.39×** | 0.73–2.59× | 0.43–0.59× | 1.82–5.64× | **1.84–5.60×** | 0.33–1.75× | 0.15–0.21× | 1.02–4.56× | 0.15–0.21× |
| IW-IQAE single tilt (oracle not built) | 4.61–11.06× | **1.69–4.26×** | 0.40–1.52× | 3.91–8.48× | 3.45–7.80× | **0.75–2.27×** | 0.15–0.58× | 1.94–4.36× | 0.15–0.58× |
| IW-IQAE per-peril tilt (oracle not built) | 5.62–16.85× | 2.03–6.49× | **1.02–2.33×** | 3.61–12.93× | 3.15–12.16× | 0.85–3.79× | **0.37–0.88×** | 1.78–9.89× | 0.37–0.88× |
| IW-IQAE loss² (oracle built and costed) | 4.32–9.18× | 1.24–3.96× | 0.38–1.34× | **3.08–6.64×** | 2.90–5.51× | 0.55–1.76× | 0.15–0.45× | **1.63–3.10×** | 0.15–0.45× |

At alpha = 0.05 the IW-IQAE RMSE is inflated by a heavy tail of rare large errors and is poorly determined: the intervals of the ratios (the two 95% bootstrap intervals combined, `tilt_benchmark.md` section 3) are wide. For the per-peril tilt against Sobol the ratio's interval contains 1 in 2 of 5 scenarios (adb-base, adb-rain-cover), and for the brief's proposal against the strongest classical sampler the intervals run from 0.12 to 0.30. A larger run (100,000 runs, adb-base, section 5.4) moves the per-peril RMSE from 0.0081 to 0.0116. Read alpha = 0.05 through the median and p95 errors. On the median error at alpha = 0.05 the same-proposal ratios are 5.0-20.4x against Sobol and 8.0-32.3x against i.i.d. (at alpha = 1e-6: 4.1-17.5x and 6.5-27.7x); against the strongest classical sampler the brief's proposal is at 0.39–0.58× on the median error at alpha = 0.05 (0.33–0.47× at alpha = 1e-6).

### 5.4 Gross errors and RMSE instability (adb-base, 100,000 runs per configuration)

| proposal | alpha | runs with error > 50% | worst error | RMSE (all runs) | median error | RMSE of 300-run blocks: min / median / max |
|---|---|---|---|---|---|---|
| brief | 0.05 | 49 (4.9e-04; 95% CI 3.6e-04-6.5e-04) | 2.215 | 0.0369 | 0.0104 | 0.0160 / 0.0211 / 0.129 |
| brief | 1e-06 | 0 (0.0e+00; 95% CI 0.0e+00-3.7e-05) | 0.174 | 0.0239 | 0.0127 | 0.0195 / 0.0239 / 0.0288 |
| single tilt | 0.05 | 28 (2.8e-04; 95% CI 1.9e-04-4.0e-04) | 2.494 | 0.0194 | 0.0023 | 0.0037 / 0.0052 / 0.144 |
| single tilt | 1e-06 | 0 (0.0e+00; 95% CI 0.0e+00-3.7e-05) | 0.0322 | 0.0049 | 0.0027 | 0.0042 / 0.0049 / 0.0056 |
| per-peril tilt | 0.05 | 8 (8.0e-05; 95% CI 3.5e-05-1.6e-04) | 1.581 | 0.0116 | 0.0009 | 0.0015 / 0.0038 / 0.0919 |
| per-peril tilt | 1e-06 | 0 (0.0e+00; 95% CI 0.0e+00-3.7e-05) | 0.0107 | 0.0017 | 0.0010 | 0.0015 / 0.0017 / 0.0020 |
| loss² | 0.05 | 32 (3.2e-04; 95% CI 2.2e-04-4.5e-04) | 1.207 | 0.0237 | 0.0067 | 0.0116 / 0.0181 / 0.0808 |
| loss² | 1e-06 | 0 (0.0e+00; 95% CI 0.0e+00-3.7e-05) | 0.0747 | 0.0138 | 0.0083 | 0.0123 / 0.0138 / 0.0157 |

At alpha = 0.05 the RMSE is a poor summary: report the median, p95 and the gross-error rate with it. (alpha bounds, but does not eliminate, the probability that the final interval misses the amplitude; IQAE only intersects intervals, so one missed round fixes a wrong bracket and the midpoint can be many stopping half-widths off.)

### 5.5 Accuracy versus queries, adb-base (query complexity)

Scrambled-Sobol importance sampling, relative RMSE versus n (replications 1000, 1000, 800, 500, 300, 200):

| proposal | n=1,024 | n=4,096 | n=16,384 | n=65,536 | n=262,144 | n=1,048,576 | log-log slope |
|---|---|---|---|---|---|---|---|
| brief | 1.016 | 0.518 | 0.230 | 0.0826 | 0.0258 | 0.0089 | -0.69 |
| single tilt | 0.360 | 0.154 | 0.0623 | 0.0247 | 0.0082 | 0.0030 | -0.69 |
| per-peril tilt | 0.1000 | 0.0399 | 0.0152 | 0.0059 | 0.0022 | 0.0008 | -0.70 |
| loss² | 0.738 | 0.327 | 0.136 | 0.0440 | 0.0163 | 0.0062 | -0.70 |

Queries needed for a relative RMSE, per-peril tilt on both sides. IW-IQAE (alpha = 1e-6): the smallest swept cell, of 11 precision targets x 20,000 runs, whose measured RMSE reaches the target (a coarse upper bound), and the log-log interpolation between the two bracketing cells (the same treatment as Sobol's); Sobol: log-log interpolation of the table above over a grid of 4x-spaced sizes. Against a direct Sobol run at exactly M = 58,439 paths (2,000 replications) this interpolation is too low: the RMSE measured there is 3.7-11.6% above it for the four proposals, i.e. 5.6-17.4% in n (per-peril tilt 11.6% and 17.4%; 10.8% in n on average), so the column is probably optimistic for the classical side (the gap was measured at M only, not at the sizes of the table). Each single gap is uncertain by about 8-10% in n and the average by about 4.5% (95%, from the bootstrap half-widths of 4.6-6.4% of the two bracketing sweep cells and 2.9-3.1% of the direct run); a cubic spline or PCHIP through the six cells gives the same RMSE at M as the interpolation to within 0.8%, so smoother interpolation does not close the gap, and its cause (sampling noise, or that all swept sizes are powers of two and M is not) was not tested (`analysis/tilt_exact_extras.py`, `results/classical_extension/tilt_exact_extras.json`):

| target RMSE | i.i.d. paths (exact) | Sobol paths (interp.) | IW-IQAE calls (smallest cell) | IW-IQAE calls (interp.) | i.i.d. / IW-IQAE | Sobol / IW-IQAE (cell-interp.) |
|---|---|---|---|---|---|---|
| 5.0% | 7,875 | 2,912 | 2,298 | 2,211 | 3x | 1.3-1.3x |
| 2.0% | 49,216 | 11,032 | 5,782 | 5,078 | 9x | 1.9-2.2x |
| 1.0% | 196,863 | 30,122 | 12,791 | 9,538 | 15x | 2.4-3.2x |
| 0.5% | 787,454 | 81,899 | 30,264 | 19,439 | 26x | 2.7-4.2x |
| 0.2% | 4,921,586 | 291,971 | 84,599 | 49,581 | 58x | 3.5-5.9x |

The same tables for the other proposals and for alpha = 0.05 are in `tilt_benchmark.md` section 6. The IW-IQAE RMSE falls like calls^-1.0 (fitted slope -1.06, per-peril tilt, adb-base) while the Sobol RMSE falls like n^-0.7, so the ratio grows slowly with the accuracy asked for. At alpha = 0.05 the RMSE of the sweep cells is held up by a heavy tail of rare large errors, so the accuracy-versus-queries comparison is meaningful at alpha = 1e-6 (and on median errors).

### 5.6 Classical wall-clock per estimate

Median over 100 estimates at n = M, one scenario at a time, single process (re-measured on an otherwise idle machine, CPU load 6% before the pass, `results/classical_extension/regeneration_check.json`, step tilt_timing; the wall-clock block of `tilt_benchmark.json` was measured while the Stage 2 benchmark was running, that is under shared load): adb-base: i.i.d. 3.0 / 3.3 / 3.9 / 3.1 ms (brief/tilt/peril/loss²), Sobol 3.9 ms (peril); adb-independent: i.i.d. 13.6 / 15.5 / 18.7 / 14.3 ms (brief/tilt/peril/loss²), Sobol 17.0 ms (peril); adb-common-shock: i.i.d. 3.9 / 4.2 / 4.7 / 4.0 ms (brief/tilt/peril/loss²), Sobol 4.9 ms (peril); adb-rain-stress: i.i.d. 3.7 / 4.2 / 4.7 / 3.7 ms (brief/tilt/peril/loss²), Sobol 4.7 ms (peril); adb-rain-cover: i.i.d. 3.1 / 3.9 / 4.4 / 3.0 ms (brief/tilt/peril/loss²), Sobol 3.8 ms (peril). Building a tilt takes 0.25-0.30 ms (the per-peril tilt 0.17-0.30 ms). The exact solver (all five targets, by enumeration) takes a median of 0.70-0.89 ms per scenario on the same machine. No emulated-IQAE run time is reported: it is not hardware performance.

### 5.7 Other targets (adb-base; the tilts were designed for the both-exhausted event only)

i.i.d. numbers are exact (enumeration, RMSE at the v2 budget M of the target); Sobol numbers are sampled (2,000 replications, one scrambled Sobol sequence of exactly M paths, the same estimator as for the rare tail). 'Best classical' is the lowest RMSE of the eight cells (four proposals x {i.i.d., Sobol}).

| target | M | published best classical | IS brief i.i.d. | IS single tilt i.i.d. | IS per-peril tilt i.i.d. | IS loss² i.i.d. | IS brief Sobol | IS single tilt Sobol | IS per-peril tilt Sobol | IS loss² Sobol | best classical here |
|---|---|---|---|---|---|---|---|---|---|---|---|
| expected_loss_usd_m | 1,549 | 0.0047 (Stratified IS) | 0.0268 | 0.0531 | 0.0898 | 0.0334 | 0.0040 | 0.0149 | 0.0457 | 0.0067 | brief Sobol: 0.0040 |
| joint_attachment_prob | 5,827 | 0.0283 (Stratified IS) | 0.0427 | 0.0950 | 0.0714 | 0.0642 | 0.0159 | 0.0556 | 0.0502 | 0.0303 | brief Sobol: 0.0159 |
| loss_exceed_T_prob | 5,544 | 0.0451 (Stratified IS) | 0.0450 | 0.0405 | 0.0732 | 0.0362 | 0.0165 | 0.0209 | 0.0440 | 0.0134 | loss² Sobol: 0.0134 |
| stop_loss_usd_m | 6,553 | 0.0387 (Stratified IS) | 0.0465 | 0.0232 | 0.0454 | 0.0309 | 0.0129 | 0.0099 | 0.0218 | 0.0081 | loss² Sobol: 0.0081 |

IW-IQAE on the two tail targets (20,000 runs per cell, mean calls ~ M), as classical-best RMSE / IW-IQAE RMSE (> 1: IW-IQAE more accurate):

| target | alpha | best classical | IW-IQAE brief | IW-IQAE single tilt | IW-IQAE per-peril tilt | IW-IQAE loss² |
|---|---|---|---|---|---|---|
| loss_exceed_T_prob | 0.05 | loss² Sobol: 0.0134 | 0.0236 (0.57x) | 0.0184 (0.73x) | 0.0336 (0.40x) | 0.0163 (0.82x) |
| loss_exceed_T_prob | 1e-06 | loss² Sobol: 0.0134 | 0.0152 (0.88x) | 0.0134 (1.00x) | 0.0278 (0.48x) | 0.0125 (1.07x) |
| stop_loss_usd_m | 0.05 | loss² Sobol: 0.0081 | 0.0226 (0.36x) | 0.0145 (0.56x) | 0.0192 (0.42x) | 0.0126 (0.65x) |
| stop_loss_usd_m | 1e-06 | loss² Sobol: 0.0081 | 0.0215 (0.38x) | 0.0077 (1.06x) | 0.0163 (0.50x) | 0.0125 (0.65x) |

The single tilt helps the stop-loss (exact i.i.d. 0.0232 vs 0.0465 for the brief's proposal; the stratified IS in the published table is 0.039); for P(L > 80m) the v2 loss² sampler is the best i.i.d. choice (0.0362, single tilt 0.0405). Both tilts are **worse** than the brief's proposal on expected loss and joint attachment, and the per-peril tilt is worse than the single tilt on P(L > 80m) and the stop-loss. They are rare-tail tools, not general-purpose proposals. Scrambled Sobol points improve the classical side on all four targets (best classical: P(L > 80m) 0.0134 with loss² Sobol; stop-loss 0.0081 with loss² Sobol; best i.i.d. 0.0362 and 0.0232). Against IW-IQAE with the brief's proposal at alpha = 1e-6 (0.0152 and 0.0215) the classical side is therefore ahead on both targets, and the best-classical / IW-IQAE ratios over the four oracle proposals are 0.38-1.07x at alpha = 1e-6 (parity or classical ahead), so the 2-3x advantage over "the best classical method" that the published tables show for these two targets does not survive a Sobol baseline.

### 5.8 Is the exact-amplitude stopping threshold flattering IW-IQAE? (all scenarios)

| alpha | proposal | RMSE answer-free / fixed-eps (range over 5 scenarios) | median answer-free / fixed-eps | runs above 50% error (answer-free, 100,000 runs) |
|---|---|---|---|---|
| 0.05 | brief | 0.59-1.00 | 1.00-1.09 | 32 |
| 0.05 | tilt | 0.54-1.30 | 1.00-1.09 | 19 |
| 0.05 | peril | 0.58-1.55 | 0.95-1.00 | 14 |
| 0.05 | loss2 | 0.74-1.65 | 0.96-1.03 | 14 |
| 1e-06 | brief | 1.03-1.08 | 1.00-1.03 | 0 |
| 1e-06 | tilt | 0.94-0.97 | 0.87-1.02 | 0 |
| 1e-06 | peril | 0.97-1.02 | 0.98-1.02 | 0 |
| 1e-06 | loss2 | 0.96-1.05 | 0.94-1.06 | 0 |

Stopping on max(rel x interval lower bound, floor) (`iqae_adaptive`) never uses the exact amplitude for the threshold; rel is recalibrated on tuning seeds to mean calls ~ M. At alpha = 1e-6 the RMSE agrees with the fixed-eps rule to within 9% in all 20 cells; at alpha = 0.05 the RMSE differs by up to 65% (heavy-tailed: gross-error counts of a few per 20,000 runs), while the median error agrees to within 13% in all 40 cells, although the answer-free rule also spends alpha over more rounds (its worst-case round count comes from the absolute floor), so it is not a pure change of the stopping threshold.

### 5.9 Oracle diagnostics, IQAE settings and a time-boxed CE side-check

* **theta is nearly optimal inside each family** (oracle diagnostic, exact variances): the single-theta rule is within 0.6% of the best theta, with relvar within 0.03% of the family minimum; the per-peril rule is within 2.1e-04 (relative) of the best pair. But the single-theta variance is **very sensitive** to theta: at 0.75x / 1.25x the rule's theta the relvar is 1.7x / 1.8x higher in adb-base, and at 2x it is 9x *worse than plain Monte Carlo*. A noisy, pilot-tuned theta can lose most of the benefit.
* **IQAE settings are untuned in the main rows** (repo defaults: 100 shots per round, alpha as stated). Two further settings with alpha unchanged at 1e-6 (25 and 10 shots per round) were declared before the run and are shown for every scenario and proposal; two larger-alpha settings (1e-4 and 1e-3 with 25 shots) were run on adb-base only. Mean calls are recalibrated to ~ M in every cell (20,000 runs per cell). RMSE / median error, with the ratio of the strongest classical sampler's RMSE to the IW-IQAE RMSE (> 1: IW-IQAE ahead):

| scenario | IW-IQAE proposal | alpha = 1e-6, 100 shots | 25 shots | 10 shots |
|---|---|---|---|---|
| adb-base | brief | 0.0238 / 0.0128 (0.30x) | 0.0157 / 0.0099 (0.45x) | 0.0142 / 0.0095 (0.50x) |
| adb-base | single tilt | 0.0049 / 0.0027 (1.44x) | 0.0031 / 0.0021 (2.28x) | 0.0030 / 0.0020 (2.39x) |
| adb-base | per-peril tilt | 0.0017 / 0.0010 (4.06x) | 0.0012 / 0.0008 (5.89x) | 0.0012 / 0.0008 (6.06x) |
| adb-base | loss² | 0.0137 / 0.0084 (0.52x) | 0.0104 / 0.0070 (0.68x) | 0.0099 / 0.0067 (0.72x) |
| adb-independent | brief | 0.0144 / 0.0093 (0.32x) | 0.0112 / 0.0075 (0.41x) | 0.0112 / 0.0075 (0.41x) |
| adb-independent | single tilt | 0.0026 / 0.0015 (1.80x) | 0.0019 / 0.0012 (2.44x) | 0.0017 / 0.0012 (2.69x) |
| adb-independent | per-peril tilt | 0.0006 / 0.0003 (7.74x) | 0.0004 / 0.0003 (11.56x) | 0.0004 / 0.0002 (12.44x) |
| adb-independent | loss² | 0.0109 / 0.0061 (0.43x) | 0.0078 / 0.0050 (0.59x) | 0.0069 / 0.0048 (0.67x) |
| adb-common-shock | brief | 0.0145 / 0.0096 (0.39x) | 0.0114 / 0.0075 (0.50x) | 0.0116 / 0.0081 (0.49x) |
| adb-common-shock | single tilt | 0.0050 / 0.0031 (1.13x) | 0.0033 / 0.0021 (1.69x) | 0.0031 / 0.0022 (1.82x) |
| adb-common-shock | per-peril tilt | 0.0013 / 0.0008 (4.21x) | 0.0010 / 0.0006 (5.83x) | 0.0009 / 0.0006 (6.04x) |
| adb-common-shock | loss² | 0.0107 / 0.0057 (0.53x) | 0.0075 / 0.0048 (0.75x) | 0.0067 / 0.0046 (0.85x) |
| adb-rain-stress | brief | 0.0144 / 0.0092 (0.44x) | 0.0112 / 0.0077 (0.57x) | 0.0112 / 0.0077 (0.57x) |
| adb-rain-stress | single tilt | 0.0026 / 0.0016 (2.42x) | 0.0022 / 0.0014 (2.97x) | 0.0020 / 0.0014 (3.12x) |
| adb-rain-stress | per-peril tilt | 0.0017 / 0.0010 (3.81x) | 0.0012 / 0.0008 (5.52x) | 0.0012 / 0.0008 (5.55x) |
| adb-rain-stress | loss² | 0.0081 / 0.0046 (0.79x) | 0.0055 / 0.0038 (1.16x) | 0.0056 / 0.0039 (1.14x) |
| adb-rain-cover | brief | 0.0258 / 0.0139 (0.28x) | 0.0179 / 0.0120 (0.40x) | 0.0158 / 0.0108 (0.46x) |
| adb-rain-cover | single tilt | 0.0027 / 0.0016 (2.67x) | 0.0022 / 0.0014 (3.33x) | 0.0021 / 0.0014 (3.48x) |
| adb-rain-cover | per-peril tilt | 0.0018 / 0.0010 (4.05x) | 0.0013 / 0.0009 (5.71x) | 0.0012 / 0.0008 (5.96x) |
| adb-rain-cover | loss² | 0.0127 / 0.0071 (0.57x) | 0.0091 / 0.0057 (0.80x) | 0.0081 / 0.0054 (0.89x) |

Across the five scenarios, 10 shots per round changes the IW-IQAE RMSE at the same mean calls by brief 1.3-1.7×; single tilt 1.3-1.7×; per-peril tilt 1.4-1.6×; loss² 1.4-1.6× (ratio of RMSEs, > 1 is better), and 25 shots by brief 1.3-1.5×; single tilt 1.2-1.6×; per-peril tilt 1.4-1.5×; loss² 1.3-1.5×. Strongest-classical / IW-IQAE at 100 / 25 / 10 shots: brief 0.28–0.44× / 0.40–0.57× / 0.41–0.57×; single tilt 1.13–2.67× / 1.69–3.33× / 1.82–3.48×; per-peril tilt 3.81–7.74× / 5.52–11.56× / 5.55–12.44×; loss² 0.43–0.79× / 0.59–1.16× / 0.67–1.14×. With alpha unchanged the number of runs above 50% error is 0 of 800,000 and the worst error is 15.7%.

Larger alpha (adb-base only): RMSE / median error (runs above 50% error out of 20,000); these RMSEs are dominated by single gross errors, so the median is the more stable column:

| proposal | alpha=1e-6, 100 shots (RMSE; runs above 50%) | alpha=1e-4, 25 shots | alpha=1e-3, 25 shots |
|---|---|---|---|
| brief | 0.0238 (0) | 0.0132 / 0.0088 (0) | 0.0120 / 0.0079 (0) |
| single tilt | 0.0049 (0) | 0.0026 / 0.0017 (0) | 0.0029 / 0.0016 (0) |
| per-peril tilt | 0.0017 (0) | 0.0018 / 0.0007 (0) | 0.0010 / 0.0006 (0) |
| loss² | 0.0137 (0) | 0.0094 / 0.0061 (0) | 0.0109 / 0.0055 (1) |

Worst errors in these larger-alpha cells reach 95%, against 14% at alpha = 1e-6 with 100 shots. Neither side is at its best in the main rows: the repo's IQAE settings are untuned (and alpha = 1e-6 is a safety choice of the official entry), while the classical side has the further gains of sections 5.10 and 7. Every cell that was run is shown (no selection among them), but the settings of 10 and 25 shots were fixed in `analysis/benchmark_tilt.py` before this run, after an earlier exploration on other seeds that is not committed; the cells use fresh seeds, but the setting is not independent of that exploration, so read it as a cheaply found better setting, not a tuned optimum.

* **Practical cross-entropy refinement (time-boxed side-check; `analysis/ce_side_check.py`, `results/classical_extension/ce_side_check.json`).** Pilot-and-refine estimators seeded from the single tilt, every pilot path counted in M = 58,439 on adb-base (4,000 evaluation replications on fresh seeds, separate from the tuning seeds): a generic 100-state one-stage CE with defensive mixing and tempered weights (10,000-path pilot) reached RMSE 0.0241 (95% bootstrap interval 0.0236-0.0246; 0.0246 from the exact variances of the 4,000 final proposals); a two-parameter (earthquake / rain) exponential-family CE fitted from a 1,000-path pilot (about 22 event hits) reached 0.0187 (0.0184-0.0191; 0.0186 likewise), against 0.0519 for the plain tilt (exact). Caveats: hyper-parameters were scored with exact enumeration (fixed constants in the script, the argmin of the tuning grids on separate tuning seeds) and the two-parameter family was chosen after seeing the oracle q*; the multi-level variant is fragile (on the tuning seeds, 37 of 48 configurations with elite fraction 0.05 beat the plain tilt, none of 48 with 0.1 and none of 48 with 0.2). It independently shows that the single tilt is mis-specified for the rain triggers, which the analytic per-peril tilt fixes without a pilot.

### 5.10 The state order of the Sobol inverse CDF (a free change to the strongest classical sampler)

The scrambled Sobol sampler maps each uniform to an annual state through the inverse CDF of the proposal; the order in which that CDF visits the 100 states is arbitrary (the main rows use the repo's lexicographic order). Four orders were compared with the same scramble seeds (2000 replications per cell, M paths): lexicographic, sorted by annual loss, rain-major and quake-major (sorted by one peril's loss, then the other's). RMSE ratio to the lexicographic order (< 1: better), per-peril tilt and brief's proposal:

| scenario | per-peril: loss-sorted | per-peril: rain-major | per-peril: quake-major | brief: loss-sorted | brief: rain-major | brief: quake-major |
|---|---|---|---|---|---|---|
| adb-base | 1.02 | 0.91 | 1.00 | 1.03 | 1.06 | 1.00 |
| adb-independent | 0.92 | 0.88 | 0.93 | 1.02 | 1.04 | 1.00 |
| adb-common-shock | 0.96 | 0.96 | 0.98 | 1.03 | 1.07 | 1.01 |
| adb-rain-stress | 1.01 | 0.82 | 0.95 | 1.01 | 1.00 | 1.00 |
| adb-rain-cover | 0.97 | 0.96 | 1.00 | 1.02 | 1.03 | 1.02 |

For the per-peril tilt the rain-major order lowers the RMSE in every scenario (0.82–0.96× of the lexicographic RMSE); sorting by annual loss and quake-major are neutral to slightly better (0.92–1.02× and 0.93–1.00×). For the brief's proposal no order helps (1.00–1.07×). Rain-major was one of four orders tried (all four are reported), and it is the best of them for the per-peril tilt, so a gain of this size is the best of four options and may be somewhat optimistic; it was found after the main runs and was not adopted in them. The strongest classical sampler used in the ratios therefore overstates its own RMSE by up to 18%, and every IW-IQAE advantage against it is up to 22% too large: with the rain-major order the same-tilt ratio at alpha = 1e-6 would be 3.1–6.8× instead of 3.8–7.7×, and the brief's proposal would be 0.27–0.37× of the strongest classical RMSE instead of 0.28–0.44×. No ranking in this note changes sign. Adopting the order in the main rows is a cheap, conservative change (it needs a re-run of the Sobol cells); each cell's 95% bootstrap interval is about +-3% of its RMSE (2.9-3.7% over the 40 cells), so single entries are noisy at the level of a few percent.

## 6. Verification

* `python -m pytest tests/test_tilt.py -q`: 164 tests, about 17 s, no `QJLB_ROOT` needed: q is a valid proposal, theta satisfies its rule, E_q[f w] equals the exact targets to 1e-12 by enumeration for every target and scenario, closed-form W equals the enumerated W, `encode()` has |bias_rel| < 1e-9 for the tilt and the per-peril tilt (the benchmark asserts it for all four proposals), `exact_is_stats` (relvar, W, gain) equals an independent 100-state term-state DP and `encode()` for every target, every scenario and four proposals (brief, loss², tilt, per-peril tilt), the peril solver converges for every horizon 2-25 in all scenarios and refuses beyond the existence limit with a ValueError, the variance-minimising proposal is stationary, beats every other product proposal and is refused if its optimiser does not converge, the Sobol estimator is unbiased, better than i.i.d., draws exactly n points in one call (a spy on scipy's generator and on the paths that enter the estimate), returns exactly 1 for a unit payoff with q = p, and keeps its unbiasedness under a different state order, a fixed-seed statistical test (mean of 200 tilt-IS estimates within 4 exact standard errors), unit tests of the benchmark's error metrics and budget calibration, and a cross-check of `exact_targets` against the official exact solver's references recorded in `results/official/validation/*.csv` (25 values, max relative difference 8.9e-14). The full suite (`python -m pytest tests -q`) passes with `QJLB_ROOT` unset: 224 passed and 1 skipped in 19 s (12 tests of `tests/test_reference.py`, 48 of `tests/test_scaling_is.py`, 164 of `tests/test_tilt.py`; the skipped one is `tests/test_official.py`, which needs the official package: it is not installed on this machine, so those tests were not run).
* **Mutation check** (`analysis/mutation_check_tilt.py`, `results/classical_extension/mutation_check.json`): 51 deliberately broken variants of `jointloss/tilt.py` (26 proposed by a reviewer, 25 tried by the author of this extension; 47 distinct patches), each applied as one string patch to its own temporary copy of the files the suite needs and run against `tests/test_tilt.py` (the unmutated copy passes all 164 tests). The current suite kills 50 of the 51: 25 of the reviewer's 26 and all 25 of the author's. The variants that change the number of Sobol points (`random(n + 1000)`, `random(2 * n)`, a dropped last point, a division by n + 1) are killed by the draw-count and unit-payoff tests. The one survivor, a looser line-search slack in the peril solver (1e-3 instead of 1e-13), passes every test, so the solver still converges, and is judged benign rather than a test gap.
* **Independent re-derivation** (a separate agent, from the definitions only, own enumeration code, no access to `tilt.py`; it predates the per-peril tilt and the Sobol estimator; a port of its code is committed and imports `tilt.py` only after the enumeration, for the comparison): a, theta, relvar for the brief, loss^2, tilt and CE proposals, W, closed forms, gains, snapped W / gain / register bits and the four secondary targets agree with the committed benchmark to 2.9e-15 relative and with a fresh one-thread run of `tilt.py` to 1.7e-14 (the BLAS dot product for a inside `tilt.py` is itself off by up to 8.2e-15 on one thread); the register bits are identical; the variance-optimal theta agrees with the benchmark's `theta_scan` to 6.3e-9. An independent plain Monte Carlo of 2.4e7 paths per cell found no bias: for the brief's and the tilt proposal in the five scenarios the largest |z| is 2.2 (4 of 10 cells above 1, 3.2 expected; chi-square p = 0.29), for 17 further cells (loss^2 proposal, secondary targets) 2.2 (p = 0.027) (`analysis/independent_exact_check.py`, `results/classical_extension/independent_exact_check.json`).
* **Independent IQAE sweep** (`python analysis/independent_iqae_check.py --workers 8` writes `results/classical_extension/independent_iqae_check.json`; separate agent, own tilt by bisection without `jointloss/tilt.py`, seeds `SeedSequence([777, cell])`, 36 cells x 20,000 runs on adb-base for the brief and the single tilt at alpha = 0.05 and 1e-6; the sweep is a cleaned-up copy of that agent's scratch script and reproduces its per-cell statistics exactly; it reuses `jointloss.iqae`, `jointloss.weighted` (`brief_proposal`, `encode`) and the exact model, so IQAE itself, the brief's proposal and the encoding are shared with the benchmark and not tested by this sweep): mean calls agree with this benchmark's sweep within 2.0% in every cell (median deviation 0.12%; 4 of the 36 cells deviate by more than 0.5%; the largest difference, brief at alpha = 0.05 and rel = 0.015, is 3.2 standard errors of the two sweeps), and the median and 95th percentile of the calls and of the error within 4.4%. At alpha = 1e-6, where neither sweep has a run above 50% error, the RMSE agrees within 2.1%; at alpha = 0.05 it differs by up to 98.2%, where it is driven by the rare runs above 50% error (118 in this sweep, 77 brief and 41 single tilt, carrying 32-94% of a cell's squared error; 81 and 47 in this benchmark's sweep for the same cells). All 118 final intervals missed the truth, as the stopping rule implies (relative half-width at most rel, here at most 0.2).
* **Review rounds.** Two rounds of independent reviewers (spec compliance, numbers, quotes and wording, code and statistics, derivations, fairness) audited the committed state and re-derived the per-peril tilt, the variance-minimising proposal, the Sobol, Rao-Blackwellised and tuned-IQAE results and a term-state DP. Their findings changed the analysis (strongest classical sampler, CE 'ceiling' retracted, snapped comparators, the loss² proposal and the full proposal-by-sampler matrix, the Sobol baseline on the secondary targets, claim wording). Their scratch scripts are not committed; the numbers that came from them are computed by the committed scripts listed in the bullets above, or were removed from this note.
* **Reproducibility.** All streams are seeded, so re-running `analysis/benchmark_tilt.py` reproduces every number on the same BLAS configuration (this full run reproduced every compared numeric value of the brief, single-tilt and per-peril-tilt cells of the previous full run, with 0 differences; with other BLAS thread counts exact variances can differ at the 1e-15 level, and by up to 1.7e-14 relative on one thread, see the independent re-derivation above).

## 7. Limitations

1. **Ideal emulation and query counts only.** No noise, no hardware, no run-time claim. A classical query (one sampled path, 51-84 ns here) and a quantum query (one application of A) are different objects: the only weighted oracle built and costed is for the loss² proposal (52 qubits, 24,545 CX for A and 55,288 CX for Q, `docs/V2_NOTES.md`); the oracles for the brief's and the tilted proposals are **not built or costed**, and the tilted ones need a 7-8 bit log-weight register instead of 6 and a larger weight lookup. The equal-query ratio is also not an equal-depth ratio: the 95th percentile of the largest Grover power is up to 1,577 (each Q a 55k-CX circuit or larger), against a few milliseconds of classical sampling.
2. **Which proposal and which sampler each side uses decides the answer** (Summary 3, section 5.3). With the brief's proposal on the quantum side the best classical sampler is 2.3-3.6x *more* accurate; with the built loss² proposal IW-IQAE is 1.3–2.3× less accurate than it; with the same per-peril tilt on both sides IW-IQAE is 3.8-7.7× more accurate than Sobol sampling (alpha = 1e-6). The tilted proposals were not optimised for the weighted encoding beyond their closed-form rules, the 8-bit per-peril register is a larger oracle than the 6-bit one, and the IQAE settings are untuned (section 5.9).
3. **Budget M is the v2 budget**, not a natural budget for every configuration. At alpha = 1e-6 the IW-IQAE RMSE falls like calls^-1.06 (per-peril tilt, adb-base sweep) against n^-0.70 for Sobol and n^-0.5 for i.i.d. sampling, so the ratio grows with the accuracy asked for; at alpha = 0.05 the swept RMSE falls only like calls^-0.50 because a heavy tail of rare large errors inflates it (the median error keeps its slope). Quote ratios together with M, or use the queries-to-accuracy table (section 5.5).
4. **IQAE details.** 100 shots per round and `min_ratio` 2 as in the repo, not tuned (section 5.9); mean calls move in steps of about 2-3x, so mean calls = M is matched by dithering between steps. The budget is an equal *mean*: the 95th percentile of the IW-IQAE calls is 1.33–1.54× of M for the per-peril tilt and 1.12–2.06× for the brief's proposal at alpha = 1e-6 (up to 2.9x over all cells), so a hard cap at M would not be matched; giving the Sobol sampler the p95 budget instead would lower the per-peril same-tilt ratio by a factor of 1.22–1.35× (extrapolating the Sobol slope, not measured). The stopping threshold of the main rows uses the exact encoded amplitude; the tuning that picks `rel` (about 32,000 runs per cell) is outside M; the answer-free rule (section 5.8) agrees on the median and at alpha = 1e-6 on the RMSE, but differs at alpha = 0.05 and spends alpha over more rounds. The 5e-4 gross-error rate at alpha = 0.05 holds for this rare-tail setting only; `docs/OFFICIAL_BENCHMARK.md` reports other rates for its own targets. The brief-proposal IW-IQAE cells at alpha = 1e-6 show a small negative bias (up to 0.4%, up to 25 standard errors): the midpoint estimator, not the encoding, which is exactly unbiased.
5. **Classical baselines evaluated:** Monte Carlo, Sobol, stratified, importance sampling (brief), loss^2 importance sampling and stratified IS (v2, as published), plus the four proposals with i.i.d. and scrambled-Sobol sampling here. **Not evaluated, and stronger on this instance:** conditioning estimators and the exact solver. Summing the last year exactly (a model-definition-only estimator) lowers the per-peril-tilt variance from 19.7 to 2.3, summing the last two years to 0.22 (exact enumeration of the one-sample relative variance, adb-base, `analysis/conditioning_variance.py`, `results/classical_extension/conditioning_variance.json`); the exact solver takes under 1 ms (0.70-0.89 ms, median over 100 calls, `regeneration_check.json`; the exact term-state computation is exact and polynomial for the single-factor n-country model too, `docs/SCALING.md`). These repeat a large part of the exact solver's table work (one or two backward passes over the capped-state table against the solver's three forward passes, `conditioning_variance.json`) and a smaller quantum oracle could exploit the same structure, so they are not a fair 'classical wins' claim: they show where the black-box comparison stops being meaningful. Also not tried: splitting, multilevel Monte Carlo, adaptive CE beyond the side-check, a state order of the Sobol inverse CDF chosen to help (section 5.10: other orders give 0.82-1.02x the RMSE). "Best classical" in this note means the best of the sampling baselines evaluated. The scaling table (123x to 36,787x) compares IQAE with *plain* Monte Carlo and is untouched by this work (the Stage 2 session covers n-country comparators).
6. **Scope.** One target (plus four secondary ones on adb-base), two countries, three years, five scenarios (four distinct problems for the per-peril tilt, see section 3); the exact variances and closed forms use all 10^6 paths. W's closed form needs theta >= 0 and the event structure (S >= L_max with equality attained).
7. **The published numbers come from the repo as committed** (`results/v2_results.json`). The published 'best classical' for the brief's proposal is a 40-replication RMSE (about 11% standard error): 0.117 against an exact 0.144 for adb-base and 0.072 against 0.096 for adb-rain-stress. The repo's `baselines.sobol` uses only 51-59% of the budget M (8 power-of-two blocks, no importance weights) and is a different estimator from the Sobol importance sampler here. The Sobol comparator here samples the unsnapped proposal, while the weighted oracle loads the delta-snapped one (exact RMSE differs by at most 6.2%); the 'queries needed' Sobol column interpolates a 4x-spaced grid and is probably optimistic for the classical side: against a direct run at exactly M the measured RMSE is 3.7-11.6% above the interpolation, i.e. 5.6-17.4% in n (per-peril tilt 17.4%), each gap uncertain by about 8-10% in n (section 5.5; `analysis/tilt_exact_extras.py`, `results/classical_extension/tilt_exact_extras.json`); sampled Sobol cells carry a 95% bootstrap interval of about +-3% (the 2,000-replication cells) and +-4-14% (the 200-1,000-replication sweep cells).
8. The brief's own Table 5 is not in the repository (README and `jointloss/scaling.py` call the validation table "Table 5", the proposal calls it "Table 7"); the exact model was checked against the official solver's values instead. Numbers that earlier came from scratch scripts (the independent IQAE sweep behind "118 runs above 50% error, all with an interval that missed the truth", the independent re-derivation and its 2.4e7-path plain Monte Carlo, the Rao-Blackwell conditioning variances, the CE side-check and the mutation check) are now computed by committed scripts, listed in the regeneration table of section 11. The exact-solver time (0.70-0.89 ms) was re-measured on an idle machine by the committed timing pass (`regeneration_check.json`); the wall-clock block of `tilt_benchmark.json` was measured under shared load.

## 8. Recommended claim wording

> **Superseded by [`docs/CLAIMS_REVIEW.md`](CLAIMS_REVIEW.md).** This section is the Stage 1 proposal. The single reconciled list, one proposed replacement per affected sentence, with the Stage 2 wording (`docs/SCALING_IS.md` section 7) reconciled against it, is `docs/CLAIMS_REVIEW.md`; where the two differ, that file governs. Two rules decided the differences: two-country path-level comparisons (the v2 benchmark and IW-IQAE) use the Stage 1 numbers of this note, scaling-study comparisons (the term-level oracle, n countries) use the Stage 2 numbers, and no Stage 2 sampler is set against the v2 IW-IQAE figure. This section stays as the derivation behind that wording.

Every "Current" text below is quoted verbatim from the file (line numbers as of commit 66599da, unchanged since). **None of these files was edited.** The headline replacements state ideal (noiseless) emulation, the rare-tail target, an equal *mean* budget of oracle queries, the IQAE alpha, which proposal each side uses, and the strongest classical sampler we evaluated; numbers are measured here unless marked published (v2). Two tiers: **measured today** (ideal emulation with the proposals the repo has: the brief's, whose weighted oracle is not built, and loss², whose oracle is built and costed; repo-default IQAE settings) and **if the tilted weighted oracle is built** (emulated numbers that depend on an oracle that does not exist). Naming: *single-parameter tilt* = the specified tilt; *per-peril tilt* = the extension.

### 8.1 `README.md`

Current (lines 28-30):

```markdown
* **Importance-weighted IQAE** (grid-snapped proposal, exactly unbiased): on the rare joint tail
  ("both bonds exhausted", about 3 in 100,000), relative error is **1.3-1.8% versus 7.2-14.9% for the
  best classical method at equal budget, in all five scenarios** (4-9× more accurate).
```
Proposed replacement, **measured today** (hard-wrapped as the file is; self-contained, with a link for the details):

```markdown
* **Importance-weighted IQAE** (grid-snapped proposal, exactly unbiased): on the rare joint tail
  ("both bonds exhausted", 3.9 × 10⁻⁶ to 6.9 × 10⁻⁵ across the five scenarios), in ideal (noiseless)
  emulation at an equal mean budget of 56k-223k oracle queries and IQAE alpha = 1e-6, IW-IQAE with
  the brief's proposal reaches 1.4-2.6% relative RMSE (2.2-4.3% at alpha = 0.05, where a heavy tail
  of rare large errors inflates the RMSE; the median error is 0.7-1.1%). That is 5-10× below i.i.d.
  importance sampling with the same proposal (9.6-14.5%), but it is not an advantage over the best
  classical sampler we evaluated, importance sampling with an analytic per-peril exponential tilt
  and one scrambled Sobol sequence (0.46-0.72% at the same number of sampled paths): IW-IQAE is
  2.3–3.6× less accurate than it with the brief's proposal and 1.3–2.3× less accurate than it with
  the loss² proposal (the weighted oracle that has been built), at the repo-default 100 shots per
  round; with 10 shots per round the loss² ratio becomes 0.67–1.14×. Per-query comparison only: the
  built oracle costs about 25k CX per query, and this instance is solved exactly in about 1 ms.
  Details, alpha = 0.05 and other targets:
  [docs/CLASSICAL_EXTENSION.md](docs/CLASSICAL_EXTENSION.md).
```
Optional second sentence, **if the tilted weighted oracle is built** (indented two spaces so that it stays inside the bullet):

```markdown
  If the specified single-parameter tilt or the per-peril tilt is loaded into the weighted oracle
  (emulated; not built or costed; 7-8 register bits), IW-IQAE at alpha = 1e-6 is 1.1–2.7× more
  accurate (single tilt) and 3.8–7.7× more accurate (per-peril tilt) than that sampler (alpha =
  0.05: 0.15–0.58× and 0.37–0.88× on the RMSE because of a heavy tail of rare large errors; the
  median error is lower for IW-IQAE).
```
Short variant for an abstract or slide title (self-contained; measured today plus the if-built clause):

```text
On the rare joint tail (both bonds exhausted), at an equal mean budget of 56k-223k oracle queries,
in ideal noiseless emulation and at IQAE alpha = 1e-6, importance-weighted IQAE with the brief's
proposal is 5-10× more accurate than i.i.d. importance sampling with the same proposal, but 2.3-3.6×
less accurate than the best classical sampler we evaluated (importance sampling with an analytic
per-peril exponential tilt and scrambled Sobol points); with the loss² proposal, the one weighted
oracle that has been built, it is 1.3–2.3× less accurate than that sampler. With the
single-parameter tilt or the per-peril tilt in the weighted oracle (emulated, not built) it would be
1.1–2.7× more accurate (single tilt) and 3.8–7.7× more accurate (per-peril tilt) than that sampler.
Counted in oracle queries, not gates or time; no hardware result; this instance is solved exactly in
about 1 ms, so the comparison is between black-box path sampling and oracle queries.
```
Current (lines 31-32) - qualifiers only (the tilts do not help expected loss, so the ranking is unaffected):

```markdown
* **Where classical still wins:** on expected loss, stratified importance sampling (a stronger
  classical baseline we added) is about 4× more accurate than QAE. We report this.
```
Proposed:

```markdown
* **Where classical still wins:** on expected loss, stratified importance sampling (a stronger
  classical baseline we added) is about 4× more accurate than ideal-emulated IW-IQAE at the same
  query budget (adb-base, IQAE alpha = 0.05, published 200-run values).
```
Figure (line 38): the plot shows only the classical set of the v2 benchmark. Current and proposed (add one line below the image):

```markdown
![error versus budget, all five targets](results/v2_error_vs_budget.png)
```
```markdown
Classical set shown: Monte Carlo, Sobol, importance sampling (brief's proposal), loss² importance sampling and stratified importance sampling; IW-IQAE in ideal emulation at IQAE alpha = 0.05 (200 runs). Stronger samplers (exponential tilt per peril, scrambled Sobol points) are in docs/CLASSICAL_EXTENSION.md.
```
Provenance (line 74) and "Software as run" (lines 88-95): the extension benchmark does not use seed 2026 and was run on a different machine. Proposed addition:

```markdown
The classical-extension benchmark (`analysis/benchmark_tilt.py`) uses numpy `SeedSequence` entropies
20261125 (tuning) and 20261128 (evaluation) and writes only to `results/classical_extension/`; it
was run with Python 3.11.9, NumPy 2.4.6, SciPy 1.17.1 and 14 worker processes on
Windows-10-10.0.26200-SP0 (32 logical cores; about 29 min).
```
Repository structure table and "Setup and execution" (README lines 40-71): proposed additional rows and command line:

```markdown
| `jointloss/tilt.py`, `analysis/benchmark_tilt.py` | Classical extension: exponential-tilt (single and per-peril) and scrambled-Sobol importance sampling, and the equal-query-budget benchmark against IW-IQAE → `results/classical_extension/` |
| `tests/test_tilt.py` | 164 checks of the tilt module and the benchmark helpers (no `QJLB_ROOT` needed) |
| `docs/CLASSICAL_EXTENSION.md` | Classical benchmarking extension: derivation, results, limitations and recommended claim wording |

python analysis/benchmark_tilt.py --workers 14   # classical-extension benchmark (~29 min with 14 workers)
```
### 8.2 `docs/V2_NOTES.md`

Current (lines 42-43):

```markdown
**Equal-budget comparison, all five scenarios.** IW-IQAE (brief's proposal) is run to a 10%
target, and every classical method gets the same mean budget. Relative RMSE:
```
Proposed:

```markdown
**Equal-budget comparison, all five scenarios.** IW-IQAE (brief's proposal) is run to a 10% amplitude target at IQAE alpha = 0.05 (200 runs), and each classical method gets the same mean number of oracle queries (sampled paths for classical; except `baselines.sobol`, which uses the largest power-of-two blocks, 51–59% of the budget, and no importance weights). The classical set is Monte Carlo, Sobol, importance sampling (brief's proposal) and stratified importance sampling; the loss² importance sampler and the exponential tilts of `docs/CLASSICAL_EXTENSION.md` are not in this table. Quantum numbers are ideal (noiseless) emulation. Relative RMSE:
```
Table header (line 45): "Best classical (method)" should read "Best of the four classical methods shown (method)".

Current table (lines 45-55) keeps its numbers (they are the published ones) but needs these notes and extra columns. Proposed addition below the table (long-run values from `results/classical_extension/tilt_benchmark.json`; 'IS' = i.i.d. importance sampling, 'IS Sobol' = one scrambled Sobol sequence, both with the per-peril tilt):

```markdown
| Scenario | Budget | IW-IQAE brief, α=0.05, 200 runs (published) | same, 20,000 runs | IW-IQAE brief, α=1e-6 | IW-IQAE loss², α=1e-6 (oracle built) | IS brief proposal | IS per-peril tilt | IS Sobol per-peril tilt | IW-IQAE per-peril tilt, α=1e-6 (oracle not built) |
|---|---|---|---|---|---|---|---|---|---|
| adb-base | 58k | 0.0180 | 0.0433 | 0.0238 | 0.0137 | 0.143 | 0.0181 | 0.0071 | 0.0017 |
| adb-independent | 223k | 0.0170 | 0.0217 | 0.0144 | 0.0109 | 0.148 | 0.0117 | 0.0046 | 0.0006 |
| adb-common-shock | 65k | 0.0127 | 0.0365 | 0.0145 | 0.0107 | 0.122 | 0.0165 | 0.0056 | 0.0013 |
| adb-rain-stress | 65k | 0.0148 | 0.0299 | 0.0144 | 0.0081 | 0.0959 | 0.0178 | 0.0064 | 0.0017 |
| adb-rain-cover | 56k | 0.0182 | 0.0417 | 0.0258 | 0.0127 | 0.136 | 0.0180 | 0.0072 | 0.0018 |
```
Current (lines 60-62):

```markdown
* On the **rare joint tail**, ideal IW-IQAE is 4–9× more accurate than the best classical
  method at the same budget, in all five scenarios. This is where the brief locates the
  bottleneck.
```
Proposed:

```markdown
* On the **rare joint tail**, ideal IW-IQAE with the brief's proposal is 5–10× (IQAE alpha = 1e-6)
  or 3–6× (alpha = 0.05, 20,000 runs) more accurate than i.i.d. importance sampling with the same
  proposal at an equal mean query budget (the published 4–9× used alpha = 0.05 over 200 runs, whose
  long-run RMSE is 1.3–2.9× larger because of a heavy tail of rare large errors). It is **not** more
  accurate than the best classical sampler we evaluated: importance sampling with an analytic
  per-peril exponential tilt and scrambled Sobol points reaches 0.46-0.72% against 1.4-2.6% for
  IW-IQAE (alpha = 1e-6), i.e. IW-IQAE is 2.3–3.6× less accurate than it, and 1.3–2.3× less accurate
  with the loss² proposal (the weighted oracle that has been built). With the per-peril tilt on both
  sides the emulated IW-IQAE advantage over Sobol sampling is 3.8-7.7× at alpha = 1e-6; at alpha =
  0.05 its RMSE is 1.1–2.7× above Sobol's while its median error is 5–11× below (the tilted weighted
  oracle is not built). Queries, not gates or time; ideal emulation; this instance is solved exactly
  in about 1 ms.
```
Current (lines 65-67):

```markdown
* The two extra classical baselines (IS with a loss² tilt, and stratified IS with pilot-based
  Neyman allocation) are stronger than the brief's four on several targets. They are included
  so the quantum method is compared against the best classical methods, not only the easiest.
```
Proposed:

```markdown
* The two extra classical baselines (IS with a loss² tilt, and stratified IS with pilot-based Neyman
  allocation) are stronger than the brief's four on several targets. In the equal-budget table the
  classical set is the brief's Monte Carlo, Sobol and importance sampling plus stratified IS; "best
  classical" means the best of those, not of all classical methods. Stronger practical samplers
  exist for the rare tail (`docs/CLASSICAL_EXTENSION.md`): an analytic exponential tilt per peril
  cuts the relative RMSE of importance sampling at these budgets by 5–12×, and scrambled Sobol
  points by a further 2.6–3.0×.
```
Current (lines 63-64) and the same sentence in `proposal.html:193`:

```markdown
* On **smooth or common targets**, strong classical methods win or tie: stratified IS is about
  4× better on expected loss, and Sobol is competitive. We report this rather than hide it.
```
Proposed: append "(ideal emulation, equal query budget, adb-base; the exponential tilts of `docs/CLASSICAL_EXTENSION.md` do not help expected loss)".

Current (lines 33-35, gains):

```markdown
* **Gain.** √(1/W) = 2.6× (brief's proposal) or 4.0× (loss² tilt) on the rare tail and the
  stop-loss, about 2× on Pr(L > 80m). There is **no gain on the joint-attachment probability**
  (0.97×), which is not rare.
```
Proposed: append "for the grid-snapped proposals (delta = 0.25), as the gain over plain QAE, not over a classical sampler; exponential tilts reach 9–20× (single tilt) and 21–73× (per-peril tilt) on the rare tail on the same grid with 7–8 register bits (emulated; those oracles are not built). The tilts are rare-tail tools: for the other adb-base targets their ideal gains (single / per-peril) are expected loss usd m 1.23 / 0.71, joint attachment prob 0.43 / 0.35, loss exceed T prob 2.23 / 1.18, stop loss usd m 6.09 / 3.17".

"Advantage" sentence (line 116, inside the near-term-hardware bullet): current "devices**. QAE's advantage on this problem is a fault-tolerant proposition, which we state"; proposed: replace "QAE's advantage on this problem" by "Any QAE advantage on this problem (ideal emulation, per oracle query; not shown against the best classical sampler we evaluated, see `docs/CLASSICAL_EXTENSION.md`)".

Plain IQAE versus IW-IQAE(loss²) table (line 99): the 2.0% and 1.4% are 200-run values at IQAE alpha = 0.05 against no tilted classical sampler; add under the table "(ideal emulation, 200 runs, alpha = 0.05; the 20,000-run RMSE at that alpha is higher because of a heavy tail of rare large errors, and the classical comparison for this instance is in `docs/CLASSICAL_EXTENSION.md`; at 2.0e5 paths i.i.d. importance sampling with an exponential tilt per peril already reaches 0.98%)".

### 8.3 `submission/proposal/proposal.html`

(HTML replacements use the file's conventions: en dashes for ranges, ×, `&nbsp;` around = and ×.)

Abstract, current (line 75):

```html
At equal query budget, ideal importance-weighted IQAE estimates the rare joint tail with 1.3–1.8% relative RMSE in all five benchmark scenarios, against 7–15% for the best classical baseline. That is 4–9× more accurate per query.
```
Proposed, **measured today** plus the if-built clause (the abstract's third sentence is replaced):

```html
At an equal mean budget of 56k–223k oracle queries, ideal (noiseless) emulation of importance-weighted IQAE with the brief's proposal estimates the rare joint tail with 1.4–2.6% relative RMSE in all five benchmark scenarios (IQAE α&nbsp;=&nbsp;10<sup>−6</sup>), 5–10× below importance sampling with the same proposal (9.6–14.5%). It is not an advantage over the best classical sampler we evaluated, importance sampling with an analytic per-peril exponential tilt and scrambled Sobol points, which reaches 0.46–0.72% at the same number of paths (IW-IQAE is 2.3–3.6× less accurate than it with the brief's proposal and 1.3–2.3× less accurate with the loss<sup>2</sup> proposal, the weighted oracle that has been built). If the single-parameter or the per-peril exponential tilt is loaded into the weighted oracle (emulated; not yet built) IW-IQAE is 1.1–2.7× more accurate (single tilt) and 3.8–7.7× more accurate (per-peril tilt) than that sampler (α&nbsp;=&nbsp;10<sup>−6</sup>). Per oracle query, not per unit of time or gates; this instance is solved exactly in about 1&nbsp;ms.
```
Fair baselines, current (line 108):

```html
<li><b>Exact reference and fair baselines.</b> The brief's four sampling baselines (Monte Carlo, scrambled Sobol, stratified, importance sampling), plus two <i>stronger</i> classical baselines we added so the quantum method is not compared only against the easiest: importance sampling with a loss<sup>2</sup> tilt, and stratified importance sampling with pilot-based Neyman allocation.</li>
```
Proposed: append "The equal-budget tables (Tables 3 and 4) contain four classical methods: Monte Carlo, scrambled Sobol, importance sampling with the brief's proposal and stratified importance sampling with pilot-based Neyman allocation; the brief's plain stratified sampler and the loss<sup>2</sup>-tilt sampler are not in them. Importance sampling with an exponential tilt per peril, with i.i.d. or scrambled Sobol points, is a stronger classical baseline on the rare tail and is reported in <code>docs/CLASSICAL_EXTENSION.md</code>."

Importance sampling at 'about 12%', current (line 102, last two sentences; the same paragraph also gives the exact solver as 'about 0.2&nbsp;ms', against a median of 0.8 ms measured here by `exact_targets` on this machine, so one figure should be used):

```html
At <i>a</i>&nbsp;=&nbsp;3.2&nbsp;×&nbsp;10<sup>−5</sup>, Monte Carlo and scrambled Sobol still show 60–70% relative RMSE at 65,536 paths. Importance sampling is the strongest of the brief's baselines at about 12%.
```
Proposed: append "This is the brief's proposal (exact i.i.d. RMSE 13.6% at 65,536 paths); an analytic exponential tilt per peril gives 1.7% (i.i.d.) and 0.6% with scrambled Sobol points." (adb-base)

Table 3 caption, current (line 163):

```html
<div class="caption"><b>Table 3.</b> Equal-budget comparison on the rare joint tail (both bonds exhausted), all five scenarios. IW-IQAE uses the brief's proposal, run to a 10% target; each classical method gets the same mean budget. Relative RMSE; best per row in green.</div>
```
Proposed:

```html
<div class="caption"><b>Table 3.</b> Equal-budget comparison on the rare joint tail (both bonds exhausted), all five scenarios. IW-IQAE uses the brief's proposal in ideal (noiseless) emulation, run to a 10% target at IQAE α&nbsp;=&nbsp;0.05 (200 runs). The classical set is Monte Carlo, Sobol (largest power-of-two blocks, 51–59% of the budget), importance sampling with the brief's proposal and stratified importance sampling, each with the same mean number of oracle queries; classical cells are 40-replication RMSEs (the exact i.i.d. importance-sampling RMSE of the brief's proposal is 9.6–14.5%). Relative RMSE; best per row in green. With 20,000 runs the IW-IQAE RMSE is 2.2–4.3% (heavy tail of rare large errors; median error 0.7–1.1%); at α&nbsp;=&nbsp;10<sup>−6</sup> it is 1.4–2.6%. Importance sampling with an analytic exponential tilt per peril reaches 0.5–0.7% (scrambled Sobol points, one sequence of exactly the same number of paths) at the same budgets (new Table 3b: the table proposed for <code>docs/V2_NOTES.md</code> above, one row per scenario).</div>
```
Table 4 (lines 176-185) - not quoted before; its caption and 'Best classical' column carry the same missing qualifiers and 'Importance, 6.5× worse' / 'Stratified IS, 2.1× worse' / '2.6× worse' contradict the new text:

```html
<div class="caption"><b>Table 4.</b> Equal-budget comparison, all targets, <span class="mono">adb-base</span>. Relative RMSE; best per row in green.</div>
<thead><tr><th>Target</th><th class="num">Budget</th><th class="num">IW-IQAE</th><th class="num">MC</th><th class="num">Sobol</th><th class="num">Importance</th><th class="num">Stratified IS</th><th>Best classical</th></tr></thead>
<tr><td>Both bonds exhausted</td><td class="num">58,439</td><td class="num best">0.018</td><td class="num">0.804</td><td class="num">1.003</td><td class="num">0.117</td><td class="num">0.217</td><td>Importance, 6.5× worse</td></tr>
<tr><td>Stop-loss above US$80m</td><td class="num">6,553</td><td class="num best">0.019</td><td class="num">0.125</td><td class="num">0.138</td><td class="num">0.053</td><td class="num">0.039</td><td>Stratified IS, 2.1× worse</td></tr>
<tr><td>Pr(<i>L</i>&nbsp;&gt;&nbsp;US$80m)</td><td class="num">5,544</td><td class="num best">0.017</td><td class="num">0.119</td><td class="num">0.127</td><td class="num">0.051</td><td class="num">0.045</td><td>Stratified IS, 2.6× worse</td></tr>
<tr><td>Joint attachment</td><td class="num">5,827</td><td class="num best">0.022</td><td class="num">0.066</td><td class="num">0.045</td><td class="num">0.041</td><td class="num">0.028</td><td>Stratified IS, 1.3× worse</td></tr>
<tr><td>Expected principal loss</td><td class="num">1,549</td><td class="num">0.022</td><td class="num">0.054</td><td class="num">0.015</td><td class="num">0.029</td><td class="num best">0.005</td><td>Stratified IS, 4.4× <i>better</i></td></tr>
```
```html
<div class="caption"><b>Table 4.</b> Equal-budget comparison, all targets, <span class="mono">adb-base</span>. IW-IQAE uses the brief's proposal in ideal (noiseless) emulation (α&nbsp;=&nbsp;0.05, 200 runs). "Best classical" is the best of the four classical columns shown; the loss<sup>2</sup>-tilt sampler and the exponential tilts are not in this table. Relative RMSE; best per row in green.</div>
(header) <th>Best of these four</th>
<p class="small">At the same budgets importance sampling with an exponential tilt reaches 0.0184 (per-peril tilt, i.i.d.; 0.0071 with scrambled Sobol points) on both bonds exhausted and 0.0232 on the stop-loss (single tilt, exact i.i.d. RMSE), and the loss<sup>2</sup>-tilt sampler reaches 0.0362 on Pr(<i>L</i>&nbsp;&gt;&nbsp;US$80m) (exact i.i.d. RMSE; with scrambled Sobol points the best classical RMSE is 0.0134 and 0.0081, section 5.7 of <code>docs/CLASSICAL_EXTENSION.md</code>).</p>
```
Rare-tail bullets, current (lines 191-193):

```html
<li><b>Rare joint tail:</b> ideal IW-IQAE is 4–9× more accurate per query than the best classical method in all five scenarios, including <span class="mono">adb-independent</span> where the target is 3.9&nbsp;×&nbsp;10<sup>−6</sup>. This is where the brief locates the bottleneck.</li>
<li><b>Tail expectations and exceedance:</b> 2–3× more accurate than the best classical method at equal budget.</li>
<li><b>Smooth, common targets:</b> strong classical methods win or tie. Stratified importance sampling is 4.4× better on expected loss, and Sobol is competitive. We report this rather than hide it; it is also why our engine keeps a classical-first path (Section 5).</li>
```
Proposed (the tail-expectation numbers are from `tilt_benchmark.md` section 9, adb-base, α&nbsp;=&nbsp;10<sup>−6</sup>, classical RMSE = the best of i.i.d. exact and scrambled-Sobol sampled cells at the v2 budgets, 20,000 IQAE runs):

```html
<li><b>Rare joint tail:</b> in ideal emulation at an equal mean query budget (α&nbsp;=&nbsp;10<sup>−6</sup>), IW-IQAE with the brief's proposal is 5–10× more accurate than importance sampling with the same proposal in all five scenarios, including <span class="mono">adb-independent</span> where the target is 3.9&nbsp;×&nbsp;10<sup>−6</sup>, but 2.3–3.6× less accurate than the best classical sampler we evaluated (importance sampling with an exponential tilt per peril and scrambled Sobol points). With the single-parameter or the per-peril tilt in the weighted oracle the emulated result is 1.1–2.7× more accurate (single tilt) and 3.8–7.7× more accurate (per-peril tilt) than that sampler (those oracles are not built or costed). This is where the brief locates the bottleneck.</li>
<li><b>Tail expectations and exceedance:</b> α&nbsp;=&nbsp;10<sup>−6</sup>, ideal emulation, equal mean queries, adb-base. Pr(<i>L</i>&nbsp;&gt;&nbsp;US$80m): IW-IQAE with the brief's proposal reaches 1.5%, the best classical sampler we evaluated (loss² Sobol) 1.3%; stop-loss: 2.1% against 0.8% (loss² Sobol); with the single-parameter tilt in the weighted oracle (emulated, not built; the weighted encoding of expectation targets is not costed) IW-IQAE reaches 0.77% on the stop-loss. So there is no accuracy advantage on these targets over the best classical sampler.</li>
<li><b>Smooth, common targets:</b> strong classical methods win or tie (ideal emulation, equal query budget, adb-base). Stratified importance sampling is 4.4× better on expected loss, and Sobol is competitive. We report this rather than hide it; it is also why our engine keeps a classical-first path (Section 5).</li>
```
Risk table, current (lines 340 and 343):

```html
<tr><td>QROM build does not reach the projected T-count</td><td>Fallback to plain IQAE, which already beats every classical baseline on the rare tail per query; report both.</td></tr>
<tr><td>Stronger classical methods close the gap</td><td>Keep them in the benchmark (we added two); report crossover honestly; the library ships the classical engine regardless.</td></tr>
```
Proposed (the line-340 statement does not hold against an exponential tilt: at 2.04 × 10<sup>5</sup> paths importance sampling reaches 7.7% with the brief's proposal, 2.8% with the single tilt and 0.98% with the per-peril tilt (exact i.i.d. RMSE), against the published 200-run, α&nbsp;=&nbsp;0.05 value of 2.0% for plain IQAE at 2.04 × 10<sup>5</sup> calls, which the long-run RMSE at that α may exceed; plain IQAE was not re-measured here):

```html
<tr><td>QROM build does not reach the projected T-count</td><td>Fallback to plain IQAE. In ideal emulation on the rare tail (adb-base, published 200-run values at α&nbsp;=&nbsp;0.05) it is ahead of plain Monte Carlo and of importance sampling with the brief's proposal per query (2.0% at 2.04&nbsp;×&nbsp;10<sup>5</sup> calls against 39% and 7.7% at the same number of paths), comparable to importance sampling with a single-parameter exponential tilt (2.8%; inside the run-to-run variation of such RMSE values) and behind importance sampling with a per-peril tilt (0.98%) and with scrambled Sobol points. Report both.</td></tr>
<tr><td>Stronger classical methods close the gap</td><td>Against IW-IQAE with the brief's proposal they already do (ideal emulation, equal mean query budget): importance sampling with an exponential tilt per peril and scrambled Sobol points is more accurate (classical RMSE 0.28–0.44× that of IW-IQAE at α&nbsp;=&nbsp;10<sup>−6</sup>; 0.15–0.21× at α&nbsp;=&nbsp;0.05). With the loss<sup>2</sup> proposal, whose oracle is built, the classical RMSE is 0.43–0.79× that of IW-IQAE, and with a tilted proposal in the oracle (not built) the ordering reverses (1.13–2.67× single tilt, 3.81–7.74× per-peril tilt). Keep them in the benchmark, quote the same-proposal comparison, and report the crossover honestly; the library ships the classical engine regardless.</td></tr>
```
Roadmap and plan sentences that use 'best classical method' as a yardstick (lines 316 and 330):

```html
<tr><td>3–5<br><span class="muted">GPU</span></td><td>Scaling: <i>n</i>-country factor loader (<i>n</i>&nbsp;=&nbsp;3…10), conditional-DP exact references, tensor-train references for multi-factor dependence; GPU statevector runs of reduced instances.</td><td>Qubit and gate counts versus <i>n</i>; accuracy-per-query curves at <i>n</i>&nbsp;≥&nbsp;5; crossover map against the best classical method.</td></tr>
<tr><td>Classical bottleneck analysis</td><td>Accuracy at fixed budget on the rare joint tail versus portfolio size, against six classical baselines including stratified IS and tensor networks.</td></tr>
```
Proposed: in line 316 define the yardstick as "the best classical sampler (importance sampling with an exponential tilt, i.i.d. and scrambled-Sobol, and the exact conditional solver)" and report the crossover map against it; in line 330 keep "tensor networks" as it is.

Figure 1 caption, current (line 159; the plotted IW-IQAE curve uses the loss<sup>2</sup> proposal while Tables 3-4 use the brief's):

```html
<figcaption><b>Figure 1.</b> Relative RMSE versus budget on <span class="mono">adb-base</span> for all five targets. Solid lines with circles are classical (paths); dashed lines with squares are quantum (oracle calls, ideal emulation). MLAE is our first prototype. Isolated RMSE spikes on quantum curves are the 1–2% of IQAE runs whose confidence interval missed; medians are smooth.</figcaption>
```
Proposed: append "The classical curves are Monte Carlo, Sobol, importance sampling with the brief's proposal, loss<sup>2</sup>-tilt importance sampling and stratified importance sampling; importance sampling with an exponential tilt, which is stronger on the rare-tail panel, is not plotted, and the IW-IQAE curve uses the loss<sup>2</sup> proposal. The '1–2% of runs' is a rate of confidence-interval misses at α&nbsp;=&nbsp;0.05; runs with more than 50% error are rarer (about 5&nbsp;×&nbsp;10<sup>−4</sup>, adb-base)."

Scaling sentence, current (line 219; the "37,000×" is against *plain* Monte Carlo):

```html
Monte Carlo then needs 3.1×10<sup>11</sup> samples for 10% error, against 8.5×10<sup>6</sup> IQAE oracle calls: about 37,000× fewer, and the gap widens as the tail gets rarer.
```
Proposed: replace "Monte Carlo then needs" by "Plain Monte Carlo then needs" and append "Stronger classical samplers (importance sampling with exponential tilts) are not evaluated at <i>n</i> &gt; 2 in this table. At <i>n</i> = 2 importance sampling with an analytic per-peril exponential tilt reaches 10% relative error with about 1,969 sampled paths, against 3,161,151 for plain Monte Carlo (1,606× fewer) and the 2.6&nbsp;×&nbsp;10<sup>4</sup> plain-IQAE calls of this table (same 10%-error definition; paths and calls are both queries, not gates or time)."

Further sentences (fragments quoted verbatim from the lines named):

| line | current fragment | proposed |
|---|---|---|
| 154 | "40 per classical cell and 200 per quantum cell; seed 2026" | append "(the classical-extension benchmark, docs/CLASSICAL_EXTENSION.md, uses 2,000 classical and 20,000 quantum replications and the seeds listed in its JSON)" |
| 299 | "fixed seed 2026. In Phase 2" | insert "; the classical-extension benchmark (analysis/benchmark_tilt.py) took about 29 minutes on 14 worker processes, seeds in its JSON. In Phase 2" |
| 293 | "The advantage reported here is a fault-tolerant proposition" | replace by "Any advantage reported here (ideal emulation, per oracle query; not shown against the best classical sampler we evaluated) is a fault-tolerant proposition" |
| 363 | "whose commercial advantage depends on fault-tolerant hardware, which we state plainly" | replace by "whose commercial advantage, if any, depends on fault-tolerant hardware and on a weighted oracle that beats the best classical sampler, which we state plainly" |
| 400 | "all numerical results are reproducible from the public repository with the stated seed and environment" | append "The classical benchmarking extension was produced with Claude Code (Sonnet 5.5, Stage 1); its results reproduce on the same BLAS configuration from the seeds recorded in results/classical_extension/tilt_benchmark.json" |

### 8.4 Other places that carry the same wording (not edited, not quoted in full)

* `submission/deck/build_deck.js`: slide 6 title (line 164, "4–9× more accurate at equal budget"), table rows and chart data (167-172, 184-185), caption (175), speaker notes of slides 6 and 7 (178, 198; 121 is the baseline slide's), slide bullets (194-196), the "2.6–4×" gain card (154) and the baseline slide (105-121); the `.pptx` and `.pdf` are derived and must be rebuilt (the script hard-codes Linux paths).
* `submission/proposal/Technical_Proposal.pdf` (re-render with `submission/proposal/render.py` after any `proposal.html` edit); `proposal.html` lines 203-220 and `docs/SCALING.md` 55-76 and 92 (MC/IQAE ratios against plain Monte Carlo; "2.6–4×", gain over plain QAE); proposal Table 8 and Section 3.4 and `docs/V2_NOTES.md` 99-110 (plain IQAE 2.0% at 2.0e5 calls against IW-IQAE(loss²) 1.4% at 6.3e4 calls: 200-run values at alpha = 0.05, no tilted classical comparator; the same qualifier as above).
* `analysis/tail_baselines_redteam.py` docstring restates the claim; `docs/OFFICIAL_BENCHMARK.md:57` says "about 1 run in 20" while its own table (line 65) and `proposal.html:230` say about 1%; `proposal.html:230` also calls alpha "IQAE confidence α = 0.05", the loose usage this note's convention avoids.
* All replacements point to `docs/CLASSICAL_EXTENSION.md`, which exists only on the feature branch; a submitted PDF would carry a dangling reference until the branch is merged into the linked repository.

## 9. Reproduce

```bash
python -m pytest tests -q                                   # 224 passed, 1 skipped with QJLB_ROOT unset (164 in tests/test_tilt.py, 17 s; 19 s in all)
python analysis/benchmark_tilt.py --workers 14               # 33.9 min on 14 workers (idle machine) -> results/classical_extension/tilt_benchmark.{json,md}
python analysis/benchmark_tilt.py --quick --out-dir /tmp/q   # 69 s smoke test
python analysis/benchmark_tilt.py --timing-only              # re-measure classical wall-clock (idle machine)
python analysis/benchmark_tilt.py --render-only              # rebuild the md from the json
```

## 10. AI use

This extension (module, tests, benchmark, results and this note) was produced with Claude Code (Sonnet 5.5, Stage 1) under the repository owner's instructions. Subagent checks (independent exact re-derivation, independent IQAE sweep, claim-sentence survey, time-boxed CE side-check, and two rounds of adversarial review by independent reviewers) were used for cross-validation; the numbers that came from their scratch scripts are now computed by committed scripts (section 11), the scratch scripts themselves are not part of the repository. **Stage 3** (Claude Code, Sonnet 5.5; consolidation for team review): the checks that had only scratch scripts were rebuilt as committed scripts under `analysis/` with their outputs in `results/classical_extension/`, each re-run from a fresh snapshot and reviewed by a second agent; every other number of this note and of `docs/SCALING_IS.md` was traced to a committed source by section auditors (a few lines of this note changed as a result); the wall-clock figures were re-measured on an idle machine and every result file was regenerated from a clean worktree (`analysis/regeneration_check.py`, section 11); `tests/test_reference.py` pins the model to the brief's printed Table 2, c, the annual probabilities and Table 5; and the claim wording of section 8 and of `docs/SCALING_IS.md` section 7 was reconciled in `docs/CLAIMS_REVIEW.md`. The authors are responsible for reviewing the code, the results and the claim wording before any of it enters the submission.

## 11. Regeneration (one command per result file)

Every file in `results/classical_extension/` is produced by one command from the repository root (Python 3.11.9, NumPy 2.4.6, SciPy 1.17.1, the shared environment `../adb-venv`; `run_*.py` scripts are never run in the working tree). `python analysis/regeneration_check.py` rebuilds all of them except the slow one from a clean `git worktree`, compares each regenerated file with the committed one (`analysis/compare_results.py`: every result leaf exactly equal; timing leaves ignored; environment fields reported) and records the runtimes and the idle-machine timing passes in `results/classical_extension/regeneration_check.json`. It refuses to start when the CPU is busy (default limit 20%), so the runtimes are idle-machine figures.

Last run: the fast steps at commit ba1052c and the slow step at 18b6f7e (the one commit between them only added `regeneration_check.json`), CPU load 5.5-9.5% before each step (desktop background only, no other compute job), Windows 10.0.26200, 32 logical cores. **Every compared JSON file (16 files, 17 comparisons: `tilt_benchmark.json` is compared by the timing step and by the full run) was identical**, and `scaling_is_budget.png` byte for byte; `scaling_is.md` and `tilt_benchmark.md` differ only in their wall-clock lines. Equality is exact on this machine and BLAS configuration; on another CPU use `python analysis/compare_results.py A.json B.json --rtol 1e-12`. "Fast" means under 5 minutes; the slow step is run with `--include-slow` or `--only tilt_full --merge`.

| result file(s) | command | runtime (idle machine) | supports |
|---|---|---|---|
| `tilt_benchmark.json`, `tilt_benchmark.md` | `python analysis/benchmark_tilt.py --workers 14` | 33.9 min (slow) | sections 1-5 (the benchmark); `--timing-only` rewrites the wall-clock block (`tilt_timing`), `--render-only` rebuilds the md |
| `tilt_exact_extras.json` | `python analysis/tilt_exact_extras.py --workers 8` | 49 s | section 3 (lattice bias, P_q(A)), section 5.5 (interpolation gap) |
| `conditioning_variance.json` | `python analysis/conditioning_variance.py` | 2.7 s | section 7 item 5 |
| `independent_exact_check.json` | `python analysis/independent_exact_check.py --workers 8` | 26 s | section 6 (independent re-derivation, plain Monte Carlo) |
| `independent_iqae_check.json` | `python analysis/independent_iqae_check.py --workers 8` | 66 s | Summary 2, section 6 (independent IQAE sweep) |
| `ce_side_check.json` | `python analysis/ce_side_check.py --workers 8` | 18 s | section 5.9 (cross-entropy side-check) |
| `mutation_check.json` | `python analysis/mutation_check_tilt.py --workers 8` | 134 s (2.2 min) | section 6 (mutation check) |
| `reproduction.json` | `python analysis/reproduce_scaling.py` | 61 s | `docs/SCALING_IS.md` section 1 |
| `scaling_is.json`, `scaling_is.md`, `scaling_is_budget.png` | `python analysis/benchmark_scaling_is.py --workers 8` | 91 s | `docs/SCALING_IS.md` sections 3-6 |
| `scaling_crossover.json` | `python analysis/scaling_crossover.py` | 0.7 s | `docs/SCALING_IS.md` sections 6 and 8 (crossover precisions) |
| `scaling_exact_facts.json` | `python analysis/scaling_exact_facts.py` | 0.7 s | `docs/SCALING_IS.md` sections 1, 2.3, 2.5, 5 |
| `scaling_truncation_check.json` | `python analysis/scaling_truncation_check.py` | 13 s | `docs/SCALING_IS.md` section 2.3 |
| `scaling_enumeration_check.json` | `python analysis/scaling_enumeration_check.py` | 1.8 s | `docs/SCALING_IS.md` section 5 |
| `scaling_answer_free_check.json` | `python analysis/scaling_answer_free_check.py` | 76 s | `docs/SCALING_IS.md` sections 2.7, 6 |
| `scaling_bootstrap_coverage.json` | `python analysis/scaling_bootstrap_coverage.py --workers 8` | 65 s | `docs/SCALING_IS.md` section 3 |
| `scaling_guarantee_cost.json` | `python analysis/scaling_guarantee_cost.py --workers 8` | 176 s (2.9 min) | `docs/SCALING_IS.md` section 2.7 |
| `regeneration_check.json` | `python analysis/regeneration_check.py` (`--include-slow` adds the full benchmark; `--only STEP --merge` runs one step) | 15 min for the fast steps | this table, the runtimes and the idle-machine timing passes |

Tests: `python -m pytest tests -q` (QJLB_ROOT unset) gives 224 passed and 1 skipped in 19 s. The official package (`qjlb`, `QJLB_ROOT`) is not installed on this machine, so `tests/test_official.py` skips and the run with `QJLB_ROOT` set was not possible here.
