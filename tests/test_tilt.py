"""Checks for the exponential-tilt importance sampler (jointloss/tilt.py).

Run from the repo root:   python -m pytest tests/test_tilt.py -q        (about 15 s)

These tests need only the in-repo exact model. They do NOT need the official package, so they run (and
must pass) whether or not QJLB_ROOT is set; tests/test_official.py is the file that skips when it is
unset. The one cross-check against the official solver uses the official exact reference values that
`qjlb validate` already recorded in results/official/validation/*.csv, and skips cleanly if those files
are absent. All "exact" checks enumerate the 10^6 three-year paths; none relies on sampling except the
one explicit statistical test (fixed seed, tolerance in exact standard errors).
"""
import csv
import sys
import warnings
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from jointloss import tilt as T                                              # noqa: E402
from jointloss.baselines import importance                                   # noqa: E402
from jointloss.model import (SCENARIOS, annual_distribution, annual_loss, exact_targets,  # noqa: E402
                             target_functions, term_losses)
from jointloss.qae import path_payoffs, term_path_distribution               # noqa: E402
from jointloss.weighted import brief_proposal, encode                        # noqa: E402

J = 4                      # both_exhausted_prob
DELTA = 0.25               # log-weight grid used by the repo
NAMES = list(SCENARIOS)
LMAX = 160.0               # maximum term loss, identical in all five ADB scenarios


@pytest.fixture(scope="module")
def world():
    """Per-scenario cache of everything that needs the 10^6-path enumeration."""
    out = {}
    for name, sc in SCENARIOS.items():
        p, F = annual_distribution(sc), target_functions(sc)
        q, theta = T.exp_tilt_proposal(sc, p)
        out[name] = dict(sc=sc, p=p, F=F, q=q, theta=theta, loss=annual_loss(sc),
                         Fp=path_payoffs(F), P=term_path_distribution(p))
    return out


# ---------------------------------------------------------------- the proposal
@pytest.mark.parametrize("name", NAMES)
def test_tilt_is_a_valid_proposal(world, name):
    w = world[name]
    assert abs(w["q"].sum() - 1.0) < 1e-12
    assert np.all(np.isfinite(w["q"]))
    assert np.all(w["q"][w["p"] > 0] > 0)                  # absolute continuity: p << q
    assert w["theta"] > 0


@pytest.mark.parametrize("name", NAMES)
def test_theta_satisfies_the_large_deviation_rule(world, name):
    w = world[name]
    assert term_losses(w["sc"])[2].max() == pytest.approx(LMAX)
    assert abs(w["q"] @ w["loss"] - LMAX / 3) < 1e-9
    # same rule with another horizon: E_q[loss] = L_max / years
    q2, th2 = T.exp_tilt_proposal(w["sc"], w["p"], years=2)
    assert abs(q2 @ w["loss"] - LMAX / 2) < 1e-9 and th2 > w["theta"]


def test_explicit_theta_is_used_verbatim_and_unreachable_targets_are_rejected():
    sc = SCENARIOS["adb-base"]
    p, loss = annual_distribution(sc), annual_loss(sc)
    q, th = T.exp_tilt_proposal(sc, p, theta=0.03)
    ref = p * np.exp(0.03 * loss)                          # direct, unshifted formula
    assert th == 0.03 and np.allclose(q, ref / ref.sum(), rtol=1e-12, atol=0)
    with pytest.raises(ValueError):                        # L_max/1 equals the largest annual loss: no finite theta
        T.exp_tilt_proposal(sc, p, years=1)
    with pytest.raises(ValueError):                        # L_max/1000 is below E_p[loss]: not a tail event
        T.exp_tilt_proposal(sc, p, years=1000)


# ---------------------------------------------------------------- likelihood ratio, unbiasedness
@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("j", range(5))
def test_expectation_under_q_of_f_times_w_is_exact(world, name, j):
    """E_q[f w] = E_p[f] by enumeration of all 10^6 paths (not sampling), for every target row."""
    w = world[name]
    Q = term_path_distribution(w["q"])
    lw = np.exp(T.path_log_weights(w["p"], w["q"]))
    assert float((Q * lw) @ w["Fp"][j]) == pytest.approx(exact_targets(w["sc"])[j], rel=1e-12, abs=0)


