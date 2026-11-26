"""Conditioning (Rao-Blackwellisation) of the importance-sampling estimator of "both bonds exhausted": exact one-sample variances.

Run from the repo root:
    python analysis/conditioning_variance.py                  full run, about 3 s on one core (no worker processes)
    python analysis/conditioning_variance.py --out-dir DIR    write DIR/conditioning_variance.json instead (a relative DIR is
                                                              taken relative to the repository root)
Writes ONLY conditioning_variance.json into --out-dir (default results/classical_extension). It reads no result file, never
runs run_*.py and needs no network. All numbers are exact by enumeration (no sampling) except the small, separately labelled
monte_carlo_check block, whose random streams are seeded from fixed SeedSequence entropies (written into the json).

What it supports. docs/CLASSICAL_EXTENSION.md, section 7 (Limitations), item 5: the per-peril-tilt one-sample
relative variance of adb-base when the last year, and the last two years, of the 3-year path are summed out exactly (the
first number of that sentence is the relvar of the per-peril tilt in section 5.1), and item 8, which lists these
variances among the numbers that came from scratch scripts. It also gives the same variances for all five scenarios and for
the four proposals of benchmark_tilt.py (brief, single tilt, per-peril tilt, loss^2).

Quantity. A path is x = (s1, s2, s3), three i.i.d. annual states (100 states), f(x) = 1 if both bonds are exhausted, p the true
annual law, q a proposal, w(x) = prod_y p(s_y)/q(s_y). The plain estimator draws all three years from q and returns f w.
The conditioning estimator "sum the last k years exactly" (k = 1, 2) draws the first 3-k years from q and returns the exact
conditional expectation of f w given them, Z_k = E_q[f w | s_1..s_{3-k}] (Rao-Blackwellisation). Its one-sample relative
variance is  relvar_k = E_q[Z_k^2] / a^2 - 1  with a = E_p[f] the exact target (relvar_0 is the plain estimator, the quantity of
section 5.1). Because the undrawn years' weights cancel, Z_k = w_{3-k} E_p[f | drawn years] (w_{3-k} = product of the drawn years'
ratios), i.e. a drawn-years weight times an exact conditional probability under the true law; the script evaluates both forms.
These are PER-SAMPLE variances: a conditioned sample is not the same work as a path (it needs a table of exact conditional
probabilities, k backward passes over the 100 x 100 capped-state table, against the 3 forward passes of the exact solver,
jointloss.model.term_distribution), so the numbers say how much of the problem is solved exactly, not how fast a classical
sampler runs. Labels: the conditioning estimators and the four proposals are PRACTICAL (model definition only, no answer, no
tuning) but not black-box (they evaluate exact conditional probabilities); enumeration is VERIFICATION. Nothing here is
quantum: no IQAE, no oracle, no query count; the json lists the years sampled and summed and the table passes instead.

Independent routes (all must agree; the script exits with status 1 if one does not):
  A  path cube: the 10^6 path payoffs of jointloss.qae.path_payoffs, Z_k from the literal definition (conditional expectation
     under q of the full f w) and again as w_{3-k} E_p[f | drawn years];
  B  term-state DP: no path cube, h2[c] = P(event | capped state c after two years), h1[c] likewise after one year, built from the
     capped-state table jointloss.model.CAPTAB (the same table the exact solver uses);
  D  the event written directly as {sum of a >= 4, of b >= 4, of r1 >= 1, of r2 >= 1} over the three years from the 100 annual
     states alone (no CAPTAB, no target_functions), compared with the repo's indicator, and used by the Monte Carlo check;
  plus jointloss.tilt.exact_is_stats for the plain relvar, the exact solver for a, unbiasedness E_q[Z_k] = a, and a second
  formula for the variance (centred second moment).
The json stores pass / fail and the tolerances of these checks, not the differences (rounding noise of about 1e-15 that varies
with the machine; the regeneration check, analysis/compare_results.py, compares every result leaf exactly); the largest
differences are printed. The event is symmetric in the three years, so "the last year(s)" is without loss of generality
(checked on the cube).

Monte Carlo check (per-peril tilt, five scenarios): 2^20 independent one-sample values of each estimator are drawn exactly as the
estimator is described (3-k years from q by inverse CDF, the rest replaced by the exact conditional probability from route D)
and their mean and variance are compared with the exact values (a, relvar_k) in standard errors. It checks the estimator
against the formula; it is not where any number comes from.
Seeds: numpy SeedSequence([ENTROPY, scenario index, section, k]) with the entropy and the indices written into meta.seeds.

This script was written with Claude Code (Sonnet 5.5, Stage 3) to replace an uncommitted scratch check.
"""
import argparse
import itertools
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np
import scipy

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from jointloss import tilt as T                                                   # noqa: E402
from jointloss.model import (CAP, CAPTAB, SCENARIOS, STATES, TARGETS, annual_distribution,   # noqa: E402
                             exact_targets, target_functions)
