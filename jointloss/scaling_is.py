"""Classical comparators for the n-country scaling study (Stage 2: classical benchmarking).

Model: the single-regional-factor n-country model of `jointloss/scaling.py` (adb-base by default).
Targets (3-year term):
  all_exhausted           P(every bond exhausted)
  at_least_2_exhausted    P(at least two bonds exhausted)
  loss_exceed_T           P(portfolio principal loss > T = 40 n USD m)

Estimators. One classical query = one sampled 3-year portfolio term outcome, except where METHODS
gives another unit (CMC; GL and GLP on the targets where their conditional step is degenerate).
  MC   (a) plain Monte Carlo; budget (1 - a) / (0.01 a), analytic       practical, black-box (simulator only)
  BB   (b) mechanism-mixture IS on the primitive variables              practical, black-box (primitive level)
  GL   (c) two-step latent-factor IS (Glasserman & Li 2005)             practical, structure-aware
  GLP  (c') as GL, with a parametric (Poisson x Bernoulli) latent tilt  practical, structure-aware
  CMC  (d) conditional Monte Carlo over the latent (Rao-Blackwellised)  structure-aware; design = the DP
  DP   (e) the exact conditional DP `jointloss.scaling.targets`        exact, structure-aware
Every IS weight is computed as a log-weight. No classical estimator or design uses the exact answer
or any pilot sample. Exact values enter the error metrics and the verification helpers
(`*_exact_moments`). Two designs evaluate exact conditional probabilities by construction, which
METHODS discloses: CMC's design (`conditional_targets`, all 10 latent states, i.e. the DP), and GL's
design for all_exhausted (and at_least_2_exhausted at n = 2), whose latent normaliser equals the answer.

What each method knows (three levels; see docs/SCALING_IS.md for derivations):
  MC  only the simulator.
  BB  the primitive level: which primitive variables exist and which are shared (K, S), their laws,
      the cap rule, the event definition and the simulator's running state. Its design scores
      mechanisms with crude per-country probabilities combined as if independent given (K, S): shared
      steps only for the count targets, at most one own event for the loss target. It simulates every
      primitive draw and never evaluates the conditional term laws P(a_i | K) of scaling.setup or any
      portfolio probability. "Black-box" here means "on the primitive variables", not "structure-agnostic".
  GL, GLP, CMC, DP  the latent-factor structure: given (K, S) the countries are independent with known
      conditional laws of (a_i, r_i). This is the information the quantum term oracle loads
      (`scaling.build_term_oracle`).
"""
import math
import time
from math import comb

import numpy as np
from scipy.optimize import brentq
from scipy.stats import norm

from .iqae import iqae
from .model import SCENARIOS
from .scaling import CAP, _unit, capped_sum_of_draws, country, mc_samples, setup, targets

BASE = SCENARIOS["adb-base"]
TARGETS = ("all_exhausted", "at_least_2_exhausted", "loss_exceed_T")
LATENT = [(k, s) for k in range(CAP + 1) for s in (0, 1)]        # index 2k + s; k = 4 means K >= 4
NLAT = len(LATENT)
EX = 2 * CAP + 1                                                  # outcome index o = 2a + r of (a=4, r=1)

_DEGENERATE = ("for all_exhausted (and at_least_2_exhausted at n = 2) theta = infinity: every country is drawn "
               "exhausted, so a query is one latent draw plus an exact conditional probability (the CMC unit)")
METHODS = {
    "MC":   {"name": "Plain Monte Carlo", "item": "(a)", "use": "practical", "info": "black-box",
             "level": "simulator only", "unit": "term outcome", "budget": "analytic (1 - a) / (0.01 a)"},
    "BB":   {"name": "Mechanism-mixture IS on the primitive variables", "item": "(b)", "use": "practical",
             "info": "black-box", "level": "primitive level, mechanism-aware: no conditional term laws, no "
             "portfolio probabilities (not structure-agnostic)", "unit": "term outcome",
             "budget": "exact-variance relvar / 0.01 (primary); 200 replications at N = 1,000 and 10,000 validate it where they resolve the variance"},
    "GL":   {"name": "Two-step latent-factor IS (Glasserman-Li)", "item": "(c)", "use": "practical",
             "info": "structure-aware", "level": "latent law + per-country conditional laws (as the oracle)",
             "unit": "term outcome; " + _DEGENERATE,
             "note": "for all_exhausted the categorical latent proposal q* is the zero-variance law and its "
                     "normaliser is the exact answer: the design is the DP and the residual variance comes only "
                     "from the defensive mixture delta. Not a sampling result for that target.",
             "budget": "exact-variance relvar / 0.01 (primary); 200 replications at N = 1,000 and 10,000 validate it where they resolve the variance"},
    "GLP":  {"name": "Two-step IS, parametric latent tilt", "item": "(c')", "use": "practical",
             "info": "structure-aware", "level": "latent law + per-country conditional laws (as the oracle)",
             "unit": "term outcome; " + _DEGENERATE,
             "note": "the Poisson x Bernoulli tilt is fitted to the moments of q*, which the design obtains by "
                     "enumerating the 10 latent states; for all_exhausted that enumeration is the DP.",
             "budget": "exact-variance relvar / 0.01 (primary); 200 replications at N = 1,000 and 10,000 validate it where they resolve the variance"},
    "CMC":  {"name": "Conditional Monte Carlo over the latent (exact-conditional reference)", "item": "(d)",
             "use": "practical", "info": "structure-aware",
             "level": "latent law + exact conditional probabilities for all 10 latent states (the DP)",
             "unit": "latent draw plus a lookup of the exact conditional probability (not a term outcome)",
             "note": "dominated by the DP in this model; shown only to measure latent-sampling variance.",
             "budget": "exact-variance relvar / 0.01 (primary); 200 replications at N = 1,000 and 10,000 validate it where they resolve the variance"},
    "DP":   {"name": "Exact conditional DP", "item": "(e)", "use": "exact", "info": "structure-aware",
             "level": "latent law + per-country conditional laws", "unit": "-", "budget": "wall-clock time"},
    "IQAE": {"name": "Iterative QAE (ideal emulation)", "item": "-",
             "use": "quantum, ideal noiseless emulation; oracle-assisted calibration",
             "info": "structure-aware oracle", "level": "latent law + per-country conditional laws (term oracle)",
             "unit": "application of the oracle A (a shot at Grover power k costs 2k + 1)",
             "note": "shots are drawn from the exact amplitude and the precision targets are r * a, as in "
                     "scaling.qae_calls. The oracle A is built and verified only for all_exhausted "
                     "(scaling.build_term_oracle); IQAE numbers for the other two targets assume an oracle that "
                     "has not been built.",
             "budget": "(ii) calls at 10% RMSE interpolated on an alpha-specific 16-point grid (tables and plot); "
                       "(i) the team's smoothed rule and (iii) tuned-then-confirmed calls reported beside it; "
                       "calibration runs are not counted in the budgets"},
}