@pytest.mark.parametrize("name", NAMES)
def test_path_weights_equal_the_enumerated_ratio(world, name):
    w = world[name]
    rng = np.random.default_rng(3)
    st = rng.integers(0, 100, size=(2000, 3))
    lw = T.path_log_weights(w["p"], w["q"]).reshape(100, 100, 100)
    assert np.allclose(T.path_weights(w["p"], w["q"], st), np.exp(lw[st[:, 0], st[:, 1], st[:, 2]]), rtol=1e-12)


def test_is_estimate_with_the_brief_proposal_is_the_repos_importance_sampler():
    sc = SCENARIOS["adb-base"]
    p, F = annual_distribution(sc), target_functions(sc)
    mine = T.is_estimate(5000, np.random.default_rng(7), p, F, brief_proposal(sc, p))
    repo = importance(sc, 5000, np.random.default_rng(7), p, F)
    assert np.allclose(mine, repo, rtol=1e-9, atol=0)
    sub = T.is_estimate(5000, np.random.default_rng(7), p, F, brief_proposal(sc, p), rows=[J])
    assert sub.shape == (1,) and sub[0] == pytest.approx(mine[J], rel=1e-12)


def test_tilt_importance_has_the_baselines_call_signature():
    sc = SCENARIOS["adb-base"]
    est = T.tilt_importance(sc, 2000, np.random.default_rng(1))
    assert est.shape == (5,) and np.all(np.isfinite(est))
    q, _ = T.exp_tilt_proposal(sc, annual_distribution(sc))
    same = T.tilt_importance(sc, 2000, np.random.default_rng(1), q=q)
    assert np.array_equal(est, same)


@pytest.mark.parametrize("name", ["adb-base", "adb-rain-cover"])
def test_mean_of_200_tilt_estimates_is_within_4_exact_standard_errors(world, name):
    w = world[name]
    n, reps = 20_000, 200
    st = T.exact_is_stats(w["sc"], w["q"], J, w["p"], w["F"])
    sd_exact = st["a"] * np.sqrt(st["relvar"] / n)         # exact SD of one estimate
    rng = np.random.default_rng(20261125)
    est = np.array([T.is_estimate(n, rng, w["p"], w["F"], w["q"], rows=[J])[0] for _ in range(reps)])
    se = sd_exact / np.sqrt(reps)
    assert abs(est.mean() - st["a"]) < 4 * se
    assert 0.6 < est.std(ddof=1) / sd_exact < 1.6          # spread is the right order (heavy-ish tail: loose)


# ---------------------------------------------------------------- exact variance, W, closed form
@pytest.mark.parametrize("name", NAMES)
def test_closed_form_W_equals_the_enumerated_maximum_weight(world, name):
    w = world[name]
    enumerated = T.max_path_weight(w["sc"], w["q"], J, w["p"], w["F"])
    assert T.tilt_W_closed_form(w["sc"], w["p"], w["theta"]) == pytest.approx(enumerated, rel=1e-9)
    # W is attained at S = L_max, e.g. the weight of the path (99, 0, 0): Z^3 exp(-theta L_max)
    ell = np.log(w["p"]) - np.log(w["q"])
    assert np.exp(ell[99] + 2 * ell[0]) == pytest.approx(enumerated, rel=1e-9)