from jointloss.qae import path_payoffs                                            # noqa: E402
from jointloss.weighted import brief_proposal                                     # noqa: E402

OUT_DIR = "results/classical_extension"
OUT_NAME = "conditioning_variance.json"
J = TARGETS.index("both_exhausted_prob")
NS = len(STATES)                      # 100 annual states
YEARS = 3
NAMES = list(SCENARIOS)
PROPOSALS = ("brief", "tilt", "peril", "loss2")
PROP_NOTE = {
    "brief": "q = 0.5 p + 0.5 normalise(p * loss), the brief's proposal (jointloss.weighted.brief_proposal)",
    "tilt": "q ~ p exp(theta * loss), E_q[annual loss] = L_max / 3 (jointloss.tilt.exp_tilt_proposal)",
    "peril": "q ~ p exp(theta_quake * quake loss + theta_rain * rain loss), the same rule per peril "
             "(jointloss.tilt.exp_tilt_peril_proposal)",
    "loss2": "q = 0.5 p + 0.5 normalise(p * loss^2), the v2 proposal (jointloss.weighted.brief_proposal(power=2))",
}
ESTIMATORS = (("plain", 0), ("sum_last_year", 1), ("sum_last_two_years", 2))     # (name, years summed out exactly)
ENTROPY = 20261126
SEC = {"monte_carlo": 1}
MC_N = 2 ** 20
MC_PROPOSAL = "peril"
TOL = {"a_enumeration_vs_exact_solver": 1e-12, "a_term_state_dp_vs_exact_solver": 1e-12,
       "literal_vs_conditional_probability_form": 1e-10, "path_cube_vs_term_state_dp_relvar": 1e-9,
       "plain_relvar_vs_exact_is_stats": 1e-9, "unbiasedness": 1e-10, "second_moment_vs_centred_formula": 1e-9,
       "monte_carlo_abs_z": 5.0}
STATES8 = STATES.astype(np.int8)
EXPECT = {1: "i,i->", 2: "ij,i,j->", 3: "ijk,i,j,k->"}


# ------------------------------------------------------------------ exact enumeration (no sampling)
def expect_q(Z, q):
    """E_q[Z] for Z indexed by the drawn years (i.i.d. annual law q); einsum, so no BLAS thread dependence."""
    return float(np.einsum(EXPECT[Z.ndim], Z, *([q] * Z.ndim)))


def direct_event_cube():
    """Route D: 1{sum_y a >= 4, sum_y b >= 4, sum_y r1 >= 1, sum_y r2 >= 1} for all 100^3 paths, from the annual states alone.

    The capped 3-year term state is min(sum of the annual states, model.CAP) componentwise, and both bonds are exhausted iff it
    equals CAP = (4, 4, 1, 1), i.e. iff each of the four counters (earthquake steps of country 1 and 2, rain triggers of country
    1 and 2) reaches its cap within the 3 years. The script compares this with the repo's indicator for every scenario.
    """
    ok = np.ones((NS, NS, NS), dtype=bool)
    for c in range(4):
        x = STATES[:, c]
        ok &= (x[:, None, None] + x[None, :, None] + x[None, None, :]) >= CAP[c]
    return ok


def cube_literal(f3, p, q):
    """Route A: Z_0, Z_1, Z_2 with Z_k = E_q[f w | the first 3-k years], the literal definition (full weight w, undrawn years under q)."""
    r = p / q
    z0 = f3 * (r[:, None, None] * r[None, :, None] * r[None, None, :])
    z1 = np.einsum("ijk,k->ij", z0, q)
    z2 = np.einsum("ij,j->i", z1, q)
    return z0, z1, z2


