"""Stage 1 verification: independent re-derivation of the exact importance-sampling quantities, and an independent plain Monte Carlo.

Supports docs/CLASSICAL_EXTENSION.md (Stage 1); a port, written with Claude Code (Sonnet 5.5, Stage 3), of a separate agent's scratch code: section 6 (Verification), bullet "Independent re-derivation"
(the agreement of the independently enumerated quantities with `tilt.py` / the benchmark, the theta optimum, and the plain Monte Carlo of
2.4e7 paths per cell with its z-scores), and section 7, item 8 (the 2.4e7-path plain Monte Carlo as a number without a committed source).
Not covered, as in the original re-derivation: the per-peril tilt and the scrambled-Sobol estimator (they were added afterwards).

Run from the repo root:
    python analysis/independent_exact_check.py --workers 8      full run (enumeration + comparison + Monte Carlo): about 30-40 s with 8 workers
                                                                (up to 50 s on a busy machine), about 4 min with --workers 1; the Monte Carlo is
                                                                about 90% of it; the json does not depend on --workers
    python analysis/independent_exact_check.py --quick          smoke test (Monte Carlo with 3 x 2e5 paths per cell), about 10 s, writes *_quick.json
    python analysis/independent_exact_check.py --no-mc          enumeration and comparison only (5-10 s with 8 workers)
Writes ONLY into --out-dir (default results/classical_extension, relative paths are resolved against the repo root):
independent_exact_check.json. It reads, but never writes, results/classical_extension/tilt_benchmark.json, and it never runs run_*.py.
No network, no dependence on anything outside the repository. Wall-clock values are stored under keys containing "seconds"; the Monte Carlo phase
has its own entry (meta.elapsed_seconds_monte_carlo_phase).

What it does
  1. ENUMERATION (VERIFICATION label: it enumerates all 10^6 three-year paths, needs the exact answer and is not an estimator). For the five ADB
     scenarios, with its own code, from the model definition only (no tilt.py): a = P(both bonds exhausted), the large-deviation theta, the exact
     one-sample relative variance, the largest weight W and the amplitude gain sqrt(1/W) of the brief's, the loss^2, the single-theta tilt and the
     cross-entropy proposals, the closed forms of W, the delta-snapped (delta = 0.25) W / gain / register bits, the variance-optimal theta of the
     tilt family (stationarity condition), and, on adb-base, the four secondary targets. The enumeration code is a port of the code of the
     separate agent that wrote it without access to jointloss/tilt.py (its scratch script was never committed). It imports jointloss.model
     only (scenario definition, annual pmf and loss, CAPTAB for a cross-check) and a run-time guard fails the run if jointloss.tilt,
     .weighted, .qae, .baselines or .scaling_is has been imported while it runs.
  2. COMPARISON (afterwards, in fresh processes): the same quantities computed with jointloss.tilt / jointloss.weighted.encode /
     jointloss.model.exact_targets, and read from the committed results/classical_extension/tilt_benchmark.json; maximum relative difference
     per class of quantity (the variance-optimal theta is compared with the benchmark's `theta_scan.optimal_theta` only; the repo has no
     closed form for it, so the repo's exact variance is evaluated at the independent optimum instead).
  3. MONTE CARLO (PRACTICAL label: classical importance sampling with i.i.d. uniforms, one query = one sampled 3-year path; ideal classical
     arithmetic, no quantum emulation). Own inverse-CDF sampler and own decode-based payoff (no CAPTAB), R = 12 replicates of n = 2e6 paths =
     2.4e7 paths per cell. z = (mean estimate - a) / (a sqrt(relvar_exact / N)) with the EXACT variance of the enumeration; under unbiasedness
     z ~ N(0, 1). Cells: the doc's cells (target 4, brief and tilt, five scenarios) plus extension cells (target 4 with loss^2, and the four
     secondary targets on adb-base with the brief, loss^2 and tilt proposals), each reported separately. Pre-registered pass rule (fixed
     before the first run): max |z| < 3.5 and chi-square p-value of sum z^2 (df = number of cells) > 0.01, per family. No claim about
     "|z| < 1" is built in: the number of cells with |z| > 1 is reported next to its expectation under unbiasedness.

Seeds: numpy SeedSequence([MC_ENTROPY, scenario_index, SEC_MC, target, proposal_index]); the enumeration is deterministic.
Proposal labels: brief, loss2, tilt = practical (model definition only); ce = oracle-assisted (uses the exact conditional law of the event; a
reference point, never a result of a practical method).

Rounding note. tilt.py computes a = P[ev] @ f[ev] with a BLAS dot product of about 5e5 terms, whose last digits depend on the BLAS thread count,
and every exact variance inherits it. The independent code sums with math.fsum (exactly rounded). One BLAS thread is forced here (environment
variables set before numpy is imported) so that the digits of a fresh tilt.py run are reproducible; on one thread tilt.py's own dot product is
off by up to the value stored in comparison.headline.repo_blas_ddot_for_a_max_rel_diff_vs_exactly_rounded_sum, which is why the comparison with
the committed benchmark (comparison.headline.max_rel_diff_vs_json_...) is tighter than the comparison with a fresh one-thread run
(comparison.headline.max_rel_diff_vs_repo_...). Both are reported. Wall-clock entries ("*seconds*") are the only values that change between runs.
"""
import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"

import argparse                                                              # noqa: E402
import json                                                                  # noqa: E402
import math                                                                  # noqa: E402
import platform                                                              # noqa: E402
import sys                                                                   # noqa: E402
import time                                                                  # noqa: E402
from concurrent.futures import ProcessPoolExecutor                           # noqa: E402
from pathlib import Path                                                     # noqa: E402

import numpy as np                                                           # noqa: E402
import scipy                                                                 # noqa: E402
from scipy.optimize import brentq, minimize_scalar                           # noqa: E402
from scipy.stats import chi2, norm                                           # noqa: E402

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from jointloss import model                                                  # noqa: E402  (model definition only)

