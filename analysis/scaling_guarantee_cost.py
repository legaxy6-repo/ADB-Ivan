"""What would a 1 - 1e-6 guarantee of 10% accuracy cost IQAE, compared with its RMSE-calibrated budget? (ideal emulation)

Supports docs/SCALING_IS.md, section 2.7, caveat "Both alpha are RMSE-calibrated": "A budget at alpha = 1e-6
carries no 1 - 1e-6 guarantee of 10% accuracy; a reviewer measured that such a guarantee would cost about 4.8x more", and the
"Provenance" bullet of the limitations, which listed that figure among the reviewer figures without a script.

Run from the repo root:
    python analysis/scaling_guarantee_cost.py [--workers 8] [--out-dir DIR]     full run, about 5 min with 8 workers (shared machine)
    python analysis/scaling_guarantee_cost.py --quick                           smoke test, about 20 s (not for reporting)
Writes ONLY into --out-dir (default results/classical_extension; a relative path is taken relative to the repo root):
scaling_guarantee_cost.json (--quick: scaling_guarantee_cost_quick.json). No input files, no network, no run_*.py.

Quantity. IQAE (jointloss/iqae.py: ideal, noiseless emulation of measurement statistics, never hardware; oracle-assisted, because
the stopping half-width is eps = r x the exact value, as in scaling.qae_calls; one query = one application of the oracle A, a
shot at Grover power k costs 2k + 1) at confidence level alpha = 1e-6 stops when the half-width of its confidence interval is
at most eps = r a. With r = 0.10 the interval contains the truth with probability >= 1 - 1e-6, so |estimate - a| <= 0.10 a with
probability >= 1 - 1e-6: a GUARANTEE of 10% accuracy. The budgets of docs/SCALING_IS.md instead calibrate r so that the realised
relative RMSE is 10% ("RMSE-calibrated": alpha only changes the stopping schedule). This script measures, in mean oracle calls
and in P(|relative error| > 10%), the guarantee point (r = 0.10) against the RMSE-calibrated point:
  (tuned)  r* = the cheapest point (fewest mean calls) of a fine geometric grid of r whose realised relative RMSE is <= 10% on a
           TUNING stream; its mean calls, RMSE and P(|error| > 10%) are then measured on a separate EVALUATION stream. This is
           the reviewer's construction (a fine-grid calibration, then a fresh run at r*), here with r* derived, not assumed;
  (interp) the calls at realised RMSE = 10% by log-log interpolation between the first pair of grid points that brackets 10%
           (the definition of the budget in the tables of docs/SCALING_IS.md, section 2.7 (ii)), with a bootstrap interval.
IQAE's mean calls are a staircase in r (the schedule moves in steps of about 2-3x), so "the calls at 10% RMSE" depends on how
the point is defined; the ratio is therefore reported for both definitions, and the tuning stream is large (RMSE at r* is only
about 1% under 10%) so that the selection of r* is stable.
Ratio = mean calls at the guarantee point / mean calls at the RMSE-calibrated point, with standard error (delta method and
bootstrap). Primary cell: n = 2, P(all n exhausted), adb-base (the one target with a built oracle, and the reviewer's cell).
Scope check: the same procedure on n in {2, 5, 10, 20} x the three targets of the scaling study (smaller run counts).
Comparator: plain Monte Carlo under the normal approximation needs z^2 x its RMSE budget for a 10% half-width at confidence
1 - alpha (z = two-sided normal quantile): an analytic number, optimistic for rare events, shown for scale only.
IQAE stays independent of jointloss/scaling_is.py: only jointloss.iqae.iqae and jointloss.scaling.targets are used.

Independence and determinism. Every random stream is a numpy SeedSequence([ENTROPY, cell, role, point, chunk]) with fixed
entropies (TUNE_ENTROPY for calibration, EVAL_ENTROPY for the two evaluation streams, BOOT_ENTROPY for the bootstrap); streams
are cut into chunks of STREAM_CHUNK runs seeded separately, so the numbers do not depend on --workers. Re-running reproduces
the JSON exactly on the same numpy/scipy build (only keys containing "seconds" change).

This work was done with Claude Code (Sonnet 5.5, Stage 3).
"""
import argparse
import json
import math
import platform
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import scipy
from scipy.stats import beta, norm

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from jointloss.iqae import iqae                      # noqa: E402
from jointloss.scaling import targets                # noqa: E402

