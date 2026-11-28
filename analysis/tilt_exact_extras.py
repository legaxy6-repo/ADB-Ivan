"""Stage 1 provenance check (written with Claude Code, Sonnet 5.5, Stage 3): lattice bias of the scrambled-Sobol importance sampler, P_q(A) and the chord gap of the Sobol "queries needed" column (exact; no new sampling).

Three numbers of docs/CLASSICAL_EXTENSION.md (Stage 1) had no committed source: the lattice bias of the scrambled-Sobol importance sampler,
P_q(A), and the optimism of the Sobol "queries needed" column. No sampling in any result; ideal-emulation / IW-IQAE quantities do not occur
here (the Sobol estimator is classical, practical, one query = one path).

Run from the repo root:
    python analysis/tilt_exact_extras.py --workers 8     full run, about 1 minute (almost all of it: the brute-force pass over all 2^30 lattice points)
    python analysis/tilt_exact_extras.py --quick         skips that pass (the lattice formula is still checked by brute force on 2^14 and 2^20 points), about 5 s
Reads results/classical_extension/tilt_benchmark.json (--tilt-json) and never writes it. Writes ONLY into --out-dir (default
results/classical_extension): tilt_exact_extras.json (--quick: tilt_exact_extras_quick.json). It never runs run_*.py and uses no network.
Seeds: the only random draws are the scrambled-Sobol points of the lattice-property check in (1), seeded SeedSequence([20261128, 0, 40, r]),
r = 0..7 (also in the json); no number below depends on them. Everything else is exact enumeration, exact integer counts or the committed json.
Every wall-clock value is stored under a key containing "seconds".

Supports docs/CLASSICAL_EXTENSION.md section 3 ("Scrambled-Sobol importance sampling", the lattice-bias and P_q(A) sentence), sections 5.5 and
7 item 7 (the sentence on the optimism of the Sobol "queries needed" column), the docstrings of jointloss/tilt.py (module docstring and
sobol_is_estimate) and the "Queries needed" paragraph that analysis/benchmark_tilt.py writes into results/classical_extension/tilt_benchmark.md.

(1) Lattice bias. scipy's scrambled Sobol (linear matrix scramble + digital shift; bits = 30; the shift is a uniform 30-bit integer drawn
independently for every coordinate and independently of the matrices) places every coordinate of every point on the lattice {k / 2^30}
and uniformly on it (a fixed bit vector XOR an independent uniform shift is uniform), the three coordinates of one point being independent.
So path i of jointloss.tilt.sobol_is_estimate has the law qt^3, where qt is the push-forward of the lattice through the repo's inverse
CDF jointloss.baselines._invert (the object jointloss.tilt._invert):
    qt_s = #{k in 0..2^30-1 : _invert(k / 2^30, C) = s} / 2^30 = (ceil(C_s 2^30) - ceil(C_{s-1} 2^30)) / 2^30,   C = np.cumsum(q)
(state 0: C_{-1} = 0; last state: every point from ceil(C_{S-2} 2^30) on, because _invert clamps to the last state). k / 2^30 and C 2^30 are
exact in float64 (scaling by a power of two), so the formula is exact. It is checked here by brute force THROUGH _invert, on the 2^14 and
2^20 lattices and (full run) on all 2^30 points, for every (scenario, proposal) pair. The estimator is then unbiased for a = E_p[f] up to
    relative lattice bias = E_{qt^3}[f w] / a - 1,   w(x) = prod_y p(s_y) / q(s_y)   (the likelihood ratio of the TRUE proposal q),
evaluated exactly over all 10^6 paths for the 5 scenarios x 4 proposals (brief, loss^2, single tilt, per-peril tilt: analysis/benchmark_tilt.py
make_proposals) x 5 targets, in three evaluations: the one-line form above; sum_x p(x) f(x) (prod_y qt/q - 1) / a with qt/q - 1 = (qt - q) / q,
which has no cancellation (the reported value); and the capped three-year convolution term_distribution(sc, p qt / q) on the 100 term states
(w qt^3 = prod_y p qt / q), which shares no code with the path enumeration. The same is done for the four state orders of the Sobol study of
section 5.10 (brief and per-peril proposal, all targets).
(2) P_q(A): the probability of A = {both bonds exhausted} (target 4, an indicator of the capped term state) under q^3, by enumeration of the
10^6 paths and, independently, by the term-state recursion jointloss.model.term_distribution(sc, q).
(3) Chord gap. results/classical_extension/tilt_benchmark.json holds the Sobol sweep (adb-base, n = 4^k * 1,024; 1000, 1000, 800, 500, 300,
200 replications) and, for the same proposals, the directly sampled 2,000-replication Sobol RMSE at exactly M (scenarios.adb-base.classical_qmc).
The "queries needed" column interpolates the sweep by a log-log chord. Per proposal: the chord RMSE at M between the two cells that bracket M,
the direct RMSE and its bootstrap interval, the gap in RMSE and in n (converted with the local chord slope), the same against a cubic spline,
PCHIP and a quadratic least-squares curve through the six cells (log-log), the noise (relative bootstrap half-widths of the cells involved, and
their quadrature combination, an approximation that treats the 95% half-widths as independent), the average over the four proposals (independent
seeds), and how much the entries of the "queries needed" column would move under the smooth curves. The cause of the gap is not tested (no sampling).
"""
import argparse
import json
import math
import os
import platform
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import scipy
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.optimize import brentq
from scipy.stats import qmc

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "analysis"))
import benchmark_tilt as B                                                       # noqa: E402  (make_proposals, PROPOSALS, ordering_orders)
from jointloss import tilt as T                                                  # noqa: E402
from jointloss.baselines import _invert                                          # noqa: E402
from jointloss.model import (SCENARIOS, TARGETS, annual_distribution, exact_targets,   # noqa: E402
                             target_functions, term_distribution)
