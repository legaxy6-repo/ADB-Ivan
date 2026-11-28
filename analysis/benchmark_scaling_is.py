"""Stage 2: honest classical comparators for the n-country scaling study.

Run from the repo root:   python analysis/benchmark_scaling_is.py [--workers 8] [--quick] [--outdir DIR]
Writes only results/classical_extension/scaling_is.json, scaling_is.md and scaling_is_budget.png
(a few minutes with 8 worker processes).

For n in {2, 3, 4, 5, 6, 8, 10, 12, 15, 20} and the targets P(all n exhausted), P(at least 2 exhausted),
P(L > 40 n), adb-base, single regional factor (jointloss/scaling.py):
  MC     (a) plain Monte Carlo, analytic budget (1 - a) / (0.01 a)
  IQAE   ideal emulated IQAE (jointloss.iqae.iqae) at alpha = 0.05 and 1e-6, three budget numbers per cell:
         (i)   the team's smoothed calibration rule (scaling.qae_calls), 200 runs per sweep point, bootstrap;
         (ii)  calls at realised relative RMSE = 10% by log-log interpolation on an alpha-specific fine grid of
               precision targets (calibration stream, 200 runs per point), bootstrap;
         (iii) the cheapest grid configuration with RMSE <= 10% on that calibration (tuning) stream, re-run on a
               fresh evaluation stream (400 runs): mean calls, RMSE, bias, median, p95, worst, coverage.
  BB, GL, GLP, CMC   classical estimators of jointloss/scaling_is.py (labels there and in docs/SCALING_IS.md)
  DP     (e) exact conditional DP, wall-clock time
Classical budgets: the exact one-sample relative variance gives the budget relvar / 0.01, the primary number.
Replications validate it: R = 200 independent replications at N = 1,000 and 10,000 queries give an implied
budget N (rmse / 0.1)^2 with a percentile bootstrap interval, which is printed only when the replications
resolve the variance (U < 0.2, Tmax <= 0.2, |z_bias| <= 3.5, pooled/exact within [1/1.5, 1.5], zero-hit <= 5%).
A confirmation run (R = 200) at the exact 10% budget gives the error distribution, with its own U.
Seeds: SeedSequence(20261125, spawn_key=(domain, ids...)) with fixed ids; tuning (IQAE calibration) and
evaluation streams are separate domains. Quantum numbers are ideal noiseless emulation; no quantum runtime.
"""
import argparse
import json
import math
import platform
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from jointloss import scaling_is as SI      # noqa: E402
from jointloss.scaling import targets       # noqa: E402

OUTDIR = REPO / "results" / "classical_extension"
NS = [2, 3, 4, 5, 6, 8, 10, 12, 15, 20]
CLASSICAL = ["BB", "GL", "GLP", "CMC"]
BUDGETS = [1_000, 10_000]
REPS = 200
N_CONFIRM_MAX = 200_000
ALPHAS = [0.05, 1e-6]
REL = 0.1
ROOT = 20261125
DOMAIN = {"classical": 1, "confirm": 2, "iqae_team": 3, "iqae_tune": 4, "iqae_confirm": 5, "boot": 6,
          "timing": 7, "v2": 8}
METHOD_ID = {"BB": 1, "GL": 2, "GLP": 3, "CMC": 4}
TARGET_ID = {"all_exhausted": 1, "at_least_2_exhausted": 2, "loss_exceed_T": 3}
ALPHA_ID = {0.05: 1, 1e-6: 2}
BUDGET_ID = {1_000: 1, 10_000: 2}
CFG = {"reps": REPS, "iqae_reps": 200, "iqae_confirm_reps": 400, "n_boot": 2000, "n_boot_interp": 500, "ns": NS}


def stream(*key):
    """Evaluation or tuning stream: SeedSequence(ROOT, spawn_key=key), key = (domain, fixed ids...)."""
    return np.random.SeedSequence(ROOT, spawn_key=tuple(int(k) for k in key))


def _summ(runs, a, N, boot, relvar, lm):
    est = np.array([r["estimate"] for r in runs])
    err = SI.error_summary(est, a)
    imp, lo, hi = SI.implied_budget(est, a, N, boot, REL, n_boot=CFG["n_boot"])
    hits = np.array([r["hits"] for r in runs])
    pooled = float(np.mean([r["sample_var"] for r in runs])) / a ** 2
    U = SI.unresolved_share(lm, len(runs) * N)
    ratio = pooled / relvar if relvar > 0 else float("nan")
    zero = float(np.mean(hits == 0))
    reasons = []
    if U >= 0.2:
        reasons.append(f"U={U:.2f}")
    if err["tmax"] > 0.2:
        reasons.append(f"Tmax={err['tmax']:.2f}")
    if abs(err["z_bias"]) > 3.5:
        reasons.append(f"z_bias={err['z_bias']:.1f}")
    if not (1 / 1.5 <= ratio <= 1.5):
        reasons.append(f"pooled/exact={ratio:.2g}")
    if zero > 0.05:
        reasons.append(f"zero-hit={zero:.2f}")
    return {"N": N, "errors": err, "implied_budget": imp, "implied_budget_ci95": [lo, hi],
            "implied_over_exact": imp / (relvar / REL ** 2) if relvar > 0 else float("nan"),
            "pooled_relvar": pooled, "pooled_over_exact": ratio, "unresolved_share": U,
            "resolved": not reasons, "unresolved_reasons": reasons, "zero_hit_fraction": zero,
            "hits_median": float(np.median(hits)), "hits_min": int(hits.min()),
            "ess_y_median": float(np.median([r["ess_y"] for r in runs])),
            "ess_y_min": float(np.min([r["ess_y"] for r in runs])),
            "kong_ess_w_median": float(np.median([r["ess_w"] for r in runs])),
            "max_share_median": float(np.nanmedian([r["max_share"] for r in runs])),
            "max_share_max": float(np.nanmax([r["max_share"] for r in runs])),
            "max_logw": float(np.max([r["max_logw"] for r in runs])),
            "all_finite": bool(all(r["finite"] for r in runs)),
            "seconds_per_rep_median": float(np.median([r["seconds"] for r in runs]))}


