"""Checks for jointloss/scaling_is.py (classical comparators for the n-country scaling study).

These tests use only this repository, not the official package, so they run with or without QJLB_ROOT.
Run:  python -m pytest tests/test_scaling_is.py -q      (about 3 s)
"""
import itertools
import math

import numpy as np
import pytest

from jointloss import scaling_is as SI
from jointloss.scaling import setup, targets

SEED = 20261125


def _latent_law_of_dp(n):
    S = setup(n)
    return np.array([S["pK"][k] * (S["pS"] if s else 1 - S["pS"]) for k, s in SI.LATENT])


@pytest.mark.parametrize("n", [2, 7])
def test_primitives_match_scaling_setup(n):
    P, S = SI.primitives(n), setup(n)
    assert P["lam0"] == pytest.approx(3 * S["c"], rel=1e-15)
    assert P["pS"] == pytest.approx(S["pS"], rel=1e-15)
    assert P["p_own"] == pytest.approx(S["p_own_rain"], rel=1e-15)
    # latent law: direct Poisson-tail sum agrees with scaling.setup (which uses 1 - sum, cancellation ~1e-6 rel)
    assert np.allclose(np.exp(SI.latent_logp(P)), _latent_law_of_dp(n), rtol=1e-6, atol=0)


@pytest.mark.parametrize("n", [2, 3, 6, 12, 20])
def test_per_latent_conditional_probabilities_reproduce_the_dp(n):
    _, g = SI.conditional_targets(n)
    t = targets(n)
    pl = _latent_law_of_dp(n)
    for target in SI.TARGETS:
        assert pl @ g[target] == pytest.approx(t[target], rel=1e-12)


@pytest.mark.parametrize("n", [2, 4, 9])
def test_bb_first_moment_by_own_count_enumeration(n):
    """E_q[f w] = a for the black-box estimator, via a route independent of scaling.setup's convolutions."""
    D = SI.bb_design(n, "all_exhausted")
    M1, M2 = SI.bb_exact_moments(D)
    _, g = SI.conditional_targets(n)
    plat = np.exp(D["lp"])
    assert M1 == pytest.approx(plat @ g["all_exhausted"], rel=1e-12)
    assert M1 == pytest.approx(targets(n)["all_exhausted"], rel=1e-8)
    assert M2 >= M1 ** 2


@pytest.mark.parametrize("n", [2, 3, 8, 20])
def test_bb_pair_balance_heuristic_exact_moments(n):
    """'At least 2': the balance-heuristic weights C(n,2)/e_2(rho) have E_q[f w] = a (multiset enumeration)."""
    D = SI.bb_design(n, "at_least_2_exhausted")
    M1, M2 = SI.bb_exact_moments(D)
    a = targets(n)["at_least_2_exhausted"]
    assert M1 == pytest.approx(a, rel=1e-12)
    assert 0.3 < M2 / a ** 2 - 1 < 1.0                      # relative variance 0.43-0.68 for n = 2..20


def test_log_esp_matches_brute_force():
    rng = np.random.default_rng(SEED)
    rho = rng.random((5, 6)) * 3
    rho[0, 2] = 0.0
    with np.errstate(divide="ignore"):
        logrho = np.log(rho)
    for m in (1, 2, 3, 6):
        brute = np.array([sum(np.prod(row[list(c)]) for c in itertools.combinations(range(6), m)) for row in rho])
        assert np.allclose(np.exp(SI._log_esp(logrho, m)), brute, rtol=1e-12)


@pytest.mark.parametrize("target", SI.TARGETS)
@pytest.mark.parametrize("method", ["BB", "GL", "GLP", "CMC"])
def test_estimators_are_unbiased_and_match_exact_variance(method, target):
    n, N = 3, 200_000
    D = SI.DESIGNS[method](n, target, SI.BASE)
    a = targets(n)[target]
    salt = ["BB", "GL", "GLP", "CMC"].index(method)                    # one independent stream per method
    r = SI.run_estimator(D, N, np.random.default_rng([SEED, n, SI.TARGETS.index(target), salt]))
    assert r["finite"]
    mom = SI.exact_moments(D)
    relvar = mom[1] / a ** 2 - 1 if mom is not None else r["sample_var"] / a ** 2
    z = (r["estimate"] - a) / math.sqrt(relvar * a * a / N)
    assert abs(z) < 4.5, (method, target, z)
    if mom is not None and method != "CMC" and relvar < 5:           # light-tailed cases: variance must agree
        assert r["sample_var"] / a ** 2 == pytest.approx(relvar, rel=0.15)


def test_nominal_simulator_reproduces_exact_targets():
    rng = np.random.default_rng(SEED)
    for n, target in ((2, "loss_exceed_T"), (6, "at_least_2_exhausted")):
        P = SI.primitives(n)
        f, _ = SI.mc_sample(P, target, 400_000, rng)
        a = targets(n)[target]
        assert abs(f.mean() - a) < 4.5 * math.sqrt(a * (1 - a) / len(f))


def test_methods_are_labelled_with_their_information_and_query_unit():
    for key, m in SI.METHODS.items():
        assert m["use"] and m["info"] and m["name"] and m["level"] and m["unit"]
    assert SI.METHODS["BB"]["info"] == "black-box" and "not structure-agnostic" in SI.METHODS["BB"]["level"]
    for key in ("GL", "GLP", "CMC", "DP"):
        assert SI.METHODS[key]["info"] == "structure-aware"
    assert "not a term outcome" in SI.METHODS["CMC"]["unit"]
    assert "oracle-assisted" in SI.METHODS["IQAE"]["use"]


@pytest.mark.parametrize("n", [2, 5, 20])
def test_gl_design_for_all_exhausted_is_the_dp(n):
    """Disclosed in METHODS: with theta = infinity the GL latent normaliser equals the exact answer."""
    D = SI.gl_design(n, "all_exhausted")
    assert np.all(np.isinf(D["theta"]))
    norm = float(np.exp(D["lp"] + D["F"]).sum())
    assert norm == pytest.approx(targets(n)["all_exhausted"], rel=1e-8)


def test_iqae_budget_accepts_both_confidence_levels():
    a = targets(2)["all_exhausted"]
    for alpha in (0.05, 1e-6):
        est, calls, cover = SI.iqae_runs(a, np.random.default_rng(SEED), alpha, reps=10, sweep=(0.5, 0.25))
        b, lo, hi = SI.iqae_budget_bootstrap(est, calls, a, n_boot=50, rng=np.random.default_rng(1))
        assert 0 < lo <= b <= hi and calls.min() > 0