from jointloss.qae import path_payoffs, term_path_distribution                   # noqa: E402

assert T._invert is _invert, "sobol_is_estimate must use the inverse CDF that is checked here"

OUT_DIR = REPO / "results" / "classical_extension"
TILT_JSON = OUT_DIR / "tilt_benchmark.json"
J = B.J                                           # target 4 = both_exhausted_prob
NAMES = list(B.NAMES)
PROPOSALS = tuple(B.PROPOSALS)                    # brief, tilt, peril, loss2
BITS = 30                                         # scipy's scrambled Sobol points lie on the 2^-30 lattice
SMALL_BITS = (14, 20)                             # lattices that are brute-forced in every run (2^14 and 2^20 points)
CHUNK = 1 << 22                                   # points per brute-force chunk
SLICE = 1 << 26                                   # points per worker task of the 2^30 pass
ORDER_PROPOSALS = ("brief", "peril")              # the proposals of the Sobol state-order study (section 5.10)
LATTICE_ENTROPY, LATTICE_SECTION, LATTICE_SCRAMBLES, LATTICE_POINTS = 20261128, 40, 8, 4096
PROP_NAME = dict(B.PROP_NAME)


# ------------------------------------------------------------------ small helpers
def world(name):
    sc = SCENARIOS[name]
    p, F = annual_distribution(sc), target_functions(sc)
    q, thetas = B.make_proposals(sc, p)
    return {"sc": sc, "p": p, "F": F, "q": q, "thetas": thetas, "Fp": path_payoffs(F), "P": term_path_distribution(p)}


def total(x):
    return float(np.sum(x))


def jdefault(o):
    return o.item() if hasattr(o, "item") else str(o)


# ------------------------------------------------------------------ (1) lattice masses
def counts_formula(q, bits):
    """Points of the 2^bits lattice {k / 2^bits} that jointloss.baselines._invert(., cumsum(q)) maps to each state: ceil formula."""
    n = float(2 ** bits)
    c = np.minimum(np.ceil(np.cumsum(q) * n), n)        # cumsum * 2^bits is exact; u = k / 2^bits < 1
    cnt = np.diff(np.concatenate(([0.0], c)))
    cnt[-1] = n - c[-2]                                 # _invert clamps to the last state
    return cnt.astype(np.int64)


def counts_bruteforce(q, bits, lo=0, hi=None):
    """The same counts by brute force: push the lattice points k = lo..hi-1 through _invert itself."""
    n = float(2 ** bits)
    hi = 2 ** bits if hi is None else hi
    cdf = np.cumsum(q)
    out = np.zeros(len(q), dtype=np.int64)
    for start in range(lo, hi, CHUNK):
        k = np.arange(start, min(start + CHUNK, hi), dtype=np.float64)
        out += np.bincount(_invert(k / n, cdf), minlength=len(q))
    return out


def _bf_task(args):
    key, q, bits, lo, hi = args
    return key, counts_bruteforce(q, bits, lo, hi)


def full_bruteforce(qmap, workers):
    """All 2^30 lattice points of every (scenario, proposal) pair through _invert, in slices over `workers` processes."""
    tasks = [(key, q, BITS, lo, lo + SLICE) for key, q in qmap.items() for lo in range(0, 2 ** BITS, SLICE)]
    out = {key: np.zeros(len(q), dtype=np.int64) for key, q in qmap.items()}
    t0 = time.time()
    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            for i, (key, c) in enumerate(ex.map(_bf_task, tasks)):
                out[key] += c
                if (i + 1) % 64 == 0:
                    print(f"    brute force {i + 1}/{len(tasks)} slices ({time.time() - t0:.0f} s)", flush=True)
    else:
        for i, t in enumerate(tasks):
            key, c = _bf_task(t)
            out[key] += c
    return out