@pytest.mark.parametrize("name", NAMES)
def test_exact_relvar_matches_a_direct_second_moment_and_obeys_the_bound(world, name):
    w = world[name]
    f = w["Fp"][J]
    for q in (brief_proposal(w["sc"], w["p"]), brief_proposal(w["sc"], w["p"], power=2), w["q"],
              T.oracle_ce_product_proposal(w["sc"], J, w["p"], w["F"])):
        st = T.exact_is_stats(w["sc"], q, J, w["p"], w["F"])
        Q = term_path_distribution(q)
        wt = np.exp(T.path_log_weights(w["p"], q))
        direct = float(np.sum(Q * (f * wt) ** 2)) / st["a"] ** 2 - 1.0       # E_q[(f w)^2]/a^2 - 1
        assert st["relvar"] == pytest.approx(direct, rel=1e-9)
        assert st["a"] == pytest.approx(exact_targets(w["sc"])[J], rel=1e-12)
        assert 0 < st["relvar"] <= st["relvar_bound"] * (1 + 1e-12)           # relvar <= W/a - 1 for an indicator
        assert st["gain"] == pytest.approx(np.sqrt(1.0 / st["W"]), rel=1e-12)


@pytest.mark.parametrize("name", NAMES)
def test_tilt_beats_the_brief_proposal_and_sits_above_the_ce_reference(world, name):
    """Regression of a RESULT (not a theorem): ordering of exact variances in all five scenarios (CE = KL-optimal reference)."""
    w = world[name]
    rv = lambda q: T.exact_relvar(w["sc"], q, J, w["p"], w["F"])
    brief, loss2 = rv(brief_proposal(w["sc"], w["p"])), rv(brief_proposal(w["sc"], w["p"], power=2))
    tilt, ce = rv(w["q"]), rv(T.oracle_ce_product_proposal(w["sc"], J, w["p"], w["F"]))
    assert ce < tilt < loss2 < brief


# ---------------------------------------------------------------- the peril-split tilt (extension beyond the spec)
@pytest.fixture(scope="module")
def peril(world):
    return {n: dict(zip(("q", "th"), T.exp_tilt_peril_proposal(w["sc"], w["p"]))) for n, w in world.items()}


@pytest.mark.parametrize("name", NAMES)
def test_peril_tilt_is_valid_and_satisfies_both_large_deviation_rules(world, peril, name):
    w, pe = world[name], peril[name]
    lq, lr, Lq, Lr = T.peril_losses(w["sc"])
    assert np.allclose(lq + lr, w["loss"], rtol=0, atol=1e-12)                    # the split adds up
    assert (Lq, Lr) == (2 * w["sc"].eq_limit, 2 * w["sc"].rain_limit) and Lq + Lr == LMAX
    assert abs(pe["q"].sum() - 1) < 1e-12 and np.all(pe["q"][w["p"] > 0] > 0)
    assert abs(pe["q"] @ lq - Lq / 3) < 1e-8 and abs(pe["q"] @ lr - Lr / 3) < 1e-8
    assert min(pe["th"]) > 0
    q2, th2 = T.exp_tilt_peril_proposal(w["sc"], w["p"], years=2)                 # same rules with another horizon
    assert abs(q2 @ lq - Lq / 2) < 1e-8 and abs(q2 @ lr - Lr / 2) < 1e-8 and th2[0] > pe["th"][0]


def test_peril_tilt_rejects_unreachable_caps():
    sc = SCENARIOS["adb-base"]
    p = annual_distribution(sc)
    for years in (1, 1000):                    # cap/1 is the maximum loss; cap/1000 is below E_p[loss]
        with pytest.raises(ValueError):
            T.exp_tilt_peril_proposal(sc, p, years=years)


@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("j", range(5))
def test_peril_tilt_is_unbiased_by_enumeration_for_every_target(world, peril, name, j):
    w, q = world[name], peril[name]["q"]
    est = float((term_path_distribution(q) * np.exp(T.path_log_weights(w["p"], q))) @ w["Fp"][j])
    assert est == pytest.approx(exact_targets(w["sc"])[j], rel=1e-12, abs=0)


@pytest.mark.parametrize("name", NAMES)
def test_peril_tilt_closed_form_W_equals_the_enumerated_maximum_weight(world, peril, name):
    w, pe = world[name], peril[name]
    enumerated = T.max_path_weight(w["sc"], pe["q"], J, w["p"], w["F"])
    assert T.tilt_W_closed_form_peril(w["sc"], w["p"], pe["th"]) == pytest.approx(enumerated, rel=1e-9)