DELTA = 0.25                         # log-weight grid of the weighted oracle (jointloss/weighted.py)
YEARS = 3
PRIMARY = 4                          # both_exhausted_prob
SECONDARY = (0, 1, 2, 3)             # secondary targets, adb-base only
PROPS = ("brief", "loss2", "tilt")   # practical proposals; "ce" (oracle-assisted) is added for the primary target
NAMES = list(model.SCENARIOS)
BENCH_PATH = REPO / "results" / "classical_extension" / "tilt_benchmark.json"
OUT_DIR = "results/classical_extension"
FORBIDDEN = ("jointloss.tilt", "jointloss.weighted", "jointloss.qae", "jointloss.baselines", "jointloss.scaling_is")

MC_ENTROPY, SEC_MC = 7310625, 31     # fixed before the first run and never changed afterwards
MC_PROPS = ("brief", "tilt", "loss2")            # position = seed index (loss2 appended last)
MC_R, MC_N = 12, 2_000_000                       # replicates x paths = 2.4e7 paths per cell
Z_MAX, P_MIN = 3.5, 0.01                         # pre-registered pass rule per family of cells

IDX = np.arange(100)
QA, QB, QR1, QR2 = IDX // 20, (IDX // 4) % 5, (IDX // 2) % 2, IDX % 2   # own decode of the flat state ((a*5+b)*2+r1)*2+r2


def fsum(x):
    return math.fsum(np.asarray(x, dtype=float).ravel().tolist())


def reldiff(x, ref):
    return abs(x - ref) / abs(ref)


def guard():
    bad = [m for m in FORBIDDEN if m in sys.modules]
    if bad:
        raise AssertionError(f"the independent code must not run with {bad} imported")


# ------------------------------------------------------------------ independent code: payoffs, proposals, path enumeration
def payoff(sc, j, A, B, R1, R2):
    """Payoff of target j from the (uncapped) component sums: quake quarter steps of country 1 (A) and 2 (B), rain triggers R1, R2.

    Own decode, no CAPTAB: the term state is the componentwise cap (4, 4, 1, 1) of the three-year sums; L1, L2 are the country losses.
    """
    a, b, r1, r2 = np.minimum(A, 4), np.minimum(B, 4), np.minimum(R1, 1), np.minimum(R2, 1)
    L1 = sc.eq_limit * a / 4 + sc.rain_limit * r1
    L2 = sc.eq_limit * b / 4 + sc.rain_limit * r2
    L = L1 + L2
    if j == 0:
        return L
    if j == 1:
        return ((L1 > 0) & (L2 > 0)).astype(float)
    if j == 2:
        return (L > sc.T + 1e-9).astype(float)
    if j == 3:
        return np.maximum(L - sc.T, 0.0)
    if j == 4:
        return ((a == 4) & (r1 == 1) & (b == 4) & (r2 == 1)).astype(float)
    raise ValueError(j)


def component_sums():
    """(100, 100, 100) arrays of the three-year sums of each annual component; axis order = (year 1, year 2, year 3)."""
    return tuple(X[:, None, None] + X[None, :, None] + X[None, None, :] for X in (QA, QB, QR1, QR2))


def captab_tensor():
    """Repo's term-state index of every path (cross-check of the own decode only)."""
    CT = model.CAPTAB
    T2 = CT[CT[0, :][:, None], IDX[None, :]]
    return CT[T2[:, :, None], IDX[None, None, :]]


def q_mix(p, loss, power):
    """Brief's proposal (power 1) and the v2 loss^2 proposal (power 2): q = 0.5 p + 0.5 normalise(p loss^power)."""
    t = p * loss ** power
    return 0.5 * p + 0.5 * t / t.sum()


def tilt_q(p, loss, theta):
    """q = p exp(theta loss) / Z_q with the maximum loss subtracted; returns (q, ln Z), Z = sum p exp(theta loss)."""
    m = loss.max()
    u = p * np.exp(theta * (loss - m))
    S = u.sum()
    return u / S, theta * m + math.log(S)


def solve_theta(p, loss, target, iters=300):
    """Bisection for E_q[loss] = target (E_q[loss] is increasing in theta)."""
    def mean(th):
        return float(tilt_q(p, loss, th)[0] @ loss)
    assert mean(0.0) < target
    lo, hi = 0.0, 1.0
    while mean(hi) < target:
        hi *= 2.0
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        if mean(mid) < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def snap(p, q, delta=DELTA):
    """Grid snapping of the log-weight ln p - ln q (weighted oracle): returns the snapped proposal, the integer grid array and the register bits."""
    ell = np.log(p) - np.log(q)
    lo = np.floor(ell.min() / delta) * delta
    u = np.round((ell - lo) / delta).astype(int)
    qs = p * np.exp(-(u * delta + lo))
    qs = qs / qs.sum()
    return qs, u, int(np.ceil(np.log2(3 * u.max() + 1)))


def decode(s):
    return [int(QA[s]), int(QB[s]), int(QR1[s]), int(QR2[s])]


class Support:
    """Paths where the payoff (scaled to maximum 1) is positive; f = 0 elsewhere contributes nothing to any moment used here."""

    def __init__(self, p, f3):
        self.i, self.j, self.k = np.nonzero(f3 > 0)
        self.f = f3[self.i, self.j, self.k]
        self.pp = p[self.i] * p[self.j] * p[self.k]
        self.a = fsum(self.pp * self.f)
        self.n = int(self.f.size)

    def weights(self, p, q):
        r = p / q
        return r[self.i] * r[self.j] * r[self.k]

    def relvar(self, p, q):
        return float(np.sum(self.pp * self.f * self.f * self.weights(p, q))) / self.a ** 2 - 1.0

    def stats(self, p, q):
        w = self.weights(p, q)
        fw = self.f * w
        relvar = float(np.sum(self.pp * self.f * fw)) / self.a ** 2 - 1.0                  # E_p[f^2 w] / a^2 - 1
        qq = q[self.i] * q[self.j] * q[self.k]
        relvar_q = float(np.sum(qq * fw * fw)) / self.a ** 2 - 1.0                          # E_q[(f w)^2] / a^2 - 1
        k = int(np.argmax(fw))
        W = float(fw[k])
        arg = [int(self.i[k]), int(self.j[k]), int(self.k[k])]
        return {"relvar": relvar, "relvar_via_q_second_moment": relvar_q, "W": W, "gain": math.sqrt(1.0 / W),
                "argmax_path_decoded_abr1r2": [decode(s) for s in arg], "hit_prob_under_q": float(np.sum(qq)),
                "q_sum_err": float(q.sum() - 1.0), "q_min": float(q.min())}