# =============================================================================== small helpers
def _pois_tail(m, lam):
    """P(Poisson(lam) >= m), summed term by term (no cancellation)."""
    term = math.exp(-lam + m * math.log(lam) - math.lgamma(m + 1))
    tot, k = 0.0, m
    while term > 1e-300 and (tot == 0.0 or term > 1e-18 * tot):
        tot += term
        k += 1
        term *= lam / k
    return tot


def _pois_cdf_table(lam, eps=1e-18):
    pmf = [math.exp(-lam)]
    while 1.0 - sum(pmf) > eps and len(pmf) < 200:
        pmf.append(pmf[-1] * lam / len(pmf))
    return np.cumsum(pmf)


def _poisson_icdf(u, lams):
    """Inverse-CDF Poisson draws, one rate per column of u."""
    out = np.empty(u.shape, dtype=np.int64)
    for i, lam in enumerate(lams):
        cdf = _pois_cdf_table(lam)
        out[:, i] = np.minimum(np.searchsorted(cdf, u[:, i], side="left"), len(cdf) - 1)
    return out


def _poisson_binomial(p):
    pb = np.array([1.0])
    for e in p:
        pb = np.convolve(pb, [1.0 - e, e])
    return pb


def _log_esp(logrho, m):
    """log e_m(rho) per row: elementary symmetric polynomial of degree m, computed in log space."""
    N, n = logrho.shape
    if m == n:
        return logrho.sum(axis=1)
    E = np.full((N, m + 1), -np.inf)
    E[:, 0] = 0.0
    with np.errstate(invalid="ignore"):
        for i in range(n):
            E[:, 1:] = np.logaddexp(E[:, 1:], E[:, :-1] + logrho[:, i:i + 1])
    return E[:, m]


def required_count(target, n):
    """Countries that must be exhausted: n (all), 2 (at least two), 0 (loss target: none)."""
    return {"all_exhausted": n, "at_least_2_exhausted": 2, "loss_exceed_T": 0}[target]


# =============================================================================== primitive model
def primitives(n, sc=BASE):
    """Primitive parameters of the n-country simulator (same formulas as scaling.setup; no conditional laws).

    Per term: K ~ Poisson(lam0) shared quake events, each giving every country an independent step from
    its law w_i on {1..4}; N_i ~ Poisson(lam_own_i) own events with steps from w_i; S ~ Bernoulli(pS)
    shared rain; R_i ~ Bernoulli(p_own) own rain. a_i = min(sum of steps, 4), r_i = S or R_i.
    """
    cs = [country(i) for i in range(n)]
    c = sc.m * float(np.mean([ci["cond"] * ci["Lambda"] for ci in cs]))
    Y = sc.years
    mu = -math.log(1 - sc.q) * sc.rain_mult
    cr = sc.rain_share * mu
    w = np.array([ci["w"][1:] for ci in cs])
    tail = np.ones((n, CAP + 1))                                   # tail[i, v] = P(X_i >= v)
    for v in range(2, CAP + 1):
        tail[:, v] = w[:, v - 1:].sum(axis=1)
    return {"n": n, "sc": sc, "lam0": Y * c, "lam_own": np.array([Y * (ci["Lambda"] - c) for ci in cs]),
            "w": w, "cdf": np.cumsum(w, axis=1), "tail": tail,
            "pS": 1 - math.exp(-Y * cr), "p_own": 1 - math.exp(-Y * (mu - cr)),
            "eq_step": sc.eq_limit / 4, "rain_amt": sc.rain_limit, "T": 40.0 * n}


def latent_logp(P):
    """log P(latent state), index 2k + s, k = 4 meaning K >= 4 (Poisson tail summed directly)."""
    lam0 = P["lam0"]
    lK = [k * math.log(lam0) - lam0 - math.lgamma(k + 1) for k in range(CAP)] + [math.log(_pois_tail(CAP, lam0))]
    lS = [math.log1p(-P["pS"]), math.log(P["pS"])]
    return np.array([lK[k] + lS[s] for k, s in LATENT])


def indicator(target, a, r, P):
    ex = (a == CAP) & r
    if target == "all_exhausted":
        return ex.all(axis=1)
    if target == "at_least_2_exhausted":
        return ex.sum(axis=1) >= 2
    L = P["eq_step"] * a.sum(axis=1) + P["rain_amt"] * r.sum(axis=1)
    return L > P["T"] + 1e-9


