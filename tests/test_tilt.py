"""Checks for the exponential-tilt importance sampler (jointloss/tilt.py).

Run from the repo root:   python -m pytest tests/test_tilt.py -q        (about 30 s)

These tests need only the in-repo exact model. They do NOT need the official package, so they run (and
must pass) whether or not QJLB_ROOT is set; tests/test_official.py is the file that skips when it is
unset. The one cross-check against the official solver uses the official exact reference values that
`qjlb validate` already recorded in results/official/validation/*.csv, and skips cleanly if those files
are absent. All "exact" checks enumerate the 10^6 three-year paths; none relies on sampling except the
one explicit statistical test (fixed seed, tolerance in exact standard errors).
"""
import csv
import sys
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
def test_tilt_beats_the_brief_proposal_and_is_above_the_oracle_ceiling(world, name):
    """Regression of a RESULT (not a theorem): ordering of exact variances in all five scenarios."""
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
def test_peril_tilt_improves_on_the_single_theta_tilt_and_sits_near_the_oracle_ceiling(world, peril, name):
    """Regression of a RESULT: exact variances in all five scenarios (the ceiling is oracle-assisted)."""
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
    return {r["target"]: float(r["reference"]) for r in csv.DictReader(open(path))}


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