def sobol_lattice_check():
    """scipy's scrambled Sobol points (the same call as jointloss.tilt.sobol_is_estimate) are integer multiples of 2^-30, and not of 2^-29."""
    n_vals = n_integer = n_odd = 0
    lo, hi = 1.0, 0.0
    for r in range(LATTICE_SCRAMBLES):
        rng = np.random.default_rng(np.random.SeedSequence([LATTICE_ENTROPY, 0, LATTICE_SECTION, r]))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            u = qmc.Sobol(d=3, scramble=True, seed=rng).random(LATTICE_POINTS)
        z = u * 2.0 ** BITS                                          # exact scaling
        n_vals += z.size
        n_integer += int(np.sum(z == np.floor(z)))
        n_odd += int(np.sum(np.mod(z, 2.0) == 1.0))
        lo, hi = min(lo, float(u.min())), max(hi, float(u.max()))
    return {"call": "qmc.Sobol(d=3, scramble=True, seed=rng).random(4096), as in jointloss.tilt.sobol_is_estimate",
            "scrambles": LATTICE_SCRAMBLES, "points_per_scramble": LATTICE_POINTS, "values_checked": n_vals,
            "values_equal_to_integer_over_2_pow_30": n_integer, "values_with_odd_numerator": n_odd,
            "share_with_odd_numerator": n_odd / n_vals, "min": lo, "max": hi,
            "all_on_the_2_pow_minus_30_lattice": bool(n_integer == n_vals and 0.0 <= lo and hi < 1.0),
            "seeds": f"SeedSequence([{LATTICE_ENTROPY}, 0, {LATTICE_SECTION}, r]), r = 0..{LATTICE_SCRAMBLES - 1}"}


def lattice_bias(sc, p, F, q, counts, bits, Fp, P):
    """Relative lattice bias of the Sobol importance sampler for every target, in three evaluations -> (difference, one-line, recursion).

    one-line form:   E_{qt^3}[f w] / a - 1  with w the likelihood ratio of the TRUE proposal q (a = E_p[f] by the same enumeration);
    difference form: sum_x p(x) f(x) (prod_y qt/q - 1) / a, qt/q - 1 = (qt - q) / q  (no cancellation: the reported value);
    recursion form:  F_j . term_distribution(sc, p qt / q) / F_j . term_distribution(sc, p) - 1: since w qt^3 = prod_y p qt / q the lattice
                     expectation is the capped three-year convolution of the annual weights p qt / q, evaluated on the 100 term states
                     (no path enumeration, no path weights: an independent code path).
    """
    assert int(counts.sum()) == 2 ** bits
    qt = counts / float(2 ** bits)
    w = np.exp(T.path_log_weights(p, q))
    Qw = term_path_distribution(qt) * w
    d = (qt - q) / q
    with np.errstate(divide="ignore"):                               # a state without lattice points has d = -1 (log1p = -inf, R - 1 = -1)
        lg = np.log1p(d)
    rm1 = np.expm1((lg[:, None, None] + lg[None, :, None] + lg[None, None, :]).reshape(-1))
    d_lat, d_ref = term_distribution(sc, p * (qt / q)), term_distribution(sc, p)
    diff, direct, rec = [], [], []
    for j in range(Fp.shape[0]):
        pf = P * Fp[j]
        a = total(pf)
        diff.append(total(pf * rm1) / a)
        direct.append(total(Qw * Fp[j]) / a - 1.0)
        rec.append(total(F[j] * d_lat) / total(F[j] * d_ref) - 1.0)
    return diff, direct, rec


