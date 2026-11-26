"""Stage 2 follow-up: does the 95% percentile bootstrap of the implied classical budget cover the exact budget?

Supports docs/SCALING_IS.md, Section 3 "Classical validation" and Section 8 "Provenance":
"A reviewer found that the percentile bootstrap fails exactly where these checks fire. Its coverage drops to 0-13% for
conditional MC on 'all exhausted' at larger n." Those figures came from review-agent scratch scripts that were never
committed. This script is the committed source: it recomputes the coverage and shows where the five resolvability checks
of the driver (analysis/benchmark_scaling_is.py, `_summ`) fire.

Run from the repo root (1-2 minutes with 8 worker processes, about 15 CPU-minutes in total; --quick about 5 s):
    python analysis/scaling_bootstrap_coverage.py [--workers 8] [--quick] [--out-dir DIR]
Writes ONLY into --out-dir (default results/classical_extension): scaling_bootstrap_coverage.json (--quick:
scaling_bootstrap_coverage_quick.json). It reads, but never writes, results/classical_extension/scaling_is.json (the
driver's committed result, for the replay check below). No network, no run_*.py, nothing outside the repository.

What is computed. Estimator: conditional Monte Carlo (CMC, (d) in docs/SCALING_IS.md; practical, structure-aware, one
query = one latent draw plus an exact conditional probability; a classical estimator, no quantum emulation here) on the
three targets, n in {2, 3, 4, 5, 6, 8, 10, 12, 15, 20}, adb-base, at the driver's two budgets N = 1,000 and 10,000. One
EXPERIMENT is what the driver does for one cell: R = 200 independent replications of N queries, the implied budget
N (RMSE/0.1)^2 with its 95% percentile bootstrap (jointloss.scaling_is.implied_budget, 2,000 resamples), and the five
resolvability checks (U < 0.2, Tmax <= 0.2, |z_bias| <= 3.5, pooled/exact relvar in [1/1.5, 1.5], zero-hit <= 5%).
5,000 independent experiments per cell give the COVERAGE of the interval for the exact budget relvar/0.01 (the target of
the implied budget: the CMC estimate is unbiased, so N E[e^2] / 0.1^2 = relvar / 0.1^2 exactly), overall and split by
whether a check fires. The exact budget is the estimand of the coverage, evaluation only; no estimator uses it.
Because the CMC mean of N draws is counts @ g / N with counts ~ Multinomial(N, p) over the 10 latent states, the
replications are drawn from that multinomial (exactly the sampler's law, and fast). Two checks keep the shortcut honest:
  shortcut_check  the real sampler (jointloss.scaling_is.run_estimator) run through the same experiment loop in three
                  cells, its coverage compared with the multinomial grid cell (two-proportion z);
  driver_replay   the driver's own seeds and code path (run_estimator, implied_budget, 2,000 resamples) replayed for all
                  60 CMC budget cells and compared with results/classical_extension/scaling_is.json: estimates,
                  intervals and verdicts of the checks.
All numbers are classical (CMC, ideal in the sense of exact multinomial counts of the latent states); nothing here is IQAE
or hardware.

Seeds: numpy SeedSequence(20261125, spawn_key=(domain, ids...)); domains replications 11, bootstrap 12, sampler 13,
sampler bootstrap 14 (ids: target id, n, budget id, and for the sampler also the experiment index). The driver replay
uses the driver's own keys (domains 1 and 6). Every key is written to the JSON. The result is identical for any --workers.

This work was done with Claude Code (Sonnet 5.5, Stage 3).
"""
import argparse
import json
import math
import os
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
from jointloss import scaling_is as SI      # noqa: E402
from jointloss.scaling import targets       # noqa: E402

