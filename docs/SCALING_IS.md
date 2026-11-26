# Classical comparators for the scaling study (Stage 2)

Code: `jointloss/scaling_is.py` (estimators, exact-variance checks), `analysis/benchmark_scaling_is.py`
(91 s with 8 processes on an idle machine) → `results/classical_extension/scaling_is.json`, `scaling_is.md`,
`scaling_is_budget.png`. Reproduction of the existing study: `analysis/reproduce_scaling.py` →
`results/classical_extension/reproduction.json`. Tests: `tests/test_scaling_is.py` (48 tests, about 2 s, no
official package needed). Nothing in `docs/SCALING.md`, `jointloss/scaling.py`, `run_scaling.py` or
`results/scaling.json` was changed. Benchmark numbers come from `results/classical_extension/scaling_is.json` (run at
commit `f4a6d73`; its estimates are identical to the earlier run of `3f28c3d`). Section 1 numbers come from
`reproduction.json`. The v2 numbers and the committed IQAE numbers are cited from `results/v2_results.json` and
`results/scaling.json`. Figures that earlier came from review-agent checks are now computed by committed scripts (section 8,
Provenance).

## Summary

* **In this single-factor model the exact conditional DP answers every target in about 3 ms or less (0.28 ms at n = 2, 2.5 ms at n = 20; n = 2 to
  20).** Sampling of any kind, classical or quantum, is not needed here. Everything below compares estimators on
  a problem whose answer is already known exactly, to see how they scale.
* **Plain Monte Carlo is a weak baseline for a rare tail. The 37,000× MC/IQAE ratio in `docs/SCALING.md` is a
  query advantage over plain Monte Carlo only: it measures that weakness, not an advantage over the best
  classical method.** For P(all n bonds exhausted) at 10% relative RMSE:

  | n | a | plain MC | IQAE α = 0.05 | IQAE α = 10⁻⁶ | IS on primitives (b) | exact DP |
  |---|---|---|---|---|---|---|
  | 2 | 3.2e-5 | 3.2e6 | 3.8e4 | 3.6e4 | 43 | 0.3 ms |
  | 10 | 1.2e-8 | 8.6e9 | 1.7e6 | 1.9e6 | 604 | 1.2 ms |
  | 20 | 3.2e-10 | 3.1e11 | 8.9e6 | 1.1e7 | 2,578 | 2.5 ms |

  The figures are queries: samples for the classical method, applications of the oracle A for IQAE (ideal
  noiseless emulation, oracle-assisted calibration, calls interpolated at 10% RMSE). The classical figure is an
  exact-variance budget.
* **Every importance sampler needs fewer queries than IQAE at every n, on this target and on P(at least 2
  exhausted), at 10% relative RMSE.** On P(L > 40n), latent-factor IS beats IQAE at every n; the black-box
  sampler does so only for n ≥ 8. The IQAE figures for these two targets assume oracles that have not been
  built.
* **Fair pairing.** The quantum oracle is structure-aware: it loads the latent law and each country's
  conditional law. With that same information the classical side simply computes the answer (the DP). For this
  target even the two-step importance sampler (c) reduces to the DP, because its design's normaliser *is* the
  answer. A parametric latent tilt (c′) does not change this: its tilt is fitted to the DP's zero-variance law, so
  its figures are not a sampling result either (‡). IQAE needs 3.6 × 10⁴–1.1 × 10⁷ calls.
* **With a cruder design than the oracle's (no exact conditional laws), IS still needs 840–4,100× fewer queries
  than IQAE** on the headline target (range over both α). The sampler in question, (b), works on the model's primitive variables and uses no
  conditional laws, but it is not structure-agnostic: it knows which variables are shared and how the cap works.
  The ratio is still 610–3,700× under the team's own calibration rule, which is favourable to IQAE.
* **At n = 2 on adb-base, the primitive-variable sampler (b) reaches 0.26% relative RMSE at the v2 equal budget of
  58,439 queries.** The target is P(both bonds exhausted), the proposal's headline. This is a scaling-study
  measurement. It is not set against the v2 IW-IQAE figure (1.80%, `results/v2_results.json`): the two sides differ in
  model access (sampler (b) simulates the model's primitive variables, the v2 IW-IQAE oracle loads an annual-level
  proposal), and the v2 figure is a 200-run, α = 0.05 value that `docs/CLASSICAL_EXTENSION.md` (sections 5.2–5.4)
  shows to be optimistic. The like-for-like comparison, with the same model access on both sides, is in that note
  (section 5.3), and the reconciled wording for the submission is `docs/CLAIMS_REVIEW.md`. The other four scenarios
  are outside this study.
* **What the results do not say.**
  * Nothing about other dependence models. In the multi-factor regime the team argues for, the relevant classical
    baseline is importance sampling, not plain Monte Carlo, and a quantum advantage there still has to be shown
    against it.
  * Nothing beyond 10% relative RMSE. IQAE's cost grows like 1/ε and IS's like 1/ε², so ideal IQAE overtakes at
    high enough precision: below 0.0024–0.012% on "all exhausted", 0.012–0.26% on "at least 2", and 0.25–3.4% on
    the loss target.

## 1. Reproduction (task 1)

`analysis/reproduce_scaling.py` (about 1 minute) writes `results/classical_extension/reproduction.json`.

| Check | Result |
|---|---|
| `scaling.validate_n2()`: DP vs the brief's exact enumeration, 5 scenarios × 5 targets | max relative difference 5.2e-14 |
| `analysis/verify_scaling_ctmc.py`: independent full-term CTMC on 5ⁿ states | 1.3e-13, 8.9e-13, 1.8e-12 at n = 3, 4, 5 |
| `run_scaling.py` re-run in a throwaway copy extracted from git HEAD (never in this tree) | `targets` bit-identical; `budget_10pct` identical to 6e-16; IQAE sweep points to 1.3e-15 |
| Statevector check of the term oracle (from that re-run) | 3.8e-14 (n = 2), 2.2e-13 (n = 3) |
| Replica of `scaling.qae_calls` with α exposed, replayed at α = 0.05, seed 2026 | committed IQAE calls reproduced to 5e-16 |
| Same rule at α = 10⁻⁶ (the official entry's level), seed 2026 | 1.03–1.36× the α = 0.05 calls (all n and targets in `budget_10pct`) |

**Independent-validation note.** `scaling.setup` computes P(K ≥ 4) as `1 − Σ pK[:4]`, which carries a relative
cancellation error of 3.3e-7 at n = 2 and 20, and 1.7e-7 to 3.3e-7 over the n of the study (K ≥ 4 has probability
2.6e-10; the tail is checked in 60-digit decimal arithmetic). The effect on P(all 20 exhausted) is 4e-9 relative
(4.05e-9, `exact_first_moment_rel_err` in `scaling_is.json`), which is immaterial. `scaling_is.latent_logp` sums the
Poisson tail directly (`analysis/scaling_exact_facts.py`, `results/classical_extension/scaling_exact_facts.json`).

## 2. Methods

### 2.1 Model, targets and query accounting

The model is the one in `jointloss/scaling.py`: adb-base, a 3-year term, countries cloned alternately from KGZ
and TJK.

* **Quakes.** Shared quake events K ~ Poisson(3c); each gives every country an independent step from its law wᵢ
  on {1, 2, 3, 4}. Own events Nᵢ ~ Poisson(3(Λᵢ − c)), with steps from wᵢ. The capped quake total is
  aᵢ = min(sum of all steps, 4).
* **Rain.** Shared rain S ~ Bernoulli(p_S), own rain Rᵢ ~ Bernoulli(p_own); the trigger is rᵢ = S or Rᵢ.
* **Loss and exhaustion.** Lᵢ = 17.5 aᵢ + 10 rᵢ (USD m). Country i is exhausted (Eᵢ) iff aᵢ = 4 and rᵢ = 1.

The targets are P(all n exhausted), P(at least 2 exhausted) and P(Σ Lᵢ > 40n). Given the latent
ℓ = (min(K, 4), S), which has 10 states, the countries are independent.

**Query accounting.**
* One classical query is one sampled 3-year portfolio term outcome.
* Conditional MC (§) is the exception: its query is one sampled latent state plus an exact conditional
  probability.
* One quantum query is one application of the oracle A, as in `scaling.qae_calls` and `jointloss/iqae.py`: a
  shot at Grover power k costs 2k + 1.

### 2.2 (a) Plain Monte Carlo — practical, black-box

Each sample is Bernoulli(a), so the variance is a(1 − a) and 10% relative RMSE needs (1 − a)/(0.01 a) samples,
as in `scaling.mc_samples`. The primitive simulator `scaling_is.mc_sample` reproduces the exact targets under
plain MC (tests), which validates the simulator that (b) tilts.

### 2.3 (b) Mechanism-mixture IS on the primitive variables — practical, black-box at the primitive level

**What it uses.** "Black-box" here means *on the primitive variables*, following the task's definition. It does
not mean structure-agnostic. The sampler uses:
* the primitive parameters: shared-event rate, own-event rates, step laws, rain probabilities;
* which primitive variables are shared (K, S);
* the cap rule and the event definition;
* the simulator's running state, i.e. each country's capped total so far.

Its design combines crude per-country scores as if the countries were independent given (K, S), which is how
the simulator is specified. It simulates every primitive draw. It never evaluates the exact conditional term laws
P(aᵢ | K) of `scaling.setup` or any exact portfolio probability; its scores ĥ(ℓ) are crude approximations of the
conditional portfolio probabilities. A reviewer's call trace confirmed that it never calls
`setup`, `targets`, `capped_compound_poisson`, `capped_add`, `latent_conditionals` or `conditional_targets`. It
uses no pilot sample.

On a three-level information scale it sits in the middle:

| Level | Information | Methods |
|---|---|---|
| 1 | the simulator only | MC |
| 2 | primitive level, mechanism-aware | (b) |
| 3 | conditional-law-aware | GL, GLP, CMC, DP and the quantum oracle |

**Dominant mechanisms, from the model.** A mechanism is a latent pair (k, s): k ∈ {0, 1, 2, 3, ≥4} shared events
and shared rain s. The crude per-country probabilities come from primitives only:
* quake cap with k = 0: P(Nᵢ ≥ 1) wᵢ(4), i.e. one own event of the largest size;
* quake cap with k = 1, 2, 3: P(sum of k steps from wᵢ ≥ 4), from shared steps only (own events ignored);
* quake cap with k ≥ 4: 1, since every step is at least 1;
* rain trigger: 1 if s = 1, otherwise p_own.

The mechanism score ĥ(ℓ) is their product for "all exhausted" and a Poisson-binomial tail for "at least 2". For
the loss target it is a normal approximation of Σ Lᵢ, whose crude per-country quake law adds at most one own
event to the k shared steps. That law is a one-event truncation of P(aᵢ | K), within 0.0033 of it in total variation
(both country types, every k and n of the study; `analysis/scaling_exact_facts.py`,
`results/classical_extension/scaling_exact_facts.json`).
Dropping the own event for k ≥ 1 (shared steps only, as for the count targets, keeping one own event at k = 0) would
change the sampler's exact relative variance by at most 3.1% (a reduction, at n = 3; all n = 2–20 were computed:
`analysis/scaling_truncation_check.py`, `results/classical_extension/scaling_truncation_check.json`). The mixture weight is
π(ℓ) = 0.95 p(ℓ) ĥ(ℓ)/Σ p ĥ + 0.005. For the loss target, whose inner draws are nominal, it is
π(ℓ) = 0.1 p(ℓ) + 0.9 p(ℓ)√ĥ(ℓ)/Σ p√ĥ.

