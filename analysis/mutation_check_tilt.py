"""Mutation check of jointloss/tilt.py against tests/test_tilt.py (classical extension: verification).

Run from the repo root:
    python analysis/mutation_check_tilt.py --workers 8     full run: baseline + all mutants (about 3-4 min on 8 workers)
    python analysis/mutation_check_tilt.py --quick         baseline + 4 mutants (smoke test, about 1 min); writes *_quick.json
    python analysis/mutation_check_tilt.py --dry-run       only check that every patch still applies exactly once; runs no test
    python analysis/mutation_check_tilt.py --only M13,A05  run only the mutants whose id starts with one of these prefixes
Writes ONLY into --out-dir (default results/classical_extension): mutation_check.json (--quick or --only: mutation_check_quick.json).
It never writes into the repository tree: every mutant lives in its own temporary copy (system temp folder; set TMP / TEMP to move it).

What it supports. docs/CLASSICAL_EXTENSION.md, section 6 "Verification", bullet "Mutation check": "26 deliberately broken variants of jointloss/tilt.py tried by a reviewer; mine were 25 ... caught by ...". The earlier
numbers came from throwaway scratch copies; this script is the committed, re-runnable version. Each variant is a deliberate defect
written as ONE (old -> new) string patch of the CURRENT jointloss/tilt.py (the patch must match exactly once, otherwise the mutant is
reported as "not_applicable", never dropped). For every mutant the script
  1. copies jointloss/, tests/, analysis/benchmark_tilt.py and the data the suite reads (results/official/validation,
     results/v2_results.json, results/classical_extension/tilt_benchmark.json and .md) into a fresh temporary folder,
  2. applies the patch to the copy of jointloss/tilt.py (line endings of the file are kept),
  3. runs  python -m pytest tests/test_tilt.py -x -q -p no:cacheprovider  there, with the interpreter that runs this script,
  4. records killed (a test failed) or survived (the suite passed), the first failing test (node id), the kind of failure, how many
     tests passed before the first failure (all of them for a survivor) and the run time (key "seconds").
The unmutated copy is run first in the same way (baseline); if it does not pass, nothing else is run. Mutants run in parallel
(--workers, default min(8, cpu_count)); each child process is single-threaded for BLAS (OMP/OPENBLAS/MKL_NUM_THREADS=1).

The two groups of mutants.
  reviewer   26 variants M01..M27 (M23 was never built) proposed by an independent code reviewer (id = the reviewer's folder name).
  author     25 variants A01..A25 tried by the author in three earlier rounds (the label "round-k Xn" is the name in that round's
             scratch script; k = 1: M1-M10, k = 2: P1-P6, k = 3: Q1-Q9). Four of them (A20-A23) are textually the same patch as a
             reviewer / earlier author variant; they are run anyway, and "same_mutated_file_as" says which one (identical files must
             give identical outcomes, which doubles as a flakiness check).
All patches were first derived from the throwaway copies (diff of each mutant against the version of jointloss/tilt.py it was made
from: commit 8d34c94 for the reviewer variants and round 3, b99d7a8 for round 2, d980057 for round 1) and then re-anchored on the
current code (the Sobol estimator gained an `order` option, so its patches changed anchor, not meaning).

Interpretation. "survived" does not by itself mean a test gap: a defect can be harmless (an equivalent mutant). The result block
"survivors" lists them; judge each one from its "defect" text. Quantum numbers do not occur here: the check is about the classical
IS code (jointloss/tilt.py), which the importance-weighted IQAE emulation (ideal, noiseless, query-counted) also loads proposals from.

Seeds: none. This script draws no random numbers; every random stream lives inside tests/test_tilt.py and is seeded there
(np.random.default_rng with fixed integers). Child processes get PYTHONHASHSEED=0.

This work was done with Claude Code (Sonnet 5.5, Stage 3).
"""
import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import scipy

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