ALPHA = 1e-6                    # IQAE confidence level (the official entry's; the scaling study's second level)
REL = 0.10                      # accuracy asked for: 10% relative; guarantee point r = REL, RMSE target = REL
GRID = tuple(float(x) for x in np.geomspace(2.0, 0.25, 28))      # precision targets r (half-width r a) of the calibration sweep
TUNE_ENTROPY, EVAL_ENTROPY, BOOT_ENTROPY = 5150201, 5150202, 5150203
ROLE = {"calibration": 0, "guarantee": 1, "tuned": 2}
STREAM_CHUNK = 10_000
OUT_DIR = Path("results") / "classical_extension"
# primary cell first; the others are the scope check (n in {2, 5, 10, 20} x the three targets of the scaling study)
CELLS = [(2, "all_exhausted")] + [(n, t) for n in (2, 5, 10, 20) for t in ("all_exhausted", "at_least_2_exhausted", "loss_exceed_T")
                                  if (n, t) != (2, "all_exhausted")]
CONFIG = {"full": dict(primary_cal=20_000, primary_eval=40_000, scope_cal=1_000, scope_eval=4_000, n_boot=500),
          "quick": dict(primary_cal=400, primary_eval=800, scope_cal=100, scope_eval=200, n_boot=50)}
LABELS = {"IQAE": "quantum, ideal (noiseless) emulation of measurement statistics; oracle-assisted (stopping half-width = r x "
                  "the exact value); query = one application of the state-preparation oracle A (a shot at Grover power k costs 2k+1)",
          "plain MC": "practical, black-box; analytic normal approximation only (not simulated here)"}


# ------------------------------------------------------------------------------------------------ emulation (workers)
def run_chunk(job):
    """`runs` independent emulated IQAE runs at precision target r (eps = r x exact value), alpha = ALPHA."""
    cell_i, r, runs, key = job
    n, target = CELLS[cell_i]
    a = targets(n)[target]
    rng = np.random.default_rng(np.random.SeedSequence(list(key)))
    est, calls = np.empty(runs), np.empty(runs)
    cov, rounds = np.empty(runs, dtype=bool), np.empty(runs, dtype=np.int64)
    for i in range(runs):
        x = iqae(a, r * a, rng, alpha=ALPHA)
        est[i], calls[i], cov[i], rounds[i] = x["estimate"], x["calls"], x["ci"][0] <= a <= x["ci"][1], x["rounds"]
    return est, calls, cov, rounds


def stream_jobs(cell_i, role, point, r, runs, entropy):
    """One stream of `runs` runs at r, cut into independently seeded chunks: [(cell, r, chunk_runs, seed key), ...]."""
    jobs, done, c = [], 0, 0
    while done < runs:
        m = min(STREAM_CHUNK, runs - done)
        jobs.append((cell_i, r, m, (entropy, cell_i, ROLE[role], point, c)))
        done, c = done + m, c + 1
    return jobs


def gather(results, n_chunks_list):
    """Concatenate the chunk results of consecutive streams: returns one (est, calls, cov, rounds) per stream."""
    out, k = [], 0
    for m in n_chunks_list:
        parts = results[k:k + m]
        k += m
        out.append(tuple(np.concatenate([p[j] for p in parts]) for j in range(4)))
    return out


# ------------------------------------------------------------------------------------------------ statistics
def clopper_pearson(k, n, conf=0.95):
    a = 1.0 - conf
    lo = 0.0 if k == 0 else float(beta.ppf(a / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - a / 2, k + 1, n - k))
    return lo, hi