The design follows the dominant mechanism as it drifts with n. For P(all n exhausted) the probability is carried
by:
* K ∈ {0, 1} at n = 2;
* K = 1 at n = 3–6;
* K = 2 at n = 8–15;
* K ∈ {2, 3} at n = 20,

almost always with shared rain. `scaling_is.md` lists π beside the exact shares, which were computed afterwards
as a diagnostic. They agree to within about ±0.16 at every n.

**Completion proposal.** For targets that need m countries exhausted (m = n for "all", m = 2 for "at least 2"),
choose a uniformly random m-subset A. Countries in A are drawn from a completion proposal; the rest are nominal.
The completion proposal:
* zero-truncates the own-event count when k = 0: Nᵢ ~ Poisson | Nᵢ ≥ 1;
* draws every step from the nominal law except the last step that can still change the capped total. That step
  comes from wᵢ restricted to sizes ≥ 4 − (total so far). Steps after a country reaches its cap are never
  tilted, and with K ≥ 4 nothing is tilted;
* forces own rain to 1 when s = 0.

For every country, ρᵢ = cᵢ/pᵢ at its sampled draws is the product of these factors:
* 1{Nᵢ ≥ 1}/P(Nᵢ ≥ 1), when k = 0;
* 1{x ≥ need}/P_w(X ≥ need), for the last step that still matters;
* 1{Rᵢ = 1}/p_own, when s = 0.

ρᵢ = 0 exactly when country i is not exhausted. Using the balance heuristic over all m-subsets, q/p given ℓ is
e_m(ρ)/C(n, m), with e_m the elementary symmetric polynomial. The weight is therefore

  w = p(ℓ)/π(ℓ) · C(n, m)/e_m(ρ₁, …, ρₙ),   with e_n(ρ) = Πρᵢ for "all exhausted",

computed in log space. Since q > 0 wherever p·f > 0, E_q[f w] = a. For the loss target m = 0 and
w = p(ℓ)/π(ℓ).

For m ≥ 1 every sample hits the event. The variance that remains has two sources: mismatch between π and the
true mechanism shares, and the spread of P_w(X ≥ need) across earlier draws. The latter is a per-country factor
of 1.02–1.28 (exact, by enumeration) that compounds over n countries for "all exhausted": the exact relvar is
0.43 at n = 2 and 25.8 at n = 20, an effective factor (1 + relvar)^(1/n) of 1.20 and 1.18 per country
(`analysis/scaling_exact_facts.py`, `results/classical_extension/scaling_exact_facts.json`).

**The two pitfalls of the earlier session do not arise.**
* (a) No draw that cannot affect the event is tilted, so likelihood ratios never multiply over irrelevant draws.
* (b) Nothing is selected by pilot variance, because there is no pilot. δ = 0.05 and β = 0.1 were fixed before
  any result was seen and were not retuned.

### 2.4 (c) Two-step latent-factor IS (Glasserman & Li 2005) — practical, structure-aware