def classical_job(n, target, method):
    mid, tid = METHOD_ID[method], TARGET_ID[target]
    a = targets(n)[target]
    t0 = time.perf_counter()
    D = SI.DESIGNS[method](n, target, SI.BASE)
    design_s = time.perf_counter() - t0
    lm = SI.latent_moments(D)
    M1, M2 = float(lm[0].sum()), float(lm[1].sum())
    relvar = M2 / a ** 2 - 1
    out = {"n": n, "target": target, "method": method, "a": a, "design_seconds_parallel": design_s,
           "exact_relvar": relvar, "exact_budget": relvar / REL ** 2, "exact_first_moment_rel_err": abs(M1 / a - 1),
           "exact_efficiency": 1 / (1 + relvar), "mc_variance_reduction": ((1 - a) / a) / relvar,
           "budgets": {}, "seeds": {"root": ROOT}}
    if method == "BB":
        plat = np.exp(D["lp"])
        g = SI.conditional_targets(n)[1][target]                 # diagnostic only: exact shares
        out["bb_design"] = {"latent": [f"K{'>=4' if k == 4 else k},S{s}" for k, s in SI.LATENT],
                            "pi": D["pi"].tolist(), "h_crude": D["h_crude"].tolist(),
                            "exact_share": (plat * g / (plat @ g)).tolist(), "delta": D["delta"], "beta": D["beta"]}
    if method in ("GL", "GLP"):
        out["gl_design"] = {"theta": [None if np.isinf(t) else float(t) for t in D["theta"]],
                            "qstar": D["qstar"].tolist(),
                            **({"qlat": D["qlat"].tolist()} if method == "GL" else
                               {"lam1": D["lam1"], "piS": D["piS"]})}
    boot = np.random.default_rng(stream(DOMAIN["boot"], mid, n, tid))
    out["seeds"]["boot"] = [DOMAIN["boot"], mid, n, tid]
    for N in BUDGETS:
        key = (DOMAIN["classical"], mid, n, tid, BUDGET_ID[N])
        runs = [SI.run_estimator(D, N, np.random.default_rng(s)) for s in stream(*key).spawn(CFG["reps"])]
        out["budgets"][str(N)] = _summ(runs, a, N, boot, relvar, lm)
        out["seeds"][str(N)] = list(key)
    Nc = max(2, int(math.ceil(out["exact_budget"])))
    if Nc <= N_CONFIRM_MAX:
        key = (DOMAIN["confirm"], mid, n, tid)
        runs = [SI.run_estimator(D, Nc, np.random.default_rng(s)) for s in stream(*key).spawn(CFG["reps"])]
        out["confirmation"] = _summ(runs, a, Nc, boot, relvar, lm)
        out["seeds"]["confirm"] = list(key)
    else:
        out["confirmation"] = {"N": Nc, "skipped": f"exact 10% budget exceeds {N_CONFIRM_MAX:,}"}
    return out


def _interp_boot(gest, gcalls, a, grid, rng, B):
    J, R = gest.shape
    vals = []
    for _ in range(B):
        idx = rng.integers(0, R, size=(J, R))
        pts = SI.iqae_grid_points(np.take_along_axis(gest, idx, 1), np.take_along_axis(gcalls, idx, 1), a, grid)
        v, _ = SI.iqae_interpolated(pts, REL)
        if math.isfinite(v):
            vals.append(v)
    if len(vals) < 0.9 * B:
        return [float("nan"), float("nan")]
    return [float(x) for x in np.quantile(vals, [0.025, 0.975])]


