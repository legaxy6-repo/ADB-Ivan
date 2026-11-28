"""Exponential-tilt importance sampling for the rare joint tail (classical extension, Stage 1).

Purpose. The v2 benchmark compares importance-weighted IQAE with the brief's classical importance
sampler, whose proposal is q = 0.5 p + 0.5 (p * loss, normalised). That proposal is not tuned to the
event "both bonds exhausted". This module adds sampling-free proposals that are, so that the comparison
can be made against a stronger, still *practical* classical baseline, and so that the same proposals can
be loaded by the importance-weighted oracle (jointloss/weighted.py).

Notation. s is an annual state, p(s) its probability, loss(s) = model.annual_loss(sc)[s] the *uncapped*
single-year principal loss, x = (s_1, ..., s_Y) a Y-year path with i.i.d. years, S(x) = sum_y loss(s_y)
the uncapped path loss, and L_max = max term loss (160 USD m in every ADB scenario: 2 x (earthquake
sub-limit + precipitation sub-limit)).

The proposal. q_theta(s) = p(s) * exp(theta * loss(s)) / Z_q, a product measure over the years.

    Large-deviation rationale. Capping only lowers the term loss, so the event A = {both bonds
    exhausted} = {term loss = L_max} is contained in {S >= L_max}: the Y years together must add up to at
    least L_max. For i.i.d. years the exponentially tilted law is the classical (Esscher / Cramer) change
    of measure for the exceedance of a sum. For events {S_Y >= Y c} with the per-year level c fixed above
    E_p[loss] it is logarithmically efficient as Y -> infinity when theta solves the saddle-point equation
        Lambda'(theta) = c,    Lambda(theta) = ln E_p[exp(theta * loss)]
    (Sadowsky and Bucklew 1990; Bucklew 2004; Siegmund 1976 is the first-passage analogue). Here the
    threshold L_max is fixed and Y = 3, so the rule c = L_max / Y, i.e. E_{q_theta}[loss] = L_max / Y, is a
    heuristic (under q_theta a typical year already carries 1/Y of the loss needed); exact variances are
    therefore always computed by enumeration below. E_q[loss] is increasing in theta (its derivative is
    Var_q[loss]), so theta is found by bisection; no sampling, no pilot run and no knowledge of the answer
    are involved. In this model the rule's theta is also the exact minimiser of the closed-form W(theta)
    below (d ln W / d theta = Y Lambda'(theta) - L_max) and lies within 0.6% of the variance-minimising
    theta of the family (oracle diagnostic in analysis/benchmark_tilt.py).

Likelihood ratio and unbiasedness. For a path x ~ q^(x)Y, w(x) = prod_y p(s_y) / q(s_y). Then for any
payoff f, E_q[f(x) w(x)] = sum_x q(x) f(x) p(x)/q(x) = E_p[f] whenever q > 0 wherever p f > 0, so the IS
estimator mean_i f(x_i) w(x_i) is unbiased, and its exact variance is
    Var = (E_p[f^2 w] - E_p[f]^2) / n.

Why W has a closed form. For the tilt, w(x) = Z^Y exp(-theta * S(x)) with Z = E_p[exp(theta * loss)]: the
weight depends on the path only through S(x), and is non-increasing in S for theta >= 0. On A we have
S(x) >= L_max, with equality attained (one year in the fully exhausted state, the others loss-free), so
the largest weight on the event is
    W = Z^Y exp(-theta * L_max)          (theta >= 0; no enumeration of the paths)
and, since f^2 = f <= 1 and w <= W on A,   relvar <= W / a - 1   (a = P(A)). With ideal (unsnapped) weights
the same W normalises the importance-weighted amplitude encoding, whose gain over plain QAE is sqrt(1/W)
(to leading order in the encoded amplitude); with the repo's delta-grid snapping the normaliser is the
snapped W computed by weighted.encode().

Peril-split tilt (extension beyond the single-theta tilt above). The event needs the earthquake loss to reach
its cap AND the precipitation loss to reach its cap, but the two perils sit on very different scales: a
rain trigger is rare per USD m of loss, an earthquake step is not. One theta on the total loss therefore
under-tilts the rain triggers (the exact best theta per USD m is about 0.22 for rain against 0.046 for
earthquake in adb-base). exp_tilt_peril_proposal applies the same saddle-point rule to each peril, giving
q ~ p exp(theta_quake * quake_loss + theta_rain * rain_loss) with E_q[peril loss] = (peril cap)/Y. It has no
tuning parameter, uses no sampling, still has a closed-form W (Z^Y exp(-theta_quake L_quake - theta_rain
L_rain)), and in the five ADB scenarios its exact variance is within about 5% of the cross-entropy-optimal
product proposal and 20-36% above the (oracle-assisted) variance-minimising product proposal.

Scrambled-Sobol importance sampling (extension). sobol_is_estimate keeps the proposal and the weights but
draws the Y uniforms per path from one scrambled Sobol sequence (scipy.stats.qmc.Sobol: linear matrix scramble
plus digital shift, not Owen's nested scrambling) instead of i.i.d. uniforms. It is unbiased up to the 2^-30
lattice of the scrambled points (largest relative bias 7.5e-9 for the peril tilt and 2.6e-5 for the brief's proposal on
the both-exhausted target in the five ADB scenarios; analysis/tilt_exact_extras.py,
results/classical_extension/tilt_exact_extras.json), uses the same number of paths, and under the peril tilt (where the
event is no longer rare
under q) lowers the error by 2-3x at the v2 budgets. The inverse CDF follows the repo's state order unless `order`
is given.

Labels used throughout this module.
    PRACTICAL      uses only the model definition (and, for estimators, sampled paths).
    VERIFICATION   enumerates all 10^6 paths of the two-country, 3-year model to give exact variances,
                   W, etc.; it needs the exact answer and is not an estimator.
    ORACLE         uses the exact answer or the exact conditional law of the event. Its numbers are
                   reference points for what a product proposal can reach, never results of a practical
                   method and never bounds on what other classical estimators can do.

Everything here is additive: no existing file is modified.
"""
import warnings