**Structure used.** The method uses:
* the latent variables (K, S) and their law;
* the conditional independence of countries given them;
* each country's conditional law of (aᵢ, rᵢ) given (K, S): the own-event compound Poisson law convolved with k
  shared steps (`scaling.setup`'s `a_given_K`), times the rain law;
* the targets' additive form Σφᵢ.

This is exactly the information the quantum term oracle loads through its K-multiplexed loaders.

**Step 2, conditional twist.** Given ℓ, each country's law is twisted: qᵢ(o) ∝ pᵢ(o | ℓ) exp(θ φ(o)). Here
φ = 1{exhausted} for the count targets and φ = Lᵢ for the loss target. θ(ℓ) solves Σᵢ E_θ[φᵢ | ℓ] = x when the
conditional mean is below x (x = 2, or 40n), and is 0 otherwise. The conditional weight is
exp(−θ Σφ + Σψᵢ(θ)). For "all exhausted" x = n, so θ = ∞: every country is drawn exhausted and the conditional
weight is Πᵢ pᵢ(Eᵢ | ℓ), which equals P(all | ℓ) exactly.

**Step 1, latent.** This is GL's mean-shift objective. The approximate optimal latent law is
q*(ℓ) ∝ p(ℓ) exp(F(ℓ)), where F = −θx + Σψᵢ is the log conditional Chernoff bound. The latent is drawn from
0.95 q* + 0.005 per state.

**Disclosure: where θ = ∞ the GL design is the DP.** This holds for "all exhausted" at every n, and for "at least
2" at n = 2.
* F(ℓ) = log P(target | ℓ) exactly, so q* is the zero-variance latent law. Its normalising constant
  Σ p(ℓ) e^{F(ℓ)} *is the exact answer* (verified to 4e-9 at n = 20, the Section 1 cancellation
  effect, `exact_first_moment_rel_err` in `scaling_is.json`; tested).
* Every sample returns a·q*(ℓ)/(0.95 q*(ℓ) + 0.005), so the 2.7–4 "samples" in the tables are set entirely by
  the defensive δ: relvar ≤ δ/(1 − δ). With δ = 0, every sample equals a.
* Each query is one latent draw plus an exact conditional probability (the § unit), because the countries'
  outcomes are forced.

These cells are marked ‡. They are **not a sampling result**. The fair reading is that, with the oracle's
information, the classical side computes the answer.

**(c′) Parametric latent tilt (GLP)** is the form that scales to many factors. It replaces the categorical
latent with independent Poisson(λ₁) and Bernoulli(π_S) tilts of K and S, fitted to the moments of q*. Here those
moments come from enumerating the 10 latent states, which for "all exhausted" is again the DP (‡); in a
many-factor model the tilt would come from GL's mode search instead. Its 19–200 queries for 10% on the headline
target measure only the variance of sampling the latent from a parametric tilt fitted to the DP's zero-variance
law. Like GL's, they are not a sampling result for this target (‡).

### 2.5 (d) Conditional Monte Carlo — practical, structure-aware (§)

The latent ℓ is drawn from its own law, and the estimator returns P(target | ℓ), computed exactly. A query is
therefore one latent draw plus a lookup, not a term outcome. Its design evaluates P(target | ℓ) for all 10
latent states, which is the DP itself: the answer is one dot product away. It is shown only to measure the
variance that the latent factor carries on its own.

All variance from the countries is removed, but none from the latent. The relative variance is
Σ p(ℓ) g(ℓ)²/a² − 1. For "all exhausted" that is 1.5 × 10³ at n = 2 and 1.75 × 10⁸ at n = 20. The reason is that the event
lives on latent states of probability 5.9 × 10⁻⁷ (two shared events plus shared rain) and 1.8 × 10⁻⁹ (three) at n = 20
(`analysis/scaling_exact_facts.py`, `results/classical_extension/scaling_exact_facts.json`).

### 2.6 (e) Exact DP

The DP is `scaling.targets(n)`, which computes all six targets, timed as the median of 30 runs on one core.
In the committed run (shared machine) it takes 0.27 ms at n = 2 and 2.1 ms at n = 20; on an idle machine
(`results/classical_extension/regeneration_check.json`) 0.28 ms and 2.5 ms. Per-n timings are in `scaling_is.md`.

### 2.7 IQAE at two confidence levels — quantum, ideal emulation, structure-aware oracle

IQAE is emulated with `jointloss.iqae.iqae` at α = 0.05 (the scaling study's level) and α = 10⁻⁶ (the official
entry's level). Each cell gets three budget numbers for 10% relative RMSE:

1. **(i) The team's rule** (`scaling.qae_calls`). 200 runs at each precision target r in (1.0, …, 0.08), then
   C = median over r of mean calls × realised relative RMSE, and budget = C/0.1, with a bootstrap interval. It
   is a smoothed number: it assumes RMSE ∝ 1/calls across the sweep, which IQAE's staircase of Grover powers
   does not follow exactly. It is therefore not a configuration IQAE can actually be run at.
2. **(ii) Interpolated.** Calls at realised RMSE = 10%, by log-log interpolation between the two bracketing points
   of an α-specific 16-point grid of precision targets. This uses a calibration (tuning) stream with 200 runs per
   point, and has a bootstrap interval. **This is the number in the tables and the plot.**
3. **(iii) Tuned, then confirmed.** The cheapest grid configuration with RMSE ≤ 10% on the calibration stream is
   re-run on a fresh evaluation stream of 400 runs. The report gives its mean calls, realised RMSE, bias, p95,
   worst error and interval coverage. This is the quantum counterpart of the classical confirmation runs.

Three caveats apply to all three numbers:
* **The calibration is oracle-assisted**, as in `scaling.qae_calls`. Shots come from the exact amplitude, and the
  stopping half-width is r·a. Re-calibrating with the repo's answer-free `iqae_adaptive` (stop at r × the interval's lower bound; it also
  spreads α over more rounds) changes the team rule (i) by 0.85–1.20× (median 1.00) over the 60 cells, but the interpolated
  budget (ii) by 0.74–1.94× (median 1.30; 1.10–1.94× at α = 10⁻⁶) and the tuned configuration (iii) by 0.68–2.37×
  (median 1.14). In three cells at α = 0.05 the answer-free rule is already below 10% RMSE at the cheapest grid point,
  so its (ii) there is an upper bound (`analysis/scaling_answer_free_check.py`,
  `results/classical_extension/scaling_answer_free_check.json`). The interpolated budgets in the tables are therefore
  optimistic for IQAE.
* **Both α are RMSE-calibrated.** α changes only the stopping schedule. A budget at α = 10⁻⁶ carries no
  1 − 10⁻⁶ guarantee of 10% accuracy; in ideal emulation at n = 2, "all exhausted", with the same oracle-assisted
  stopping as the calibration (half-width r·a), such a guarantee (IQAE precision target r = 0.10) costs 1.9 × 10⁵
  calls. That is about 4.9× the calls of the RMSE-calibrated point (r = 0.63 from a 28-point grid: 3.8 × 10⁴ calls,
  RMSE 9.9%). Over twelve cells (n = 2, 5, 10, 20; three targets) it costs about 5–6× the interpolated budget. At the
  RMSE-calibrated point about 30% of the runs have an error above 10%, against none of 40,000 at the guarantee point
  (`analysis/scaling_guarantee_cost.py`, `results/classical_extension/scaling_guarantee_cost.json`).
* **The oracle exists for one target only.** A is built and verified only for P(all n exhausted)
  (`scaling.build_term_oracle`). The IQAE numbers for the other two targets assume an oracle with a counter or an
  adder in its payoff, which has not been built.

**Tuning cost.** The calibration runs (16 grid points × 200 runs per cell, plus 8 × 200 for the team rule) are not
counted in budgets (i)–(iii); counting them would only raise IQAE's cost. No classical method uses pilot or
tuning samples.

### 2.8 Labels

| Method | Use | Information level | Query |
|---|---|---|---|
| MC (a) | practical | black-box: simulator only | term outcome |
| BB (b) | practical | black-box at the primitive level: mechanism-aware, no conditional laws | term outcome |
| GL (c), GLP (c′) | practical | structure-aware: latent law + per-country conditional laws | term outcome; latent draw + exact conditional where θ = ∞ (‡) |
| CMC (d) | practical | structure-aware; its design is the DP | latent draw + exact conditional (§) |
| DP (e) | exact | structure-aware | — (wall-clock) |
| IQAE | quantum, ideal emulation; oracle-assisted calibration | structure-aware oracle | application of A |

No classical estimator or design is tuned against the exact answer or uses a pilot sample. Exact values enter
the error metrics and the exact-variance computations (`latent_moments`, `exact_moments`). Two kinds of design
evaluate exact conditional probabilities by construction: CMC's always, and GL's/GLP's where θ = ∞. Both are
disclosed and marked.

## 3. Protocol

* **Scope.** n ∈ {2, 3, 4, 5, 6, 8, 10, 12, 15, 20}, three targets, adb-base, T = 40n USD m. Exact values come
  from `scaling.targets`.
* **Classical budget (primary).** Every classical cell has an exact one-sample second moment (`latent_moments`).
  The budget is relvar/0.01, the expected number of queries for 10% relative RMSE.
* **Classical validation.** 200 independent replications at fixed budgets of N = 1,000 and 10,000 queries give
  an implied budget N (RMSE/0.1)² with a 95% percentile bootstrap (2,000 resamples). It is printed only when the
  replications resolve the variance, which requires all of:
  * U < 0.2, where U is the share of the exact second moment in latent states that the whole experiment is
    expected to visit fewer than 10 times;
  * Tmax ≤ 0.2, where Tmax is the largest single replication's share of the summed squared error (about 0.1 is
    the 99.9% quantile for 200 Gaussian errors);
  * |z_bias| ≤ 3.5;
  * pooled/exact relvar within [1/1.5, 1.5], checked in both directions;
  * at most 5% of replications without a contributing sample.

  For conditional MC the percentile bootstrap fails where these checks fire. On "all exhausted" (200 replications,
  5,000 simulated experiments per cell) its 95% interval covers the exact budget in 54.5% of experiments at n = 3
  (U = 0.29) and in 0.02–11.5% at n ≥ 4 at N = 1,000, and in 72.3% (n = 3), 68.2–69.2% (n = 4–10) and 0.4–11.5% (n ≥ 12) at
  N = 10,000. Where no check fires it still misses the exact budget in 6.9% of experiments (all three targets)
  instead of the nominal 5% (`analysis/scaling_bootstrap_coverage.py`,
  `results/classical_extension/scaling_bootstrap_coverage.json`).
* **Classical confirmation.** A run of 200 replications at the exact 10% budget (minimum 2 queries) gives the
  error distribution. U is reported at that budget, and runs with U ≥ 0.2 are marked non-diagnostic.
* **IQAE.** Three numbers as in Section 2.7. Calibration and confirmation use separate streams.
* **Error metrics.** Relative RMSE, bias with standard error, median absolute relative error, 95th percentile and
  worst error.
* **Seeds.** `SeedSequence(20261125, spawn_key=(domain, fixed ids...))`. Separate domains cover classical
  evaluation, classical confirmation, IQAE team rule, IQAE calibration (tuning), IQAE confirmation (evaluation),
  bootstrap, timing and the n = 2 v2-budget runs. The keys of every classical and IQAE sampling, tuning and confirmation stream are in the JSON; the two IQAE bootstrap
  streams (domain 6, ids 11, 12, 21, 22) and the timing stream (domain 7) are defined in `analysis/benchmark_scaling_is.py`. No classical tuning stream exists, because no
  classical design is tuned on samples.

## 4. Results

![Queries needed for 10% relative RMSE on P(all n bonds exhausted)](../results/classical_extension/scaling_is_budget.png)

The tables give queries for 10% relative RMSE.
* **Classical:** the exact-variance budget. † means the replications could not resolve it, so there is no valid
  empirical check (Section 5).
* **IQAE:** (ii) interpolated [95% bootstrap]; then (iii), the calls of the tuned configuration @ its RMSE on
  fresh runs.
* **Marks:** ‡ is a design that evaluates the exact conditional probabilities for every latent state (Section
  2.4); for GL the value is set only by the defensive δ, and it is not a sampling result. § is a query of one
  latent draw plus an exact conditional probability.

`results/classical_extension/scaling_is.md` holds the team-rule numbers, the empirical checks for every cell, the
confirmation runs at n = 2, 5, 10 and 20, and per-n DP times. Every IQAE grid point and all 111 confirmation runs
are in `scaling_is.json`.

**P(all n bonds exhausted)**

