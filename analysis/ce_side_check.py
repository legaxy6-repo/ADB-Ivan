"""Stage 1 classical benchmarking extension: the practical cross-entropy (CE) refinement side-check.

Supports docs/CLASSICAL_EXTENSION.md section 5.9 (bullet "Practical cross-entropy refinement") and the
list of formerly scratch-only numbers in section 7, item 8.

Run from the repo root:
    python analysis/ce_side_check.py --workers 8     full run, about 20-45 s with 8 worker processes (about 2.5 min with --workers 1)
    python analysis/ce_side_check.py --quick         smoke test, about 5 s (writes ce_side_check_quick.json)
Writes ONLY into --out-dir (default results/classical_extension): ce_side_check.json. It reads, but never writes,
results/v2_results.json (the budget M). It never runs run_*.py, uses no network and needs no QJLB_ROOT. Only the exact model
(jointloss/model.py) is imported: jointloss/tilt.py, weighted.py, iqae.py and scaling_is.py are deliberately NOT used, so the
tilt, the sampler, the CE updates and the exact variances here are an implementation independent of the benchmark's.
Every random stream is seeded from SeedSequence([ENTROPY, id, rep]) with the fixed entropies below (also written to the
json), so the results do not depend on --workers; a re-run reproduces them exactly on the same BLAS configuration (BLAS is
pinned to one thread per process here). Only the *_seconds* wall-clock keys change.

Question. Does a practical pilot-and-refine (cross-entropy) estimator, seeded from the single exponential tilt of the brief
and counting EVERY pilot path in the budget M, beat the plain tilt at equal sampled paths? Setting: scenario adb-base, target
both_exhausted_prob (index 4), M = the mean oracle calls of the published v2 IW-IQAE run (results/v2_results.json), one query =
one sampled 3-year path. All numbers are classical; nothing here is a quantum run.

Estimators (all PRACTICAL: model definition + the paths sampled in the run; the final estimate uses the final-stage paths only,
so it is unbiased given the pilot)
  plain tilt    q ~ p exp(theta loss), E_q[loss] = L_max / 3, all M paths.
  generic CE    100-state one-stage CE: pilot of n0 paths from the tilt; CE update of the annual 100-state marginal from the event
                hits with tempered weights w^kappa; defensive mixing q1 = lam q_ce + (1 - lam) q_tilt; final M - n0 paths from q1.
  2-param CE    the same one-stage CE inside the two-parameter exponential family q ~ p exp(th_quake L_quake + th_rain L_rain)
                (weighted moment matching, Newton with line search), final M - n0 paths from the fitted q.
Labels. The estimators are practical; their HYPER-PARAMETERS and the two-parameter family are ORACLE-ASSISTED (see HYPERPARAMETERS
below): scored with the exact variances of all 10^6 paths, and the family was chosen after the exact CE-optimal proposal q* had been
seen. The "oracle_context" block (q*, the best two-parameter tilt) is an oracle reference point, never a result.

Blocks of the json: setting, hyperparameters, plain_tilt, estimators (evaluation seeds, R_EVAL replications), oracle_context,
tuning_check (re-runs the original tuning grids on the original tuning seeds: the fixed constants of this script should be the argmin),
multilevel_fragility (the multi-level variant by elite fraction, tuning seeds), independent_reimplementation (a minimal second
implementation of the plain tilt and the 2-param CE with its own code, scipy BFGS and a third seed family).
Seeds: TUNE_ENTROPY (tuning, equal to the original tuning seed family), EVAL_ENTROPY (everything reported; different from every
tuning stream), BOOT_ENTROPY (bootstrap), INDEP_ENTROPY (independent check).

This work was done with Claude Code (Sonnet 5.5, Stage 3), porting the Stage 1 scratch side-check.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):    # one BLAS thread per process: honours the worker budget
    os.environ.setdefault(_v, "1")                                          # and makes the exact variances bit-reproducible

import argparse                                                              # noqa: E402
import json                                                                  # noqa: E402
import platform                                                              # noqa: E402
import sys                                                                   # noqa: E402
import time                                                                  # noqa: E402
from concurrent.futures import ProcessPoolExecutor                          # noqa: E402
from pathlib import Path                                                     # noqa: E402

import numpy as np                                                           # noqa: E402
import scipy                                                                 # noqa: E402
from scipy.optimize import minimize                                          # noqa: E402

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from jointloss import model                                                  # noqa: E402  (exact model only)

SCENARIO, J, YEARS = "adb-base", 4, 3                  # J = 4: both_exhausted_prob
OUT_DIR = REPO / "results" / "classical_extension"
V2_PATH = REPO / "results" / "v2_results.json"
V2_BUDGET_SOURCE = "results/v2_results.json -> equal_budget_all_scenarios -> adb-base -> both_exhausted_prob -> budget"

TUNE_ENTROPY = 11            # the original tuning seed family: SeedSequence([11, config_id, rep]); config_id = position in the family's grid
EVAL_ENTROPY = 20261130      # fresh evaluation streams SeedSequence([EVAL_ENTROPY, variant_id, rep]); disjoint from every tuning stream
BOOT_ENTROPY = 20261131
INDEP_ENTROPY = 20261132
VARIANT_ID = {"plain_tilt": 0, "generic_ce": 1, "two_param_ce": 2}
R_EVAL, B_BOOT, TUNE_REPS, R_INDEP, CHUNK = 4000, 4000, 150, 1000, 250
HMIN = 5                     # fewer elite hits than this keeps the previous proposal (never triggered for the evaluated settings)

# ------------------------------------------------------------------ HYPERPARAMETERS (documented constants)
# Chosen in the original time-boxed tuning run (a scratch run, not committed), NOT on the evaluation seeds of this script: each
# configuration of a grid was scored on 150 pilot replications drawn from the tuning seeds SeedSequence([11, config_id, rep]) by
#     predicted RMSE = sqrt(mean over the replications of the EXACT relative variance of the final-stage proposal / n_final),
# the exact variance being computed by enumerating all 10^6 paths (`relvar_fast`): ORACLE-ASSISTED scoring that a practitioner
# without the answer cannot do, so the quoted RMSEs are optimistic. The configuration with the smallest predicted RMSE was kept.
#   generic CE   grid of 80: pilot n0 in {3000, 6000, 10000, 15000, 20000} x lam in {0.3, 0.5, 0.7, 0.9} x kappa in {0.25, 0.5, 0.75, 1}
#   2-param CE   grid of 24: pilot in {1000, 2000, 3000, 5000, 2 x 1500, 2 x 2500} x lam in {0.7, 1} x kappa in {0.5, 1}
# The two-parameter family (separate quake and rain tilts) was chosen after seeing the exact CE-optimal proposal q* and the best
# two-parameter tilt, i.e. design leakage; the structure is derivable from the model definition (loss additive over perils) but was
# found with oracle help. The block "tuning_check" re-runs both grids on the original tuning seeds and records the argmin.
GENERIC_CE_CFG = dict(n0=10_000, lam=0.5, kappa=0.25)           # lam: weight of the CE update (1 - lam: defensive tilt); kappa: weight tempering
TWO_PARAM_CE_CFG = dict(sizes=(1_000,), lam=1.0, kappa=1.0)     # one pilot stage of 1,000 paths, no defensive mixing, untempered weights


def tuning_grids():
    """The original tuning grids (same order as the original run, so config_id and hence the seeds are unchanged)."""
    g = {"generic_ce": [("generic_ce", dict(n0=n0, lam=lam, kappa=k)) for n0 in (3000, 6000, 10000, 15000, 20000)
                        for lam in (0.3, 0.5, 0.7, 0.9) for k in (0.25, 0.5, 0.75, 1.0)],
         "two_param_ce": [("two_param_ce", dict(sizes=s, lam=lam, kappa=k)) for s in [(1000,), (2000,), (3000,), (5000,), (1500, 1500), (2500, 2500)]
                          for lam in (0.7, 1.0) for k in (0.5, 1.0)]}
    sizes_ml = [(2000, 2000), (3000, 3000), (4000, 4000), (5000, 5000), (2000, 2000, 2000), (3000, 3000, 3000)]
    g["multilevel_ce"] = [("multilevel_ce", dict(sizes=s, lam=lam, kappa=k, rho=rho, anchor=an)) for s in sizes_ml
                          for rho in (0.05, 0.1, 0.2) for lam in (0.5, 0.7) for k in (0.5, 1.0) for an in ("prev", "tilt")]
    return g


# ------------------------------------------------------------------ the exact model of the setting
def read_budget():
    d = json.load(open(V2_PATH))
    return int(d["equal_budget_all_scenarios"][SCENARIO][model.TARGETS[J]]["budget"])


M_BUDGET = read_budget()
SC = model.SCENARIOS[SCENARIO]
P = model.annual_distribution(SC)                       # annual pmf, 100 states
LOSS = model.annual_loss(SC)                            # uncapped annual loss (USD m)
CAPTAB = model.CAPTAB
F_STATE = model.target_functions(SC)[J]                 # payoff per capped term state (an indicator for target 4)
TERM_L = model.term_losses(SC)[2]
LMAX = float(TERM_L.max())
STATES = model.STATES
assert set(np.unique(F_STATE)) <= {0.0, 1.0}


def tilt_proposal(p=P, loss=LOSS, target=LMAX / 3.0, tol=1e-13):
    """q(s) = p(s) exp(theta loss(s)) / Z, theta by bisection so that E_q[loss] = target (the single-theta rule of the brief)."""
    lmax_ann = loss.max()

    def mean_loss(theta):
        z = np.log(p + 1e-300) + theta * (loss - lmax_ann)
        z = np.where(p > 0, z, -np.inf)
        z -= z.max()
        q = np.exp(z)
        q /= q.sum()
        return float(q @ loss), q

    lo, hi = 0.0, 1.0
    while mean_loss(hi)[0] < target:
        hi *= 2.0
        if hi > 1e4:
            raise RuntimeError("bisection bracket failed")
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if mean_loss(mid)[0] < target:
            lo = mid
        else:
            hi = mid
        if hi - lo < tol:
            break
    theta = 0.5 * (lo + hi)
    return mean_loss(theta)[1], theta


# exact enumeration of the 10^6 paths (ORACLE: used for the exact variances, never inside an estimator)
_S = np.arange(100)
S1, S2, S3 = (g.ravel() for g in np.meshgrid(_S, _S, _S, indexing="ij"))
FPATH = F_STATE[CAPTAB[CAPTAB[CAPTAB[0, S1], S2], S3]]  # payoff of each path
EV = np.nonzero(FPATH > 0)[0]                           # event paths
EV_S = np.stack([S1[EV], S2[EV], S3[EV]], axis=1)       # annual states of the event paths
EV_P = P[EV_S].prod(axis=1)
A_EXACT = float(EV_P.sum())                             # P(event); the payoff is an indicator
A_MODEL = float(model.exact_targets(SC)[J])
assert abs(A_EXACT / A_MODEL - 1.0) < 1e-10
ETENS = FPATH.reshape(100, 100, 100).astype(float)
_E2 = ETENS.reshape(10000, 100)
del S1, S2, S3, FPATH


def relvar_fast(q):
    """Exact relative variance of the one-sample IS estimator with annual product proposal q: (1/a^2) sum E_ijk u_i u_j u_k - 1, u = p^2/q."""
    if np.any((q <= 0) & (P > 0)):
        return float("inf")                              # proposal misses support -> not unbiased
    u = P ** 2 / q
    tmp = (_E2 @ u).reshape(100, 100)
    tmp = tmp @ u
    return float(u @ tmp / A_EXACT ** 2 - 1.0)


def ce_optimal_product():
    """ORACLE CE(KL)-optimal i.i.d.-years product proposal q*(s) = (1/3) sum_y P(s_y = s | event)."""
    q = np.zeros(100)
    for y in range(YEARS):
        np.add.at(q, EV_S[:, y], EV_P)
    return q / q.sum()


def max_weight_on_event(q):
    return float((P[EV_S] / q[EV_S]).prod(axis=1).max())


def prob_event_under(q):
    return float(q[EV_S].prod(axis=1).sum())


Q_TILT, THETA_TILT = tilt_proposal()
RELVAR_TILT = relvar_fast(Q_TILT)
LQ = SC.eq_limit * (STATES[:, 0] + STATES[:, 1]) / 4.0       # quake part of the annual loss (USD m)
LR = SC.rain_limit * (STATES[:, 2] + STATES[:, 3])           # rain part of the annual loss (USD m)
assert np.array_equal(LQ + LR, LOSS)
LOGP = np.log(P)
PHI2 = np.stack([LQ / 10.0, LR / 10.0], axis=1)              # features in units of 10 USD m
TH0_SCALED = np.array([THETA_TILT * 10.0] * 2)               # the plain tilt in these coordinates: the starting point of the fit


# ------------------------------------------------------------------ sampling primitives
def draw_states(rng, q, n):
    cdf = np.cumsum(q)
    cdf[-1] = 1.0
    return np.minimum(np.searchsorted(cdf, rng.random((n, YEARS)), side="right"), 99)


def walk(st):
    s = np.zeros(st.shape[0], dtype=np.int64)
    for y in range(st.shape[1]):
        s = CAPTAB[s, st[:, y]]
    return s


def sample_stage(rng, q, n):
    """n i.i.d. 3-year paths from the annual product proposal q: states, capped term state, payoff, likelihood ratio p/q."""
    st = draw_states(rng, q, n)
    term = walk(st)
    return st, term, F_STATE[term], (P[st] / q[st]).prod(axis=1)


def final_stage(rng, q, n):
    st, term, f, w = sample_stage(rng, q, n)
    return float((f * w).mean()), int(f.sum()), int(st.shape[0])


def ce_marginal(st, wts):
    """Weighted per-year marginal of the annual states (average over the 3 years): the 100-state CE update."""
    num = np.zeros(100)
    for y in range(YEARS):
        num += np.bincount(st[:, y], weights=wts, minlength=100)
    return num / num.sum()


def ess(w):
    return float(w.sum() ** 2 / (w ** 2).sum()) if len(w) else 0.0


def _softmax_q(z):
    z = z - z.max()
    q = np.exp(z)
    return q / q.sum()


def exp_family_fit(st, wts, phi, theta0, iters=60):
    """CE update in the exponential family q_th ~ p exp(th . phi): weighted moment matching E_q[phi] = weighted mean of phi over the
    elite paths' annual states, by Newton on the convex dual with a backtracking line search."""
    w = wts / wts.sum()
    m = np.zeros(phi.shape[1])
    for y in range(YEARS):
        m += (w[:, None] * phi[st[:, y]]).sum(0) / YEARS

    def dual(th):
        z = LOGP + phi @ th
        zm = z.max()
        return zm + np.log(np.exp(z - zm).sum()) - th @ m

    th = theta0.copy()
    for _ in range(iters):
        q = _softmax_q(LOGP + phi @ th)
        mu = phi.T @ q
        g = mu - m
        if np.max(np.abs(g)) < 1e-10:
            break
        C = (phi * q[:, None]).T @ phi - np.outer(mu, mu)
        step = np.linalg.solve(C + 1e-10 * np.eye(len(th)), g)
        t, f0 = 1.0, dual(th)
        while dual(th - t * step) > f0 + 1e-14 and t > 1e-8:
            t *= 0.5
        th = th - t * step
    return _softmax_q(LOGP + phi @ th), th