def cube_conditional_probability(f3, p, q):
    """Route A, second form: Z_k = w_{3-k} * E_p[f | the first 3-k years] (drawn-years weight times the exact conditional probability)."""
    r = p / q
    g2 = np.einsum("ijk,k->ij", f3, p)
    g1 = np.einsum("ij,j->i", g2, p)
    z0 = f3 * (r[:, None, None] * r[None, :, None] * r[None, None, :])
    return z0, r[:, None] * r[None, :] * g2, r * g1


def term_state_dp(p, q, f_term):
    """Route B: Z_1, Z_2 and a from the capped term-state table, without the 10^6-path cube.

    h2[c] = P(event | capped state c after two years) = sum_t p[t] f_term[CAPTAB[c, t]]; h1[c] likewise one year earlier.
    """
    h2 = np.einsum("ct,t->c", f_term[CAPTAB], p)
    h1 = np.einsum("ct,t->c", h2[CAPTAB], p)
    r = p / q
    c1 = CAPTAB[0]                                           # capped state after year 1 (= the annual state itself)
    c2 = CAPTAB[c1[:, None], np.arange(NS)[None, :]]         # capped state after years 1 and 2, shape (100, 100)
    return r[:, None] * r[None, :] * h2[c2], r * h1[c1], float(np.einsum("t,t->", h1[c1], p))


def moments(Z, q, a):
    """(relvar from the second moment, relvar from the centred second moment, E_q[Z]/a - 1)."""
    return expect_q(Z * Z, q) / a ** 2 - 1.0, expect_q((Z / a - 1.0) ** 2, q), expect_q(Z, q) / a - 1.0


def rel_diff(x, y):
    return float(np.max(np.abs(np.asarray(x) - np.asarray(y))) / np.max(np.abs(y)))


def make_proposals(sc, p):
    q_tilt, theta = T.exp_tilt_proposal(sc, p)
    q_peril, thetas = T.exp_tilt_peril_proposal(sc, p)
    props = {"brief": brief_proposal(sc, p), "tilt": q_tilt, "peril": q_peril, "loss2": brief_proposal(sc, p, power=2)}
    params = {"brief": {}, "tilt": {"theta": float(theta)}, "peril": {"theta_quake": float(thetas[0]), "theta_rain": float(thetas[1])},
              "loss2": {}}
    return props, params


# ------------------------------------------------------------------ Monte Carlo consistency check of the estimator itself
def mc_values(k, rng, p, q, g2d, g1d):
    """MC_N i.i.d. one-sample values of the estimator that draws 3-k years from q and replaces the rest by the exact conditional probability."""
    r = p / q
    st = np.minimum(np.searchsorted(np.cumsum(q), rng.random((MC_N, YEARS - k)), side="right"), NS - 1)
    if k == 0:                                               # the plain estimator; the event from the direct definition (route D)
        s = STATES8[st[:, 0]] + STATES8[st[:, 1]] + STATES8[st[:, 2]]
        return np.where((s >= CAP).all(axis=1), r[st[:, 0]] * r[st[:, 1]] * r[st[:, 2]], 0.0)
    if k == 1:
        return r[st[:, 0]] * r[st[:, 1]] * g2d[st[:, 0], st[:, 1]]
    return r[st[:, 0]] * g1d[st[:, 0]]


def mc_summary(y, a, relvar_exact):
    n = len(y)
    d2 = (y - a) ** 2
    se_mean = float(np.sqrt(y.var(ddof=1) / n))
    relvar_hat, se_relvar = float(d2.mean() / a ** 2), float(np.sqrt(d2.var(ddof=1) / n) / a ** 2)
    z_mean, z_var = float((y.mean() - a) / se_mean), float((relvar_hat - relvar_exact) / se_relvar)
    return {"samples": n, "mean_over_a_minus_1": float(y.mean() / a - 1.0), "z_mean": z_mean, "relvar_hat": relvar_hat,
            "relvar_exact": relvar_exact, "relvar_hat_over_exact": relvar_hat / relvar_exact, "z_relvar": z_var,
            "passed": bool(abs(z_mean) < TOL["monte_carlo_abs_z"] and abs(z_var) < TOL["monte_carlo_abs_z"])}