| n | a | MC | IQAE α=0.05: (ii); (iii) | IQAE α=10⁻⁶: (ii); (iii) | BB (b) | GL (c) ‡ | GLP (c′) ‡ | CMC (d) § |
|---|---|---|---|---|---|---|---|---|
| 2 | 3.16e-05 | 3.2e6 | 3.8e4 [2.9e4–4.2e4]; 4.1e4 @ 0.089 | 3.6e4 [3.3e4–3.8e4]; 5.9e4 @ 0.053 | 43 | 2.7 | 19 | 1.5e5 |
| 3 | 5.25e-06 | 1.9e7 | 7.2e4 [5.5e4–7.2e4]; 7.2e4 @ 0.088 | 7.8e4 [7.3e4–8.6e4]; 8.3e4 @ 0.101 | 85 | 3.3 | 110 | 8e5 † |
| 4 | 1.46e-06 | 6.8e7 | 1.4e5 [1.3e5–1.7e5]; 1.5e5 @ 0.092 | 1.7e5 [1.6e5–1.9e5]; 1.9e5 @ 0.085 | 132 | 3.7 | 132 | 1.7e6 † |
| 5 | 5.42e-07 | 1.8e8 | 2.8e5 [2.4e5–3e5]; 4.3e5 @ 0.050 | 2.7e5 [2.4e5–2.9e5]; 4.4e5 @ 0.056 | 185 | 4.0 | 108 | 4.9e6 † |
| 6 | 1.85e-07 | 5.4e8 | 3.9e5 [3.4e5–4.2e5]; 4.2e5 @ 0.094 | 4.8e5 [4.5e5–5.1e5]; 7.3e5 @ 0.055 | 260 | 3.9 | 81 | 1.4e7 † |
| 8 | 3.62e-08 | 2.8e9 | 8.7e5 [7.5e5–1e6]; 1.2e6 @ 0.085 | 1e6 [9e5–1.1e6]; 1.6e6 @ 0.055 | 441 | 3.7 | 88 | 8.3e7 † |
| 10 | 1.16e-08 | 8.6e9 | 1.7e6 [1.5e6–1.9e6]; 2.4e6 @ 0.074 | 1.9e6 [1.7e6–2e6]; 3.1e6 @ 0.051 | 604 | 3.7 | 169 | 2.4e8 † |
| 12 | 4.83e-09 | 2.1e10 | 2.4e6 [1.8e6–2.4e6]; 2.4e6 @ 0.092 | 2.9e6 [2.7e6–3.1e6]; 3e6 @ 0.101 | 799 | 3.7 | 197 | 5.7e8 † |
| 15 | 1.71e-09 | 5.8e10 | 2.9e6 [2.6e6–3.9e6]; 2.9e6 @ 0.110 | 4.5e6 [4.2e6–4.9e6]; 4.9e6 @ 0.085 | 1,235 | 3.8 | 167 | 2.1e9 † |
| 20 | 3.22e-10 | 3.1e11 | 8.9e6 [7.8e6–9.8e6]; 1.5e7 @ 0.063 | 1.1e7 [1e7–1.1e7]; 1.1e7 @ 0.102 | 2,578 | 3.8 | 111 | 1.8e10 † |

IQAE (interpolated) needs 840–4,100× the queries of the primitive-variable sampler (b) (range over both α). The
team's smoothed rule, which favours IQAE, gives 610–3,700×. Plain MC needs 83–35,000× the IQAE calls (α = 0.05),
so the earlier MC/IQAE ratio (team rule, committed: 123–36,787×) is broadly reproduced. With the oracle's
information the classical answer is simply exact: the DP takes about 3 ms or less, and GL's design is that DP.

**P(at least 2 bonds exhausted)**

| n | a | MC | IQAE α=0.05: (ii); (iii) | IQAE α=10⁻⁶: (ii); (iii) | BB (b) | GL (c) | GLP (c′) | CMC (d) § |
|---|---|---|---|---|---|---|---|---|
| 2 | 3.16e-05 | 3.2e6 | 2.8e4 [2.4e4–3.2e4]; 3.7e4 @ 0.089 | 3.7e4 [3.4e4–4e4]; 5.7e4 @ 0.057 | 43 | 2.7 ‡ | 19 ‡ | 1.5e5 |
| 5 | 2.46e-04 | 4.1e5 | 1.3e4 [1e4–1.4e4]; 1.5e4 @ 0.111 | 1.4e4 [1.3e4–1.5e4]; 1.7e4 @ 0.076 | 63 | 146 | 162 | 6.2e4 |
| 10 | 8.27e-04 | 1.2e5 | 7,993 [5,740–8,656]; 8,736 @ 0.079 | 6,755 [6,286–7,136]; 1e4 @ 0.061 | 67 | 172 | 207 | 1.8e4 |
| 20 | 2.67e-03 | 3.7e4 | 2,602 [2,388–3,246]; 2,584 @ 0.096 | 3,868 [3,552–4,138]; 3,862 @ 0.099 | 67 | 165 | 226 | 5,297 |

Every importance sampler beats IQAE at every n:
* IQAE/BB is 39–860×;
* IQAE/GL is 16–170× for n ≥ 3 (at n = 2 the GL design is the DP, ‡);
* IQAE/GLP is 12–140× for n ≥ 3.

The black-box pair-completion design (b) beats GL's exponential twist here, because the balance heuristic over
pairs keeps the relative variance at 0.43–0.68 for every n (exact). Conditional MC needs 1.4–7× more queries
than IQAE.

**P(portfolio loss > 40n USD m)**

| n | a | MC | IQAE α=0.05: (ii); (iii) | IQAE α=10⁻⁶: (ii); (iii) | BB (b) | GL (c) | GLP (c′) | CMC (d) § |
|---|---|---|---|---|---|---|---|---|
| 2 | 0.0120 | 8,201 | 1,533 [1,327–1,852]; 2,091 @ 0.092 | 1,611 [1,512–1,720]; 1,799 @ 0.094 | 6,308 | 524 | 564 | 2,024 |
| 3 | 0.0107 | 9,282 | 2,076 [1,433–2,499]; 2,415 @ 0.099 | 1,927 [1,810–2,012]; 2,022 @ 0.097 | 1.4e4 | 215 | 250 | 2,468 |
| 5 | 0.00534 | 1.9e4 | 2,042 [1,790–2,181]; 2,091 @ 0.106 | 3,113 [2,966–3,253]; 4,148 @ 0.070 | 1.3e4 | 134 | 344 | 9,386 |
| 8 | 0.00474 | 2.1e4 | 2,148 [2,037–2,253]; 2,148 @ 0.094 | 3,203 [2,951–3,446]; 4,296 @ 0.071 | 598 † | 96 | 399 | 1.1e4 |
| 10 | 0.00503 | 2e4 | 2,081 [2,027–2,512]; 2,099 @ 0.094 | 3,256 [3,084–3,419]; 4,363 @ 0.066 | 157 † | 83 | 372 | 1.1e4 |
| 20 | 0.00507 | 2e4 | 2,064 [1,459–2,119]; 2,042 @ 0.100 | 3,219 [2,957–3,455]; 4,431 @ 0.067 | 94 | 81 | 370 | 1.1e4 |

Here IQAE beats plain MC by 4–10× (α = 0.05) and conditional MC by 1.2–5.5×. The latent-factor samplers beat IQAE
at every n (ranges over both α): GL by 3–40× and GLP by 3–9×. The black-box sampler (b) loses to IQAE at n ≤ 6, and
at n = 3 it is worse than plain MC (Section 5). From n = 8 on it wins by 3.6–34× (range over both α). All of
this holds at 10% relative RMSE. Ideal IQAE would overtake GL below 0.25–3.4% (Section 6).

**n = 2, adb-base, P(both bonds exhausted), at the v2 equal budget of 58,439 queries** (200 replications):

| method | relative RMSE | median / p95 / worst error |
|---|---|---|
| ideal IW-IQAE, brief proposal (cited from `results/v2_results.json`) | 1.80% | – |
| best v2 classical, the brief's IS (cited) | 11.7% | – |
| BB (b), this work | 0.26% (exact 0.27%) | 0.20% / 0.45% / 0.73% |
| GL (c), this work ‡: exact by design, value set by δ | 0.06% | 0.04% / 0.11% / 0.18% |
| CMC (d), this work § | 13.9% (exact 15.8%) | 10.3% / 25% / 49% |

Only BB is a sampling comparison in this table. The two cited rows are the published v2 values (200 runs, α = 0.05) for
reference; they are not a like-for-like comparison with BB (see the first bullet of the Summary). The IW-IQAE oracle at n = 2 is the annual-level oracle of
`resources/`. A term-level oracle with an importance-weighted proposal, the quantum counterpart of BB, was not
evaluated.

On P(L > 80m) at n = 2 (the v2 exceedance target), GL (c)'s exact relative variance 5.24 gives 3.1% relative RMSE
at the v2 budget of 5,544 queries. That figure is exact-variance, not replicated at that budget. The v2 IW-IQAE value there (1.71%, 200 runs,
α = 0.05, cited) is not a like-for-like comparison with GL (different model access; see the first bullet of the
Summary), so no lead is claimed in either direction.

**Error distributions, from fresh evaluation streams on both sides** (table for n = 2, 5, 10 and 20 in
`scaling_is.md`; all runs in `scaling_is.json`):
* **Classical** confirmation runs at the exact 10% budget have bias within ±2.2%. The primitive-variable sampler
  on "all exhausted" at n = 20 (2,578 queries) gives RMSE 9.4%, median 5.8%, p95 17% and worst 43%.
* **IQAE at the tuned configurations** reaches fresh RMSE 5.0–11.1% with interval coverage ≥ 0.987.
* **α = 0.05:**
  * bias −1.9% to +2.6%;
  * alias failures remain, with a worst single error of 172% (at RMSE 11%) and 557% over the team sweep's points.
