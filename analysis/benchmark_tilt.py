"""Stage 1 classical benchmarking extension: exponential-tilt importance sampling versus IW-IQAE.

Run from the repo root:
    python analysis/benchmark_tilt.py --workers 14  full run, about 25 min with 14 worker processes
    python analysis/benchmark_tilt.py --quick       smoke test, about 30 s
    python analysis/benchmark_tilt.py --timing-only   re-measure the classical wall-clock only (do this on an idle machine)
    python analysis/benchmark_tilt.py --render-only   rebuild the md from the json
Writes ONLY into --out-dir (default results/classical_extension): tilt_benchmark.json and .md (--quick: tilt_benchmark_quick.*). It reads, but never writes,
results/v2_results.json (the published v2 numbers) and it never runs run_*.py. Every random stream is seeded from fixed
entropy values (SEC / *_ENTROPY), so a re-run reproduces the numbers exactly on the same BLAS configuration (only the
wall-clock block, task timings and git fields change).

Target: both bonds exhausted (target index 4), five ADB scenarios, budget M per scenario = the mean number of oracle calls
of the published v2 IW-IQAE run (results/v2_results.json -> equal_budget_all_scenarios). Secondary (adb-base only):
expected loss, joint attachment, P(loss > T) and stop-loss, which the tilts were not designed for.

Proposals (one annual law, i.i.d. over the 3 years; all four are PRACTICAL: model definition only, no sampling, no answer)
  brief   q = 0.5 p + 0.5 normalise(p * loss)           the proposal of the brief / baselines.importance / weighted.brief_proposal
  tilt    q ~ p exp(theta * loss), E_q[loss] = L_max/3   the specified single-theta exponential tilt (jointloss/tilt.py)
  peril   q ~ p exp(th_quake * quake + th_rain * rain)   the same rule per peril (extension, jointloss/tilt.py)
  loss2   q = 0.5 p + 0.5 normalise(p * loss^2)          the v2 loss^2-tilt sampler: the one weighted oracle that has been built and costed

Estimators and their labels
  PRACTICAL      classical IS with each proposal, i.i.d. uniforms ("iid") and one scrambled Sobol sequence of exactly M points
                 ("qmc", jointloss.tilt.sobol_is_estimate); one query = one sampled 3-year path; no pilot, no tuning, so no
                 budget deduction; recomputed with separate seeds.
  PRACTICAL*     IW-IQAE with each proposal (weighted.encode + iqae.iqae, grid delta = 0.25, ideal emulation; one query = one
                 application of A, counted shots*(2k+1) as in jointloss/iqae.py).
                 * the stopping threshold eps = rel * (encoded amplitude) uses the exact encoded amplitude, as in
                 run_benchmarks_v2.py; `rel` is calibrated on TUNING seeds (about 32,000 emulated runs per cell, outside M) so that
                 the mean number of calls is close to M, and everything is reported from separate EVALUATION seeds. Section 10 of
                 the report repeats ALL cells with the answer-free relative rule of iqae_adaptive (stop on max(rel * lower bound,
                 floor)); the two rules agree on the median error, while the RMSE differs by the amounts listed there.
  ORACLE         the cross-entropy (KL)-optimal and the variance-minimising i.i.d.-years product proposals (exact event law):
                 reference points for product proposals, not bounds on classical estimators; also the theta scans.
Metrics: relative RMSE (with 95% bootstrap CI), relative bias (+- SE), median / 95th percentile / worst absolute relative
error, number of replications and seeds; for IQAE also the distribution of calls (mean, p5, p50, p95), interval coverage and
the number of runs with error above 50%.
Quantum numbers are ideal (noiseless) measurement-statistics emulation, not hardware. Emulation run time is not reported: it
is not hardware performance. Classical wall-clock is measured in a single-process pass; other processes on the machine are
not controlled, so treat it as indicative.
Seeds: numpy SeedSequence([ENTROPY, scenario index, section, ...]); TUNE_ENTROPY for calibration, EVAL_ENTROPY for everything
reported.

This work was done with Claude Code (Sonnet 5.5, Stage 1).
"""
import argparse
import json
import os
import platform
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import scipy
from scipy.stats import beta

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from jointloss import tilt as T                                           # noqa: E402
from jointloss.iqae import iqae, iqae_adaptive                            # noqa: E402
from jointloss.model import (SCENARIOS, TARGETS, annual_distribution, annual_loss,  # noqa: E402
                             exact_targets, target_functions)
from jointloss.weighted import brief_proposal, encode                    # noqa: E402

J = 4                                   # both_exhausted_prob
DELTA = 0.25                            # log-weight grid used by the repo
ALPHAS = (0.05, 1e-6)
PROPOSALS = ("brief", "tilt", "peril", "loss2")          # loss2 was appended last so that every earlier seed is unchanged
PROP_NAME = {"brief": "brief", "tilt": "tilt", "peril": "peril tilt", "loss2": "loss^2"}
# the two coarse precision targets were appended later (seeds are keyed by position, so the earlier cells are unchanged); cells are sorted when shown
SWEEP_REL = (0.2, 0.1, 0.07, 0.05, 0.04, 0.03, 0.02, 0.015, 0.01, 0.5, 0.35)
SETTINGS = ((1e-4, 25), (1e-3, 25))     # (alpha, shots per round) sensitivity configurations, adb-base only
SETTINGS_ALL = ((1e-6, 10), (1e-6, 25)) # settings declared before the run (risk-free: alpha kept at 1e-6), all five scenarios
SETTINGS_FLOOR = 3e-4                   # coarse-grid floor of rel for the settings cells (fewer shots need a smaller rel to reach M)
ORDERINGS = ("lexicographic", "loss-sorted", "rain-major", "quake-major")   # state orders of the Sobol inverse CDF
QMC_SWEEP_N = (1024, 4096, 16384, 65536, 262144, 1048576)
TUNE_ENTROPY, EVAL_ENTROPY = 20261125, 20261128
SEC = dict(calib=3, cl_brief=1, cl_tilt=2, cl_peril=13, cl_loss2=20, iqae=4, sweep=5, failure=6, extra_calib=8, extra_iqae=9,
           boot=10, adaptive_calib=11, adaptive_eval=12, qmc=14, qmc_loss2=21, qmc_sweep=17, settings_calib=18, settings_eval=19,
           extra_qmc=22, ordering=23, settings_all_calib=24, settings_all_eval=25)
ABS_TARGET = 1e-9      # absolute floor (probability units) of the answer-free stopping rule; ~3e-5 x the value, so it is effectively relative
NAMES = list(SCENARIOS)
V2_PATH = REPO / "results" / "v2_results.json"
OUT_DIR = REPO / "results" / "classical_extension"
IQAE_LABEL = ("practical* (ideal emulation; the stopping threshold eps = rel x exact encoded amplitude, rel calibrated on tuning seeds; "
              "section 10 repeats the cells with an answer-free stopping rule)")


# ------------------------------------------------------------------ small utilities
def seeded(entropy, *key):
    return np.random.default_rng(np.random.SeedSequence([entropy, *key]))


def make_proposals(sc, p):
    """The four practical annual proposals and the parameters of the tilts."""
    q_tilt, th = T.exp_tilt_proposal(sc, p)
    q_peril, th2 = T.exp_tilt_peril_proposal(sc, p)
    return ({"brief": brief_proposal(sc, p), "tilt": q_tilt, "peril": q_peril, "loss2": brief_proposal(sc, p, power=2)},
            {"tilt": th, "peril": list(th2)})


def clopper_pearson(k, n, conf=0.95):
    a = 1.0 - conf
    lo = 0.0 if k == 0 else float(beta.ppf(a / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - a / 2, k + 1, n - k))
    return lo, hi


def error_metrics(est, truth, rng, n_boot=1000):
    """Relative-error summary of replicated estimates `est` of `truth`."""
    e = (np.asarray(est, dtype=float) - truth) / truth
    n, sq, ae = len(e), e ** 2, np.abs(e)
    boots = np.empty(n_boot)
    for s in range(0, n_boot, 100):
        k = min(100, n_boot - s)
        boots[s:s + k] = np.sqrt(sq[rng.integers(0, n, size=(k, n))].mean(axis=1))
    n50, n10 = int((ae > 0.5).sum()), int((ae > 0.1).sum())
    return {"replications": n, "rel_rmse": float(np.sqrt(sq.mean())),
            "rel_rmse_ci95_bootstrap": [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))],
            "rel_bias": float(e.mean()), "rel_bias_se": float(e.std(ddof=1) / np.sqrt(n)),
            "median_abs_rel_err": float(np.median(ae)), "p95_abs_rel_err": float(np.quantile(ae, 0.95)),
            "worst_abs_rel_err": float(ae.max()),
            "n_err_gt_50pct": n50, "rate_err_gt_50pct": n50 / n, "rate_err_gt_50pct_ci95": clopper_pearson(n50, n),
            "n_err_gt_10pct": n10}


def dist_summary(x):
    x = np.asarray(x, dtype=float)
    q = np.percentile(x, [5, 50, 95])
    return {"mean": float(x.mean()), "std": float(x.std(ddof=1)), "min": float(x.min()), "p5": float(q[0]),
            "p50": float(q[1]), "p95": float(q[2]), "max": float(x.max())}


def published_v2(name, target="both_exhausted_prob"):
    d = json.load(open(V2_PATH))
    row = d["equal_budget_all_scenarios"][name][target]
    classical = {k: v for k, v in row.items() if k not in ("budget", "IW-IQAE", "IW-IQAE coverage")}
    best = min(classical, key=classical.get)
    return {"source": f"results/v2_results.json -> equal_budget_all_scenarios -> {name} -> {target}",
            "reps_classical": d["reps_classical"], "reps_quantum": d["reps_quantum"], "seed": d["seed"],
            "budget": int(row["budget"]), "iw_iqae_rel_rmse": row["IW-IQAE"], "iw_iqae_coverage": row["IW-IQAE coverage"],
            "classical_rel_rmse": classical, "best_classical_method": best, "best_classical_rel_rmse": classical[best]}


# ------------------------------------------------------------------ exact section (enumeration; no sampling)
def theta_scan(sc, p, F, j, theta_rule):
    """ORACLE diagnostic: exact relative variance of the single-theta tilt family as a function of theta.

    ln(1 + relvar(theta)) = 3 ln Z(theta) + ln E_p[f e^{-theta S}] + const is convex in theta, so the bounded
    minimiser below is the global optimum of the family (it uses the exact variance: not available in practice).
    """
    from scipy.optimize import minimize_scalar

    def rv(t):
        return T.exact_relvar(sc, T.exp_tilt_proposal(sc, p, theta=float(t))[0], j, p, F)

    opt = minimize_scalar(rv, bounds=(0.3 * theta_rule, 3.0 * theta_rule), method="bounded", options={"xatol": 1e-8 * theta_rule})
    mults = (0.5, 0.75, 1.0, 1.25, 1.5, 2.0)
    return {"label": "ORACLE diagnostic (exact variance as a function of theta)",
            "rule_theta": float(theta_rule), "rule_relvar": float(rv(theta_rule)),
            "optimal_theta": float(opt.x), "optimal_relvar": float(opt.fun),
            "optimal_over_rule_theta": float(opt.x / theta_rule), "optimizer_evaluations": int(opt.nfev),
            "plain_mc_relvar_theta0": float(rv(0.0)),
            "sensitivity_relvar_at_multiple_of_rule_theta": {str(m): float(rv(m * theta_rule)) for m in mults}}