OUT_DIR = REPO / "results" / "classical_extension"
TARGET = "jointloss/tilt.py"
PYTEST_ARGS = ["-m", "pytest", "tests/test_tilt.py", "-x", "-q", "-p", "no:cacheprovider"]
PYTEST_TIMEOUT_SECONDS = 1800
# What the suite needs next to jointloss/ and tests/ (the benchmark helper tests import analysis/benchmark_tilt.py, which reads the
# published v2 results; the derived-block test reads the committed benchmark json and md; the cross-check reads the official csv files).
COPY_DIRS = ["jointloss", "tests", "results/official/validation"]
COPY_FILES = ["analysis/benchmark_tilt.py", "results/v2_results.json", "results/classical_extension/tilt_benchmark.json",
              "results/classical_extension/tilt_benchmark.md"]
QUICK_IDS = ["M13_relvar_w_squared", "M02_sobol_denominator_n_plus_1", "M25_armijo_slack_too_big", "M17_tilt_bisection_flipped"]
CHILD_ENV = {"PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8", "OMP_NUM_THREADS": "1",
             "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1", "COLUMNS": "250", "PYTEST_ADDOPTS": ""}

# --------------------------------------------------------------------------------------------------------------------------
# The mutants: (id, group, origin, function, defect, old, new). `old` must occur exactly once in the current jointloss/tilt.py.
# --------------------------------------------------------------------------------------------------------------------------
SOBOL_U = "u = qmc.Sobol(d=years, scramble=True, seed=rng).random(n)"
SOBOL_TAIL = "    return (Fr[:, _walk(st)] * w).mean(axis=1)\n\n\ndef tilt_importance"
PERIL_GUARD = ('    if not (np.all(ex < m) and np.all(m < X.max(axis=0))):\n'
               '        raise ValueError("peril caps / years must lie strictly between E_p[loss] and the maximum loss of each peril")\n')
THETA_GUARD = ('    if theta < 0:\n'
               '        raise ValueError("the closed form needs theta >= 0 (the weight must be non-increasing in the path loss)")\n')
TRY_SOLVE = ('        try:\n'
             '            step = np.linalg.solve(cov, -grad)\n'
             '        except np.linalg.LinAlgError as exc:\n'
             '            raise ValueError("moment-matching tilt: singular covariance (target too close to the boundary)") from exc\n')
IS_TAIL = ("    w = path_weights(p, q, st)\n    Fr = F if rows is None else F[list(rows)]\n"
           "    return (Fr[:, _walk(st)] * w).mean(axis=1)\n\n\ndef sobol_is_estimate")