OUT_DIR = "results/classical_extension"
DRIVER_JSON = REPO / "results" / "classical_extension" / "scaling_is.json"
NS = [2, 3, 4, 5, 6, 8, 10, 12, 15, 20]
BUDGETS = [1_000, 10_000]
REPS = 200                      # replications per experiment (driver: CFG["reps"])
REL = 0.1
N_BOOT = 2000                   # resamples (driver: CFG["n_boot"])
EXPERIMENTS = 5000              # independent experiments per cell
# real-sampler cells for the shortcut check: (target, n, N, experiments)
SHORTCUT_CELLS = (("all_exhausted", 2, 1_000, 1000), ("all_exhausted", 5, 1_000, 1000), ("all_exhausted", 5, 10_000, 500))
# the five checks, as listed in docs/SCALING_IS.md Section 3 and implemented in analysis/benchmark_scaling_is.py `_summ`
U_MAX, TMAX_MAX, Z_MAX, RATIO_BAND, ZERO_HIT_MAX = 0.2, 0.2, 3.5, 1.5, 0.05
CHECKS = ("U", "Tmax", "z_bias", "pooled/exact", "zero-hit")
ROOT = 20261125
DOMAIN = {"replications": 11, "bootstrap": 12, "sampler": 13, "sampler_bootstrap": 14}
TARGET_ID = {"all_exhausted": 1, "at_least_2_exhausted": 2, "loss_exceed_T": 3}
BUDGET_ID = {1_000: 1, 10_000: 2}
# the driver's own stream layout (analysis/benchmark_scaling_is.py: DOMAIN, METHOD_ID, TARGET_ID, BUDGET_ID), for the replay
DRIVER = {"root": 20261125, "domain_classical": 1, "domain_boot": 6, "method_id_CMC": 4, "n_boot": 2000, "reps": 200}


def stream(*key):
    """SeedSequence(ROOT, spawn_key=key), key = (domain, fixed ids...)."""
    return np.random.SeedSequence(ROOT, spawn_key=tuple(int(k) for k in key))


def clopper_pearson(k, n, conf=0.95):
    a = 1.0 - conf
    lo = 0.0 if k == 0 else float(beta.ppf(a / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - a / 2, k + 1, n - k))
    return [lo, hi]


def prop(k, n):
    """k out of n as {count, of, rate, ci95 (Clopper-Pearson)}; rate and ci95 are None when n = 0."""
    k, n = int(k), int(n)
    if n == 0:
        return {"count": 0, "of": 0, "rate": None, "ci95": None}
    return {"count": k, "of": n, "rate": k / n, "ci95": clopper_pearson(k, n)}


def label(k, s):
    return f"K={'>=4' if k == 4 else k},S={s}"


# ------------------------------------------------------------------------------------------------ one cell
def cmc_cell(target, n):
    """CMC design, exact answer and exact moments (evaluation only), latent probabilities."""
    D = SI.DESIGNS["CMC"](n, target, SI.BASE)
    a = targets(n)[target]
    lm = SI.latent_moments(D)
    relvar = float(lm[1].sum()) / a ** 2 - 1
    p = np.exp(D["lp"])
    return D, a, lm, relvar, p / p.sum(), float(abs(p.sum() - 1.0))


def reasons_for(est, hits, sample_var, a, relvar, U):
    """The driver's resolvability checks (`_summ`): the list of checks that fire for these R replications."""
    err = SI.error_summary(est, a)
    ratio = float(np.mean(sample_var)) / a ** 2 / relvar
    zero = float(np.mean(hits == 0))
    out = []
    if U >= U_MAX:
        out.append("U")
    if err["tmax"] > TMAX_MAX:
        out.append("Tmax")
    if abs(err["z_bias"]) > Z_MAX:
        out.append("z_bias")
    if not (1 / RATIO_BAND <= ratio <= RATIO_BAND):
        out.append("pooled/exact")
    if zero > ZERO_HIT_MAX:
        out.append("zero-hit")
    return out, err, ratio


def replicate_multinomial(p, g, N, rng):
    """R replications of the CMC estimator: counts of the latent states ~ Multinomial(N, p), estimate = counts @ g / N,
    sample variance (ddof = 1) of the N conditional probabilities, and the number of contributing (g > 0) samples."""
    cnt = rng.multinomial(N, p, size=REPS)
    est = cnt @ g / N
    sample_var = (cnt * (g[None, :] - est[:, None]) ** 2).sum(axis=1) / (N - 1)
    return est, (cnt @ (g > 0)).astype(np.int64), sample_var