def lattice_section(workers, quick):
    t0 = time.time()
    worlds = {n: world(n) for n in NAMES}
    qmap = {(n, k): worlds[n]["q"][k] for n in NAMES for k in PROPOSALS}
    formula = {key: counts_formula(q, BITS) for key, q in qmap.items()}
    brute = {bits: {key: counts_bruteforce(q, bits) for key, q in qmap.items()} for bits in SMALL_BITS}
    small = {bits: {key: counts_formula(q, bits) for key, q in qmap.items()} for bits in SMALL_BITS}
    full = None
    if not quick:
        print(f"  brute force through _invert over all 2^{BITS} lattice points of {len(qmap)} (scenario, proposal) pairs ...", flush=True)
        full = full_bruteforce(qmap, workers)
    check = {"statement": "number of lattice points of {k / 2^m} mapped to state s by jointloss.baselines._invert(., np.cumsum(q)) equals "
                          "ceil(C_s 2^m) - ceil(C_{s-1} 2^m) (C_{-1} = 0; the last state takes every point from ceil(C_{S-2} 2^m) on)",
             "pairs_checked": len(qmap)}
    for bits in SMALL_BITS:
        diffs = [int(np.abs(small[bits][key] - brute[bits][key]).max()) for key in qmap]
        check[f"lattice_2_pow_{bits}"] = {"points": 2 ** bits, "all_equal": bool(max(diffs) == 0), "max_abs_count_difference": max(diffs)}
    if full is None:
        check[f"lattice_2_pow_{BITS}"] = {"points": 2 ** BITS, "not_run": "--quick"}
    else:
        diffs = [int(np.abs(formula[key] - full[key]).max()) for key in qmap]
        check[f"lattice_2_pow_{BITS}"] = {"points": 2 ** BITS, "all_equal": bool(max(diffs) == 0), "max_abs_count_difference": max(diffs)}
    print("  ceil formula vs brute force:", {k: v.get("all_equal", v.get("not_run")) for k, v in check.items() if k.startswith("lattice_")}, flush=True)

    bias, rows = {}, []
    form_gap = 0.0                                                   # largest disagreement between the three evaluations of the bias
    for n in NAMES:
        w = worlds[n]
        bias[n] = {}
        for k in PROPOSALS:
            q, cnt = w["q"][k], formula[(n, k)]
            diff, direct, rec = lattice_bias(w["sc"], w["p"], w["F"], q, cnt, BITS, w["Fp"], w["P"])
            form_gap = max(form_gap, max(abs(a - b) for a, b in zip(diff, direct)), max(abs(a - b) for a, b in zip(diff, rec)))
            qt = cnt / float(2 ** BITS)
            i = int(np.argmin(q))
            ok = {f"2_pow_{bits}": bool(np.array_equal(small[bits][(n, k)], brute[bits][(n, k)])) for bits in SMALL_BITS}
            ok[f"2_pow_{BITS}"] = None if full is None else bool(np.array_equal(formula[(n, k)], full[(n, k)]))
            bias[n][k] = {"rel_bias": dict(zip(TARGETS, diff)), "rel_bias_one_line_form": dict(zip(TARGETS, direct)),
                          "rel_bias_term_state_recursion": dict(zip(TARGETS, rec)),
                          "smallest_q": float(q[i]), "lattice_points_in_that_state": int(cnt[i]),
                          "max_abs_rel_state_mass_error": float(np.abs(qt / q - 1.0).max()),
                          "formula_equals_bruteforce": ok}
            rows.append((n, k, diff))

    orders = {}                                                      # the state orders of the Sobol study (section 5.10), all five targets
    for n in NAMES:
        w = worlds[n]
        orders[n] = {}
        for k in ORDER_PROPOSALS:
            for oname, order in B.ordering_orders(w["sc"]).items():
                o = np.arange(len(w["p"])) if order is None else np.asarray(order, dtype=int)
                q = w["q"][k]
                cnt = np.zeros(len(q), dtype=np.int64)
                cnt[o] = counts_formula(q[o], BITS)                  # sobol_is_estimate(order=o): inverse CDF of q[o], mapped back by o
                small_ok = all(np.array_equal(counts_formula(q[o], bits), counts_bruteforce(q[o], bits)) for bits in SMALL_BITS)
                diff, direct, rec = lattice_bias(w["sc"], w["p"], w["F"], q, cnt, BITS, w["Fp"], w["P"])
                form_gap = max(form_gap, max(abs(a - b) for a, b in zip(diff, direct)), max(abs(a - b) for a, b in zip(diff, rec)))
                orders[n][f"{k}|{oname}"] = {"rel_bias": dict(zip(TARGETS, diff)), "formula_equals_bruteforce_small_lattices": bool(small_ok)}
                if oname == "lexicographic":
                    assert diff == list(bias[n][k]["rel_bias"].values()), "the lexicographic order is the main table"

    def best(sel):
        v = [(abs(b), n, TARGETS[j]) for (n, k, d) in rows for j, b in enumerate(d) if sel(n, k, j)]
        m = max(v)
        return {"max_abs_rel_bias": m[0], "scenario": m[1], "target": m[2]}

    def best_order(k):
        v = [(abs(orders[n][f"{k}|{o}"]["rel_bias"][TARGETS[J]]), n, o) for n in NAMES for o in B.ORDERINGS]
        m = max(v)
        return {"max_abs_rel_bias": m[0], "scenario": m[1], "order": m[2]}

    summary = {
        "both_exhausted_max_over_scenarios": {k: best(lambda n, kk, j, k=k: kk == k and j == J) for k in PROPOSALS},
        "all_five_targets_max_over_scenarios": {k: best(lambda n, kk, j, k=k: kk == k) for k in PROPOSALS},
        "four_secondary_targets_adb_base_max": {k: best(lambda n, kk, j, k=k: kk == k and n == "adb-base" and j != J) for k in PROPOSALS},
        "all_proposals_all_targets_all_scenarios_max": best(lambda n, k, j: True),
        "per_peril_tilt_both_exhausted_by_scenario": {n: abs(bias[n]["peril"]["rel_bias"][TARGETS[J]]) for n in NAMES},
        "state_orders_both_exhausted_max_over_scenarios_and_orders": {k: best_order(k) for k in ORDER_PROPOSALS},
        "max_abs_difference_between_the_three_evaluations": form_gap}
    return {"label": "VERIFICATION (exact: integer lattice counts and enumeration of all 10^6 paths; no sampling)",
            "lattice": f"2^-{BITS}", "scipy_scrambled_sobol_check": sobol_lattice_check(), "ceil_formula_check": check,
            "relative_bias": bias, "relative_bias_by_state_order": orders, "summary": summary,
            "elapsed_seconds": time.time() - t0}