def jnum(x):
    x = float(x)
    return x if math.isfinite(x) else None


def boot_means(x, rng, B, step=25):
    """B bootstrap means of the 1-d sample x."""
    N, out = len(x), np.empty(B)
    for s in range(0, B, step):
        k = min(step, B - s)
        out[s:s + k] = x[rng.integers(0, N, size=(k, N))].mean(axis=1)
    return out


def boot_rmse(e, rng, B, step=25):
    """B bootstrap relative RMSEs of the 1-d relative-error sample e."""
    N, sq, out = len(e), e ** 2, np.empty(B)
    for s in range(0, B, step):
        k = min(step, B - s)
        out[s:s + k] = np.sqrt(sq[rng.integers(0, N, size=(k, N))].mean(axis=1))
    return out


def summarise(sample, a, rng, B):
    """Error and cost summary of one evaluation stream of emulated IQAE runs."""
    est, calls, cov, rounds = sample
    e = (est - a) / a
    ae = np.abs(e)
    N = len(e)
    k = int(np.sum(ae > REL))
    lo, hi = clopper_pearson(k, N)
    rm = boot_rmse(e, rng, B)
    return {"runs": N, "mean_calls": float(calls.mean()), "mean_calls_se": float(calls.std(ddof=1) / math.sqrt(N)),
            "calls_p5_p50_p95": [float(q) for q in np.quantile(calls, [0.05, 0.5, 0.95])],
            "rel_rmse": float(np.sqrt(np.mean(e ** 2))),
            "rel_rmse_ci95_bootstrap": [float(q) for q in np.quantile(rm, [0.025, 0.975])],
            "rel_bias": float(e.mean()), "median_abs_rel_err": float(np.median(ae)),
            "p95_abs_rel_err": float(np.quantile(ae, 0.95)), "max_abs_rel_err": float(ae.max()),
            "p_err_gt_10pct": k / N, "n_err_gt_10pct": k, "p_err_gt_10pct_ci95_clopper_pearson": [lo, hi],
            "ci_coverage": float(cov.mean()), "max_rounds": int(rounds.max())}


def grid_stats(est, calls, a):
    """Per grid point: mean calls and realised relative RMSE of the calibration stream (arrays of shape (J, runs))."""
    return calls.mean(axis=1), np.sqrt(np.mean(((est - a) / a) ** 2, axis=1))


def cheapest_index(cm, rmse):
    """Grid index with the fewest mean calls among the points whose realised relative RMSE is <= REL (None if none)."""
    ok = np.flatnonzero(rmse <= REL)
    return int(ok[np.argmin(cm[ok])]) if len(ok) else None


def interpolated_calls(cm, rmse):
    """Mean calls at realised relative RMSE = REL: log-log interpolation between the first pair of grid points (ordered
    by mean calls) that brackets REL. NaN if REL is not bracketed; the cheapest point if it already reaches REL."""
    o = np.argsort(cm, kind="stable")
    c, e = cm[o], rmse[o]
    if e[0] <= REL:
        return float(c[0])
    for i in range(len(c) - 1):
        if e[i] > REL >= e[i + 1]:
            t = math.log(e[i] / REL) / math.log(e[i] / e[i + 1])
            return math.exp(math.log(c[i]) + t * math.log(c[i + 1] / c[i]))
    return float("nan")


def boot_calibration(est, calls, a, rng, B):
    """Bootstrap the calibration (runs resampled within each grid point): interpolated calls and the selected index."""
    J, R = est.shape
    interp, sel = np.full(B, np.nan), np.full(B, -1)
    for b in range(B):
        idx = rng.integers(0, R, size=(J, R))
        cm, rm = grid_stats(np.take_along_axis(est, idx, 1), np.take_along_axis(calls, idx, 1), a)
        interp[b] = interpolated_calls(cm, rm)
        j = cheapest_index(cm, rm)
        sel[b] = -1 if j is None else j
    return interp, sel