def peril_scan(sc, p, F, j, thetas_rule):
    """ORACLE diagnostic: best (theta_quake, theta_rain) by exact variance (Nelder-Mead on ln(1 + relvar), which is convex)."""
    from scipy.optimize import minimize
    lq, lr, _, _ = T.peril_losses(sc)
    X = np.stack([lq, lr], axis=1)

    def f(th):
        z = X @ np.asarray(th)
        q = p * np.exp(z - z.max())
        return np.log1p(T.exact_relvar(sc, q / q.sum(), j, p, F))

    opt = minimize(f, np.asarray(thetas_rule), method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-13, "maxiter": 600})
    return {"label": "ORACLE diagnostic (exact variance over the two peril thetas)", "rule_thetas": list(map(float, thetas_rule)),
            "rule_relvar": float(np.expm1(f(thetas_rule))), "optimal_thetas": [float(x) for x in opt.x],
            "optimal_relvar": float(np.expm1(opt.fun)), "optimizer_evaluations": int(opt.nfev)}


def exact_section(name, j, M):
    sc = SCENARIOS[name]
    p, F = annual_distribution(sc), target_functions(sc)
    loss = annual_loss(sc)
    qs, thetas = make_proposals(sc, p)
    props = {"brief": qs["brief"], "loss2": brief_proposal(sc, p, power=2), "tilt": qs["tilt"], "peril": qs["peril"]}
    labels = {k: "practical" for k in props}
    out = {"a_exact": float(exact_targets(sc)[j]), "theta": thetas["tilt"], "peril_thetas": thetas["peril"],
           "mean_annual_loss_under_tilt": float(qs["tilt"] @ loss), "L_max": T.max_term_loss(sc),
           "W_tilt_closed_form": T.tilt_W_closed_form(sc, p, thetas["tilt"]),
           "W_peril_closed_form": T.tilt_W_closed_form_peril(sc, p, thetas["peril"]), "budget_M": M}
    if j == J:
        props["oracle_ce"] = T.oracle_ce_product_proposal(sc, j, p, F)
        labels["oracle_ce"] = "oracle-assisted (KL/cross-entropy-optimal product proposal; a reference point, not a bound)"
        props["oracle_minvar"] = T.oracle_min_variance_product_proposal(sc, j, p, F)
        labels["oracle_minvar"] = "oracle-assisted (variance-minimising i.i.d.-years product proposal; reference for product proposals)"
    out["proposals"] = {}
    for k, q in props.items():
        st = T.exact_is_stats(sc, q, j, p, F)
        out["proposals"][k] = {**st, "label": labels[k], "exact_rel_rmse_at_M": T.classical_rel_rmse(st["relvar"], M)}
    if j == J:
        out["W_closed_over_enumerated"] = out["W_tilt_closed_form"] / out["proposals"]["tilt"]["W"]
        out["W_peril_closed_over_enumerated"] = out["W_peril_closed_form"] / out["proposals"]["peril"]["W"]
    out["snapped"] = {}
    for k in PROPOSALS:
        for delta in (0.5, 0.25, 0.125, 0.0625):
            e = encode(sc, j, props[k], delta, p, F)
            ent = {"W": e["W"], "gain": e["gain"], "L_bits": e["L_bits"], "a_enc": e["a_enc"], "bias_rel": e["bias_rel"]}
            if delta == DELTA:
                st = T.exact_is_stats(sc, e["q"], j, p, F)
                ent.update(relvar_snapped_proposal=st["relvar"], exact_rel_rmse_at_M=T.classical_rel_rmse(st["relvar"], M))
            out["snapped"][f"{k}@delta={delta}"] = ent
    out["theta_scan"] = theta_scan(sc, p, F, j, thetas["tilt"])
    out["peril_scan"] = peril_scan(sc, p, F, j, thetas["peril"])
    return out


# ------------------------------------------------------------------ classical (sampled) section
def classical_cell(sc, p, F, q, j, truth, n, reps, rng, boot_rng, sampler=None):
    sampler = sampler or T.is_estimate
    est = np.empty(reps)
    for i in range(reps):
        est[i] = sampler(n, rng, p, F, q, rows=[j])[0]
    return error_metrics(est, truth, boot_rng)


# ------------------------------------------------------------------ IW-IQAE (emulated) section
def mean_calls(a_enc, rel, alpha, runs, rng, shots=100):
    return sum(iqae(a_enc, rel * a_enc, rng, alpha=alpha, shots=shots)["calls"] for _ in range(runs)) / runs


def calibrate_rel(mean_calls_fn, M, rng, n_grid, runs_coarse, runs_fine, n_bisect, floor=0.002):
    """Choose rel so that the mean IQAE calls over tuning runs is close to M (TUNING seeds only).

    mean_calls_fn(rel, runs, rng) -> mean number of oracle calls over `runs` emulated IQAE runs.
    1. coarse log-grid of rel (decreasing rel -> increasing calls) to bracket M;
    2. bisection in log(rel) inside the bracket with larger tuning samples;
    3. keep the probed rel whose fine estimate of the mean calls is closest to M, then re-estimate the mean at
       that rel with fresh tuning draws (the re-estimate is not biased by the selection).
    The tuning runs (n_grid * runs_coarse + (n_bisect + 1) * runs_fine) are NOT counted in M: they only equalise budgets.
    """
    grid = np.geomspace(0.5, floor, n_grid)
    coarse = np.array([mean_calls_fn(r, runs_coarse, rng) for r in grid])
    above = np.nonzero(coarse >= M)[0]
    idx = max(int(above[0]) if len(above) else len(grid) - 1, 1)
    r_hi, r_lo = float(grid[idx - 1]), float(grid[idx])           # coarse: calls(r_hi) < M <= calls(r_lo)
    probes = []
    for _ in range(n_bisect):
        mid = float(np.sqrt(r_hi * r_lo))
        c = mean_calls_fn(mid, runs_fine, rng)
        probes.append((abs(c - M), mid))
        r_hi, r_lo = (mid, r_lo) if c < M else (r_hi, mid)        # too few calls -> smaller rel
    rel = min(probes)[1] if probes else float(grid[idx])
    c_fin = mean_calls_fn(rel, runs_fine, rng)
    return {"rel": rel, "tuning_mean_calls": c_fin, "tuning_runs_per_cell": n_grid * runs_coarse + (n_bisect + 1) * runs_fine,
            "target_M": M, "tuning_ratio_to_M": c_fin / M, "coarse_grid_points": n_grid, "final_bracket": [r_hi, r_lo],
            "coarse_mean_calls_range": [float(coarse.min()), float(coarse.max())], "tuning_seed_entropy": TUNE_ENTROPY,
            "grid_floor_rel": floor, "budget_not_reached_at_grid_floor": bool(len(above) == 0)}


def iqae_cell(enc, rel, alpha, runs, rng, truth, boot_rng, shots=100):
    a_enc, mult = enc["a_enc"], enc["scale"] * enc["W"]
    est, calls, lo, hi, kmax = (np.empty(runs) for _ in range(5))
    for i in range(runs):
        r = iqae(a_enc, rel * a_enc, rng, alpha=alpha, shots=shots)
        est[i], calls[i], lo[i], hi[i], kmax[i] = r["estimate"] * mult, r["calls"], r["ci"][0] * mult, r["ci"][1] * mult, r["max_k"]
    m = error_metrics(est, truth, boot_rng)
    return {"rel_target": float(rel), "alpha": alpha, "shots_per_round": shots, "runs": runs, "calls": dist_summary(calls),
            "max_k": dist_summary(kmax), "ci_coverage": float(np.mean((lo <= truth) & (truth <= hi))), "metrics": m}


def encode_info(sc, j, q, p, F):
    e = encode(sc, j, q, DELTA, p, F)
    assert abs(e["bias_rel"]) < 1e-9
    return e, {"a_enc": e["a_enc"], "W": e["W"], "gain": e["gain"], "L_bits": e["L_bits"], "scale": e["scale"],
               "bias_rel": e["bias_rel"], "delta": DELTA}


def snapped_relvars(sc, p, F, j, q):
    """Exact relvar of the delta-snapped proposals that the weighted oracle really loads (same q as the IW-IQAE side)."""
    return {k: T.exact_relvar(sc, encode(sc, j, q[k], DELTA, p, F)["q"], j, p, F) for k in PROPOSALS}


def iqae_section(si, name, j, M, cfg, sec_cal, sec_eval, relvars, shots=100, alphas=ALPHAS):
    sc = SCENARIOS[name]
    p, F = annual_distribution(sc), target_functions(sc)
    truth = float(exact_targets(sc)[j])
    q, _ = make_proposals(sc, p)
    relvars_snapped = snapped_relvars(sc, p, F, j, q)
    out = {}
    for pi, prop in enumerate(PROPOSALS):
        enc, info = encode_info(sc, j, q[prop], p, F)
        for ai, alpha in enumerate(alphas):
            cal = calibrate_rel(lambda r, n, g, a=enc["a_enc"], al=alpha: mean_calls(a, r, al, n, g, shots), M,
                                seeded(TUNE_ENTROPY, si, sec_cal, pi, ai),
                                cfg["n_grid"], cfg["tune_coarse"], cfg["tune_fine"], cfg["n_bisect"])
            cell = iqae_cell(enc, cal["rel"], alpha, cfg["quantum_runs"], seeded(EVAL_ENTROPY, si, sec_eval, pi, ai),
                             truth, seeded(EVAL_ENTROPY, si, SEC["boot"], sec_eval, pi, ai), shots)
            nbar = cell["calls"]["mean"]
            cell.update(calibration=cal, encode=info, proposal=prop, budget_M=M, mean_calls_over_M=nbar / M,
                        classical_exact_rel_rmse_at_realized_calls={k: T.classical_rel_rmse(relvars[k], nbar) for k in relvars},
                        classical_exact_rel_rmse_at_realized_calls_snapped_proposal={k: T.classical_rel_rmse(relvars_snapped[k], nbar) for k in relvars_snapped},
                        label=IQAE_LABEL, eval_seed=f"SeedSequence([{EVAL_ENTROPY}, {si}, {sec_eval}, {pi}, {ai}])")
            out[f"{prop}|alpha={alpha:g}"] = cell
    return out


# ------------------------------------------------------------------ answer-free stopping rule
def _adaptive_runner(enc, alpha):
    """Return run(rel, rng) -> one iqae_adaptive result. The exact amplitude is used only to emulate the shots."""
    mult = enc["scale"] * enc["W"]
    phi = float(np.arcsin(np.sqrt(enc["a_enc"])))
    abs_amp = ABS_TARGET / mult

    def p1(k):
        return float(np.sin((2 * k + 1) * phi) ** 2)

    return (lambda rel, rng: iqae_adaptive(p1, rel, abs_amp, rng, alpha=alpha)), mult