def independent_scenario(name):
    """Enumeration of all 10^6 paths for one scenario: returns {"table": flat quantities, ...diagnostics}."""
    t0 = time.perf_counter()
    guard()
    sc = model.SCENARIOS[name]
    p = model.annual_distribution(sc)
    loss = model.annual_loss(sc)
    out = {"scenario": name, "years": int(sc.years)}
    tab = {}
    out["model_checks"] = {
        "p_sum_minus_1": float(p.sum() - 1.0), "p_min": float(p.min()),
        "state_decode_equals_model_STATES": bool(np.array_equal(np.stack([QA, QB, QR1, QR2], axis=1), model.STATES)),
        "annual_loss_decode_max_abs_diff": float(np.abs(sc.eq_limit * (QA + QB) / 4 + sc.rain_limit * (QR1 + QR2) - loss).max())}
    Lmax = 2.0 * (sc.eq_limit + sc.rain_limit)                    # both countries fully exhausted
    out["Lmax"] = Lmax
    out["model_checks"]["Lmax_equals_model_term_loss_max"] = bool(Lmax == float(model.term_losses(sc)[2].max()))

    # ---- payoffs (own decode) and their supports; cross-check of the decode against the repo's CAPTAB-based payoff
    A, B, R1, R2 = component_sums()
    F = model.target_functions(sc)
    T3 = captab_tensor()
    exact_t = model.exact_targets(sc)
    targets = (PRIMARY,) + (SECONDARY if name == "adb-base" else ())
    sup, scale = {}, {}
    out["targets"] = {}
    for j in targets:
        f3 = payoff(sc, j, A, B, R1, R2)
        scale[j] = float(f3.max())
        sup[j] = Support(p, f3 / scale[j])
        a_j = sup[j].a * scale[j]
        out["targets"][str(j)] = {"name": model.TARGETS[j], "scale": scale[j], "a": a_j, "n_support_paths": sup[j].n,
                                  "a_vs_model_exact_targets_rel_diff": reldiff(a_j, float(exact_t[j])),
                                  "payoff_decode_vs_captab_max_abs_diff": float(np.abs(f3 - F[j][T3]).max())}
        tab[f"t{j}.a"] = a_j
    ev = sup[PRIMARY]
    out["event_mask_equals_captab_event"] = bool(np.array_equal(payoff(sc, PRIMARY, A, B, R1, R2) > 0, F[PRIMARY][T3] > 0))

    # ---- proposals from the definitions
    theta = solve_theta(p, loss, Lmax / YEARS)
    q_t, ln_z = tilt_q(p, loss, theta)
    q_t_mean = float(q_t @ loss)
    props = {"brief": q_mix(p, loss, 1), "loss2": q_mix(p, loss, 2), "tilt": q_t}
    f4 = np.zeros((100, 100, 100))
    f4[ev.i, ev.j, ev.k] = ev.f
    pf = p[:, None, None] * p[None, :, None] * p[None, None, :] * f4
    marg = [pf.sum(axis=(1, 2)) / ev.a, pf.sum(axis=(0, 2)) / ev.a, pf.sum(axis=(0, 1)) / ev.a]
    props["ce"] = (marg[0] + marg[1] + marg[2]) / 3.0                                   # cross-entropy-optimal product proposal (ORACLE)
    out["theta"] = {"theta": theta, "mean_loss_under_tilt": q_t_mean, "mean_loss_target": Lmax / YEARS,
                    "mean_loss_abs_err": abs(q_t_mean - Lmax / YEARS), "E_p_loss": float(p @ loss)}
    out["ce"] = {"marginals_sum": [float(m.sum()) for m in marg],
                 "marginal_year_max_abs_diff": float(max(np.abs(marg[0] - marg[1]).max(), np.abs(marg[0] - marg[2]).max())),
                 "n_zero_states_in_qstar": int(np.sum(props["ce"] == 0))}
    tab["t4.theta"] = theta

    # ---- exact statistics of the estimator, primary target, four proposals
    out["proposals_labels"] = {"brief": "practical", "loss2": "practical", "tilt": "practical",
                               "ce": "oracle-assisted (cross-entropy-optimal product proposal; a reference point, not a bound)"}
    st = {k: ev.stats(p, q) for k, q in props.items()}
    out["stats_t4"] = st
    out["proposal_q"] = {k: q.tolist() for k, q in props.items()}
    for k in props:
        tab[f"t4.{k}.relvar"], tab[f"t4.{k}.W"], tab[f"t4.{k}.gain"] = st[k]["relvar"], st[k]["W"], st[k]["gain"]
    out["relvar_two_formulas_max_rel_diff"] = max(reldiff(s["relvar_via_q_second_moment"], s["relvar"]) for s in st.values())

    # ---- closed forms of W
    Zd = float(np.sum(p * np.exp(theta * loss)))
    W_closed = Zd ** YEARS * math.exp(-theta * Lmax)
    W_closed_stable = math.exp(YEARS * ln_z - theta * Lmax)
    S_ev = loss[ev.i] + loss[ev.j] + loss[ev.k]                  # uncapped summed annual loss of every event path
    E_loss = float(p @ loss)
    W_brief_closed = 8.0 * E_loss / (E_loss + Lmax)              # p/q = 2E/(E + loss); maximum at (Lmax, 0, 0)
    out["closed_forms"] = {
        "W_tilt_Z3_exp_minus_theta_Lmax": W_closed, "W_tilt_stable_log_form": W_closed_stable,
        "W_tilt_closed_vs_enumerated_rel_diff": reldiff(W_closed, st["tilt"]["W"]),
        "W_tilt_closed_stable_vs_enumerated_rel_diff": reldiff(W_closed_stable, st["tilt"]["W"]),
        "W_brief_8E_over_E_plus_Lmax": W_brief_closed, "W_brief_closed_vs_enumerated_rel_diff": reldiff(W_brief_closed, st["brief"]["W"]),
        "min_event_summed_uncapped_loss": float(S_ev.min()), "n_event_paths_at_min": int(np.sum(np.abs(S_ev - S_ev.min()) < 1e-9)),
        "min_event_summed_loss_equals_Lmax": bool(abs(float(S_ev.min()) - Lmax) < 1e-9), "theta_nonnegative": bool(theta >= 0)}
    tab["t4.tilt.W_closed"] = W_closed

    # ---- grid-snapped proposals (delta = 0.25)
    out["snapped"], snapped_u = {}, {}
    for k in PROPS:
        qs, u, bits = snap(p, props[k])
        s = ev.stats(p, qs)
        out["snapped"][k] = {"relvar": s["relvar"], "W": s["W"], "gain": s["gain"], "register_bits": bits, "u_max": int(u.max()),
                             "u_min": int(u.min()), "q_sum_err": s["q_sum_err"], "hit_prob_under_q": s["hit_prob_under_q"],
                             "argmax_path_decoded_abr1r2": s["argmax_path_decoded_abr1r2"]}
        tab[f"t4.{k}.snapped.W"], tab[f"t4.{k}.snapped.gain"] = s["W"], s["gain"]
        tab[f"t4.{k}.snapped.L_bits"], tab[f"t4.{k}.snapped.relvar"] = bits, s["relvar"]
        snapped_u[k] = u.tolist()
    out["snapped_u"] = snapped_u

    # ---- variance-optimal theta of the tilt family (ORACLE diagnostic: exact variance)
    def f_th(th):
        return ev.relvar(p, tilt_q(p, loss, th)[0])

    def grad(th):
        """d/dtheta ln E_p[f^2 w] = 3 E_q[loss] - E_pi[S], pi ~ p f exp(-theta S) on the event (f^2 = f for an indicator)."""
        wgt = ev.pp * ev.f * np.exp(-th * (S_ev - S_ev.min()))
        return 3.0 * float(tilt_q(p, loss, th)[0] @ loss) - float((wgt * S_ev).sum() / wgt.sum())

    th_root = brentq(grad, 1e-4, 0.5, xtol=1e-14)
    ref = minimize_scalar(f_th, bounds=(0.5 * theta, 2.0 * theta), method="bounded", options={"xatol": 1e-12})
    wgt_rule = ev.pp * ev.f * np.exp(-theta * (S_ev - S_ev.min()))
    rv_root = f_th(th_root)
    out["theta_optimum"] = {
        "label": "ORACLE diagnostic (exact variance)", "stationarity_root": th_root, "relvar_at_root": rv_root,
        "bounded_minimiser_theta": float(ref.x), "bounded_minimiser_relvar": float(ref.fun),
        "root_vs_bounded_minimiser_rel_diff": reldiff(float(ref.x), th_root), "rule_theta": theta,
        "rule_relvar_over_optimal_minus_1": st["tilt"]["relvar"] / rv_root - 1.0, "optimal_over_rule_theta": th_root / theta,
        "E_pi_S_at_rule_theta": float((wgt_rule * S_ev).sum() / wgt_rule.sum())}
    tab["t4.theta_opt"], tab["t4.tilt.relvar_opt"] = th_root, rv_root

    # ---- secondary targets (adb-base): brief, loss^2, tilt
    out["secondary"] = {}
    for j in SECONDARY if name == "adb-base" else ():
        sj = {k: sup[j].stats(p, props[k]) for k in PROPS}
        out["secondary"][str(j)] = sj
        for k in PROPS:
            tab[f"t{j}.{k}.relvar"], tab[f"t{j}.{k}.W"], tab[f"t{j}.{k}.gain"] = sj[k]["relvar"], sj[k]["W"], sj[k]["gain"]

    out["table"] = tab
    out["mc_inputs"] = {str(j): {"scale": scale[j], "a": sup[j].a,
                                 "relvar": {k: (st[k]["relvar"] if j == PRIMARY else out["secondary"][str(j)][k]["relvar"])
                                            for k in (props if j == PRIMARY else PROPS)}} for j in targets}
    out["jointloss_tilt_imported_during_enumeration"] = "jointloss.tilt" in sys.modules
    guard()
    out["seconds_enumeration"] = time.perf_counter() - t0
    return out