import numpy as np

from .baselines import _invert, _walk
from .model import STATES, annual_distribution, annual_loss, target_functions, term_losses
from .qae import path_payoffs, term_path_distribution

YEARS = 3

__all__ = [
    "max_term_loss", "tilted_proposal", "mean_loss", "exp_tilt_proposal", "path_weights", "is_estimate",
    "sobol_is_estimate", "tilt_importance", "path_log_weights", "exact_is_stats", "exact_relvar",
    "max_path_weight", "tilt_W_closed_form", "classical_rel_rmse", "oracle_ce_product_proposal",
    "oracle_min_variance_product_proposal", "peril_losses", "exp_tilt_peril_proposal", "tilt_W_closed_form_peril",
]


# ------------------------------------------------------------------ PRACTICAL: the proposal
def max_term_loss(sc):
    """Maximum term loss L_max (USD m): the loss when both bonds are fully exhausted."""
    return float(term_losses(sc)[2].max())


def tilted_proposal(p, loss, theta):
    """q(s) = p(s) exp(theta loss(s)) / Z_q, evaluated stably (the exponent is shifted to be <= 0 for either sign of theta)."""
    shift = loss.max() if theta >= 0 else loss.min()
    q = np.asarray(p, dtype=float) * np.exp(theta * (loss - shift))
    return q / q.sum()


def mean_loss(p, loss, theta):
    """E_{q_theta}[annual loss]."""
    return float(tilted_proposal(p, loss, theta) @ loss)


def exp_tilt_proposal(sc, p, theta=None, years=YEARS):
    """PRACTICAL. Exponentially tilted annual proposal q ~ p exp(theta * loss) -> (q, theta).

    With theta=None, theta is set by the large-deviation rule (see the module docstring):
    E_q[annual loss] = L_max / years, where L_max is the maximum term loss, solved by bisection (about 0.3 ms).
    Raises ValueError if the target is not strictly between E_p[loss] and max(loss) (then the event is
    not a tail event of the annual loss and the rule does not apply). With theta given, q is simply the
    tilt at that theta (used for sensitivity scans).
    """
    p = np.asarray(p, dtype=float)
    loss = annual_loss(sc)
    if theta is None:
        target = max_term_loss(sc) / years
        if not (mean_loss(p, loss, 0.0) < target < loss.max()):
            raise ValueError(f"E_p[loss]={mean_loss(p, loss, 0.0):.4g} < L_max/years={target:.4g} < "
                             f"max loss={loss.max():.4g} is required for the large-deviation rule")
        lo, hi = 0.0, 1.0
        while mean_loss(p, loss, hi) < target:           # bracket (E_q[loss] -> max(loss) as theta -> inf)
            lo, hi = hi, 2.0 * hi
            if hi > 1e6:
                raise ValueError("could not bracket theta")
        for _ in range(200):                              # bisection to machine precision
            mid = 0.5 * (lo + hi)
            if mid <= lo or mid >= hi:
                break
            lo, hi = (mid, hi) if mean_loss(p, loss, mid) < target else (lo, mid)
        theta = 0.5 * (lo + hi)
    return tilted_proposal(p, loss, theta), float(theta)