def run_adaptive(cfg, name):
    """IQAE that stops on max(rel * lower_bound, floor) (jointloss.iqae.iqae_adaptive), so the stopping threshold
    never uses the exact amplitude. rel is again calibrated on tuning seeds so that mean calls ~ M."""
    si = NAMES.index(name)
    sc = SCENARIOS[name]
    p, F = annual_distribution(sc), target_functions(sc)
    truth = float(exact_targets(sc)[J])
    M = published_v2(name)["budget"]
    q, _ = make_proposals(sc, p)
    out = {"note": "stopping rule max(rel * interval lower bound, absolute floor); no use of the exact amplitude in the stopping threshold",
           "abs_target_probability_units": ABS_TARGET, "budget_M": M, "cells": {}}
    for pi, prop in enumerate(PROPOSALS):
        enc, _ = encode_info(sc, J, q[prop], p, F)
        for ai, alpha in enumerate(ALPHAS):
            run, mult = _adaptive_runner(enc, alpha)

            def mean_fn(rel, runs, rng, run=run):
                return sum(run(rel, rng)["calls"] for _ in range(runs)) / runs

            cal = calibrate_rel(mean_fn, M, seeded(TUNE_ENTROPY, si, SEC["adaptive_calib"], pi, ai),
                                cfg["n_grid"], cfg["tune_coarse"], cfg["tune_fine"], cfg["n_bisect"])
            rng = seeded(EVAL_ENTROPY, si, SEC["adaptive_eval"], pi, ai)
            runs = cfg["quantum_runs"]
            est, calls, lo, hi = (np.empty(runs) for _ in range(4))
            for i in range(runs):
                r = run(cal["rel"], rng)
                est[i], calls[i], lo[i], hi[i] = r["estimate"] * mult, r["calls"], r["ci"][0] * mult, r["ci"][1] * mult
            m = error_metrics(est, truth, seeded(EVAL_ENTROPY, si, SEC["boot"], SEC["adaptive_eval"], pi, ai))
            out["cells"][f"{prop}|alpha={alpha:g}"] = {
                "rel_target": cal["rel"], "alpha": alpha, "runs": runs, "calls": dist_summary(calls), "metrics": m,
                "ci_coverage": float(np.mean((lo <= truth) & (truth <= hi))), "calibration": cal, "proposal": prop,
                "budget_M": M, "mean_calls_over_M": float(calls.mean()) / M,
                "label": "practical (answer-free stopping rule; ideal emulation)",
                "eval_seed": f"SeedSequence([{EVAL_ENTROPY}, {si}, {SEC['adaptive_eval']}, {pi}, {ai}])"}
    return out


# ------------------------------------------------------------------ IQAE settings sensitivity (adb-base)
def run_settings(cfg):
    """Sensitivity of the IW-IQAE rows to the IQAE settings the repo does not tune (confidence alpha, shots per round); adb-base."""
    name, si = "adb-base", NAMES.index("adb-base")
    sc = SCENARIOS[name]
    p, F = annual_distribution(sc), target_functions(sc)
    truth = float(exact_targets(sc)[J])
    M = published_v2(name)["budget"]
    q, _ = make_proposals(sc, p)
    out = {"note": "alpha / shots per round other than the repo defaults; mean calls calibrated to M as in the main rows", "budget_M": M, "cells": {}}
    for pi, prop in enumerate(PROPOSALS):
        enc, info = encode_info(sc, J, q[prop], p, F)
        for ci, (alpha, shots) in enumerate(SETTINGS):
            cal = calibrate_rel(lambda r, n, g, a=enc["a_enc"], al=alpha, sh=shots: mean_calls(a, r, al, n, g, sh), M,
                                seeded(TUNE_ENTROPY, si, SEC["settings_calib"], pi, ci),
                                cfg["n_grid"], cfg["tune_coarse"], cfg["tune_fine"], cfg["n_bisect"])
            cell = iqae_cell(enc, cal["rel"], alpha, cfg["quantum_runs"], seeded(EVAL_ENTROPY, si, SEC["settings_eval"], pi, ci), truth,
                             seeded(EVAL_ENTROPY, si, SEC["boot"], SEC["settings_eval"], pi, ci), shots)
            cell.update(calibration=cal, encode=info, proposal=prop, budget_M=M, mean_calls_over_M=cell["calls"]["mean"] / M,
                        label=IQAE_LABEL, eval_seed=f"SeedSequence([{EVAL_ENTROPY}, {si}, {SEC['settings_eval']}, {pi}, {ci}])")
            out["cells"][f"{prop}|alpha={alpha:g}|shots={shots}"] = cell
    return out


def run_settings_all(cfg, name):
    """Risk-free alternative settings (alpha stays 1e-6; fewer shots per round), all four proposals, declared before the run.
    The coarse grid of rel reaches down to SETTINGS_FLOOR because fewer shots per round need a smaller rel to spend M calls."""
    si = NAMES.index(name)
    sc = SCENARIOS[name]
    p, F = annual_distribution(sc), target_functions(sc)
    truth = float(exact_targets(sc)[J])
    M = published_v2(name)["budget"]
    q, _ = make_proposals(sc, p)
    out = {"note": "alpha = 1e-6 with fewer shots per round than the repo default (100); settings declared before the run, not selected from its results",
           "budget_M": M, "cells": {}}
    for pi, prop in enumerate(PROPOSALS):
        enc, info = encode_info(sc, J, q[prop], p, F)
        for ci, (alpha, shots) in enumerate(SETTINGS_ALL):
            cal = calibrate_rel(lambda r, n, g, a=enc["a_enc"], al=alpha, sh=shots: mean_calls(a, r, al, n, g, sh), M,
                                seeded(TUNE_ENTROPY, si, SEC["settings_all_calib"], pi, ci),
                                cfg["n_grid"], cfg["tune_coarse"], cfg["tune_fine"], cfg["n_bisect"], floor=SETTINGS_FLOOR)
            cell = iqae_cell(enc, cal["rel"], alpha, cfg["quantum_runs"], seeded(EVAL_ENTROPY, si, SEC["settings_all_eval"], pi, ci), truth,
                             seeded(EVAL_ENTROPY, si, SEC["boot"], SEC["settings_all_eval"], pi, ci), shots)
            cell.update(calibration=cal, encode=info, proposal=prop, budget_M=M, mean_calls_over_M=cell["calls"]["mean"] / M,
                        label=IQAE_LABEL, eval_seed=f"SeedSequence([{EVAL_ENTROPY}, {si}, {SEC['settings_all_eval']}, {pi}, {ci}])")
            out["cells"][f"{prop}|alpha={alpha:g}|shots={shots}"] = cell
    return out


def ordering_orders(sc):
    lq, lr, _, _ = T.peril_losses(sc)
    return {"lexicographic": None, "loss-sorted": np.argsort(annual_loss(sc), kind="stable"),
            "rain-major": np.lexsort((lq, lr)), "quake-major": np.lexsort((lr, lq))}


def run_ordering(cfg, name):
    """Sensitivity of the scrambled-Sobol baseline to the (arbitrary) state order of the inverse CDF: the same scramble seed is used for
    every order (common random numbers), proposals brief and peril tilt, 'classical_reps' replications at the budget M."""
    si = NAMES.index(name)
    sc = SCENARIOS[name]
    p, F = annual_distribution(sc), target_functions(sc)
    truth = float(exact_targets(sc)[J])
    M = published_v2(name)["budget"]
    q, _ = make_proposals(sc, p)
    out = {"budget_M": M, "orders": {}}
    for prop in ("brief", "peril"):
        for oname, order in ordering_orders(sc).items():
            def sampler(n, rng, p_, F_, q_, rows=None, order=order):
                return T.sobol_is_estimate(n, rng, p_, F_, q_, rows=rows, order=order)
            pi = PROPOSALS.index(prop)
            m = classical_cell(sc, p, F, q[prop], J, truth, M, cfg["classical_reps"], seeded(EVAL_ENTROPY, si, SEC["ordering"], pi),
                               seeded(EVAL_ENTROPY, si, SEC["boot"], SEC["ordering"], pi), sampler=sampler)
            m.update(n_paths=M, label="practical (Sobol importance sampling; the state order of the inverse CDF is the only change)")
            out["orders"][f"{prop}|{oname}"] = m
    return out


# ------------------------------------------------------------------ per-scenario task
def run_scenario(name, cfg):
    t_start = time.time()
    si = NAMES.index(name)
    sc = SCENARIOS[name]
    p, F = annual_distribution(sc), target_functions(sc)
    truth = float(exact_targets(sc)[J])
    pub = published_v2(name)
    M = pub["budget"]
    res = {"published_v2": pub, "exact": exact_section(name, J, M)}
    relvars = {k: res["exact"]["proposals"][k]["relvar"] for k in PROPOSALS}
    q, _ = make_proposals(sc, p)
    cl, qm = {}, {}
    for pi, key in enumerate(PROPOSALS):
        sec = SEC["cl_" + key]
        m = classical_cell(sc, p, F, q[key], J, truth, M, cfg["classical_reps"], seeded(EVAL_ENTROPY, si, sec),
                           seeded(EVAL_ENTROPY, si, SEC["boot"], sec))
        m.update(n_paths=M, exact_rel_rmse_at_M=res["exact"]["proposals"][key]["exact_rel_rmse_at_M"],
                 label="practical (i.i.d. importance sampling)", eval_seed=f"SeedSequence([{EVAL_ENTROPY}, {si}, {sec}])")
        cl[key] = m
        sec = SEC["qmc_loss2"] if key == "loss2" else SEC["qmc"] + pi
        m = classical_cell(sc, p, F, q[key], J, truth, M, cfg["classical_reps"], seeded(EVAL_ENTROPY, si, sec),
                           seeded(EVAL_ENTROPY, si, SEC["boot"], sec), sampler=T.sobol_is_estimate)
        m.update(n_paths=M, label="practical (importance sampling with one scrambled Sobol sequence of exactly M points)",
                 eval_seed=f"SeedSequence([{EVAL_ENTROPY}, {si}, {sec}])")
        qm[key] = m
    res["classical_sampled"], res["classical_qmc"] = cl, qm
    res["iw_iqae"] = iqae_section(si, name, J, M, cfg, SEC["calib"], SEC["iqae"], relvars)
    if name == "adb-base":
        res["failure_study"] = failure_study(si, res, cfg)
    res["task_seconds"] = time.time() - t_start
    return res