# ------------------------------------------------------------------ the estimators
def run_plain_tilt(rng, do_final=True):
    est, nh, drawn = final_stage(rng, Q_TILT, M_BUDGET)
    return {"est": est, "q_final": Q_TILT, "pilot_n": [], "hits": [], "ess_hits": [], "n_final": M_BUDGET, "final_hits": nh,
            "paths_drawn": drawn, "theta": None, "fallbacks": 0}


def run_generic_ce(rng, n0, lam, kappa, do_final=True):
    """Generic 100-state one-stage CE: pilot of n0 tilt paths, update from the event hits (weights w^kappa), mix with the tilt."""
    st, term, f, w = sample_stage(rng, Q_TILT, n0)
    hit = f > 0
    nh = int(hit.sum())
    if nh >= 1:
        q1, ess_h = lam * ce_marginal(st[hit], w[hit] ** kappa) + (1 - lam) * Q_TILT, ess(w[hit])
    else:
        q1, ess_h = Q_TILT, 0.0
    out = {"q_final": q1, "pilot_n": [n0], "hits": [nh], "ess_hits": [ess_h], "n_final": M_BUDGET - n0, "theta": None,
           "fallbacks": int(nh < 1)}
    if do_final:
        est, nh1, drawn = final_stage(rng, q1, M_BUDGET - n0)
        out.update(est=est, final_hits=nh1, paths_drawn=int(st.shape[0]) + drawn)
    return out