def replicate_sampler(D, N, rng):
    """R replications with the real sampler (jointloss.scaling_is.run_estimator), as the driver does."""
    runs = [SI.run_estimator(D, N, rng) for _ in range(REPS)]
    return (np.array([r["estimate"] for r in runs]), np.array([r["hits"] for r in runs]),
            np.array([r["sample_var"] for r in runs]))


def run_cell(target, n, N, experiments, n_boot, mode):
    """`experiments` independent experiments of one (target, n, N) cell; returns the cell summary."""
    t0 = time.perf_counter()
    tid, bid = TARGET_ID[target], BUDGET_ID[N]
    D, a, lm, relvar, p, p_dev = cmc_cell(target, n)
    g = D["g"]
    exact = relvar / REL ** 2
    U = SI.unresolved_share(lm, REPS * N)
    if mode == "multinomial":
        keys = {"replications": [DOMAIN["replications"], tid, n, bid], "bootstrap": [DOMAIN["bootstrap"], tid, n, bid]}
        rng = np.random.default_rng(stream(*keys["replications"]))
    else:
        keys = {"replications": [DOMAIN["sampler"], tid, n, bid], "replications_extra_id": "the experiment index",
                "bootstrap": [DOMAIN["sampler_bootstrap"], tid, n, bid]}
    brng = np.random.default_rng(stream(*keys["bootstrap"]))
    cov = np.zeros(experiments, bool)
    below = np.zeros(experiments, bool)
    above = np.zeros(experiments, bool)
    ratio = np.zeros(experiments)
    width = np.full(experiments, np.nan)
    flags = np.zeros((experiments, len(CHECKS)), bool)
    for e in range(experiments):
        if mode == "multinomial":
            est, hits, sample_var = replicate_multinomial(p, g, N, rng)
        else:
            est, hits, sample_var = replicate_sampler(D, N, np.random.default_rng(stream(*keys["replications"], e)))
        point, lo, hi = SI.implied_budget(est, a, N, brng, REL, n_boot=n_boot)
        why, _, _ = reasons_for(est, hits, sample_var, a, relvar, U)
        cov[e] = lo <= exact <= hi
        below[e], above[e] = hi < exact, lo > exact
        ratio[e] = point / exact
        if lo > 0:
            width[e] = hi / lo
        flags[e] = [c in why for c in CHECKS]
    flagged = flags.any(axis=1)
    resolved = ~flagged
    miss = ~cov
    share = lm[1] / lm[1].sum()
    dom = int(np.argmax(share))
    out = {"target": target, "n": n, "N": N, "mode": mode, "a": a, "exact_relvar": relvar, "exact_budget": exact,
           "unresolved_share_U": U, "queries_per_experiment": REPS * N, "p_sum_deviation": p_dev,
           "dominant_latent_state": {"state": label(*SI.LATENT[dom]), "probability": float(p[dom]),
                                     "share_of_second_moment": float(share[dom]),
                                     "expected_visits_per_experiment": float(REPS * N * p[dom])},
           "experiments": experiments, "replications_per_experiment": REPS, "n_boot": n_boot,
           "coverage": prop(cov.sum(), experiments),
           "miss_interval_below_exact": int(below.sum()), "miss_interval_above_exact": int(above.sum()),
           "implied_over_exact_quantiles_5_25_50_75_95": [float(x) for x in np.quantile(ratio, [0.05, 0.25, 0.5, 0.75, 0.95])],
           "rate_implied_below_half_exact": float(np.mean(ratio < 0.5)),
           "median_interval_hi_over_lo": float(np.nanmedian(width)) if np.isfinite(width).any() else None,
           "checks_fire": {c: int(flags[:, j].sum()) for j, c in enumerate(CHECKS)},
           "experiments_flagged": int(flagged.sum()), "experiments_resolved": int(resolved.sum()),
           "coverage_among_resolved": prop((cov & resolved).sum(), resolved.sum()),
           "coverage_among_flagged": prop((cov & flagged).sum(), flagged.sum()),
           "misses": int(miss.sum()), "misses_flagged": int((miss & flagged).sum()),
           "misses_resolved": int((miss & resolved).sum()),
           "seeds": {"root": ROOT, **keys}}
    out["cell_seconds"] = time.perf_counter() - t0
    return out