def ratio_block(G, C, boot):
    """G / C with the delta-method SE (independent samples) and bootstrap SE and 95% interval of the ratio.
    G, C = (mean, se); boot = array of bootstrap ratios."""
    v = G[0] / C[0]
    boot = boot[np.isfinite(boot)]
    return {"value": float(v), "se_delta_method": float(v * math.hypot(G[1] / G[0], C[1] / C[0])),
            "se_bootstrap": float(boot.std(ddof=1)), "ci95_bootstrap": [float(q) for q in np.quantile(boot, [0.025, 0.975])],
            "bootstrap_replicates": int(len(boot))}


def analyse_cell(ci, cal, gar, tun, cfg, j_star, cal_runs, eval_runs):
    """Everything reported for one cell, from the calibration grid streams, the guarantee stream and the stream at r*."""
    n, target = CELLS[ci]
    a = targets(n)[target]
    B = cfg["n_boot"]
    rng = lambda *k: np.random.default_rng(np.random.SeedSequence([BOOT_ENTROPY, ci, *k]))     # noqa: E731
    est = np.vstack([c[0] for c in cal])
    calls = np.vstack([c[1] for c in cal])
    cm, rm = grid_stats(est, calls, a)
    pe = np.array([np.mean(np.abs((c[0] - a) / a) > REL) for c in cal])
    interp = interpolated_calls(cm, rm)
    b_interp, b_sel = boot_calibration(est, calls, a, rng(0), B)
    ok = np.isfinite(b_interp)
    cal_out = {"stream": "tuning", "runs_per_grid_point": cal_runs,
               "grid_points": [{"r": GRID[j], "mean_calls": float(cm[j]), "rel_rmse": float(rm[j]),
                                "p_err_gt_10pct": float(pe[j])} for j in range(len(GRID))],
               "interpolated_calls_at_rmse_10pct": jnum(interp),
               "interpolated_ci95_bootstrap": ([float(q) for q in np.quantile(b_interp[ok], [0.025, 0.975])]
                                               if ok.sum() > 1 else None),
               "interpolated_bootstrap_replicates": int(ok.sum())}
    out = {"n": n, "target": target, "exact_value": a, "evaluation_runs": eval_runs}
    g = summarise(gar, a, rng(1), B)
    g_boot = boot_means(gar[1], rng(2), B)
    out["guarantee_point"] = {"r": REL, "stopping_half_width_over_exact_value": REL, "alpha": ALPHA, **g}
    ratios = {}
    if j_star is not None:
        t = summarise(tun, a, rng(3), B)
        t_boot = boot_means(tun[1], rng(4), B)
        sel_share = float(np.mean(b_sel == j_star))
        cal_out.update({"r_star": GRID[j_star], "r_star_grid_index": j_star, "r_star_calibration_mean_calls": float(cm[j_star]),
                        "r_star_calibration_rel_rmse": float(rm[j_star]),
                        "next_coarser_grid_point_rel_rmse": float(rm[j_star - 1]) if j_star > 0 else None,
                        "bootstrap_share_selecting_same_r_star": sel_share,
                        "bootstrap_selected_r_values": {f"{GRID[j]:.6g}": int(np.sum(b_sel == j)) for j in np.unique(b_sel) if j >= 0}})
        out["rmse_calibrated_point"] = {"r": GRID[j_star], "stream": "evaluation (fresh, separate from tuning)", **t}
        ratios["guarantee_over_rmse_calibrated_point"] = ratio_block(
            (g["mean_calls"], g["mean_calls_se"]), (t["mean_calls"], t["mean_calls_se"]), g_boot / t_boot)
    if np.isfinite(interp):
        ratios["guarantee_over_interpolated_budget"] = ratio_block(
            (g["mean_calls"], g["mean_calls_se"]), (interp, float(np.std(b_interp[ok], ddof=1))),
            (g_boot[:len(b_interp)] / b_interp))
    out["calibration"] = cal_out
    out["ratios"] = ratios
    return out