def iqae_job(n, target, alpha):
    aid, tid = ALPHA_ID[alpha], TARGET_ID[target]
    a = targets(n)[target]
    t0 = time.perf_counter()
    out = {"n": n, "target": target, "alpha": alpha, "a": a, "seeds": {"root": ROOT}}
    # (i) team rule on the standard sweep
    key = (DOMAIN["iqae_team"], aid, n, tid)
    est, calls, cover = SI.iqae_runs(a, np.random.default_rng(stream(*key)), alpha, CFG["iqae_reps"])
    boot = np.random.default_rng(stream(DOMAIN["boot"], 10 + aid, n, tid))
    b, lo, hi = SI.iqae_budget_bootstrap(est, calls, a, boot, REL, n_boot=CFG["n_boot"])
    out["team_rule"] = {"budget": b, "ci95": [lo, hi], "sweep": list(SI.IQAE_SWEEP),
                        "points": [{"r": r, "mean_calls": float(calls[j].mean()), "ci_coverage": float(cover[j].mean()),
                                    **SI.error_summary(est[j], a)} for j, r in enumerate(SI.IQAE_SWEEP)]}
    out["seeds"]["team"] = list(key)
    # (ii) interpolation and (iii) selection on the calibration (tuning) stream of the fine grid
    grid = SI.IQAE_GRID[alpha]
    key = (DOMAIN["iqae_tune"], aid, n, tid)
    gest, gcalls, gcover = SI.iqae_runs(a, np.random.default_rng(stream(*key)), alpha, CFG["iqae_reps"], sweep=grid)
    pts = SI.iqae_grid_points(gest, gcalls, a, grid)
    v, note = SI.iqae_interpolated(pts, REL)
    ci = _interp_boot(gest, gcalls, a, grid, np.random.default_rng(stream(DOMAIN["boot"], 20 + aid, n, tid)),
                      CFG["n_boot_interp"])
    out["interpolated"] = {"budget": v, "ci95": ci, "note": note, "grid": list(grid), "points": pts}
    out["seeds"]["tune"] = list(key)
    star = SI.iqae_cheapest(pts, REL)
    if star is not None:
        key = (DOMAIN["iqae_confirm"], aid, n, tid)
        cest, ccalls, ccover = SI.iqae_runs(a, np.random.default_rng(stream(*key)), alpha, CFG["iqae_confirm_reps"],
                                            sweep=(star["r"],))
        out["tuned_confirmed"] = {"r": star["r"], "tuning_mean_calls": star["mean_calls"],
                                  "tuning_rel_rmse": star["rel_rmse"], "mean_calls": float(ccalls.mean()),
                                  "max_calls": float(ccalls.max()), "ci_coverage": float(ccover.mean()),
                                  **SI.error_summary(cest[0], a)}
        out["seeds"]["confirm"] = list(key)
    else:
        out["tuned_confirmed"] = None
    out["emulation_seconds"] = time.perf_counter() - t0
    return out


def v2_budget_job(method):
    """n = 2, adb-base, all_exhausted (= the brief's 'both bonds exhausted') at the v2 equal budget M.

    The committed results/v2_results.json reports IW-IQAE's relative RMSE at mean budget M (adb-base); here each
    classical method gets exactly M queries, R replications. Only adb-base: the n-country model is run at adb-base.
    """
    v2 = json.loads((REPO / "results" / "v2_results.json").read_text())["equal_budget_all_scenarios"]["adb-base"]
    row = v2["both_exhausted_prob"]
    M = int(row["budget"])
    a = targets(2)["all_exhausted"]
    D = SI.DESIGNS[method](2, "all_exhausted", SI.BASE)
    mom = SI.exact_moments(D)
    key = (DOMAIN["v2"], METHOD_ID[method])
    runs = [SI.run_estimator(D, M, np.random.default_rng(s)) for s in stream(*key).spawn(CFG["reps"])]
    est = np.array([r["estimate"] for r in runs])
    return {"v2_job": True, "method": method, "M": M, "a": a, "errors": SI.error_summary(est, a),
            "exact_rel_rmse_at_M": math.sqrt((mom[1] / a ** 2 - 1) / M), "seeds": {"root": ROOT, "key": list(key)},
            "v2_cited": {"source": "results/v2_results.json equal_budget_all_scenarios.adb-base.both_exhausted_prob",
                         "IW-IQAE_rel_rmse": row["IW-IQAE"], "IW-IQAE_coverage": row["IW-IQAE coverage"],
                         "best_v2_classical": min((v, k) for k, v in row.items()
                                                  if k not in ("budget", "IW-IQAE", "IW-IQAE coverage"))}}


def _run(job):
    kind, args = job
    if kind == "v2":
        return v2_budget_job(*args)
    return (classical_job if kind == "classical" else iqae_job)(*args)


def timing_pass():
    """Serial wall-clock: DP, classical designs, and classical sampling per 10^4 queries (CPU, this machine)."""
    res = {"dp_seconds": {}, "design_seconds": {}, "seconds_per_1e4": {}}
    for n in NS:
        res["dp_seconds"][n] = SI.dp_seconds(n, reps=30)
    rng = np.random.default_rng(stream(DOMAIN["timing"]))
    for method in CLASSICAL:
        for target in SI.TARGETS:
            for n in NS:
                ts = []
                for _ in range(3):
                    t0 = time.perf_counter()
                    D = SI.DESIGNS[method](n, target, SI.BASE)
                    ts.append(time.perf_counter() - t0)
                key = f"{method}|{target}|{n}"
                res["design_seconds"][key] = float(np.median(ts))
                ts = [SI.run_estimator(D, 10_000, rng)["seconds"] for _ in range(3)]
                res["seconds_per_1e4"][key] = float(np.median(ts))
    return res


# ------------------------------------------------------------------------------------------- reporting
def fmt_b(x):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "-"
    if x < 1e4:
        return f"{x:,.0f}" if x >= 10 else f"{x:.1f}"
    return f"{x:.2g}".replace("e+0", "e").replace("e+", "e")


def fmt_ci(b, ci):
    return f"{fmt_b(b)} [{fmt_b(ci[0])}, {fmt_b(ci[1])}]"


def design_is_dp(method, target, n):
    """GL/GLP when theta = infinity: the design evaluates P(target | latent) for every latent state (the DP)."""
    return method in ("GL", "GLP") and (target == "all_exhausted" or (target == "at_least_2_exhausted" and n == 2))