* **α = 10⁻⁶:**
  * no alias failures, with a worst error of 42%;
  * a consistent positive bias of +0.4% to +5.7%, from the midpoint of a wide amplitude interval, which is the
    estimator `jointloss.iqae.iqae` returns.

**Wall-clock** (one CPU core, re-measured on an otherwise idle machine, `results/classical_extension/regeneration_check.json`;
the times stored in `scaling_is.json` and `scaling_is.md` were measured while another benchmark was running):
* **Exact DP:** 0.28 ms at n = 2, 1.2 ms at n = 10, 2.5 ms at n = 20.
* **At n = 20 on "all exhausted"**, design time included: about 8 ms for the black-box sampler, 1.3 ms for GL and
  1.9 ms for GLP to reach 10%. Conditional MC would need about 4 minutes.

No runtime is reported for IQAE, because an emulation of measurement statistics says nothing about hardware time.

## 5. Diagnostics and failures

* **Unbiasedness.** For every estimator the exact first moment equals the DP, to 5e-14 apart from the latent-tail
  note in Section 1.
  * For the black-box sampler this comes from an own-count enumeration independent of `scaling.setup`'s
    convolutions.
  * For "at least 2" it comes from an exact multiset enumeration of per-country atoms. A re-implementation of a
    reviewer's independent enumeration (`analysis/scaling_enumeration_check.py`,
    `results/classical_extension/scaling_enumeration_check.json`) was written from the raw model constants and the
    completion proposal of Section 2.3. It reproduces the repository's exact first and second moments with a largest
    relative difference of 3.8e-14, and the relative variance with a largest absolute difference of 6.3e-14. It
    enumerates every latent state, forced pair and tuple of per-country atoms at n = 2, 3, 4, 5, 6 and 8, and
    multisets of atoms at every n of the study. State by state it finds π(ℓ) E_q[f w | ℓ] = p(ℓ) P(target | ℓ)
    to a relative 1.1e-15.
  * In the replications, all 180 importance-sampling cell-budgets (3 methods × 3 targets × 10 n × 2 budgets)
    have |z_bias| ≤ 3.0. Every weight was finite.
* **Validation of the exact budgets.** At N = 10⁴, 109 of 120 cells are resolved (104 at N = 10³), and in all of
  them the implied budget is 0.80–1.35× the exact one. The 11 unresolved cells (†) are:
  * conditional MC on "all exhausted" for n ≥ 3 (U = 0.29 at n = 3, 1.00 from n = 8);
  * the black-box loss-target sampler at n = 8 and 10 (U = 0.70 and 0.24).

  In these cells the replications either never reach the latent states that carry the variance, or meet them a
  handful of times. Their implied budgets are off by up to about 2,000×, mostly too low: conditional MC at n = 15
  gives 9.9 × 10⁵ against an exact 2.1 × 10⁹. Only 3 of the 111 confirmation runs are non-diagnostic (black-box loss
  target, n = 6, 8, 10); 9 conditional-MC confirmations were skipped because their budget exceeds 200,000.
* **Efficiency and weights, black-box sampler on "all exhausted".**
  * The exact efficiency 1/(1 + relvar) falls from 0.70 at n = 2 to 0.037 at n = 20.
  * The variance reduction over plain MC rises from 7.3 × 10⁴ to 1.2 × 10⁸.
  * At N = 10⁴, the ESS on the contributions (Σfw)²/Σ(fw)² has median 7,004 at n = 2 and 547 at n = 20; the
    worst replication at n = 20 has 41.
  * The median largest-weight share rises from 0.001 to 0.021, with a worst replication of 0.15 at n = 20.
  * At N = 10⁴, Tmax ≤ 0.10 and U = 0 at every n, so those replications resolve the heavy tail. At N = 10³ the
    n = 20 cell is not resolved (pooled/exact 0.61), and the n = 8 confirmation run has Tmax 0.26.

  For GL, the median ESS is about 9,600–9,700 and the largest share at most 1.1 × 10⁻⁴. Kong's ESS over all
  weights measures proposal-vs-nominal mismatch, not efficiency, for rare events: it falls to single digits for
  GL on the loss target, because of non-event samples with large weights and f = 0. It is reported only as
  "mismatch".
* **Failure 1: the black-box sampler on the loss target, n = 3–10.**
  * The design's normal approximation cannot see the own-event jump mechanism that carries about half of
    P(L > 40n) at n ≤ 3: no shared event, one country hit by a full-size own event.
  * It underestimates that mechanism's probability by 40× at n = 2 and 800× at n = 3, and by more at larger n,
    where the mechanism's share falls (11% at n = 4, 1.5% at n = 6).
  * The relative variance is 137 at n = 3, against 93 for plain MC. It is heavy-tailed at n = 8–10, where the
    replications are unresolved.

  A jump-aware crude approximation would fix this. We did not retune, because the design was fixed before any
  exact diagnostic was seen.
* **Failure 2: conditional MC on "all exhausted".** The event lives on latent states of probability 1.3 × 10⁻⁴
  (one shared event plus shared rain, dominant for n = 3–6), 5.9 × 10⁻⁷ (two) and 1.8 × 10⁻⁹ (three;
  `analysis/scaling_exact_facts.py`, `results/classical_extension/scaling_exact_facts.json`). 10⁴ draws from
  the latent's own law visit these about once, almost never and never, so the exact budgets
  (8 × 10⁵ → 1.8 × 10¹⁰) are the only valid numbers. Rao-Blackwellisation alone does not cure a
  rare latent factor; latent IS (c, c′) does.
* **IQAE calibration rules.** Against the team rule (i):
  * the interpolated budget (ii) is 0.89–1.58× (median 1.11);
  * the tuned-and-confirmed configuration (iii) uses 0.89–2.28× the calls (median 1.52). Its fresh RMSE lies
    between 5% and 11%. IQAE's calls rise in steps with the Grover power, so the cheapest grid configuration with
    RMSE ≤ 10% often already reaches 5–6% on the tuning stream, and selection on 200 tuning runs adds noise.

  So the team rule is optimistic for IQAE: by about 1.1× against interpolated calls, and by about 1.5× (median)
  against grid configurations IQAE can actually run. α = 10⁻⁶ needs 0.85–1.57× the
  calls of α = 0.05 (interpolated); the team rule with 100 runs gives 1.03–1.36×.

## 6. Fairness

1. **Structure-aware against structure-aware.** The quantum term oracle loads P(K), P(S), each country's
   conditional quake law P(aᵢ | K) and the rain law. That is exactly the input of (c), (d) and (e). With that
   input the DP is exact in milliseconds, and IQAE needs 3.6 × 10⁴–1.1 × 10⁷ oracle applications. For the
   headline target even the importance-sampling design (c) reduces to the DP. In this model, the structure that
   keeps the quantum loader linear in n also makes the problem classically easy.
2. **Black-box as a separate comparison.** The primitive-variable sampler (b) shows what a practitioner gets from
   a simulator of the primitive variables, a mechanism analysis and the cap rule, with no conditional laws. It is
   still 840–4,100× cheaper than IQAE in queries on the headline target. It uses no exact conditional laws, only
   crude approximations built from the same primitive model, so the comparison is, if anything, unfavourable to
   the classical side.
3. **Calibration is held to the same standard on both sides.**
   * Classical budgets are exact expectations.
   * IQAE budgets are interpolated on a fine grid, and the team's smoothed rule is reported beside them. That rule
     favours IQAE by a median factor of 1.1 (against interpolated calls) to 1.5 (against runnable configurations).
   * Error distributions on both sides come from fresh evaluation streams, after selection on separate tuning
     streams for IQAE.
   * The IQAE calibration is oracle-assisted (shots from the exact amplitude; stopping at r·a), as in the
     existing study. Re-calibrating with the repo's answer-free `iqae_adaptive` changes the team rule by 0.85–1.20× (median 1.00)
     and the interpolated budgets by 0.74–1.94× (median 1.30) over the 60 cells, so the interpolated budgets are
     optimistic for IQAE (Section 2.7; `analysis/scaling_answer_free_check.py`,
     `results/classical_extension/scaling_answer_free_check.json`).
   * IQAE's calibration runs are not counted in its budgets.
   * Both α levels are RMSE-calibrated.
4. **The oracle exists for one target only.** The quantum columns for "at least 2" and the loss target assume
   oracles that have not been built.
5. **Queries are not runtimes.**
   * One IQAE query is one application of a 70n-CX circuit for the oracle alone; a Grover iterate costs about
     700n CX with ancilla-free synthesis, which SCALING.md expects ancilla-assisted synthesis to reduce.
   * One classical query is O(n) random draws.

   Query counts are the most favourable comparison for the quantum side, and it still loses here.
6. **Where the large factors come from.**
   * At 10% relative precision, the ε-dependence (1/ε against 1/ε²) is worth only a factor of about 10.
   * The large factors in the MC/IQAE table come from a: plain MC pays 1/a, IQAE 1/√a, and a good importance
     sampler pays neither. A rare amplitude therefore favours QAE over plain MC, but not over a good classical
     sampler.
   * The fair quantum comparison is IW-QAE, the quantum counterpart of importance sampling, with the same
     proposal. It was not evaluated for n > 2 here.
