"""Does answer-free stopping change the IQAE budgets of the Stage 2 n-country study?

Supports docs/SCALING_IS.md: section 2.7, caveat "The calibration is oracle-assisted", section 6 item 3 and section 8 "Provenance". Those places quote a re-calibration with the repo's
answer-free `iqae_adaptive`; this script and its output are the committed source of that statement.

Run from the repo root:
    python analysis/scaling_answer_free_check.py              full run, see "Runtime" below
    python analysis/scaling_answer_free_check.py --quick      smoke test (6 cells, 10-40 runs), writes *_quick.json
Options: --workers N (default 8), --out-dir DIR (default results/classical_extension; a relative DIR is taken from the repo root).
Writes ONLY scaling_answer_free_check.json into --out-dir. It reads, but never writes,
results/classical_extension/scaling_is.json (the committed oracle-assisted budgets). It never runs run_*.py and needs
neither the network nor the official benchmark package.
Runtime: 1.5 to 2 minutes with 8 workers (8 to 11 minutes of single-core time, depending on machine load; the n = 20
all_exhausted cells dominate).
The numbers do not depend on --workers.

The two stopping rules (IQAE is always an ideal, noiseless emulation of measurement statistics; cost = oracle queries,
a shot at Grover power k costs 2k+1):
  oracle-assisted (the committed budgets, `jointloss.iqae.iqae`): stop when the half-width of the amplitude interval is at
      most eps = r * a, with the exact amplitude a. alpha is split over T = int(log2(pi / (4 eps))) + 1 rounds.
  answer-free (`jointloss.iqae.iqae_adaptive`): stop when the half-width is at most max(r * lower bound of the interval,
      floor). The exact amplitude is not passed in; it enters only through the ideal circuit's shot probability
      sin^2((2k+1) phi). The floor is 1e-15 (effectively relative-only), as in the reviewer's check. T comes from the
      floor, so T = 50 in every cell, i.e. alpha is spent over more rounds than the oracle-assisted rule uses here.
      The comparison is therefore "the answer-free rule as shipped", not a pure change of the stopping threshold.

The three budget numbers of section 2.7 are computed with the repo's own functions (jointloss/scaling_is.py), so the
definitions are the committed ones; only the rule that generates the runs changes:
  (i)   team rule: SI.iqae_budget on the standard sweep SI.IQAE_SWEEP, bootstrap interval (SI.iqae_budget_bootstrap);
  (ii)  interpolated: SI.iqae_interpolated on the alpha-specific 16-point grid SI.IQAE_GRID[alpha], bootstrap interval;
  (iii) tuned, then confirmed: SI.iqae_cheapest on the (ii) stream, re-run on a fresh stream of 400 runs.

Part A, "replay_of_review_check": the original reviewer's check, rebuilt. Its design: the team rule (i) only, 100 runs per
sweep point, the oracle-assisted and the answer-free calibration each run once with its own stream (oracle-assisted:
`SI.iqae_runs`), three cells x two alpha: (n = 3, all_exhausted), (n = 10, all_exhausted), (n = 3, loss_exceed_T). It
compared two fresh calibrations, not the committed JSON. The review's own seed entropies are kept so that the replay is the
same experiment: [7, n, tag] (oracle-assisted) and [8, n, tag] (answer-free), tag = 50000 for alpha = 0.05 and 1 for 1e-6.
Part B, "cells": all 60 cells (n x 3 targets x 2 alpha) of the committed scaling_is.json, with fresh seeds. For each cell
the answer-free (i), (ii) and (iii) with 200 runs per point (400 for (iii)) are divided by the committed oracle-assisted
(i), (ii) and (iii). The 6 cells of Part A are flagged `review_cell`. Ratios above 1 mean the answer-free rule needs more
calls. Both sides carry sampling noise (committed 95% bootstrap intervals are copied beside the new ones): `z_log_ratio` is
ln(ratio) over the combined log-scale standard error implied by the two intervals, a rough guide only. Where the cheapest
grid point already has RMSE <= 10% the interpolated budget is that point's calls (an upper bound), and `bracketed` is false.
In the JSON the committed numbers sit under `oracle_assisted` and no result key contains the substring "commit" (a key that
does is classed as environment, not result, by analysis/compare_results.py, so a regeneration check would not enforce it).

Seeds: numpy SeedSequence(ROOT, spawn_key=(domain, alpha id, n, target id)) for Part B (domains and ids are written into the
JSON); the explicit entropies above for Part A. Re-running reproduces every number exactly on the same numpy/scipy build;
only keys containing "seconds" change.
Quantum numbers are ideal (noiseless) emulation, never hardware. No classical estimator is involved.
Written with Claude Code (Sonnet 5.5, Stage 3) while preparing the branch for review.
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

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from jointloss import scaling_is as SI                 # noqa: E402
from jointloss.iqae import iqae_adaptive               # noqa: E402
from jointloss.scaling import targets                  # noqa: E402

OUT_DIR = "results/classical_extension"
COMMITTED = REPO / "results" / "classical_extension" / "scaling_is.json"
ALPHAS = (0.05, 1e-6)
REL = 0.1                                               # 10% relative RMSE, as everywhere in Stage 2
ABS_FLOOR = 1e-15                                       # absolute floor of iqae_adaptive: effectively relative-only
ROOT = 20261126
DOMAIN = {"free_team": 1, "free_tune": 2, "free_confirm": 3, "boot": 4}
TARGET_ID = {"all_exhausted": 1, "at_least_2_exhausted": 2, "loss_exceed_T": 3}
ALPHA_ID = {0.05: 1, 1e-6: 2}
ALPHA_TAG = {0.05: 50000, 1e-6: 1}                      # int(alpha * 1e6), the tag of the review's seed entropies
REVIEW_CELLS = ((3, "all_exhausted"), (10, "all_exhausted"), (3, "loss_exceed_T"))
CFG = {"reps": 200, "confirm_reps": 400, "n_boot": 2000, "n_boot_interp": 500, "replay_reps": 100}
CFG_QUICK = {"reps": 20, "confirm_reps": 40, "n_boot": 200, "n_boot_interp": 50, "replay_reps": 10}
LABELS = {
    "oracle_assisted": "oracle-assisted calibration: ideal emulation, shots from the exact amplitude, stopping half-width "
                 "r x a (jointloss.iqae.iqae); the budgets of results/classical_extension/scaling_is.json",
    "answer_free": "answer-free stopping: ideal emulation, stop when the half-width is at most r x the interval's lower "
                   "bound (jointloss.iqae.iqae_adaptive); a is not passed in, only the circuit's shot probability",
    "query": "one oracle application of A; a shot at Grover power k costs 2k+1 (jointloss/iqae.py)",
    "ratio": "answer-free budget / committed oracle-assisted budget, same cell and same budget definition",
}


def fin(x):
    return x is not None and isinstance(x, (int, float)) and math.isfinite(x)


def stream(*key):
    return np.random.SeedSequence(ROOT, spawn_key=tuple(int(k) for k in key))


def free_runs(a, rng, alpha, reps, sweep, abs_amp=ABS_FLOOR):
    """Answer-free counterpart of SI.iqae_runs: `reps` runs of jointloss.iqae.iqae_adaptive at each relative target r.

    p1(k) is the ideal circuit's probability of reading 1 at Grover power k; the stop test never sees `a`.
    Returns (estimates, calls, covered) as arrays of shape (len(sweep), reps), like SI.iqae_runs."""
    phi = math.asin(math.sqrt(a))

    def p1(k):
        return math.sin((2 * k + 1) * phi) ** 2

    est = np.zeros((len(sweep), reps))
    calls = np.zeros((len(sweep), reps))
    cover = np.zeros((len(sweep), reps), dtype=bool)
    for j, r in enumerate(sweep):
        for t in range(reps):
            x = iqae_adaptive(p1, r, abs_amp, rng, alpha=alpha)
            est[j, t], calls[j, t] = x["estimate"], x["calls"]
            cover[j, t] = x["ci"][0] <= a <= x["ci"][1]
    return est, calls, cover


def alpha_split_rounds(eps, min_ratio=2.0):
    """T of jointloss/iqae.py: the number of rounds that alpha is split over, for a stopping half-width eps."""
    return int(np.log(min_ratio * np.pi / 8 / eps) / np.log(min_ratio)) + 1


def interp_boot(gest, gcalls, a, grid, rng, B):
    """95% percentile bootstrap of the interpolated budget (runs resampled within each grid point)."""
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


def log_se(ci):
    """Standard error of ln(budget) implied by a 95% interval, or None."""
    if ci is None or len(ci) != 2 or not (fin(ci[0]) and fin(ci[1])) or ci[0] <= 0 or ci[1] <= ci[0]:
        return None
    return (math.log(ci[1]) - math.log(ci[0])) / (2 * 1.96)


def compare(free, free_ci, comm, comm_ci):
    """Answer-free budget against the committed one: ratio, interval overlap and a rough z on the log scale."""
    out = {"ratio_free_over_oracle_assisted": None, "ci95_overlap": None, "z_log_ratio": None}
    if not (fin(free) and fin(comm) and comm > 0 and free > 0):
        return out
    out["ratio_free_over_oracle_assisted"] = free / comm
    if len(free_ci) == 2 and len(comm_ci) == 2 and all(fin(v) for v in list(free_ci) + list(comm_ci)):
        out["ci95_overlap"] = bool(max(free_ci[0], comm_ci[0]) <= min(free_ci[1], comm_ci[1]))
    sf, sc = log_se(free_ci), log_se(comm_ci)
    if sf is not None and sc is not None:
        out["z_log_ratio"] = math.log(free / comm) / math.sqrt(sf ** 2 + sc ** 2)
    return out


# ------------------------------------------------------------------------------------------------ Part A
def replay_job(job):
    """The review's check for one cell: team rule (i), 100 runs per sweep point, one calibration per rule."""
    n, target, alpha, reps = job
    a = targets(n)[target]
    ent_using, ent_free = [7, n, ALPHA_TAG[alpha]], [8, n, ALPHA_TAG[alpha]]
    t0 = time.perf_counter()
    est, calls, cover = SI.iqae_runs(a, np.random.default_rng(np.random.SeedSequence(ent_using)), alpha, reps)
    c_using = SI.iqae_budget(est, calls, a, REL)
    fest, fcalls, fcover = free_runs(a, np.random.default_rng(np.random.SeedSequence(ent_free)), alpha, reps,
                                     SI.IQAE_SWEEP)
    c_free = SI.iqae_budget(fest, fcalls, a, REL)
    return {"n": n, "target": target, "alpha": alpha, "a": a, "reps": reps,
            "seed_entropy_oracle_assisted": ent_using, "seed_entropy_answer_free": ent_free,
            "team_budget_oracle_assisted": c_using, "team_budget_answer_free": c_free,
            "ratio_free_over_oracle_assisted": c_free / c_using,
            "ci_coverage_mean_oracle_assisted": float(cover.mean()), "ci_coverage_mean_answer_free": float(fcover.mean()),
            "emulation_seconds": time.perf_counter() - t0}