def iqae_budget(q):
    """IQAE number used in the main table and plot: (ii) interpolated at 10% RMSE on the fine grid."""
    return q["interpolated"]["budget"], q["interpolated"]["ci95"]


MARKS = ("‡ = the design evaluates P(target | latent) for every latent state, i.e. it already contains the DP; "
         "for GL the latent normaliser equals the answer, so its budget reflects only the 5% defensive mixture, and "
         "for GLP only latent-sampling variance. Not a sampling result. § CMC: a query is one latent draw plus an "
         "exact conditional probability (its design is the DP); shown only to measure latent-sampling variance.")


def write_md(res, path):
    L = []
    w = L.append
    m = res["meta"]
    w("# Classical comparators for the n-country scaling study (Stage 2)\n")
    w(f"Generated by `analysis/benchmark_scaling_is.py` (commit `{m['commit']}`"
      f"{', with local modifications: ' + m['code_modified_since_commit'] if m['code_modified_since_commit'] else ''}"
      f", {m['date']}). Single regional factor, adb-base, countries cloned from KGZ/TJK, threshold T = 40n USD m "
      "(`jointloss/scaling.py`). Exact values from `scaling.targets`. Methods, derivations and the fairness "
      "discussion: `docs/SCALING_IS.md`.\n")
    w("**Quantum numbers are ideal (noiseless) emulation of IQAE measurement statistics, not hardware.** Query "
      "accounting: one classical query = one sampled 3-year portfolio term outcome (§ CMC: one latent draw plus an "
      "exact conditional probability); one quantum query = one application of the oracle A (a shot at Grover power "
      "k costs 2k + 1).\n")
    w("Labels and information levels: MC practical, black-box (simulator only); BB practical, black-box at the "
      "primitive level (mechanism-aware design: knows which variables are shared and the cap rule; no conditional "
      "term laws, no portfolio probabilities; not structure-agnostic); GL, GLP, CMC practical, structure-aware "
      "(the latent law and per-country conditional laws that the quantum oracle loads); DP exact; IQAE quantum, "
      "ideal emulation, oracle-assisted calibration (shots from the exact amplitude, as in scaling.qae_calls), "
      "RMSE-calibrated at both α (α changes only the stopping schedule; no 1 − α guarantee is implied). The oracle A "
      "exists only for P(all n exhausted) (`scaling.build_term_oracle`); IQAE numbers for the other two targets "
      "assume an oracle that has not been built. No classical estimator or design uses the exact answer or a pilot "
      "sample.\n")
    w(MARKS + "\n")
    w(f"Protocol. Classical: exact one-sample relative variance → budget relvar/0.01 (primary). Validation: "
      f"{m['reps']} independent replications at N = 1,000 and 10,000 queries; implied budget N (RMSE/0.1)² with a "
      f"95% percentile bootstrap ({m['n_boot']:,} resamples), printed only when the replications resolve the variance "
      "(U < 0.2, Tmax ≤ 0.2, |z_bias| ≤ 3.5, pooled/exact within [1/1.5, 1.5], zero-hit ≤ 5%; U = share of the exact "
      "second moment in latent states the whole experiment is expected to visit fewer than 10 times). IQAE: (i) team "
      f"rule (median over the standard sweep of mean calls × RMSE, / 0.1), {m['iqae_reps']} runs per point; (ii) calls "
      "at RMSE = 10% by log-log interpolation on an α-specific 16-point grid of precision targets (calibration stream, "
      f"{m['iqae_reps']} runs per point, bootstrap); (iii) the cheapest grid configuration with RMSE ≤ 10% on the "
      f"calibration stream, re-run on a fresh evaluation stream ({m['iqae_confirm_reps']} runs). Seeds: "
      "`SeedSequence(20261125, spawn_key=(domain, ids))`, tuning and evaluation in separate domains (keys in the JSON).\n")
    for target, title in (("all_exhausted", "P(all n bonds exhausted)"),
                          ("at_least_2_exhausted", "P(at least 2 bonds exhausted)"),
                          ("loss_exceed_T", "P(portfolio loss > 40n USD m)")):
        w(f"\n## Budget for 10% relative RMSE: {title}\n")
        w("Classical: exact-variance budget; in brackets the empirical implied budget [95% bootstrap] from 200 "
          "replications at N = 10,000 when they resolve it, else `unresolved (reason)`. IQAE: (ii) interpolated "
          "calls [95% bootstrap]. MC analytic. DP = median wall-clock of the exact DP for all six targets.\n")
        w("| n | a | MC | IQAE α=0.05 | IQAE α=1e-6 | BB (b) | GL (c) | GLP (c') | CMC (d) § | DP ms |")
        w("|---|---|---|---|---|---|---|---|---|---|")
        for n in NS:
            row = res["results"][str(n)][target]
            cells = [str(n), f"{row['a']:.3g}", fmt_b(row["mc_budget"])]
            for al in ("0.05", "1e-06"):
                b, ci = iqae_budget(row["iqae"][al])
                cells.append(fmt_ci(b, ci))
            for meth in CLASSICAL:
                c = row["classical"][meth]
                s = c["budgets"][str(BUDGETS[-1])]
                emp = (f"emp {fmt_ci(s['implied_budget'], s['implied_budget_ci95'])}" if s["resolved"]
                       else f"unresolved ({', '.join(s['unresolved_reasons'])})")
                mark = " ‡" if design_is_dp(meth, target, n) else ""
                cells.append(f"**{fmt_b(c['exact_budget'])}**{mark} ({emp})")
            cells.append(f"{1e3 * res['timing']['dp_seconds'][str(n)]:.2f}")
            w("| " + " | ".join(cells) + " |")
        w(f"\n### IQAE detail: {title}\n")
        w("(i) team rule [bootstrap]; (ii) interpolated at 10% RMSE [bootstrap]; (iii) tuned r*, then fresh runs at r*: "
          "mean calls, realised RMSE, bias, p95 and worst error, interval coverage.\n")
        w("| n | α | (i) team rule | (ii) interpolated | (iii) r* | calls at r* | RMSE | bias | p95 | worst | coverage |")
        w("|---|---|---|---|---|---|---|---|---|---|---|")
        for n in NS:
            row = res["results"][str(n)][target]
            for al, lab in (("0.05", "0.05"), ("1e-06", "1e-6")):
                q = row["iqae"][al]
                tc = q["tuned_confirmed"]
                tail = ("| - | - | - | - | - | - | - |" if tc is None else
                        f"| {tc['r']:.3g} | {fmt_b(tc['mean_calls'])} | {tc['rel_rmse']:.3f} | {tc['rel_bias']:+.3f} | "
                        f"{tc['p95_abs_rel_err']:.3f} | {tc['worst_abs_rel_err']:.3f} | {tc['ci_coverage']:.3f} |")
                w(f"| {n} | {lab} | {fmt_ci(q['team_rule']['budget'], q['team_rule']['ci95'])} | "
                  f"{fmt_ci(q['interpolated']['budget'], q['interpolated']['ci95'])} " + tail)
    w("\n## Validation of the classical budgets by replications\n")
    w("implied/exact = empirical implied budget over the exact-variance budget (1 is perfect agreement); U, Tmax, "
      "z_bias and pooled/exact as in the protocol. Unresolved cells are expected where the second moment lives in "
      "rarely visited latent states; the exact budget stands in for them.\n")
    w("| target | n | method | N | implied [95% CI] | implied/exact | U | Tmax | z_bias | pooled/exact | resolved |")
    w("|---|---|---|---|---|---|---|---|---|---|---|")
    for target in SI.TARGETS:
        for n in NS:
            for meth in CLASSICAL:
                c = res["results"][str(n)][target]["classical"][meth]
                for N in BUDGETS:
                    s = c["budgets"][str(N)]
                    w(f"| {target} | {n} | {meth} | {N:,} | {fmt_ci(s['implied_budget'], s['implied_budget_ci95'])} | "
                      f"{s['implied_over_exact']:.2f} | {s['unresolved_share']:.2f} | {s['errors']['tmax']:.2f} | "
                      f"{s['errors']['z_bias']:+.1f} | {s['pooled_over_exact']:.2f} | "
                      f"{'yes' if s['resolved'] else 'no: ' + ', '.join(s['unresolved_reasons'])} |")
    w("\n## Error distribution near 10% relative RMSE (fresh evaluation streams on both sides)\n")
    w("Classical: confirmation run of 200 replications at the exact 10% budget (minimum 2 queries), with U at that "
      "budget (U ≥ 0.2: the run cannot show the tail, non-diagnostic). IQAE: (iii), 400 fresh runs at the tuned r*. "
      "Relative errors: RMSE, bias ± standard error, median, 95th percentile, worst.\n")
    w("| target | n | method | queries | RMSE | bias ± se | median | p95 | worst | U | diagnostic |")
    w("|---|---|---|---|---|---|---|---|---|---|---|")
    for target in SI.TARGETS:
        for n in [k for k in (2, 5, 10, 20) if k in NS]:
            row = res["results"][str(n)][target]
            for al, lab in (("0.05", "IQAE α=0.05"), ("1e-06", "IQAE α=1e-6")):
                tc = row["iqae"][al]["tuned_confirmed"]
                if tc is None:
                    continue
                w(f"| {target} | {n} | {lab} | {fmt_b(tc['mean_calls'])} | {tc['rel_rmse']:.3f} | "
                  f"{tc['rel_bias']:+.3f} ± {tc['rel_bias_se']:.3f} | {tc['median_abs_rel_err']:.3f} | "
                  f"{tc['p95_abs_rel_err']:.3f} | {tc['worst_abs_rel_err']:.3f} | - | yes |")
            for meth in CLASSICAL:
                cf = row["classical"][meth]["confirmation"]
                if "skipped" in cf:
                    w(f"| {target} | {n} | {meth} | {fmt_b(cf['N'])} | not run ({cf['skipped']}) | | | | | | |")
                    continue
                e = cf["errors"]
                diag = "yes" if cf["unresolved_share"] < 0.2 else "no (U ≥ 0.2)"
                mark = " ‡" if design_is_dp(meth, target, n) else ""
                w(f"| {target} | {n} | {meth}{mark} | {fmt_b(cf['N'])} | {e['rel_rmse']:.3f} | "
                  f"{e['rel_bias']:+.3f} ± {e['rel_bias_se']:.3f} | {e['median_abs_rel_err']:.3f} | "
                  f"{e['p95_abs_rel_err']:.3f} | {e['worst_abs_rel_err']:.3f} | {cf['unresolved_share']:.2f} | {diag} |")
    v2 = res.get("n2_at_v2_budget") or {}
    if v2:
        any_ = next(iter(v2.values()))
        c = any_["v2_cited"]
        w("\n## n = 2, adb-base, P(both bonds exhausted) at the v2 equal budget\n")
        w(f"Each classical method gets exactly M = {any_['M']:,} queries ({res['meta']['reps']} replications). IW-IQAE "
          f"and the best v2 classical baseline are **cited** from `{c['source']}` (not recomputed here). The other "
          "four scenarios are outside this study (the n-country model runs at adb-base).\n")
        w("| method | queries | relative RMSE | exact RMSE | median | p95 | worst |")
        w("|---|---|---|---|---|---|---|")
        w(f"| IW-IQAE, brief proposal (v2, cited) | {any_['M']:,} (mean) | {c['IW-IQAE_rel_rmse']:.4f} | - | - | - | - |")
        w(f"| best v2 classical: {c['best_v2_classical'][1]} (cited) | {any_['M']:,} | {c['best_v2_classical'][0]:.4f} "
          "| - | - | - | - |")
        for meth in CLASSICAL:
            if meth in v2:
                e = v2[meth]["errors"]
                mark = " ‡" if design_is_dp(meth, "all_exhausted", 2) else (" §" if meth == "CMC" else "")
                w(f"| {meth} (this work){mark} | {v2[meth]['M']:,} | {e['rel_rmse']:.4f} | "
                  f"{v2[meth]['exact_rel_rmse_at_M']:.4f} | {e['median_abs_rel_err']:.4f} | {e['p95_abs_rel_err']:.4f} | "
                  f"{e['worst_abs_rel_err']:.4f} |")
        w("\nOnly BB is a sampling comparison here; ‡ and § as above.")
    w("\n## Weight diagnostics at N = 10,000\n")
    w("Exact efficiency = 1/(1 + relvar) (effective samples per query); variance reduction vs plain MC = "
      "((1 − a)/a)/relvar. ESS_y = (Σ f w)² / Σ (f w)² over the contributions (min and median over replications; "
      "medians overstate efficiency in heavy-tailed cells); largest share = max contribution / sum (median and worst "
      "replication). Kong's (Σ w)²/Σ w² over all weights measures proposal-vs-nominal mismatch, not efficiency, for "
      "rare events; reported for completeness only.\n")
    w("| target | n | method | exact efficiency | variance reduction vs MC | ESS_y min / median | largest share median / worst | Kong (mismatch) |")
    w("|---|---|---|---|---|---|---|---|")
    for target in SI.TARGETS:
        for n in NS:
            for meth in CLASSICAL:
                c = res["results"][str(n)][target]["classical"][meth]
                s = c["budgets"][str(BUDGETS[-1])]
                w(f"| {target} | {n} | {meth} | {c['exact_efficiency']:.3g} | {c['mc_variance_reduction']:.3g} | "
                  f"{s['ess_y_min']:,.0f} / {s['ess_y_median']:,.0f} | {s['max_share_median']:.2g} / "
                  f"{s['max_share_max']:.2g} | {s['kong_ess_w_median']:,.0f} |")
    w("\n## Black-box design (b): mechanism weights vs exact shares, P(all n exhausted)\n")
    w("π = the BB proposal's probability of each latent mechanism (designed from primitive parameters only). "
      "Exact share = that mechanism's share of the exact probability (computed afterwards, diagnostic only). "
      "Mechanisms with π < 0.01 and share < 0.01 omitted.\n")
    w("| n | mechanism: π / exact share |")
    w("|---|---|")
    for n in NS:
        d = res["results"][str(n)]["all_exhausted"]["classical"]["BB"]["bb_design"]
        parts = [f"{lab} {p:.2f}/{s:.2f}" for lab, p, s in zip(d["latent"], d["pi"], d["exact_share"])
                 if p >= 0.01 or s >= 0.01]
        w(f"| {n} | " + "; ".join(parts) + " |")
    w("\n## Wall-clock (CPU, one core, shared machine; classical only)\n")
    w("DP = exact conditional DP for all six targets. Sampling methods: design time + exact 10% budget at the "
      "measured per-query rate. No runtime is reported for IQAE: an emulation of measurement statistics says nothing "
      "about hardware run time.\n")
    w("| n | DP ms | BB ms (all_exhausted) | GL ms | GLP ms | CMC ms |")
    w("|---|---|---|---|---|---|")
    for n in NS:
        cells = [str(n), f"{1e3 * res['timing']['dp_seconds'][str(n)]:.2f}"]
        for meth in CLASSICAL:
            c = res["results"][str(n)]["all_exhausted"]["classical"][meth]
            k = f"{meth}|all_exhausted|{n}"
            tot = res["timing"]["design_seconds"][k] + c["exact_budget"] * res["timing"]["seconds_per_1e4"][k] / 1e4
            cells.append(f"{1e3 * tot:.3g}")
        w("| " + " | ".join(cells) + " |")
    if "reproduction" in res:
        rp = res["reproduction"]
        w("\n## Reproduction (analysis/reproduce_scaling.py → reproduction.json)\n")
        w(f"* validate_n2 max relative difference: {rp['validate_n2']['max_rel_diff']:.1e}")
        w(f"* CTMC cross-check n = 3, 4, 5: "
          f"{', '.join(f'{v:.1e}' for v in rp['ctmc_cross_check']['max_rel_diff_by_n'].values())}")
        t = rp["run_scaling_throwaway"]
        w(f"* run_scaling.py in a throwaway copy: targets max rel diff {t['targets_max_rel_diff']:.1e}; budget_10pct "
          f"{t['budget_10pct_max_rel_diff']:.1e}; IQAE sweep points {t['iqae_points_max_rel_diff']:.1e}")
        w(f"* team calibration replica at α = 0.05 vs committed qae_calls: max rel diff "
          f"{rp['iqae_team_calibration']['replica_alpha_0.05_vs_committed_max_rel_diff']:.1e} (100 runs per point; the "
          "IQAE budgets above come from a fresh 200-run calibration and differ from the committed figures by noise)")
    w("\n---\nAI use: generated by code written with Claude Code (Opus 5.5, Stage 2).")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def plot(res, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    SURF, INK, INK2, MUTED, GRID, AXIS = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"
    # categorical slots in fixed order (validated with the dataviz validator, adjacent pairs, light mode)
    series = [("MC", "Monte Carlo (analytic)", "#2a78d6", "-"),
              ("IQAE 0.05", "IQAE, α = 0.05 (emulated)", "#eb6834", "--"),
              ("IQAE 1e-06", "IQAE, α = 10⁻⁶ (emulated)", "#1baf7a", "--"),
              ("BB", "Black-box IS on primitives (b)", "#eda100", "-"),
              ("GL", "Latent-factor IS (c): design is the DP", "#e87ba4", ":"),
              ("GLP", "Latent-factor IS, parametric (c′)", "#008300", "-"),
              ("CMC", "Conditional MC (d), latent draws", "#6250d6", "-")]
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "DejaVu Sans"],
                         "font.size": 9})
    fig, ax = plt.subplots(figsize=(8.6, 5.4), dpi=170)
    fig.patch.set_facecolor(SURF)
    ax.set_facecolor(SURF)
    tgt = "all_exhausted"
    ends = []
    for key, label, col, ls in series:
        ys, lo, hi, emp = [], [], [], []
        for n in NS:
            row = res["results"][str(n)][tgt]
            if key == "MC":
                ys.append(row["mc_budget"]); lo.append(np.nan); hi.append(np.nan); emp.append(np.nan)
            elif key.startswith("IQAE"):
                b, ci = iqae_budget(row["iqae"][key.split()[1]])
                ys.append(b); lo.append(ci[0]); hi.append(ci[1]); emp.append(np.nan)
            else:
                c = row["classical"][key]
                s = c["budgets"][str(BUDGETS[-1])]
                ys.append(c["exact_budget"])
                ok = s["resolved"]
                emp.append(s["implied_budget"] if ok else np.nan)
                lo.append(s["implied_budget_ci95"][0] if ok else np.nan)
                hi.append(s["implied_budget_ci95"][1] if ok else np.nan)
        ys = np.array(ys)
        ax.plot(NS, ys, color=col, lw=2.0, ls=ls, solid_capstyle="round", dash_capstyle="round", zorder=3)
        ax.plot(NS, ys, ls="none", marker="o", ms=5.2, mfc=col, mec=SURF, mew=1.2, zorder=4)
        for x, e, l_, h_ in zip(NS, emp, lo, hi):
            if np.isfinite(l_):
                ax.plot([x, x], [l_, h_], color=col, lw=1.0, zorder=2, solid_capstyle="butt")
            if np.isfinite(e):
                ax.plot([x + 0.18], [e], marker="D", ms=3.4, mfc=SURF, mec=col, mew=1.1, zorder=5)
        ends.append((ys[-1], label, col))
    ax.set_yscale("log")
    ax.set_xlim(1.2, 25.5)
    ax.set_xticks(NS)
    ax.set_xlabel("countries in portfolio, n", color=INK2)
    ax.set_ylabel("queries for 10% relative RMSE (log scale)", color=INK2)
    ax.grid(True, which="major", axis="y", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(AXIS); ax.spines[s].set_linewidth(0.8)
    ax.tick_params(colors=MUTED, labelcolor=INK2, which="both")
    ax.set_title("Queries needed for 10% relative RMSE on P(all n bonds exhausted)", loc="left", color=INK,
                 fontsize=11, pad=10)
    ends.sort(key=lambda t: t[0])
    ly = [math.log10(e[0]) for e in ends]
    gap = 0.33
    for i in range(1, len(ly)):
        if ly[i] - ly[i - 1] < gap:
            ly[i] = ly[i - 1] + gap
    for (y, label, col), yl in zip(ends, ly):
        ax.plot([20.25, 20.75], [y, 10 ** yl], color=col, lw=0.8)
        ax.text(20.85, 10 ** yl, label, color=INK2, fontsize=8.2, va="center", ha="left")
    notes = ["Classical lines: exact-variance budgets. Open diamonds: empirical check from 200 replications "
             "(95% bootstrap), shown where the replications resolve the variance.",
             "(c), (c′), (d) use the information the quantum oracle loads; for this target their designs evaluate "
             "the exact conditional probabilities (the DP).",
             "IQAE: calls at 10% RMSE interpolated on a fine precision grid (95% bootstrap); ideal noiseless "
             "emulation, oracle-assisted calibration. The exact DP takes at most about 2 ms."]
    for i, s in enumerate(notes):
        fig.text(0.01, 0.056 - 0.021 * i, s, color=MUTED, fontsize=7.0, ha="left")
    fig.tight_layout(rect=(0, 0.075, 1, 1))
    fig.savefig(path, facecolor=SURF)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--quick", action="store_true", help="small run to test the pipeline (not for reporting)")
    ap.add_argument("--outdir", default=str(OUTDIR), help="output folder (default results/classical_extension)")
    ap.add_argument("--render-only", action="store_true",
                    help="re-render scaling_is.md and scaling_is_budget.png from the existing scaling_is.json")
    args = ap.parse_args()
    outdir = Path(args.outdir)
    global NS
    if args.render_only:
        res = json.loads((outdir / "scaling_is.json").read_text())
        NS = res["meta"]["ns"]
        write_md(res, outdir / "scaling_is.md")
        plot(res, outdir / "scaling_is_budget.png")
        print("re-rendered scaling_is.md and scaling_is_budget.png from scaling_is.json")
        return
    if args.quick:
        CFG.update(reps=20, iqae_reps=20, iqae_confirm_reps=40, n_boot=200, n_boot_interp=50)
        NS = [2, 5, 20]
    t_start = time.time()
    jobs = [("iqae", (n, t, al)) for n in NS for t in SI.TARGETS for al in ALPHAS]
    jobs += [("classical", (n, t, mth)) for n in NS for t in SI.TARGETS for mth in CLASSICAL]
    jobs += [("v2", (mth,)) for mth in CLASSICAL]
    results = {str(n): {t: {"classical": {}, "iqae": {}} for t in SI.TARGETS} for n in NS}
    v2 = {}
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init, initargs=(dict(CFG), NS)) as ex:
        for out in ex.map(_run, jobs, chunksize=1):
            if out.get("v2_job"):
                v2[out["method"]] = out
                print(f"  v2-budget n=2 {out['method']:4s} M={out['M']} rmse {out['errors']['rel_rmse']:.4f}", flush=True)
                continue
            slot = results[str(out["n"])][out["target"]]
            if "method" in out:
                slot["classical"][out["method"]] = out
                s = out["budgets"][str(BUDGETS[-1])]
                print(f"  classical n={out['n']:>2} {out['target']:22s} {out['method']:4s} exact {out['exact_budget']:.3g}"
                      f"  emp/exact {s['implied_over_exact']:.2f} {'ok' if s['resolved'] else 'unresolved'}", flush=True)
            else:
                slot["iqae"][str(out["alpha"])] = out
                print(f"  iqae      n={out['n']:>2} {out['target']:22s} alpha={out['alpha']:g} team "
                      f"{out['team_rule']['budget']:.3g} interp {out['interpolated']['budget']:.3g}", flush=True)
    for n in NS:
        t = targets(n)
        for tg in SI.TARGETS:
            results[str(n)][tg]["a"] = t[tg]
            results[str(n)][tg]["mc_budget"] = SI.mc_budget(t[tg])
    print("timing pass (serial) ...", flush=True)
    timing = timing_pass()
    timing = {k: {str(kk): vv for kk, vv in v.items()} for k, v in timing.items()}
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"], capture_output=True,
                            text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "--", "jointloss/scaling_is.py",
                            "jointloss/scaling.py", "jointloss/iqae.py", "analysis/benchmark_scaling_is.py"],
                           capture_output=True, text=True).stdout.strip()
    res = {"meta": {"commit": commit, "code_modified_since_commit": dirty or None,
                    "date": time.strftime("%Y-%m-%d %H:%M"), "python": platform.python_version(),
                    "numpy": np.__version__, "root_seed": ROOT, "domains": DOMAIN, "method_ids": METHOD_ID,
                    "target_ids": TARGET_ID, "alpha_ids": {str(k): v for k, v in ALPHA_ID.items()},
                    "budget_ids": {str(k): v for k, v in BUDGET_ID.items()}, "reps": CFG["reps"],
                    "iqae_reps": CFG["iqae_reps"], "iqae_confirm_reps": CFG["iqae_confirm_reps"],
                    "n_boot": CFG["n_boot"], "n_boot_interp": CFG["n_boot_interp"], "budgets": BUDGETS, "ns": NS,
                    "alphas": ALPHAS, "iqae_sweep": list(SI.IQAE_SWEEP),
                    "iqae_grid": {str(k): list(v) for k, v in SI.IQAE_GRID.items()}, "rel": REL,
                    "quick": args.quick, "methods": SI.METHODS, "workers": args.workers,
                    "ai_use": "Claude Code (Opus 5.5, Stage 2)"},
           "results": results, "timing": timing, "n2_at_v2_budget": v2}
    rp = OUTDIR / "reproduction.json"
    if rp.exists():
        res["reproduction"] = json.loads(rp.read_text())
    outdir.mkdir(parents=True, exist_ok=True)
    stem = "scaling_is_quick" if args.quick else "scaling_is"
    res["meta"]["seconds"] = round(time.time() - t_start, 1)
    (outdir / f"{stem}.json").write_text(json.dumps(res, indent=1, default=float))
    write_md(res, outdir / f"{stem}.md")
    plot(res, outdir / f"{stem}_budget.png")
    print(f"wrote {stem}.json, {stem}.md, {stem}_budget.png in {res['meta']['seconds']} s")


def _init(cfg, ns):
    CFG.update(cfg)
    global NS
    NS = ns


if __name__ == "__main__":
    main()