7. **No extrapolation.** Nothing here extrapolates IQAE calls or gate counts to another dependence model.
8. **Precision.** Every comparison is at 10% relative RMSE. IS costs grow like 1/ε² and IQAE's like 1/ε. The
   crossover precision ε* = relvar / (0.1 × IQAE budget at 10%) is the precision below which ideal IQAE would need
   fewer queries than the best genuine sampler:
   * 0.0024–0.012% on "all exhausted";
   * 0.012–0.26% on "at least 2";
   * 0.25–3.4% on the loss target (3.3–3.4% at n = 2, 0.25–0.66% for n ≥ 5, of which 0.36–0.66% at α = 0.05; `analysis/scaling_crossover.py`,
   `results/classical_extension/scaling_crossover.json`).

   The headline reversal is therefore robust, and the loss-target comparison depends on the precision a user
   needs.

**What this means for the multi-factor argument.** The IS results only inform the multi-factor regime the team
argues for:
* If countries stay conditionally independent given the factors, which is the condition that keeps the quantum
  loader linear, then latent-factor IS and conditional MC remain available classically. The parametric form (c′)
  is the one that scales to many factors.
* Exact DP can become expensive when factors couple many countries.

Whether QAE then beats importance sampling, rather than plain Monte Carlo, is open and has to be shown.

## 7. Implications for existing claims (proposed text; the files are not edited)

> **Superseded by [`docs/CLAIMS_REVIEW.md`](CLAIMS_REVIEW.md).** This section is the Stage 2 proposal. The single
> reconciled list is `docs/CLAIMS_REVIEW.md`; where the two differ, that file governs. One rule withdraws part of
> this section: the n = 2 comparisons that set the primitive-variable sampler (b) or the latent-factor sampler (c)
> against the v2 IW-IQAE figure (`results/v2_results.json`: 200 runs, α = 0.05) are not made, because the two sides
> differ in model access and the v2 figure is optimistic (`docs/CLASSICAL_EXTENSION.md`, sections 5.2–5.4). Items 10, 11,
> 12, 14, 17–20, 23–25 and the README and deck entries of "Other files" contain such comparisons (0.26% against
> 1.80%, about 7×, 3.1% against 1.7%, a 1.8× lead); they are withdrawn, and `docs/CLAIMS_REVIEW.md` words the same
> sentences with the Stage 1 path-level numbers. The scaling-study findings of this section (importance sampling needs
> fewer queries than IQAE at 10% relative RMSE for n = 2 to 20, the exact DP, the crossover precisions) stand.

Quotes are verbatim, rendered text, with source line numbers. Four conventions apply.

**One basis per ratio.** Replacements that edit the committed scaling table (SCALING.md and proposal Table 5) pair
the committed IQAE calls (`results/scaling.json`: team rule, α = 0.05) with this study's exact-variance
classical budgets.

**No ‡ design is presented as a sampling result.** The classical side of the headline target is the importance
sampler on the primitive variables (b).

**Precision.** Comparisons are at 10% relative RMSE. Where a sentence states a general ordering it says so,
because ideal IQAE overtakes at much higher precision (Section 6, item 8).

**Overlap with Stage 1.** Proposal lines 75, 163, 176–182, 191, 192 and 340 concern the n = 2 benchmark. They are
also addressed by the parallel Stage 1 note (`docs/CLASSICAL_EXTENSION.md`), whose numbers are not used here. The
wording of the two should be reconciled.

### docs/SCALING.md

1. **SCALING.md:51**
   * Current: "Grover iterations do not, so advantage remains a fault-tolerant proposition."
   * Proposed: "Grover iterations do not. Any advantage would therefore need fault-tolerant hardware, and in this
     single-factor model there is none in query count at 10% relative RMSE. On P(all n exhausted), an importance
     sampler on the model's primitive variables needs about 600–3,300× fewer queries than IQAE (committed IQAE
     calls; docs/SCALING_IS.md)."
2. **SCALING.md:53**
   * Current: "## Results: rare joint tails get rarer, and that is where QAE's scaling matters"
   * Proposed: "## Results: rare joint tails get rarer; plain Monte Carlo suffers most, importance sampling least"
3. **SCALING.md:57–58**
   * Current: "**IQAE:** calls calibrated by emulating IQAE on the exact a for each n (realised RMSE ∝ 1/calls;
     median constant)."
   * Proposed: "**IQAE:** calls calibrated by emulating IQAE on the exact a for each n (realised RMSE ∝ 1/calls;
     median constant), at confidence α = 0.05. At α = 10⁻⁶, the level of our official entry, calls are 1.03–1.36×
     higher. The rule is optimistic. On this target, calls interpolated at 10% RMSE are a median 1.16× the
     committed calls (0.81–1.48×), and the cheapest grid configuration that reaches 10% needs a median 1.47×
     (0.81–1.95×) (results/classical_extension)."
4. **SCALING.md:60** (table header and the "MC / IQAE" column)
   * Proposed: keep the MC and IQAE columns. Add:
     * an "IQAE α = 10⁻⁶" column from `results/classical_extension/reproduction.json` (same rule as the kept
       column);
     * an "IS on primitives" column (exact-variance budgets);
     * an "exact DP (ms)" column.

     Replace "MC / IQAE" with "IQAE / IS". That ratio is about 600× at n = 2 and 3,300× at n = 20, both in IS's
     favour.
5. **SCALING.md:74–75**
   * Current: "**P(at least 2 bonds exhausted)** *rises* with n (3.2e-5 → 2.7e-3), so its MC/IQAE ratio falls
     (129× → 12×)."
   * Proposed: "**P(at least 2 bonds exhausted)** *rises* with n (3.2e-5 → 2.7e-3). At 10% relative RMSE, IQAE
     needs 12–129× fewer queries than plain MC, but 46–570× more than importance sampling on the primitive
     variables."
6. **SCALING.md:76**
   * Current: "**P(portfolio loss > 40n)** plateaus near 0.5% (ratio about 10×)."
   * Proposed: "**P(portfolio loss > 40n)** plateaus near 0.5%. At 10% relative RMSE, IQAE needs 6–10× fewer
     queries than plain MC, and 2.5–27× more than two-step latent-factor importance sampling. Below roughly
     0.4–4% relative RMSE, depending on n, ideal IQAE would need fewer."
7. **SCALING.md:82**
   * Current: "**For this single-factor model, a classical conditional DP is also exact and polynomial.**"
   * Proposed: "**For this single-factor model, a classical conditional DP is also exact and polynomial**: about
     2 ms for all targets at n = 20, so no sampling, classical or quantum, is needed."
8. **SCALING.md:85–87**
   * Current: "Its width (4n + 7) and gate count (about 70 CX per country) grow linearly in n, and linearly in the
     number of latent-factor qubits."
   * Proposed: append "Given the same information, the latent law and the per-country conditional laws, the
     classical DP computes every target exactly in about 2 ms at n = 20."
9. **SCALING.md:88–91**
   * Current: "3. **Where a quantum route matters.** With many factors, heterogeneous pairwise links or
     data-driven copulas, the treewidth grows and exact DP becomes exponential. Sampling is then the only option.
     QAE's 1/√a versus Monte Carlo's 1/a matters most exactly where the brief says the bottleneck is, because the
     joint-tail amplitude a shrinks with n."
   * Proposed: "3. **Where a quantum route might matter.** With many factors, heterogeneous pairwise links or
     data-driven copulas, the treewidth can grow and exact DP can become exponential. Sampling is then needed,
     and the relevant classical baseline is importance sampling, not plain Monte Carlo. In this model importance
     sampling removes most of the 1/a cost. On P(all n exhausted) at n = 20 and 10% relative RMSE, an importance
     sampler on the primitive variables needs about 2,600 samples, against 8.5 × 10⁶ IQAE calls. Conditional
     Monte Carlo alone does not remove that cost: it pays roughly the inverse probability of the rare factor
     state (1.8 × 10¹⁰ latent draws at n = 20). A quantum advantage there has to be shown against importance
     sampling; it does not follow from 1/√a versus 1/a."
10. **SCALING.md:92**
    * Current: "4. **IW-QAE** (docs/V2_NOTES.md) gains a further 2.6–4× on the rare tail at n = 2."
    * Proposed: "4. **IW-QAE** (docs/V2_NOTES.md) gains 2.6–4× over plain QAE on the rare tail at n = 2, but an
      importance sampler on the primitive variables is still about 7× more accurate than IW-IQAE at equal budget
      (docs/SCALING_IS.md)."

### submission/proposal/proposal.html

After editing, re-render the PDF with `submission/proposal/render.py`.

11. **proposal.html:75**, abstract, third and fourth sentences
    * Current: "At equal query budget, ideal importance-weighted IQAE estimates the rare joint tail with 1.3–1.8%
      relative RMSE in all five benchmark scenarios, against 7–15% for the best classical baseline. That is 4–9×
      more accurate per query."
    * Proposed: "At equal query budget, ideal importance-weighted IQAE estimates the rare joint tail with 1.3–1.8%
      relative RMSE in all five benchmark scenarios, against 7–15% for the best classical baseline in that
      benchmark (the brief's importance sampler). A stronger classical importance sampler that simulates the
      three-year term directly reaches 0.26% at the same budget on adb-base (Section 2.8). We therefore do not
      claim a per-query advantage over the best classical method."
    * Only adb-base is covered here; the other scenarios need the same check before final wording.
12. **proposal.html:75**, abstract, last sentence
    * Current: "We also report where strong classical methods still win (expected loss), and what fault-tolerant
      hardware the quantum method would need."
    * Proposed: "We also report where strong classical methods win (expected loss and, for a term-level
      importance sampler, the rare joint tail on adb-base), and what fault-tolerant hardware the quantum method
      would need."