@pytest.mark.parametrize("name", NAMES)
def test_peril_tilt_improves_on_the_single_theta_tilt_and_sits_near_the_ce_reference(world, peril, name):
    """Regression of a RESULT: exact variances in all five scenarios (the CE proposal is an oracle-assisted reference, not a bound)."""
    w = world[name]
    rv = lambda q: T.exact_relvar(w["sc"], q, J, w["p"], w["F"])
    r_single, r_peril = rv(w["q"]), rv(peril[name]["q"])
    r_ce = rv(T.oracle_ce_product_proposal(w["sc"], J, w["p"], w["F"]))
    assert r_peril < 0.5 * r_single and r_peril < 1.1 * r_ce


@pytest.mark.parametrize("name", NAMES)
def test_encode_with_the_peril_tilt_is_unbiased_on_the_repo_grid(world, peril, name):
    w = world[name]
    e = encode(w["sc"], J, peril[name]["q"], DELTA, w["p"], w["F"])
    assert abs(e["bias_rel"]) < 1e-9 and e["gain"] > encode(w["sc"], J, w["q"], DELTA, w["p"], w["F"])["gain"]


@pytest.mark.parametrize("name", NAMES)
def test_brief_proposal_W_also_has_a_closed_form_8E_over_E_plus_Lmax(world, name):
    """q = (p + p loss/E)/2 gives p/q = 2E/(E+loss), convex-log in loss: the largest event weight is at (L_max, 0, 0)."""
    w = world[name]
    E = float(w["p"] @ w["loss"])
    assert T.max_path_weight(w["sc"], brief_proposal(w["sc"], w["p"]), J, w["p"], w["F"]) == pytest.approx(8 * E / (E + LMAX), rel=1e-9)


# ---------------------------------------------------------------- the ORACLE product proposal
@pytest.mark.parametrize("name", ["adb-base", "adb-rain-stress"])
def test_oracle_ce_product_proposal_is_valid_and_cross_entropy_optimal(world, name):
    w = world[name]
    qs = T.oracle_ce_product_proposal(w["sc"], J, w["p"], w["F"])
    assert abs(qs.sum() - 1) < 1e-12 and np.all(qs > 0)
    cube = (w["P"] * w["Fp"][J]).reshape(100, 100, 100)
    pa = cube / cube.sum()                                 # conditional law of the path given the event
    marg = [pa.sum((1, 2)), pa.sum((0, 2)), pa.sum((0, 1))]

    def cross_entropy(q):                                  # -E_{p_A}[ln q^(x)3(path)] = sum_y -sum_s marg_y(s) ln q(s)
        return float(-sum(m @ np.log(q) for m in marg))

    rng = np.random.default_rng(5)
    others = [w["q"], brief_proposal(w["sc"], w["p"]), w["p"]]
    for _ in range(5):                                     # random multiplicative perturbations of q*
        r = qs * np.exp(0.05 * rng.standard_normal(100))
        others.append(r / r.sum())
    for other in others:
        assert cross_entropy(qs) <= cross_entropy(other) + 1e-12
    assert np.allclose(qs, sum(marg) / 3, rtol=1e-12, atol=0)


# ---------------------------------------------------------------- the importance-weighted amplitude encoding
@pytest.mark.parametrize("name", NAMES)
def test_encode_with_the_tilt_is_unbiased_on_the_repo_grid(world, name):
    w = world[name]
    e = encode(w["sc"], J, w["q"], DELTA, w["p"], w["F"])
    assert abs(e["bias_rel"]) < 1e-9
    # the snapped proposal is itself a valid annual law and the encoded amplitude is a / W
    assert abs(e["q"].sum() - 1) < 1e-12 and e["a_enc"] == pytest.approx(e["a"] / e["W"], rel=1e-9)
    # regression of a result: on the same grid the tilt's W is below the brief proposal's W
    brief = encode(w["sc"], J, brief_proposal(w["sc"], w["p"]), DELTA, w["p"], w["F"])
    assert e["W"] < brief["W"] and e["gain"] > brief["gain"] > 1