MUTANTS = [
    # ---- reviewer variants (folder names of the reviewer's throwaway copies)
    ("M01_sobol_extra_points", "reviewer", "reviewer M01", "sobol_is_estimate",
     "draws n + 1000 Sobol points but divides by n only (more paths than the budget)", SOBOL_U,
     "u = qmc.Sobol(d=years, scramble=True, seed=rng).random(n + 1000)"),
    ("M02_sobol_denominator_n_plus_1", "reviewer", "reviewer M02", "sobol_is_estimate",
     "Sobol estimate divides the weighted sum by n + 1 instead of n", SOBOL_TAIL,
     "    return (Fr[:, _walk(st)] * w).sum(axis=1) / (n + 1)\n\n\ndef tilt_importance"),
    ("M03_sobol_states_from_p_not_q", "reviewer", "reviewer M03", "sobol_is_estimate",
     "Sobol points are mapped through the CDF of p instead of q (weights then wrong)",
     "        st = _invert(u, np.cumsum(q))", "        st = _invert(u, np.cumsum(p))"),
    ("M04_sobol_same_scramble_every_call", "reviewer", "reviewer M04", "sobol_is_estimate",
     "Sobol scramble seed fixed to 12345 instead of drawn from rng (replications identical)",
     "qmc.Sobol(d=years, scramble=True, seed=rng).random(n)", "qmc.Sobol(d=years, scramble=True, seed=12345).random(n)"),
    ("M05_sobol_correlated_years", "reviewer", "reviewer M05", "sobol_is_estimate",
     "one Sobol dimension repeated for all years (the three years fully correlated)", SOBOL_U,
     "u = np.repeat(qmc.Sobol(d=1, scramble=True, seed=rng).random(n), years, axis=1)"),
    ("M06_peril_no_armijo_slack", "reviewer", "reviewer M06", "_solve_moment_tilt",
     "round-off slack of the Armijo line search set to 0 (the solver can stall near convergence)",
     "slack = 1e-13 * max(1.0, abs(g0))", "slack = 0.0"),
    ("M07_peril_loose_tol", "reviewer", "reviewer M07", "_solve_moment_tilt",
     "gradient tolerance of the peril moment solver loosened from 1e-10 to 1e-5",
     "def _solve_moment_tilt(p, X, m, tol=1e-10, max_iter=200):", "def _solve_moment_tilt(p, X, m, tol=1e-5, max_iter=200):"),
    ("M08_peril_swapped_targets", "reviewer", "reviewer M08", "exp_tilt_peril_proposal",
     "peril moment targets swapped (rain cap for the quake moment and vice versa)",
     "m = np.array([Lq, Lr]) / years", "m = np.array([Lr, Lq]) / years"),
    ("M09_peril_closed_form_swapped", "reviewer", "reviewer M09", "tilt_W_closed_form_peril",
     "thetas swapped in the closed form of W for the peril tilt",
     "np.exp(years * ln_z - thetas[0] * Lq - thetas[1] * Lr)", "np.exp(years * ln_z - thetas[1] * Lq - thetas[0] * Lr)"),
    ("M10_minvar_returns_CE_start", "reviewer", "reviewer M10", "oracle_min_variance_product_proposal",
     "L-BFGS-B limited to 3 iterations (returns almost the cross-entropy start point)",
     'options={"maxiter": 5000,', 'options={"maxiter": 3,'),
    ("M11_minvar_early_stop_30_iter", "reviewer", "reviewer M11", "oracle_min_variance_product_proposal",
     "L-BFGS-B limited to 30 iterations (early stop)", 'options={"maxiter": 5000,', 'options={"maxiter": 30,'),
    ("M12_minvar_single_p_power", "reviewer", "reviewer M12", "oracle_min_variance_product_proposal",
     "objective uses p to the power 1 instead of 2 (wrong second moment)",
     "c = 2.0 * (lp[i1] + lp[i2] + lp[i3]) + 2.0 * np.log(f[ev])", "c = 1.0 * (lp[i1] + lp[i2] + lp[i3]) + 2.0 * np.log(f[ev])"),
    ("M13_relvar_w_squared", "reviewer", "reviewer M13", "exact_is_stats",
     "second moment uses w squared (E_q[(f w)^2] computed with an extra weight factor)",
     "m2 = float(np.sum(P[ev] * f[ev] ** 2 * w))", "m2 = float(np.sum(P[ev] * f[ev] ** 2 * w ** 2))"),
    ("M14_neg_theta_no_shift", "reviewer", "reviewer M14", "tilted_proposal",
     "overflow shift of the tilt always uses loss.max() (a negative theta overflows)",
     "shift = loss.max() if theta >= 0 else loss.min()", "shift = loss.max()"),
    ("M15_W_closed_form_no_guard", "reviewer", "reviewer M15", "tilt_W_closed_form",
     "theta >= 0 guard of the closed form of W removed", THETA_GUARD, ""),
    ("M16_peril_hull_check_removed", "reviewer", "reviewer M16", "exp_tilt_peril_proposal",
     "existence check (caps / years strictly inside the loss range) removed", PERIL_GUARD, ""),
    ("M17_tilt_bisection_flipped", "reviewer", "reviewer M17", "exp_tilt_proposal",
     "bisection branches swapped (converges to the wrong end)",
     "lo, hi = (mid, hi) if mean_loss(p, loss, mid) < target else (lo, mid)",
     "lo, hi = (lo, mid) if mean_loss(p, loss, mid) < target else (mid, hi)"),
    ("M18_sobol_rows_ignored", "reviewer", "reviewer M18", "sobol_is_estimate",
     "`rows` argument ignored by the Sobol estimator (all rows returned)",
     "    Fr = F if rows is None else F[list(rows)]\n" + SOBOL_TAIL, "    Fr = F\n" + SOBOL_TAIL),
    ("M19_sobol_unscrambled", "reviewer", "reviewer M19", "sobol_is_estimate",
     "unscrambled Sobol sequence (deterministic, biased, ignores rng)",
     "qmc.Sobol(d=years, scramble=True, seed=rng).random(n)", "qmc.Sobol(d=years, scramble=False).random(n)"),
    ("M20_sobol_warnings_not_silenced", "reviewer", "reviewer M20", "sobol_is_estimate",
     "scipy's warning for a non-power-of-two n no longer silenced",
     '        warnings.simplefilter("ignore")\n        u = qmc', "        u = qmc"),
    ("M21_linalgerror_not_converted", "reviewer", "reviewer M21", "_solve_moment_tilt",
     "singular covariance no longer converted from LinAlgError to ValueError", TRY_SOLVE,
     "        step = np.linalg.solve(cov, -grad)\n"),
    ("M22_sobol_replaced_by_iid", "reviewer", "reviewer M22", "sobol_is_estimate",
     "scrambled Sobol replaced by i.i.d. uniforms (unbiased, but no quasi-Monte Carlo gain)", SOBOL_U, "u = rng.random((n, years))"),
    ("M24_exact_stats_gain_sqrtW", "reviewer", "reviewer M24", "exact_is_stats",
     "amplitude gain reported as sqrt(W) instead of sqrt(1 / W)",
     '"gain": float(np.sqrt(1.0 / W))', '"gain": float(np.sqrt(W))'),
    ("M25_armijo_slack_too_big", "reviewer", "reviewer M25", "_solve_moment_tilt",
     "Armijo round-off slack raised from 1e-13 to 1e-3 times max(1, |g0|) (a looser line-search acceptance)",
     "slack = 1e-13 * max(1.0, abs(g0))", "slack = 1e-3 * max(1.0, abs(g0))"),
    ("M26_sobol_weights_use_n_minus_1_points", "reviewer", "reviewer M26", "sobol_is_estimate",
     "last Sobol point dropped (n - 1 paths, divided by n - 1)",
     "    if order is None:\n        st = _invert(u, np.cumsum(q))", "    u = u[:-1]\n    if order is None:\n        st = _invert(u, np.cumsum(q))"),
    ("M27_sobol_double_n", "reviewer", "reviewer M27", "sobol_is_estimate",
     "draws 2 n Sobol points (twice the budget)", SOBOL_U, "u = qmc.Sobol(d=years, scramble=True, seed=rng).random(2 * n)"),
    # ---- author variants
    ("A01_inverted_likelihood_ratio", "author", "round-1 M1", "path_weights",
     "likelihood ratio inverted (q / p instead of p / q)",
     "np.prod((np.asarray(p, dtype=float) / q)[states], axis=1)", "np.prod((q / np.asarray(p, dtype=float))[states], axis=1)"),
    ("A02_rule_target_Lmax_over_years_minus_1", "author", "round-1 M2", "exp_tilt_proposal",
     "large-deviation rule uses L_max / (years - 1) instead of L_max / years",
     "target = max_term_loss(sc) / years", "target = max_term_loss(sc) / (years - 1)"),
    ("A03_tilt_not_normalised", "author", "round-1 M3", "tilted_proposal",
     "tilted proposal not normalised", "    return q / q.sum()\n\n\ndef mean_loss", "    return q\n\n\ndef mean_loss"),
    ("A04_second_moment_w_times_w", "author", "round-1 M4", "exact_is_stats",
     "second moment with an extra weight factor (written w * w)",
     "m2 = float(np.sum(P[ev] * f[ev] ** 2 * w))", "m2 = float(np.sum(P[ev] * f[ev] ** 2 * w * w))"),
    ("A05_closed_form_Z_power_years_minus_1", "author", "round-1 M5", "tilt_W_closed_form",
     "closed form of W uses Z^(years - 1)",
     "np.exp(years * ln_z - theta * max_term_loss(sc))", "np.exp((years - 1) * ln_z - theta * max_term_loss(sc))"),
    ("A06_is_estimate_forgets_the_weights", "author", "round-1 M6", "is_estimate",
     "i.i.d. importance-sampling estimator returns the unweighted mean", IS_TAIL,
     "    w = path_weights(p, q, st)\n    Fr = F if rows is None else F[list(rows)]\n"
     "    return (Fr[:, _walk(st)]).mean(axis=1)\n\n\ndef sobol_is_estimate"),
    ("A07_ce_proposal_uses_unconditional_p", "author", "round-1 M7", "oracle_ce_product_proposal",
     "cross-entropy proposal returns p (the unconditional law)",
     "marg = (cube.sum((1, 2)) + cube.sum((0, 2)) + cube.sum((0, 1))) / 3.0", "marg = p.copy()"),
    ("A08_W_takes_min_not_max", "author", "round-1 M8", "exact_is_stats",
     "W is the minimum instead of the maximum weight on the event",
     "W = float(np.max(f[ev] / scale * w))", "W = float(np.min(f[ev] / scale * w))"),
    ("A09_bisection_12_steps", "author", "round-1 M9", "exp_tilt_proposal",
     "bisection stops after 12 steps instead of 200 (theta not converged)", "for _ in range(200):", "for _ in range(12):"),
    ("A10_tilt_has_a_zero_state", "author", "round-1 M10", "tilted_proposal",
     "tilted proposal has q(3) = 0 although p(3) > 0 (absolute continuity violated)",
     "    return q / q.sum()\n\n\ndef mean_loss", "    q[3] = 0.0\n    return q / q.sum()\n\n\ndef mean_loss"),
    ("A11_peril_rule_cap_over_years_minus_1", "author", "round-2 P1", "exp_tilt_peril_proposal",
     "peril rule uses cap / (years - 1)", "m = np.array([Lq, Lr]) / years", "m = np.array([Lq, Lr]) / (years - 1)"),
    ("A12_peril_W_ignores_the_rain_term", "author", "round-2 P2", "tilt_W_closed_form_peril",
     "closed form of W for the peril tilt drops the rain term",
     "- thetas[0] * Lq - thetas[1] * Lr))", "- thetas[0] * Lq))"),
    ("A13_quake_rain_swapped_in_split", "author", "round-2 P3", "peril_losses",
     "quake and rain parts swapped in the peril split",
     "return (sc.eq_limit * (a + b) / 4.0, sc.rain_limit * (r1 + r2) * 1.0, 2.0 * sc.eq_limit, 2.0 * sc.rain_limit)",
     "return (sc.rain_limit * (r1 + r2) * 1.0, sc.eq_limit * (a + b) / 4.0, 2.0 * sc.rain_limit, 2.0 * sc.eq_limit)"),
    ("A14_newton_one_iteration", "author", "round-2 P4", "_solve_moment_tilt",
     "damped Newton gives up after 1 iteration", "for _ in range(max_iter):\n        z = X @ th", "for _ in range(1):\n        z = X @ th"),
    ("A15_peril_q_unnormalised", "author", "round-2 P5", "exp_tilt_peril_proposal",
     "peril proposal returned unnormalised",
     "    return q / q.sum(), (float(theta[0]), float(theta[1]))", "    return q, (float(theta[0]), float(theta[1]))"),
    ("A16_peril_theta_negated", "author", "round-2 P6", "exp_tilt_peril_proposal",
     "quake theta returned with the wrong sign",
     "return q / q.sum(), (float(theta[0]), float(theta[1]))", "return q / q.sum(), (-float(theta[0]), float(theta[1]))"),
    ("A17_sobol_is_ignores_the_weights", "author", "round-3 Q1", "sobol_is_estimate",
     "Sobol estimator returns the unweighted mean", SOBOL_TAIL, "    return (Fr[:, _walk(st)]).mean(axis=1)\n\n\ndef tilt_importance"),
    ("A18_minvar_returns_the_ce_proposal", "author", "round-3 Q2", "oracle_min_variance_product_proposal",
     "variance-minimising proposal replaced by the cross-entropy proposal",
     "    q = np.exp(res.x - res.x.max())\n    return q / q.sum()", "    return oracle_ce_product_proposal(sc, j, p, F)"),
    ("A19_minvar_gradient_sign_flipped", "author", "round-3 Q3", "oracle_min_variance_product_proposal",
     "gradient of the variance objective has the wrong sign", "3.0 * (np.exp(u) - m)", "3.0 * (m - np.exp(u))"),
    ("A20_armijo_slack_removed", "author", "round-3 Q4", "_solve_moment_tilt",
     "Armijo round-off slack removed (same patch as M06)", "slack = 1e-13 * max(1.0, abs(g0))", "slack = 0.0"),
    ("A21_negative_theta_shift_removed", "author", "round-3 Q5", "tilted_proposal",
     "overflow shift for negative theta removed (same patch as M14)",
     "shift = loss.max() if theta >= 0 else loss.min()", "shift = loss.max()"),
    ("A22_closed_form_accepts_negative_theta", "author", "round-3 Q6", "tilt_W_closed_form",
     "theta >= 0 guard removed (same patch as M15)", THETA_GUARD, ""),
    ("A23_W_takes_min", "author", "round-3 Q7", "exact_is_stats",
     "W is the minimum weight (same patch as A08)", "W = float(np.max(f[ev] / scale * w))", "W = float(np.min(f[ev] / scale * w))"),
    ("A24_relvar_drops_the_minus_1", "author", "round-3 Q8", "exact_is_stats",
     'relative variance without the "- 1"', '"relvar": m2 / a ** 2 - 1.0, "W": W', '"relvar": m2 / a ** 2, "W": W'),
    ("A25_linalgerror_leaks", "author", "round-3 Q9", "_solve_moment_tilt",
     "the except clause no longer catches LinAlgError (it leaks)",
     "        except np.linalg.LinAlgError as exc:\n"
     '            raise ValueError("moment-matching tilt: singular covariance (target too close to the boundary)") from exc',
     "        except ZeroDivisionError as exc:\n            raise ValueError('x') from exc"),
]
KEYS = ("id", "group", "origin", "function", "defect", "old", "new")