# ------------------------------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--quick", action="store_true", help="small run counts (smoke test; writes scaling_guarantee_cost_quick.json)")
    ap.add_argument("--workers", type=int, default=8, help="worker processes (default 8; the numbers do not depend on it)")
    ap.add_argument("--out-dir", default=str(OUT_DIR), help="output folder; relative paths are taken relative to the repo root")
    args = ap.parse_args()
    out_dir = Path(args.out_dir)
    if not out_dir.is_absolute():
        out_dir = REPO / out_dir
    cfg = CONFIG["quick" if args.quick else "full"]
    t0 = time.time()
    runs_of = lambda ci: (cfg["primary_cal"], cfg["primary_eval"]) if ci == 0 else (cfg["scope_cal"], cfg["scope_eval"])   # noqa: E731
    order = sorted(range(len(CELLS)), key=lambda ci: (ci != 0, -CELLS[ci][0]))            # heavy cells first (load balance only)

    # phase 1: calibration grids (tuning streams) and the guarantee point (evaluation stream) of every cell
    jobs, layout = [], []                    # layout: (cell, role, point, number of chunks)
    for ci in order:
        cal_runs, eval_runs = runs_of(ci)
        for j, r in enumerate(GRID):
            js = stream_jobs(ci, "calibration", j, r, cal_runs, TUNE_ENTROPY)
            jobs += js
            layout.append((ci, "calibration", j, len(js)))
        js = stream_jobs(ci, "guarantee", 0, REL, eval_runs, EVAL_ENTROPY)
        jobs += js
        layout.append((ci, "guarantee", 0, len(js)))
    print(f"phase 1: {len(jobs)} chunks, {len(CELLS)} cells", flush=True)
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        res1 = gather(list(ex.map(run_chunk, jobs, chunksize=1)), [m for *_, m in layout])
        t1 = time.time() - t0
        cal = {ci: [None] * len(GRID) for ci in range(len(CELLS))}
        gar = {}
        for (ci, role, j, _), s in zip(layout, res1):
            if role == "calibration":
                cal[ci][j] = s
            else:
                gar[ci] = s
        # selection of the RMSE-calibrated point r* on the tuning stream, then phase 2: its fresh evaluation stream
        j_star, jobs2, layout2 = {}, [], []
        for ci in order:
            n, target = CELLS[ci]
            a = targets(n)[target]
            cm, rm = grid_stats(np.vstack([c[0] for c in cal[ci]]), np.vstack([c[1] for c in cal[ci]]), a)
            j_star[ci] = cheapest_index(cm, rm)
            if j_star[ci] is not None:
                js = stream_jobs(ci, "tuned", j_star[ci], GRID[j_star[ci]], runs_of(ci)[1], EVAL_ENTROPY)
                jobs2 += js
                layout2.append((ci, len(js)))
        print(f"phase 2: {len(jobs2)} chunks; phase 1 took {t1:.0f} s", flush=True)
        res2 = gather(list(ex.map(run_chunk, jobs2, chunksize=1)), [m for _, m in layout2])
    tun = {ci: s for (ci, _), s in zip(layout2, res2)}
    t2 = time.time() - t0

    cells = []
    for ci in range(len(CELLS)):
        cal_runs, eval_runs = runs_of(ci)
        cells.append(analyse_cell(ci, cal[ci], gar[ci], tun.get(ci), cfg, j_star[ci], cal_runs, eval_runs))
        c = cells[-1]
        rr = c["ratios"]
        print(f"  n={c['n']:>2} {c['target']:22s} guarantee calls {c['guarantee_point']['mean_calls']:.4g}  "
              + "  ".join(f"{k.split('_over_')[1]}: {v['value']:.3f} +- {v['se_bootstrap']:.3f}" for k, v in rr.items()), flush=True)

    z = float(norm.isf(ALPHA / 2))
    p = cells[0]
    head = {"cell": {"n": p["n"], "target": p["target"], "scenario": "adb-base"},
            "alpha": ALPHA, "accuracy_asked": REL,
            "guarantee_over_rmse_calibrated_point": p["ratios"].get("guarantee_over_rmse_calibrated_point"),
            "guarantee_over_interpolated_budget": p["ratios"].get("guarantee_over_interpolated_budget"),
            "r_star": p["calibration"].get("r_star"),
            "p_err_gt_10pct_at_rmse_calibrated_point": (p["rmse_calibrated_point"]["p_err_gt_10pct"]
                                                        if "rmse_calibrated_point" in p else None),
            "p_err_gt_10pct_at_guarantee_point": {k: p["guarantee_point"][k] for k in
                                                  ("p_err_gt_10pct", "n_err_gt_10pct", "runs", "p_err_gt_10pct_ci95_clopper_pearson")},
            "rel_rmse_at_guarantee_point": p["guarantee_point"]["rel_rmse"]}
    for key in ("guarantee_over_rmse_calibrated_point", "guarantee_over_interpolated_budget"):
        vals = [c["ratios"][key]["value"] for c in cells if key in c["ratios"]]
        head[f"{key}_range_over_all_cells"] = {"min": min(vals), "max": max(vals), "cells": len(vals)} if vals else None
    res = {"meta": {"script": "analysis/scaling_guarantee_cost.py", "generated_with": "Claude Code (Sonnet 5.5, Stage 3)",
                    "quick_mode": bool(args.quick), "python": platform.python_version(), "numpy": np.__version__,
                    "scipy": scipy.__version__, "alpha": ALPHA, "accuracy_asked": REL, "grid_r": list(GRID),
                    "config": cfg, "stream_chunk": STREAM_CHUNK,
                    "cells": [{"n": n, "target": t} for n, t in CELLS], "primary_cell_index": 0,
                    "seeds": {"tuning_entropy": TUNE_ENTROPY, "evaluation_entropy": EVAL_ENTROPY, "bootstrap_entropy": BOOT_ENTROPY,
                              "scheme": "numpy.random.SeedSequence([ENTROPY, cell, role, point, chunk]); role: " + json.dumps(ROLE)
                                        + "; bootstrap: SeedSequence([BOOT_ENTROPY, cell, k])"},
                    "labels": LABELS,
                    "definitions": {"guarantee point": "IQAE at alpha = 1e-6 with half-width eps = 0.10 x exact value: the "
                                                       "interval holds the truth with probability >= 1 - 1e-6",
                                    "rmse_calibrated_point": "cheapest grid point (fewest mean calls) with realised relative "
                                                             "RMSE <= 10% on the tuning stream, re-run on a fresh evaluation stream",
                                    "interpolated_budget": "mean calls at realised relative RMSE = 10%, log-log interpolation "
                                                           "on the tuning grid (section 2.7 (ii) of docs/SCALING_IS.md)"},
                    "phase1_calibration_and_guarantee_seconds": t1, "phase2_tuned_point_evaluation_seconds": t2 - t1,
                    "elapsed_seconds": time.time() - t0},
           "headline": head,
           "plain_mc_normal_approx": {"confidence": 1 - ALPHA, "z_two_sided": z, "budget_multiplier_z_squared": z * z,
                                      "meaning": "plain MC, CLT: N for a 10% half-width at confidence 1 - alpha = z^2 x N for 10% "
                                                 "relative RMSE; optimistic for rare events, analytic, not simulated"},
           "cells": cells}
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = "scaling_guarantee_cost_quick" if args.quick else "scaling_guarantee_cost"
    with open(out_dir / f"{stem}.json", "w") as f:
        json.dump(res, f, indent=1, allow_nan=False)
    print(f"wrote {stem}.json in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