# ------------------------------------------------------------------ PRACTICAL: peril-split tilt (extension)
def peril_losses(sc):
    """Annual loss split by peril: (earthquake loss, precipitation loss, L_quake_max, L_rain_max).

    The two (100,) vectors add up to annual_loss(sc); the maxima are the term-loss caps of each peril, 2 x its
    per-country sub-limit (both countries exhausted).
    """
    a, b, r1, r2 = STATES.T
    return (sc.eq_limit * (a + b) / 4.0, sc.rain_limit * (r1 + r2) * 1.0, 2.0 * sc.eq_limit, 2.0 * sc.rain_limit)


def _solve_moment_tilt(p, X, m, tol=1e-10, max_iter=200):
    """theta with E_q[X] = m for q ~ p exp(X theta): damped Newton on the convex dual g(theta) = ln E_p[exp(X theta)] - m.theta.

    grad g = E_q[X] - m and the Hessian is Cov_q(X) (positive definite), so the solution is unique when m lies in
    the interior of the convex hull of the support of X. The Armijo test carries a round-off slack (the predicted
    decrease falls below the rounding noise of g once the gradient is below about 1e-7, which would otherwise stall
    the line search). Raises ValueError if the iteration does not converge or the covariance is singular.
    """
    logp = np.log(p)

    def dual(th):
        z = logp + X @ th
        zm = z.max()
        return zm + np.log(np.exp(z - zm).sum()) - th @ m

    th = np.zeros(X.shape[1])
    for _ in range(max_iter):
        z = X @ th
        q = p * np.exp(z - z.max())
        q /= q.sum()
        mean = q @ X
        grad = mean - m
        if np.max(np.abs(grad)) < tol:
            return th
        cov = (X * q[:, None]).T @ X - np.outer(mean, mean)
        try:
            step = np.linalg.solve(cov, -grad)
        except np.linalg.LinAlgError as exc:
            raise ValueError("moment-matching tilt: singular covariance (target too close to the boundary)") from exc
        t, g0 = 1.0, dual(th)
        slack = 1e-13 * max(1.0, abs(g0))
        while t > 1e-12 and dual(th + t * step) > g0 + 1e-4 * t * (grad @ step) + slack:
            t *= 0.5                                       # backtrack (Armijo)
        th = th + t * step
    raise ValueError("moment-matching tilt did not converge")


def exp_tilt_peril_proposal(sc, p, years=YEARS):
    """PRACTICAL (extension beyond the single-theta tilt). Peril-split exponential tilt -> (q, (theta_quake, theta_rain)).

    q(s) ~ p(s) exp(theta_quake * quake_loss(s) + theta_rain * rain_loss(s)), the two thetas solving the
    vector large-deviation (saddle-point) rule, one equation per peril:
        E_q[annual quake loss] = L_quake_max / years,      E_q[annual rain loss] = L_rain_max / years.
    The event {both bonds exhausted} needs the three-year quake loss to reach L_quake_max AND the three-year
    rain loss to reach L_rain_max, so the multivariate exponential change of measure tilts each peril to its own
    cap. A single theta on the total loss cannot do that: the rain triggers are rare per USD m of loss and need
    a much larger theta per USD m than the earthquake steps. No sampling, no pilot, no tuning and no knowledge of
    the answer. (The peril split was suggested by an oracle diagnostic; the rule itself has no free parameter.)

    Existence check: the caps/years must lie strictly between E_p[peril loss] and the maximum peril loss. The
    componentwise box test is the hull test here because the earthquake and rain parts are independent under p
    (annual_distribution is a product of their laws), so the support of (quake loss, rain loss) is a rectangle.
    """
    p = np.asarray(p, dtype=float)
    lq, lr, Lq, Lr = peril_losses(sc)
    X = np.stack([lq, lr], axis=1)
    m = np.array([Lq, Lr]) / years
    ex = (p / p.sum()) @ X
    if not (np.all(ex < m) and np.all(m < X.max(axis=0))):
        raise ValueError("peril caps / years must lie strictly between E_p[loss] and the maximum loss of each peril")
    theta = _solve_moment_tilt(p / p.sum(), X, m)
    z = X @ theta
    q = p * np.exp(z - z.max())
    return q / q.sum(), (float(theta[0]), float(theta[1]))