# ------------------------------------------------------------------ independent plain Monte Carlo
def mc_cell(task):
    """R replicates of n i.i.d. paths from q^(x)3 (own inverse-CDF sampler, own payoff decode); z-score of the pooled mean against the exact variance.

    The payoff is scaled to maximum 1 (`payoff_scale`), so `a` in the result is the exact target divided by `payoff_scale`; z does not depend on the scale.
    """
    t0 = time.perf_counter()
    guard()
    sc = model.SCENARIOS[task["scenario"]]
    j, R, n = task["target"], task["R"], task["n"]
    p = model.annual_distribution(sc)
    q = np.asarray(task["q"])
    r = p / q
    cdf = np.cumsum(q)
    cdf = cdf / cdf[-1]
    rng = np.random.default_rng(np.random.SeedSequence(task["seed"]))
    a, relvar, scale = task["a"], task["relvar"], task["scale"]          # a: exact target of the payoff scaled to maximum 1
    est, var_hat, hit = [], [], []
    for _ in range(R):
        s = np.minimum(np.searchsorted(cdf, rng.random((n, YEARS)), side="right"), len(cdf) - 1)
        f = payoff(sc, j, QA[s].sum(1), QB[s].sum(1), QR1[s].sum(1), QR2[s].sum(1)) / scale
        x = f * r[s].prod(axis=1)
        est.append(float(x.mean()))
        var_hat.append(float(x.var(ddof=1)) / a ** 2)
        hit.append(float((f > 0).mean()))
    se_rep = a * math.sqrt(relvar / n)
    z_rep = [(e - a) / se_rep for e in est]
    z = (float(np.mean(est)) - a) / (a * math.sqrt(relvar / (R * n)))     # = sum(z_rep) / sqrt(R)
    return {"scenario": task["scenario"], "target": j, "proposal": task["proposal"], "family": task["family"], "R": R, "n_per_replicate": n,
            "paths": R * n, "payoff_scale": scale, "a": a, "relvar_exact": relvar, "relative_standard_error": math.sqrt(relvar / (R * n)),
            "estimate_over_a": float(np.mean(est)) / a, "z": z, "z_replicates": z_rep, "z_replicates_sd": float(np.std(z_rep, ddof=1)),
            "relvar_hat_over_exact": float(np.mean(var_hat)) / relvar, "hit_rate_under_q": float(np.mean(hit)),
            "seed": task["seed"], "seconds_cell": time.perf_counter() - t0}