13. **proposal.html:101** (heading)
    * Current: "1.3 Where classical methods struggle"
    * Proposed: "1.3 Where simple classical methods struggle"
14. **proposal.html:102**
    * Current:
      * "The issue is accuracy on the rare joint tail at a fixed budget, and how that grows with portfolio
        size."
      * "With two perils on the ADB grid the annual state space is 10^n for n countries, so exact enumeration
        soon becomes impractical while the joint-tail probability shrinks."
    * Proposed:
      * Append to the first: "A term-level importance sampler struggles far less here. On adb-base it reaches
        0.26% relative RMSE at 58,439 samples, and its 10% budget on P(all n exhausted) grows only from about 40
        to 2,600 samples between n = 2 and n = 20 (Section 2.8)."
      * Replace the second with: "With two perils on the ADB grid the annual state space is 10^n for n
        countries, so naive enumeration soon becomes impractical while the joint-tail probability shrinks. For
        the single regional factor studied here, an exact conditional calculation stays polynomial: about 2 ms
        at n = 20."
15. **proposal.html:112**
    * Current: "Shared events make countries conditionally independent, so loader cost grows linearly with
      portfolio size while the joint-tail amplitude shrinks. That is the regime where the 1/√a versus 1/a cost
      difference matters (Section 2.8)."
    * Proposed: "Shared events make countries conditionally independent, so loader cost grows linearly with
      portfolio size while the joint-tail amplitude shrinks. In this single-factor model, importance sampling
      needs fewer queries than IQAE for 10% relative RMSE at every portfolio size we tested, n = 2 to 20, and the
      exact calculation takes about 2 ms (Section 2.8)."
16. **proposal.html:125**
    * Current: "so the advantage is largest where a is tiny, which is exactly the rare joint tail."
    * Proposed: "so the advantage over plain Monte Carlo is largest where a is tiny. Importance sampling removes
      much of that 1/a factor classically, so for a rare tail the comparison that matters is against importance
      sampling (Section 2.8)."
17. **proposal.html:163** (Table 3 caption)
    * Current: "Relative RMSE; best per row in green."
    * Proposed: "Relative RMSE; best of the methods shown in green. On adb-base, a term-level importance sampler
      reaches 0.0026 at the same budget (Section 2.8)."
18. **proposal.html:176–182** (Table 4)
    * Caption, current: "Relative RMSE; best per row in green."
    * Caption, proposed: "Relative RMSE; best of the methods shown in green."
    * Header, current: "Best classical"
    * Header, proposed: "Best classical shown"
    * Last cell of the "Both bonds exhausted" row (line 180), current: "Importance, 6.5× worse".
    * Same cell, proposed: "Importance, 6.5× worse (a term-level importance sampler reaches 0.0026, about 7×
      better than IW-IQAE; Section 2.8)".
    * Last cell of the "Pr(L > US$80m)" row (line 182), current: "Stratified IS, 2.6× worse".
    * Same cell, proposed: "Stratified IS, 2.6× worse (a latent-factor importance sampler reaches 0.031, exact
      variance, 1.8× worse; Section 2.8)".
19. **proposal.html:191**
    * Current: "Rare joint tail: ideal IW-IQAE is 4–9× more accurate per query than the best classical method in
      all five scenarios, including adb-independent where the target is 3.9 × 10^−6."
    * Proposed: "Rare joint tail: ideal IW-IQAE is 5–9× more accurate per query than the best classical baseline
      in that benchmark (the brief's importance sampler) in all five scenarios. A term-level classical importance
      sampler is about 7× more accurate than IW-IQAE on adb-base (0.26% vs 1.80% relative RMSE at 58,439 queries;
      Section 2.8)."
20. **proposal.html:192**
    * Current: "Tail expectations and exceedance: 2–3× more accurate than the best classical method at equal
      budget."
    * Proposed: "Tail expectations and exceedance: 2–3× more accurate than the v2 classical baselines at equal
      budget. On exceedance (adb-base), a latent-factor importance sampler has an exact-variance relative RMSE of
      3.1% at the same 5,544 queries (not replicated at that budget), against 1.7% for IW-IQAE. That narrows the
      margin to about 1.8× (Section 2.8). Stop-loss was not re-tested."
21. **proposal.html:203** (Table 5 caption)
    * Current: "Budgets for 10% relative error: Monte Carlo (1−a)/(0.01a) samples; IQAE calls calibrated by
      emulation on the exact amplitude."
    * Proposed: "Budgets for 10% relative RMSE: plain Monte Carlo (1−a)/(0.01a) samples; IQAE calls (ideal
      noiseless emulation, calibrated on the exact amplitude with the team's smoothed rule, i.e. oracle-assisted;
      α = 0.05 and 10⁻⁶); an importance sampler on the model's primitive variables (practical, black-box at the
      primitive level; exact-variance budgets, checked by 200 replications). The exact conditional DP computes
      every value in about 2 ms or less. A latent-factor importance sampler is not shown: for this target its
      design evaluates the exact conditional probabilities, i.e. the DP."
    * Table 5 rows: add the IQAE α = 10⁻⁶, IS-on-primitives and DP columns, and replace "MC / IQAE" with
      "IQAE / IS" (about 600× at n = 2 to 3,300× at n = 20).
22. **proposal.html:217** (Figure 2 caption)
    * Current: "Top right: budget for 10% relative error on "all n exhausted", Monte Carlo versus emulated IQAE."
    * Proposed: use `results/classical_extension/scaling_is_budget.png` for that panel, captioned: "Budget for 10%
      relative RMSE on "all n exhausted": plain Monte Carlo, emulated IQAE at two confidence levels, and an
      importance sampler on the primitive variables. IQAE is ideal noiseless emulation with oracle-assisted
      calibration; its calls are interpolated at 10% RMSE on a fine grid, and Table 5 uses the team's smoothed
      rule, which gives 0.7–1.2× these values. Latent-factor importance sampling and conditional Monte Carlo use
      the oracle's information. For this target their designs evaluate the exact conditional probabilities (the
      DP): the latent-factor curve (c) is set only by its defensive mixture and is not a sampling result, and
      (c′) and conditional Monte Carlo measure only the variance of sampling the latent factor."
23. **proposal.html:219**
    * Current:
      * "Rarer tails favour QAE."
      * "Monte Carlo then needs 3.1×10^11 samples for 10% error, against 8.5×10^6 IQAE oracle calls: about
        37,000× fewer, and the gap widens as the tail gets rarer."
      * "P(at least two bonds exhausted) rises with n (3.2×10^−5 to 2.7×10^−3), so its ratio falls to about
        12×."
    * Proposed:
      * "Rarer tails hurt plain Monte Carlo most. On P(all n bonds exhausted), from n = 2 to 20 its 10% budget
        grows about 10⁵-fold, IQAE's about 300-fold and that of an importance sampler on the primitive variables
        about 60-fold."
      * "Plain Monte Carlo then needs 3.1×10^11 samples for 10% error and emulated IQAE 8.5×10^6 oracle calls
        (about 10^7 at α = 10⁻⁶). The importance sampler needs about 2,600 samples, and the exact conditional
        calculation takes about 2 ms. On this target IQAE needs more queries than the importance sampler at every
        n we tested. At n = 2 on adb-base, at the 58,439-query budget of Table 3, the same sampler reaches 0.26%
        relative RMSE (exact-variance 0.27%), against 1.80% for ideal IW-IQAE. On P(L > 80m) at n = 2, a
        latent-factor importance sampler reaches 3.1% relative RMSE (exact variance) at the 5,544-query budget of
        Table 4, against 1.7% for IW-IQAE."
      * "P(at least two bonds exhausted) rises with n (3.2×10^−5 to 2.7×10^−3). At 10% relative RMSE, the
        importance sampler needs 46–570× fewer queries than IQAE, and two-step latent-factor importance sampling
        18–72× fewer at n = 5, 10 and 20."
24. **proposal.html:220**
    * Current:
      * "For one regional factor, an exact classical conditional calculation is also polynomial."
      * "With many factors, heterogeneous pairwise links or data-driven copulas, exact classical calculation
        becomes exponential in the number of coupled factors and sampling is the remaining option."
      * "That is where QAE's 1/√a versus Monte Carlo's 1/a matters, because joint-tail amplitudes shrink with
        portfolio size."
      * "Importance weighting adds a further 2.6–4× on the rare tail at n = 2."
      * "One oracle circuit (k = 0) fits a near-term fidelity budget up to n ≈ 8, but Grover iterations do not,
        so the advantage remains a fault-tolerant proposition."
    * Proposed:
      * "For one regional factor, an exact classical conditional calculation is also polynomial, about 2 ms at
        n = 20."
      * "With many factors, heterogeneous pairwise links or data-driven copulas, exact classical calculation can
        become exponential in the number of coupled factors, and sampling is then needed."
      * "The classical baseline there is importance sampling, whose cost need not grow like 1/a. Conditional
        Monte Carlo alone still pays roughly the inverse probability of the rare factor state (1.8 × 10¹⁰ latent
        draws at n = 20, against 3.1 × 10¹¹ plain Monte Carlo samples). Whether QAE beats importance sampling
        remains to be shown."
      * "Importance weighting improves plain QAE by 2.6–4× on the rare tail at n = 2. That is not enough to close
        the gap to the term-level importance sampler (about 7×, Section 2.8)."
      * "One oracle circuit (k = 0) fits a near-term fidelity budget up to n ≈ 8, but Grover iterations do not.
        Any advantage would need fault-tolerant hardware; at 10% relative RMSE none is shown in this model against
        importance sampling."