def failure_study(si, res, cfg):
    """Many more runs of the calibrated adb-base configurations: rate of gross errors and RMSE spread over blocks."""
    sc = SCENARIOS["adb-base"]
    p, F = annual_distribution(sc), target_functions(sc)
    truth = float(exact_targets(sc)[J])
    q, _ = make_proposals(sc, p)
    out = {}
    for pi, prop in enumerate(PROPOSALS):
        enc, _ = encode_info(sc, J, q[prop], p, F)
        for ai, alpha in enumerate(ALPHAS):
            rel = res["iw_iqae"][f"{prop}|alpha={alpha:g}"]["calibration"]["rel"]
            rng = seeded(EVAL_ENTROPY, si, SEC["failure"], pi, ai)
            a_enc, mult = enc["a_enc"], enc["scale"] * enc["W"]
            runs = cfg["failure_runs"]
            est, calls = np.empty(runs), np.empty(runs)
            for i in range(runs):
                r = iqae(a_enc, rel * a_enc, rng, alpha=alpha)
                est[i], calls[i] = r["estimate"] * mult, r["calls"]
            e = np.abs(est - truth) / truth
            blk = cfg["block"]
            nb = runs // blk
            block_rmse = np.sqrt((e[:nb * blk].reshape(nb, blk) ** 2).mean(axis=1))
            ks = {f"n_err_gt_{int(round(t * 100))}pct": int((e > t).sum()) for t in (0.05, 0.1, 0.25, 0.5, 1.0)}
            out[f"{prop}|alpha={alpha:g}"] = {
                "rel_target": rel, "runs": runs, "calls_mean": float(calls.mean()), "rel_rmse_all_runs": float(np.sqrt((e ** 2).mean())),
                "median_abs_rel_err": float(np.median(e)), "p95_abs_rel_err": float(np.quantile(e, 0.95)),
                "p99_abs_rel_err": float(np.quantile(e, 0.99)), "worst_abs_rel_err": float(e.max()),
                **ks, "rate_err_gt_50pct": ks["n_err_gt_50pct"] / runs,
                "rate_err_gt_50pct_ci95": clopper_pearson(ks["n_err_gt_50pct"], runs),
                "block_size": blk, "blocks": nb,
                "block_rel_rmse_quantiles": {str(k): float(np.quantile(block_rmse, k)) for k in (0.0, 0.05, 0.5, 0.95, 1.0)},
                "share_of_blocks_with_rmse_above_2x_block_median": float((block_rmse > 2 * np.median(block_rmse)).mean()),
                "label": IQAE_LABEL, "eval_seed": f"SeedSequence([{EVAL_ENTROPY}, {si}, {SEC['failure']}, {pi}, {ai}])"}
    return out


# ------------------------------------------------------------------ sweep tasks (query complexity), adb-base
def run_sweep(cfg, pi):
    """IW-IQAE accuracy versus calls for one proposal (pi indexes PROPOSALS), both alphas, all precision targets."""
    name, si = "adb-base", NAMES.index("adb-base")
    sc = SCENARIOS[name]
    p, F = annual_distribution(sc), target_functions(sc)
    truth = float(exact_targets(sc)[J])
    q, _ = make_proposals(sc, p)
    relvars = {k: T.exact_relvar(sc, q[k], J, p, F) for k in q}
    prop = PROPOSALS[pi]
    enc, info = encode_info(sc, J, q[prop], p, F)
    cells = []
    for ai, alpha in enumerate(ALPHAS):
        for ri, rel in enumerate(cfg["sweep_rel"]):
            rng = seeded(EVAL_ENTROPY, si, SEC["sweep"], pi, ai, ri)
            c = iqae_cell(enc, rel, alpha, cfg["sweep_runs"], rng, truth, seeded(EVAL_ENTROPY, si, SEC["boot"], SEC["sweep"], pi, ai, ri))
            nbar = c["calls"]["mean"]
            c.update(proposal=prop, classical_exact_rel_rmse_at_realized_calls={k: T.classical_rel_rmse(relvars[k], nbar) for k in relvars},
                     label=IQAE_LABEL, eval_seed=f"SeedSequence([{EVAL_ENTROPY}, {si}, {SEC['sweep']}, {pi}, {ai}, {ri}])")
            cells.append(c)
    return {"scenario": name, "proposal": prop, "runs_per_cell": cfg["sweep_runs"], "rel_grid": list(cfg["sweep_rel"]), "cells": cells,
            "classical_relvar": relvars}


def run_qmc_sweep(cfg):
    """RMSE of importance sampling with one scrambled Sobol sequence versus the number of paths n (adb-base)."""
    name, si = "adb-base", NAMES.index("adb-base")
    sc = SCENARIOS[name]
    p, F = annual_distribution(sc), target_functions(sc)
    truth = float(exact_targets(sc)[J])
    q, _ = make_proposals(sc, p)
    out = {"scenario": name, "sizes": list(cfg["qmc_sizes"]), "replications": list(cfg["qmc_reps"]), "proposals": {}}
    for pi, prop in enumerate(PROPOSALS):
        rows = []
        for ni, (n, reps) in enumerate(zip(cfg["qmc_sizes"], cfg["qmc_reps"])):
            m = classical_cell(sc, p, F, q[prop], J, truth, n, reps, seeded(EVAL_ENTROPY, si, SEC["qmc_sweep"], pi, ni),
                               seeded(EVAL_ENTROPY, si, SEC["boot"], SEC["qmc_sweep"], pi, ni), sampler=T.sobol_is_estimate)
            m.update(n_paths=n, label="practical (importance sampling with one scrambled Sobol sequence of n points)",
                     eval_seed=f"SeedSequence([{EVAL_ENTROPY}, {si}, {SEC['qmc_sweep']}, {pi}, {ni}])")
            rows.append(m)
        ns = np.array(cfg["qmc_sizes"], dtype=float)
        rm = np.array([r["rel_rmse"] for r in rows])
        slope = float(np.polyfit(np.log(ns), np.log(rm), 1)[0])
        out["proposals"][prop] = {"cells": rows, "loglog_slope": slope}
    return out


# ------------------------------------------------------------------ extra targets (adb-base, secondary)
def run_extras(cfg):
    name, si = "adb-base", NAMES.index("adb-base")
    sc = SCENARIOS[name]
    p, F = annual_distribution(sc), target_functions(sc)
    q, thetas = make_proposals(sc, p)
    qx = dict(q)                                           # brief, tilt, peril, loss2 (the v2 loss^2 importance sampler)
    out = {"note": "Secondary. The tilts (theta from the cap/3 rules) were designed for the both-exhausted event only. "
                   "I.i.d. classical numbers are exact sqrt(relvar/M); Sobol numbers are sampled.", "targets": {}}
    for j in (0, 1, 2, 3):
        tname = TARGETS[j]
        M = published_v2(name, tname)["budget"]
        sec = {"published_v2": published_v2(name, tname), "budget_M": M}
        sec["exact"] = {k: {**T.exact_is_stats(sc, qx[k], j, p, F), "label": "practical"} for k in qx}
        for k in qx:
            sec["exact"][k]["exact_rel_rmse_at_M"] = T.classical_rel_rmse(sec["exact"][k]["relvar"], M)
        truth_j = float(exact_targets(sc)[j])
        sec["sobol_sampled"] = {}
        for pi, k in enumerate(PROPOSALS):                 # the strongest-classical principle applies to the secondary targets too
            m = classical_cell(sc, p, F, q[k], j, truth_j, M, cfg["classical_reps"], seeded(EVAL_ENTROPY, si, SEC["extra_qmc"], j, pi),
                               seeded(EVAL_ENTROPY, si, SEC["boot"], SEC["extra_qmc"], j, pi), sampler=T.sobol_is_estimate)
            m.update(n_paths=M, label="practical (importance sampling with one scrambled Sobol sequence of exactly M points)",
                     eval_seed=f"SeedSequence([{EVAL_ENTROPY}, {si}, {SEC['extra_qmc']}, {j}, {pi}])")
            sec["sobol_sampled"][k] = m
        if j in (2, 3):
            sec["theta_scan"] = theta_scan(sc, p, F, j, thetas["tilt"])
            relvars = {k: sec["exact"][k]["relvar"] for k in PROPOSALS}
            sec["iw_iqae"] = iqae_section(si, name, j, M, cfg, SEC["extra_calib"] * 10 + j, SEC["extra_iqae"] * 10 + j, relvars)
        out["targets"][tname] = sec
    return out


# ------------------------------------------------------------------ quiet wall-clock pass
def timing_pass(cfg):
    out = {"note": "single process; other processes on the machine were not controlled, so treat as indicative; one-row estimate at the repo "
                   "budget M; proposal construction timed separately",
           "estimates_timed": cfg["timing_reps"], "per_scenario": {}}
    for name in NAMES:
        sc = SCENARIOS[name]
        p, F = annual_distribution(sc), target_functions(sc)
        M = published_v2(name)["budget"]
        row = {"budget_M": M}
        ts = []
        for _ in range(cfg["timing_reps"] + 1):
            t0 = time.perf_counter()
            exact_targets(sc)
            ts.append((time.perf_counter() - t0) * 1e3)
        ts = ts[1:]                                                  # the first call warms the caches
        row["exact_solver_ms_all_five_targets"] = {"mean": float(np.mean(ts)), "median": float(np.median(ts)), "p95": float(np.percentile(ts, 95))}
        t0 = time.perf_counter()
        for _ in range(20):
            T.exp_tilt_proposal(sc, p)
        row["tilt_proposal_construction_ms"] = (time.perf_counter() - t0) / 20 * 1e3
        t0 = time.perf_counter()
        for _ in range(20):
            T.exp_tilt_peril_proposal(sc, p)
        row["peril_proposal_construction_ms"] = (time.perf_counter() - t0) / 20 * 1e3
        q, _ = make_proposals(sc, p)
        for key in PROPOSALS:
            for kind, fn in (("is", T.is_estimate), ("qmc", T.sobol_is_estimate)):
                rng = seeded(EVAL_ENTROPY, NAMES.index(name), SEC["boot"], 99)
                fn(M, rng, p, F, q[key], rows=[J])                       # warm-up
                ts = []
                for _ in range(cfg["timing_reps"]):
                    t0 = time.perf_counter()
                    fn(M, rng, p, F, q[key], rows=[J])
                    ts.append((time.perf_counter() - t0) * 1e3)
                row[f"{key}_{kind}_ms_per_estimate"] = {"mean": float(np.mean(ts)), "median": float(np.median(ts)), "p95": float(np.percentile(ts, 95))}
        out["per_scenario"][name] = row
    return out