# ------------------------------------------------------------------------------------------------ driver replay
def replay_cell(target, n):
    """The driver's CMC cell, replayed: its seeds, run_estimator, implied_budget (2,000 resamples), its checks."""
    tid = TARGET_ID[target]
    D, a, lm, relvar, _, _ = cmc_cell(target, n)
    boot = np.random.default_rng(stream(DRIVER["domain_boot"], DRIVER["method_id_CMC"], n, tid))
    cells = {}
    for N in BUDGETS:
        key = (DRIVER["domain_classical"], DRIVER["method_id_CMC"], n, tid, BUDGET_ID[N])
        runs = [SI.run_estimator(D, N, np.random.default_rng(s)) for s in stream(*key).spawn(DRIVER["reps"])]
        est = np.array([r["estimate"] for r in runs])
        hits = np.array([r["hits"] for r in runs])
        sv = np.array([r["sample_var"] for r in runs])
        point, lo, hi = SI.implied_budget(est, a, N, boot, REL, n_boot=DRIVER["n_boot"])
        U = SI.unresolved_share(lm, len(runs) * N)
        why, err, ratio = reasons_for(est, hits, sv, a, relvar, U)
        cells[str(N)] = {"implied_budget": point, "implied_budget_ci95": [lo, hi], "rel_rmse": err["rel_rmse"],
                         "pooled_over_exact": ratio, "unresolved_share": U, "checks_fire": why, "key": list(key)}
    return cells


def compare_replay(mine, committed):
    """Replay against the committed driver result: largest relative difference and agreement of the verdicts."""
    diffs, same_verdict, same_reasons = [], 0, 0
    for N, m in mine.items():
        c = committed["budgets"][N]
        pairs = [(m["implied_budget"], c["implied_budget"]), (m["implied_budget_ci95"][0], c["implied_budget_ci95"][0]),
                 (m["implied_budget_ci95"][1], c["implied_budget_ci95"][1]), (m["rel_rmse"], c["errors"]["rel_rmse"]),
                 (m["pooled_over_exact"], c["pooled_over_exact"]), (m["unresolved_share"], c["unresolved_share"])]
        diffs += [abs(x - y) / abs(y) if y != 0 else abs(x - y) for x, y in pairs]
        same_verdict += (not m["checks_fire"]) == bool(c["resolved"])
        same_reasons += m["checks_fire"] == [r.split("=")[0] for r in c["unresolved_reasons"]]
    return {"max_rel_diff": max(diffs), "budget_cells": len(mine), "same_resolved_verdict": same_verdict,
            "same_checks_fire": same_reasons}


# ------------------------------------------------------------------------------------------------ jobs and summary
def _job(job):
    kind, args = job
    if kind == "replay":
        return kind, args, replay_cell(*args)
    return kind, args, run_cell(*args)


def two_proportion_z(k1, n1, k2, n2):
    pool = (k1 + k2) / (n1 + n2)
    if pool in (0.0, 1.0):
        return 0.0, 1.0
    z = (k1 / n1 - k2 / n2) / math.sqrt(pool * (1 - pool) * (1 / n1 + 1 / n2))
    return float(z), float(2 * norm.sf(abs(z)))


def extremes(cells):
    """Lowest and highest coverage over a list of cells."""
    lo = min(cells, key=lambda c: c["coverage"]["rate"])
    hi = max(cells, key=lambda c: c["coverage"]["rate"])
    return {"cells": len(cells), "coverage_min": lo["coverage"]["rate"], "at_min": [lo["n"], lo["N"]],
            "coverage_max": hi["coverage"]["rate"], "at_max": [hi["n"], hi["N"]]}