def run_two_param_ce(rng, sizes, lam, kappa, do_final=True):
    """Two-parameter (quake / rain) exponential-family CE, event hits, tilt-anchored; the first iterate is the plain tilt."""
    q, th = Q_TILT, TH0_SCALED.copy()
    hits, ess_l, fallbacks, drawn_pilot = [], [], 0, 0
    for n in sizes:
        st, term, f, w = sample_stage(rng, q, n)
        drawn_pilot += int(st.shape[0])
        elite = f > 0
        hits.append(int(elite.sum()))
        if elite.sum() >= HMIN:
            qfit, th = exp_family_fit(st[elite], w[elite] ** kappa, PHI2, th)
            q = lam * qfit + (1 - lam) * Q_TILT
            ess_l.append(ess(w[elite]))
        else:
            ess_l.append(0.0)
            fallbacks += 1
    n_f = M_BUDGET - int(sum(sizes))
    out = {"q_final": q, "pilot_n": list(sizes), "hits": hits, "ess_hits": ess_l, "n_final": n_f,
           "theta": (th / 10.0).tolist(), "fallbacks": fallbacks}
    if do_final:
        est, nh1, drawn = final_stage(rng, q, n_f)
        out.update(est=est, final_hits=nh1, paths_drawn=drawn_pilot + drawn)
    return out