# ------------------------------------------------------------------------------------------------ Part B
def cell_job(job):
    """Answer-free (i), (ii), (iii) for one cell, and their comparison with the committed oracle-assisted ones."""
    n, target, alpha, cfg, comm = job
    aid, tid = ALPHA_ID[alpha], TARGET_ID[target]
    a = targets(n)[target]
    if abs(a / comm["a"] - 1) > 1e-12:
        raise RuntimeError(f"amplitude of n={n} {target} differs from the committed one")
    t0 = time.perf_counter()
    reps = cfg["reps"]
    out = {"n": n, "target": target, "alpha": alpha, "a": a, "review_cell": (n, target) in REVIEW_CELLS,
           "seeds": {}, "oracle_assisted": {}, "answer_free": {}, "comparison": {}}
    # (i) team rule on the standard sweep
    key = (DOMAIN["free_team"], aid, n, tid)
    est, calls, cover = free_runs(a, np.random.default_rng(stream(*key)), alpha, reps, SI.IQAE_SWEEP)
    boot = np.random.default_rng(stream(DOMAIN["boot"], 10 + aid, n, tid))
    b, lo, hi = SI.iqae_budget_bootstrap(est, calls, a, boot, REL, n_boot=cfg["n_boot"])
    out["seeds"]["team"] = list(key)
    out["answer_free"]["team_rule"] = {
        "budget": b, "ci95": [lo, hi], "ci_coverage_min_over_points": float(cover.mean(axis=1).min()),
        "points": [{"r": r, "mean_calls": float(calls[j].mean()), "ci_coverage": float(cover[j].mean()),
                    **SI.error_summary(est[j], a)} for j, r in enumerate(SI.IQAE_SWEEP)]}
    # (ii) interpolation and (iii) selection on the calibration (tuning) stream of the alpha-specific grid
    grid = SI.IQAE_GRID[alpha]
    key = (DOMAIN["free_tune"], aid, n, tid)
    gest, gcalls, gcover = free_runs(a, np.random.default_rng(stream(*key)), alpha, reps, grid)
    pts = SI.iqae_grid_points(gest, gcalls, a, grid)
    v, note = SI.iqae_interpolated(pts, REL)
    ci = interp_boot(gest, gcalls, a, grid, np.random.default_rng(stream(DOMAIN["boot"], 20 + aid, n, tid)),
                     cfg["n_boot_interp"])
    out["seeds"]["tune"] = list(key)
    out["answer_free"]["interpolated"] = {"budget": v, "ci95": ci, "note": note, "bracketed": note == "bracketed",
                                          "ci_coverage_min_over_points": float(gcover.mean(axis=1).min()),
                                          "points": pts}
    star = SI.iqae_cheapest(pts, REL)
    if star is not None:
        key = (DOMAIN["free_confirm"], aid, n, tid)
        cest, ccalls, ccover = free_runs(a, np.random.default_rng(stream(*key)), alpha, cfg["confirm_reps"],
                                         (star["r"],))
        out["seeds"]["confirm"] = list(key)
        out["answer_free"]["tuned_confirmed"] = {"r": star["r"], "tuning_mean_calls": star["mean_calls"],
                                                 "tuning_rel_rmse": star["rel_rmse"], "mean_calls": float(ccalls.mean()),
                                                 "max_calls": float(ccalls.max()), "ci_coverage": float(ccover.mean()),
                                                 **SI.error_summary(cest[0], a)}
    else:
        out["answer_free"]["tuned_confirmed"] = None
    # the committed oracle-assisted numbers of the same cell, and the comparison
    ct = comm["team_rule"]
    ci_ = comm["interpolated"]
    tc = comm["tuned_confirmed"]
    out["oracle_assisted"] = {"team_rule": {"budget": ct["budget"], "ci95": ct["ci95"]},
                        "interpolated": {"budget": ci_["budget"], "ci95": ci_["ci95"], "note": ci_["note"],
                                         "bracketed": ci_["note"] == "bracketed"},
                        "tuned_confirmed": None if tc is None else {"r": tc["r"], "mean_calls": tc["mean_calls"],
                                                                    "rel_rmse": tc["rel_rmse"]}}
    af = out["answer_free"]
    out["comparison"]["team_rule"] = compare(af["team_rule"]["budget"], af["team_rule"]["ci95"], ct["budget"], ct["ci95"])
    out["comparison"]["interpolated"] = compare(af["interpolated"]["budget"], af["interpolated"]["ci95"],
                                                ci_["budget"], ci_["ci95"])
    out["comparison"]["interpolated"]["both_bracketed"] = bool(af["interpolated"]["bracketed"] and
                                                               out["oracle_assisted"]["interpolated"]["bracketed"])
    tcf = af["tuned_confirmed"]
    out["comparison"]["tuned_confirmed"] = compare(None if tcf is None else tcf["mean_calls"], [],
                                                   None if tc is None else tc["mean_calls"], [])
    out["alpha_split_rounds_T"] = {"answer_free": alpha_split_rounds(ABS_FLOOR),
                                   "oracle_assisted_at_r_max": alpha_split_rounds(max(SI.IQAE_SWEEP) * a),
                                   "oracle_assisted_at_r_min": alpha_split_rounds(min(SI.IQAE_SWEEP) * a)}
    out["emulation_seconds"] = time.perf_counter() - t0
    return out


