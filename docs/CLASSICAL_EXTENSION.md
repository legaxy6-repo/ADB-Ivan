# Classical benchmarking extension (Stage 1): exponential-tilt importance sampling vs IW-IQAE

Branch `feat/classical-benchmark-extension`. Code: [`jointloss/tilt.py`](../jointloss/tilt.py), [`tests/test_tilt.py`](../tests/test_tilt.py), [`analysis/benchmark_tilt.py`](../analysis/benchmark_tilt.py). Results: [`results/classical_extension/tilt_benchmark.md`](../results/classical_extension/tilt_benchmark.md) (tables) and `tilt_benchmark.json` (every number, seeds and settings). Everything here is additive: no existing file was changed.

> **Scope of every number below.** Quantum results are *ideal (noiseless) measurement-statistics emulation*, not hardware. Comparisons are at an equal **mean query budget** (one classical query = one sampled 3-year path; one quantum query = one application of the oracle A, `shots*(2k+1)` per round, as in `jointloss/iqae.py`). A query is not a gate count and not a run time. Target: the rare joint tail "both bonds exhausted". IQAE confidence is stated as alpha (alpha = 0.05 is the published v2 setting, alpha = 1e-6 the one the team adopted).

## 1. Summary

1. **The classical baseline in the published comparison was weak.** At the v2 budgets M = 56,376-222,714 the *exact* relative RMSE of i.i.d. importance sampling is 9.6-14.5% with the brief's proposal, 3.0-5.7% with the specified single-parameter exponential tilt (analytic, no sampling) and 1.2-1.9% with a **per-peril tilt** (same rule, one parameter per peril; an extension beyond the spec). Drawing the same paths from one scrambled Sobol sequence (same proposal, same number of paths, still practical) lowers the sampled RMSE of the per-peril tilt to 0.46-0.72%, 2.6-3.0× below i.i.d. (brief: 1.2-1.8×, single tilt: 1.5-2.3×). The strongest practical classical sampler we evaluated is therefore the per-peril tilt with scrambled Sobol points.
2. **The published IW-IQAE accuracy (1.3-1.8%) is a typical 200-run value, not the long-run RMSE.** At alpha = 0.05 about 1 run in 2,000 returns a grossly wrong answer (adb-base: 49 of 100,000 runs with error above 50%, 95% CI 1 in 1,500 to 1 in 2,800; errors up to 2.2x the true value; an independent sweep found every one of its 118 such runs had an interval that missed the truth), which swings the RMSE of 300-run blocks between 1.6% and 12.9%. Over 20,000 runs per cell the RMSE with the brief's proposal is 2.2-4.3% (1.3-2.9x the published values) although the median error stays near 1% (0.7-1.1%). At alpha = 1e-6, the setting the team adopted, none of 300,000 runs in the 15 main cells exceeds 50% error (worst 13.7%) and the RMSE is 1.4-2.6%.
3. **Against the strongest classical sampler, IW-IQAE with the brief's proposal shows no advantage.** At alpha = 1e-6 the classical sampler's RMSE is 0.28-0.44x that of IW-IQAE with the brief's proposal (i.e. IW-IQAE is 2.3-3.6x *less* accurate); at alpha = 0.05 0.15-0.21x. The published 4-9x (per scenario 4.9-9.2x) compared the brief-proposal quantum run with the brief-proposal i.i.d. classical sampler.
4. **With the same proposal on both sides the quantum run is ahead only by a few times, and only at alpha = 1e-6.** IW-IQAE with the per-peril tilt (alpha = 1e-6) is 3.8-7.7× more accurate than Sobol importance sampling with the same tilt, and 10.4-20.1× more accurate than i.i.d. importance sampling (brief proposal on both sides: 5.3-9.6× vs i.i.d., 3.8-8.5× vs Sobol). At alpha = 0.05 the RMSE ratio against Sobol is 0.37-0.88× (the rare gross errors cost the quantum side; on the median error it is still ahead). The tilt helps both sides: from the brief's to the per-peril proposal the classical exact RMSE falls 5.5-12.2× and the IW-IQAE RMSE (alpha = 1e-6) 8.6-24.1× (alpha = 0.05: 1.7-5.4× on the RMSE because of the gross errors; the median error falls 9.0-28.5× at both).
5. **At equal accuracy the advantage is smaller and grows slowly.** Scrambled-Sobol importance sampling converges like n^-0.70 (i.i.d.: n^-0.50), IQAE like calls^-1. adb-base, alpha = 1e-6, per-peril tilt on both sides: RMSE 1%: ~30,122 Sobol paths vs 12,791 IW-IQAE calls (2.4x); 0.5%: ~81,899 vs 30,264 (2.7x) (IW-IQAE = smallest swept cell reaching the RMSE, an upper bound; Sobol = log-log interpolation). Against i.i.d. sampling the ratios are 15x and 26x.
6. **What this does not show.** Nothing about gates or time (the only weighted oracle that was built and costed, 52 qubits and 24,545 CX, is for the loss^2 proposal; the brief's and the tilted ones are not built), nothing about noise, and this two-country, 3-year instance is solved exactly in about 1 ms: the comparison is between black-box path sampling and oracle queries. The tilts are rare-tail tools: they are *worse* than the brief's proposal for expected loss and joint attachment (section 5.7).

## 2. Setting and notation

Annual state s (100 states) with law p(s) and uncapped annual loss l(s) (USD m); the term path x = (s1, s2, s3) has i.i.d. years; its capped term state gives the payoff. S(x) = l(s1)+l(s2)+l(s3) is the uncapped path loss and L_max = 160 USD m the maximum term loss (2 x (earthquake + precipitation sub-limit), every scenario). The event A = {both bonds exhausted} needs the capped term loss to equal L_max, so A is contained in {S >= L_max}. a = P(A) = 3.9e-06 to 6.9e-05 across the five scenarios.

## 3. The proposals and estimators

**Single-parameter tilt (specified).** q(s) = p(s) exp(theta l(s)) / Z_q. *Large-deviation rule:* with Lambda(theta) = ln E_p[exp(theta l)], pick theta so that Lambda'(theta) = E_q[l] = L_max / 3: under q a typical year already carries a third of the loss needed over three years. This is the Esscher / Cramer exponential change of measure for the exceedance of a sum. For events {S_Y >= Y c} with the per-year level c fixed above E_p[l] it is logarithmically efficient as Y grows when Lambda'(theta) = c (Sadowsky and Bucklew 1990; Siegmund 1976 is the first-passage analogue). Here the threshold L_max is fixed and Y = 3, so the rule is a **heuristic**, and exact variances are always computed by enumeration. E_q[l] is increasing in theta (derivative Var_q[l]), so theta is found by bisection (`exp_tilt_proposal`, about 0.3 ms). No sampling is involved.

**Likelihood ratio and unbiasedness.** For a path drawn from q^3, w(x) = prod_y p(s_y)/q(s_y) = Z^3 exp(-theta S(x)) with Z = E_p[exp(theta l)]. For any payoff f, E_q[f w] = sum_x q(x) f(x) p(x)/q(x) = E_p[f] because q > 0 wherever p > 0, so mean_i f(x_i) w(x_i) is unbiased, with exact one-sample relative variance relvar = E_p[f^2 w] / a^2 - 1 (i.i.d. relative RMSE at n paths = sqrt(relvar/n)). `tests/test_tilt.py` checks E_q[f w] against the exact targets to 1e-12 *by enumeration* for all five targets and scenarios, and relvar and W against an independent 100-state term-state DP for every target.

**Why W has a closed form.** The tilted weight depends on the path only through S(x), and is non-increasing in S for theta >= 0. On A, S >= L_max, and S = L_max is attained (state 99 = (4,4,1,1) in one year, loss-free years otherwise), so the largest weight on the event is **W = Z^3 exp(-theta L_max)** (theta >= 0) with no enumeration of the 10^6 paths (ratio to the enumerated maximum 1 +- 3e-15 in all scenarios). Since f^2 = f <= 1 and w <= W on A, **relvar <= W/a - 1**. With ideal (unsnapped) weights the same W normalises the importance-weighted amplitude encoding, whose gain over plain QAE is sqrt(1/W) (encoded amplitude a/W); with the repo's delta = 0.25 grid-snapped weights the normaliser is the snapped W computed by `weighted.encode()`. A consequence: ln W = 3 Lambda(theta) - theta L_max is minimised exactly at the rule's theta, so the rule also maximises the ideal quantum gain within the family. (The brief's proposal also has a closed form in this model, W = 8E/(E + L_max) with E = E_p[l]: p/q = 2E/(E + l) is a convex-log, decreasing function of the loss alone, so on A the largest weight is at the vertex (L_max, 0, 0); verified by test.)

**Per-peril tilt (extension).** The event needs the earthquake loss to reach its cap *and* the precipitation loss to reach its cap, but a rain trigger is rare per USD m of loss and an earthquake step is not. One theta on the total loss therefore under-tilts the rain triggers: the variance-optimal theta per USD m is about 0.22 for rain and 0.046 for earthquake in adb-base. `exp_tilt_peril_proposal` applies the same saddle-point rule to each peril, q ~ p exp(theta_quake l_quake + theta_rain l_rain) with E_q[l_quake] = L_quake/3 and E_q[l_rain] = L_rain/3 (damped Newton on the convex dual with a round-off-safe line search; no tuning; converges for horizons 2-40 in all scenarios), and W = Z^3 exp(-theta_quake L_quake - theta_rain L_rain) is again closed-form. *Disclosure:* the split was suggested by an oracle diagnostic (the CE-optimal proposal and a time-boxed CE side-check, section 5.9); the rule itself has no free parameter, and its exact variance is within 2.1e-04 (relative) of the best pair of thetas. adb-rain-cover has the same annual law as adb-base (only the loss scale differs, which the per-peril rule absorbs), so every per-peril-tilt result is identical in those two scenarios and the five scenarios contain four distinct problems for it.

**Scrambled-Sobol importance sampling (extension).** `sobol_is_estimate` keeps the proposal and the weights but takes the three uniforms of path i from one Owen-scrambled Sobol sequence (exactly M points) instead of i.i.d. uniforms. Every scrambled point is uniform, so it is unbiased; under the per-peril tilt the event is no longer rare under q (P_q(A) is about 0.27 in adb-base), which is why the gain is large. It is practical and costs the same number of queries.

**Oracle references (never headline results).** The CE-optimal i.i.d.-years product proposal (average over the years of the per-year marginal of p conditioned on the event) minimises a cross-entropy (KL), *not* the variance; `oracle_min_variance_product_proposal` solves the convex program for the exact variance minimiser among i.i.d.-years proposals. Both use the exact event law. They are reference points for product proposals and say nothing about the limits of other classical estimators (Sobol, conditioning, the exact solver).

## 4. What was run

* **Budgets.** M per scenario = the mean number of oracle calls of the published v2 IW-IQAE run (`results/v2_results.json`, brief's proposal, alpha = 0.05, 10% target): 58,439, 222,714, 64,777, 64,550, 56,376 for adb-base, adb-independent, adb-common-shock, adb-rain-stress, adb-rain-cover.
* **Estimators and labels.** *Practical* = uses only information available without the answer: classical IS with the brief, single-tilt and per-peril proposals, i.i.d. or scrambled Sobol (no pilot, no tuning, so no budget deduction). *Practical\** = IW-IQAE through `weighted.encode()` (delta = 0.25, `|bias_rel| < 1e-9` asserted) and `iqae.iqae()` (100 shots per round) at alpha = 0.05 and 1e-6: its stopping threshold eps = rel x exact encoded amplitude, as in v2, with `rel` calibrated on *tuning* seeds (about 32,000 emulated runs per cell, outside M) so that mean calls are within a few percent of M; the answer-free rule of section 5.8 agrees within 9% (alpha = 1e-6) and 56% (alpha = 0.05, outlier-dominated) on the RMSE in all 30 cells. *Oracle-assisted* = the CE and variance-minimising product proposals and the theta scans.
* **Replications and seeds.** Classical: 2000 replications per cell. IW-IQAE: 20,000 runs per cell; failure study 100,000 runs per configuration; sweep 20,000 runs per cell; Sobol sweep 1000, 1000, 800, 500, 300, 200 replications for n = 1,024, 4,096, 16,384, 65,536, 262,144, 1,048,576. Seeds: `SeedSequence([20261125, ...])` for tuning and `SeedSequence([20261128, scenario, section, ...])` for everything reported (all in the JSON). The published numbers are cited from `results/v2_results.json` (40 classical / 200 quantum replications) and never written into it.
* **Metrics.** Relative RMSE with a 95% bootstrap CI, relative bias +- SE, median, p95 and worst absolute relative error, the distribution of calls (mean, p5, p50, p95), the number of runs with error above 50% (Clopper-Pearson 95% CI), interval coverage, and classical wall-clock per estimate.

## 5. Results

### 5.1 Exact properties (enumeration of all 10^6 paths)

| scenario | a | theta (tilt) | theta quake / rain (peril) | relvar brief | relvar tilt | relvar peril tilt | relvar CE product (ORACLE) | relvar min-variance product (ORACLE) |
|---|---|---|---|---|---|---|---|---|
| adb-base | 3.16e-05 | 0.0486 | 0.0462 / 0.2186 | 1208 | 158 | 19.7 | 20.0 | 14.9 |
| adb-independent | 3.92e-06 | 0.0553 | 0.0524 / 0.3199 | 4663 | 731 | 31.5 | 30.2 | 26.3 |
| adb-common-shock | 4.40e-05 | 0.0452 | 0.0430 / 0.2186 | 999 | 158 | 18.6 | 18.7 | 13.6 |
| adb-rain-stress | 6.92e-05 | 0.0483 | 0.0462 / 0.1776 | 598 | 76 | 19.8 | 19.1 | 15.3 |
| adb-rain-cover | 3.16e-05 | 0.0590 | 0.0539 / 0.1093 | 1075 | 51 | 19.7 | 20.0 | 14.9 |

Exact i.i.d. relative RMSE at M, sqrt(relvar/M), scenarios in the order above: brief 0.144, 0.145, 0.124, 0.0963, 0.138; tilt 0.0519, 0.0573, 0.0494, 0.0342, 0.0302; peril tilt 0.0184, 0.0119, 0.0169, 0.0175, 0.0187; CE product (oracle) 0.0185, 0.0116, 0.0170, 0.0172, 0.0188; min-variance product (oracle) 0.0160, 0.0109, 0.0145, 0.0154, 0.0163. The peril tilt is within 4.4% of the CE proposal (below it in 3 of 5 scenarios) and 20%-36% above the variance-minimising product proposal in variance (10%-17% in RMSE).

Amplitude gain sqrt(1/W): ideal weights, then the repo's delta = 0.25 grid (with the log-weight register width):

| scenario | brief ideal | brief delta=0.25 | tilt ideal | tilt delta=0.25 | peril ideal | peril delta=0.25 |
|---|---|---|---|---|---|---|
| adb-base | 2.45 | 2.64 (6 bits) | 12.99 | 12.95 (7 bits) | 35.48 | 32.69 (8 bits) |
| adb-independent | 2.45 | 2.64 (6 bits) | 17.52 | 15.83 (7 bits) | 82.25 | 72.76 (8 bits) |
| adb-common-shock | 2.45 | 2.64 (6 bits) | 10.94 | 9.26 (7 bits) | 30.78 | 30.70 (7 bits) |
| adb-rain-stress | 2.32 | 2.20 (6 bits) | 12.50 | 11.57 (7 bits) | 23.39 | 20.51 (7 bits) |
| adb-rain-cover | 2.46 | 2.49 (6 bits) | 22.36 | 19.57 (7 bits) | 35.48 | 32.69 (8 bits) |

Snapping to the delta = 0.25 grid costs 0.3%-15% of the single tilt's gain and 0.2%-12% of the per-peril tilt's (W is inflated by up to 40% for the single tilt), and a finer grid does not help monotonically (delta = 0.125 rounds differently, see the JSON). Every encoded proposal is exactly unbiased (|bias_rel| < 1e-9). The variance-minimising proposal has a poor gain (5.5-19.5 ideal) because the quantum gain depends on the worst-case weight, the classical variance on the average.

### 5.2 Equal mean query budget M, five scenarios, both alpha (relative RMSE)

Classical (recomputed, 2,000 replications each, sampled RMSE; published value for reference):

| scenario | M | published best classical (40 reps) | IS brief i.i.d. | IS tilt i.i.d. | IS peril i.i.d. | IS brief Sobol | IS tilt Sobol | IS peril Sobol |
|---|---|---|---|---|---|---|---|---|
| adb-base | 58,439 | 0.117 | 0.143 | 0.0516 | 0.0181 | 0.0952 | 0.0277 | 0.0071 |
| adb-independent | 222,714 | 0.149 | 0.148 | 0.0586 | 0.0117 | 0.121 | 0.0379 | 0.0046 |
| adb-common-shock | 64,777 | 0.117 | 0.122 | 0.0501 | 0.0165 | 0.0699 | 0.0224 | 0.0056 |
| adb-rain-stress | 64,550 | 0.0721 | 0.0959 | 0.0351 | 0.0178 | 0.0550 | 0.0149 | 0.0064 |
| adb-rain-cover | 56,376 | 0.142 | 0.136 | 0.0311 | 0.0180 | 0.0970 | 0.0136 | 0.0072 |

IW-IQAE at mean calls = M (20,000 runs per cell; RMSE, with median error and number of runs above 50% error in brackets):

| scenario | published IW-IQAE (brief, 0.05, 200 runs) | brief a=0.05 | tilt a=0.05 | peril a=0.05 | brief a=1e-6 | tilt a=1e-6 | peril a=1e-6 |
|---|---|---|---|---|---|---|---|
| adb-base | 0.0180 | 0.0433 (0.0104; 14) | 0.0122 (0.0023; 2) | 0.0081 (0.0009; 0) | 0.0238 (0.0128; 0) | 0.0049 (0.0027; 0) | 0.0017 (0.0010; 0) |
| adb-independent | 0.0170 | 0.0217 (0.0079; 1) | 0.0299 (0.0013; 12) | 0.0100 (0.0003; 3) | 0.0144 (0.0093; 0) | 0.0026 (0.0015; 0) | 0.0006 (0.0003; 0) |
| adb-common-shock | 0.0127 | 0.0365 (0.0077; 13) | 0.0122 (0.0025; 2) | 0.0117 (0.0008; 6) | 0.0145 (0.0096; 0) | 0.0050 (0.0031; 0) | 0.0013 (0.0008; 0) |
| adb-rain-stress | 0.0148 | 0.0299 (0.0074; 12) | 0.0160 (0.0014; 3) | 0.0174 (0.0008; 4) | 0.0144 (0.0092; 0) | 0.0026 (0.0016; 0) | 0.0017 (0.0010; 0) |
| adb-rain-cover | 0.0182 | 0.0417 (0.0113; 6) | 0.0182 (0.0014; 7) | 0.0082 (0.0009; 2) | 0.0258 (0.0139; 0) | 0.0027 (0.0016; 0) | 0.0018 (0.0010; 0) |

Bootstrap CIs, bias, p95, worst error, interval coverage and the calls distribution (mean, p5, p50, p95) are in `tilt_benchmark.md` sections 2 and 4; the mean calls of every cell are within 2.2% of M. The calls are widely spread (adb-base, per-peril tilt, alpha = 1e-6: mean 57.8k, p5-p95 32.8k-86.2k) because IQAE's schedule moves in steps of 2-4x; matching the mean to M dithers between steps.

### 5.3 Classical RMSE / IW-IQAE RMSE at equal queries (> 1 means IW-IQAE is more accurate)

| IQAE alpha | comparison | IW-IQAE brief | IW-IQAE tilt | IW-IQAE peril tilt |
|---|---|---|---|---|
| alpha=1e-06 | same proposal, i.i.d. comparator | 5.26-9.57x | 10.05-21.62x | 10.43-20.13x |
| alpha=1e-06 | same proposal, Sobol comparator | 3.76-8.45x | 4.46-14.77x | 3.81-7.74x |
| alpha=1e-06 | strongest classical (per-peril tilt, Sobol) vs the proposal named | 0.28-0.44x | 1.13-2.67x | 3.81-7.74x |
| alpha=0.05 | same proposal, i.i.d. comparator | 3.12-6.39x | 1.69-4.26x | 1.02-2.33x |
| alpha=0.05 | same proposal, Sobol comparator | 1.84-5.60x | 0.75-2.27x | 0.37-0.88x |
| alpha=0.05 | strongest classical (per-peril tilt, Sobol) vs the proposal named | 0.15-0.21x | 0.15-0.58x | 0.37-0.88x |

Ranges over the five scenarios, per-scenario matrices and the same table for the *median* (typical-run) error in `tilt_benchmark.md` section 3. The i.i.d. comparator uses the delta-snapped proposal the weighted oracle actually loads (exact sqrt(relvar/n) at the cell's realized mean calls); the Sobol comparator is the sampled RMSE at M (cells are within 2.5% of M). At alpha = 0.05 the ratios are held down by the rare gross errors; on the median error the same-proposal ratios are 4.2-20.4x against Sobol and 6.5-32.3x against i.i.d.

### 5.4 Gross errors and RMSE instability (adb-base, 100,000 runs per configuration)

| proposal | alpha | runs with error > 50% | worst error | RMSE (all runs) | median error | RMSE of 300-run blocks: min / median / max |
|---|---|---|---|---|---|---|
| brief | 0.05 | 49 (4.9e-04; 95% CI 3.6e-04-6.5e-04) | 2.215 | 0.0369 | 0.0104 | 0.0160 / 0.0211 / 0.129 |
| brief | 1e-06 | 0 (0.0e+00; 95% CI 0.0e+00-3.7e-05) | 0.174 | 0.0239 | 0.0127 | 0.0195 / 0.0239 / 0.0288 |
| tilt | 0.05 | 28 (2.8e-04; 95% CI 1.9e-04-4.0e-04) | 2.494 | 0.0194 | 0.0023 | 0.0037 / 0.0052 / 0.144 |
| tilt | 1e-06 | 0 (0.0e+00; 95% CI 0.0e+00-3.7e-05) | 0.0322 | 0.0049 | 0.0027 | 0.0042 / 0.0049 / 0.0056 |
| peril | 0.05 | 8 (8.0e-05; 95% CI 3.5e-05-1.6e-04) | 1.581 | 0.0116 | 0.0009 | 0.0015 / 0.0038 / 0.0919 |
| peril | 1e-06 | 0 (0.0e+00; 95% CI 0.0e+00-3.7e-05) | 0.0107 | 0.0017 | 0.0010 | 0.0015 / 0.0017 / 0.0020 |

At alpha = 0.05 the RMSE is a poor summary: report the median, p95 and the gross-error rate with it. (alpha bounds, but does not eliminate, the probability that the final interval misses the amplitude; IQAE only intersects intervals, so one missed round fixes a wrong bracket and the midpoint can be many stopping half-widths off.)

### 5.5 Accuracy versus queries, adb-base (query complexity)

Scrambled-Sobol importance sampling, relative RMSE versus n (replications 1000, 1000, 800, 500, 300, 200):

| proposal | n=1,024 | n=4,096 | n=16,384 | n=65,536 | n=262,144 | n=1,048,576 | log-log slope |
|---|---|---|---|---|---|---|---|
| brief | 1.016 | 0.518 | 0.230 | 0.0826 | 0.0258 | 0.0089 | -0.69 |
| tilt | 0.360 | 0.154 | 0.0623 | 0.0247 | 0.0082 | 0.0030 | -0.69 |
| peril tilt | 0.1000 | 0.0399 | 0.0152 | 0.0059 | 0.0022 | 0.0008 | -0.70 |

Queries needed for a relative RMSE, per-peril tilt (IW-IQAE at alpha = 1e-6: the smallest swept cell, of 9 precision targets x 20,000 runs, whose measured RMSE reaches the target; Sobol: interpolated from the table above):

| target RMSE | i.i.d. paths (exact) | Sobol paths (interp.) | IW-IQAE calls | i.i.d. / IW-IQAE | Sobol / IW-IQAE |
|---|---|---|---|---|---|
| 5.0% | 7,875 | 2,912 | 5,054 | 2x | 0.6x |
| 2.0% | 49,216 | 11,032 | 5,782 | 9x | 1.9x |
| 1.0% | 196,863 | 30,122 | 12,791 | 15x | 2.4x |
| 0.5% | 787,454 | 81,899 | 30,264 | 26x | 2.7x |
| 0.2% | 4,921,586 | 291,971 | 84,599 | 58x | 3.5x |

The same table for the brief and single-tilt proposals and for alpha = 0.05 is in `tilt_benchmark.md` section 6. The IW-IQAE RMSE falls like calls^-1.0 (independent fit: slope -1.03) while the Sobol RMSE falls like n^-0.7, so the ratio grows slowly; the IW-IQAE entries are coarse upper bounds (the sweep has 9 cells), so these ratios are lower bounds on what IQAE can do and Sobol is interpolated.

### 5.6 Classical wall-clock per estimate

Median over 100 estimates at n = M, one scenario at a time, single process (other processes on the machine were not controlled, so indicative): adb-base: i.i.d. 3.1 / 3.4 / 4.1 ms (brief/tilt/peril), Sobol 4.0 ms (peril); adb-independent: i.i.d. 13.4 / 15.0 / 17.9 ms (brief/tilt/peril), Sobol 16.1 ms (peril); adb-common-shock: i.i.d. 3.6 / 3.8 / 4.4 ms (brief/tilt/peril), Sobol 4.5 ms (peril); adb-rain-stress: i.i.d. 3.5 / 3.9 / 4.4 ms (brief/tilt/peril), Sobol 4.5 ms (peril); adb-rain-cover: i.i.d. 2.9 / 3.6 / 3.8 ms (brief/tilt/peril), Sobol 3.9 ms (peril). Building a tilt takes 0.30 ms. Earlier passes gave the same adb-base tilt median to within 3% (3.33, 3.36, 3.43 ms). No emulated-IQAE run time is reported: it is not hardware performance.

### 5.7 Other targets (adb-base; the tilts were designed for the both-exhausted event only)

| target | M | published best classical | IS brief (exact RMSE at M) | IS loss^2 (v2) | IS tilt | IS peril tilt |
|---|---|---|---|---|---|---|
| expected_loss_usd_m | 1,549 | 0.0047 (Stratified IS) | 0.0268 | 0.0334 | 0.0531 | 0.0898 |
| joint_attachment_prob | 5,827 | 0.0283 (Stratified IS) | 0.0427 | 0.0642 | 0.0950 | 0.0714 |
| loss_exceed_T_prob | 5,544 | 0.0451 (Stratified IS) | 0.0450 | 0.0362 | 0.0405 | 0.0732 |
| stop_loss_usd_m | 6,553 | 0.0387 (Stratified IS) | 0.0465 | 0.0309 | 0.0232 | 0.0454 |

The single tilt helps the stop-loss (0.0232 vs 0.0465 for the brief's proposal; the stratified IS in the published table is 0.039); for P(L > 80m) the v2 loss^2 sampler is the best of these (0.0362, single tilt 0.0405). Both tilts are **worse** than the brief's proposal on expected loss and joint attachment, and the per-peril tilt is worse than the single tilt on P(L > 80m) and the stop-loss. They are rare-tail tools, not general-purpose proposals.

### 5.8 Is the exact-amplitude stopping threshold flattering IW-IQAE? (all scenarios)

| alpha | proposal | RMSE answer-free / fixed-eps (range over 5 scenarios) | median answer-free / fixed-eps | runs above 50% error (answer-free, 100,000 runs) |
|---|---|---|---|---|
| 0.05 | brief | 0.59-1.00 | 1.00-1.09 | 32 |
| 0.05 | tilt | 0.54-1.30 | 1.00-1.09 | 19 |
| 0.05 | peril | 0.58-1.55 | 0.95-1.00 | 14 |
| 1e-06 | brief | 1.03-1.08 | 1.00-1.03 | 0 |
| 1e-06 | tilt | 0.94-0.97 | 0.87-1.02 | 0 |
| 1e-06 | peril | 0.97-1.02 | 0.98-1.02 | 0 |

Stopping on max(rel x interval lower bound, floor) (`iqae_adaptive`) never uses the exact amplitude for the threshold; rel is recalibrated on tuning seeds to mean calls ~ M. At alpha = 1e-6 the RMSE agrees with the fixed-eps rule to within 9% in all 15 cells; at alpha = 0.05 the RMSE differs by up to 56% (heavy-tailed: gross-error counts of a few per 20,000 runs), while the median error agrees to within 13% in all 30 cells.

### 5.9 Oracle diagnostics, IQAE settings and a time-boxed CE side-check

* **theta is nearly optimal inside each family** (oracle diagnostic, exact variances): the single-theta rule is within 0.6% of the best theta, with relvar within 0.03% of the family minimum; the per-peril rule is within 2.1e-04 (relative) of the best pair. But the single-theta variance is **very sensitive** to theta: at 0.75x / 1.25x the rule's theta the relvar is 1.7x / 1.8x higher in adb-base, and at 2x it is 9x *worse than plain Monte Carlo*. A noisy, pilot-tuned theta can lose most of the benefit.
* **IQAE settings are untuned in the main rows** (repo defaults: 100 shots per round). adb-base, mean calls ~ M, RMSE (runs above 50% error out of 20,000); the last column is the strongest classical sampler's RMSE (0.0071) divided by the IW-IQAE RMSE for alpha = 1e-6 / 100 shots and alpha = 1e-4 / 25 shots:

| proposal | alpha=1e-6, 100 shots (main rows) | alpha=1e-4, 25 shots | alpha=1e-3, 25 shots | ratio vs strongest classical |
|---|---|---|---|---|
| brief | 0.0238 (0) | 0.0132 (0) | 0.0120 (0) | 0.3x / 0.5x |
| tilt | 0.0049 (0) | 0.0026 (0) | 0.0029 (0) | 1.4x / 2.7x |
| peril tilt | 0.0017 (0) | 0.0018 (0) | 0.0010 (0) | 4.1x / 4.0x |

A larger alpha with fewer shots per round changes the IW-IQAE RMSE at the same mean calls by 1.8-2.0x (brief), 1.7-1.9x (single tilt) and 1.0-1.7x (per-peril tilt; the alpha = 1e-4 cell contains a run with a 20% error that dominates its RMSE, its median error is 0.0007). No run exceeds 50% error in 20,000 runs per cell (a 95% bound of about 1.5e-4 per run) but worst errors reach 25%, against 14% at alpha = 1e-6. Neither side is at its best in the main rows: the repo's IQAE settings are untuned (and alpha = 1e-6 is a safety choice of the official entry), while the classical side has the further gains of section 7.

* **Practical cross-entropy refinement (time-boxed side-check; scratch scripts, not committed).** Pilot-and-refine estimators seeded from the single tilt, every pilot path counted in M = 58,439 on adb-base (4,000 evaluation replications): a generic 100-state one-stage CE with defensive mixing and tempered weights (10,000-path pilot) reached RMSE 0.0243; a two-parameter (earthquake / rain) exponential-family CE fitted from a 1,000-path pilot (about 22 event hits) reached 0.0190, against 0.0519 for the plain tilt. Caveats: hyper-parameters were scored with exact enumeration and the two-parameter family was chosen after seeing the oracle q*; the multi-level variant is fragile. It independently shows that the single tilt is mis-specified for the rain triggers, which the analytic per-peril tilt fixes without a pilot.

## 6. Verification

* `python -m pytest tests/test_tilt.py -q`: 149 tests, about 12 s, no `QJLB_ROOT` needed: q is a valid proposal, theta satisfies its rule, E_q[f w] equals the exact targets to 1e-12 by enumeration for every target and scenario, closed-form W equals the enumerated W, `encode()` has |bias_rel| < 1e-9 for the tilt and the per-peril tilt (the benchmark asserts it for all three), `exact_is_stats` (relvar, W, gain) equals an independent 100-state term-state DP and `encode()` for every target and proposal, the peril solver converges for horizons 2-20, the variance-minimising proposal is stationary and beats every other product proposal, the Sobol estimator is unbiased and better than i.i.d., a fixed-seed statistical test (mean of 200 tilt-IS estimates within 4 exact standard errors), and a cross-check of `exact_targets` against the official exact solver's references recorded in `results/official/validation/*.csv` (25 values, max relative difference 8.9e-14). Mutation-checked on throwaway copies: 25 deliberately broken variants are all caught.
* **Independent re-derivation** (a separate agent, from the definitions only, own enumeration code, no access to `tilt.py`; it predates the per-peril tilt and the Sobol estimator): a, theta, relvar for the brief, loss^2, tilt and CE proposals, W, closed forms, gains, snapped W / gain / register bits and the secondary targets agree with `tilt.py` / the benchmark to 3e-15 relative (theta optimum to 7e-9). An independent plain Monte Carlo of 2.4e7 paths per cell found no bias (|z| < 1).
* **Independent IQAE sweep** (separate agent, own tilt, seeds 777, 36 cells x 20,000 runs on adb-base for the brief and the single tilt; reuses `jointloss.iqae`): mean calls agree with this benchmark's sweep to 0.5-2% in every cell, medians and p95 to within 4%; RMSE differs only where it is outlier-dominated.
* **Review round.** Six independent reviewers (spec compliance, numbers, quotes and wording, code and statistics, derivations, fairness) audited the committed state. They re-derived the per-peril tilt, the variance-minimising proposal, the Sobol, Rao-Blackwellised and tuned-IQAE results and a term-state DP; their findings changed the analysis (strongest classical sampler, CE 'ceiling' retracted, snapped comparators, claim wording). Their scratch scripts are not committed.
* **Reproducibility.** All streams are seeded, so re-running `analysis/benchmark_tilt.py` reproduces every number on the same BLAS configuration (earlier full runs agreed to the last digit on 3,932, 3,175 and about 11,000 compared values; with other BLAS thread counts exact variances can differ at 1e-15 relative).

## 7. Limitations

1. **Ideal emulation and query counts only.** No noise, no hardware, no run-time claim. A classical query (one sampled path, about 50-75 ns) and a quantum query (one application of A) are different objects: the only weighted oracle built and costed is for the loss^2 proposal (52 qubits, 24,545 CX for A and 55,288 CX for Q, `docs/V2_NOTES.md`); the oracles for the brief's and the tilted proposals are **not built or costed**, and the tilted ones need a 7-8 bit log-weight register instead of 6 and a larger weight lookup. The equal-query ratio is also not an equal-depth ratio: the 95th percentile of the largest Grover power is up to 1,577 (each Q a 55k-CX circuit or larger), against a few milliseconds of classical sampling.
2. **Which proposal and which sampler each side uses decides the answer.** With the brief's proposal on the quantum side the best classical sampler is 2.3-3.6x *more* accurate; with the same per-peril tilt on both sides IW-IQAE is 3.8-7.7× more accurate than Sobol sampling (alpha = 1e-6). The proposal for the quantum side was not optimised for the weighted encoding beyond the closed-form rule, and the IQAE settings are untuned (section 5.9).
3. **Budget M is the v2 budget**, not a natural budget for every configuration, and the advantage grows with M (calls ~ 1/error versus n ~ 1/error^1.4 for Sobol, 1/error^2 for i.i.d.). Quote ratios together with M, or use the queries-to-accuracy table (section 5.5).
4. **IQAE details.** 100 shots per round and `min_ratio` 2 as in the repo, not tuned; mean calls move in steps of 2-4x, so mean calls = M is matched by dithering between steps (wide calls distributions; a hard cap at M would not be matched). The stopping threshold of the main rows uses the exact encoded amplitude; the tuning that picks `rel` (about 32,000 runs per cell) is outside M; the answer-free rule agrees (section 5.8). The 5e-4 gross-error rate at alpha = 0.05 holds for this rare-tail setting only; `docs/OFFICIAL_BENCHMARK.md` reports other rates for its own targets. The brief-proposal IW-IQAE cells at alpha = 1e-6 show a small negative bias (up to -0.4%, about 20 standard errors): the midpoint estimator, not the encoding, which is exactly unbiased.
5. **Classical baselines evaluated:** Monte Carlo, Sobol, stratified, importance sampling (brief), loss^2 importance sampling and stratified IS (v2, as published), plus the two tilts with i.i.d. and scrambled-Sobol sampling here. **Not evaluated, and stronger on this instance:** conditioning estimators and the exact solver. Summing the last year exactly (a model-definition-only estimator) lowers the per-peril-tilt variance from 19.7 to 2.3, summing the last two years to 0.22 (exact enumeration, adb-base, scratch check); the exact solver takes about 1 ms (the exact term-state computation is exact and polynomial for the single-factor n-country model too, `docs/SCALING.md`). These are 2/3 of the exact solver in disguise and a smaller quantum oracle could exploit the same structure, so they are not a fair 'classical wins' claim: they show where the black-box comparison stops being meaningful. Also not evaluated: splitting, multilevel Monte Carlo, adaptive CE beyond the side-check. "Best classical" in this note means the best of the sampling baselines evaluated. The scaling table (123x to 36,787x) compares IQAE with *plain* Monte Carlo and is untouched by this work (the Stage 2 session covers n-country comparators).
6. **Scope.** One target, two countries, three years, five scenarios (four distinct problems for the per-peril tilt, see section 3); the exact variances and closed forms use all 10^6 paths. W's closed form needs theta >= 0 and the event structure (S >= L_max with equality attained).
7. **The published numbers come from the repo as committed** (`results/v2_results.json`). The published 'best classical' for the brief's proposal is a 40-replication RMSE (about 11% standard error): 0.117 against an exact 0.144 for adb-base and 0.072 against 0.096 for adb-rain-stress. The repo's `baselines.sobol` uses only 51-59% of the budget M (8 power-of-two blocks, no importance weights) and is a different estimator from the Sobol importance sampler here.
8. The brief's own Table 5 is not in the repository (README and `jointloss/scaling.py` call the validation table "Table 5", the proposal calls it "Table 7"); the exact model was checked against the official solver's values instead. Sections 5.4 and 5.9 quote a few results (independent sweep, CE side-check) from scratch scripts that are not in the repository; they are not used in any headline sentence.

## 8. Recommended claim wording

Every "Current" text below is quoted verbatim from the file (line numbers as of commit 66599da, unchanged since). **None of these files was edited.** Each replacement states ideal (noiseless) emulation, the rare-tail target only, an equal *mean* budget of oracle queries, the IQAE alpha, the strongest classical sampler we evaluated, and the effect of the tilt on both sides; numbers are measured here unless marked published (v2). Two tiers: **true today** (only what was measured and what is built) and **if the tilted weighted oracle is built** (emulated numbers that depend on it). Naming: *single-parameter tilt* = the specified tilt; *per-peril tilt* = the extension.

### 8.1 `README.md`

Current (lines 28-30):

```markdown
* **Importance-weighted IQAE** (grid-snapped proposal, exactly unbiased): on the rare joint tail
  ("both bonds exhausted", about 3 in 100,000), relative error is **1.3-1.8% versus 7.2-14.9% for the
  best classical method at equal budget, in all five scenarios** (4-9× more accurate).
```
Proposed replacement, **true today** (hard-wrap as the file does):

```markdown
* **Importance-weighted IQAE** (grid-snapped proposal, exactly unbiased): on the rare joint tail
  ("both bonds exhausted", 3.9 × 10⁻⁶ to 6.9 × 10⁻⁵ across the five scenarios), in ideal (noiseless)
  emulation at an equal mean budget of 56k-223k oracle queries, IW-IQAE with the brief's proposal
  reaches 1.4-2.6% relative RMSE at IQAE alpha = 1e-6 (2.2-4.3% at alpha = 0.05, where rare
  gross-error runs dominate the RMSE; the median error is 0.7-1.1%). That is 5-10× below importance
  sampling with the same proposal (9.6-14.5%), but it is not an advantage over the best classical
  sampler we evaluated: importance sampling with an analytic per-peril exponential tilt and one
  scrambled Sobol sequence reaches 0.46-0.72% at the same number of sampled paths (IW-IQAE with the
  brief's proposal is 2.3-3.6× less accurate). Per-query comparison only: the weighted oracle that
  was built (loss² proposal) has about 25k CX per query, and this instance is solved exactly in
  about 1 ms.
```
Optional second sentence, **if the tilted weighted oracle is built**:

```markdown
If the same per-peril tilt is loaded into the weighted oracle (emulated; not built or costed; 7-8
register bits), IW-IQAE reaches 0.06-0.18% at alpha = 1e-6, 3.8-7.7× below the same-tilt Sobol
sampler (alpha = 0.05: 0.4-0.9× on the RMSE because of rare gross errors; the median error is still
lower for IW-IQAE).
```
Short variant for an abstract or slide title (true today): 
```text
At an equal mean budget of oracle queries, in ideal noiseless emulation (IQAE alpha = 1e-6), importance-weighted IQAE is 5-10× more accurate than classical importance sampling with the same proposal, but it is not more accurate than the best classical sampler we evaluated (importance sampling with an analytic per-peril tilt and Sobol points, 2.3-3.6× more accurate). Per oracle query, not per unit of time or gates; no hardware result.
```
Current (line 31) - qualifiers only (the tilts do not help expected loss, so the ranking is unaffected):

```markdown
* **Where classical still wins:** on expected loss, stratified importance sampling (a stronger
  classical baseline we added) is about 4× more accurate than QAE. We report this.
```
Proposed:

```markdown
* **Where classical still wins:** on expected loss, stratified importance sampling (a stronger classical baseline we added) is about 4× more accurate than ideal-emulated IW-IQAE at the same query budget (adb-base, IQAE alpha = 0.05). We report this.
```
### 8.2 `docs/V2_NOTES.md`

Current (lines 42-43):

```markdown
**Equal-budget comparison, all five scenarios.** IW-IQAE (brief's proposal) is run to a 10%
target, and every classical method gets the same mean budget. Relative RMSE:
```
Proposed:

```markdown
**Equal-budget comparison, all five scenarios.** IW-IQAE (brief's proposal) is run to a 10% amplitude target at IQAE alpha = 0.05 (200 runs), and each classical method gets the same mean number of oracle queries (sampled paths for classical; except `baselines.sobol`, which uses the largest power-of-two blocks, 51-59% of the budget, and no importance weights). The classical set is Monte Carlo, Sobol, importance sampling (brief's proposal) and stratified importance sampling; the loss² importance sampler and the exponential tilts of `docs/CLASSICAL_EXTENSION.md` are not in this table. Quantum numbers are ideal (noiseless) emulation. Relative RMSE:
```
Current table (lines 45-55) keeps its numbers (they are the published ones) but needs these notes and extra columns. Proposed addition below the table (long-run values from `results/classical_extension/tilt_benchmark.json`; 'IS' = i.i.d. importance sampling, 'IS Sobol' = one scrambled Sobol sequence, both with the per-peril tilt):

```markdown
| Scenario | Budget | IW-IQAE brief, α=0.05, 200 runs (published) | same, 20,000 runs | IW-IQAE brief, α=1e-6 | IS brief proposal | IS per-peril tilt | IS Sobol per-peril tilt | IW-IQAE per-peril tilt, α=1e-6 (oracle not built) |
|---|---|---|---|---|---|---|---|---|
| adb-base | 58k | 0.0180 | 0.0433 | 0.0238 | 0.143 | 0.0181 | 0.0071 | 0.0017 |
| adb-independent | 223k | 0.0170 | 0.0217 | 0.0144 | 0.148 | 0.0117 | 0.0046 | 0.0006 |
| adb-common-shock | 65k | 0.0127 | 0.0365 | 0.0145 | 0.122 | 0.0165 | 0.0056 | 0.0013 |
| adb-rain-stress | 65k | 0.0148 | 0.0299 | 0.0144 | 0.0959 | 0.0178 | 0.0064 | 0.0017 |
| adb-rain-cover | 56k | 0.0182 | 0.0417 | 0.0258 | 0.136 | 0.0180 | 0.0072 | 0.0018 |
```
Current (lines 60-62):

```markdown
* On the **rare joint tail**, ideal IW-IQAE is 4–9× more accurate than the best classical
  method at the same budget, in all five scenarios. This is where the brief locates the
  bottleneck.
```
Proposed:

```markdown
* On the **rare joint tail**, ideal IW-IQAE with the brief's proposal is 5-10× (IQAE alpha = 1e-6) or 3-6× (alpha = 0.05, 20,000 runs) more accurate than i.i.d. importance sampling with the same proposal at an equal mean query budget (the published 4–9× used alpha = 0.05 over 200 runs, whose long-run RMSE is 1.3–2.9× larger because of rare gross-error runs). It is **not** more accurate than the best classical sampler we evaluated: importance sampling with an analytic per-peril exponential tilt and scrambled Sobol points reaches 0.46-0.72% against 1.4-2.6% for IW-IQAE (alpha = 1e-6), i.e. IW-IQAE is 2.3-3.6× less accurate. With the per-peril tilt on both sides the emulated IW-IQAE advantage over Sobol sampling is 3.8-7.7× at alpha = 1e-6 and 0.4-0.9× at alpha = 0.05 (the tilted weighted oracle is not built). Queries, not gates or time; this instance is solved exactly in about 1 ms.
```
Current (lines 65-67):

```markdown
* The two extra classical baselines (IS with a loss² tilt, and stratified IS with pilot-based
  Neyman allocation) are stronger than the brief's four on several targets. They are included
  so the quantum method is compared against the best classical methods, not only the easiest.
```
Proposed:

```markdown
* The two extra classical baselines (IS with a loss² tilt, and stratified IS with pilot-based Neyman allocation) are stronger than the brief's four on several targets. In the equal-budget table the classical set is the brief's Monte Carlo, Sobol and importance sampling plus stratified IS; "best classical" means the best of those, not of all classical methods. Stronger practical samplers exist for the rare tail (`docs/CLASSICAL_EXTENSION.md`): an analytic exponential tilt per peril cuts the relative RMSE of importance sampling at these budgets by 5–12×, and scrambled Sobol points by a further 2.6–3.0×.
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
Proposed: append "for the grid-snapped proposals (delta = 0.25); exponential tilts reach 9–20× (single tilt) and 21–73× (per-peril tilt) on the same grid with 7–8 register bits (emulated; those oracles are not built)".

### 8.3 `submission/proposal/proposal.html`

(HTML replacements use the file's conventions: en dashes for ranges, ×, `&nbsp;` around = and ×.)

Abstract, current (line 75):

```html
At equal query budget, ideal importance-weighted IQAE estimates the rare joint tail with 1.3–1.8% relative RMSE in all five benchmark scenarios, against 7–15% for the best classical baseline. That is 4–9× more accurate per query.
```
Proposed, **true today**:

```html
At an equal mean budget of 56k–223k oracle queries, ideal (noiseless) emulation of importance-weighted IQAE with the brief's proposal estimates the rare joint tail with 1.4–2.6% relative RMSE in all five benchmark scenarios (IQAE α&nbsp;=&nbsp;10<sup>−6</sup>), 5–10× below importance sampling with the same proposal (9.6–14.5%). It is not an advantage over the best classical sampler we evaluated, importance sampling with an analytic per-peril exponential tilt and scrambled Sobol points, which reaches 0.46–0.72% at the same number of paths (2.3–3.6× lower RMSE). If the same tilt is loaded into the weighted oracle (emulated; not yet built) the IW-IQAE advantage over that sampler is 3.8–7.7× (α&nbsp;=&nbsp;10<sup>−6</sup>). Per oracle query, not per unit of time or gates.
```
Fair baselines, current (line 108):

```html
<li><b>Exact reference and fair baselines.</b> The brief's four sampling baselines (Monte Carlo, scrambled Sobol, stratified, importance sampling), plus two <i>stronger</i> classical baselines we added so the quantum method is not compared only against the easiest: importance sampling with a loss<sup>2</sup> tilt, and stratified importance sampling with pilot-based Neyman allocation.</li>
```
Proposed: append "The equal-budget tables (Tables 3 and 4) contain four classical methods: Monte Carlo, scrambled Sobol, importance sampling with the brief's proposal and stratified importance sampling with pilot-based Neyman allocation; the brief's plain stratified sampler and the loss<sup>2</sup>-tilt sampler are not in them. Importance sampling with an exponential tilt per peril, with i.i.d. or scrambled Sobol points, is a stronger classical baseline on the rare tail and is reported in <code>docs/CLASSICAL_EXTENSION.md</code>."

Importance sampling at 'about 12%', current (line 102, second sentence):

```html
At <i>a</i>&nbsp;=&nbsp;3.2&nbsp;×&nbsp;10<sup>−5</sup>, Monte Carlo and scrambled Sobol still show 60–70% relative RMSE at 65,536 paths. Importance sampling is the strongest of the brief's baselines at about 12%.
```
Proposed: append "This is the brief's proposal; an analytic exponential tilt per peril reduces it to 1.8%." (exact i.i.d. RMSE at 58,439 paths, adb-base).

Table 3 caption, current (line 163):

```html
<div class="caption"><b>Table 3.</b> Equal-budget comparison on the rare joint tail (both bonds exhausted), all five scenarios. IW-IQAE uses the brief's proposal, run to a 10% target; each classical method gets the same mean budget. Relative RMSE; best per row in green.</div>
```
Proposed:

```html
<div class="caption"><b>Table 3.</b> Equal-budget comparison on the rare joint tail (both bonds exhausted), all five scenarios. IW-IQAE uses the brief's proposal in ideal (noiseless) emulation, run to a 10% target at IQAE α&nbsp;=&nbsp;0.05 (200 runs). The classical set is Monte Carlo, Sobol, importance sampling with the brief's proposal and stratified importance sampling, each with the same mean number of oracle queries. Relative RMSE; best per row in green. With 20,000 runs the IW-IQAE RMSE is 2.2–4.3% (rare gross-error runs; median error 0.7–1.1%); at α&nbsp;=&nbsp;10<sup>−6</sup> it is 1.4–2.6%. Importance sampling with an analytic exponential tilt per peril reaches 0.5–0.7% (scrambled Sobol points) at the same budgets (new Table 3b: the table proposed for <code>docs/V2_NOTES.md</code> above, one row per scenario).</div>
```
Table 4 (lines 176-183) - not quoted before; its caption and 'Best classical' column carry the same missing qualifiers and 'Importance, 6.5× worse' / 'Stratified IS, 2.1× worse' / '2.6× worse' contradict the new text:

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
<p class="small">At the same budgets importance sampling with an exponential tilt reaches 0.0184 (per-peril tilt, i.i.d.; 0.0071 with scrambled Sobol points) on both bonds exhausted and 0.0232 on the stop-loss (single tilt), and the loss<sup>2</sup>-tilt sampler reaches 0.0362 on Pr(<i>L</i>&nbsp;&gt;&nbsp;US$80m) (exact values).</p>
```
Rare-tail bullets, current (lines 191-193):

```html
<li><b>Rare joint tail:</b> ideal IW-IQAE is 4–9× more accurate per query than the best classical method in all five scenarios, including <span class="mono">adb-independent</span> where the target is 3.9&nbsp;×&nbsp;10<sup>−6</sup>. This is where the brief locates the bottleneck.</li>
<li><b>Tail expectations and exceedance:</b> 2–3× more accurate than the best classical method at equal budget.</li>
<li><b>Smooth, common targets:</b> strong classical methods win or tie. Stratified importance sampling is 4.4× better on expected loss, and Sobol is competitive. We report this rather than hide it; it is also why our engine keeps a classical-first path (Section 5).</li>
```
Proposed (the tail-expectation numbers are from `tilt_benchmark.md` section 9, adb-base, α&nbsp;=&nbsp;10<sup>−6</sup>, exact classical RMSE at the v2 budgets, 20,000 IQAE runs):

```html
<li><b>Rare joint tail:</b> in ideal emulation at an equal mean query budget (α&nbsp;=&nbsp;10<sup>−6</sup>), IW-IQAE with the brief's proposal is 5–10× more accurate than importance sampling with the same proposal in all five scenarios, including <span class="mono">adb-independent</span> where the target is 3.9&nbsp;×&nbsp;10<sup>−6</sup>, but 2.3–3.6× <i>less</i> accurate than the best classical sampler we evaluated (importance sampling with an exponential tilt per peril and scrambled Sobol points). With that tilt on both sides the emulated advantage is 3.8–7.7× (the tilted weighted oracle is not built or costed). This is where the brief locates the bottleneck.</li>
<li><b>Tail expectations and exceedance:</b> α&nbsp;=&nbsp;10<sup>−6</sup>, ideal emulation, equal mean queries, adb-base, IW-IQAE with the brief's proposal: Pr(<i>L</i>&nbsp;&gt;&nbsp;US$80m) is 2.4× more accurate than the best i.i.d. importance sampler evaluated (1.5% vs 3.6%, the loss<sup>2</sup> tilt); the stop-loss is 1.1× (2.1% vs 2.3% for importance sampling with the single-parameter exponential tilt). With that single tilt in the weighted oracle the emulated stop-loss RMSE is 0.77% (3.0×); that oracle is not built, and the weighted encoding of expectation targets is not costed.</li>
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
<tr><td>Stronger classical methods close the gap</td><td>They already do: importance sampling with an exponential tilt per peril and scrambled Sobol points is more accurate than IW-IQAE with the brief's proposal at the same query budget (classical RMSE 0.28–0.44× that of IW-IQAE at α&nbsp;=&nbsp;10<sup>−6</sup>; 0.15–0.21× at α&nbsp;=&nbsp;0.05). Keep them in the benchmark, quote the same-proposal comparison, and report the crossover honestly; the library ships the classical engine regardless.</td></tr>
```
Roadmap and plan sentences that use 'best classical method' as a yardstick (lines 316 and 330):

```html
<tr><td>3–5<br><span class="muted">GPU</span></td><td>Scaling: <i>n</i>-country factor loader (<i>n</i>&nbsp;=&nbsp;3…10), conditional-DP exact references, tensor-train references for multi-factor dependence; GPU statevector runs of reduced instances.</td><td>Qubit and gate counts versus <i>n</i>; accuracy-per-query curves at <i>n</i>&nbsp;≥&nbsp;5; crossover map against the best classical method.</td></tr>
<tr><td>Classical bottleneck analysis</td><td>Accuracy at fixed budget on the rare joint tail versus portfolio size, against six classical baselines including stratified IS and tensor networks.</td></tr>
```
Proposed: define the classical set in both rows as "the classical baselines of the brief, stratified importance sampling, and importance sampling with exponential tilts (single-parameter and per-peril) with i.i.d. and scrambled Sobol sampling".

Figure 1 caption, current (line 159; the plotted IW-IQAE curve uses the loss<sup>2</sup> proposal while Tables 3-4 use the brief's):

```html
<figcaption><b>Figure 1.</b> Relative RMSE versus budget on <span class="mono">adb-base</span> for all five targets. Solid lines with circles are classical (paths); dashed lines with squares are quantum (oracle calls, ideal emulation). MLAE is our first prototype. Isolated RMSE spikes on quantum curves are the 1–2% of IQAE runs whose confidence interval missed; medians are smooth.</figcaption>
```
Proposed: append "The classical curves are Monte Carlo, Sobol, importance sampling with the brief's proposal, loss<sup>2</sup>-tilt importance sampling and stratified importance sampling; importance sampling with an exponential tilt, which is stronger on the rare-tail panel, is not plotted, and the IW-IQAE curve uses the loss<sup>2</sup> proposal."

Scaling sentence, current (line 219; the "37,000×" is against *plain* Monte Carlo):

```html
Monte Carlo then needs 3.1×10<sup>11</sup> samples for 10% error, against 8.5×10<sup>6</sup> IQAE oracle calls: about 37,000× fewer, and the gap widens as the tail gets rarer.
```
Proposed: replace "Monte Carlo then needs" by "Plain Monte Carlo then needs" and append "Stronger classical samplers (importance sampling with exponential tilts) are not evaluated at <i>n</i> &gt; 2 in this table. At <i>n</i> = 2 importance sampling with an analytic per-peril exponential tilt reaches 10% relative error with about 1,969 paths, against 3,161,151 for plain Monte Carlo (1,606× fewer) and the 2.6&nbsp;×&nbsp;10<sup>4</sup> plain-IQAE calls of this table (same 10%-error definition)."

### 8.4 Other places that carry the same wording (not edited, not quoted in full)

* `submission/deck/build_deck.js`: slide 6 title (line 164, "4–9× more accurate at equal budget"), table rows and chart data (167-172, 184-185), caption (175), speaker notes (121, 194-196), the "2.6–4×" gain card (154) and the baseline slide (105-121); the `.pptx` and `.pdf` are derived and must be rebuilt (the script hard-codes Linux paths).
* `submission/proposal/Technical_Proposal.pdf` (re-render with `submission/proposal/render.py` after any `proposal.html` edit); `proposal.html` lines 203-220 and `docs/SCALING.md` 55-76 and 92 (MC/IQAE ratios against plain Monte Carlo; "2.6–4×", gain over plain QAE).
* `analysis/tail_baselines_redteam.py` docstring restates the claim; `docs/OFFICIAL_BENCHMARK.md:57` says "about 1 run in 20" while its own table (line 65) and `proposal.html:230` say about 1%.

## 9. Reproduce

```bash
python -m pytest tests/test_tilt.py -q                      # 149 tests, ~12 s, no QJLB_ROOT needed
python analysis/benchmark_tilt.py --workers 12               # ~10 min on 12 cores -> results/classical_extension/tilt_benchmark.{json,md}
python analysis/benchmark_tilt.py --quick --out-dir /tmp/q   # 30 s smoke test
python analysis/benchmark_tilt.py --timing-only              # re-measure classical wall-clock (idle machine)
```

## 10. AI use

This extension (module, tests, benchmark, results and this note) was produced with Claude Code (Sonnet 5.5, Stage 1) under the repository owner's instructions. Subagent checks (independent exact re-derivation, independent IQAE sweep, claim-sentence survey, time-boxed CE side-check, and a six-reviewer adversarial review) were used for cross-validation; their scratch scripts are not part of the repository. The authors are responsible for reviewing the code, the results and the claim wording before any of it enters the submission.