def run_multilevel_ce(rng, sizes, lam, kappa, rho, anchor, do_final=True):
    """Generic multi-level CE: stage t draws from q_{t-1} (q_0 = tilt), level gamma_t = min(L_max, (1 - rho)-quantile of the stage's term
    losses), elite = {term loss >= gamma_t}; q_t = lam q_ce + (1 - lam) (q_{t-1} or the tilt). Used only for the fragility block."""
    q = Q_TILT
    hits, ess_l, levels, fallbacks = [], [], [], 0
    for n in sizes:
        st, term, f, w = sample_stage(rng, q, n)
        L = TERM_L[term]
        gam = min(LMAX, float(np.quantile(L, 1 - rho)))
        elite = L >= gam - 1e-9
        hits.append(int(f.sum()))
        levels.append(gam)
        if elite.sum() >= HMIN:
            q = lam * ce_marginal(st[elite], w[elite] ** kappa) + (1 - lam) * (q if anchor == "prev" else Q_TILT)
            ess_l.append(ess(w[elite]))
        else:
            ess_l.append(0.0)
            fallbacks += 1
    n_f = M_BUDGET - int(sum(sizes))
    out = {"q_final": q, "pilot_n": list(sizes), "hits": hits, "ess_hits": ess_l, "n_final": n_f, "levels": levels, "theta": None,
           "fallbacks": fallbacks}
    if do_final:
        est, nh1, drawn = final_stage(rng, q, n_f)
        out.update(est=est, final_hits=nh1, paths_drawn=int(sum(sizes)) + drawn)
    return out


ESTIMATORS = {"plain_tilt": run_plain_tilt, "generic_ce": run_generic_ce, "two_param_ce": run_two_param_ce,
              "multilevel_ce": run_multilevel_ce}
EVAL_CFG = {"plain_tilt": {}, "generic_ce": GENERIC_CE_CFG, "two_param_ce": TWO_PARAM_CE_CFG}


# ------------------------------------------------------------------ parallel workers (streams keyed by variant and replication only)
def _eval_chunk(args):
    variant, r0, r1 = args
    rows = []
    for rep in range(r0, r1):
        rng = np.random.default_rng(np.random.SeedSequence([EVAL_ENTROPY, VARIANT_ID[variant], rep]))
        out = ESTIMATORS[variant](rng, **EVAL_CFG[variant])
        rows.append({"est": out["est"], "hits": out["hits"], "ess_hits": out["ess_hits"], "final_hits": out["final_hits"],
                     "paths_drawn": out["paths_drawn"], "n_final": out["n_final"], "rv": relvar_fast(out["q_final"]),
                     "theta": out["theta"], "fallbacks": out["fallbacks"]})
    return variant, r0, rows


def _tune_task(args):
    """Score one configuration on the tuning seeds: the exact conditional relative variance of each replication's final proposal."""
    fam, cid, name, cfg, reps = args
    rvs, hits = np.empty(reps), []
    for rep in range(reps):
        rng = np.random.default_rng(np.random.SeedSequence([TUNE_ENTROPY, cid, rep]))
        out = ESTIMATORS[name](rng, do_final=False, **cfg)
        rvs[rep] = relvar_fast(out["q_final"])
        hits.append(out["hits"])
    return fam, cid, rvs, int(out["n_final"]), np.mean(hits, axis=0).tolist()


# ---- independent minimal re-implementation (own tilt, own sampler, scipy BFGS fit; shares only the exact model)
def _ind_setup():
    sc = model.SCENARIOS[SCENARIO]
    p, loss = model.annual_distribution(sc), model.annual_loss(sc)
    tab = model.STATES
    return dict(sc=sc, p=p, loss=loss, ct=model.CAPTAB, fst=model.target_functions(sc)[J], a=float(model.exact_targets(sc)[J]),
                lq=sc.eq_limit * (tab[:, 0] + tab[:, 1]) / 4.0, lr=sc.rain_limit * (tab[:, 2] + tab[:, 3]),
                lmax=float(model.term_losses(sc)[2].max()))


def _ind_tilt(I, target):
    p, loss = I["p"], I["loss"]

    def f(th):
        z = np.log(p) + th * (loss - loss.max())
        e = np.exp(z - z.max())
        return e / e.sum()

    lo, hi = 0.0, 1.0
    while f(hi) @ loss < target:
        hi *= 2
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(mid) @ loss < target:
            lo = mid
        else:
            hi = mid
    return f((lo + hi) / 2), (lo + hi) / 2


def _ind_draw(rng, q, n):
    c = np.cumsum(q)
    c[-1] = 1.0
    return np.minimum(np.searchsorted(c, rng.random((n, YEARS)), side="right"), 99)