def summarise(results, ns):
    """Derived tables: coverage by n, ranges for 'n at least n0', coverage where the U check does and does not fire."""
    d = {"coverage_by_n": {}, "coverage_range_for_n_at_least": {}, "coverage_where_U_check_fires": {},
         "coverage_where_U_check_passes": {}, "experiments_where_all_checks_pass": {}}
    allr = []
    for target, tr in results.items():
        cells = [tr[str(n)][str(N)] for n in ns for N in BUDGETS]
        allr += cells
        d["coverage_by_n"][target] = {str(N): {str(n): tr[str(n)][str(N)]["coverage"]["rate"] for n in ns} for N in BUDGETS}
        d["coverage_range_for_n_at_least"][target] = {
            key: {str(n0): extremes([c for c in cells if c["n"] >= n0 and (N is None or c["N"] == N)])
                  for n0 in ns} for key, N in (("N=1000", 1_000), ("N=10000", 10_000), ("both_budgets", None))}
        fire = [c for c in cells if c["unresolved_share_U"] >= U_MAX]
        ok = [c for c in cells if c["unresolved_share_U"] < U_MAX]
        d["coverage_where_U_check_fires"][target] = extremes(fire) if fire else None
        d["coverage_where_U_check_passes"][target] = extremes(ok) if ok else None
        k, m = sum(c["misses_resolved"] for c in cells), sum(c["experiments_resolved"] for c in cells)
        d["experiments_where_all_checks_pass"][target] = {"experiments": m, "interval_misses_exact": k,
                                                          **({"miss_rate": k / m, "miss_rate_ci95": clopper_pearson(k, m)}
                                                             if m else {}), "nominal_miss_rate": 0.05}
    k, m = sum(c["misses_resolved"] for c in allr), sum(c["experiments_resolved"] for c in allr)
    d["experiments_where_all_checks_pass"]["all_targets"] = {
        "experiments": m, "interval_misses_exact": k, "miss_rate": k / m, "miss_rate_ci95": clopper_pearson(k, m),
        "nominal_miss_rate": 0.05}
    d["coverage_where_U_check_passes"]["all_targets"] = extremes([c for c in allr if c["unresolved_share_U"] < U_MAX])
    km, kf = sum(c["misses"] for c in allr), sum(c["misses_flagged"] for c in allr)
    nf = sum(c["experiments_flagged"] for c in allr)
    d["misses_and_the_checks"] = {"experiments": sum(c["experiments"] for c in allr), "interval_misses_exact": km,
                                  "of_which_a_check_fires": kf, "fraction_of_misses_with_a_check_firing": kf / km,
                                  "experiments_where_a_check_fires": nf, "miss_rate_where_a_check_fires": kf / nf}
    return d


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--quick", action="store_true", help="few experiments and resamples (smoke test); writes a *_quick file")
    ap.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 1))
    ap.add_argument("--out-dir", default=OUT_DIR, help="output folder, relative to the repository root unless absolute")
    args = ap.parse_args()
    out_dir = REPO / args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    experiments, n_boot, ns = EXPERIMENTS, N_BOOT, list(NS)
    shortcut_cells = list(SHORTCUT_CELLS)
    if args.quick:
        experiments, n_boot, ns = 30, 200, [2, 5, 20]
        shortcut_cells = [(t, n, N, 20) for t, n, N, _ in SHORTCUT_CELLS]
    t0 = time.time()
    jobs = [("shortcut", (t, n, N, e, n_boot, "sampler")) for t, n, N, e in shortcut_cells]
    jobs += [("grid", (t, n, N, experiments, n_boot, "multinomial")) for t in TARGET_ID for n in ns for N in BUDGETS]
    jobs += [("replay", (t, n)) for t in TARGET_ID for n in ns]
    jobs.sort(key=lambda j: {"shortcut": 0, "grid": 1, "replay": 2}[j[0]])     # heavy first (stable sort)
    if args.workers > 1:
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            done = list(ex.map(_job, jobs, chunksize=1))
    else:
        done = [_job(j) for j in jobs]
    results = {t: {} for t in TARGET_ID}
    shortcut, replay_mine = {}, {}
    for kind, a, r in done:
        if kind == "grid":
            results[a[0]].setdefault(str(a[1]), {})[str(a[2])] = r
        elif kind == "shortcut":
            shortcut[f"{a[0]}|n={a[1]}|N={a[2]}"] = r
        else:
            replay_mine[(a[0], a[1])] = r
    for r in shortcut.values():
        m = results[r["target"]][str(r["n"])][str(r["N"])]
        z, pv = two_proportion_z(r["coverage"]["count"], r["coverage"]["of"], m["coverage"]["count"], m["coverage"]["of"])
        r["multinomial_grid_cell_coverage"] = m["coverage"]
        r["two_proportion_z_sampler_vs_multinomial"], r["two_sided_p"] = z, pv
        r["flagged_rate_sampler_vs_multinomial"] = [r["experiments_flagged"] / r["experiments"],
                                                    m["experiments_flagged"] / m["experiments"]]
    replay = {"source": "results/classical_extension/scaling_is.json (committed driver result), CMC cells", "cells": {}}
    if DRIVER_JSON.exists():
        committed = json.loads(DRIVER_JSON.read_text())["results"]
        cmps = {}
        for (t, n), mine in replay_mine.items():
            c = committed.get(str(n), {}).get(t, {}).get("classical", {}).get("CMC")
            if c is not None:
                cmps[f"{t}|n={n}"] = {**compare_replay(mine, c), "replayed": mine}
        replay["cells"] = cmps
        replay["overall"] = {"budget_cells_compared": sum(c["budget_cells"] for c in cmps.values()),
                             "max_rel_diff_any_field": max(c["max_rel_diff"] for c in cmps.values()),
                             "same_resolved_verdict": sum(c["same_resolved_verdict"] for c in cmps.values()),
                             "same_checks_fire": sum(c["same_checks_fire"] for c in cmps.values())} if cmps else None
    else:
        replay["overall"] = None
        replay["note"] = "the committed driver result was not found"
    meta = {"script": "analysis/scaling_bootstrap_coverage.py", "quick": bool(args.quick), "python": platform.python_version(),
            "numpy": np.__version__, "scipy": scipy.__version__, "root_seed": ROOT, "domains": DOMAIN,
            "target_ids": TARGET_ID, "budget_ids": {str(k): v for k, v in BUDGET_ID.items()},
            "driver_stream_layout_used_by_the_replay": DRIVER, "ns": ns, "budgets": BUDGETS, "targets": list(TARGET_ID),
            "replications_per_experiment": REPS, "experiments_per_cell": experiments,
            "shortcut_cells": [list(c) for c in shortcut_cells], "n_boot": n_boot, "ci": 0.95, "rel": REL,
            "checks": {"U": f"U >= {U_MAX} fires (U = share of the exact second moment in latent states visited fewer than "
                            "10 times over the R x N queries of the experiment)",
                       "Tmax": f"Tmax > {TMAX_MAX}", "z_bias": f"|z_bias| > {Z_MAX}",
                       "pooled/exact": f"pooled/exact relvar outside [1/{RATIO_BAND}, {RATIO_BAND}]",
                       "zero-hit": f"more than {ZERO_HIT_MAX:.0%} of replications without a contributing sample"},
            "labels": {"CMC": "practical, structure-aware; one query = one latent draw plus an exact conditional probability "
                              "(its design is the DP); classical, no quantum emulation in this script",
                       "exact budget": "evaluation only: the estimand of the coverage, never used by an estimator"},
            "estimand": "exact_budget = (M2 / a^2 - 1) / rel^2 with M2 the exact second moment of one CMC query",
            "elapsed_seconds_wall": round(time.time() - t0, 1)}
    res = {"meta": meta, "results": results, "derived": summarise(results, ns), "shortcut_check": shortcut,
           "driver_replay": replay}
    stem = "scaling_bootstrap_coverage_quick" if args.quick else "scaling_bootstrap_coverage"
    with open(out_dir / f"{stem}.json", "w") as f:
        json.dump(res, f, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print(f"coverage of the 95% percentile bootstrap, CMC on all_exhausted ({experiments} experiments per cell)")
    for N in BUDGETS:
        cov = [results["all_exhausted"][str(n)][str(N)]["coverage"]["rate"] for n in ns]
        print(f"  N = {N:6,d}: " + "  ".join(f"n={n}: {c:.3f}" for n, c in zip(ns, cov)))
    print(f"wrote {out_dir / (stem + '.json')} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