def mc_tasks(ind, R, n):
    tasks = []
    for si, name in enumerate(NAMES):
        r = ind[name]
        cells = [(PRIMARY, "brief", "doc"), (PRIMARY, "tilt", "doc"), (PRIMARY, "loss2", "extension")]
        if name == "adb-base":
            cells += [(j, k, "extension") for j in SECONDARY for k in ("brief", "tilt", "loss2")]
        for j, prop, fam in cells:
            mi = r["mc_inputs"][str(j)]
            tasks.append({"scenario": name, "target": j, "proposal": prop, "family": fam, "q": r["proposal_q"][prop], "a": mi["a"],
                          "relvar": mi["relvar"][prop], "scale": mi["scale"], "R": R, "n": n,
                          "seed": [MC_ENTROPY, si, SEC_MC, j, MC_PROPS.index(prop)]})
    return tasks


def mc_summary(cells):
    out = {}
    for fam in ("doc", "extension", "all"):
        c = [x for x in cells if fam == "all" or x["family"] == fam]
        if not c:
            continue
        z = np.array([x["z"] for x in c])
        s2 = float((z ** 2).sum())
        zmax = float(np.abs(z).max())
        k = int(np.argmax(np.abs(z)))
        p_chi = float(chi2.sf(s2, len(z)))
        p_max = float(1.0 - (1.0 - 2.0 * norm.sf(zmax)) ** len(z))              # P(max |z| >= observed | unbiased), independent cells
        out[fam] = {"cells": len(z), "paths_per_cell": c[0]["paths"], "max_abs_z": zmax,
                    "max_abs_z_cell": f"{c[k]['scenario']}|target {c[k]['target']}|{c[k]['proposal']}",
                    "n_abs_z_gt_1": int((np.abs(z) > 1).sum()), "n_abs_z_gt_1_expected_if_unbiased": 0.3173 * len(z),
                    "n_abs_z_gt_2": int((np.abs(z) > 2).sum()), "n_abs_z_gt_2_expected_if_unbiased": 0.0455 * len(z),
                    "n_abs_z_gt_3": int((np.abs(z) > 3).sum()), "sum_z2": s2, "chi2_df": len(z), "chi2_p_value": p_chi,
                    "p_value_of_max_abs_z": p_max, "mean_z": float(z.mean()), "z_of_the_mean_of_cells": float(z.sum() / math.sqrt(len(z))),
                    "mean_replicate_z_sd": float(np.mean([x["z_replicates_sd"] for x in c])),
                    "pass_rule": f"max |z| < {Z_MAX} and chi-square p > {P_MIN}",
                    "no_bias_detected": bool(zmax < Z_MAX and p_chi > P_MIN)}
    return out


# ------------------------------------------------------------------ comparison: repo helpers and the committed benchmark json
def repo_scenario(args):
    """The same flat table computed with jointloss.tilt / weighted.encode / model.exact_targets (comparison phase only)."""
    name, theta_opt = args
    t0 = time.perf_counter()
    from jointloss import tilt as T
    from jointloss.qae import path_payoffs, term_path_distribution
    from jointloss.weighted import brief_proposal, encode
    sc = model.SCENARIOS[name]
    p = model.annual_distribution(sc)
    F = model.target_functions(sc)
    # rounding of the repo's own dot product for a = P[ev] @ f[ev] (BLAS ddot of ~5e5 terms; depends on the BLAS thread count) against an exactly rounded sum
    f4, P = path_payoffs(F)[PRIMARY], term_path_distribution(p)
    ev = f4 > 0
    prods = P[ev] * f4[ev]
    a_fsum = math.fsum(prods.tolist())
    dot = {"a_blas_ddot_vs_exactly_rounded_sum_rel_diff": reldiff(float(P[ev] @ f4[ev]), a_fsum),
           "a_numpy_pairwise_sum_vs_exactly_rounded_sum_rel_diff": reldiff(float(np.sum(prods)), a_fsum)}
    q_t, theta = T.exp_tilt_proposal(sc, p)
    q = {"brief": brief_proposal(sc, p), "loss2": brief_proposal(sc, p, power=2), "tilt": q_t, "ce": T.oracle_ce_product_proposal(sc, PRIMARY, p, F)}
    tab = {"t4.theta": theta, "t4.tilt.W_closed": T.tilt_W_closed_form(sc, p, theta), "t4.a@exact_targets": float(model.exact_targets(sc)[PRIMARY])}
    for k, qk in q.items():
        s = T.exact_is_stats(sc, qk, PRIMARY, p, F)
        tab["t4.a"] = s["a"]
        tab[f"t4.{k}.relvar"], tab[f"t4.{k}.W"], tab[f"t4.{k}.gain"] = s["relvar"], s["W"], s["gain"]
    snapped_u, snapped_bias = {}, {}
    for k in PROPS:
        e = encode(sc, PRIMARY, q[k], DELTA, p, F)
        tab[f"t4.{k}.snapped.W"], tab[f"t4.{k}.snapped.gain"], tab[f"t4.{k}.snapped.L_bits"] = e["W"], e["gain"], e["L_bits"]
        tab[f"t4.{k}.snapped.relvar"] = T.exact_relvar(sc, e["q"], PRIMARY, p, F)
        snapped_u[k], snapped_bias[k] = e["u"].tolist(), e["bias_rel"]
    tab["t4.tilt.relvar_opt"] = T.exact_relvar(sc, T.exp_tilt_proposal(sc, p, theta=theta_opt)[0], PRIMARY, p, F)   # repo variance at the independent optimum
    if name == "adb-base":
        for j in SECONDARY:
            for k in PROPS:
                s = T.exact_is_stats(sc, q[k], j, p, F)
                tab[f"t{j}.a"] = s["a"]
                tab[f"t{j}.{k}.relvar"], tab[f"t{j}.{k}.W"], tab[f"t{j}.{k}.gain"] = s["relvar"], s["W"], s["gain"]
    return {"scenario": name, "table": tab, "q": {k: v.tolist() for k, v in q.items()}, "snapped_u": snapped_u,
            "encode_bias_rel": snapped_bias, "dot_product_rounding": dot, "seconds_repo": time.perf_counter() - t0}