def simulate_countries(P, K, S, force, rng):
    """Simulate every country's primitive draws given the shared variables K (N,) and S (N,).

    Countries with force[j, i] = True are drawn from the 'completion' proposal: a zero-truncated own-event
    count when K = 0; all steps from w_i except the last step that can still change the capped total,
    which is drawn from w_i restricted to sizes >= the remaining need; own rain forced to 1 when S = 0.
    All other countries are nominal. Draws after a country reaches its cap are never tilted (they are not
    simulated: they cannot change the outcome and have likelihood ratio 1). If K >= 4 every country is
    capped by the shared events, so no step is drawn.

    Returns a (N, n) capped steps, r (N, n) rain triggers, and logrho (N, n) = log(q_complete / p) of the
    completion proposal evaluated at each country's sampled draws (-inf if the country is not exhausted).
    """
    N, n = len(K), P["n"]
    lam = P["lam_own"]
    p0 = np.exp(-lam)
    kk = np.minimum(K, CAP)
    big = kk >= CAP
    k0 = (kk == 0)[:, None]
    u = rng.random((N, n))
    u = np.where(force & k0, p0 + (1.0 - u) * (1.0 - p0), u)         # zero-truncated own count if forced, K = 0
    Nown = _poisson_icdf(u, lam)
    Nown = np.where(force & k0, np.maximum(Nown, 1), Nown)          # guard against rounding at u = p0
    logrho = np.where(k0, np.where(Nown >= 1, -np.log1p(-p0), -np.inf), 0.0)
    D = np.where(big[:, None], 0, Nown + kk[:, None])
    s = np.zeros((N, n), dtype=np.int64)
    cols = np.arange(n)[None, :]
    cdf3 = P["cdf"][None, :, :3]
    for t in range(1, int(D.max(initial=0)) + 1):
        act = (t <= D) & (s < CAP)
        if not act.any():
            break
        last = act & (t == D)
        need = np.maximum(CAP - s, 0)
        tl = P["tail"][cols, need]                                    # P(X >= need)
        u = rng.random((N, n))
        fl = last & force
        u = np.where(fl, (1.0 - tl) + (1.0 - u) * tl, u)             # restricted to sizes >= need
        x = 1 + (u[..., None] > cdf3).sum(axis=-1)
        x = np.where(fl, np.maximum(x, need), x)                      # guard against rounding at the boundary
        with np.errstate(divide="ignore"):
            lf = np.where(x >= need, -np.log(tl), -np.inf)
        logrho = logrho + np.where(last, lf, 0.0)
        s = np.where(act, np.minimum(s + x, CAP), s)
    a = np.where(big[:, None], CAP, s)
    s0 = (S == 0)[:, None]
    uR = rng.random((N, n))
    R = np.where(force & s0, True, uR < P["p_own"])
    r = R | ~s0
    logrho = logrho + np.where(s0, np.where(R, -math.log(P["p_own"]), -np.inf), 0.0)
    logrho = np.where((a == CAP) & r, logrho, -np.inf)
    return a, r, logrho


# =============================================================================== (a) plain Monte Carlo
def mc_budget(a, rel=0.1):
    """Plain MC samples for relative standard error `rel` (as in scaling.mc_samples)."""
    return mc_samples(a, rel)


def mc_sample(P, target, N, rng):
    """Plain Monte Carlo with the primitive simulator (used to validate the simulator)."""
    K = rng.poisson(P["lam0"], N)
    S = (rng.random(N) < P["pS"]).astype(np.int64)
    a, r, _ = simulate_countries(P, K, S, np.zeros((N, P["n"]), dtype=bool), rng)
    return indicator(target, a, r, P).astype(float), None


# =============================================================================== (b) black-box IS
def bb_design(n, target, sc=BASE, delta=0.05, beta=0.1):
    """Mechanism-mixture IS on the primitive variables, designed from the primitive parameters only.

    Mechanism l = (k, s): k shared quake events (k = 4: K >= 4) and shared rain s. Crude per-country
    probabilities, from primitives (no conditional law, no portfolio probability):
      quake cap with k = 0:      P(N_i >= 1) w_i(4)   (one own event of the largest size)
      quake cap with k = 1..3:   P(sum of k steps from w_i >= 4)   (shared steps only, own events ignored)
      quake cap with k >= 4:     1
      rain trigger:              1 if s = 1, else p_own
    Mechanism score h(l): product (all exhausted), Poisson-binomial tail >= 2 (at least two), or a normal
    approximation of the loss sum (loss target). For the loss target the crude per-country quake law adds at
    most one own event to the k shared steps, i.e. a one-event truncation of P(a_i | K = k); the count targets
    use shared steps only. Combining per-country scores by product / Poisson-binomial / summed moments assumes
    the countries independent given (K, S), as the simulator specifies. Mixture weights: p(l) h(l) (targets
    whose inner proposal completes the required countries) or p(l) sqrt(h(l)) (loss target, nominal inner
    draws), with a defensive floor delta / 10 per mechanism, or beta p(l) for the loss target. delta = 0.05 and
    beta = 0.1 were fixed before any result was computed.
    """
    P = primitives(n, sc)
    lp = latent_logp(P)
    plat = np.exp(lp)
    shat = np.zeros((n, CAP + 1))
    for i in range(n):
        wi = np.concatenate([[0.0], P["w"][i]])
        shat[i, 0] = -math.expm1(-P["lam_own"][i]) * P["w"][i, CAP - 1]
        for k in range(1, CAP):
            shat[i, k] = capped_sum_of_draws(k, wi)[CAP]
        shat[i, CAP] = 1.0
    rhat = (P["p_own"], 1.0)
    h = np.zeros(NLAT)
    for l, (k, s) in enumerate(LATENT):
        e = shat[:, k] * rhat[s]
        if target == "all_exhausted":
            h[l] = float(np.prod(e))
        elif target == "at_least_2_exhausted":
            h[l] = float(_poisson_binomial(e)[2:].sum())
        else:
            mu_t = var_t = 0.0
            for i in range(n):
                wi = np.concatenate([[0.0], P["w"][i]])
                q0 = math.exp(-P["lam_own"][i])                  # at most one own event in the crude law
                la = q0 * capped_sum_of_draws(k, wi) + (1 - q0) * capped_sum_of_draws(k + 1, wi)
                Lq = P["eq_step"] * np.arange(CAP + 1)
                pr = 1.0 if s else P["p_own"]
                mu_t += la @ Lq + P["rain_amt"] * pr
                var_t += la @ Lq ** 2 - (la @ Lq) ** 2 + P["rain_amt"] ** 2 * pr * (1 - pr)
            h[l] = float(norm.sf((P["T"] - mu_t) / math.sqrt(var_t))) if var_t > 0 else float(mu_t > P["T"])
    if target == "loss_exceed_T":
        m = plat * np.sqrt(h)
        pi = beta * plat + (1 - beta) * m / m.sum()
    else:
        m = plat * h
        pi = (1 - delta) * m / m.sum() + delta / NLAT
    pi = pi / pi.sum()
    return {"method": "BB", "target": target, "n": n, "P": P, "lp": lp, "pi": pi, "h_crude": h,
            "s_crude": shat, "m": required_count(target, n), "delta": delta, "beta": beta}