# ------------------------------------------------------------------ one scenario
def run_scenario(idx, name, f3d, failures):
    sc = SCENARIOS[name]
    p, F = annual_distribution(sc), target_functions(sc)
    a = float(exact_targets(sc)[J])
    f3 = path_payoffs(F)[J].reshape(NS, NS, NS)
    props, params = make_proposals(sc, p)
    chk = {"event_equals_direct_definition": bool(np.array_equal(f3 > 0.5, f3d)),
           "event_symmetric_in_years": bool(all(np.array_equal(f3, f3.transpose(perm)) for perm in itertools.permutations(range(3))))}
    # worst case over the four proposals (and the estimators) of each measured difference; keys are those of TOL
    worst = dict.fromkeys(TOL, 0.0)
    worst.pop("monte_carlo_abs_z")
    worst["a_enumeration_vs_exact_solver"] = abs(float(np.einsum("ijk,i,j,k->", f3, p, p, p)) / a - 1.0)
    out = {}
    for prop in PROPOSALS:
        q = props[prop]
        zl, zp = cube_literal(f3, p, q), cube_conditional_probability(f3, p, q)
        z1b, z2b, a_dp = term_state_dp(p, q, F[J])
        zb = {1: z1b, 2: z2b}
        rv = {}
        for est, k in ESTIMATORS:
            second, centred, bias = moments(zl[k], q, a)
            rv[est] = float(second)
            worst["unbiasedness"] = max(worst["unbiasedness"], abs(bias))
            worst["second_moment_vs_centred_formula"] = max(worst["second_moment_vs_centred_formula"], abs(second - centred) / abs(second))
            worst["literal_vs_conditional_probability_form"] = max(worst["literal_vs_conditional_probability_form"], rel_diff(zl[k], zp[k]))
            if k > 0:
                second_b = moments(zb[k], q, a)[0]
                worst["path_cube_vs_term_state_dp_relvar"] = max(worst["path_cube_vs_term_state_dp_relvar"], abs(second_b - second) / abs(second))
        worst["a_term_state_dp_vs_exact_solver"] = max(worst["a_term_state_dp_vs_exact_solver"], abs(a_dp / a - 1.0))
        relvar_stats = float(T.exact_is_stats(sc, q, J, p, F)["relvar"])
        worst["plain_relvar_vs_exact_is_stats"] = max(worst["plain_relvar_vs_exact_is_stats"], abs(rv["plain"] - relvar_stats) / relvar_stats)
        out[prop] = {"label": "practical (proposal from the model definition only)", **params[prop],
                     "relvar_one_sample": rv,
                     "variance_ratio_plain_over": {"sum_last_year": rv["plain"] / rv["sum_last_year"],
                                                   "sum_last_two_years": rv["plain"] / rv["sum_last_two_years"]}}
    # only pass / fail goes into the json: the differences themselves are rounding noise (about 1e-15) that depends on the
    # machine, and the regeneration check compares every result leaf exactly; they are printed by main() instead
    chk["agreement_within_tolerance"] = {k: bool(v <= TOL[k]) for k, v in worst.items()}
    for key, value in worst.items():
        if value > TOL[key]:
            failures.append(f"{name}: {key} = {value:.3e} exceeds {TOL[key]:.0e}")
    for key in ("event_equals_direct_definition", "event_symmetric_in_years"):
        if not chk[key]:
            failures.append(f"{name}: {key} is False")

    # Monte Carlo consistency check, per-peril tilt only
    q = props[MC_PROPOSAL]
    g2d = np.einsum("ijk,k->ij", f3d.astype(float), p)
    g1d = np.einsum("ij,j->i", g2d, p)
    mc = {"proposal": MC_PROPOSAL, "samples": MC_N}
    for est, k in ESTIMATORS:
        rng = np.random.default_rng(np.random.SeedSequence([ENTROPY, idx, SEC["monte_carlo"], k]))
        s = mc_summary(mc_values(k, rng, p, q, g2d, g1d), a, out[MC_PROPOSAL]["relvar_one_sample"][est])
        mc[est] = s
        if not s["passed"]:
            failures.append(f"{name}: Monte Carlo check of '{est}' failed (z_mean {s['z_mean']:.2f}, z_relvar {s['z_relvar']:.2f})")
    return {"a_exact": a, "proposals": out, "checks": chk}, mc, worst


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out-dir", default=OUT_DIR,
                    help="output folder; a relative path is taken relative to the repository root (default results/classical_extension)")
    args = ap.parse_args()
    out_dir = Path(args.out_dir)
    if not out_dir.is_absolute():
        out_dir = REPO / out_dir
    t0 = time.perf_counter()
    f3d = direct_event_cube()
    failures, scenarios, mcs, largest = [], {}, {}, {}
    for idx, name in enumerate(NAMES):
        scenarios[name], mcs[name], worst = run_scenario(idx, name, f3d, failures)
        largest = {k: max(largest.get(k, 0.0), v) for k, v in worst.items()}
        r = scenarios[name]["proposals"][MC_PROPOSAL]["relvar_one_sample"]
        print(f"{name:17s} per-peril tilt, one-sample relvar: plain {r['plain']:9.4f}  last year summed {r['sum_last_year']:8.4f}  "
              f"last two years summed {r['sum_last_two_years']:8.5f}", flush=True)
    res = {
        "meta": {
            "title": "Conditioning (Rao-Blackwellisation) of importance sampling for 'both bonds exhausted': exact one-sample relative variances",
            "script": "analysis/conditioning_variance.py", "command": "python analysis/conditioning_variance.py",
            "supports": "docs/CLASSICAL_EXTENSION.md section 7 items 5 and 8 (conditioning variances, per-peril tilt, adb-base)",
            "generated_with": "Claude Code (Sonnet 5.5, Stage 3)",
            "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
            "target": "both_exhausted_prob", "target_index": J, "years": YEARS, "annual_states": NS,
            "scenarios": NAMES, "proposals": PROP_NOTE,
            "labels": {"practical": "uses only the model definition (no answer, no tuning, no pilot run); the conditioning estimators "
                                    "are practical but not black-box: they evaluate exact conditional probabilities",
                       "verification": "exact enumeration of the 100 annual states / 10^6 paths; not an estimator",
                       "ideal emulation / query count": "not applicable: nothing quantum is computed here"},
            "seeds": {"entropy": ENTROPY, "scheme": "numpy.random.SeedSequence([ENTROPY, scenario_index, section, years_summed]); "
                                                    "sections: " + json.dumps(SEC),
                      "scenario_index": {n: i for i, n in enumerate(NAMES)}},
            "monte_carlo_samples_per_estimator": MC_N, "tolerances": TOL,
            "elapsed_seconds_wall": None,
        },
        "definitions": {
            "relvar_one_sample": "E_q[Z_k^2] / a^2 - 1, Z_k = E_q[f w | the first 3-k years drawn from q] = w_{3-k} E_p[f | those years]; "
                                 "f = both bonds exhausted, w = likelihood ratio, a = E_p[f] (exact solver)",
            "estimators": {est: {"years_sampled": YEARS - k, "years_summed_exactly": k, "backward_passes_of_the_capped_state_table": k,
                                 "fraction_of_the_exact_solvers_passes": k / YEARS} for est, k in ESTIMATORS},
            "exact_solver_forward_passes": YEARS,
            "passes_note": "a structural count of passes over the 100 x 100 capped-state table (jointloss.model.term_distribution makes "
                           "one per year), not a ratio of run times",
            "per_sample_not_per_query": "relvar is per sample; a conditioned sample draws fewer years but needs the table of exact "
                                        "conditional probabilities, so the comparison with a path query is not like for like",
        },
        "headline_adb_base_per_peril_tilt": {
            "where": "scenarios.adb-base.proposals.peril.relvar_one_sample",
            "relvar_one_sample": scenarios["adb-base"]["proposals"]["peril"]["relvar_one_sample"]},
        "scenarios": scenarios,
        "monte_carlo_check": mcs,
        "checks_failed": failures,
    }
    res["meta"]["elapsed_seconds_wall"] = time.perf_counter() - t0
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / OUT_NAME, "w") as f:
        json.dump(res, f, indent=1)
    print("largest differences between routes over all scenarios and proposals (tolerances: see the json):")
    for k, v in largest.items():
        print(f"    {k:42s} {v:.1e}   (tolerance {TOL[k]:.0e})")
    print(f"wrote {OUT_NAME} in {res['meta']['elapsed_seconds_wall']:.1f} s; checks failed: {len(failures)}")
    for msg in failures:
        print("  CHECK FAILED:", msg)
    if failures:
        sys.exit(1)


if __name__ == "__main__":
    main()