# --------------------------------------------------------------------------------------------------------------------------
def read_text(path):
    """(text with LF line endings, file used CRLF)."""
    raw = Path(path).read_bytes()
    return raw.decode("utf-8").replace("\r\n", "\n"), b"\r\n" in raw


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def apply_patch(text, old, new):
    """(number of occurrences of old, patched text or None unless there is exactly one)."""
    n = text.count(old)
    return n, (text.replace(old, new) if n == 1 else None)


def make_workdir(parent, tag, patched_tilt=None, crlf=False):
    """Fresh copy of what the suite needs; jointloss/tilt.py replaced by `patched_tilt` (LF text) if given."""
    work = Path(tempfile.mkdtemp(prefix=f"mc_{tag}_", dir=parent))
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc")
    copied, missing = [], []
    for rel in COPY_DIRS:
        if (REPO / rel).is_dir():
            shutil.copytree(REPO / rel, work / rel, ignore=ignore)
            copied.append(rel)
        else:
            missing.append(rel)
    for rel in COPY_FILES:
        if (REPO / rel).is_file():
            (work / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO / rel, work / rel)
            copied.append(rel)
        else:
            missing.append(rel)
    if patched_tilt is not None:
        data = patched_tilt.replace("\n", "\r\n") if crlf else patched_tilt
        (work / TARGET).write_bytes(data.encode("utf-8"))
    return work, copied, missing