def test_encode_with_the_tilt_is_unbiased_for_every_target():
    sc = SCENARIOS["adb-base"]
    p, F = annual_distribution(sc), target_functions(sc)
    q, _ = T.exp_tilt_proposal(sc, p)
    for j in range(5):
        assert abs(encode(sc, j, q, DELTA, p, F)["bias_rel"]) < 1e-9


# ---------------------------------------------------------------- independent cross-check of the exact model
def _official_reference(name):
    path = REPO / "results" / "official" / "validation" / f"{name}.csv"
    if not path.is_file():
        pytest.skip("results/official/validation/*.csv not present")
    with open(path) as fh:
        return {r["target"]: float(r["reference"]) for r in csv.DictReader(fh)}


@pytest.mark.parametrize("name", NAMES)
def test_exact_targets_reproduce_the_official_exact_solver_references(name):
    """The five targets of each scenario equal the official exact solver's values recorded by `qjlb validate`."""
    ref = _official_reference(name)
    keys = ["term_expected_principal_loss_usd", "term_joint_attachment_probability",
            "term_portfolio_loss_exceedance_probability", "term_portfolio_stop_loss_usd",
            "term_both_bonds_exhausted_probability"]
    usd = [1e6, 1.0, 1.0, 1e6, 1.0]                        # official money targets are in USD, ours in USD m
    mine = exact_targets(SCENARIOS[name])
    for j, k in enumerate(keys):
        assert mine[j] * usd[j] == pytest.approx(ref[k], rel=1e-12, abs=0)


# ---------------------------------------------------------------- robustness, new estimators and oracle references (second round)
def _dp_exact(sc, p, q, F, j):
    """Independent exact relvar and W by a 100-state term-state DP (the weight is multiplicative over years, so no path enumeration)."""
    from jointloss.model import CAPTAB
    n = len(p)
    k, ratio = p * p / q, p / q                        # per-year kernels: E_p[f^2 w] sums p(s) * (p(s)/q(s)) over the years
    d = np.zeros(n); d[0] = 1.0                        # d[T] = sum over paths ending in T of P(x) w(x)
    best = np.zeros(n); best[0] = 1.0                  # best[T] = max over paths ending in T of w(x)
    for _ in range(3):
        nd, nb = np.zeros(n), np.zeros(n)
        for i in np.nonzero(d)[0]:
            np.add.at(nd, CAPTAB[i], d[i] * k)
            np.maximum.at(nb, CAPTAB[i], best[i] * ratio)      # unbuffered: many annual states cap to the same term state
        d, best = nd, nb
    f = F[j]
    a = float(exact_targets(sc)[j])
    scale = f.max()
    return float((f ** 2 * d).sum() / a ** 2 - 1.0), float(np.max(np.where(f > 0, f / scale * best, 0.0)))


@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("kind", ["brief", "loss2", "tilt", "peril"])
def test_exact_is_stats_matches_an_independent_term_state_dp_for_every_target(world, peril, name, kind):
    """Five scenarios x four proposals (brief, the v2 loss^2 sampler, tilt, peril tilt) x five targets."""
    w = world[name]
    q = {"brief": brief_proposal(w["sc"], w["p"]), "loss2": brief_proposal(w["sc"], w["p"], power=2), "tilt": w["q"],
         "peril": peril[name]["q"]}[kind]
    for j in range(5):
        rv_dp, W_dp = _dp_exact(w["sc"], w["p"], q, w["F"], j)
        st = T.exact_is_stats(w["sc"], q, j, w["p"], w["F"])
        assert st["relvar"] == pytest.approx(rv_dp, rel=1e-9) and st["W"] == pytest.approx(W_dp, rel=1e-9)
        e = encode(w["sc"], j, q, None, w["p"], w["F"])  # ideal (unsnapped) weights
        assert e["W"] == pytest.approx(st["W"], rel=1e-9) and e["gain"] == pytest.approx(st["gain"], rel=1e-9)