def tilt_W_closed_form_peril(sc, p, thetas, years=YEARS):
    """PRACTICAL. W = Z^years exp(-theta_quake L_quake_max - theta_rain L_rain_max) for the peril-split tilt.

    The path weight is w(x) = Z^years exp(-theta_quake S_quake(x) - theta_rain S_rain(x)); on the event both
    S_quake >= L_quake_max and S_rain >= L_rain_max, with equality attained together by (state 99, 0, 0), so
    for thetas >= 0 (required; ValueError otherwise) the largest weight on the event is the displayed closed
    form. Valid for the unsnapped tilt.
    """
    if min(thetas) < 0:
        raise ValueError("the closed form needs thetas >= 0 (the weight must be non-increasing in the path loss)")
    p = np.asarray(p, dtype=float)
    lq, lr, Lq, Lr = peril_losses(sc)
    z = thetas[0] * lq + thetas[1] * lr
    ln_z = z.max() + np.log(p @ np.exp(z - z.max()))
    return float(np.exp(years * ln_z - thetas[0] * Lq - thetas[1] * Lr))


# ------------------------------------------------------------------ PRACTICAL: the estimators
def path_weights(p, q, states):
    """Likelihood ratio w(x) = prod_y p(s_y)/q(s_y) for annual-state paths `states` of shape (n, years)."""
    return np.prod((np.asarray(p, dtype=float) / q)[states], axis=1)


def is_estimate(n, rng, p, F, q, rows=None, years=YEARS):
    """PRACTICAL. Importance-sampling estimate from n i.i.d. paths drawn from q^(x)years.

    Returns mean_i F[j, walk(x_i)] * w(x_i) for the rows j of F (all rows if `rows` is None). One query
    is one sampled path. With q = the brief's proposal this is exactly jointloss.baselines.importance.
    """
    st = _invert(rng.random((n, years)), np.cumsum(q))
    w = path_weights(p, q, st)
    Fr = F if rows is None else F[list(rows)]
    return (Fr[:, _walk(st)] * w).mean(axis=1)


def sobol_is_estimate(n, rng, p, F, q, rows=None, years=YEARS, order=None):
    """PRACTICAL. Importance sampling with a scrambled Sobol sequence of exactly n points (quasi-Monte Carlo).

    Same proposal, weights and cost accounting as is_estimate (one query = one path), but the `years` uniforms of
    path i are the i-th point of ONE scrambled Sobol sequence (scipy.stats.qmc.Sobol: linear matrix scramble plus
    digital shift), mapped through the proposal's inverse CDF. Every scrambled point is marginally uniform on a
    2^-30 lattice, so the estimator is unbiased up to a relative lattice bias (largest value 2.6e-5 for the brief's
    proposal and 7.5e-9 for the peril tilt, both-exhausted target, five ADB scenarios; analysis/tilt_exact_extras.py,
    results/classical_extension/tilt_exact_extras.json);
    independent calls (the scramble is drawn from `rng`) give independent replications. scipy warns that n is not a
    power of two (balance properties of the net), which only affects the variance and is silenced here.

    `order` (optional permutation of the annual states) sets the order in which the inverse CDF visits the states;
    the default is the repo's lexicographic state order. Any permutation leaves the estimator unbiased (up to a
    lattice bias of the same size: over the four state orders its largest value on the both-exhausted target is 2.6e-5
    for the brief's proposal and 8.6e-9 for the peril tilt; analysis/tilt_exact_extras.py,
    results/classical_extension/tilt_exact_extras.json) and changes only its variance.
    The scramble is passed as seed=rng, the keyword accepted by every supported scipy (>= 1.13); scipy >= 1.15 prefers
    rng= and warns about seed= (silenced here), so switch to rng= when the minimum scipy version is raised.
    """
    from scipy.stats import qmc
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        u = qmc.Sobol(d=years, scramble=True, seed=rng).random(n)
    if order is None:
        st = _invert(u, np.cumsum(q))
    else:
        o = np.asarray(order, dtype=int)
        if sorted(o.tolist()) != list(range(len(q))):
            raise ValueError("order must be a permutation of the annual states")
        st = o[_invert(u, np.cumsum(np.asarray(q)[o]))]
    w = path_weights(p, q, st)
    Fr = F if rows is None else F[list(rows)]
    return (Fr[:, _walk(st)] * w).mean(axis=1)