# ------------------------------------------------------------------ derived quantities (single source for md and doc)
def derive(res):
    """Ratios and the 'strongest practical classical sampler' computed from the measured cells (single source for md and doc).

    Ratios are classical RMSE / IW-IQAE RMSE (> 1: IW-IQAE is more accurate). 'cross' holds the full matrix of
    (IW-IQAE proposal) x (classical sampler): i.i.d. columns are the exact sqrt(relvar/n) of the delta-snapped proposal at the
    cell's realized mean calls; Sobol columns are sampled RMSEs at exactly M paths (unsnapped proposal). '*_ci' intervals combine
    the two 95% bootstrap intervals (lower/upper, a conservative interval for the ratio, not a probability statement).
    """
    S = res["scenarios"]
    d = {"strongest_classical": {}, "ratios": {}, "cross": {}, "qmc_n_needed": {}}
    for n in NAMES:
        cl, qm = S[n]["classical_sampled"], S[n]["classical_qmc"]
        cands = {f"{PROP_NAME[k]} IS (i.i.d.)": cl[k] for k in PROPOSALS}
        cands.update({f"{PROP_NAME[k]} IS (scrambled Sobol)": qm[k] for k in PROPOSALS})
        best = min(cands, key=lambda c: cands[c]["rel_rmse"])
        d["strongest_classical"][n] = {"name": best, "rel_rmse": cands[best]["rel_rmse"],
                                       "rel_rmse_ci95_bootstrap": cands[best]["rel_rmse_ci95_bootstrap"],
                                       "median_abs_rel_err": cands[best]["median_abs_rel_err"]}
        for al in ("0.05", "1e-06"):
            for k in PROPOSALS:
                c = S[n]["iw_iqae"][f"{k}|alpha={al}"]
                m = c["metrics"]
                iw, iwm = m["rel_rmse"], m["median_abs_rel_err"]
                iw_lo, iw_hi = m["rel_rmse_ci95_bootstrap"]
                snapped = c["classical_exact_rel_rmse_at_realized_calls_snapped_proposal"]
                d["ratios"][f"{n}|{al}|{k}"] = {
                    "same_proposal_iid_exact_snapped": snapped[k] / iw,
                    "same_proposal_qmc_at_M": qm[k]["rel_rmse"] / iw,
                    "same_proposal_qmc_at_M_ci": [qm[k]["rel_rmse_ci95_bootstrap"][0] / iw_hi, qm[k]["rel_rmse_ci95_bootstrap"][1] / iw_lo],
                    "strongest_classical_at_M": cands[best]["rel_rmse"] / iw,
                    "strongest_classical_at_M_ci": [cands[best]["rel_rmse_ci95_bootstrap"][0] / iw_hi, cands[best]["rel_rmse_ci95_bootstrap"][1] / iw_lo],
                    "same_proposal_qmc_median": qm[k]["median_abs_rel_err"] / iwm,
                    "same_proposal_iid_median": cl[k]["median_abs_rel_err"] / iwm,
                    "strongest_classical_median": cands[best]["median_abs_rel_err"] / iwm}
                d["cross"][f"{n}|{al}|{k}"] = {
                    "iid": {kc: snapped[kc] / iw for kc in PROPOSALS}, "qmc": {kc: qm[kc]["rel_rmse"] / iw for kc in PROPOSALS},
                    "iid_median": {kc: cl[kc]["median_abs_rel_err"] / iwm for kc in PROPOSALS},
                    "qmc_median": {kc: qm[kc]["median_abs_rel_err"] / iwm for kc in PROPOSALS}}
    qs = res["qmc_sweep_adb_base"]["proposals"]
    ns = np.array(res["qmc_sweep_adb_base"]["sizes"], dtype=float)
    for k in PROPOSALS:
        rm = np.array([c["rel_rmse"] for c in qs[k]["cells"]])
        row = {}
        for eps in (0.05, 0.02, 0.01, 0.005, 0.002):
            if rm.min() <= eps <= rm.max():
                i = int(np.nonzero(rm[:-1] >= eps)[0][-1]) if (rm[:-1] >= eps).any() else 0
                x = np.interp(np.log(eps), [np.log(rm[i + 1]), np.log(rm[i])], [np.log(ns[i + 1]), np.log(ns[i])])
                row[str(eps)] = float(np.exp(x))
            else:
                row[str(eps)] = None
        d["qmc_n_needed"][k] = row
    return d


# ------------------------------------------------------------------ driver
def worker(args):
    kind, payload, cfg = args
    if kind == "scenario":
        return kind, payload, run_scenario(payload, cfg)
    if kind == "sweep":
        return kind, payload, run_sweep(cfg, payload)
    if kind == "extras":
        return kind, payload, run_extras(cfg)
    if kind == "adaptive":
        return kind, payload, run_adaptive(cfg, payload)
    if kind == "settings":
        return kind, payload, run_settings(cfg)
    if kind == "settings_all":
        return kind, payload, run_settings_all(cfg, payload)
    if kind == "ordering":
        return kind, payload, run_ordering(cfg, payload)
    if kind == "qmc_sweep":
        return kind, payload, run_qmc_sweep(cfg)
    raise ValueError(kind)


def git_info():
    def run(*a):
        return subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True).stdout.rstrip("\n")
    try:
        dirty = [l[3:] for l in run("status", "--porcelain").splitlines() if "classical_extension" not in l]
        return {"commit": run("rev-parse", "HEAD").strip(), "branch": run("rev-parse", "--abbrev-ref", "HEAD").strip(),
                "dirty_paths_outside_results": dirty}
    except OSError as exc:                                          # git not on PATH: do not lose a 25-minute run over metadata
        return {"commit": "unknown", "branch": "unknown", "dirty_paths_outside_results": [], "error": str(exc)}