def test_classical_rel_rmse_and_negative_theta_handling():
    assert T.classical_rel_rmse(100.0, 10_000) == pytest.approx(0.1, rel=1e-15)
    sc = SCENARIOS["adb-base"]
    p = annual_distribution(sc)
    q, th = T.exp_tilt_proposal(sc, p, theta=-9.0)          # a negative theta must not overflow
    assert th == -9.0 and np.all(np.isfinite(q)) and abs(q.sum() - 1) < 1e-12
    with pytest.raises(ValueError):                         # the closed forms need theta >= 0
        T.tilt_W_closed_form(sc, p, -0.01)
    with pytest.raises(ValueError):
        T.tilt_W_closed_form_peril(sc, p, (0.04, -0.01))


@pytest.mark.parametrize("name", NAMES)
def test_peril_solver_converges_across_horizons_and_fails_only_with_value_errors(world, name):
    w = world[name]
    lq, lr, Lq, Lr = T.peril_losses(w["sc"])
    # the rule is defined while E_p[peril loss] < cap / years; adb-rain-stress has E_p[rain loss] = 0.79 and cap 20, so horizons <= 25
    for years in (*range(2, 26), 2.5, 30.0 if name != "adb-rain-stress" else 25.0):
        q, _ = T.exp_tilt_peril_proposal(w["sc"], w["p"], years=years)
        assert abs(q @ lq - Lq / years) < 1e-8 and abs(q @ lr - Lr / years) < 1e-8
    if name == "adb-rain-stress":
        for years in (26, 30, 40):                        # beyond the existence limit: ValueError by design, not a solver failure
            with pytest.raises(ValueError) as info:
                T.exp_tilt_peril_proposal(w["sc"], w["p"], years=years)
            assert not isinstance(info.value, np.linalg.LinAlgError) and "strictly between" in str(info.value)
    for years in (1.001, 1.01):                           # target next to the boundary: converge or raise ValueError, never LinAlgError
        try:
            q, _ = T.exp_tilt_peril_proposal(w["sc"], w["p"], years=years)
            assert abs(q @ lq - Lq / years) < 1e-6
        except ValueError:
            pass


@pytest.mark.parametrize("name", ["adb-base", "adb-independent"])
def test_oracle_min_variance_product_proposal_is_stationary_and_beats_every_other_product_proposal(world, peril, name):
    w = world[name]
    qm = T.oracle_min_variance_product_proposal(w["sc"], J, w["p"], w["F"])
    assert abs(qm.sum() - 1) < 1e-12 and np.all(qm > 0)
    # stationarity (independent computation): q = per-year-averaged marginal of the weights p f^2 w
    f = w["Fp"][J]
    G = (w["P"] * f ** 2 * np.exp(T.path_log_weights(w["p"], qm))).reshape(100, 100, 100)
    m = (G.sum((1, 2)) + G.sum((0, 2)) + G.sum((0, 1))) / 3.0
    assert np.abs(qm - m / m.sum()).max() < 1e-6            # L-BFGS stops when the objective is flat to 1e-15 (residual ~5e-8)
    rv = lambda q: T.exact_relvar(w["sc"], q, J, w["p"], w["F"])
    r_min = rv(qm)
    others = [peril[name]["q"], w["q"], brief_proposal(w["sc"], w["p"]), T.oracle_ce_product_proposal(w["sc"], J, w["p"], w["F"])]
    assert all(r_min <= rv(q) * (1 + 1e-9) for q in others)
    assert r_min < 0.9 * rv(peril[name]["q"])               # a result: the KL-optimal / peril proposals leave 10-25% of the variance on the table