def bb_sample(D, N, rng):
    P, n, m = D["P"], D["n"], D["m"]
    comp = rng.choice(NLAT, size=N, p=D["pi"])
    K, S = comp // 2, comp % 2                                       # K = 4 stands for K >= 4
    if m == 0:
        force = np.zeros((N, n), dtype=bool)
    elif m == n:
        force = np.ones((N, n), dtype=bool)
    else:
        force = np.zeros((N, n), dtype=bool)
        pick = np.argsort(rng.random((N, n)), axis=1)[:, :m]          # uniform random m-subset per sample
        np.put_along_axis(force, pick, True, axis=1)
    a, r, logrho = simulate_countries(P, K, S, force, rng)
    f = indicator(D["target"], a, r, P)
    logw = D["lp"][comp] - np.log(D["pi"][comp])
    if m > 0:
        # balance heuristic over all m-subsets: q/p = e_m(rho) / C(n, m); for m = n this is prod(rho)
        logw = logw + math.log(comb(n, m)) - _log_esp(logrho, m)
    return f.astype(float), logw


def _bb_country_moments(P, i, k, s):
    """E_p[1{exhausted}] and E_p[1{exhausted} / rho] for one country under mechanism (k, s), by enumeration.

    Verification only: the first moment must equal the conditional law P(a_i = 4 | K = k) P(r_i | s) of
    scaling.setup (a different algorithm); the second gives the exact second moment of the BB estimator.
    """
    if s == 1:
        r1, r2 = 1.0, 1.0
    else:
        r1, r2 = P["p_own"], P["p_own"] ** 2
    if k >= CAP:
        return r1, r2
    lam = P["lam_own"][i]
    wi = np.concatenate([[0.0], P["w"][i]])
    tail = P["tail"][i]
    pmf = np.diff(np.concatenate([[0.0], _pois_cdf_table(lam)]))
    q1 = q2 = 0.0
    for Nown, pN in enumerate(pmf):
        Dn = Nown + k
        if Dn == 0:
            continue
        sb = capped_sum_of_draws(Dn - 1, wi)                              # capped total before the last draw
        q1 += pN * (sum(sb[v] * tail[CAP - v] for v in range(CAP)) + sb[CAP])
        q2 += pN * (sum(sb[v] * tail[CAP - v] ** 2 for v in range(CAP)) + sb[CAP])
    if k == 0:
        q2 *= -math.expm1(-lam)                                           # zero-truncation factor P(N >= 1)
    return q1 * r1, q2 * r2


def _bb_country_atoms(P, i, k, s):
    """Nominal law of one country's (exhausted, rho) under mechanism (k, s), as atoms (verification only).

    Returns (lr, prob) for the exhausted outcomes, lr = 1 / rho = q_complete / p inverted, merged by value, plus
    P(not exhausted) (rho = 0). Same enumeration as _bb_country_moments, kept separate per value of rho.
    """
    lr_r, p_r = (1.0, 1.0) if s == 1 else (P["p_own"], P["p_own"])
    if k >= CAP:
        atoms = {lr_r: p_r}
    else:
        lam = P["lam_own"][i]
        wi = np.concatenate([[0.0], P["w"][i]])
        tail = P["tail"][i]
        f0 = -math.expm1(-lam) if k == 0 else 1.0                       # zero-truncation factor of the LR
        pmf = np.diff(np.concatenate([[0.0], _pois_cdf_table(lam)]))
        atoms = {}
        for Nown, pN in enumerate(pmf):
            Dn = Nown + k
            if Dn == 0:
                continue
            sb = capped_sum_of_draws(Dn - 1, wi)
            for v in range(CAP + 1):
                lr_q, pq = (1.0, sb[v]) if v == CAP else (tail[CAP - v], sb[v] * tail[CAP - v])
                key = round(f0 * lr_q * lr_r, 15)
                atoms[key] = atoms.get(key, 0.0) + pN * pq * p_r
    ex = [(lr, pr) for lr, pr in atoms.items() if pr > 0]
    return ex, max(0.0, 1.0 - sum(pr for _, pr in ex))


def _bb_pairs_moment(P, n, k, s):
    """E_p[1{#exhausted >= 2} / e_2(rho) | k, s] and P(#exhausted >= 2 | k, s), exactly (verification only).

    Countries come in two types (alternating KGZ / TJK); within a type the atoms are identical, so the
    expectation is a sum over multisets of atom counts per type (stars and bars), combined across types.
    """
    import itertools
    sides = []
    for t in range(min(n, 2)):
        nt = len(range(t, n, 2))
        ex, p0 = _bb_country_atoms(P, t, k, s)
        rho = np.array([0.0] + [1.0 / lr for lr, _ in ex])
        lpr = np.log(np.array([p0] + [pr for _, pr in ex]) + 1e-300)
        A = len(rho)
        S1, S2, E, LP = [], [], [], []
        for combo in itertools.combinations_with_replacement(range(A), nt):
            c = np.bincount(combo, minlength=A)
            S1.append(c @ rho); S2.append(c @ rho ** 2); E.append(nt - c[0])
            LP.append(math.lgamma(nt + 1) - sum(math.lgamma(x + 1) for x in c) + c @ lpr)
        sides.append(tuple(np.array(v) for v in (S1, S2, E, LP)))
    if len(sides) == 1:
        sides.append((np.zeros(1), np.zeros(1), np.zeros(1, dtype=int), np.zeros(1)))
    (a1, a2, ae, al), (b1, b2, be, bl) = sides
    S1 = a1[:, None] + b1[None, :]
    S2 = a2[:, None] + b2[None, :]
    E = ae[:, None] + be[None, :]
    prob = np.exp(al[:, None] + bl[None, :])
    ok = E >= 2
    e2 = 0.5 * (S1 ** 2 - S2)
    return float(np.sum(prob[ok] / e2[ok])), float(prob[ok].sum())