def build_cfg(args):
    if args.quick:
        return dict(classical_reps=40, quantum_runs=300, sweep_runs=300, failure_runs=3000, block=300, n_grid=15, tune_coarse=40,
                    tune_fine=100, n_bisect=4, timing_reps=10, sweep_rel=(0.1, 0.03), extras=True,
                    qmc_sizes=(1024, 4096, 16384), qmc_reps=(40, 40, 40))
    return dict(classical_reps=args.classical_reps, quantum_runs=args.quantum_runs, sweep_runs=args.sweep_runs,
                failure_runs=args.failure_runs, block=300, n_grid=41, tune_coarse=300, tune_fine=1500, n_bisect=12,
                timing_reps=100, sweep_rel=SWEEP_REL, extras=not args.no_extras,
                qmc_sizes=QMC_SWEEP_N, qmc_reps=(1000, 1000, 800, 500, 300, 200))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--quick", action="store_true", help="tiny replication counts (smoke test); writes to a *_quick file name")
    ap.add_argument("--classical-reps", type=int, default=2000)
    ap.add_argument("--quantum-runs", type=int, default=20000)
    ap.add_argument("--sweep-runs", type=int, default=20000)
    ap.add_argument("--failure-runs", type=int, default=100000)
    ap.add_argument("--no-extras", action="store_true")
    ap.add_argument("--workers", type=int, default=min(12, os.cpu_count() or 1))
    ap.add_argument("--out-dir", default=str(OUT_DIR))
    ap.add_argument("--timing-only", action="store_true",
                    help="re-measure only the classical wall-clock (run on an idle machine) and rewrite the json/md")
    ap.add_argument("--render-only", action="store_true", help="re-render the md from the existing json")
    args = ap.parse_args()
    git = git_info()                                                # at the start: a failure here must not cost the whole run
    cfg = build_cfg(args)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = "tilt_benchmark_quick" if args.quick else "tilt_benchmark"

    if args.timing_only or args.render_only:
        res = json.load(open(out_dir / f"{stem}.json"))
        if args.timing_only:
            res["classical_wall_clock"] = timing_pass(cfg)
        res["derived"] = derive(res)
        with open(out_dir / f"{stem}.json", "w") as f:
            json.dump(res, f, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
        (out_dir / f"{stem}.md").write_text(render_markdown(res), encoding="utf-8")
        print("rewrote", out_dir / f"{stem}.md")
        return

    tasks = [("scenario", n, cfg) for n in NAMES] + [("sweep", pi, cfg) for pi in range(len(PROPOSALS))] + \
            [("adaptive", n, cfg) for n in NAMES] + [("settings", None, cfg), ("qmc_sweep", None, cfg)] + \
            [("settings_all", n, cfg) for n in NAMES] + [("ordering", n, cfg) for n in NAMES]
    if cfg["extras"]:
        tasks.append(("extras", None, cfg))
    heavy = {"adb-base": 0, "sweep": 1, "settings": 2}
    tasks.sort(key=lambda t: heavy.get(t[1] if t[0] == "scenario" else t[0], 3))      # heavy tasks first (stable sort)
    t0 = time.time()
    results = {}
    if args.workers > 1:
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            for kind, payload, r in ex.map(worker, tasks):
                results[(kind, payload)] = r
                print(f"[{time.time() - t0:7.1f}s] done {kind} {payload if payload is not None else ''}", flush=True)
    else:
        for t in tasks:
            kind, payload, r = worker(t)
            results[(kind, payload)] = r
            print(f"[{time.time() - t0:7.1f}s] done {kind} {payload if payload is not None else ''}", flush=True)
    timing = timing_pass(cfg)
    print(f"[{time.time() - t0:7.1f}s] done timing pass", flush=True)

    sweep_cells = [c for pi in range(len(PROPOSALS)) for c in results[("sweep", pi)]["cells"]]
    sweep = {**results[("sweep", 0)], "proposal": "all", "cells": sweep_cells}
    res = {
        "meta": {
            "title": "Exponential-tilt importance sampling vs IW-IQAE: equal-query-budget benchmark (ideal emulation)",
            "generated_with": "Claude Code (Sonnet 5.5, Stage 1)", "script": "analysis/benchmark_tilt.py",
            "quick_mode": bool(args.quick), "git": git, "python": platform.python_version(), "numpy": np.__version__,
            "scipy": scipy.__version__, "platform": platform.platform(), "cpu_count": os.cpu_count(), "workers": args.workers,
            "config": {k: (list(v) if isinstance(v, tuple) else v) for k, v in cfg.items()},
            "target": TARGETS[J], "delta": DELTA, "iqae_shots_per_round_default": 100, "alphas": list(ALPHAS), "proposals": list(PROPOSALS),
            "settings_sensitivity_adb_base": [list(s) for s in SETTINGS], "settings_all_scenarios": [list(s) for s in SETTINGS_ALL],
            "settings_grid_floor_rel": SETTINGS_FLOOR, "sobol_state_orders": list(ORDERINGS),
            "seeds": {"tuning_entropy": TUNE_ENTROPY, "evaluation_entropy": EVAL_ENTROPY,
                      "scheme": "numpy.random.SeedSequence([ENTROPY, scenario_index, section, ...]); sections: " + json.dumps(SEC),
                      "scenario_index": {n: i for i, n in enumerate(NAMES)}},
            "query_accounting": {"classical": "one query = one sampled 3-year path",
                                 "quantum": "one query = one application of the state-preparation oracle A; a shot at Grover power k costs 2k+1 (jointloss/iqae.py)"},
            "labels": {"practical": "uses only information available without the answer",
                       "practical*": IQAE_LABEL,
                       "oracle-assisted": "uses the exact answer or exact conditional law; a reference point, never a headline result"},
            "elapsed_seconds_wall": time.time() - t0},
        "scenarios": {n: results[("scenario", n)] for n in NAMES},
        "sweep_adb_base": sweep,
        "qmc_sweep_adb_base": results[("qmc_sweep", None)],
        "answer_free_stopping": {n: results[("adaptive", n)] for n in NAMES},
        "iqae_settings_adb_base": results[("settings", None)],
        "iqae_settings_all": {n: results[("settings_all", n)] for n in NAMES},
        "sobol_state_order": {n: results[("ordering", n)] for n in NAMES},
        "classical_wall_clock": timing,
    }
    if cfg["extras"]:
        res["extra_targets_adb_base"] = results[("extras", None)]
    res["derived"] = derive(res)
    with open(out_dir / f"{stem}.json", "w") as f:
        json.dump(res, f, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    (out_dir / f"{stem}.md").write_text(render_markdown(res), encoding="utf-8")
    print(f"wrote {out_dir / (stem + '.json')} and {stem}.md  ({time.time() - t0:.0f} s)")


# ------------------------------------------------------------------ markdown report
def f4(x):
    return "n/a" if x is None else (f"{x:.4f}" if abs(x) < 0.1 else f"{x:.3f}")


def pct_ci(m):
    lo, hi = m["rel_rmse_ci95_bootstrap"]
    return f"{f4(m['rel_rmse'])} [{f4(lo)}, {f4(hi)}]"


def table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def up(x, nd=0):
    """percentage rounded UP, so that 'within X%' statements never understate"""
    f = 10 ** nd
    return f"{np.ceil(100 * x * f - 1e-9) / f:.{nd}f}%"


def render_markdown(res):
    md, S, meta, D = [], res["scenarios"], res["meta"], res["derived"]
    cfg, g = meta["config"], meta["git"]
    PR = PROPOSALS
    ALS = ("0.05", "1e-06")
    nm = PROP_NAME
    n_run = cfg["quantum_runs"]
    dev_calls = max(abs(c["mean_calls_over_M"] - 1) for n in NAMES for c in S[n]["iw_iqae"].values())
    snap_dev = max(abs(np.sqrt(S[n]["exact"]["snapped"][f"{k}@delta=0.25"]["relvar_snapped_proposal"] / S[n]["exact"]["proposals"][k]["relvar"]) - 1)
                   for n in NAMES for k in PR)
    md.append("# Exponential-tilt importance sampling vs IW-IQAE: equal-query-budget benchmark\n")
    md.append("Generated by `analysis/benchmark_tilt.py` (Claude Code, Sonnet 5.5, Stage 1). **Quantum numbers are ideal "
              "(noiseless) measurement-statistics emulation, not hardware.** Target: both bonds exhausted. One classical query = "
              "one sampled 3-year path; one quantum query = one application of the oracle A (`shots*(2k+1)` per round, as in "
              "`jointloss/iqae.py`). Relative errors are `(estimate - exact)/exact`.\n")
    md.append("Proposals (all practical: model definition only, no sampling, no knowledge of the answer): **brief** = the brief's "
              "half-true/half-loss-tilted law; **tilt** = single-theta exponential tilt with E_q[loss] = L_max/3 (the specified baseline); "
              "**peril tilt** = the same rule per peril (extension): E_q[quake loss] = L_quake/3 and E_q[rain loss] = L_rain/3; "
              "**loss^2** = the v2 loss^2-tilted sampler (0.5 p + 0.5 normalised p*loss^2), the only weighted oracle that has been built and costed. "
              "Classical estimators: **i.i.d.** importance sampling and **scrambled Sobol** importance sampling (one scrambled sequence of exactly M points).\n")
    md.append(f"* Commit `{g['commit'][:10]}` on `{g['branch']}`; python {meta['python']}, numpy {meta['numpy']}, scipy {meta['scipy']}"
              f"{' (quick/smoke-test mode)' if meta['quick_mode'] else ''}.")
    md.append(f"* Replications: classical {cfg['classical_reps']} per cell; IW-IQAE {n_run} runs per cell "
              f"(tuning: {cfg['tune_coarse']}-run coarse grid of {cfg['n_grid']} points, then {cfg['n_bisect']} bisection steps of "
              f"{cfg['tune_fine']} runs, not counted in M); sweep {cfg['sweep_runs']} runs per cell; failure study {cfg['failure_runs']} runs per configuration.")
    md.append(f"* Seeds: tuning `SeedSequence([{meta['seeds']['tuning_entropy']}, scenario, ...])`, evaluation "
              f"`SeedSequence([{meta['seeds']['evaluation_entropy']}, scenario, section, ...])` (separate streams; sections in the JSON).")
    md.append("* Labels: **practical** = uses only information available without the answer; **oracle-assisted** = uses the exact answer or "
              "exact conditional law (a reference point, never a headline). **practical\\*** (IW-IQAE rows) = the stopping threshold "
              "`eps = rel x exact encoded amplitude`, with `rel` calibrated on tuning seeds so that mean calls are close to M (as in "
              "`run_benchmarks_v2.py`); section 10 repeats every cell with an answer-free stopping rule.\n")

    # --- exact quantities
    md.append("## 1. Exact properties of the proposals (enumeration of all 10^6 paths; no sampling)\n")
    rows = []
    for n in NAMES:
        e = S[n]["exact"]
        P = e["proposals"]
        rows.append([n, f"{e['a_exact']:.4e}", f"{P['brief']['relvar']:.1f}", f"{P['loss2']['relvar']:.1f}", f"{P['tilt']['relvar']:.1f}",
                     f"{P['peril']['relvar']:.1f}", f"{P['oracle_ce']['relvar']:.1f} (oracle)", f"{P['oracle_minvar']['relvar']:.1f} (oracle)",
                     f"{e['budget_M']:,}"])
    md.append(table(["scenario", "a = P(both exhausted)", "relvar brief", "relvar loss^2", "relvar tilt", "relvar peril tilt",
                     "relvar CE (KL-optimal) product", "relvar variance-minimising product", "M (v2)"], rows))
    md.append("\nrelvar = exact one-sample relative variance; i.i.d. relative RMSE at n paths = sqrt(relvar/n). The two oracle columns are reference "
              "points for i.i.d.-years product proposals (the CE proposal minimises a KL divergence, not the variance), not bounds on classical estimators.\n")
    rows = []
    for n in NAMES:
        e = S[n]["exact"]
        P = e["proposals"]
        rows.append([n, f"{e['theta']:.5f}", f"{e['peril_thetas'][0]:.5f} / {e['peril_thetas'][1]:.5f}"] +
                    [f4(P[k]["exact_rel_rmse_at_M"]) for k in ("brief", "loss2", "tilt", "peril", "oracle_ce", "oracle_minvar")])
    md.append(table(["scenario", "theta (tilt)", "theta quake / rain (peril tilt)", "exact RMSE at M: brief IS", "loss^2 IS", "tilt IS", "peril tilt IS",
                     "CE product (oracle)", "min-variance product (oracle)"], rows))
    md.append("")
    rows = []
    for n in NAMES:
        e = S[n]["exact"]
        sn = e["snapped"]
        row = [n]
        for k in PR:
            row += [f"{e['proposals'][k]['gain']:.2f}", f"{sn[k + '@delta=0.25']['gain']:.2f}", f"{sn[k + '@delta=0.25']['L_bits']}"]
        row += [f"{e['W_closed_over_enumerated']:.12f}", f"{e['W_peril_closed_over_enumerated']:.12f}"]
        rows.append(row)
    md.append("Amplitude gain sqrt(1/W) of the importance-weighted encoding over plain QAE: ideal (unsnapped) weights, then the repo's grid delta = 0.25 with its log-weight register width:\n")
    hdr = ["scenario"]
    for k in PR:
        hdr += [f"{nm[k]} exact", f"{nm[k]} d=0.25", "bits"]
    md.append(table(hdr + ["W closed form / enumerated (tilt)", "(peril tilt)"], rows))
    md.append("")

    # --- main equal-budget table
    md.append("## 2. Equal query budget M: relative RMSE (both bonds exhausted)\n")
    md.append("Published = `results/v2_results.json` (40 classical / 200 quantum replications, alpha = 0.05). "
              "Recomputed classical rows: sampled RMSE [95% bootstrap CI] with i.i.d. uniforms and with one scrambled Sobol sequence (exactly M points; "
              "the Sobol rows sample the unsnapped proposal, the i.i.d. exact comparators of section 3 use the delta-snapped one).\n")
    rows = []
    for n in NAMES:
        pub, cl, qm = S[n]["published_v2"], S[n]["classical_sampled"], S[n]["classical_qmc"]
        rows.append([n, f"{pub['budget']:,}", f4(pub["iw_iqae_rel_rmse"]), f"{f4(pub['best_classical_rel_rmse'])} ({pub['best_classical_method']})"] +
                    [pct_ci(cl[k]) for k in PR] + [pct_ci(qm[k]) for k in PR])
    md.append(table(["scenario", "M", "published IW-IQAE", "published best classical"] + [f"{nm[k]} IS (i.i.d.)" for k in PR] +
                    [f"{nm[k]} IS (Sobol)" for k in PR], rows))
    md.append("\nIW-IQAE at mean calls close to M (rel = calibrated precision target; RMSE [95% bootstrap CI]):\n")
    rows = []
    for n in NAMES:
        for key, c in S[n]["iw_iqae"].items():
            prop, al = key.split("|alpha=")
            m = c["metrics"]
            rows.append([n, nm[prop], al, f"{c['rel_target']:.4f}", f"{c['calls']['mean']:,.0f} ({c['mean_calls_over_M']:.2f}x M)", pct_ci(m),
                         f"{m['rel_bias']:+.4f} +- {m['rel_bias_se']:.4f}", f4(m["median_abs_rel_err"]), f4(m["p95_abs_rel_err"]),
                         f4(m["worst_abs_rel_err"]), f"{m['n_err_gt_50pct']}/{m['replications']}", f"{c['ci_coverage']:.4f}"])
    md.append(table(["scenario", "proposal", "alpha", "rel", "mean calls", "rel RMSE [95% CI]", "rel bias", "median", "p95", "worst",
                     "n err>50%", "CI coverage"], rows))
    md.append("\nClassical rows, robust metrics (recomputed, same budget M):\n")
    rows = []
    for n in NAMES:
        for kind, blk in (("i.i.d.", "classical_sampled"), ("Sobol", "classical_qmc")):
            for key in PR:
                m = S[n][blk][key]
                rows.append([n, f"{nm[key]} IS ({kind})", f"{m['n_paths']:,}", pct_ci(m), f"{m['rel_bias']:+.4f} +- {m['rel_bias_se']:.4f}",
                             f4(m["median_abs_rel_err"]), f4(m["p95_abs_rel_err"]), f4(m["worst_abs_rel_err"]), m["replications"]])
    md.append(table(["scenario", "method", "n paths", "rel RMSE [95% CI]", "rel bias", "median", "p95", "worst", "reps"], rows))
    md.append("")

    # --- ratios: full matrix
    md.append("## 3. Classical RMSE / IW-IQAE RMSE at equal queries (> 1 means IW-IQAE is more accurate)\n")
    md.append(f"IW-IQAE cells have mean calls within {up(dev_calls, 1)} of M, so the sampled classical RMSE at M is used (a budget difference of that size changes a Sobol "
              f"RMSE by under {up(0.7 * dev_calls, 1)}). The i.i.d. columns are the exact sqrt(relvar/n) of the delta-snapped proposal the weighted oracle loads, at the "
              f"cell's realized mean calls; the Sobol columns are sampled at exactly M with the unsnapped proposal (snapping changes the exact RMSE by up to {up(snap_dev, 1)}). "
              "Rows: the IW-IQAE proposal; columns: the classical sampler (and its proposal). A star marks the same proposal on both sides. The strongest "
              "practical classical sampler per scenario is the lowest sampled RMSE among the eight classical cells: "
              + "; ".join(f"{n}: {D['strongest_classical'][n]['name']}" for n in NAMES) + ".\n")
    for al in ALS:
        md.append(f"alpha = {al}:\n")
        rows = []
        for n in NAMES:
            for kq in PR:
                cr = D["cross"][f"{n}|{al}|{kq}"]
                r = [n, f"IW-IQAE {nm[kq]}"]
                r += [f"{cr['iid'][kc]:.2f}x" + ("*" if kc == kq else "") for kc in PR]
                r += [f"{cr['qmc'][kc]:.2f}x" + ("*" if kc == kq else "") for kc in PR]
                r.append(f"{D['ratios'][f'{n}|{al}|{kq}']['strongest_classical_at_M']:.2f}x")
                rows.append(r)
        md.append(table(["scenario", "quantum side"] + [f"i.i.d. {nm[k]}" for k in PR] + [f"Sobol {nm[k]}" for k in PR] + ["strongest classical"], rows))
        md.append("")
    md.append("Intervals for the ratios that matter most (lowest-to-highest combination of the two 95% bootstrap intervals; at alpha = 0.05 the IW-IQAE RMSE is "
              "dominated by rare gross errors, so these intervals are wide):\n")
    rows = []
    for n in NAMES:
        for al in ALS:
            for kq in PR:
                r_ = D["ratios"][f"{n}|{al}|{kq}"]
                lo, hi = r_["same_proposal_qmc_at_M_ci"]
                lo2, hi2 = r_["strongest_classical_at_M_ci"]
                rows.append([n, al, f"IW-IQAE {nm[kq]}", f"{r_['same_proposal_qmc_at_M']:.2f}x [{lo:.2f}, {hi:.2f}]",
                             f"{r_['strongest_classical_at_M']:.2f}x [{lo2:.2f}, {hi2:.2f}]"])
    md.append(table(["scenario", "alpha", "quantum side", "same-proposal Sobol / IW-IQAE [interval]", "strongest classical / IW-IQAE [interval]"], rows))
    md.append("")
    md.append("Same comparison on the **typical run** (median absolute relative error; sampled classical medians at M; the median ignores the rare gross "
              "errors that dominate the RMSE at alpha = 0.05). 'Strongest' = the classical cell with the lowest RMSE:\n")
    rows = []
    for n in NAMES:
        for al in ALS:
            for kq in PR:
                r_ = D["ratios"][f"{n}|{al}|{kq}"]
                rows.append([n, al, f"IW-IQAE {nm[kq]}", f"{r_['same_proposal_iid_median']:.1f}x", f"{r_['same_proposal_qmc_median']:.1f}x",
                             f"{r_['strongest_classical_median']:.1f}x"])
    md.append(table(["scenario", "alpha", "quantum side", "median error, same proposal, i.i.d.", "same proposal, Sobol", "strongest classical"], rows))
    md.append("")

    # --- calls distribution
    md.append("## 4. IW-IQAE calls distribution (mean, p5, p50, p95) and largest Grover power\n")
    rows = []
    for n in NAMES:
        for key, c in S[n]["iw_iqae"].items():
            prop, al = key.split("|alpha=")
            k = c["calls"]
            rows.append([n, nm[prop], al, f"{S[n]['exact']['budget_M']:,}", f"{k['mean']:,.0f}", f"{k['p5']:,.0f}", f"{k['p50']:,.0f}", f"{k['p95']:,.0f}",
                         f"{k['p95'] / S[n]['exact']['budget_M']:.2f}", f"{c['max_k']['p95']:,.0f}", f"{c['calibration']['tuning_ratio_to_M']:.3f}", c["runs"]])
    md.append(table(["scenario", "proposal", "alpha", "M", "mean calls", "p5", "p50", "p95", "p95 / M", "p95 of max k", "tuning mean / M", "runs"], rows))
    md.append("")

    # --- failure study
    fs = S["adb-base"]["failure_study"]
    md.append("## 5. adb-base: gross-error rate and RMSE fluctuation (the calibrated configurations, many runs)\n")
    rows = []
    for key, v in fs.items():
        prop, al = key.split("|alpha=")
        bq = v["block_rel_rmse_quantiles"]
        lo, hi = v["rate_err_gt_50pct_ci95"]
        rows.append([nm[prop], al, f"{v['runs']:,}", f"{v['calls_mean']:,.0f}", f4(v["rel_rmse_all_runs"]), f4(v["median_abs_rel_err"]),
                     f4(v["p99_abs_rel_err"]), f4(v["worst_abs_rel_err"]), f"{v['n_err_gt_10pct']}",
                     f"{v['n_err_gt_50pct']} ({v['rate_err_gt_50pct']:.2e}; 95% CI {lo:.1e}-{hi:.1e})",
                     f"{f4(bq['0.0'])} / {f4(bq['0.5'])} / {f4(bq['1.0'])}"])
    md.append(table(["proposal", "alpha", "runs", "mean calls", "RMSE", "median", "p99", "worst", "n err>10%", "n err>50% (rate)",
                     f"RMSE of {fs[next(iter(fs))]['block_size']}-run blocks: min / median / max"], rows))
    md.append("")

    # --- sweep
    sw = res["sweep_adb_base"]
    md.append("## 6. adb-base: accuracy versus queries (sweep over the precision target; query complexity)\n")
    md.append(f"{sw['runs_per_cell']} runs per cell. The i.i.d. classical columns are the exact sqrt(relvar/n) at n = the cell's realized mean calls.\n")
    rows = []
    for c in sorted(sw["cells"], key=lambda c: (PR.index(c["proposal"]), -c["alpha"], -c["rel_target"])):
        m = c["metrics"]
        cr = c["classical_exact_rel_rmse_at_realized_calls"]
        rows.append([nm[c["proposal"]], f"{c['alpha']:g}", f"{c['rel_target']:.3f}", f"{c['calls']['mean']:,.0f}",
                     f"{c['calls']['p5']:,.0f}-{c['calls']['p95']:,.0f}", f4(m["rel_rmse"]), f4(m["median_abs_rel_err"]), f4(m["p95_abs_rel_err"]),
                     f4(m["worst_abs_rel_err"]), m["n_err_gt_50pct"]] + [f4(cr[k]) for k in PR])
    md.append(table(["IW-IQAE proposal", "alpha", "rel", "mean calls", "calls p5-p95", "RMSE", "median", "p95", "worst", "n err>50%"] +
                    [f"classical {nm[k]} IS" for k in PR], rows))
    md.append("")
    qs = res["qmc_sweep_adb_base"]
    md.append("Scrambled-Sobol importance sampling: relative RMSE versus the number of paths n (adb-base; replications per size: "
              + ", ".join(str(r) for r in qs["replications"]) + "; log-log slope of RMSE vs n in the last column; i.i.d. slope is -0.5):\n")
    rows = []
    for k in PR:
        cells = qs["proposals"][k]["cells"]
        rows.append([nm[k]] + [f4(c["rel_rmse"]) for c in cells] + [f"{qs['proposals'][k]['loglog_slope']:.2f}"])
    md.append(table(["proposal"] + [f"n={n:,}" for n in qs["sizes"]] + ["slope"], rows))
    md.append("")
    md.append("Queries needed to reach a relative RMSE target (adb-base). i.i.d. = exact n = relvar / target^2; Sobol = log-log interpolation of the sweep "
              "just above over a 4x-spaced grid of sizes (blank: target outside the swept range; against a direct Sobol run at exactly M the measured RMSE is 3.7-11.6% above the interpolation, i.e. 5.6-17.4% in n over the four proposals (each uncertain by about 8-10% in n; analysis/tilt_exact_extras.py, results/classical_extension/tilt_exact_extras.json), so the "
              "Sobol n is probably optimistic for the classical side). IW-IQAE = the smallest mean number of calls among the swept cells whose measured RMSE is at or below "
              "the target (no interpolation, so a coarse upper bound; '<=' marks a first, coarsest swept cell, whose crossing may lie lower); 'not reached' = no "
              "swept cell got there (at alpha = 0.05 the RMSE is held up by rare gross errors, not by the typical error):\n")
    rv = sw["classical_relvar"]
    targets = (0.05, 0.02, 0.01, 0.005, 0.002)
    rows = []
    for eps in targets:
        rows.append([f"{eps:g}"] + [f"{rv[k] / eps ** 2:,.0f}" for k in PR] +
                    [f"{D['qmc_n_needed'][k][str(eps)]:,.0f}" if D["qmc_n_needed"][k][str(eps)] else "" for k in PR])
    md.append(table(["target RMSE"] + [f"i.i.d. {nm[k]} n" for k in PR] + [f"Sobol {nm[k]} n" for k in PR], rows))
    md.append("")
    rows = []
    for eps in targets:
        r = [f"{eps:g}"]
        for prop in PR:
            for al in (0.05, 1e-6):
                cs = sorted([c for c in sw["cells"] if c["proposal"] == prop and abs(c["alpha"] - al) < 1e-15], key=lambda c: -c["rel_target"])
                ok = [(c["calls"]["mean"], i) for i, c in enumerate(cs) if c["metrics"]["rel_rmse"] <= eps]
                if ok:
                    calls, i = min(ok)
                    r.append(("<= " if i == 0 else "") + f"{calls:,.0f}")
                else:
                    r.append("not reached")
        rows.append(r)
    md.append(table(["target RMSE"] + [f"IW-IQAE {nm[k]} a={al}" for k in PR for al in ("0.05", "1e-6")], rows))
    md.append("")

    # --- wall-clock
    tw = res["classical_wall_clock"]
    md.append("## 7. Classical wall-clock per estimate (single process; other processes on the machine were not controlled, so indicative)\n")
    rows = []
    for n, r in tw["per_scenario"].items():
        rows.append([n, f"{r['budget_M']:,}"] + [f"{r[k + '_is_ms_per_estimate']['median']:.2f}" for k in PR] +
                    [f"{r[k + '_qmc_ms_per_estimate']['median']:.2f}" for k in PR] +
                    [f"{r['tilt_proposal_construction_ms']:.2f}", f"{r['peril_proposal_construction_ms']:.2f}",
                     f"{r['exact_solver_ms_all_five_targets']['median']:.2f}"])
    md.append(table(["scenario", "n paths (M)"] + [f"{nm[k]} IS i.i.d. median ms" for k in PR] + [f"{nm[k]} IS Sobol median ms" for k in PR] +
                    ["tilt proposal build ms", "peril proposal build ms", "exact solver, all five targets, median ms"], rows))
    md.append("\nThese are classical run times on this machine. The exact solver (enumeration of the whole model) is timed for context: it returns all five targets "
              "exactly. Emulated-IQAE run time is deliberately not reported: it is not hardware performance.\n")

    # --- theta scans
    md.append("## 8. Oracle diagnostics: how close are the rule thetas to the best thetas of their families?\n")
    rows = []
    for n in NAMES:
        t = S[n]["exact"]["theta_scan"]
        sens = t["sensitivity_relvar_at_multiple_of_rule_theta"]
        rows.append([n, f"{t['rule_theta']:.4f}", f"{t['rule_relvar']:.1f}", f"{t['optimal_theta']:.4f} ({t['optimal_over_rule_theta']:.3f}x)",
                     f"{t['optimal_relvar']:.1f} (ORACLE)", f"{t['plain_mc_relvar_theta0']:.0f}"] + [f"{sens[k]:.0f}" for k in ("0.5", "0.75", "1.25", "1.5", "2.0")])
    md.append("Single-theta tilt (sensitivity: relvar when theta is off by a factor):\n")
    md.append(table(["scenario", "rule theta", "relvar at rule", "optimal theta", "relvar at optimal theta", "relvar at theta=0 (plain MC)",
                     "relvar at 0.5x", "0.75x", "1.25x", "1.5x", "2x"], rows))
    md.append("")
    rows = []
    for n in NAMES:
        t = S[n]["exact"]["peril_scan"]
        rows.append([n, f"{t['rule_thetas'][0]:.4f} / {t['rule_thetas'][1]:.4f}", f"{t['rule_relvar']:.2f}",
                     f"{t['optimal_thetas'][0]:.4f} / {t['optimal_thetas'][1]:.4f}", f"{t['optimal_relvar']:.2f} (ORACLE)",
                     f"{t['rule_relvar'] / t['optimal_relvar'] - 1:.1e}"])
    md.append("Peril-split tilt (rule vs the best pair of thetas by exact variance):\n")
    md.append(table(["scenario", "rule theta quake / rain", "relvar at rule", "optimal theta quake / rain", "relvar at optimum", "rule / optimum - 1"], rows))
    md.append("")

    # --- secondary targets
    if "extra_targets_adb_base" in res:
        ex = res["extra_targets_adb_base"]
        md.append("## 9. Secondary targets, adb-base (the tilts were designed for the both-exhausted event only)\n")
        md.append("i.i.d. numbers are exact (enumeration): relative RMSE at the v2 budget M of the target. Sobol numbers are sampled "
                  f"({cfg['classical_reps']} replications, scrambled Sobol, exactly M paths). loss^2 = the v2 loss^2-tilt importance sampler. "
                  "'best classical' = the lowest RMSE among the eight classical cells (four proposals x {i.i.d., Sobol}).\n")
        rows = []
        best_of = {}
        for tname, t in ex["targets"].items():
            pub = t["published_v2"]
            cands = {f"{nm[k]} IS (i.i.d.)": t["exact"][k]["exact_rel_rmse_at_M"] for k in PR}
            if "sobol_sampled" in t:
                cands.update({f"{nm[k]} IS (Sobol)": t["sobol_sampled"][k]["rel_rmse"] for k in PR})
            b = min(cands, key=cands.get)
            best_of[tname] = (b, cands[b])
            rows.append([tname, f"{t['budget_M']:,}", f4(pub["iw_iqae_rel_rmse"]), f"{f4(pub['best_classical_rel_rmse'])} ({pub['best_classical_method']})"] +
                        [f4(t["exact"][k]["exact_rel_rmse_at_M"]) for k in PR] +
                        ([f4(t["sobol_sampled"][k]["rel_rmse"]) for k in PR] if "sobol_sampled" in t else [""] * len(PR)) +
                        [f"{b}: {f4(cands[b])}"] + [f"{t['exact'][k]['gain']:.2f}" for k in PR])
        md.append(table(["target", "M (v2)", "published IW-IQAE", "published best classical"] + [f"IS i.i.d. {nm[k]}" for k in PR] +
                        [f"IS Sobol {nm[k]}" for k in PR] + ["best classical here"] + [f"gain {nm[k]} (ideal)" for k in PR], rows))
        md.append("")
        rows = []
        for tname, t in ex["targets"].items():
            if "iw_iqae" not in t:
                continue
            best = best_of[tname][1]
            for key, c in t["iw_iqae"].items():
                prop, al = key.split("|alpha=")
                m = c["metrics"]
                rows.append([tname, nm[prop], al, f"{c['calls']['mean']:,.0f} ({c['mean_calls_over_M']:.2f}x M)", pct_ci(m), f4(m["median_abs_rel_err"]),
                             f4(m["worst_abs_rel_err"]), f"{m['n_err_gt_50pct']}/{m['replications']}", f"{best_of[tname][0]}: {f4(best)}", f"{best / m['rel_rmse']:.2f}x"])
        md.append(table(["target", "IW-IQAE proposal", "alpha", "mean calls", "RMSE [95% CI]", "median", "worst", "n err>50%",
                         "best classical (of the eight cells)", "ratio"], rows))
        md.append("")

    # --- answer-free stopping
    af = res["answer_free_stopping"]
    md.append("## 10. Does an answer-free stopping rule change the IW-IQAE rows? (all scenarios)\n")
    md.append("`iqae_adaptive` stops when the amplitude interval half-width is at most max(rel x interval lower bound, floor); the exact "
              "amplitude is used only to emulate the measurements, never to set the stopping threshold (floor = "
              f"{ABS_TARGET:g} in probability units). rel is calibrated on tuning seeds to mean calls ~ M, as before. The rule also spends alpha over more rounds "
              "than the fixed-eps rule (its worst-case number of rounds is set by the absolute floor), so it is not a pure change of the stopping threshold. "
              "Columns: answer-free RMSE, fixed-eps RMSE (section 2), their ratio, and median errors.\n")
    rows, dev, devm = [], {}, {}
    for n in NAMES:
        for key, c in af[n]["cells"].items():
            prop, al = key.split("|alpha=")
            f = S[n]["iw_iqae"][key]
            m, mf = c["metrics"], f["metrics"]
            ratio = m["rel_rmse"] / mf["rel_rmse"]
            dev.setdefault(al, []).append(abs(ratio - 1))
            devm.setdefault(al, []).append(abs(m["median_abs_rel_err"] / mf["median_abs_rel_err"] - 1))
            rows.append([n, nm[prop], al, f"{c['calls']['mean']:,.0f} ({c['mean_calls_over_M']:.2f}x M)", pct_ci(m), f4(mf["rel_rmse"]), f"{ratio:.2f}",
                         f4(m["median_abs_rel_err"]), f4(mf["median_abs_rel_err"]), f"{m['n_err_gt_50pct']}/{m['replications']}"])
    md.append(table(["scenario", "proposal", "alpha", "mean calls", "RMSE answer-free [95% CI]", "RMSE fixed-eps", "ratio", "median answer-free",
                     "median fixed-eps", "n err>50% (answer-free)"], rows))
    md.append(f"\nLargest |ratio - 1| over the {sum(len(v) for v in dev.values())} cells: RMSE " +
              "; ".join(f"alpha = {al}: {up(max(v))}" for al, v in dev.items()) + "; median error " +
              "; ".join(f"alpha = {al}: {up(max(v))}" for al, v in devm.items()) + ".\n")

    # --- settings sensitivity
    st = res["iqae_settings_adb_base"]
    sa = res["iqae_settings_all"]
    md.append("## 11. Sensitivity to the IQAE settings the repo does not tune\n")
    md.append("The main rows use the repo's defaults (100 shots per round) and the two confidence levels of the owner's brief. Here alpha and the shots per round "
              "are changed, with rel recalibrated so that mean calls ~ M; 'ratio' = the strongest practical classical sampler of the scenario / IW-IQAE RMSE. "
              "The two settings with alpha = 1e-6 (10 and 25 shots per round, all scenarios) were declared before this run, but they were suggested by an "
              "exploratory grid of the review round (other seeds), so they are not independent of earlier exploration; the larger-alpha cells (adb-base only) "
              "have RMSEs dominated by single gross errors, so read their median column. Every cell that was run is shown (no selection among them), and the grid is small.\n")
    best = D["strongest_classical"]["adb-base"]["rel_rmse"]
    md.append(f"adb-base (strongest classical: {D['strongest_classical']['adb-base']['name']}, sampled RMSE {f4(best)} at M):\n")
    rows = []
    for k in PR:
        c = S["adb-base"]["iw_iqae"][f"{k}|alpha=1e-06"]
        m = c["metrics"]
        rows.append([nm[k], "1e-06 (repo default)", 100, f"{c['calls']['mean']:,.0f}", pct_ci(m), f4(m["median_abs_rel_err"]), f4(m["worst_abs_rel_err"]),
                     f"{m['n_err_gt_50pct']}/{m['replications']}", f"{best / m['rel_rmse']:.2f}x"])
    for blk in (sa["adb-base"]["cells"], st["cells"]):
        for key, c in blk.items():
            prop, al, sh = key.split("|")
            m = c["metrics"]
            rows.append([nm[prop], al.split("=")[1], sh.split("=")[1], f"{c['calls']['mean']:,.0f}", pct_ci(m), f4(m["median_abs_rel_err"]), f4(m["worst_abs_rel_err"]),
                         f"{m['n_err_gt_50pct']}/{m['replications']}", f"{best / m['rel_rmse']:.2f}x"])
    md.append(table(["proposal", "alpha", "shots per round", "mean calls", "RMSE [95% CI]", "median", "worst", "n err>50%", "ratio"], rows))
    md.append("\nAll scenarios, alpha = 1e-6 (repo default 100 shots vs 25 vs 10 shots per round):\n")
    rows = []
    for n in NAMES:
        bn = D["strongest_classical"][n]["rel_rmse"]
        for k in PR:
            cells = [("100", S[n]["iw_iqae"][f"{k}|alpha=1e-06"])] + [(sh, sa[n]["cells"][f"{k}|alpha=1e-06|shots={sh}"]) for sh in ("25", "10")]
            r = [n, nm[k]]
            for sh, c in cells:
                m = c["metrics"]
                r += [f"{m['rel_rmse']:.4f} / {m['median_abs_rel_err']:.4f} / {m['worst_abs_rel_err']:.3f}", f"{c['mean_calls_over_M']:.2f}", f"{bn / m['rel_rmse']:.2f}x"]
            rows.append(r)
    md.append(table(["scenario", "proposal"] + [x for sh in ("100", "25", "10") for x in (f"{sh} shots: RMSE / median / worst", f"{sh} shots: mean calls / M", f"{sh} shots: ratio")], rows))
    md.append("")

    # --- Sobol state order
    so = res["sobol_state_order"]
    md.append("## 12. Does the state order of the Sobol inverse CDF matter? (free classical improvement)\n")
    md.append("The state order in which the inverse CDF visits the 100 annual states is arbitrary (the repo's lexicographic order is used in the main rows). "
              "The same scramble seeds are used for every order (common random numbers); RMSE [95% bootstrap CI] at the budget M, "
              f"{cfg['classical_reps']} replications, and the ratio to the lexicographic order (< 1: lower error). Orders: loss-sorted = states sorted by annual loss; "
              "rain-major / quake-major = sorted by rain (quake) loss, then by quake (rain) loss.\n")
    rows = []
    for n in NAMES:
        for prop in ("brief", "peril"):
            base = so[n]["orders"][f"{prop}|lexicographic"]["rel_rmse"]
            rows.append([n, nm[prop]] + [f"{pct_ci(so[n]['orders'][f'{prop}|{o}'])} ({so[n]['orders'][f'{prop}|{o}']['rel_rmse'] / base:.2f}x)" for o in ORDERINGS])
    md.append(table(["scenario", "proposal"] + list(ORDERINGS), rows))
    md.append("")
    return "\n".join(md) + "\n"


if __name__ == "__main__":
    main()