# ------------------------------------------------------------------ (2) P_q(A)
def pqa_section():
    t0 = time.time()
    out = {}
    for n in NAMES:
        w = world(n)
        f = w["Fp"][J]
        ev = f > 0
        assert set(np.unique(f).tolist()) <= {0.0, 1.0}, "target 4 must be an indicator"
        a_enum, a_exact = total(w["P"][ev]), float(exact_targets(w["sc"])[J])
        row = {"a_exact": a_exact, "a_enumerated": a_enum, "relative_difference_a": a_enum / a_exact - 1.0, "paths_in_A": int(ev.sum())}
        for k in PROPOSALS:
            enum = total(term_path_distribution(w["q"][k])[ev])
            dp = total(w["F"][J] * term_distribution(w["sc"], w["q"][k]))
            row[k] = {"P_q_A": enum, "P_q_A_term_state_recursion": dp, "abs_difference": abs(enum - dp), "ratio_P_q_A_to_a": enum / a_exact}
        out[n] = row
    return {"label": "VERIFICATION (exact enumeration of all 10^6 three-year paths; no sampling); P_q(A) = P(A) under q^3, not under the true law p",
            "event": "A = both bonds exhausted (target 4, both_exhausted_prob)", "scenarios": out, "elapsed_seconds": time.time() - t0}


# ------------------------------------------------------------------ (3) chord gap
def root_near(f, target, x0, lo, hi, n=8001):
    """Root of f(x) = target nearest to x0 on [lo, hi] (dense sign-change scan, then brentq); None if there is none."""
    xs = np.linspace(lo, hi, n)
    g = f(xs) - target
    roots = [float(xs[i]) for i in range(n) if g[i] == 0.0]
    roots += [brentq(lambda x: float(f(x)) - target, xs[i], xs[i + 1], xtol=1e-14, rtol=1e-14) for i in range(n - 1) if g[i] * g[i + 1] < 0.0]
    return min(roots, key=lambda r: abs(r - x0)) if roots else None


def chord_n(rm, ns, eps):
    """The chord used by analysis/benchmark_tilt.py derive(): log-log interpolation between the cell just above eps and the next one."""
    i = int(np.nonzero(rm[:-1] >= eps)[0][-1]) if (rm[:-1] >= eps).any() else 0
    return float(np.exp(np.interp(np.log(eps), [np.log(rm[i + 1]), np.log(rm[i])], [np.log(ns[i + 1]), np.log(ns[i])])))