def bb_latent_moments(D):
    """Per-latent exact first and second moments of BB and the per-query probability of a contributing visit.

    all_exhausted: product over countries. loss_exceed_T: nominal inner draws, so E[f^2 | l] = P(T | l).
    at_least_2_exhausted: M2(l) = p(l)^2 / pi(l) * C(n, 2) * E_p[1{#ex >= 2} / e_2(rho) | l], by enumerating
    multisets of per-country (rho) atoms within each of the two country types. Verification only.
    """
    P, n, t = D["P"], D["n"], D["target"]
    plat, pi = np.exp(D["lp"]), D["pi"]
    M1, M2 = np.zeros(NLAT), np.zeros(NLAT)
    if t == "loss_exceed_T":
        g = conditional_targets(n, P["sc"])[1][t]
        return plat * g, plat ** 2 / pi * g, pi * g
    for l, (k, s) in enumerate(LATENT):
        if t == "all_exhausted":
            mom = np.array([_bb_country_moments(P, i, k, s) for i in range(n)])
            M1[l] = plat[l] * np.prod(mom[:, 0])
            M2[l] = plat[l] ** 2 / pi[l] * np.prod(mom[:, 1])
        else:
            inv_e2, p2 = _bb_pairs_moment(P, n, k, s)
            M1[l] = plat[l] * p2
            M2[l] = plat[l] ** 2 / pi[l] * comb(n, 2) * inv_e2
    return M1, M2, pi.copy()                       # with m >= 1 every query in component l contributes


def bb_exact_moments(D):
    """Exact first and second moments of the BB estimator (verification only; structure-aware)."""
    M1, M2, _ = bb_latent_moments(D)
    return float(M1.sum()), float(M2.sum())


# =============================================================================== structure-aware pieces
def latent_conditionals(n, sc=BASE):
    """Per latent state l and country i, the conditional law of the outcome o = 2a + r (structure-aware).

    This is the information the quantum term oracle loads: P(a_i | K) from scaling.setup and P(r_i | S).
    Returns C with shape (10, n, 10).
    """
    S = setup(n, sc)
    C = np.zeros((NLAT, n, 2 * (CAP + 1)))
    for l, (k, s) in enumerate(LATENT):
        pr1 = 1.0 if s else S["p_own_rain"]
        for i in range(n):
            pa = S["a_given_K"][i][k]
            C[l, i, 0::2] = pa * (1 - pr1)
            C[l, i, 1::2] = pa * pr1
    return C