25. **proposal.html:293**
    * Current: "The advantage reported here is a fault-tolerant proposition, consistent with resource studies for
      derivative pricing [Chakrabarti et al. 2021]."
    * Proposed: "Any advantage would be a fault-tolerant proposition, consistent with resource studies for
      derivative pricing [Chakrabarti et al. 2021]. On the rare joint tail, none is shown in query count against
      the strongest classical importance sampler we tested (Section 2.8). On exceedance, the per-query lead at
      equal budget narrows to about 1.8×."
26. **proposal.html:340**
    * Current: "Fallback to plain IQAE, which already beats every classical baseline on the rare tail per query;
      report both."
    * Proposed: "Fallback to plain IQAE; report it against the strongest classical importance sampler that
      genuinely samples (the term-level sampler of Section 2.8), which beats plain IQAE per query on the rare
      tail in our scaling study."
27. **proposal.html:342**
    * Current: "Present calibrated noisy simulation and resource estimates; the claim remains fault-tolerant, as
      stated in Section 3.5."
    * Proposed: "Present calibrated noisy simulation and resource estimates; any advantage claim remains
      fault-tolerant, as stated in Section 3.5."
28. **proposal.html:343**
    * Current: "Stronger classical methods close the gap" / "Keep them in the benchmark (we added two); report
      crossover honestly; the library ships the classical engine regardless."
    * Proposed: "Stronger classical methods close or reverse the gap (they reverse it in the single-factor
      scaling study)" / "Keep them in the benchmark; report it honestly; the library ships the classical engine
      regardless."
29. **proposal.html:363**
    * Current: "The quantum engine is positioned as a validated, ready-to-run option whose commercial advantage
      depends on fault-tolerant hardware, which we state plainly."
    * Proposed: "The quantum engine is positioned as a validated, ready-to-run option. Any commercial advantage
      depends on fault-tolerant hardware and on dependence structures where classical importance sampling is
      weak; neither is shown yet, which we state plainly."

Optional consistency edits, with no claim changed:
* Line 108 ("two stronger classical baselines") could mention importance sampling on the primitive variables,
  latent-factor importance sampling and the exact DP as comparators.
* So could line 330, the Phase 2 "Classical bottleneck analysis" deliverable.
* Line 355 already lists "conditional dynamic programming" in the classical engine.

### Other files that carry the same claims (outside the two files requested)

These are listed so the claims are corrected consistently. After editing, rebuild the deck and re-render the
proposal PDF.

* **README.md:28–30**
  * Current: "relative error is **1.3-1.8% versus 7.2-14.9% for the best classical method at equal budget, in all
    five scenarios** (4-9× more accurate)."
  * Proposed: "…for the best v2 classical baseline at equal budget, in all five scenarios** (5-9× more accurate).
    A term-level importance sampler reaches 0.26% at the same budget on adb-base (docs/SCALING_IS.md)."
* **submission/deck/build_deck.js:242** (speaker notes)
  * Current: "…where Monte Carlo needs about 37,000 times more samples than QAE needs oracle calls. Honest
    boundary: for one factor, classical conditional calculation is also exact; quantum matters for many-factor
    or data-driven dependence."
  * Proposed: "…where plain Monte Carlo needs about 37,000 times more samples than QAE needs oracle calls. An
    importance sampler on the model's primitive variables needs about 2,600 samples, about 3,300 times fewer
    queries than QAE, and the exact conditional calculation takes about 2 ms. Honest boundary: for one factor,
    classical calculation is exact, and importance sampling beats QAE at every n we tested (2 to 20, at 10%
    relative RMSE). Whether quantum helps for many-factor or data-driven dependence has to be shown against
    importance sampling."
* **build_deck.js:233**
  * Current: "10% error: 3.1e11 MC samples vs 8.5e6 QAE calls"
  * Proposed: "10% error: 3.1e11 MC samples, 8.5e6 QAE calls, about 2,600 importance-sampling samples; exact DP
    about 2 ms"
* **build_deck.js:228**
  * Proposed: use `results/classical_extension/scaling_is_budget.png`.
* **build_deck.js:164**
  * Current: "Rare joint tail: 4–9× more accurate at equal budget"
  * Proposed: "Rare joint tail: 5–9× more accurate than the v2 classical baselines at equal budget"
* **build_deck.js:167 and 185**
  * Current: series and column name "Best classical"
  * Proposed: "Best v2 classical"
* **build_deck.js:175**
  * Current: "Relative RMSE on both-bonds-exhausted. Best classical is importance sampling in every scenario."
  * Proposed: "Relative RMSE on both-bonds-exhausted. The best v2 baseline is the brief's importance sampler in
    every scenario; on adb-base a term-level importance sampler reaches 0.26% at the same budget."
* **build_deck.js:196**
  * Current: "The quantum gain concentrates in the rare tail, where the brief locates the bottleneck"
  * Proposed: "Rare tail, adb-base: a term-level importance sampler reaches 0.26% vs our 1.8% at the same budget"
* **build_deck.js:121** (notes)
  * Current: "…so the quantum method is compared against the strongest classical method per target."
  * Proposed: "…so the quantum method is compared against the strongest of these classical methods per target. A
    stronger term-level importance sampler is reported in docs/SCALING_IS.md."

## 8. Limitations

* **Scope.** One scenario (adb-base), with synthetic portfolios cloned from two countries and one regional
  factor. Nothing is claimed for other dependence models.
* **IQAE.**
  * It is an ideal emulation, and its calibration is oracle-assisted (shots from the exact amplitude; stopping at
    r·a).
  * The interpolated budget (ii) depends on a 16-point grid and 200 runs per point. The tuned configuration (iii)
    reached fresh RMSE between 5% and 11%, not exactly 10%.
  * The oracle exists only for P(all n exhausted).
  * IW-QAE, the quantum counterpart of importance sampling, was not evaluated for n > 2.
* **Designs that are the DP.** For "all exhausted", and for "at least 2" at n = 2, the latent-factor designs (c)
  and (c′) evaluate the exact conditional probabilities of every latent state, which is the DP. Their budgets
  there are not sampling results (‡). CMC's design is the DP for every target (§).
* **The black-box design** is one of many possible. Its constants were fixed in advance. It fails on the loss
  target at small n, and its heavy tail on "all exhausted" grows with n (efficiency 0.037 at n = 20).
* **Validation.** The exact budgets are exact expectations, but the empirical checks have limits. 200
  replications cannot resolve 11 of 120 cells at N = 10⁴, or 16 at N = 10³. Implied budgets and bootstrap
  intervals enter the tables and plot only for resolved cells; the validation table in `scaling_is.md` lists every
  cell, marked where unresolved.
* **Precision.** All comparisons are at 10% relative RMSE (Section 6, item 8).
* **Provenance.** Figures that earlier came from review-agent checks (the answer-free re-calibration, the guarantee
  cost, the bootstrap coverage, the truncation effect, the exact-moment enumeration) are computed by committed
  scripts (`analysis/scaling_answer_free_check.py`, `scaling_guarantee_cost.py`, `scaling_bootstrap_coverage.py`,
  `scaling_truncation_check.py`, `scaling_enumeration_check.py`; results in `results/classical_extension/`). The
  statement that the black-box sampler never calls `setup`, `targets`, `capped_compound_poisson`, `capped_add`,
  `latent_conditionals` or `conditional_targets` rests on a reviewer's call trace that is not committed.
* **Timing.** The wall-clock times in the text were re-measured on an otherwise idle machine, one core
  (`results/classical_extension/regeneration_check.json`; CPU load 5-9% before every step, desktop background only).
  The times stored in `scaling_is.json` and `scaling_is.md` come from the original run, while another benchmark was
  running: measured under shared load.
* **Not done.** The optional multi-factor experiment was not done in this stage.

## AI-use disclosure

This work (code, experiments and this document) was done with Claude Code (Opus 5.5, Stage 2), directed by
Tan Boon Xuan. Independent review agents (unbiasedness by exhaustive enumeration, GL/CMC mathematics,
statistical protocol, integrity) checked the code. Their findings are reflected above. Stage 3 (Claude Code, Sonnet 5.5): the figures that came from review-agent scripts were rebuilt as
committed scripts (section 8, Provenance), every number was traced to a committed source, the wall-clock figures were
re-measured on an idle machine and the results regenerated from a clean worktree (`analysis/regeneration_check.py`,
`docs/CLASSICAL_EXTENSION.md` section 11). The authors are responsible for review and verification.