def json_table(bench, name):
    """The same flat table read from the committed tilt_benchmark.json."""
    ex = bench["scenarios"][name]["exact"]
    pr = ex["proposals"]
    tab = {"t4.a": pr["brief"]["a"], "t4.a@a_exact": ex["a_exact"], "t4.theta": ex["theta"], "t4.tilt.W_closed": ex["W_tilt_closed_form"],
           "t4.theta_opt": ex["theta_scan"]["optimal_theta"], "t4.tilt.relvar_opt": ex["theta_scan"]["optimal_relvar"]}
    for k, kj in (("brief", "brief"), ("loss2", "loss2"), ("tilt", "tilt"), ("ce", "oracle_ce")):
        tab[f"t4.{k}.relvar"], tab[f"t4.{k}.W"], tab[f"t4.{k}.gain"] = pr[kj]["relvar"], pr[kj]["W"], pr[kj]["gain"]
    for k in PROPS:
        s = ex["snapped"][f"{k}@delta={DELTA}"]
        tab[f"t4.{k}.snapped.W"], tab[f"t4.{k}.snapped.gain"], tab[f"t4.{k}.snapped.L_bits"] = s["W"], s["gain"], s["L_bits"]
        tab[f"t4.{k}.snapped.relvar"] = s["relvar_snapped_proposal"]
    if name == "adb-base":
        for j in SECONDARY:
            e = bench["extra_targets_adb_base"]["targets"][model.TARGETS[j]]["exact"]
            tab[f"t{j}.a"] = e["brief"]["a"]
            for k in PROPS:
                tab[f"t{j}.{k}.relvar"], tab[f"t{j}.{k}.W"], tab[f"t{j}.{k}.gain"] = e[k]["relvar"], e[k]["W"], e[k]["gain"]
    return tab


ALIAS = {"t4.a@exact_targets": "t4.a", "t4.a@a_exact": "t4.a"}          # reference keys that map onto an independent key


def compare(ind_tab, ref_tab):
    """Relative differences ref vs independent for every key of the reference table that the independent table has."""
    rows = {}
    for key, ref in ref_tab.items():
        ik = ALIAS.get(key, key)
        if ik not in ind_tab:
            continue
        x = ind_tab[ik]
        d = (0.0 if int(x) == int(ref) else 1.0) if key.endswith("L_bits") else reldiff(float(x), float(ref))
        rows[key] = {"independent": x, "reference": ref, "rel_diff": d}
    return rows


def classify(key):
    """(scope, class) of a table key, e.g. 't4.brief.snapped.W' -> ('primary', 'snapped_W'); scope is 'secondary' for targets 0-3."""
    t, rest = key.split(".", 1)
    parts = rest.split("@")[0].split(".")
    if parts[0] in PROPS + ("ce",) and len(parts) > 1:
        parts = parts[1:]
    return ("primary" if t == "t4" else "secondary"), "_".join(parts)


def class_maxima(rows_by_scenario):
    """Maximum relative difference per (scope, class) over all scenarios and proposals, with the place where it occurs."""
    best = {}
    for name, rows in rows_by_scenario.items():
        for key, r in rows.items():
            c = "|".join(classify(key))
            b = best.setdefault(c, {"max_rel_diff": -1.0, "where": "", "n_values": 0})
            b["n_values"] += 1
            if r["rel_diff"] > b["max_rel_diff"]:
                b["max_rel_diff"], b["where"] = r["rel_diff"], f"{name} {key}"
    return dict(sorted(best.items()))