def tilt_importance(sc, n, rng, p=None, F=None, q=None):
    """PRACTICAL. Exponential-tilt IS with the same call signature as jointloss.baselines.METHODS entries.

    q may be passed to avoid re-running the (about 0.3 ms) bisection for every estimate.
    """
    p = annual_distribution(sc) if p is None else p
    F = target_functions(sc) if F is None else F
    if q is None:
        q, _ = exp_tilt_proposal(sc, p)
    return is_estimate(n, rng, p, F, q)


def classical_rel_rmse(relvar, n):
    """Exact relative RMSE of an unbiased i.i.d. estimator with one-sample relative variance `relvar`."""
    return float(np.sqrt(relvar / n))


# ------------------------------------------------------------------ VERIFICATION: exact enumeration
def path_log_weights(p, q):
    """ln w(x) for all len(p)^3 paths, flattened like qae.term_path_distribution (year 1 slowest)."""
    ell = np.log(p) - np.log(q)
    return (ell[:, None, None] + ell[None, :, None] + ell[None, None, :]).reshape(-1)


def exact_is_stats(sc, q, j, p=None, F=None):
    """VERIFICATION. Exact properties of the IS estimator of target j under annual proposal q.

    Enumerates all 10^6 three-year paths. Returns a dict with
      a          exact target value E_p[f]
      relvar     exact one-sample relative variance E_p[f^2 w]/a^2 - 1 (relative RMSE at n paths = sqrt(relvar/n))
      W          max over paths of f_scaled * w, f_scaled = f / max f (same definition as weighted.encode;
                 for an indicator target this is the largest weight on the event)
      gain       sqrt(1/W): amplitude gain of the importance-weighted encoding over plain QAE
      relvar_bound   scale*W/a - 1, an upper bound on relvar (f w <= scale*W)
      scale      max f
    """
    p = annual_distribution(sc) if p is None else np.asarray(p, dtype=float)
    F = target_functions(sc) if F is None else F
    f = path_payoffs(F)[j]
    P = term_path_distribution(p)
    ev = f > 0
    a = float(P[ev] @ f[ev])
    w = np.exp(path_log_weights(p, q)[ev])
    scale = float(f.max())
    m2 = float(np.sum(P[ev] * f[ev] ** 2 * w))                       # E_q[(f w)^2] = E_p[f^2 w]
    W = float(np.max(f[ev] / scale * w))
    return {"a": a, "relvar": m2 / a ** 2 - 1.0, "W": W, "gain": float(np.sqrt(1.0 / W)),
            "relvar_bound": scale * W / a - 1.0, "scale": scale}


def exact_relvar(sc, q, j, p=None, F=None):
    """VERIFICATION. Exact one-sample relative variance of IS on target j with proposal q."""
    return exact_is_stats(sc, q, j, p, F)["relvar"]


def max_path_weight(sc, q, j, p=None, F=None):
    """VERIFICATION. W = max over paths of f_scaled * w (largest weight on the event for an indicator)."""
    return exact_is_stats(sc, q, j, p, F)["W"]