def _ind_payoff_w(I, s, q):
    ct = I["ct"]
    t = ct[ct[ct[0, s[:, 0]], s[:, 1]], s[:, 2]]
    return I["fst"][t], np.prod(I["p"][s] / q[s], axis=1)


def _ind_fit2(I, s, w, th0):
    """Two-parameter CE: weighted moment matching of (L_quake, L_rain) / 10 over the weighted hit states, scipy BFGS on the dual."""
    p, phi = I["p"], np.stack([I["lq"] / 10, I["lr"] / 10], 1)
    m = sum((w[:, None] * phi[s[:, y]]).sum(0) for y in range(YEARS)) / (YEARS * w.sum())

    def dual(th):
        z = np.log(p) + phi @ th
        zm = z.max()
        lz = zm + np.log(np.exp(z - zm).sum())
        return lz - th @ m, phi.T @ np.exp(z - lz) - m

    r = minimize(dual, th0 * 10, jac=True, method="BFGS", options=dict(gtol=1e-12))
    z = np.log(p) + phi @ r.x
    q = np.exp(z - z.max())
    return q / q.sum(), r.x / 10


def _indep_chunk(args):
    kind, r0, r1, n0 = args
    I = _ind_setup()
    q_t, th_t = _ind_tilt(I, I["lmax"] / 3)
    out = []
    for r in range(r0, r1):
        rng = np.random.default_rng(np.random.SeedSequence([INDEP_ENTROPY, 0 if kind == "tilt" else 1, r]))
        if kind == "tilt":
            f, w = _ind_payoff_w(I, _ind_draw(rng, q_t, M_BUDGET), q_t)
            out.append((float((f * w).mean()), 0, 0.0, 0.0))
        else:
            s0 = _ind_draw(rng, q_t, n0)
            f0, w0 = _ind_payoff_w(I, s0, q_t)
            h = f0 > 0
            q1, th = _ind_fit2(I, s0[h], w0[h], np.array([th_t, th_t]))
            f1, w1 = _ind_payoff_w(I, _ind_draw(rng, q1, M_BUDGET - n0), q1)
            out.append((float((f1 * w1).mean()), int(h.sum()), float(th[0]), float(th[1])))
    return kind, r0, out


def _ind_exact_relvar_by_enumeration():
    """Brute-force exact relvar of the plain tilt from an explicit 10^6-path enumeration (own code, no shared helpers)."""
    I = _ind_setup()
    q_t, _ = _ind_tilt(I, I["lmax"] / 3)
    s = np.arange(100)
    A, B, C = np.meshgrid(s, s, s, indexing="ij")
    T = I["ct"][I["ct"][I["ct"][0, A], B], C]
    f = I["fst"][T]
    p3, q3 = I["p"][A] * I["p"][B] * I["p"][C], q_t[A] * q_t[B] * q_t[C]
    a_enum = float((f * p3).sum())
    return a_enum, float((f * p3 ** 2 / q3).sum() / a_enum ** 2 - 1)


def run_tasks(fn, tasks, workers):
    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            return list(ex.map(fn, tasks, chunksize=1))
    return [fn(t) for t in tasks]


# ------------------------------------------------------------------ statistics
def boot_rmse(err, rng):
    """Percentile bootstrap (95%) of the relative RMSE of the replications `err` (relative errors)."""
    n, sq = len(err), np.asarray(err) ** 2
    b = np.empty(B_BOOT)
    for s in range(0, B_BOOT, 100):
        k = min(100, B_BOOT - s)
        b[s:s + k] = np.sqrt(sq[rng.integers(0, n, size=(k, n))].mean(axis=1))
    return [float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]


def boot_ratio(err_a, err_b, rng):
    """95% bootstrap interval of rmse_a / rmse_b (the two samples are resampled independently)."""
    na, nb, sa, sb = len(err_a), len(err_b), err_a ** 2, err_b ** 2
    r = np.empty(B_BOOT)
    for s in range(0, B_BOOT, 100):
        k = min(100, B_BOOT - s)
        r[s:s + k] = np.sqrt(sa[rng.integers(0, na, size=(k, na))].mean(axis=1)) / np.sqrt(sb[rng.integers(0, nb, size=(k, nb))].mean(axis=1))
    return [float(np.percentile(r, 2.5)), float(np.percentile(r, 97.5))]


def error_metrics(est, truth, rng):
    e = np.asarray(est, dtype=float) / truth - 1.0
    ae = np.abs(e)
    return {"replications": int(len(e)), "rel_rmse": float(np.sqrt(np.mean(e ** 2))), "rel_rmse_ci95_bootstrap": boot_rmse(e, rng),
            "rel_bias": float(e.mean()), "rel_bias_se": float(e.std(ddof=1) / np.sqrt(len(e))),
            "median_abs_rel_err": float(np.median(ae)), "p95_abs_rel_err": float(np.quantile(ae, 0.95)),
            "worst_abs_rel_err": float(ae.max())}


def tuning_summary(res, grid, tilt_rmse):
    """res: list of (rvs, n_final, mean_hits) per config. Predicted RMSE = sqrt(mean exact conditional relvar / n_final)."""
    rows = []
    for (name, cfg), (rvs, nf, hits) in zip(grid, res):
        pr = float(np.sqrt(rvs.mean() / nf))
        rows.append({"cfg": {k: (list(v) if isinstance(v, tuple) else v) for k, v in cfg.items()}, "pred_rmse": pr,
                     "pred_rmse_se": float(pr * 0.5 * (rvs.std(ddof=1) / np.sqrt(len(rvs))) / rvs.mean()),
                     "mean_exact_relvar": float(rvs.mean()), "p90_exact_relvar": float(np.quantile(rvs, 0.9)),
                     "max_exact_relvar": float(rvs.max()), "n_final": nf, "mean_pilot_event_hits_per_stage": hits})
    pr = np.array([r["pred_rmse"] for r in rows])
    order = np.argsort(pr, kind="stable")
    return rows, {"n_configs": len(rows), "n_beating_plain_tilt_exact": int((pr < tilt_rmse).sum()), "pred_rmse_best": float(pr.min()),
                  "pred_rmse_median": float(np.median(pr)), "pred_rmse_p90": float(np.quantile(pr, 0.9)),
                  "pred_rmse_worst": float(pr.max()), "argmin": rows[int(order[0])], "top5": [rows[int(i)] for i in order[:5]]}


