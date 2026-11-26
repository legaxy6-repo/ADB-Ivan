"""Independent IQAE check: a separately written IW-IQAE sweep on adb-base and its comparison with the committed benchmark.

Supports docs/CLASSICAL_EXTENSION.md (Stage 1). Cleaned-up copy, rebuilt with Claude Code (Sonnet 5.5, Stage 3), of a separate agent's scratch sweep of Stage 1:
  * Summary item 2 and section 5.4: the number of sweep runs with relative error above 50% and, for each such run, whether the final IQAE confidence
    interval contained the true value (JSON key "gross_error_runs");
  * section 6, bullet "Independent IQAE sweep": own tilt, seeds 777, 36 cells x 20,000 runs on adb-base for the brief's proposal
    and the single-parameter tilt; mean calls, median and p95 against the committed benchmark's sweep, and the RMSE where it is
    outlier-dominated (key "comparison_with_benchmark_sweep");
  * section 7, item 8: the list of numbers that used to come from uncommitted scratch scripts.

Run from the repo root:
    python analysis/independent_iqae_check.py --workers 8     full run, 1-2 minutes with 8 worker processes (about 8-9 CPU minutes)
    python analysis/independent_iqae_check.py --quick         smoke test, a few seconds (500 runs in 8 of the 36 cells)
Writes ONLY into --out-dir (default results/classical_extension; a relative path is resolved against the repo root):
independent_iqae_check.json (--quick: independent_iqae_check_quick.json). It reads, but never writes,
results/classical_extension/tilt_benchmark.json (key sweep_adb_base, the committed benchmark's sweep) and it never runs run_*.py.

What is independent. The sweep is written separately from analysis/benchmark_tilt.py: its own exponential tilt (bisection on theta, below),
its own cell statistics, its own seeds. It deliberately does NOT import jointloss/tilt.py or analysis/benchmark_tilt.py. It reuses only the
exact model (jointloss.model), the weighted encoding (jointloss.weighted.brief_proposal / encode) and the emulated IQAE (jointloss.iqae.iqae),
exactly the pieces the weighted oracle is made of. The check therefore tests the sweep driver, the proposal and the seeds, not IQAE itself.

Design (adb-base, target both_exhausted_prob, 3-year term, grid delta = 0.25, shots = 100 per round, min_ratio 2 as in the repo)
  proposals  brief  q = 0.5 p + 0.5 normalise(p * loss)               (jointloss.weighted.brief_proposal)
             tilt   q ~ p exp(theta * loss), E_q[loss] = L_max / 3   (own bisection; L_max = largest 3-year term loss)
  sweep      rel in RELS x proposal x alpha in (0.05, 1e-6) = 9 x 2 x 2 = 36 cells, 20,000 independent IQAE runs per cell,
             stopping threshold eps = rel x exact encoded amplitude (the label "practical*" of benchmark_tilt.py), rel on a FIXED grid
  per run    estimate, final confidence interval (both multiplied back by scale x W), calls (one query = one application of A; a shot at
             Grover power k costs 2k+1), rounds
All quantum numbers are ideal (noiseless) measurement-statistics emulation counted in oracle queries, never hardware.

Seeds: numpy SeedSequence([777, cell_index]) -> default_rng, one stream per cell used sequentially, cell_index = position in
itertools.product(RELS, PROPOSALS, ALPHAS); the entropy of every cell is written into the JSON. No other random numbers are drawn, so the
output does not depend on --workers. Only keys containing "seconds" (wall-clock) change between runs on the same BLAS configuration.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):    # before numpy: exact sums must not depend on BLAS threads
    os.environ.setdefault(_v, "1")

import argparse
import itertools
import json
import platform
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import scipy

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from jointloss import model                                               # noqa: E402
from jointloss.iqae import iqae                                           # noqa: E402
from jointloss.weighted import brief_proposal, encode                    # noqa: E402

SEED = 777                                   # entropy of every cell: SeedSequence([SEED, cell_index])
SCENARIO = "adb-base"
J = 4                                        # both_exhausted_prob
DELTA = 0.25                                 # log-weight grid used by the repo
SHOTS = 100                                  # shots per IQAE round (repo default)
RELS = (0.2, 0.1, 0.07, 0.05, 0.04, 0.03, 0.02, 0.015, 0.01)
PROPOSALS = ("brief", "tilt")
ALPHAS = (0.05, 1e-6)
RUNS = 20000
GROSS = 0.5                                  # "gross error": |relative error| above 50%
QUICK_RUNS, QUICK_RELS = 500, (0.2, 0.05)
CELLS = [(i, rel, prop, alpha) for i, (rel, prop, alpha) in enumerate(itertools.product(RELS, PROPOSALS, ALPHAS))]
OUT_NAME = "independent_iqae_check"
LABEL = ("practical* (ideal emulation, counted in oracle queries; the stopping threshold eps = rel x exact encoded amplitude as in "
         "analysis/benchmark_tilt.py, rel on a fixed grid, not calibrated; one query = one application of A, a shot at Grover power k "
         "costs 2k+1)")


# ------------------------------------------------------------------ own exponential tilt (does not use jointloss/tilt.py)
def own_tilt_proposal(sc, p, frac=1.0 / 3.0):
    """q(s) = p(s) exp(theta loss(s)) / Z with E_q[loss] = frac * L_max, L_max = largest 3-year term loss; theta by bisection
    (run to the floating-point resolution of theta; the achieved E_q[loss] is returned next to its target)."""
    loss = model.annual_loss(sc)
    l_max = float(np.max(model.term_losses(sc)[2]))
    target = l_max * frac
    top = loss.max()

    def mean_loss(theta):
        w = p * np.exp(theta * (loss - top))                  # exponent <= 0: no overflow
        return float((w * loss).sum() / w.sum())

    lo, hi = 0.0, 1.0
    assert mean_loss(lo) < target
    while mean_loss(hi) < target:
        hi *= 2.0
        assert hi < 1e4
    for _ in range(400):
        mid = 0.5 * (lo + hi)
        if mean_loss(mid) < target:
            lo = mid
        else:
            hi = mid
        if hi - lo <= 1e-16 * hi:
            break
    theta = 0.5 * (lo + hi)
    w = p * np.exp(theta * (loss - top))
    return w / w.sum(), theta, mean_loss(theta), target


def setup():
    sc = model.SCENARIOS[SCENARIO]
    p = model.annual_distribution(sc)
    F = model.target_functions(sc)
    truth = float(model.exact_targets(sc)[J])
    q_tilt, theta, mean_loss, target = own_tilt_proposal(sc, p)
    props = {}
    for name, q in (("brief", brief_proposal(sc, p)), ("tilt", q_tilt)):
        assert np.all(q[p > 0] > 0), name
        enc = encode(sc, J, q, DELTA, p, F)
        assert abs(enc["bias_rel"]) < 1e-9, (name, enc["bias_rel"])
        props[name] = {"a": enc["a"], "scale": enc["scale"], "a_enc": enc["a_enc"], "W": enc["W"], "gain": enc["gain"],
                       "bias_rel": enc["bias_rel"], "L_bits": enc["L_bits"],
                       "max_abs_log_snap": float(np.max(np.abs(np.log(enc["q"] / q))))}
    tilt = {"rule": "q ~ p exp(theta loss), E_q[loss] = L_max / 3, theta by bisection (own code, no import of jointloss/tilt.py)",
            "theta": theta, "mean_annual_loss_under_tilt": mean_loss, "mean_annual_loss_target": target}
    return truth, props, tilt


# ------------------------------------------------------------------ one cell (runs in a worker process)
def run_cell(task):
    idx, rel, prop, alpha, a_enc, scale, W, truth, runs = task
    rng = np.random.default_rng(np.random.SeedSequence([SEED, idx]))
    eps = rel * a_enc
    est, lo, hi = np.empty(runs), np.empty(runs), np.empty(runs)
    calls, rounds = np.empty(runs, dtype=np.int64), np.empty(runs, dtype=np.int64)
    t0 = time.perf_counter()
    for i in range(runs):
        r = iqae(a_enc, eps, rng, alpha=alpha, shots=SHOTS)
        est[i] = r["estimate"] * scale * W
        lo[i] = r["ci"][0] * scale * W
        hi[i] = r["ci"][1] * scale * W
        calls[i] = r["calls"]
        rounds[i] = r["rounds"]
    seconds = time.perf_counter() - t0

    e = (est - truth) / truth
    ae = np.abs(e)
    cov = (lo <= truth) & (truth <= hi)                       # the final interval contains the true value
    big = ae > GROSS
    c = calls.astype(float)
    cq = np.percentile(c, [5, 50, 95])
    sq = e ** 2
    cell = {
        "cell_index": idx, "proposal": prop, "alpha": alpha, "rel_target": rel, "runs": runs,
        "seed_entropy": [SEED, idx], "eps_abs_on_encoded_amplitude": eps,
        "calls": {"mean": float(c.mean()), "std": float(c.std(ddof=1)), "min": float(c.min()), "p5": float(cq[0]),
                  "p50": float(cq[1]), "p95": float(cq[2]), "max": float(c.max())},
        "rounds_max": int(rounds.max()),
        "rel_rmse": float(np.sqrt(sq.mean())), "rel_bias": float(e.mean()),
        "median_abs_rel_err": float(np.median(ae)), "p95_abs_rel_err": float(np.percentile(ae, 95)),
        "worst_abs_rel_err": float(ae.max()),
        "n_err_gt_50pct": int(big.sum()), "n_err_gt_10pct": int((ae > 0.1).sum()),
        "n_gross_overestimates": int((e > GROSS).sum()), "n_gross_underestimates": int((e < -GROSS).sum()),
        "rel_rmse_excluding_gross_runs": float(np.sqrt(sq[~big].mean())),
        "share_of_squared_error_from_gross_runs": float(sq[big].sum() / sq.sum()),
        "ci_coverage": float(cov.mean()), "n_ci_miss": int((~cov).sum()),
        "n_gross_ci_contains_truth": int((big & cov).sum()),
        "max_abs_rel_err_over_rel_target_among_runs_covering_truth": float(ae[cov].max() / rel) if cov.any() else None,
        "cell_seconds": seconds}
    gross = [{"cell_index": idx, "proposal": prop, "alpha": alpha, "rel_target": rel, "run_index": int(i),
              "rel_error": float(e[i]), "ci_rel_lo": float(lo[i] / truth - 1.0), "ci_rel_hi": float(hi[i] / truth - 1.0),
              "ci_contains_truth": bool(cov[i]), "calls": int(calls[i])} for i in np.nonzero(big)[0]]
    return idx, cell, gross


# ------------------------------------------------------------------ comparison with the committed benchmark's sweep
def label(c):
    return f"{c['proposal']}|alpha={c['alpha']:g}|rel={c['rel_target']:g}"


def committed_sweep(path):
    if not Path(path).is_file():
        raise SystemExit(f"{path} not found: the comparison needs the committed benchmark results (results/classical_extension/tilt_benchmark.json)")
    with open(path) as f:
        d = json.load(f)
    sw = d["sweep_adb_base"]
    assert sw["scenario"] == SCENARIO and not d["meta"]["quick_mode"]
    return d, {(c["proposal"], c["alpha"], c["rel_target"]): c for c in sw["cells"]}, sw["runs_per_cell"]


def _pair(a, b):
    return {"independent": a, "benchmark": b, "rel_diff": a / b - 1.0 if b else None}


def compare_cells(cells, committed, n_committed):
    rows = []
    for c in cells:
        k = committed[(c["proposal"], c["alpha"], c["rel_target"])]
        m, kc = k["metrics"], k["calls"]
        mean = _pair(c["calls"]["mean"], kc["mean"])
        se = float(np.sqrt(c["calls"]["std"] ** 2 / c["runs"] + kc["std"] ** 2 / n_committed))
        mean["z"] = (c["calls"]["mean"] - kc["mean"]) / se
        lo95, hi95 = m["rel_rmse_ci95_bootstrap"]
        rmse = _pair(c["rel_rmse"], m["rel_rmse"])
        rmse.update(benchmark_ci95_bootstrap=[lo95, hi95], independent_inside_benchmark_ci95=bool(lo95 <= c["rel_rmse"] <= hi95))
        rows.append({"cell_index": c["cell_index"], "proposal": c["proposal"], "alpha": c["alpha"], "rel_target": c["rel_target"],
                     "mean_calls": mean,
                     "calls_median": _pair(c["calls"]["p50"], kc["p50"]), "calls_p95": _pair(c["calls"]["p95"], kc["p95"]),
                     "median_abs_rel_err": _pair(c["median_abs_rel_err"], m["median_abs_rel_err"]),
                     "p95_abs_rel_err": _pair(c["p95_abs_rel_err"], m["p95_abs_rel_err"]),
                     "rel_rmse": rmse,
                     "n_err_gt_50pct": {"independent": c["n_err_gt_50pct"], "benchmark": m["n_err_gt_50pct"]},
                     "ci_coverage": {"independent": c["ci_coverage"], "benchmark": k["ci_coverage"]},
                     "independent_share_of_squared_error_from_gross_runs": c["share_of_squared_error_from_gross_runs"]})
    return rows


def _spread(rows, key, field="rel_diff", thresholds=(("0p5pct", 0.005), ("1pct", 0.01), ("2pct", 0.02))):
    """Spread of |field| over the cells: maximum (and where), median, and how many cells exceed each threshold."""
    d = np.array([abs(r[key][field]) for r in rows])
    out = {"max_abs": float(d.max()), "max_cell": label(rows[int(np.argmax(d))]), "median_abs": float(np.median(d)), "n_cells": int(len(d))}
    out.update({f"n_cells_abs_above_{name}": int((d > t).sum()) for name, t in thresholds})
    return out


def summarize_comparison(rows):
    s = {key: _spread(rows, key) for key in ("mean_calls", "calls_median", "calls_p95", "median_abs_rel_err", "p95_abs_rel_err")}
    s["mean_calls_z"] = _spread(rows, "mean_calls", "z", thresholds=(("2", 2.0), ("3", 3.0)))
    s["max_abs_rel_diff_over_calls_and_error_median_p95"] = max(s[k]["max_abs"] for k in
                                                                ("calls_median", "calls_p95", "median_abs_rel_err", "p95_abs_rel_err"))
    for tag, sel in (("alpha_1e-06", [r for r in rows if r["alpha"] == 1e-6]), ("alpha_0.05", [r for r in rows if r["alpha"] == 0.05])):
        if not sel:
            continue
        s["rel_rmse_" + tag] = {**_spread(sel, "rel_rmse"),
                                "n_cells_independent_inside_benchmark_ci95": int(sum(r["rel_rmse"]["independent_inside_benchmark_ci95"] for r in sel)),
                                "n_cells_with_gross_runs_in_either_sweep": int(sum(r["n_err_gt_50pct"]["independent"] > 0 or
                                                                                   r["n_err_gt_50pct"]["benchmark"] > 0 for r in sel)),
                                "independent_share_of_squared_error_from_gross_runs_min": float(min(
                                    r["independent_share_of_squared_error_from_gross_runs"] for r in sel)),
                                "independent_share_of_squared_error_from_gross_runs_max": float(max(
                                    r["independent_share_of_squared_error_from_gross_runs"] for r in sel))}
    s["n_err_gt_50pct_totals"] = {who: {prop: int(sum(r["n_err_gt_50pct"][who] for r in rows if r["proposal"] == prop))
                                        for prop in PROPOSALS} for who in ("independent", "benchmark")}
    return s


# ------------------------------------------------------------------ report
def gross_summary(cells, gross):
    n_runs = int(sum(c["runs"] for c in cells))
    out = {"threshold_abs_rel_error": GROSS, "n_runs": n_runs, "n_gross": len(gross),
           "n_gross_ci_contains_truth": int(sum(g["ci_contains_truth"] for g in gross)),
           "n_gross_ci_misses_truth": int(sum(not g["ci_contains_truth"] for g in gross)),
           "n_gross_overestimates": int(sum(g["rel_error"] > 0 for g in gross)),
           "n_gross_underestimates": int(sum(g["rel_error"] < 0 for g in gross)),
           "worst_abs_rel_err": float(max(abs(g["rel_error"]) for g in gross)) if gross else 0.0,
           "by_proposal": {p: int(sum(g["proposal"] == p for g in gross)) for p in PROPOSALS},
           "by_alpha": {f"{a:g}": int(sum(g["alpha"] == a for g in gross)) for a in ALPHAS},
           "n_runs_by_alpha": {f"{a:g}": int(sum(c["runs"] for c in cells if c["alpha"] == a)) for a in ALPHAS},
           "n_cells_with_gross_runs": int(sum(c["n_err_gt_50pct"] > 0 for c in cells)),
           "n_ci_miss_all_runs": int(sum(c["n_ci_miss"] for c in cells)),
           "largest_rel_target": float(max(c["rel_target"] for c in cells)),
           "rounds_max_over_cells": int(max(c["rounds_max"] for c in cells))}
    cov = [c["max_abs_rel_err_over_rel_target_among_runs_covering_truth"] for c in cells
           if c["max_abs_rel_err_over_rel_target_among_runs_covering_truth"] is not None]
    out["max_abs_rel_err_over_rel_target_among_runs_covering_truth"] = float(max(cov)) if cov else None
    out["structural_reason"] = ("IQAE stops when the half-width of the amplitude interval is at most eps = rel x encoded amplitude "
                                "(max_iter, 200 rounds, is never reached: rounds_max_over_cells), so a run whose final interval contains "
                                "the truth has relative error at most rel_target; every rel_target of the sweep is below the 50% "
                                "threshold, hence a run above it cannot contain the truth")
    out["covering_runs_within_rel_target"] = bool(cov and max(cov) <= 1.0 + 1e-9)
    out["runs"] = gross
    return out


def build_args():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--quick", action="store_true", help=f"smoke test: {QUICK_RUNS} runs in the cells with rel in {QUICK_RELS}; writes *_quick.json")
    ap.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 1), help="worker processes (default min(8, cpu count))")
    ap.add_argument("--out-dir", default="results/classical_extension",
                    help="output directory, relative paths are resolved against the repository root")
    ap.add_argument("--benchmark-json", default="results/classical_extension/tilt_benchmark.json",
                    help="committed benchmark whose sweep_adb_base is compared (relative paths resolved against the repository root)")
    return ap.parse_args()


def under_repo(p):
    p = Path(p)
    return p if p.is_absolute() else REPO / p


def main():
    args = build_args()
    runs = QUICK_RUNS if args.quick else RUNS
    cells_cfg = [c for c in CELLS if c[1] in QUICK_RELS] if args.quick else CELLS
    out_dir = under_repo(args.out_dir)
    bench, committed, n_committed = committed_sweep(under_repo(args.benchmark_json))      # fail fast, before the simulation
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    truth, props, tilt = setup()
    tasks = [(i, rel, prop, alpha, props[prop]["a_enc"], props[prop]["scale"], props[prop]["W"], truth, runs)
             for i, rel, prop, alpha in cells_cfg]
    tasks.sort(key=lambda t: (t[3] < 1e-3, t[1] < 0.03), reverse=True)     # costlier cells first (only the schedule, not the streams)
    done = {}

    def collect(res):
        idx, cell, gross = res
        done[idx] = (cell, gross)
        print(f"[{time.time() - t0:6.1f}s] cell {idx:2d} {cell['proposal']:5s} alpha={cell['alpha']:<6g} rel={cell['rel_target']:<5g}"
              f" calls {cell['calls']['mean']:9.0f}  >50%: {cell['n_err_gt_50pct']:2d}", flush=True)

    if args.workers > 1:
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            for res in ex.map(run_cell, tasks):
                collect(res)
    else:
        for t in tasks:
            collect(run_cell(t))
    order = [i for i, *_ in cells_cfg]
    cells = [done[i][0] for i in order]
    gross = [g for i in order for g in done[i][1]]

    rows = compare_cells(cells, committed, n_committed)
    cb = bench["scenarios"][SCENARIO]
    committed_setup = {
        "theta": cb["exact"]["theta"], "theta_abs_diff": abs(tilt["theta"] - cb["exact"]["theta"]),
        "encode": {prop: {k: cb["iw_iqae"][f"{prop}|alpha=0.05"]["encode"][k] for k in ("a_enc", "W", "gain", "L_bits")} for prop in PROPOSALS}}
    committed_setup["encode_rel_diff"] = {prop: {k: props[prop][k] / committed_setup["encode"][prop][k] - 1.0
                                                 for k in ("a_enc", "W", "gain")} for prop in PROPOSALS}
    committed_setup["encode_L_bits_equal"] = all(props[p]["L_bits"] == committed_setup["encode"][p]["L_bits"] for p in PROPOSALS)
    assert max(abs(v) for d in committed_setup["encode_rel_diff"].values() for v in d.values()) < 1e-9, committed_setup
    assert committed_setup["encode_L_bits_equal"]

    g = gross_summary(cells, gross)
    cmp_summary = summarize_comparison(rows)
    elapsed = time.time() - t0
    res = {
        "meta": {
            "title": "Independent IW-IQAE sweep on adb-base (own tilt) and its comparison with the committed benchmark (ideal emulation)",
            "script": "analysis/independent_iqae_check.py", "quick_mode": bool(args.quick),
            "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
            "scenario": SCENARIO, "target": model.TARGETS[J], "delta": DELTA, "shots_per_round": SHOTS,
            "config": {"rel_grid": [c[1] for c in cells_cfg if c[2] == PROPOSALS[0] and c[3] == ALPHAS[0]], "proposals": list(PROPOSALS),
                       "alphas": list(ALPHAS), "runs_per_cell": runs, "n_cells": len(cells_cfg), "gross_error_threshold": GROSS},
            "seeds": {"entropy": SEED, "scheme": "numpy.random.SeedSequence([777, cell_index]) -> default_rng, one stream per cell used "
                                                   "sequentially; cell_index = position in itertools.product(RELS, PROPOSALS, ALPHAS) "
                                                   "of the full 36-cell grid (also in --quick)"},
            "label": LABEL,
            "compared_with": "results/classical_extension/tilt_benchmark.json -> sweep_adb_base (same proposal, alpha, rel; "
                             f"{n_committed} runs per cell; evaluation entropy {bench['meta']['seeds']['evaluation_entropy']})",
            "query_accounting": "one query = one application of the state-preparation oracle A; a shot at Grover power k costs 2k+1 (jointloss/iqae.py)",
            "elapsed_seconds_wall": elapsed},
        "setup": {"truth": truth, "tilt": tilt, "encode": props, "consistency_with_benchmark": committed_setup},
        "headline": {"n_cells": len(cells), "runs_per_cell": runs, "n_runs": g["n_runs"], "n_runs_error_above_50pct": g["n_gross"],
                     "n_of_them_with_ci_containing_truth": g["n_gross_ci_contains_truth"],
                     "mean_calls_max_abs_rel_diff_vs_benchmark": cmp_summary["mean_calls"]["max_abs"],
                     "calls_and_error_median_p95_max_abs_rel_diff_vs_benchmark": cmp_summary["max_abs_rel_diff_over_calls_and_error_median_p95"]},
        "cells": cells,
        "gross_error_runs": g,
        "comparison_with_benchmark_sweep": {"source": "results/classical_extension/tilt_benchmark.json -> sweep_adb_base",
                                            "benchmark_runs_per_cell": n_committed, "rel_diff": "independent / benchmark - 1",
                                            "summary": cmp_summary, "cells": rows}}
    name = OUT_NAME + ("_quick" if args.quick else "") + ".json"
    with open(out_dir / name, "w") as f:
        json.dump(res, f, indent=1)
    print(f"wrote {out_dir / name}  ({elapsed:.0f} s): {g['n_gross']} runs above 50% error, {g['n_gross_ci_contains_truth']} of them "
          f"with an interval that contains the truth")


if __name__ == "__main__":
    main()
