# Classical benchmarking extension (Stage 1): exponential-tilt importance sampling vs IW-IQAE

Branch `feat/classical-benchmark-extension`. Code: [`jointloss/tilt.py`](../jointloss/tilt.py), [`tests/test_tilt.py`](../tests/test_tilt.py), [`analysis/benchmark_tilt.py`](../analysis/benchmark_tilt.py). Results: [`results/classical_extension/tilt_benchmark.md`](../results/classical_extension/tilt_benchmark.md) (tables) and `tilt_benchmark.json` (every number, seeds and settings). Everything here is additive: no existing file was changed.

> **Scope of every number below.** Quantum results are *ideal (noiseless) measurement-statistics emulation*, not hardware. Comparisons are at an equal **query budget** (one classical query = one sampled 3-year path; one quantum query = one application of the oracle A, `shots*(2k+1)` per round, as in `jointloss/iqae.py`). A query is not a gate count and not a run time. Target: the rare joint tail "both bonds exhausted".

## 1. Summary

1. **The classical baseline in the published comparison was weak.** At the v2 budgets M = 56,376-222,714 the exact relative RMSE of importance sampling is 9.6%-14.5% with the brief's proposal, 3.0%-5.7% with the specified exponential tilt (one parameter, set analytically) and 1.2%-1.9% with a **peril-split tilt** (same rule, one parameter per peril; an extension beyond the spec). The peril tilt needs no sampling, pilot or tuning and its variance is within 5% of the *oracle-assisted* CE-optimal product proposal in all five scenarios.
2. **The published IW-IQAE accuracy (1.3-1.8%) is a typical 200-run value, not the long-run RMSE.** At the textbook confidence alpha = 0.05 about 1 run in 2,000 returns a grossly wrong answer, always an interval that misses the truth (adb-base: 49 of 100,000 runs with error above 50%, 95% CI 1 in 1,500 to 1 in 2,800; errors up to 2.2x the true value), which swings the RMSE of 300-run blocks between 1.6% and 12.9%. Over 20,000 runs per cell the RMSE with the brief's proposal is 2.2%-4.3% (1.3-2.9x the published values) although the median error stays near 1% (0.7%-1.1%). At alpha = 1e-6, the setting the team adopted, none of 300,000 runs (all cells) exceeds 50% error (worst 13.7%) and the RMSE is 1.4%-2.6%.
3. **Against the strongest classical baseline the published pairing shows no advantage.** IW-IQAE with the brief's proposal (alpha = 1e-6) versus classical importance sampling with the peril tilt at the same number of queries: classical RMSE / quantum RMSE = 0.7-1.2x (0.4-0.6x at alpha = 0.05). The published 4-9x (per scenario 4.9-9.2x) compared the brief-proposal quantum run with the brief-proposal classical sampler.
4. **The tilt helps the quantum side at least as much.** From the brief's to the peril proposal the IW-IQAE RMSE at M (alpha = 1e-6) falls 8.6-24.1x, against 5.5-12.2x for classical importance sampling. Loading the same proposal into the weighted oracle raises the amplitude gain sqrt(1/W) from 2.3-2.5 (brief) to 10.9-22.4 (tilt) and 23.4-82.3 (peril tilt) with ideal weights (2.2-2.6, 9.3-19.6, 20.5-72.8 on the repo's delta = 0.25 grid, which needs 7-8 register bits instead of 6). With the **same proposal on both sides** and alpha = 1e-6, IW-IQAE has 5.3-10.1x (brief), 9.9-22.3x (tilt) and 10.4-20.1x (peril tilt) lower RMSE at an equal budget of 56,376-222,714 queries (ideal emulation).
5. **At equal accuracy the query ratio grows** (IQAE error falls like 1/queries, sampling error like 1/sqrt(n)). adb-base, alpha = 1e-6, peril tilt on both sides: RMSE 1%: 196,863 paths vs 12,791 calls (15x); 0.5%: 787,454 vs 30,264 (26x); 0.2%: 4,921,586 vs 84,599 (58x) (IW-IQAE = smallest swept cell reaching the RMSE: an upper bound).
6. **What this does not show.** It says nothing about gates or time (the weighted oracle is a 24,545-CX circuit for the brief's proposal; the tilted weighted oracles are not built or costed), nothing about noise, and the tilts are rare-tail tools: they are *worse* than the brief's proposal for expected loss and joint attachment (section 5.7).

## 2. Setting and notation

Annual state s (100 states) with law p(s) and uncapped annual loss l(s) (USD m); the term path x = (s1, s2, s3) has i.i.d. years; its capped term state gives the payoff. S(x) = l(s1)+l(s2)+l(s3) is the uncapped path loss and L_max = 160 USD m the maximum term loss (2 x (earthquake + precipitation sub-limit), every scenario). The event A = {both bonds exhausted} needs the capped term loss to equal L_max, so A is contained in {S >= L_max}. a = P(A) = 3.9e-6 to 6.9e-5 across the five scenarios.

## 3. The proposals

**Single-theta tilt (specified).** q(s) = p(s) exp(theta l(s)) / Z_q. *Large-deviation rule:* with Lambda(theta) = ln E_p[exp(theta l)], pick theta so that Lambda'(theta) = E_q[l] = L_max / 3: under q a typical year already carries a third of the loss needed over three years. This is the standard exponential change of measure (Esscher / Cramer, Siegmund 1976) for a sum-exceedance event; it is logarithmically efficient as the number of years grows, and with three years it is a heuristic, so exact variances are always computed by enumeration. E_q[l] is increasing in theta (derivative Var_q[l]), so theta is found by bisection (`exp_tilt_proposal`). No sampling is involved.

**Likelihood ratio and unbiasedness.** For a path drawn from q^3, w(x) = prod_y p(s_y)/q(s_y) = Z^3 exp(-theta S(x)) with Z = E_p[exp(theta l)]. For any payoff f, E_q[f w] = sum_x q(x) f(x) p(x)/q(x) = E_p[f] because q > 0 wherever p > 0, so mean_i f(x_i) w(x_i) is unbiased, with exact one-sample relative variance relvar = E_p[f^2 w] / a^2 - 1 (relative RMSE at n paths = sqrt(relvar/n)). `tests/test_tilt.py` checks E_q[f w] against the exact targets to 1e-12 *by enumeration* for all five targets and scenarios.

**Why W has a closed form.** The tilted weight depends on the path only through S(x). On A, S >= L_max, and S = L_max is attained (state 99 = (4,4,1,1) in one year, loss-free years otherwise), so the largest weight on the event is **W = Z^3 exp(-theta L_max)** with no enumeration of the 10^6 paths (checked: ratio to the enumerated maximum 1 +- 3e-15, all scenarios). Since f^2 = f <= 1 and w <= W on A, **relvar <= W/a - 1**. The same W normalises the importance-weighted amplitude encoding, whose gain over plain QAE is sqrt(1/W) (encoded amplitude a/W). So one quantity, W, bounds the classical variance and sets the quantum gain. (Side remark verified by test: the brief's proposal also has a closed form here, W = 8E/(E + L_max) with E = E_p[l], because ln(p/q) is convex in l; the max is again at (L_max, 0, 0).) With the repo's grid-snapped weights (delta = 0.25) w depends on the path through the integer register sum instead of S; W is then computed by enumeration (a small DP would do) and the gain is slightly different (section 5.1).

**Peril-split tilt (extension).** The event needs the earthquake loss to reach its cap *and* the precipitation loss to reach its cap, but a rain trigger is rare per USD m of loss and an earthquake step is not. One theta on the total loss therefore under-tilts the rain triggers: the variance-optimal theta per USD m is about 0.22 for rain and 0.046 for earthquake in adb-base. `exp_tilt_peril_proposal` applies the same saddle-point rule to each peril, q ~ p exp(theta_quake l_quake + theta_rain l_rain) with E_q[l_quake] = L_quake/3 and E_q[l_rain] = L_rain/3 (damped Newton on the convex dual; no tuning), and W = Z^3 exp(-theta_quake L_quake - theta_rain L_rain) is again closed-form. *Disclosure:* the peril split was suggested by an oracle diagnostic (the CE-optimal proposal and a time-boxed CE side-check, section 5.9); the rule itself has no free parameter, and the exact variance at the rule's thetas is within 2e-04 (relative) of the best pair of thetas.

## 4. What was run

* **Budgets.** M per scenario = the mean number of oracle calls of the published v2 IW-IQAE run (`results/v2_results.json`, brief's proposal, alpha = 0.05, 10% target): 58,439, 222,714, 64,777, 64,550, 56,376 for adb-base, adb-independent, adb-common-shock, adb-rain-stress, adb-rain-cover.
* **Estimators and labels.** *Practical* = uses only information available without the answer: classical IS with the brief, tilt and peril-tilt proposals (no pilot, no tuning, so no budget deduction). *Practical\** = IW-IQAE through `weighted.encode()` (delta = 0.25, `|bias_rel| < 1e-9` asserted) and `iqae.iqae()` (100 shots per round) at alpha = 0.05 and 1e-6: its stopping threshold eps = rel x encoded amplitude uses the exact encoded amplitude, as in v2, with `rel` calibrated on *tuning* seeds so that mean calls are within a few percent of M (section 5.8 repeats adb-base with an answer-free stopping rule). *Oracle-assisted* = the CE-optimal product proposal and the theta scans (exact variances): ceilings and diagnostics, never headline results.
* **Replications and seeds.** Classical: 2000 replications per cell. IW-IQAE: 20,000 runs per cell (tuning: coarse grid then bisection on separate seeds); failure study 100,000 runs per configuration; sweep 20,000 runs per cell. Seeds: `SeedSequence([20261125, ...])` for tuning and `SeedSequence([20261128, scenario, section, ...])` for everything reported (all in the JSON). The published numbers are cited from `results/v2_results.json` (40 classical / 200 quantum replications) and never recomputed into it.
* **Metrics.** Relative RMSE with a 95% bootstrap CI, relative bias +- SE, median, p95 and worst absolute relative error, the distribution of calls (mean, p5, p50, p95), the number of runs with error above 50% (Clopper-Pearson 95% CI), interval coverage, and classical wall-clock per estimate.

## 5. Results

### 5.1 Exact properties (enumeration of all 10^6 paths)

| scenario | a | theta (tilt) | theta quake / rain (peril) | relvar brief | relvar tilt | relvar peril tilt | relvar CE-optimal (ORACLE) |
|---|---|---|---|---|---|---|---|
| adb-base | 3.16e-05 | 0.0486 | 0.0462 / 0.2186 | 1208 | 158 | 19.7 | 20.0 |
| adb-independent | 3.92e-06 | 0.0553 | 0.0524 / 0.3199 | 4663 | 731 | 31.5 | 30.2 |
| adb-common-shock | 4.40e-05 | 0.0452 | 0.0430 / 0.2186 | 999 | 158 | 18.6 | 18.7 |
| adb-rain-stress | 6.92e-05 | 0.0483 | 0.0462 / 0.1776 | 598 | 76 | 19.8 | 19.1 |
| adb-rain-cover | 3.16e-05 | 0.0590 | 0.0539 / 0.1093 | 1075 | 51 | 19.7 | 20.0 |

Relative RMSE of classical IS at M is sqrt(relvar/M) (exact): brief 0.144, 0.145, 0.124, 0.0963, 0.138; tilt 0.0519, 0.0573, 0.0494, 0.0342, 0.0302; peril 0.0184, 0.0119, 0.0169, 0.0175, 0.0187; oracle_ce 0.0185, 0.0116, 0.0170, 0.0172, 0.0188 (scenarios in the order above).

Amplitude gain sqrt(1/W): ideal weights, then the repo's delta = 0.25 grid (with the log-weight register width):

| scenario | brief ideal | brief delta=0.25 | tilt ideal | tilt delta=0.25 | peril ideal | peril delta=0.25 |
|---|---|---|---|---|---|---|
| adb-base | 2.45 | 2.64 (6 bits) | 12.99 | 12.95 (7 bits) | 35.48 | 32.69 (8 bits) |
| adb-independent | 2.45 | 2.64 (6 bits) | 17.52 | 15.83 (7 bits) | 82.25 | 72.76 (8 bits) |
| adb-common-shock | 2.45 | 2.64 (6 bits) | 10.94 | 9.26 (7 bits) | 30.78 | 30.70 (7 bits) |
| adb-rain-stress | 2.32 | 2.20 (6 bits) | 12.50 | 11.57 (7 bits) | 23.39 | 20.51 (7 bits) |
| adb-rain-cover | 2.46 | 2.49 (6 bits) | 22.36 | 19.57 (7 bits) | 35.48 | 32.69 (8 bits) |

Snapping to the delta = 0.25 grid costs 0.3%-15% of the single tilt's gain and 0.2%-12% of the peril tilt's (W is inflated by up to 40% for the single tilt), and a finer grid does not help monotonically (delta = 0.125 rounds differently, see the JSON). Every encoded proposal is exactly unbiased (|bias_rel| < 1e-9).

### 5.2 Equal query budget M, five scenarios, both confidence levels (relative RMSE)

Classical (recomputed with 2,000 replications, sampled RMSE [95% bootstrap CI]; the published values are shown for reference):

| scenario | M | published best classical (40 reps) | IS brief | IS tilt | IS peril tilt | CE-optimal product (ORACLE, exact) |
|---|---|---|---|---|---|---|
| adb-base | 58,439 | 0.117 | 0.143 | 0.0516 | 0.0181 | 0.0185 |
| adb-independent | 222,714 | 0.149 | 0.148 | 0.0586 | 0.0117 | 0.0116 |
| adb-common-shock | 64,777 | 0.117 | 0.122 | 0.0501 | 0.0165 | 0.0170 |
| adb-rain-stress | 64,550 | 0.0721 | 0.0959 | 0.0351 | 0.0178 | 0.0172 |
| adb-rain-cover | 56,376 | 0.142 | 0.136 | 0.0311 | 0.0180 | 0.0188 |

IW-IQAE at mean calls = M (20,000 runs per cell; RMSE, with median error in brackets; n>50% = runs with error above 50%):

| scenario | published IW-IQAE (brief, 0.05, 200 runs) | brief a=0.05 | tilt a=0.05 | peril a=0.05 | brief a=1e-6 | tilt a=1e-6 | peril a=1e-6 |
|---|---|---|---|---|---|---|---|
| adb-base | 0.0180 | 0.0433 (0.0104; 14) | 0.0122 (0.0023; 2) | 0.0081 (0.0009; 0) | 0.0238 (0.0128; 0) | 0.0049 (0.0027; 0) | 0.0017 (0.0010; 0) |
| adb-independent | 0.0170 | 0.0217 (0.0079; 1) | 0.0299 (0.0013; 12) | 0.0100 (0.0003; 3) | 0.0144 (0.0093; 0) | 0.0026 (0.0015; 0) | 0.0006 (0.0003; 0) |
| adb-common-shock | 0.0127 | 0.0365 (0.0077; 13) | 0.0122 (0.0025; 2) | 0.0117 (0.0008; 6) | 0.0145 (0.0096; 0) | 0.0050 (0.0031; 0) | 0.0013 (0.0008; 0) |
| adb-rain-stress | 0.0148 | 0.0299 (0.0074; 12) | 0.0160 (0.0014; 3) | 0.0174 (0.0008; 4) | 0.0144 (0.0092; 0) | 0.0026 (0.0016; 0) | 0.0017 (0.0010; 0) |
| adb-rain-cover | 0.0182 | 0.0417 (0.0113; 6) | 0.0182 (0.0014; 7) | 0.0082 (0.0009; 2) | 0.0258 (0.0139; 0) | 0.0027 (0.0016; 0) | 0.0018 (0.0010; 0) |

Per-cell tuning, CIs, bias, p95, worst error, interval coverage and the calls distribution (mean, p5, p50, p95) are in `tilt_benchmark.md` sections 2 and 4; the mean calls of every cell are within 2% of M. The calls are widely spread (for example adb-base, peril tilt, alpha = 1e-6: mean 57.8k, p5-p95 32.8k-86.2k) because IQAE's schedule moves in steps of about 2-3x.

### 5.3 Effect of the proposal on both sides (classical RMSE / IW-IQAE RMSE at equal realized queries; > 1 means IW-IQAE is more accurate)

| confidence | comparison | IW-IQAE brief | IW-IQAE tilt | IW-IQAE peril tilt |
|---|---|---|---|---|
| alpha=1e-06 | same proposal on both sides | 5.3-10.1x | 9.9-22.3x | 10.4-20.1x |
| alpha=1e-06 | classical = peril tilt (strongest practical), IW-IQAE = proposal named | 0.7-1.2x | 3.4-6.9x | 10.4-20.1x |
| alpha=0.05 | same proposal on both sides | 3.2-6.7x | 1.7-4.2x | 1.0-2.3x |
| alpha=0.05 | classical = peril tilt (strongest practical), IW-IQAE = proposal named | 0.4-0.6x | 0.4-1.5x | 1.0-2.3x |

Ranges over the five scenarios; the per-scenario matrix and the same table for the *median* (typical-run) error are in `tilt_benchmark.md` section 3. At alpha = 0.05 the ratios are held down by the rare gross errors; on the median error the same-proposal ratios are 7-32x (both confidence levels).

### 5.4 Gross errors and RMSE instability at alpha = 0.05 (adb-base, 100,000 runs per configuration)

| proposal | alpha | runs with error > 50% | worst error | RMSE (all runs) | median error | RMSE of 300-run blocks: min / median / max |
|---|---|---|---|---|---|---|
| brief | 0.05 | 49 (4.9e-04; 95% CI 3.6e-04-6.5e-04) | 2.215 | 0.0369 | 0.0104 | 0.0160 / 0.0211 / 0.129 |
| brief | 1e-06 | 0 (0.0e+00; 95% CI 0.0e+00-3.7e-05) | 0.174 | 0.0239 | 0.0127 | 0.0195 / 0.0239 / 0.0288 |
| tilt | 0.05 | 28 (2.8e-04; 95% CI 1.9e-04-4.0e-04) | 2.494 | 0.0194 | 0.0023 | 0.0037 / 0.0052 / 0.144 |
| tilt | 1e-06 | 0 (0.0e+00; 95% CI 0.0e+00-3.7e-05) | 0.0322 | 0.0049 | 0.0027 | 0.0042 / 0.0049 / 0.0056 |
| peril | 0.05 | 8 (8.0e-05; 95% CI 3.5e-05-1.6e-04) | 1.581 | 0.0116 | 0.0009 | 0.0015 / 0.0038 / 0.0919 |
| peril | 1e-06 | 0 (0.0e+00; 95% CI 0.0e+00-3.7e-05) | 0.0107 | 0.0017 | 0.0010 | 0.0015 / 0.0017 / 0.0020 |

An independent sweep (36 cells x 20,000 runs, separate seeds and code) found that every one of its 118 runs with error above 50% had an interval that missed the truth, mostly overestimates (106 of 118). At alpha = 0.05 the RMSE is therefore a poor summary: report the median, p95 and the gross-error rate with it.

### 5.5 Accuracy versus queries, adb-base (query complexity)

Queries needed for a relative RMSE (classical: exact n = relvar/target^2; IW-IQAE at alpha = 1e-6: the smallest swept cell, out of 9 precision targets x 20,000 runs, whose measured RMSE reaches the target):

| target RMSE | IS brief paths | IW-IQAE brief calls | IS tilt paths | IW-IQAE tilt calls | IS peril paths | IW-IQAE peril calls |
|---|---|---|---|---|---|---|
| 1.0% | 12,075,367 | 198,639 | 1,575,227 | 36,309 | 196,863 | 12,791 |
| 0.5% | 48,301,466 | 292,004 | 6,300,907 | 79,020 | 787,454 | 30,264 |
| 0.2% | 301,884,165 | 547,345 | 39,380,670 | 246,066 | 4,921,586 | 84,599 |

On the swept range the IW-IQAE RMSE falls like calls^-1.0 (independent fit: slope -1.03 for brief and tilt), the classical RMSE like n^-0.5. The full sweep (alpha = 0.05 too) is in `tilt_benchmark.md` section 6.

### 5.6 Classical wall-clock per estimate

Median over 100 estimates at n = M, single process: adb-base: brief 3.1 ms, tilt 3.4 ms, peril tilt 4.1 ms; adb-independent: brief 12.9 ms, tilt 14.4 ms, peril tilt 17.0 ms; adb-common-shock: brief 3.4 ms, tilt 3.6 ms, peril tilt 4.2 ms; adb-rain-stress: brief 3.4 ms, tilt 3.8 ms, peril tilt 4.3 ms; adb-rain-cover: brief 2.9 ms, tilt 3.5 ms, peril tilt 3.8 ms. Building a tilt takes 0.28 ms. Three separate passes gave the same adb-base tilt median to within 3% (3.33, 3.36, 3.43 ms; another local session was active, so treat as indicative). No emulated-IQAE run time is reported: it is not hardware performance.

### 5.7 Other targets (adb-base; the tilts were designed for the both-exhausted event only)

| target | M | published best classical | IS brief (exact RMSE at M) | IS tilt | IS peril tilt |
|---|---|---|---|---|---|
| expected_loss_usd_m | 1,549 | 0.0047 (Stratified IS) | 0.0268 | 0.0531 | 0.0898 |
| joint_attachment_prob | 5,827 | 0.0283 (Stratified IS) | 0.0427 | 0.0950 | 0.0714 |
| loss_exceed_T_prob | 5,544 | 0.0451 (Stratified IS) | 0.0450 | 0.0405 | 0.0732 |
| stop_loss_usd_m | 6,553 | 0.0387 (Stratified IS) | 0.0465 | 0.0232 | 0.0454 |

The single tilt helps the stop-loss (0.0232 vs 0.0465 for the brief's proposal; the stratified IS in the published table is 0.039) and slightly P(L > 80m) (0.0405 vs 0.0450), but both tilts are **worse** than the brief's proposal on expected loss and joint attachment, and the peril tilt is worse than the single tilt on P(L > 80m) and the stop-loss. They are rare-tail tools, not general-purpose proposals.

### 5.8 Is the exact-amplitude stopping threshold flattering IW-IQAE? (adb-base)

| proposal | alpha | calls | RMSE (answer-free rule) | median | n>50% | RMSE / median (fixed-eps rule, section 5.2) |
|---|---|---|---|---|---|---|
| brief | 0.05 | 0.97x M | 0.0254 | 0.0112 | 5 | 0.0433 / 0.0104 |
| brief | 1e-06 | 1.01x M | 0.0254 | 0.0130 | 0 | 0.0238 / 0.0128 |
| tilt | 0.05 | 1.02x M | 0.0131 | 0.0024 | 3 | 0.0122 / 0.0023 |
| tilt | 1e-06 | 1.00x M | 0.0046 | 0.0026 | 0 | 0.0049 / 0.0027 |
| peril | 0.05 | 0.99x M | 0.0077 | 0.0009 | 0 | 0.0081 / 0.0009 |
| peril | 1e-06 | 1.00x M | 0.0017 | 0.0010 | 0 | 0.0017 / 0.0010 |

Stopping on max(rel x interval lower bound, floor) (`iqae_adaptive`) never uses the exact amplitude for the threshold. At alpha = 1e-6 the results agree with the fixed-eps rule to within 7% (peril tilt: 0.0017 vs 0.0017); at alpha = 0.05 the RMSE differences are outlier noise (median errors agree to within 8%).

### 5.9 Oracle diagnostics and a time-boxed CE side-check

* **theta is nearly optimal inside each family** (oracle diagnostic, exact variances): the single-theta rule is within 0.5% of the best theta, with relvar within 0.02% of the family minimum; the peril rule is within 2e-04 (relative) of the best pair. But the single-theta variance is **very sensitive** to theta: at 0.75x / 1.25x the rule's theta the relvar is 1.7x / 1.8x higher in adb-base, and at 2x it is 9x *worse than plain Monte Carlo*. A noisy, pilot-tuned theta can lose most of the benefit.
* **Practical cross-entropy refinement (time-boxed side-check; scratch scripts, not committed).** Pilot-and-refine estimators seeded from the single tilt, every pilot path counted in M = 58,439 on adb-base (4,000 evaluation replications): a generic 100-state one-stage CE with defensive mixing and tempered weights (10,000-path pilot) reached RMSE 0.0243; a two-parameter (earthquake / rain) exponential-family CE fitted from a 1,000-path pilot (about 22 event hits) reached 0.0190, against 0.0519 for the plain tilt and 0.0185 for the oracle CE ceiling. Its caveats: hyper-parameters were scored with exact enumeration and the two-parameter family was chosen after seeing the oracle q*; the multi-level variant is fragile (elite fraction 0.1-0.2 does not beat the tilt). It independently shows that the single tilt is mis-specified for the rain triggers, which is what the analytic peril-split tilt fixes without a pilot.

## 6. Verification

* `python -m pytest tests/test_tilt.py -q`: 124 tests, about 4 s, no `QJLB_ROOT` needed: q is a valid proposal, theta satisfies its rule, E_q[f w] equals the exact targets to 1e-12 by enumeration for every target and scenario, closed-form W equals the enumerated W, `encode()` has |bias_rel| < 1e-9 for all three proposals, a fixed-seed statistical test (mean of 200 tilt-IS estimates within 4 exact standard errors), and a cross-check of `exact_targets` against the official exact solver's references recorded in `results/official/validation/*.csv` (25 values, max relative difference 8.9e-14). Mutation-checked on a throwaway copy: 16 deliberately broken variants (inverted likelihood ratio, wrong rule, unnormalised q, wrong W, swapped perils, ...) are all caught.
* **Independent re-derivation** (a separate agent, from the definitions only, own enumeration code, no access to `tilt.py`): a, theta, relvar for the brief, loss^2, tilt and CE proposals, W, closed forms, gains, snapped W / gain / register bits and the secondary targets agree with `tilt.py` / the benchmark to 3e-15 relative (theta optimum to 7e-9). An independent plain Monte Carlo of 2.4e7 paths per cell found no bias (|z| < 1) and sample variances within 6% of the exact relvar.
* **Independent IQAE sweep** (separate agent, own tilt, seeds 777, 36 cells x 20,000 runs on adb-base for the brief and the single tilt): mean calls agree with this benchmark's sweep to 0.5-2% in every cell, medians and p95 to within 4%; RMSE differs only where it is outlier-dominated. A complete from-scratch re-run reproduced its own statistics exactly.
* **Reproducibility.** All streams are seeded, so re-running `analysis/benchmark_tilt.py` reproduces every number exactly (two earlier full runs agreed to the last digit on 3,932 and 3,175 compared values).

## 7. Limitations

1. **Ideal emulation and query counts only.** No noise, no hardware, no run-time claim. A classical query (one sampled path, about 50 ns) and a quantum query (one application of A) are different objects: the weighted oracle for the brief's proposal is 52 qubits and 24,545 CX (`docs/V2_NOTES.md`); the oracles for the tilted proposals are **not built or costed**: they need a 7-8 bit log-weight register instead of 6 and a larger weight lookup.
2. **Which proposal each side uses decides the answer.** The ratio is about 10-20x only when both sides use the same strong proposal; with the brief's proposal on the quantum side and the peril tilt on the classical side it is 0.7-1.2x. The proposal for the quantum side was not optimised for the weighted encoding (the oracle CE proposal minimises classical variance but has a poor gain, 2.0-7.2, because the gain depends on the worst-case weight).
3. **Budget M is the v2 budget**, not a natural budget for every configuration, and the advantage grows with M (calls ~ 1/error versus n ~ 1/error^2). Quote ratios together with M, or use the queries-to-accuracy table (section 5.5).
4. **IQAE details.** 100 shots per round and `min_ratio` 2 as in the repo, not tuned for either proposal; mean calls move in steps of 2-3x, so mean calls = M is matched by dithering between steps (wide calls distributions). The stopping threshold of the main rows uses the exact encoded amplitude (section 5.8 shows the answer-free rule gives the same picture on adb-base). The 5e-4 gross-error rate at alpha = 0.05 holds for this rare-tail setting only; `docs/OFFICIAL_BENCHMARK.md` reports other rates for its own targets.
5. **Classical baselines evaluated:** Monte Carlo, Sobol, stratified, importance sampling (brief), loss^2 importance sampling and stratified IS (v2, as published), plus the two tilts here. Not evaluated: splitting, multilevel Monte Carlo, adaptive CE beyond the side-check, and the exact classical solver, which takes about a millisecond at n = 2 (and is exact and polynomial for the single-factor n-country model, `docs/SCALING.md`). "Best classical" below always means best of the sampling baselines evaluated. The scaling table (123x to 36,787x) compares IQAE with *plain* Monte Carlo and is untouched by this work.
6. **Scope.** One target, two countries, three years, five scenarios; the exact variances and closed forms use all 10^6 paths. W's closed form needs the event structure (here S >= L_max with equality attained).
7. **The published numbers come from the repo as committed** (`results/v2_results.json`); "best classical" there is the minimum of four 40-replication estimates, which is biased low; the exact value for the brief's proposal is 0.144 at the adb-base budget against 0.117 published, and 0.096 against 0.072 for adb-rain-stress.
8. The brief's own Table 5 is not in the repository (README and `jointloss/scaling.py` call the validation table "Table 5", the proposal calls it "Table 7"); the exact model was checked against the official solver's values instead.

## 8. Recommended claim wording

Every sentence below is quoted verbatim from the file (line numbers as of commit 66599da, unchanged since). **None of these files was edited.** The replacements use only numbers measured here, and state: ideal (noiseless) emulation; the rare-tail target only; an equal budget of oracle *queries*; "best of the classical baselines evaluated"; the IQAE confidence level; and the effect of the tilt on both sides. Two tiers: *minimal correction* (true today) and, where a sentence would otherwise keep the old story, the stronger version that holds once the tilted weighted oracle exists.

### 8.1 `README.md`

Current (lines 28-30):

```markdown
* **Importance-weighted IQAE** (grid-snapped proposal, exactly unbiased): on the rare joint tail
  ("both bonds exhausted", about 3 in 100,000), relative error is **1.3-1.8% versus 7.2-14.9% for the
  best classical method at equal budget, in all five scenarios** (4-9× more accurate).
```
Proposed replacement:

```markdown
* **Importance-weighted IQAE** (grid-snapped proposal, exactly unbiased): on the rare joint tail ("both bonds exhausted", 3.9 × 10⁻⁶ to 6.9 × 10⁻⁵ across the five scenarios), at an equal budget of 56k-223k oracle queries, ideal (noiseless) emulation of importance-weighted IQAE with the brief's proposal reaches 1.4%-2.6% relative RMSE at IQAE confidence 1 - 1e-6 (2.2%-4.3% at the textbook confidence 0.05, where rare gross-error runs dominate the RMSE; the median error is 0.7%-1.1%). Classical importance sampling with the brief's proposal reaches 9.6%-14.8%, but classical importance sampling with an analytic peril-split exponential tilt, the best classical method we evaluated, reaches 1.2%-1.8%, so IW-IQAE with the brief's proposal has no per-query accuracy advantage over it (0.7-1.2x). When the same tilted proposal is loaded into the weighted oracle (emulated; that circuit is not built yet) IW-IQAE reaches 0.06%-0.18%, 10-20x below the equally tilted classical sampler. Per-query comparisons only: one weighted-oracle query is a 24,545-CX circuit for the brief's proposal; no hardware or run-time claim is made.
```
Shorter variant for tight spaces (abstract, slide title):

```text
At an equal budget of oracle queries, and in ideal noiseless emulation, importance-weighted IQAE is about 10-20x more accurate than classical importance sampling that uses the same exponentially tilted proposal (IQAE confidence 1 - 1e-6, rare joint tail). It is not more accurate than classical importance sampling with the better proposal when it keeps the brief's proposal (0.7-1.2x).
```
Current (line 31), only the qualifiers are missing (the tilts do not help expected loss, so the ranking itself is unaffected):

```markdown
* **Where classical still wins:** on expected loss, stratified importance sampling (a stronger
  classical baseline we added) is about 4× more accurate than QAE. We report this.
```
Proposed:

```markdown
* **Where classical still wins:** on expected loss, stratified importance sampling (a stronger classical baseline we added) is about 4× more accurate than ideal-emulated IW-IQAE at the same query budget (adb-base, IQAE confidence 0.05). We report this.
```
### 8.2 `docs/V2_NOTES.md`

Current (lines 42-43):

```markdown
**Equal-budget comparison, all five scenarios.** IW-IQAE (brief's proposal) is run to a 10%
target, and every classical method gets the same mean budget. Relative RMSE:
```
Proposed:

```markdown
**Equal-budget comparison, all five scenarios.** IW-IQAE (brief's proposal) is run to a 10% amplitude target at IQAE confidence 0.05, and every classical method gets the same mean number of oracle queries (paths for classical). The classical set is Monte Carlo, Sobol, importance sampling (brief's proposal) and stratified importance sampling; the loss² importance sampler and the exponential tilts of `docs/CLASSICAL_EXTENSION.md` are not in this table. Quantum numbers are ideal (noiseless) emulation. Relative RMSE (published: 200 quantum / 40 classical runs):
```
Current table (lines 45-55) keeps its numbers (they are the published ones) but needs these notes and extra columns. Proposed addition below the table, with the long-run values from `results/classical_extension/tilt_benchmark.json`:

```markdown
| Scenario | Budget | IW-IQAE brief, α=0.05, 200 runs (published) | same, 20,000 runs | IW-IQAE brief, α=1e-6 | IS brief proposal | IS tilt | IS peril tilt | IW-IQAE peril tilt, α=1e-6 |
|---|---|---|---|---|---|---|---|---|
| adb-base | 58k | 0.0180 | 0.0433 | 0.0238 | 0.143 | 0.0516 | 0.0181 | 0.0017 |
| adb-independent | 222k | 0.0170 | 0.0217 | 0.0144 | 0.148 | 0.0586 | 0.0117 | 0.0006 |
| adb-common-shock | 64k | 0.0127 | 0.0365 | 0.0145 | 0.122 | 0.0501 | 0.0165 | 0.0013 |
| adb-rain-stress | 64k | 0.0148 | 0.0299 | 0.0144 | 0.0959 | 0.0351 | 0.0178 | 0.0017 |
| adb-rain-cover | 56k | 0.0182 | 0.0417 | 0.0258 | 0.136 | 0.0311 | 0.0180 | 0.0018 |
```
Current (lines 60-62):

```markdown
* On the **rare joint tail**, ideal IW-IQAE is 4–9× more accurate than the best classical
  method at the same budget, in all five scenarios. This is where the brief locates the
  bottleneck.
```
Proposed:

```markdown
* On the **rare joint tail**, ideal IW-IQAE with the brief's proposal is 5-10× (IQAE confidence 1 - 1e-6) or 3-7× (confidence 0.05, 20,000 runs) more accurate than importance sampling with the same proposal at an equal query budget (the published 4–9× used confidence 0.05 over 200 runs, whose long-run RMSE is 1.3–2.9× larger because of rare gross-error runs). It is **not** more accurate than importance sampling with a better proposal: an analytic exponential tilt gives 1.2%-1.8% against 1.4%-2.6% (0.7-1.2x). With the tilt on both sides the quantum advantage is 10-20x at these budgets (emulation; the tilted weighted oracle is not built). Queries, not gates or time.
```
Current (lines 65-67):

```markdown
* The two extra classical baselines (IS with a loss² tilt, and stratified IS with pilot-based
  Neyman allocation) are stronger than the brief's four on several targets. They are included
  so the quantum method is compared against the best classical methods, not only the easiest.
```
Proposed:

```markdown
* The two extra classical baselines (IS with a loss² tilt, and stratified IS with pilot-based Neyman allocation) are stronger than the brief's four on several targets. In the equal-budget table the classical set is the brief's Monte Carlo, Sobol and importance sampling plus stratified IS; "best classical" means the best of those, not of all classical methods. Stronger practical samplers exist for the rare tail (`docs/CLASSICAL_EXTENSION.md`): an analytic exponential tilt per peril cuts the relative RMSE at these budgets by 5–12×.
```
Optional (line 33, gains): add "for the grid-snapped brief proposal; ideal tilted proposals reach 11–22× (single tilt) and 23–82× (peril tilt), 9–20× and 21–73× on the delta = 0.25 grid, with 7–8 register bits".

### 8.3 `submission/proposal/proposal.html`

Abstract, current (line 75):

```html
At equal query budget, ideal importance-weighted IQAE estimates the rare joint tail with 1.3–1.8% relative RMSE in all five benchmark scenarios, against 7–15% for the best classical baseline. That is 4–9× more accurate per query.
```
Proposed:

```html
At an equal budget of 56k-223k oracle queries, ideal (noiseless) emulation of importance-weighted IQAE with the brief's proposal estimates the rare joint tail with 1.4%-2.6% relative RMSE in all five benchmark scenarios (IQAE confidence 1 − 10<sup>−6</sup>), against 9.6%-14.8% for importance sampling with the same proposal. Importance sampling with an analytic peril-split exponential tilt reaches 1.2%-1.8%, the best classical method we evaluated, so the per-query advantage holds only when both methods use the same strong proposal (about 10-20x in emulation; the tilted weighted oracle is not yet built).
```
Fair baselines, current (line 108):

```html
<li><b>Exact reference and fair baselines.</b> The brief's four sampling baselines (Monte Carlo, scrambled Sobol, stratified, importance sampling), plus two <i>stronger</i> classical baselines we added so the quantum method is not compared only against the easiest: importance sampling with a loss<sup>2</sup> tilt, and stratified importance sampling with pilot-based Neyman allocation.</li>
```
Proposed: append "The equal-budget tables use the first four of these only; an exponential tilt of the sampling law (one parameter per peril, set analytically) is a stronger classical baseline on the rare tail and is reported in the classical extension note (`docs/CLASSICAL_EXTENSION.md`)."

Table 3 caption, current (line 163):

```html
<div class="caption"><b>Table 3.</b> Equal-budget comparison on the rare joint tail (both bonds exhausted), all five scenarios. IW-IQAE uses the brief's proposal, run to a 10% target; each classical method gets the same mean budget. Relative RMSE; best per row in green.</div>
```
Proposed:

```html
<b>Table 3.</b> Equal-budget comparison on the rare joint tail (both bonds exhausted), all five scenarios. IW-IQAE uses the brief's proposal in ideal (noiseless) emulation, run to a 10% target at IQAE confidence 0.05 (200 runs); each classical method uses the brief's proposal and gets the same mean number of oracle queries. Relative RMSE; best per row in green. With 20,000 runs the IW-IQAE RMSE is 2.2%-4.3% (rare gross-error runs; median error 0.7%-1.1%); at confidence 10<sup>−6</sup> it is 1.4%-2.6%. Importance sampling with an analytic exponential tilt reaches 1.2%-1.8% at the same budgets (new Table 3b: the table proposed for `docs/V2_NOTES.md` above, one row per scenario).
```
Rare-tail bullets, current (lines 191-192):

```html
<li><b>Rare joint tail:</b> ideal IW-IQAE is 4–9× more accurate per query than the best classical method in all five scenarios, including <span class="mono">adb-independent</span> where the target is 3.9&nbsp;×&nbsp;10<sup>−6</sup>. This is where the brief locates the bottleneck.</li>
<li><b>Tail expectations and exceedance:</b> 2–3× more accurate than the best classical method at equal budget.</li>
```
Proposed (line 192: the numbers are from the secondary-target rows of `tilt_benchmark.md` section 9, adb-base, alpha = 1e-6, 2,000 classical replications and 20,000 IQAE runs):

```html
<li><b>Rare joint tail:</b> in ideal emulation at an equal query budget, IW-IQAE with the brief's proposal is 5–10× more accurate than importance sampling with the same proposal in all five scenarios (confidence 10<sup>−6</sup>), including <span class="mono">adb-independent</span> where the target is 3.9&nbsp;×&nbsp;10<sup>−6</sup>, but it is not more accurate than importance sampling with an analytic exponential tilt (0.7-1.2x). With the tilt on both sides the advantage is 10-20x. This is where the brief locates the bottleneck.</li>
<li><b>Tail expectations and exceedance:</b> at confidence 10<sup>−6</sup>, ideal emulation, equal queries (adb-base): Pr(<i>L</i>&nbsp;&gt;&nbsp;US$80m) is 2.7× more accurate than the best classical sampler evaluated (1.5% vs 4.1%); the stop-loss is 1.1× with the brief's proposal (2.1% vs 2.3%, the best classical being importance sampling with the exponential tilt) and 3.0× with the same tilt on both sides (0.77%).</li>
```
Risk table, current (lines 340 and 343):

```html
<tr><td>QROM build does not reach the projected T-count</td><td>Fallback to plain IQAE, which already beats every classical baseline on the rare tail per query; report both.</td></tr>
<tr><td>Stronger classical methods close the gap</td><td>Keep them in the benchmark (we added two); report crossover honestly; the library ships the classical engine regardless.</td></tr>
```
Proposed (the line-340 statement does not hold against an exponential tilt: plain IQAE reaches 2.0% at 2.0 × 10<sup>5</sup> calls, importance sampling reaches 7.7% with the brief's proposal, 2.8% with the single tilt and 0.98% with the peril tilt at 2.0 × 10<sup>5</sup> paths):

```html
<tr><td>QROM build does not reach the projected T-count</td><td>Fallback to plain IQAE, which beats plain Monte Carlo and importance sampling with the brief's proposal or a single-parameter exponential tilt on the rare tail per query, but not importance sampling with a per-peril exponential tilt at equal queries; report both.</td></tr>
<tr><td>Stronger classical methods close the gap</td><td>They already do: importance sampling with a per-peril exponential tilt matches IW-IQAE with the brief's proposal at the same query budget. Keep them in the benchmark, quote the same-proposal comparison, and report the crossover honestly; the library ships the classical engine regardless.</td></tr>
```
Scaling sentence, current (line 219; the "37,000×" is against *plain* Monte Carlo):

```html
Monte Carlo then needs 3.1×10<sup>11</sup> samples for 10% error, against 8.5×10<sup>6</sup> IQAE oracle calls: about 37,000× fewer, and the gap widens as the tail gets rarer.
```
Proposed: replace "Monte Carlo then needs" by "Plain Monte Carlo then needs" and append "Stronger classical samplers (importance sampling with exponential tilts) are not evaluated at <i>n</i> &gt; 2 in this table. At <i>n</i> = 2 importance sampling with an analytic per-peril exponential tilt reaches 10% relative error with about 1,969 paths, against 3,161,151 for plain Monte Carlo (1,606× fewer) and the 2.6 × 10<sup>4</sup> plain-IQAE calls of this table (budget for 10% error, same definition as the Monte Carlo column)."

### 8.4 Other places that carry the same wording (not edited, not quoted in full)

* `submission/deck/build_deck.js`: slide 6 title (line 164, "4–9× more accurate at equal budget"), table rows and chart data (167-172, 184-185), caption (175), speaker notes (121, 194-196), and the baseline slide (105-121); the `.pptx` and `.pdf` are derived and must be rebuilt (the script hard-codes Linux paths).
* `submission/proposal/Technical_Proposal.pdf` (re-render with `submission/proposal/render.py` after any `proposal.html` edit); `proposal.html` lines 180 ("Importance, 6.5× worse"), 203-219 and `docs/SCALING.md` 55-76 (MC/IQAE ratios against plain Monte Carlo), 220 / `docs/SCALING.md:92` ("2.6–4×", gain over plain QAE).
* `analysis/tail_baselines_redteam.py` docstring restates the claim; `docs/OFFICIAL_BENCHMARK.md:57` says "about 1 run in 20" while its own table (line 65) and `proposal.html:230` say about 1%.

## 9. Reproduce

```bash
python -m pytest tests/test_tilt.py -q                      # 124 tests, ~4 s, no QJLB_ROOT needed
python analysis/benchmark_tilt.py --workers 8                # ~8 min on 8 cores -> results/classical_extension/tilt_benchmark.{json,md}
python analysis/benchmark_tilt.py --quick --out-dir /tmp/q   # 20 s smoke test
python analysis/benchmark_tilt.py --timing-only              # re-measure classical wall-clock on an idle machine
```

## 10. AI use

This extension (module, tests, benchmark, results and this note) was produced with Claude Code (Sonnet 5.5, Stage 1) under the repository owner's instructions. Four read-only subagent checks (independent exact re-derivation, independent IQAE sweep, claim-sentence survey, time-boxed CE side-check) were used for cross-validation; their scratch scripts are not part of the repository. The authors are responsible for reviewing the code, the results and the claim wording before any of it enters the submission.