def _outcome_loss(sc):
    o = np.arange(2 * (CAP + 1))
    return sc.eq_limit / 4 * (o // 2) + sc.rain_limit * (o % 2)


def _loss_law(laws, sc):
    """Law of the summed loss on the grid of scaling._unit, from per-country outcome laws (n, 10)."""
    unit, se, sr = _unit(sc)
    o = np.arange(2 * (CAP + 1))
    idx = (o // 2) * se + (o % 2) * sr
    port = np.array([1.0])
    for li in laws:
        v = np.zeros(CAP * se + sr + 1)
        np.add.at(v, idx, li)
        port = np.convolve(port, v)
    return port, unit


def conditional_targets(n, sc=BASE):
    """Exact P(target | latent state) for all three targets (structure-aware; the per-latent DP).

    Used as CMC's design and by the verification helpers; never by BB.
    """
    C = latent_conditionals(n, sc)
    T = 40.0 * n
    g = {t: np.zeros(NLAT) for t in TARGETS}
    for l in range(NLAT):
        e = C[l, :, EX]
        g["all_exhausted"][l] = float(np.prod(e))
        g["at_least_2_exhausted"][l] = float(_poisson_binomial(e)[2:].sum())
        port, unit = _loss_law(C[l], sc)
        g["loss_exceed_T"][l] = float(port[np.arange(len(port)) > T / unit + 1e-9].sum())
    return C, g


# =============================================================================== (c) Glasserman-Li two-step IS
def gl_design(n, target, sc=BASE, latent="categorical", delta=0.05):
    """Two-step latent-factor IS in the style of Glasserman & Li (2005).

    Step 2 (conditional twist): given the latent l, each country's conditional law of o = (a, r) is
    exponentially twisted, q_i(o) ∝ p_i(o | l) exp(theta phi(o)), with phi = 1{exhausted} for the count
    targets and phi = loss for the loss target; theta(l) solves sum_i E_theta[phi_i | l] = x (x = required
    count, or T) when the conditional mean is below x, else theta = 0. For 'all exhausted' x = n, so
    theta = infinity: every country is drawn exhausted and the conditional weight is prod_i p_i(ex | l).
    Step 1 (latent): q*(l) ∝ p(l) exp(F(l)), F(l) = -theta x + psi(theta; l) the log conditional Chernoff
    bound (GL's mean-shift objective). latent='categorical' samples l from (1 - delta) q* + delta / 10;
    latent='poisson' fits an independent Poisson(lam1) x Bernoulli(piS) tilt of (K, S) by matching q*'s
    moments (the form that scales to many factors).
    Disclosure: when theta = infinity (all_exhausted; at_least_2_exhausted at n = 2), F(l) = log P(target | l)
    exactly, so q* is the zero-variance latent law and its normaliser sum_l p(l) exp(F(l)) is the exact answer.
    The design is then the DP, and a query is a latent draw plus an exact conditional probability. Both
    latent forms obtain q* by enumerating the 10 latent states.
    """
    P = primitives(n, sc)
    lp = latent_logp(P)
    plat = np.exp(lp)
    C = latent_conditionals(n, sc)
    if target == "loss_exceed_T":
        phi, x = _outcome_loss(sc), 40.0 * n
    else:
        phi, x = (np.arange(2 * (CAP + 1)) == EX).astype(float), float(required_count(target, n))
    theta = np.zeros(NLAT)
    psi = np.zeros((NLAT, n))
    F = np.zeros(NLAT)
    Q = C.copy()
    lpex = np.full((NLAT, n), -np.inf)
    for l in range(NLAT):
        p = C[l]
        with np.errstate(divide="ignore"):
            lpex[l] = np.log(p[:, EX])
            logp = np.log(p)
        mean = float((p * phi).sum())
        if target != "loss_exceed_T" and x >= n:                      # every country must be exhausted
            theta[l] = np.inf
            F[l] = float(lpex[l].sum())
            Q[l] = 0.0
            Q[l][:, EX] = 1.0
            continue
        if mean >= x:
            continue

        def gap(t):
            z = logp + t * phi
            z = z - z.max(axis=1, keepdims=True)
            q = np.exp(z)
            q /= q.sum(axis=1, keepdims=True)
            return float((q * phi).sum()) - x
        hi = 1.0
        while gap(hi) < 0:
            hi *= 2.0
        t = brentq(gap, 0.0, hi, xtol=1e-14, rtol=1e-12)
        z = logp + t * phi
        zmax = z.max(axis=1, keepdims=True)
        lse = (zmax + np.log(np.exp(z - zmax).sum(axis=1, keepdims=True)))[:, 0]
        theta[l], psi[l] = t, lse
        F[l] = -t * x + float(lse.sum())
        Q[l] = np.exp(z - lse[:, None])
    lq = lp + F
    qstar = np.exp(lq - lq.max())
    qstar /= qstar.sum()
    D = {"method": "GL" if latent == "categorical" else "GLP", "target": target, "n": n, "P": P, "lp": lp,
         "C": C, "Q": Q, "theta": theta, "psi": psi, "lpex": lpex, "F": F, "qstar": qstar, "phi": phi, "x": x,
         "latent": latent, "delta": delta}
    if latent == "categorical":
        D["qlat"] = (1 - delta) * qstar + delta / NLAT
    else:
        Kbar = np.array([k for k, _ in LATENT], dtype=float)
        lam0 = P["lam0"]
        Kbar[np.array([k == CAP for k, _ in LATENT])] = (                     # E[K | K >= 4] under p
            sum(j * math.exp(-lam0 + j * math.log(lam0) - math.lgamma(j + 1)) for j in range(CAP, 60))
            / _pois_tail(CAP, lam0))
        D["lam1"] = max(lam0, float(qstar @ Kbar))
        D["piS"] = float(np.clip(qstar[1::2].sum(), 0.01, 0.99))
    return D


def gl_sample(D, N, rng):
    P, n = D["P"], D["n"]
    if D["latent"] == "categorical":
        comp = rng.choice(NLAT, size=N, p=D["qlat"])
        logw = D["lp"][comp] - np.log(D["qlat"][comp])
    else:
        lam0, lam1, piS, pS = P["lam0"], D["lam1"], D["piS"], P["pS"]
        K = rng.poisson(lam1, N)
        S = (rng.random(N) < piS).astype(np.int64)
        comp = 2 * np.minimum(K, CAP) + S
        logw = (K * math.log(lam0 / lam1) - lam0 + lam1
                + np.where(S == 1, math.log(pS / piS), math.log((1 - pS) / (1 - piS))))
    cdf = np.cumsum(D["Q"], axis=2)[comp][:, :, :-1]                      # (N, n, 9)
    u = 1.0 - rng.random((N, n))                                         # in (0, 1]
    o = (u[..., None] > cdf).sum(axis=-1)
    a, r = o // 2, (o % 2).astype(bool)
    th = D["theta"][comp]
    inf = np.isinf(th)
    phisum = D["phi"][o].sum(axis=1)
    with np.errstate(invalid="ignore"):
        fin = -np.where(inf, 0.0, th) * phisum + D["psi"][comp].sum(axis=1)
    logw = logw + np.where(inf, D["lpex"][comp].sum(axis=1), fin)
    f = indicator(D["target"], a, r, P)
    return f.astype(float), logw


def _gl_conditional(D, l, g_l):
    """(E_q[f LR^2 | l], P_q(f = 1 | l)) under the conditional twist (verification only)."""
    th = D["theta"][l]
    if np.isinf(th):
        return float(np.exp(2 * D["lpex"][l].sum())), 1.0
    if th == 0:
        return float(g_l), float(g_l)
    Q = D["Q"][l]
    if D["target"] == "loss_exceed_T":
        port, unit = _loss_law(Q, D["P"]["sc"])
        v = np.arange(len(port)) * unit
        f = v > D["x"] + 1e-9
    else:
        port = _poisson_binomial(Q[:, EX])
        v = np.arange(len(port)).astype(float)
        f = v >= D["x"]
    return float(np.sum(port[f] * np.exp(2 * D["psi"][l].sum() - 2 * th * v[f]))), float(port[f].sum())


def gl_latent_moments(D):
    """Per-latent first and second moments of GL / GLP, and per-query probability of a contributing visit."""
    n, t = D["n"], D["target"]
    plat = np.exp(D["lp"])
    g = conditional_targets(n, D["P"]["sc"])[1][t]
    cond = np.array([_gl_conditional(D, l, g[l]) for l in range(NLAT)])
    c2, hit = cond[:, 0], cond[:, 1]
    M1 = plat * g
    if D["latent"] == "categorical":
        return M1, plat ** 2 / D["qlat"] * c2, D["qlat"] * hit
    P = D["P"]
    lam0, lam1, piS, pS = P["lam0"], D["lam1"], D["piS"], P["pS"]
    AK, qK = np.zeros(CAP + 1), np.zeros(CAP + 1)                      # sum over K in each capped state
    for K in range(0, 80):
        lpk = K * math.log(lam0) - lam0 - math.lgamma(K + 1)
        lqk = K * math.log(lam1) - lam1 - math.lgamma(K + 1)
        AK[min(K, CAP)] += math.exp(2 * lpk - lqk)
        qK[min(K, CAP)] += math.exp(lqk)
    M2, vis = np.zeros(NLAT), np.zeros(NLAT)
    for l, (k, s) in enumerate(LATENT):
        ps, qs = (pS, piS) if s else (1 - pS, 1 - piS)
        M2[l] = AK[k] * ps ** 2 / qs * c2[l]
        vis[l] = qK[k] * qs * hit[l]
    return M1, M2, vis


def gl_exact_moments(D):
    """Exact first and second moments of the GL / GLP estimator (verification only)."""
    M1, M2, _ = gl_latent_moments(D)
    return float(M1.sum()), float(M2.sum())


# =============================================================================== (d) conditional Monte Carlo
def cmc_design(n, target, sc=BASE):
    """Sample the latent (K, S) from its law; return P(target | K, S) computed exactly (structure-aware).

    The design evaluates P(target | l) for all 10 latent states (conditional_targets), which is the DP itself:
    the exact answer is the dot product p @ g. A query here is one latent draw plus a lookup, not a term
    outcome. The estimator is shown only to measure how much variance the latent factor alone carries.
    """
    P = primitives(n, sc)
    return {"method": "CMC", "target": target, "n": n, "P": P, "lp": latent_logp(P),
            "g": conditional_targets(n, sc)[1][target]}


def cmc_sample(D, N, rng):
    P = D["P"]
    K = rng.poisson(P["lam0"], N)
    S = (rng.random(N) < P["pS"]).astype(np.int64)
    return D["g"][2 * np.minimum(K, CAP) + S], None


def cmc_latent_moments(D):
    plat = np.exp(D["lp"])
    return plat * D["g"], plat * D["g"] ** 2, plat * (D["g"] > 0)


def cmc_exact_moments(D):
    M1, M2, _ = cmc_latent_moments(D)
    return float(M1.sum()), float(M2.sum())


# =============================================================================== dispatch and diagnostics
DESIGNS = {"BB": lambda n, t, sc: bb_design(n, t, sc),
           "GL": lambda n, t, sc: gl_design(n, t, sc, latent="categorical"),
           "GLP": lambda n, t, sc: gl_design(n, t, sc, latent="poisson"),
           "CMC": lambda n, t, sc: cmc_design(n, t, sc)}
SAMPLERS = {"BB": bb_sample, "GL": gl_sample, "GLP": gl_sample, "CMC": cmc_sample}


def latent_moments(D):
    """Per-latent (M1, M2, visit probability) of one query's contribution (verification / diagnostics only)."""
    m = D["method"]
    if m == "BB":
        return bb_latent_moments(D)
    if m in ("GL", "GLP"):
        return gl_latent_moments(D)
    return cmc_latent_moments(D)


def exact_moments(D):
    """(M1, M2) of one query's contribution (verification only; structure-aware)."""
    M1, M2, _ = latent_moments(D)
    return float(M1.sum()), float(M2.sum())


def unresolved_share(lm, total_queries, min_visits=10.0):
    """U: share of the exact second moment carried by latent states that the whole experiment (total_queries
    queries) is expected to visit, with a contribution, fewer than min_visits times. U >= 0.2 means replications
    cannot resolve the variance: their empirical budget is not a valid estimate (diagnostics only)."""
    _, M2, vis = lm
    low = total_queries * vis < min_visits
    tot = float(M2.sum())
    return float(M2[low].sum()) / tot if tot > 0 else 0.0


def run_estimator(D, N, rng):
    """One estimate from N queries, with weight diagnostics.

    y_j = f_j w_j (CMC: the conditional probability). ESS_y = (sum y)^2 / sum y^2 counts the effective
    number of contributing samples; max_share = max y / sum y; ESS_w = (sum w)^2 / sum w^2 is Kong's ESS
    over all importance weights (event or not); hits = number of samples with y > 0.
    """
    sampler = SAMPLERS[D["method"]]
    t0 = time.perf_counter()
    f, logw = sampler(D, N, rng)
    if logw is None:
        y = f
        ess_w = float(N)
        max_logw = 0.0
    else:
        w = np.exp(logw)
        y = np.where(f > 0, w, 0.0)
        sw, sw2 = float(w.sum()), float((w ** 2).sum())
        ess_w = sw * sw / sw2 if sw2 > 0 else 0.0
        max_logw = float(logw.max())
    dt = time.perf_counter() - t0
    sy, sy2 = float(y.sum()), float((y ** 2).sum())
    return {"estimate": sy / N, "hits": int((y > 0).sum()), "ess_y": (sy * sy / sy2) if sy2 > 0 else 0.0,
            "ess_w": ess_w, "max_share": (float(y.max()) / sy) if sy > 0 else float("nan"),
            "max_logw": max_logw, "finite": bool(np.all(np.isfinite(y))),
            "sample_var": float(y.var(ddof=1)) if N > 1 else float("nan"), "seconds": dt}


def error_summary(est, a):
    """Relative errors of R replications: RMSE, bias with its standard error and z, median, p95, worst, and
    Tmax = max_r e_r^2 / sum_r e_r^2 (share of the squared error from one replication; about 0.1 is the 99.9%
    quantile for 200 Gaussian errors, so Tmax > 0.2 signals a heavy tail the replications cannot resolve)."""
    e = (np.asarray(est, dtype=float) - a) / a
    ae, R = np.abs(e), len(e)
    se = float(np.std(e, ddof=1) / math.sqrt(R)) if R > 1 else float("nan")
    e2 = e ** 2
    return {"rel_rmse": float(np.sqrt(np.mean(e2))), "rel_bias": float(np.mean(e)), "rel_bias_se": se,
            "z_bias": float(np.mean(e) / se) if se > 0 else float("nan"),
            "median_abs_rel_err": float(np.median(ae)), "p95_abs_rel_err": float(np.quantile(ae, 0.95)),
            "worst_abs_rel_err": float(ae.max()), "tmax": float(e2.max() / e2.sum()) if e2.sum() > 0 else 0.0,
            "reps": int(R)}


def implied_budget(est, a, N, rng, rel=0.1, n_boot=2000, ci=0.95):
    """N (rmse / rel)^2 from replications at budget N, with a percentile bootstrap interval over replications.

    Valid only where the replications resolve the variance (see unresolved_share and error_summary's tmax);
    the exact-variance budget relvar / rel^2 is the primary number wherever exact moments exist.
    """
    est = np.asarray(est, dtype=float)
    e2 = ((est - a) / a) ** 2
    point = N * float(np.mean(e2)) / rel ** 2
    idx = rng.integers(0, len(e2), size=(n_boot, len(e2)))
    boot = N * e2[idx].mean(axis=1) / rel ** 2
    lo, hi = np.quantile(boot, [(1 - ci) / 2, (1 + ci) / 2])
    return point, float(lo), float(hi)


# =============================================================================== (e) exact DP timing
def dp_seconds(n, sc=BASE, reps=30):
    """Median wall-clock seconds of the exact DP scaling.targets(n) (all six targets), after one warm-up."""
    targets(n, sc)
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter()
        targets(n, sc)
        ts.append(time.perf_counter() - t0)
    return float(np.median(ts))


# =============================================================================== IQAE calibration
IQAE_SWEEP = (1.0, 0.7, 0.5, 0.35, 0.25, 0.18, 0.12, 0.08)          # as in scaling.qae_calls


def iqae_runs(a, rng, alpha, reps, sweep=IQAE_SWEEP):
    """Emulated IQAE (jointloss.iqae.iqae) at each precision target r (half-width r * a), `reps` runs each."""
    est = np.zeros((len(sweep), reps))
    calls = np.zeros((len(sweep), reps))
    cover = np.zeros((len(sweep), reps), dtype=bool)
    for j, r in enumerate(sweep):
        for t in range(reps):
            x = iqae(a, r * a, rng, alpha=alpha)
            est[j, t], calls[j, t] = x["estimate"], x["calls"]
            cover[j, t] = x["ci"][0] <= a <= x["ci"][1]
    return est, calls, cover


def iqae_budget(est, calls, a, rel=0.1):
    """The team's calibration (scaling.qae_calls): C = median over r of mean calls x realised relative RMSE.

    A smoothed number: it assumes RMSE ~ 1/calls across the sweep and borrows from high-precision points, so it
    is not a configuration IQAE can be run at (see iqae_interpolated and the tuned-then-confirmed protocol).
    """
    rmse = np.sqrt(np.mean((est - a) ** 2, axis=1)) / a
    return float(np.median(calls.mean(axis=1) * rmse)) / rel


def iqae_budget_bootstrap(est, calls, a, rng, rel=0.1, n_boot=2000, ci=0.95):
    """iqae_budget with a percentile bootstrap interval (runs resampled within each precision target)."""
    J, R = est.shape
    point = iqae_budget(est, calls, a, rel)
    boot = np.empty(n_boot)
    for b in range(n_boot):
        idx = rng.integers(0, R, size=(J, R))
        boot[b] = iqae_budget(np.take_along_axis(est, idx, 1), np.take_along_axis(calls, idx, 1), a, rel)
    lo, hi = np.quantile(boot, [(1 - ci) / 2, (1 + ci) / 2])
    return point, float(lo), float(hi)


# IQAE fine grids for the tuned-then-confirmed protocol: geometric in the precision target r, chosen per alpha so
# that the realised relative RMSE brackets 0.1 (at alpha = 1e-6 the intervals are conservative, so larger r).
IQAE_GRID = {0.05: tuple(float(x) for x in np.geomspace(1.4, 0.06, 16)),
             1e-6: tuple(float(x) for x in np.geomspace(2.4, 0.15, 16))}


def iqae_grid_points(est, calls, a, grid):
    """Per grid point: precision target r, mean calls and realised relative RMSE, sorted by mean calls."""
    rmse = np.sqrt(np.mean((est - a) ** 2, axis=1)) / a
    pts = sorted(zip(calls.mean(axis=1), rmse, grid))
    return [{"r": float(r), "mean_calls": float(c), "rel_rmse": float(e)} for c, e, r in pts]


def iqae_interpolated(pts, rel=0.1):
    """Mean calls at realised relative RMSE = rel, by log-log interpolation between the first pair of grid points
    (in order of calls) that brackets rel. Returns (calls, note)."""
    if pts[0]["rel_rmse"] <= rel:
        return pts[0]["mean_calls"], "at or below the cheapest grid point"
    for p, q in zip(pts[:-1], pts[1:]):
        if p["rel_rmse"] > rel >= q["rel_rmse"]:
            t = math.log(p["rel_rmse"] / rel) / math.log(p["rel_rmse"] / q["rel_rmse"])
            return math.exp(math.log(p["mean_calls"]) + t * math.log(q["mean_calls"] / p["mean_calls"])), "bracketed"
    return float("nan"), "rel not reached on the grid"


def iqae_cheapest(pts, rel=0.1):
    """The cheapest grid configuration whose realised RMSE is at most rel on the calibration (tuning) runs."""
    for p in pts:
        if p["rel_rmse"] <= rel:
            return p
    return None