def _run(job):
    return replay_job(job[1]) if job[0] == "replay" else cell_job(job[1])


# ------------------------------------------------------------------------------------------------ summaries
def spread(vals):
    v = [x for x in vals if fin(x)]
    if not v:
        return None
    return {"count": len(v), "min": min(v), "median": float(np.median(v)), "max": max(v)}


def summarise(cells):
    def block(sel):
        out = {}
        for k in ("team_rule", "interpolated", "tuned_confirmed"):
            r = [c["comparison"][k]["ratio_free_over_oracle_assisted"] for c in sel]
            out[k] = {"ratio_free_over_oracle_assisted": spread(r),
                      "ratio_above_1": sum(1 for x in r if fin(x) and x > 1), "ratio_below_1": sum(1 for x in r if fin(x) and x < 1)}
            if k != "tuned_confirmed":                        # (iii) is a single fresh run per cell: no interval to form a z from
                z = [c["comparison"][k]["z_log_ratio"] for c in sel]
                out[k]["z_log_ratio_within_1.96"] = {"within": sum(1 for x in z if fin(x) and abs(x) <= 1.96),
                                                     "of": sum(1 for x in z if fin(x))}
        out["interpolated_both_bracketed"] = {
            "ratio_free_over_oracle_assisted": spread([c["comparison"]["interpolated"]["ratio_free_over_oracle_assisted"]
                                                 for c in sel if c["comparison"]["interpolated"]["both_bracketed"]])}
        out["interpolated_answer_free_not_bracketed_cells"] = sum(1 for c in sel
                                                                  if not c["answer_free"]["interpolated"]["bracketed"])
        out["interpolated_oracle_assisted_not_bracketed_cells"] = sum(1 for c in sel
                                                                if not c["oracle_assisted"]["interpolated"]["bracketed"])
        out["answer_free_min_ci_coverage"] = min(min(c["answer_free"]["team_rule"]["ci_coverage_min_over_points"],
                                                     c["answer_free"]["interpolated"]["ci_coverage_min_over_points"])
                                                 for c in sel)
        out["cells"] = len(sel)
        return out
    res = {"all_cells": block(cells), "review_cells_only": block([c for c in cells if c["review_cell"]]),
           "by_alpha": {str(al): block([c for c in cells if c["alpha"] == al]) for al in ALPHAS}}
    return res