def chord_section(tilt_json):
    t0 = time.time()
    src = json.loads(Path(tilt_json).read_text(encoding="utf-8"))
    qs, base = src["qmc_sweep_adb_base"], src["scenarios"]["adb-base"]
    ns = np.array(qs["sizes"], dtype=float)
    lns = np.log(ns)
    budgets = {k: int(base["classical_qmc"][k]["n_paths"]) for k in PROPOSALS}
    M = budgets[PROPOSALS[0]]
    assert len(set(budgets.values())) == 1 and M == int(base["published_v2"]["budget"]), "direct cells must be at the budget M"
    j = int(np.searchsorted(ns, M))
    assert 0 < j < len(ns) and ns[j - 1] < M < ns[j], "M must lie strictly between two swept sizes"
    lnM = math.log(M)
    t = (lnM - lns[j - 1]) / (lns[j] - lns[j - 1])
    out = {"label": "analysis of committed sampled results (practical Sobol importance sampling, one query = one path); no new sampling",
           "source": "results/classical_extension/tilt_benchmark.json: qmc_sweep_adb_base (sweep cells), scenarios.adb-base.classical_qmc "
                     "(direct run at M), derived.qmc_n_needed (the \"queries needed\" column of the Stage 1 note)",
           "M": M, "sizes": [int(x) for x in ns], "replications": list(qs["replications"]),
           "sweep_sizes_are_all_powers_of_two": bool(all(int(x) & (int(x) - 1) == 0 for x in ns)), "M_is_a_power_of_two": bool(M & (M - 1) == 0),
           "not_tested": "the cause of the gap between the direct run at M and the interpolation of the sweep cells: sampling noise of the cells, or "
                         "that every swept size is a power of two (where a scrambled Sobol net is balanced) and M is not; no new sampling is done here",
           "bracketing_cells": [int(ns[j - 1]), int(ns[j])], "weight_on_upper_bracketing_cell": t,
           "definitions": {
               "chord": "ln RMSE(M) = (1 - t) ln RMSE(n_lo) + t ln RMSE(n_hi), t = ln(M / n_lo) / ln(n_hi / n_lo); local_slope = the slope of that chord",
               "gap_rmse": "direct RMSE at M / curve RMSE at M - 1",
               "gap_n": "n-gap = exp((ln direct - ln chord) / |local_slope|) - 1 for the chord; for a smooth curve M / n* - 1 with n* the point where "
                        "the curve equals the direct RMSE (the same thing for the chord). Positive: the interpolated n at a given RMSE is "
                        "below what the direct run at M implies, i.e. optimistic for the classical side",
               "rel_halfwidth": "(upper - lower) / (2 RMSE) of the committed 95% bootstrap interval",
               "noise95_rel_rmse": "sqrt(hw_direct^2 + ((1 - t) hw_lo)^2 + (t hw_hi)^2): the combined 95% half-width of ln(direct / chord), treating "
                                   "the three bootstrap half-widths as independent (an approximation)",
               "noise95_n": "noise95_rel_rmse / |local_slope|", "gap_over_noise95": "ln(direct / chord) / noise95_rel_rmse (above 1: outside the approximate 95% band)",
               "smooth_curves": "scipy CubicSpline (not-a-knot) and PchipInterpolator through the six (ln n, ln RMSE) points; numpy quadratic "
                                "least-squares fit (degree 2) of ln RMSE on ln n"}}
    per, cmp_rows, col_err = {}, {}, 0.0
    for k in PROPOSALS:
        cells = qs["proposals"][k]["cells"]
        assert [int(c["n_paths"]) for c in cells] == [int(x) for x in ns]
        rm = np.array([c["rel_rmse"] for c in cells])
        ci = np.array([c["rel_rmse_ci95_bootstrap"] for c in cells])
        hw = (ci[:, 1] - ci[:, 0]) / (2.0 * rm)
        y = np.log(rm)
        dcell = base["classical_qmc"][k]
        dr, dci = float(dcell["rel_rmse"]), [float(x) for x in dcell["rel_rmse_ci95_bootstrap"]]
        dhw = (dci[1] - dci[0]) / (2.0 * dr)
        slope = (y[j] - y[j - 1]) / (lns[j] - lns[j - 1])
        y_chord = (1.0 - t) * y[j - 1] + t * y[j]
        ln_gap = math.log(dr) - y_chord
        noise = math.sqrt(dhw ** 2 + ((1.0 - t) * hw[j - 1]) ** 2 + (t * hw[j]) ** 2)
        entry = {"sweep_cells": [{"n": int(ns[i]), "replications": int(cells[i]["replications"]), "rel_rmse": float(rm[i]),
                                  "ci95_bootstrap": [float(ci[i, 0]), float(ci[i, 1])], "rel_halfwidth": float(hw[i])} for i in range(len(ns))],
                 "direct_at_M": {"n": M, "replications": int(dcell["replications"]), "rel_rmse": dr, "ci95_bootstrap": dci, "rel_halfwidth": float(dhw)},
                 "chord": {"rmse_at_M": math.exp(y_chord), "local_slope": float(slope), "gap_rmse": math.expm1(ln_gap),
                           "gap_n": math.expm1(ln_gap / abs(slope)),
                           "gap_rmse_over_direct_ci95": [dci[0] / math.exp(y_chord) - 1.0, dci[1] / math.exp(y_chord) - 1.0],
                           "gap_n_over_direct_ci95": [math.expm1(math.log(dci[0] / math.exp(y_chord)) / abs(slope)),
                                                      math.expm1(math.log(dci[1] / math.exp(y_chord)) / abs(slope))],
                           "noise95_rel_rmse": noise, "noise95_n": noise / abs(slope), "gap_over_noise95": ln_gap / noise,
                           "relative_halfwidth_of_the_bracketing_cells": [float(hw[j - 1]), float(hw[j])],
                           "relative_halfwidth_of_the_direct_run": float(dhw)},
                 "global_loglog_slope_in_benchmark_json": float(qs["proposals"][k]["loglog_slope"])}
        poly = np.poly1d(np.polyfit(lns, y, 2))
        curves = {"cubic_spline": (CubicSpline(lns, y), CubicSpline(lns, y).derivative()),
                  "pchip": (PchipInterpolator(lns, y), PchipInterpolator(lns, y).derivative()),
                  "quadratic_loglog_leastsq": (poly, poly.deriv())}
        for cname, (f, df) in curves.items():
            yM = float(f(lnM))
            xs = root_near(f, math.log(dr), lnM, lns[0], lns[-1])
            entry[cname] = {"rmse_at_M": math.exp(yM), "rmse_at_M_over_chord_minus_1": math.exp(yM - y_chord) - 1.0,
                            "local_slope": float(df(lnM)), "gap_rmse": math.exp(math.log(dr) - yM) - 1.0,
                            "gap_n": None if xs is None else M / math.exp(xs) - 1.0}
        # how far would the "queries needed" column of tilt_benchmark.json move under the smooth curves?
        column = src["derived"]["qmc_n_needed"][k]
        rows = {}
        for key, val in column.items():
            eps = float(key)
            if not (rm.min() <= eps <= rm.max()):
                assert val is None
                continue
            nc = chord_n(rm, ns, eps)
            col_err = max(col_err, abs(nc / val - 1.0))
            r = {"chord_n": nc, "benchmark_json_n": float(val)}
            for cname, (f, _df) in curves.items():
                xs = root_near(f, math.log(eps), math.log(nc), lns[0], lns[-1])
                r[f"{cname}_n"] = None if xs is None else math.exp(xs)
                r[f"{cname}_over_chord_minus_1"] = None if xs is None else math.exp(xs) / nc - 1.0
            rows[key] = r
        entry["queries_needed_column_under_smooth_curves"] = rows
        per[k] = entry
        cmp_rows[k] = rows
    out["per_proposal"] = per

    def rng(vals):
        vals = [v for v in vals if v is not None]
        return {"min": min(vals), "max": max(vals)}

    sm = {"chord_gap_rmse_range_over_proposals": rng([per[k]["chord"]["gap_rmse"] for k in PROPOSALS]),
          "chord_gap_n_range_over_proposals": rng([per[k]["chord"]["gap_n"] for k in PROPOSALS]),
          "noise95_n_range_over_proposals": rng([per[k]["chord"]["noise95_n"] for k in PROPOSALS]),
          "noise95_rel_rmse_range_over_proposals": rng([per[k]["chord"]["noise95_rel_rmse"] for k in PROPOSALS]),
          "gap_over_noise95_range_over_proposals": rng([per[k]["chord"]["gap_over_noise95"] for k in PROPOSALS]),
          "relative_halfwidth_bracketing_cells_range": rng([h for k in PROPOSALS for h in per[k]["chord"]["relative_halfwidth_of_the_bracketing_cells"]]),
          "relative_halfwidth_direct_runs_range": rng([per[k]["chord"]["relative_halfwidth_of_the_direct_run"] for k in PROPOSALS]),
          "relative_halfwidth_all_sweep_cells_range": rng([c["rel_halfwidth"] for k in PROPOSALS for c in per[k]["sweep_cells"]]),
          "proposals_with_gap_over_noise95_above_1": [k for k in PROPOSALS if per[k]["chord"]["gap_over_noise95"] > 1.0]}
    for cname in ("cubic_spline", "pchip", "quadratic_loglog_leastsq"):
        sm[f"{cname}_rmse_at_M_over_chord_minus_1_range"] = rng([per[k][cname]["rmse_at_M_over_chord_minus_1"] for k in PROPOSALS])
        sm[f"{cname}_gap_rmse_range_over_proposals"] = rng([per[k][cname]["gap_rmse"] for k in PROPOSALS])
        sm[f"{cname}_gap_n_range_over_proposals"] = rng([per[k][cname]["gap_n"] for k in PROPOSALS])
        sm[f"queries_needed_column_{cname}_over_chord_minus_1"] = {
            "per_peril_tilt_row": rng([r[f"{cname}_over_chord_minus_1"] for r in cmp_rows["peril"].values()]),
            "all_four_proposals": rng([r[f"{cname}_over_chord_minus_1"] for k in PROPOSALS for r in cmp_rows[k].values()])}
    # pooled over the four proposals (independent seeds per proposal and per size; treating the 95% half-widths as 1.96 sd, an approximation)
    lg = [math.log(per[k]["direct_at_M"]["rel_rmse"]) - math.log(per[k]["chord"]["rmse_at_M"]) for k in PROPOSALS]
    nz = [per[k]["chord"]["noise95_rel_rmse"] for k in PROPOSALS]
    sl = [abs(per[k]["chord"]["local_slope"]) for k in PROPOSALS]
    pooled_noise = math.sqrt(sum(x * x for x in nz)) / len(nz)
    pooled_noise_n = math.sqrt(sum((x / s) ** 2 for x, s in zip(nz, sl))) / len(nz)
    mean_n = float(np.mean([a / s for a, s in zip(lg, sl)]))
    sm["pooled_over_the_four_proposals"] = {
        "mean_gap_rmse": math.expm1(float(np.mean(lg))), "noise95_rel_rmse": pooled_noise, "mean_gap_over_noise95_rmse": float(np.mean(lg)) / pooled_noise,
        "mean_gap_n": math.expm1(mean_n), "noise95_n": pooled_noise_n, "mean_gap_over_noise95_n": mean_n / pooled_noise_n}
    sm["max_rel_difference_rederived_vs_benchmark_json_queries_needed_column"] = col_err
    out["summary"] = sm
    out["elapsed_seconds"] = time.time() - t0
    return out