# ------------------------------------------------------------------ driver
def run_map(fn, tasks, workers, label, t0):
    out = []
    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            for r in ex.map(fn, tasks):
                out.append(r)
    else:
        for t in tasks:
            out.append(fn(t))
    print(f"[{time.time() - t0:7.1f}s] done {label} ({len(tasks)} tasks)", flush=True)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--quick", action="store_true", help="Monte Carlo with 3 x 2e5 paths per cell (smoke test); writes independent_exact_check_quick.json")
    ap.add_argument("--no-mc", action="store_true", help="skip the Monte Carlo (enumeration and comparison only)")
    ap.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 1))
    ap.add_argument("--out-dir", default=OUT_DIR, help="relative paths are resolved against the repository root")
    args = ap.parse_args()
    out_dir = Path(args.out_dir)
    out_dir = out_dir if out_dir.is_absolute() else REPO / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = "independent_exact_check_quick" if args.quick else "independent_exact_check"
    R, n = (3, 200_000) if args.quick else (MC_R, MC_N)
    t0 = time.time()

    # phase 1: independent enumeration (no jointloss.tilt / weighted / qae / baselines anywhere in this phase), then the independent Monte Carlo
    ind_list = run_map(independent_scenario, NAMES, min(args.workers, len(NAMES)), "independent enumeration", t0)
    ind = {r["scenario"]: r for r in ind_list}
    t_enum = time.time() - t0
    cells = []
    if not args.no_mc:
        cells = run_map(mc_cell, mc_tasks(ind, R, n), args.workers, "independent Monte Carlo", t0)
    t_mc = time.time() - t0 - t_enum
    guard()                                                       # the main process has still not imported any repo helper

    # phase 2: comparison with the repo (fresh processes, imports jointloss.tilt) and with the committed benchmark json
    repo_list = run_map(repo_scenario, [(nm, ind[nm]["table"]["t4.theta_opt"]) for nm in NAMES], min(args.workers, len(NAMES)), "repo helpers", t0)
    repo = {r["scenario"]: r for r in repo_list}
    bench = json.load(open(BENCH_PATH))
    rows_repo = {nm: compare(ind[nm]["table"], repo[nm]["table"]) for nm in NAMES}
    rows_json = {nm: compare(ind[nm]["table"], json_table(bench, nm)) for nm in NAMES}
    # theta optimum: only the benchmark has an independent minimiser; the repo's variance is evaluated at the independent optimum
    skip = lambda rows: {nm: {k: v for k, v in r.items() if "theta_opt" not in k and "relvar_opt" not in k} for nm, r in rows.items()}
    cm_repo, cm_json = class_maxima(skip(rows_repo)), class_maxima(skip(rows_json))
    allv = [v["max_rel_diff"] for v in list(cm_repo.values()) + list(cm_json.values())]
    rows_repo_json = {nm: compare(repo[nm]["table"], json_table(bench, nm)) for nm in NAMES}        # fresh tilt.py vs the committed benchmark
    cm_repo_json = class_maxima(skip(rows_repo_json))
    th_rows = {nm: {k: rows_json[nm][k] for k in ("t4.theta_opt", "t4.tilt.relvar_opt")} for nm in NAMES}
    u_equal = {nm: {k: bool(repo[nm]["snapped_u"][k] == ind[nm]["snapped_u"][k]) for k in PROPS} for nm in NAMES}
    q_diff = {nm: {k: float(max(reldiff(a, b) for a, b in zip(ind[nm]["proposal_q"][k], repo[nm]["q"][k]))) for k in repo[nm]["q"]} for nm in NAMES}
    th_json = [th_rows[nm]["t4.theta_opt"]["rel_diff"] for nm in NAMES]
    th_boot = [reldiff(ind[nm]["theta_optimum"]["bounded_minimiser_theta"], bench["scenarios"][nm]["exact"]["theta_scan"]["optimal_theta"]) for nm in NAMES]
    comparison = {
        "note": "relative difference |independent - reference| / |reference|; L_bits is compared as an integer (0 = equal). Reference = jointloss.tilt / "
                "weighted.encode / model.exact_targets run now ('repo'), or the committed results/classical_extension/tilt_benchmark.json ('json').",
        "headline": {"max_rel_diff_vs_repo_excluding_theta_optimum": max(v["max_rel_diff"] for v in cm_repo.values()),
                     "max_rel_diff_vs_json_excluding_theta_optimum": max(v["max_rel_diff"] for v in cm_json.values()),
                     "max_rel_diff_overall_excluding_theta_optimum": max(allv),
                     "max_rel_diff_fresh_repo_run_vs_json_excluding_theta_optimum": max(v["max_rel_diff"] for v in cm_repo_json.values()),
                     "repo_blas_ddot_for_a_max_rel_diff_vs_exactly_rounded_sum": max(r["dot_product_rounding"]["a_blas_ddot_vs_exactly_rounded_sum_rel_diff"] for r in repo.values()),
                     "theta_optimum_max_rel_diff_vs_json_stationarity_root": max(th_json),
                     "theta_optimum_max_rel_diff_vs_json_bounded_minimiser": max(th_boot),
                     "register_bits_all_equal": bool(all(r["rel_diff"] == 0.0 for rows in (rows_repo, rows_json) for nm in NAMES for k, r in rows[nm].items() if k.endswith("L_bits"))),
                     "snapped_grid_integers_identical_to_repo": bool(all(all(v.values()) for v in u_equal.values())),
                     "values_compared_vs_repo": sum(len(r) for r in rows_repo.values()), "values_compared_vs_json": sum(len(r) for r in rows_json.values())},
        "max_by_class_vs_repo": cm_repo, "max_by_class_vs_json": cm_json, "max_by_class_fresh_repo_run_vs_json": cm_repo_json,
        "repo_dot_product_rounding": {nm: repo[nm]["dot_product_rounding"] for nm in NAMES},
        "theta_optimum_vs_json": {nm: {"independent_stationarity_root": ind[nm]["table"]["t4.theta_opt"],
                                       "independent_bounded_minimiser": ind[nm]["theta_optimum"]["bounded_minimiser_theta"],
                                       "benchmark_optimal_theta": bench["scenarios"][nm]["exact"]["theta_scan"]["optimal_theta"],
                                       "rel_diff_root": th_json[i], "rel_diff_bounded_minimiser": th_boot[i],
                                       "rel_diff_relvar_at_optimum_vs_benchmark": th_rows[nm]["t4.tilt.relvar_opt"]["rel_diff"],
                                       "rel_diff_repo_variance_at_independent_optimum": rows_repo[nm]["t4.tilt.relvar_opt"]["rel_diff"]}
                                 for i, nm in enumerate(NAMES)},
        "snapped_grid_integers_identical_to_repo": u_equal, "proposal_q_max_rel_diff_vs_repo": q_diff,
        "encode_bias_rel_repo_max_abs": max(abs(b) for r in repo.values() for b in r["encode_bias_rel"].values()),
        "rows_vs_repo": rows_repo, "rows_vs_json": rows_json}

    internal = {
        "note": "checks inside the independent enumeration (no repo helper involved except the model definition and the CAPTAB cross-check)",
        "a_vs_model_exact_targets_max_rel_diff": max(t["a_vs_model_exact_targets_rel_diff"] for nm in NAMES for t in ind[nm]["targets"].values()),
        "W_tilt_closed_form_vs_enumerated_max_rel_diff": max(ind[nm]["closed_forms"]["W_tilt_closed_vs_enumerated_rel_diff"] for nm in NAMES),
        "W_tilt_closed_form_stable_vs_enumerated_max_rel_diff": max(ind[nm]["closed_forms"]["W_tilt_closed_stable_vs_enumerated_rel_diff"] for nm in NAMES),
        "W_brief_closed_form_vs_enumerated_max_rel_diff": max(ind[nm]["closed_forms"]["W_brief_closed_vs_enumerated_rel_diff"] for nm in NAMES),
        "relvar_two_formulas_max_rel_diff": max(ind[nm]["relvar_two_formulas_max_rel_diff"] for nm in NAMES),
        "payoff_decode_vs_captab_max_abs_diff": max(t["payoff_decode_vs_captab_max_abs_diff"] for nm in NAMES for t in ind[nm]["targets"].values()),
        "event_mask_equals_captab_event_all_scenarios": all(ind[nm]["event_mask_equals_captab_event"] for nm in NAMES),
        "state_decode_equals_model_STATES_all_scenarios": all(ind[nm]["model_checks"]["state_decode_equals_model_STATES"] for nm in NAMES),
        "annual_loss_decode_max_abs_diff": max(ind[nm]["model_checks"]["annual_loss_decode_max_abs_diff"] for nm in NAMES),
        "Lmax_equals_model_term_loss_max_all_scenarios": all(ind[nm]["model_checks"]["Lmax_equals_model_term_loss_max"] for nm in NAMES),
        "min_event_summed_loss_equals_Lmax_all_scenarios": all(ind[nm]["closed_forms"]["min_event_summed_loss_equals_Lmax"] for nm in NAMES),
        "theta_mean_loss_max_abs_err": max(ind[nm]["theta"]["mean_loss_abs_err"] for nm in NAMES),
        "n_event_paths": {nm: ind[nm]["targets"]["4"]["n_support_paths"] for nm in NAMES},
        "jointloss_tilt_imported_during_enumeration_any": any(ind[nm]["jointloss_tilt_imported_during_enumeration"] for nm in NAMES)}

    res = {
        "meta": {
            "title": "Independent exact re-derivation (enumeration of all 10^6 paths) and independent plain Monte Carlo of the importance-sampling quantities",
            "script": "analysis/independent_exact_check.py", "quick_mode": bool(args.quick), "python": platform.python_version(),
            "numpy": np.__version__, "scipy": scipy.__version__,
            "supports": "docs/CLASSICAL_EXTENSION.md section 6 (Independent re-derivation) and section 7 item 8",
            "reference_files": ["results/classical_extension/tilt_benchmark.json"],
            "benchmark_json_commit": bench["meta"]["git"]["commit"],
            "independence": "the enumeration and the Monte Carlo run before jointloss.tilt / .weighted / .qae / .baselines / .scaling_is are imported and "
                            "assert it (guard); they use jointloss.model (definition, annual pmf and loss) only; the comparison runs afterwards in fresh processes",
            "labels": {"VERIFICATION": "enumerates all 10^6 paths; needs the exact answer; not an estimator",
                       "practical": "classical importance sampling with i.i.d. uniforms, model definition only; one query = one sampled 3-year path",
                       "oracle-assisted": "ce: uses the exact conditional law of the event; a reference point, never a result of a practical method"},
            "ideal_emulation": "no quantum emulation is involved; W and the gain sqrt(1/W) are the amplitude-encoding quantities of the ideal weighted oracle",
            "config": {"delta": DELTA, "years": YEARS, "mc_replicates": R, "mc_paths_per_replicate": n, "mc_paths_per_cell": R * n,
                       "mc_skipped": bool(args.no_mc), "mc_pass_rule": f"max |z| < {Z_MAX} and chi-square p > {P_MIN} (per family of cells)"},
            "seeds": {"mc_entropy": MC_ENTROPY, "scheme": "numpy.random.SeedSequence([MC_ENTROPY, scenario_index, SEC_MC, target, proposal_index])",
                      "SEC_MC": SEC_MC, "proposal_index": {k: i for i, k in enumerate(MC_PROPS)}, "scenario_index": {nm: i for i, nm in enumerate(NAMES)},
                      "enumeration": "deterministic (no random numbers)"},
            "elapsed_seconds_enumeration_phase": t_enum, "elapsed_seconds_monte_carlo_phase": t_mc,
            "elapsed_seconds_wall": time.time() - t0},
        "internal_checks": internal,
        "independent": {nm: {k: v for k, v in ind[nm].items() if k not in ("proposal_q", "mc_inputs", "snapped_u")} for nm in NAMES},
        "comparison": comparison,
        "monte_carlo": ({"skipped": True} if args.no_mc else {"summary": mc_summary(cells), "cells": cells}),
    }
    res["meta"]["elapsed_seconds_wall"] = time.time() - t0
    with open(out_dir / f"{stem}.json", "w") as f:
        json.dump(res, f, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    h = comparison["headline"]
    print(f"max rel diff vs repo {h['max_rel_diff_vs_repo_excluding_theta_optimum']:.2e}, vs json {h['max_rel_diff_vs_json_excluding_theta_optimum']:.2e}, "
          f"theta optimum vs json {h['theta_optimum_max_rel_diff_vs_json_stationarity_root']:.2e}")
    if not args.no_mc:
        for fam, s in res["monte_carlo"]["summary"].items():
            print(f"MC {fam}: cells {s['cells']}, max |z| {s['max_abs_z']:.2f} ({s['max_abs_z_cell']}), |z|>1: {s['n_abs_z_gt_1']} "
                  f"(expected {s['n_abs_z_gt_1_expected_if_unbiased']:.1f}), chi2 p {s['chi2_p_value']:.3f}, no bias detected: {s['no_bias_detected']}")
    print(f"wrote {out_dir / (stem + '.json')} ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