def test_sobol_is_estimate_is_unbiased_cheap_and_better_than_iid_with_the_peril_tilt(world, peril):
    w = world["adb-base"]
    q, n, reps = peril["adb-base"]["q"], 4096, 300
    st = T.exact_is_stats(w["sc"], q, J, w["p"], w["F"])
    rng = np.random.default_rng(99)
    with warnings.catch_warnings():
        warnings.simplefilter("error")                      # no warning may escape (scipy's non-power-of-two warning is silenced inside)
        est = np.array([T.sobol_is_estimate(n, rng, w["p"], w["F"], q, rows=[J])[0] for _ in range(reps)])
        odd = T.sobol_is_estimate(5000, rng, w["p"], w["F"], q)
    assert odd.shape == (5,) and np.all(np.isfinite(odd))
    se = est.std(ddof=1) / np.sqrt(reps)
    assert abs(est.mean() - st["a"]) < 4 * se                # unbiased
    rmse = np.sqrt(np.mean((est / st["a"] - 1) ** 2))
    assert rmse < 0.85 * T.classical_rel_rmse(st["relvar"], n)  # lower error than iid sampling with the same proposal and n


@pytest.mark.parametrize("n", [1, 7, 1000, 58_439])
def test_sobol_is_estimate_uses_exactly_n_points_in_one_call(world, peril, monkeypatch, n):
    """The equal-budget accounting rests on 'one query = one path = one Sobol point': spy on scipy's generator."""
    from scipy.stats import qmc
    w = world["adb-base"]
    calls = []
    real = qmc.Sobol.random

    def spy(self, n=1, **kw):
        out = real(self, n, **kw)
        calls.append((n, out.shape))
        return out

    walked = []
    real_walk = T._walk
    monkeypatch.setattr(qmc.Sobol, "random", spy)
    monkeypatch.setattr(T, "_walk", lambda st: (walked.append(st.shape), real_walk(st))[1])      # the sampled paths that enter the estimate
    est = T.sobol_is_estimate(n, np.random.default_rng(3), w["p"], w["F"], peril["adb-base"]["q"], rows=[J])
    assert calls == [(n, (n, 3))] and walked == [(n, 3)] and est.shape == (1,)


def test_sobol_state_order_option_is_a_permutation_that_keeps_the_estimator_unbiased(world, peril):
    w = world["adb-base"]
    q, n = peril["adb-base"]["q"], 2048
    same = T.sobol_is_estimate(n, np.random.default_rng(5), w["p"], w["F"], q, rows=[J])
    ident = T.sobol_is_estimate(n, np.random.default_rng(5), w["p"], w["F"], q, rows=[J], order=np.arange(len(q)))
    assert same[0] == ident[0]                                # the default is the identity order
    with pytest.raises(ValueError):
        T.sobol_is_estimate(n, np.random.default_rng(5), w["p"], w["F"], q, rows=[J], order=np.zeros(len(q), dtype=int))
    order = np.argsort(w["loss"], kind="stable")              # states sorted by annual loss
    rng = np.random.default_rng(11)
    est = np.array([T.sobol_is_estimate(n, rng, w["p"], w["F"], q, rows=[J], order=order)[0] for _ in range(200)])
    a = T.exact_is_stats(w["sc"], q, J, w["p"], w["F"])["a"]
    assert abs(est.mean() - a) < 4 * est.std(ddof=1) / np.sqrt(len(est))


def test_min_variance_oracle_refuses_an_unconverged_optimiser(world, monkeypatch):
    import scipy.optimize as so

    class Fake:
        success, message, x, jac = False, "forced failure", np.zeros(100), np.zeros(100)

    monkeypatch.setattr(so, "minimize", lambda *a, **k: Fake())
    w = world["adb-base"]
    with pytest.raises(RuntimeError, match="did not converge"):
        T.oracle_min_variance_product_proposal(w["sc"], J, w["p"], w["F"])


def test_moment_solver_reports_a_singular_covariance_as_value_error():
    X = np.ones((3, 2))                                      # constant features: the covariance is exactly zero, np.linalg.solve raises LinAlgError
    with pytest.raises(ValueError) as info:                  # numpy's LinAlgError is itself a ValueError subclass: check the type
        T._solve_moment_tilt(np.array([0.5, 0.3, 0.2]), X, np.array([2.0, 2.0]))
    assert not isinstance(info.value, np.linalg.LinAlgError) and "singular covariance" in str(info.value)