def clean(o):
    """JSON-safe copy: numpy scalars to Python, non-finite floats to None (so that two runs compare equal)."""
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.bool_, bool)):
        return bool(o)
    if isinstance(o, (np.integer, int)):
        return int(o)
    if isinstance(o, (np.floating, float)):
        return float(o) if math.isfinite(float(o)) else None
    return o


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--quick", action="store_true", help="smoke test: the 6 review cells, 10-40 runs per point")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out-dir", default=OUT_DIR, help="output folder (default results/classical_extension)")
    args = ap.parse_args()
    out_dir = Path(args.out_dir)
    if not out_dir.is_absolute():
        out_dir = REPO / out_dir
    cfg = dict(CFG_QUICK if args.quick else CFG)
    t0 = time.time()
    committed = json.loads(COMMITTED.read_text(encoding="utf-8"))
    ns = [int(n) for n in committed["results"]]
    cells = [(n, t, al) for n in ns for t in TARGET_ID for al in ALPHAS]
    if args.quick:
        cells = [c for c in cells if (c[0], c[1]) in REVIEW_CELLS]
    cells.sort(key=lambda c: (targets(c[0])[c[1]], c[0], c[1], c[2]))             # smallest amplitude (most expensive) first
    jobs = [("cell", (n, t, al, cfg, committed["results"][str(n)][t]["iqae"][str(al)] | {"a": committed["results"][str(n)][t]["a"]}))
            for n, t, al in cells]
    jobs += [("replay", (n, t, al, cfg["replay_reps"])) for n, t in REVIEW_CELLS for al in ALPHAS]
    cell_res, replay_res = {}, {}
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for (kind, args_), out in zip(jobs, ex.map(_run, jobs, chunksize=1)):
            if kind == "replay":
                replay_res[(out["n"], out["target"], out["alpha"])] = out
                print(f"  replay n={out['n']:>2} {out['target']:14s} alpha={out['alpha']:g} oracle-assisted "
                      f"{out['team_budget_oracle_assisted']:.3g} answer-free {out['team_budget_answer_free']:.3g} "
                      f"ratio {out['ratio_free_over_oracle_assisted']:.2f}", flush=True)
            else:
                cell_res[(out["n"], out["target"], out["alpha"])] = out
                c = out["comparison"]
                f = lambda x: "nan" if x is None else f"{x:.2f}"
                print(f"  cell   n={out['n']:>2} {out['target']:22s} alpha={out['alpha']:g} ratio (i) "
                      f"{f(c['team_rule']['ratio_free_over_oracle_assisted'])} (ii) {f(c['interpolated']['ratio_free_over_oracle_assisted'])} "
                      f"(iii) {f(c['tuned_confirmed']['ratio_free_over_oracle_assisted'])}", flush=True)
    ordered = [cell_res[(n, t, al)] for n in ns for t in TARGET_ID for al in ALPHAS if (n, t, al) in cell_res]
    replay = [replay_res[(n, t, al)] for n, t in REVIEW_CELLS for al in ALPHAS]
    ratios = [r["ratio_free_over_oracle_assisted"] for r in replay]
    res = {
        "meta": {
            "title": "Answer-free stopping versus the committed oracle-assisted IQAE budgets (ideal emulation, oracle queries)",
            "script": "analysis/scaling_answer_free_check.py", "quick": bool(args.quick),
            "supports": "docs/SCALING_IS.md section 2.7 caveat 1, section 6 item 3, section 8 Provenance",
            "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
            "labels": LABELS,
            "oracle_assisted_source": {"file": "results/classical_extension/scaling_is.json",
                                 "commit": committed["meta"]["commit"], "root_seed": committed["meta"]["root_seed"],
                                 "iqae_reps": committed["meta"]["iqae_reps"],
                                 "iqae_confirm_reps": committed["meta"]["iqae_confirm_reps"]},
            "config": {**cfg, "rel": REL, "abs_floor_answer_free": ABS_FLOOR, "alphas": list(ALPHAS), "ns": ns,
                       "targets": list(TARGET_ID), "sweep": list(SI.IQAE_SWEEP),
                       "grids": {str(k): list(v) for k, v in SI.IQAE_GRID.items()},
                       "review_cells": [{"n": n, "target": t} for n, t in REVIEW_CELLS]},
            "seeds": {"part_B_root_entropy": ROOT, "part_B_scheme": "SeedSequence(root, spawn_key=(domain, alpha id, n, target id))",
                      "domains": DOMAIN, "alpha_ids": {str(k): v for k, v in ALPHA_ID.items()}, "target_ids": TARGET_ID,
                      "part_A": "SeedSequence([7, n, tag]) oracle-assisted, SeedSequence([8, n, tag]) answer-free; "
                                "tag = int(alpha * 1e6), per-cell entropies are listed in the replay block",
                      "alpha_tags": {str(k): v for k, v in ALPHA_TAG.items()}},
            "rule_differences": {
                "stop_test": "oracle-assisted: half-width <= r x a (exact a); answer-free: half-width <= max(r x lower bound, floor)",
                "alpha_split": "alpha / T per round, T = int(log2(pi / (4 eps))) + 1; oracle-assisted eps = r x a, answer-free eps = floor",
                "answer_free_T": alpha_split_rounds(ABS_FLOOR)},
            "total_seconds": time.time() - t0},
        "replay_of_review_check": {
            "design": "team rule (i) only, replay_reps runs per sweep point, standard sweep; the oracle-assisted and the answer-free "
                      "calibration each run once with their own stream; compares two fresh calibrations (not the committed JSON)",
            "cells": replay, "ratio_free_over_oracle_assisted": spread(ratios)},
        "cells": ordered,
        "summary": summarise(ordered)}
    out_dir.mkdir(parents=True, exist_ok=True)
    name = "scaling_answer_free_check_quick.json" if args.quick else "scaling_answer_free_check.json"
    with open(out_dir / name, "w") as fh:
        json.dump(clean(res), fh, indent=1)
    print(f"wrote {name} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