def tilt_W_closed_form(sc, p, theta, years=YEARS):
    """PRACTICAL. Closed form of W for the exponential tilt on the event "both bonds exhausted".

    W = Z^years exp(-theta L_max), Z = E_p[exp(theta loss)]. Valid for the (unsnapped) tilt with theta >= 0
    (required; ValueError otherwise) and for events whose paths all satisfy S >= L_max with equality
    attained, as here. No path enumeration.
    """
    if theta < 0:
        raise ValueError("the closed form needs theta >= 0 (the weight must be non-increasing in the path loss)")
    p = np.asarray(p, dtype=float)
    loss = annual_loss(sc)
    ln_z = theta * loss.max() + np.log(p @ np.exp(theta * (loss - loss.max())))
    return float(np.exp(years * ln_z - theta * max_term_loss(sc)))


# ------------------------------------------------------------------ ORACLE
def oracle_ce_product_proposal(sc, j, p=None, F=None):
    """ORACLE-ASSISTED (uses the exact conditional law; a reference point, not a bound and not a practical method).

    Cross-entropy-optimal i.i.d.-years proposal for target j: the minimiser of KL(p_f || q^(x)Y) over
    annual laws q, where p_f(x) ~ p(x) f(x) is the (f-weighted) conditional law of the path. It is the
    average over the Y years of the per-year marginal of p_f; for an indicator f, the per-year marginal
    of p conditioned on the event. It minimises a cross-entropy, NOT the variance: the variance-minimising
    product proposal (oracle_min_variance_product_proposal) has lower variance.
    """
    p = annual_distribution(sc) if p is None else np.asarray(p, dtype=float)
    F = target_functions(sc) if F is None else F
    n = len(p)
    cube = (term_path_distribution(p) * path_payoffs(F)[j]).reshape(n, n, n)
    marg = (cube.sum((1, 2)) + cube.sum((0, 2)) + cube.sum((0, 1))) / 3.0
    return marg / marg.sum()


def oracle_min_variance_product_proposal(sc, j, p=None, F=None):
    """ORACLE-ASSISTED. The i.i.d.-years annual proposal q that minimises the exact relative variance of IS on target j.

    Minimises ln E_p[f^2 w] = ln sum_x p(x) f(x)^2 prod_y p(s_y)/q(s_y) over q (softmax-parametrised, L-BFGS, analytic
    gradient). In u = ln q the objective is a log-sum-exp of affine functions (convex) and the constraint
    sum_s exp(u_s) = 1 is active, so a stationary point is the global minimum; stationarity reads
    q = (average over years of the per-year marginal of the weights p f^2 w), the variance-minimising analogue of the
    cross-entropy update. Uses the exact event law, so it is a reference point for product proposals, never a
    practical method; it is not a bound for non-product or conditioning-based estimators.
    """
    from scipy.optimize import minimize
    p = annual_distribution(sc) if p is None else np.asarray(p, dtype=float)
    F = target_functions(sc) if F is None else F
    n = len(p)
    f = path_payoffs(F)[j]
    ev = np.nonzero(f > 0)[0]
    i1, i2, i3 = np.unravel_index(ev, (n, n, n))
    lp = np.log(p)
    c = 2.0 * (lp[i1] + lp[i2] + lp[i3]) + 2.0 * np.log(f[ev])        # ln of p(x) f^2 prod_y p(s_y)

    def fun(z):
        u = z - (z.max() + np.log(np.exp(z - z.max()).sum()))          # log-softmax
        t = c - u[i1] - u[i2] - u[i3]
        tm = t.max()
        g = np.exp(t - tm)
        s = g.sum()
        m = (np.bincount(i1, g, n) + np.bincount(i2, g, n) + np.bincount(i3, g, n)) / (3.0 * s)
        return tm + np.log(s), 3.0 * (np.exp(u) - m)                   # d/dz ln G = 3 (q - m)

    z0 = np.log(oracle_ce_product_proposal(sc, j, p, F))
    res = minimize(fun, z0, jac=True, method="L-BFGS-B", options={"maxiter": 5000, "maxfun": 10000, "ftol": 1e-15, "gtol": 1e-11})
    gmax = float(np.abs(res.jac).max())
    if not res.success or gmax > 1e-5:                                   # the five ADB scenarios end at |grad| <= 2e-7
        raise RuntimeError(f"variance-minimising proposal did not converge (success={res.success}, max|grad|={gmax:.1e}): {res.message}")
    q = np.exp(res.x - res.x.max())
    return q / q.sum()