# ---------------------------------------------------------------- the benchmark script's own helpers (analysis/benchmark_tilt.py)
def _benchmark_module():
    import importlib.util
    spec = importlib.util.spec_from_file_location("benchmark_tilt_under_test", REPO / "analysis" / "benchmark_tilt.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_benchmark_error_metrics_on_a_known_error_vector():
    B = _benchmark_module()
    truth = 2.0
    rel = np.array([0.0, 0.09, -0.09, 0.6, -0.02, 0.0, 0.02, 0.0, 0.0, 1.0])       # relative errors of ten replications
    m = B.error_metrics(truth * (1 + rel), truth, np.random.default_rng(0), n_boot=200)
    assert m["replications"] == 10
    assert m["rel_rmse"] == pytest.approx(np.sqrt(np.mean(rel ** 2)), rel=1e-12)
    assert m["rel_bias"] == pytest.approx(rel.mean(), abs=1e-12)
    assert m["median_abs_rel_err"] == pytest.approx(np.median(np.abs(rel)), abs=1e-12)
    assert m["worst_abs_rel_err"] == pytest.approx(1.0) and m["n_err_gt_50pct"] == 2 and m["n_err_gt_10pct"] == 2
    lo, hi = m["rel_rmse_ci95_bootstrap"]
    assert lo <= m["rel_rmse"] <= hi
    assert B.clopper_pearson(0, 100)[0] == 0.0 and 0.0 < B.clopper_pearson(0, 100)[1] < 0.05


def test_benchmark_calibrate_rel_hits_the_budget_for_a_noise_free_call_model():
    B = _benchmark_module()
    M = 40_000.0
    cal = B.calibrate_rel(lambda rel, runs, rng: 200.0 / rel, M, np.random.default_rng(0), n_grid=41, runs_coarse=1, runs_fine=1, n_bisect=12)
    assert cal["rel"] == pytest.approx(200.0 / M, rel=1e-3) and abs(cal["tuning_ratio_to_M"] - 1) < 1e-3
    assert cal["budget_not_reached_at_grid_floor"] is False and cal["grid_floor_rel"] == 0.002
    low = B.calibrate_rel(lambda rel, runs, rng: 200.0 / rel, 1e6, np.random.default_rng(0), n_grid=41, runs_coarse=1, runs_fine=1,
                          n_bisect=12, floor=3e-4)                            # needs rel = 2e-4 < floor: reported, not hidden
    assert low["budget_not_reached_at_grid_floor"] is True and low["rel"] >= 3e-4 * 0.99
    assert B.PROPOSALS[:3] == ("brief", "tilt", "peril") and B.PROPOSALS[3] == "loss2"   # appended last: earlier seeds unchanged


def test_estimators_return_exactly_one_for_a_unit_payoff_when_the_proposal_is_the_target_law(world):
    """q = p makes every weight 1 and the payoff 1, so any miscount of paths (n+1 in the denominator, a dropped point) shows at 1e-12."""
    w = world["adb-base"]
    ones = np.ones_like(w["F"])
    for fn in (T.is_estimate, T.sobol_is_estimate):
        est = fn(1000, np.random.default_rng(1), w["p"], ones, w["p"], rows=[0, J])
        assert np.allclose(est, 1.0, atol=1e-12, rtol=0)


def test_benchmark_derived_block_and_markdown_are_reproduced_from_the_stored_cells():
    """The committed json holds raw cells plus a 'derived' block; the md is a pure function of the json (analysis/benchmark_tilt.py --render-only)."""
    import json
    path = REPO / "results" / "classical_extension" / "tilt_benchmark.json"
    if not path.exists():
        pytest.skip("results/classical_extension/tilt_benchmark.json is not present")
    B = _benchmark_module()
    res = json.load(open(path, encoding="utf-8"))
    assert json.loads(json.dumps(B.derive(res))) == res["derived"]
    assert path.with_suffix(".md").read_text(encoding="utf-8") == B.render_markdown(res)