# ------------------------------------------------------------------ main
def make_meta(args, cfg):
    return {"title": "Practical cross-entropy refinement side-check: plain tilt vs one-stage CE refinements at equal sampled paths (classical)",
            "script": "analysis/ce_side_check.py", "supports": "docs/CLASSICAL_EXTENSION.md section 5.9 (CE bullet) and section 7 item 8",
            "quick_mode": bool(args.quick), "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
            "config": cfg,
            "query_accounting": "one query = one sampled 3-year path; every pilot path is counted in M (paths_drawn == M in every replication)",
            "quantum": "none: this side-check is classical; the IW-IQAE numbers of the note are ideal (noiseless) measurement-statistics emulation",
            "labels": {"practical": "uses only the model definition and the paths sampled in the run (pilot + final), with fixed constants",
                       "oracle-assisted": "uses the exact answer or the exact variances: the hyper-parameter scoring, the choice of the "
                                          "two-parameter family, q* and the best two-parameter tilt; a reference point, never a headline result"},
            "seeds": {"tuning_entropy": TUNE_ENTROPY, "evaluation_entropy": EVAL_ENTROPY, "bootstrap_entropy": BOOT_ENTROPY,
                      "independent_entropy": INDEP_ENTROPY,
                      "scheme": "numpy.random.SeedSequence([ENTROPY, variant_id | config_id | kind, replication]); tuning and evaluation "
                                "streams use different first entropies",
                      "evaluation_variant_ids": VARIANT_ID, "bootstrap_stream": "SeedSequence([BOOT_ENTROPY, k]), k = order of use"}}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--quick", action="store_true", help="tiny replication counts (smoke test); writes ce_side_check_quick.json")
    ap.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 1))
    ap.add_argument("--out-dir", default=str(OUT_DIR))
    args = ap.parse_args()
    r_eval, tune_reps, r_indep = (200, 8, 40) if args.quick else (R_EVAL, TUNE_REPS, R_INDEP)
    out_dir = Path(args.out_dir)
    if not out_dir.is_absolute():
        out_dir = REPO / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    boot_k = iter(range(10_000))
    brng = lambda: np.random.default_rng(np.random.SeedSequence([BOOT_ENTROPY, next(boot_k)]))        # noqa: E731

    # ---- evaluation (fresh seeds): plain tilt, generic CE, two-parameter CE, R_EVAL replications each
    variants = list(EVAL_CFG)
    chunk = max(1, min(CHUNK, r_eval))
    tasks = [(v, r0, min(r0 + chunk, r_eval)) for v in variants for r0 in range(0, r_eval, chunk)]
    rows = {v: [] for v in variants}
    for v, r0, part in run_tasks(_eval_chunk, tasks, args.workers):
        rows[v].extend((r0 + i, r) for i, r in enumerate(part))
    print(f"[{time.time() - t0:6.1f}s] evaluation done", flush=True)
    est = {v: np.array([r["est"] for _, r in sorted(rows[v], key=lambda x: x[0])]) for v in variants}
    err_tilt = est["plain_tilt"] / A_EXACT - 1.0
    tilt_exact_rmse = float(np.sqrt(RELVAR_TILT / M_BUDGET))
    res_tilt = error_metrics(est["plain_tilt"], A_EXACT, brng())
    plain = {"label": "practical (no pilot, no tuning of theta: the specified single-theta tilt)", "theta": THETA_TILT,
             "mean_annual_loss_under_tilt": float(Q_TILT @ LOSS), "L_max": LMAX, "exact_relvar": RELVAR_TILT, "exact_rel_rmse_at_M": tilt_exact_rmse,
             "empirical": res_tilt, "p_event_under_tilt": prob_event_under(Q_TILT), "max_weight_on_event_W": max_weight_on_event(Q_TILT),
             "mean_final_event_hits": float(np.mean([r["final_hits"] for _, r in rows["plain_tilt"]]))}
    estimators = {}
    for v in ("generic_ce", "two_param_ce"):
        rr = [r for _, r in sorted(rows[v], key=lambda x: x[0])]
        m = error_metrics(est[v], A_EXACT, brng())
        err = est[v] / A_EXACT - 1.0
        h0 = np.array([r["hits"][0] for r in rr])
        rvs = np.array([r["rv"] for r in rr])
        nf = rr[0]["n_final"]
        pilot_n = int(sum(EVAL_CFG[v].get("sizes", (EVAL_CFG[v].get("n0", 0),))))
        drawn = np.array([r["paths_drawn"] for r in rr])
        entry = {"label": "practical estimator (final-stage paths only, unbiased given the pilot); ORACLE-ASSISTED hyper-parameters",
                 "config": {k: (list(x) if isinstance(x, tuple) else x) for k, x in EVAL_CFG[v].items()},
                 "pilot_paths": pilot_n, "final_paths": int(nf), "budget_M": M_BUDGET, "paths_drawn_min": int(drawn.min()),
                 "paths_drawn_max": int(drawn.max()), "every_pilot_path_counted_in_M": bool(np.all(drawn == M_BUDGET)),
                 **m, "ratio_rmse_vs_plain_tilt_empirical": m["rel_rmse"] / res_tilt["rel_rmse"],
                 "ratio_rmse_vs_plain_tilt_empirical_ci95_bootstrap": boot_ratio(err, err_tilt, brng()),
                 "ratio_rmse_vs_plain_tilt_exact": m["rel_rmse"] / tilt_exact_rmse,
                 "mean_pilot_event_hits": float(h0.mean()), "min_pilot_event_hits": int(h0.min()), "max_pilot_event_hits": int(h0.max()),
                 "mean_ess_of_pilot_hit_weights": float(np.mean([r["ess_hits"][0] for r in rr])),
                 "fallbacks_to_tilt_total": int(sum(r["fallbacks"] for r in rr)), "mean_final_event_hits": float(np.mean([r["final_hits"] for r in rr])),
                 "rao_blackwell_rel_rmse": float(np.sqrt(rvs.mean() / nf)),
                 "rao_blackwell_rel_rmse_se": float(np.sqrt(rvs.mean() / nf) * 0.5 * rvs.std(ddof=1) / np.sqrt(len(rvs)) / rvs.mean()),
                 "mean_exact_relvar_final_proposal": float(rvs.mean()), "max_exact_relvar_final_proposal": float(rvs.max())}
        if v == "two_param_ce":
            th = np.array([r["theta"] for r in rr])
            entry.update(theta_fit_mean_quake_rain=th.mean(0).tolist(), theta_fit_sd_quake_rain=th.std(0).tolist(),
                         rain_theta_over_single_tilt_theta=float(th[:, 1].mean() / THETA_TILT),
                         quake_theta_over_single_tilt_theta=float(th[:, 0].mean() / THETA_TILT))
        estimators[v] = entry

    # ---- oracle context (exact enumeration; not practical)
    qs = ce_optimal_product()
    rv_star = relvar_fast(qs)

    def q_th(t):
        z = LOGP + t[0] * LQ + t[1] * LR
        z -= z.max()
        q = np.exp(z)
        return q / q.sum()

    r2 = minimize(lambda t: relvar_fast(q_th(t)), x0=[THETA_TILT, THETA_TILT], method="Nelder-Mead", options=dict(xatol=1e-7, fatol=1e-7))
    oracle = {"label": "oracle-assisted (exact enumeration of the event law); reference points, not bounds on practical estimators",
              "ce_optimal_product_q_star": {"exact_relvar": rv_star, "exact_rel_rmse_at_M": float(np.sqrt(rv_star / M_BUDGET)),
                                            "p_event_under_q_star": prob_event_under(qs), "max_weight_on_event_W": max_weight_on_event(qs),
                                            "top_states_a_b_r1_r2_and_q_star": [[list(map(int, STATES[i])), float(qs[i])] for i in np.argsort(-qs)[:8]]},
              "best_two_parameter_tilt": {"theta_quake_theta_rain": [float(x) for x in r2.x], "exact_relvar": float(r2.fun),
                                          "exact_rel_rmse_at_M": float(np.sqrt(r2.fun / M_BUDGET))}}
    print(f"[{time.time() - t0:6.1f}s] oracle context done", flush=True)

    # ---- tuning check on the original tuning seeds (argmin of each original grid) and the multi-level fragility breakdown
    grids = tuning_grids()
    ttasks = [(fam, cid, name, cfg, tune_reps) for fam, g in grids.items() for cid, (name, cfg) in enumerate(g)]
    tres = {fam: [None] * len(g) for fam, g in grids.items()}
    for fam, cid, rvs, nf, hits in run_tasks(_tune_task, ttasks, args.workers):
        tres[fam][cid] = (rvs, nf, hits)
    print(f"[{time.time() - t0:6.1f}s] tuning grids done", flush=True)
    fixed = {"generic_ce": GENERIC_CE_CFG, "two_param_ce": TWO_PARAM_CE_CFG}
    tuning = {"label": "oracle-assisted scoring (exact variances of the final proposals); tuning seeds only, disjoint from the evaluation seeds",
              "tuning_entropy": TUNE_ENTROPY, "replications_per_config": tune_reps,
              "plain_tilt_exact_rel_rmse_at_M": tilt_exact_rmse,
              "score": "pred_rmse = sqrt(mean over replications of exact relvar(final proposal) / n_final)"}
    for fam in ("generic_ce", "two_param_ce"):
        rows_f, summ = tuning_summary(tres[fam], grids[fam], tilt_exact_rmse)
        cfg_json = {k: (list(v) if isinstance(v, tuple) else v) for k, v in fixed[fam].items()}
        idx = [i for i, r in enumerate(rows_f) if r["cfg"] == cfg_json]
        summ["fixed_constants"] = cfg_json
        summ["fixed_constants_in_grid"] = bool(idx)
        summ["fixed_constants_pred_rmse"] = rows_f[idx[0]]["pred_rmse"] if idx else None
        summ["fixed_constants_rank_by_pred_rmse"] = (1 + int(np.sum([r["pred_rmse"] < rows_f[idx[0]]["pred_rmse"] for r in rows_f]))) if idx else None
        summ["fixed_constants_are_argmin"] = bool(idx) and rows_f[idx[0]]["pred_rmse"] == summ["pred_rmse_best"]
        tuning[fam] = summ
    rows_ml, summ_ml = tuning_summary(tres["multilevel_ce"], grids["multilevel_ce"], tilt_exact_rmse)
    by_rho = {}
    for rho in (0.05, 0.1, 0.2):
        pr = np.array([r["pred_rmse"] for r in rows_ml if r["cfg"]["rho"] == rho])
        by_rho[f"rho={rho}"] = {"n_configs": int(len(pr)), "pred_rmse_min": float(pr.min()), "pred_rmse_median": float(np.median(pr)),
                                "pred_rmse_max": float(pr.max()), "n_beating_plain_tilt_exact": int((pr < tilt_exact_rmse).sum())}
    fragility = {"label": "oracle-assisted scoring on the tuning seeds (as the tuning block); generic multi-level CE (100-state update, intermediate "
                          "event {term loss >= gamma_t}, elite fraction rho)",
                 "grid": "pilot sizes {2x2000, 2x3000, 2x4000, 2x5000, 3x2000, 3x3000} x rho {0.05, 0.1, 0.2} x lam {0.5, 0.7} x kappa {0.5, 1} x anchor {prev, tilt}",
                 "overall": {k: v for k, v in summ_ml.items() if k != "top5"}, "by_elite_fraction": by_rho,
                 "tilt_event_probability": prob_event_under(Q_TILT)}

    # ---- independent minimal re-implementation (own code; third seed family; a smaller R)
    chunk_i = max(1, min(250, r_indep))
    itasks = [(k, r0, min(r0 + chunk_i, r_indep), TWO_PARAM_CE_CFG["sizes"][0]) for k in ("tilt", "v5") for r0 in range(0, r_indep, chunk_i)]
    ires = {"tilt": [], "v5": []}
    for kind, r0, part in run_tasks(_indep_chunk, itasks, args.workers):
        ires[kind].extend((r0, p) for p in part)
    a_enum, rv_enum = _ind_exact_relvar_by_enumeration()
    I = _ind_setup()
    indep = {"label": "independent implementation: own tilt, own sampler, scipy BFGS dual fit, own brute-force enumeration; shares only jointloss.model",
             "replications": r_indep, "a_enumeration": a_enum, "a_model_exact_targets": I["a"],
             "plain_tilt_exact_relvar_by_brute_force_enumeration": rv_enum, "plain_tilt_exact_rel_rmse_at_M": float(np.sqrt(rv_enum / M_BUDGET)),
             "main_over_independent_exact_relvar": RELVAR_TILT / rv_enum}
    for kind, key in (("tilt", "plain_tilt"), ("v5", "two_param_ce_pilot_%d" % TWO_PARAM_CE_CFG["sizes"][0])):
        pl = [p for _, p in sorted(ires[kind], key=lambda x: x[0])]
        rr = np.array([p[0] for p in pl])
        e = rr / I["a"] - 1
        d = {"rel_rmse": float(np.sqrt((e ** 2).mean())), "rel_bias": float(e.mean()), "rel_bias_se": float(e.std(ddof=1) / np.sqrt(len(e))),
             "median_abs_rel_err": float(np.median(np.abs(e))), "p95_abs_rel_err": float(np.quantile(np.abs(e), 0.95)),
             "worst_abs_rel_err": float(np.abs(e).max())}
        if kind == "v5":
            d.update(mean_pilot_event_hits=float(np.mean([p[1] for p in pl])), min_pilot_event_hits=int(min(p[1] for p in pl)),
                     theta_fit_mean_quake_rain=[float(np.mean([p[2] for p in pl])), float(np.mean([p[3] for p in pl]))])
        indep[key] = d
    print(f"[{time.time() - t0:6.1f}s] independent check done", flush=True)

    cfg = {"scenario": SCENARIO, "target": model.TARGETS[J], "R_eval": r_eval, "bootstrap_draws": B_BOOT, "tuning_replications_per_config": tune_reps,
           "independent_replications": r_indep, "elite_min_hits": HMIN}
    res = {"meta": make_meta(args, cfg),
           "setting": {"scenario": SCENARIO, "target": model.TARGETS[J], "target_index": J, "years": YEARS, "budget_M": M_BUDGET,
                       "budget_M_source": V2_BUDGET_SOURCE, "a_exact": A_EXACT, "a_exact_model_solver": A_MODEL,
                       "a_enumeration_over_model_solver": A_EXACT / A_MODEL, "n_event_paths_of_10e6": int(len(EV)),
                       "tilt_rule": "q ~ p exp(theta loss), theta by bisection so that E_q[loss] = L_max / 3"},
           "hyperparameters": {"generic_ce": {k: (list(v) if isinstance(v, tuple) else v) for k, v in GENERIC_CE_CFG.items()},
                               "two_param_ce": {k: (list(v) if isinstance(v, tuple) else v) for k, v in TWO_PARAM_CE_CFG.items()},
                               "provenance": "fixed constants from the original tuning (see the comment block HYPERPARAMETERS in analysis/ce_side_check.py); "
                                             "block tuning_check re-runs the original grids on the original tuning seeds",
                               "elite_min_hits": HMIN},
           "plain_tilt": plain, "estimators": estimators, "oracle_context": oracle, "tuning_check": tuning,
           "multilevel_fragility": fragility, "independent_reimplementation": indep}
    res["meta"]["elapsed_seconds_wall"] = time.time() - t0
    path = out_dir / ("ce_side_check_quick.json" if args.quick else "ce_side_check.json")
    with open(path, "w") as f:
        json.dump(res, f, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print(f"a = {A_EXACT:.6e}  M = {M_BUDGET}  plain tilt: exact rmse {tilt_exact_rmse:.5f}, empirical {res_tilt['rel_rmse']:.5f}")
    for v, e in estimators.items():
        print(f"  {v:13s} pilot {e['pilot_paths']:6d}  rmse {e['rel_rmse']:.5f}  ci {e['rel_rmse_ci95_bootstrap'][0]:.5f}-{e['rel_rmse_ci95_bootstrap'][1]:.5f}  "
              f"bias {e['rel_bias']:+.5f} (se {e['rel_bias_se']:.5f})  hits {e['mean_pilot_event_hits']:.1f} (min {e['min_pilot_event_hits']})  "
              f"ratio {e['ratio_rmse_vs_plain_tilt_empirical']:.3f}")
    print(f"wrote {path.name}  ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