# ------------------------------------------------------------------ driver
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--quick", action="store_true", help="skip the brute-force pass over all 2^30 lattice points; writes tilt_exact_extras_quick.json")
    ap.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 1), help="worker processes of the 2^30 pass (at most 8 are useful)")
    ap.add_argument("--out-dir", default=str(OUT_DIR), help="output folder (relative paths are resolved against the repository root)")
    ap.add_argument("--tilt-json", default=str(TILT_JSON), help="the committed tilt_benchmark.json that part (3) reads")
    args = ap.parse_args()
    out_dir = Path(args.out_dir)
    out_dir = out_dir if out_dir.is_absolute() else REPO / out_dir
    tilt_json = Path(args.tilt_json)
    tilt_json = tilt_json if tilt_json.is_absolute() else REPO / tilt_json
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    print("(1) lattice bias", flush=True)
    lat = lattice_section(args.workers, args.quick)
    print(f"    done in {lat['elapsed_seconds']:.1f} s", flush=True)
    print("(2) P_q(A)", flush=True)
    pqa = pqa_section()
    print("(3) chord gap", flush=True)
    chord = chord_section(tilt_json)
    res = {"meta": {"title": "Exact extras of the Stage 1 note: lattice bias of scrambled-Sobol importance sampling, P_q(A), chord gap of the "
                             "Sobol 'queries needed' column",
                    "script": "analysis/tilt_exact_extras.py", "quick_mode": bool(args.quick),
                    "inputs": ["results/classical_extension/tilt_benchmark.json (part 3 only)"],
                    "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__, "platform": platform.platform(),
                    "cpu_count": os.cpu_count(), "workers": args.workers,
                    "target": TARGETS[J], "targets": list(TARGETS), "scenarios": NAMES, "proposals": list(PROPOSALS),
                    "proposal_names": PROP_NAME, "state_orders": list(B.ORDERINGS),
                    "lattice_bits": BITS, "small_lattices_bits": list(SMALL_BITS),
                    "seeds": {"entropy": LATTICE_ENTROPY, "scheme": f"SeedSequence([{LATTICE_ENTROPY}, 0, {LATTICE_SECTION}, r]) for the {LATTICE_SCRAMBLES} "
                                                                       "scrambles of the lattice-property check; nothing else here is random"},
                    "labels": {"practical": "the Sobol importance sampler: classical, uses only the model definition; one query = one sampled path",
                               "verification": "exact enumeration of all 10^6 three-year paths or of the 2^30 lattice; uses the exact answer; not an estimator",
                               "ideal emulation": "not used: no IW-IQAE quantity appears in this file"},
                    "elapsed_seconds_wall": None},
           "lattice_bias": lat, "p_q_A": pqa, "chord_gap": chord}
    stem = "tilt_exact_extras_quick" if args.quick else "tilt_exact_extras"
    res["meta"]["elapsed_seconds_wall"] = time.time() - t0
    path = out_dir / f"{stem}.json"
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(res, fh, indent=1, default=jdefault)
        fh.write("\n")
    s = lat["summary"]
    print("\nrelative lattice bias, max over the five scenarios (both-exhausted target | all five targets):")
    for k in PROPOSALS:
        v = s["both_exhausted_max_over_scenarios"][k]
        a = s["all_five_targets_max_over_scenarios"][k]
        print(f"  {PROP_NAME[k]:11s} {v['max_abs_rel_bias']:.3e} ({v['scenario']})  |  {a['max_abs_rel_bias']:.3e} ({a['scenario']}, {a['target']})")
    print(f"  the three evaluations of the bias agree to {s['max_abs_difference_between_the_three_evaluations']:.1e} (absolute)")
    print("P_q(A) per scenario (" + " / ".join(PROP_NAME[k] for k in PROPOSALS) + "):")
    for n in NAMES:
        r = pqa["scenarios"][n]
        print(f"  {n:16s} " + "  ".join(f"{r[k]['P_q_A']:.4f}" for k in PROPOSALS))
    print("chord gap at M (chord RMSE, direct RMSE, gap in RMSE, gap in n, 95% noise in n):")
    for k in PROPOSALS:
        c = chord["per_proposal"][k]
        print(f"  {PROP_NAME[k]:11s} {c['chord']['rmse_at_M']:.5f}  {c['direct_at_M']['rel_rmse']:.5f}  {c['chord']['gap_rmse'] * 100:+.1f}%  "
              f"{c['chord']['gap_n'] * 100:+.1f}%  +-{c['chord']['noise95_n'] * 100:.1f}%")
    pl = chord["summary"]["pooled_over_the_four_proposals"]
    print(f"  pooled over the four proposals: gap in n {pl['mean_gap_n'] * 100:+.1f}% +-{pl['noise95_n'] * 100:.1f}% (95%, approximate)")
    print(f"wrote {path}  ({time.time() - t0:.0f} s)")
    not_equal = [k for k, v in lat["ceil_formula_check"].items() if isinstance(v, dict) and v.get("all_equal") is False]
    if not_equal or s["max_abs_difference_between_the_three_evaluations"] > 1e-12:
        print("CHECK FAILED: the ceil formula differs from brute force in", not_equal,
              "or the three evaluations of the lattice bias disagree by more than 1e-12", flush=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