SUMMARY_WORD = re.compile(r"(\d+) (passed|failed|skipped|errors?|warnings?|deselected|xfailed|xpassed)")
FAIL_LINE = re.compile(r"^(FAILED|ERROR) (\S+)(?: - (.*))?$", re.M)


def failure_kind(message):
    if not message:
        return None
    if message.startswith("assert") or message.startswith("AssertionError"):
        return "AssertionError"
    m = re.match(r"([A-Za-z_][\w.]*)\s*:", message)
    return m.group(1) if m else "other"


def run_pytest(work):
    env = {**os.environ, **CHILD_ENV}
    t0 = time.perf_counter()
    try:
        r = subprocess.run([sys.executable, *PYTEST_ARGS], cwd=work, env=env, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=PYTEST_TIMEOUT_SECONDS)
        rc, out, timed_out = r.returncode, r.stdout, False
    except subprocess.TimeoutExpired as exc:
        rc, out, timed_out = None, (exc.stdout or b"").decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or ""), True
    seconds = time.perf_counter() - t0
    lines = [ln for ln in out.splitlines() if ln.strip()]
    counts = {}
    if lines:
        for n, word in SUMMARY_WORD.findall(lines[-1]):
            counts[word.rstrip("s") if word in ("errors", "warnings") else word] = int(n)
    fails = FAIL_LINE.findall(out)
    first = fails[0] if fails else None
    return {"returncode": rc, "timed_out": timed_out, "counts": counts, "first_failing_test": first[1] if first else None,
            "failure_kind": failure_kind(first[2]) if first else None,
            "collection_error": bool(re.search(r"error(s)? during collection", out)), "seconds": round(seconds, 2)}


def classify(res):
    if res["timed_out"]:
        return "killed", "timeout"
    if res["returncode"] == 0:
        return "survived", None
    if res["returncode"] == 1:
        return "killed", "test_failure"
    if res["returncode"] == 2 and res["collection_error"]:
        return "killed", "collection_error"
    return "error", f"pytest_returncode_{res['returncode']}"


def run_mutant(spec, tmp_parent, tilt_text, crlf):
    rec = {k: spec[k] for k in ("id", "group", "origin", "function", "defect")}
    rec["patch"] = {"old": spec["old"], "new": spec["new"]}
    n, patched = apply_patch(tilt_text, spec["old"], spec["new"])
    rec["occurrences_of_old_in_tilt_py"] = n
    rec["_sha"] = sha(patched) if patched is not None else None
    if patched is None:
        rec.update(status="not_applicable", how=("old text not found" if n == 0 else f"old text matches {n} times, not exactly once"))
        return rec
    work, _, _ = make_workdir(tmp_parent, spec["id"][:3], patched, crlf)
    try:
        res = run_pytest(work)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    status, how = classify(res)
    rec.update(status=status, how=how, first_failing_test=res["first_failing_test"], failure_kind=res["failure_kind"],
               pytest_returncode=res["returncode"], tests_passed=res["counts"].get("passed", 0),
               tests_failed=res["counts"].get("failed", 0), tests_errors=res["counts"].get("error", 0),
               tests_skipped=res["counts"].get("skipped", 0), seconds=res["seconds"])
    return rec


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 1), help="mutants run in parallel (default min(8, cpu_count))")
    ap.add_argument("--quick", action="store_true", help="baseline + 4 mutants (smoke test); writes mutation_check_quick.json")
    ap.add_argument("--only", default="", help="comma-separated id prefixes; writes mutation_check_quick.json")
    ap.add_argument("--dry-run", action="store_true", help="only check that every patch matches exactly once; no test is run, nothing is written")
    ap.add_argument("--out-dir", default=str(OUT_DIR), help="output folder (default results/classical_extension)")
    args = ap.parse_args()
    t_start = time.perf_counter()

    out_dir = Path(args.out_dir)
    if not out_dir.is_absolute():
        out_dir = REPO / out_dir
    specs = [dict(zip(KEYS, m)) for m in MUTANTS]
    assert len({s["id"] for s in specs}) == len(specs), "duplicate mutant id"
    subset = QUICK_IDS if args.quick else [x for x in args.only.split(",") if x]
    if subset:
        specs = [s for s in specs if any(s["id"] == p or s["id"].startswith(p) for p in subset)]
        if not specs:
            sys.exit("no mutant matches --only / --quick")

    tilt_text, crlf = read_text(REPO / TARGET)
    if args.dry_run:
        bad = 0
        for s in specs:
            n = tilt_text.count(s["old"])
            bad += n != 1
            print(f"{s['id']:44s} old text occurs {n} time(s)" + ("" if n == 1 else "   <-- NOT APPLICABLE"))
        print(f"{len(specs) - bad} of {len(specs)} patches apply exactly once")
        return 0 if bad == 0 else 1

    out_dir.mkdir(parents=True, exist_ok=True)
    stem = "mutation_check_quick" if (args.quick or args.only) else "mutation_check"
    tmp_parent = tempfile.mkdtemp(prefix="mutation_check_")
    try:
        # ---- baseline: the unmutated copy must pass in the same harness
        work, copied, missing = make_workdir(tmp_parent, "base")
        try:
            base = run_pytest(work)
        finally:
            shutil.rmtree(work, ignore_errors=True)
        status, how = classify(base)
        baseline = {"status": "passed" if status == "survived" else "FAILED", "pytest_returncode": base["returncode"],
                    "tests_passed": base["counts"].get("passed", 0), "tests_failed": base["counts"].get("failed", 0),
                    "tests_skipped": base["counts"].get("skipped", 0), "first_failing_test": base["first_failing_test"],
                    "copied_paths": copied, "missing_paths": missing, "seconds": base["seconds"]}
        print(f"baseline (unmutated): {baseline['status']}, {baseline['tests_passed']} passed, {baseline['tests_skipped']} skipped, "
              f"{base['seconds']:.1f} s", flush=True)
        if baseline["status"] != "passed":
            sys.exit("the unmutated suite does not pass in the temporary copy: no mutant was run")

        # ---- mutants, in parallel
        done = []

        def task(s):
            rec = run_mutant(s, tmp_parent, tilt_text, crlf)
            done.append(rec["id"])
            print(f"[{len(done):2d}/{len(specs)}] {rec['id']:44s} {rec['status']:14s} {rec.get('first_failing_test') or ''}", flush=True)
            return rec

        with ThreadPoolExecutor(max_workers=max(1, args.workers)) as ex:
            recs = list(ex.map(task, specs))
    finally:
        shutil.rmtree(tmp_parent, ignore_errors=True)

    first_by_sha = {}
    for rec in recs:
        h = rec.pop("_sha")
        if h is None:
            continue
        if h in first_by_sha:
            rec["same_mutated_file_as"] = first_by_sha[h]
        else:
            first_by_sha[h] = rec["id"]

    def block(rs):
        return {"n_mutants": len(rs), "n_applicable": sum(r["status"] != "not_applicable" for r in rs),
                "n_killed": sum(r["status"] == "killed" for r in rs), "n_survived": sum(r["status"] == "survived" for r in rs),
                "n_not_applicable": sum(r["status"] == "not_applicable" for r in rs), "n_error": sum(r["status"] == "error" for r in rs),
                "survivors": [r["id"] for r in rs if r["status"] == "survived"],
                "not_applicable": [r["id"] for r in rs if r["status"] == "not_applicable"]}

    summary = {**block(recs), "n_distinct_mutated_files": len(first_by_sha),
               "by_group": {g: block([r for r in recs if r["group"] == g]) for g in ("reviewer", "author")},
               "identical_files_gave_identical_outcomes": all(
                   all(r[k] == next(q for q in recs if q["id"] == r["same_mutated_file_as"])[k]
                       for k in ("status", "first_failing_test", "tests_passed"))
                   for r in recs if "same_mutated_file_as" in r)}
    tests_text, _ = read_text(REPO / "tests" / "test_tilt.py")
    res = {
        "meta": {
            "title": "Mutation check of jointloss/tilt.py against tests/test_tilt.py (ideal-emulation code base; classical IS module)",
            "generated_with": "Claude Code (Sonnet 5.5, Stage 3)", "script": "analysis/mutation_check_tilt.py",
            "quick_mode": bool(args.quick or args.only),
            "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
            "platform": {"system": platform.platform(), "pytest": _pytest_version()},
            "cpu_count": os.cpu_count(), "workers": args.workers,
            "pytest_command": "python " + " ".join(PYTEST_ARGS),
            "child_environment": CHILD_ENV,
            "mutated_file": TARGET, "mutated_file_sha256_lf": sha(tilt_text),
            "test_file": "tests/test_tilt.py", "test_file_sha256_lf": sha(tests_text),
            "patch_rule": "each mutant is one (old -> new) string replacement of the current jointloss/tilt.py; old must match exactly once",
            "classification": {"killed": "pytest exited with failures (or a collection error / timeout) on the mutated copy",
                               "survived": "the whole suite passed on the mutated copy",
                               "not_applicable": "the old text no longer matches exactly once in jointloss/tilt.py (recorded, not run)"},
            "seeds": "none in this script; all randomness is inside tests/test_tilt.py (fixed integer seeds). PYTHONHASHSEED=0 for children.",
            "elapsed_seconds_wall": round(time.perf_counter() - t_start, 1)},
        "baseline": baseline,
        "summary": summary,
        "mutants": recs,
    }
    path = out_dir / f"{stem}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    s = summary
    print(f"killed {s['n_killed']} of {s['n_applicable']} applicable mutants ({s['n_mutants']} listed, {s['n_not_applicable']} not applicable); "
          f"survivors: {s['survivors']}; wrote {_shown(path)} ({time.perf_counter() - t_start:.0f} s)")
    return 0


def _shown(path):
    try:
        return str(Path(path).resolve().relative_to(REPO)).replace("\\", "/")
    except ValueError:
        return str(path)


def _pytest_version():
    try:
        import pytest
        return pytest.__version__
    except ImportError:
        return "unknown"


if __name__ == "__main__":
    sys.exit(main())
