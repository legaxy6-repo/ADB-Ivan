"""Stage 2 check: exact moments of the black-box sampler against an independent enumeration.

Supports docs/SCALING_IS.md, Section 5 ("Diagnostics and failures"), bullet "Unbiasedness": for "at least 2 exhausted" the exact first moment of the black-box sampler (BB, `jointloss/scaling_is.py`)
comes from an exact multiset enumeration of per-country atoms (`_bb_pairs_moment`) and agrees with an independent
exhaustive enumeration. The independent enumeration is a re-implementation of what a review agent ran in Stage 2 (its
scratch code was never committed); it is written here from the model constants and the written description of the
completion proposal (docs/SCALING_IS.md Section 2.3, `simulate_countries`), nothing else.

Run from the repo root:   python analysis/scaling_enumeration_check.py [--out-dir DIR]
(about 5 s on one core). Writes only <out-dir>/scaling_enumeration_check.json (default results/classical_extension;
a relative --out-dir is taken relative to the repo root). Nothing is sampled: no random numbers, no seeds, so the
output is a deterministic function of the code (only the wall-clock keys, which contain "seconds", change). Exit
code 1 if a check exceeds its tolerance (the json is written first).

What is enumerated (practical, black-box estimator BB on the primitive variables; adb-base, single regional factor;
exact moments are verification only; no queries, no quantum object, no emulation involved)
  1. Per country (type KGZ / TJK) and latent state (k, s), k = min(K, 4): every primitive configuration (own-event
     count N, the step sizes drawn until the capped total reaches 4 or D = N + k draws are used, own rain R) with its
     probability p under the nominal simulator and q under the completion proposal (zero-truncated N when k = 0; the
     D-th draw, when the cap is not yet reached, restricted to sizes >= the remaining need; R = 1 when s = 0). The
     configurations are aggregated into atoms (exhausted?, rho = q / p). Checked: q / p equals the closed form of
     rho, q has no mass on a non-exhausted configuration, p and q each sum to 1.
  2. EXHAUSTIVE route, n <= 8: for every latent state, every forced m-subset (m = n for "all exhausted", 2 for "at
     least 2") and every tuple of per-country atoms, E_q[f U] and E_q[f U^2] with U = C(n, m) / e_m(rho), the
     balance-heuristic weight without its latent factor p(l) / pi(l). The first is the probability of the target given
     l (unbiasedness, state by state), the second gives the exact second moment. No identity is used.
  3. MULTISET route, every n of the study: the same two quantities from the nominal law by multisets of atoms per
     country type, using E_q[f U^2] = E_p[f U] and q / p = e_m(rho) / C(n, m) (closed forms; "all exhausted" is a
     product over countries).
  4. Compared with the repository: `scaling_is.bb_exact_moments` (own-count enumeration for "all exhausted", the
     multiset enumeration of `_bb_pairs_moment` for "at least 2"), with the exact conditional probabilities
     `scaling_is.conditional_targets` and with the DP `scaling.targets`. The mixture weights pi(l) and the latent law
     p(l) of the design are inputs (the second moment depends on pi); the first moment does not.
The independent part (sections 1-3 of the code) imports only the raw model constants TAILS, COND, SCENARIOS from
jointloss.model, never jointloss.scaling_is, jointloss.scaling or jointloss.tilt; those are imported only in
`repository_values`. The relative variance is M2 / a^2 - 1 with a = the DP, as in analysis/benchmark_scaling_is.py.
The DP is exact up to the latent-tail cancellation of `scaling.setup` (docs/SCALING_IS.md Section 1, 4e-9 at n = 20
for "all exhausted"); the independent enumeration sums the Poisson tail directly.

Limits. The enumeration checks the estimator as specified (proposal, weights, design), exactly. It never runs
`simulate_countries` or `bb_sample`: that the sampler realises this proposal is checked statistically (the unbiasedness
test in tests/test_scaling_is.py and the replications' bias z-scores of docs/SCALING_IS.md Section 5), not here. The
exhaustive route stops at n = 8 (5^n atom tuples times C(n, 2) forced pairs; about 1 s at n = 8); larger n use the
multiset route only. The repository's own atoms carry rounding noise of about 1e-14 to 1e-13 (it keys 1 / rho by
round(., 15) and recovers Poisson masses by differencing a cumulative table), which is why the repository differs from
both independent routes by that much and the two independent routes differ from each other by about 1e-15.

Stage 3, Claude Code (Sonnet 5.5).
"""
import argparse
import itertools
import json
import math
import platform
import sys
import time
from functools import reduce
from math import comb, fsum, lgamma
from pathlib import Path

import numpy as np
import scipy

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from jointloss.model import COND, SCENARIOS, TAILS          # noqa: E402  (raw model constants only)

OUT_DIR = REPO / "results" / "classical_extension"
NS = (2, 3, 4, 5, 6, 8, 10, 12, 15, 20)                     # portfolio sizes of the study (benchmark_scaling_is.py)
TARGETS = ("at_least_2_exhausted", "all_exhausted")
N_EXHAUSTIVE_MAX = 8                                        # the exhaustive route enumerates (<= 5 atoms)^n tuples
CAP = 4
KEYS = ("KGZ", "TJK")                                       # countries alternate KGZ, TJK, KGZ, ...
LATENT = [(k, s) for k in range(CAP + 1) for s in (0, 1)]   # index 2k + s; k = 4 stands for K >= 4
NLAT = len(LATENT)
SC = SCENARIOS["adb-base"]
TOL_ENUM = 1e-12      # pass threshold: independent enumeration vs repository, relative (relative variance: absolute)
TOL_LATENT = 1e-11    # the same for the per-latent contributions: the repository's atoms key 1 / rho by round(., 15),
                      # which perturbs rho by up to ~1e-12 relative (the smallest 1 / rho is ~4e-4)
TOL_DP = 1e-8         # pass threshold vs the DP, whose latent tail carries a 4e-9 cancellation error at n = 20
TOL_ATOM = 1e-12      # pass threshold for the atom checks (q / p against its closed form, probability sums)


# =============================================================================== 1. independent model and atoms
def cp_rates(tails):
    """Compound-Poisson rates lambda_1..4 and total Lambda from the annual tail probabilities (brief, Eqs. 2-3)."""
    t1, t2, t3, t4 = tails
    p0, p1, p2, p3 = 1 - t1, t1 - t2, t2 - t3, t3 - t4
    total = -math.log(p0)
    l1 = p1 / p0
    l2 = p2 / p0 - l1 ** 2 / 2
    l3 = p3 / p0 - l1 * l2 - l1 ** 3 / 6
    l4 = total - l1 - l2 - l3
    return [l1, l2, l3, l4], total


def primitives(n, sc=SC):
    """Primitive parameters of the n-country simulator (countries cloned alternately from KGZ and TJK)."""
    rates = [cp_rates(TAILS[KEYS[i % 2]]) for i in range(n)]
    c = sc.m * fsum(COND[i % 2] * rates[i][1] for i in range(n)) / n          # shared quake rate per year
    years = sc.years
    mu = -math.log(1 - sc.q) * sc.rain_mult
    cr = sc.rain_share * mu
    return {"n": n, "lam0": years * c, "lam_own": [years * (rates[i][1] - c) for i in range(n)],
            "w": [[x / rates[i][1] for x in rates[i][0]] for i in range(n)],
            "p_shared_rain": 1 - math.exp(-years * cr), "p_own_rain": 1 - math.exp(-years * (mu - cr))}


def pois_pmf(j, lam):
    return math.exp(-lam + j * math.log(lam) - math.lgamma(j + 1))


def latent_law(P):
    """P(k, s), k = min(K, 4); the Poisson tail P(K >= 4) is summed term by term (no cancellation)."""
    pk = [pois_pmf(k, P["lam0"]) for k in range(CAP)]
    pk.append(fsum(pois_pmf(j, P["lam0"]) for j in range(CAP, 80)))
    ps = P["p_shared_rain"]
    return np.array([pk[k] * (ps if s else 1 - ps) for k, s in LATENT])


def own_count_limit(lam, tol=1e-22):
    """Largest own-event count that is enumerated: the Poisson mass beyond it is below tol."""
    j = 0
    while fsum(pois_pmf(x, lam) for x in range(j + 1, j + 60)) >= tol:
        j += 1
    return j


def country_configs(P, i, k, s):
    """Every primitive configuration of country i under the latent state (k, s).

    A configuration is (N own events; the step sizes drawn until the capped total reaches CAP or all D = N + k draws
    are used; own rain R). p is its probability under the nominal simulator, q under the completion proposal.
    need_last is the remaining need at the D-th draw when that draw is reached below the cap (0 otherwise).
    """
    lam, w, p_own = P["lam_own"][i], P["w"][i], P["p_own_rain"]
    tail = {need: fsum(w[need - 1:]) for need in range(1, CAP + 1)}          # P(X >= need)
    p_nonzero = -math.expm1(-lam)                                             # P(N >= 1)

    def rain():
        for R in (0, 1):
            p_r = p_own if R else 1 - p_own
            yield R, p_r, ((1.0 if R else 0.0) if s == 0 else p_r)          # forced to R = 1 when s = 0

    confs = []
    if k >= CAP:                                   # every country is capped by the shared events alone
        for R, p_r, q_r in rain():
            confs.append({"a": CAP, "r": int(R or s), "p": p_r, "q": q_r, "need_last": 0, "k": k, "s": s})
        return confs
    for N in range(own_count_limit(lam) + 1):
        p_n = pois_pmf(N, lam)
        q_n = (p_n / p_nonzero if N >= 1 else 0.0) if k == 0 else p_n       # zero-truncated when k = 0
        D = N + k
        paths = []

        def draw(t, total, p_path, q_path, need_last):
            if total >= CAP or t == D:
                paths.append((min(total, CAP), p_path, q_path, need_last))
                return
            need = CAP - total
            for x in range(1, CAP + 1):
                last = (t + 1 == D)                                          # the D-th draw: restricted to x >= need
                q_x = (w[x - 1] / tail[need] if x >= need else 0.0) if last else w[x - 1]
                draw(t + 1, total + x, p_path * w[x - 1], q_path * q_x, need if last else need_last)

        draw(0, 0, 1.0, 1.0, 0)
        for a, p_path, q_path, need_last in paths:
            for R, p_r, q_r in rain():
                confs.append({"a": a, "r": int(R or s), "p": p_n * p_path * p_r, "q": q_n * q_path * q_r,
                              "need_last": need_last, "k": k, "s": s})
    return confs


def rho_closed_form(P, i, c):
    """rho = q / p of an exhausted configuration, from the factors of docs/SCALING_IS.md Section 2.3."""
    if not (c["a"] == CAP and c["r"] == 1):
        return 0.0
    w = P["w"][i]
    rho = 1.0
    if c["k"] == 0:
        rho /= -math.expm1(-P["lam_own"][i])                                  # 1 / P(N >= 1)
    if c["need_last"]:
        rho /= fsum(w[c["need_last"] - 1:])                                   # 1 / P(X >= need)
    if c["s"] == 0:
        rho /= P["p_own_rain"]                                                # 1 / p_own
    return rho


def country_atoms(P, i, k, s):
    """Aggregate the configurations of country i under (k, s) into atoms of (exhausted, rho).

    Returns arrays rho, ex, P (nominal mass), Q (completion-proposal mass) and the diagnostics of the atom checks.
    """
    confs = country_configs(P, i, k, s)
    atoms, rho_dev = {}, 0.0
    for c in confs:
        exhausted = int(c["a"] == CAP and c["r"] == 1)
        rho = rho_closed_form(P, i, c)
        if c["q"] > 0 and not exhausted:
            raise AssertionError(("the completion proposal gives mass to a non-exhausted configuration", c))
        if c["p"] > 0:
            rho_dev = max(rho_dev, abs(c["q"] / c["p"] - rho) / (rho if rho > 0 else 1.0))
        atom = atoms.setdefault((exhausted, round(rho, 9)), [rho, [], []])
        atom[1].append(c["p"])
        atom[2].append(c["q"])
    return {"rho": np.array([a[0] for a in atoms.values()]),
            "ex": np.array([key[0] for key in atoms], dtype=bool),
            "P": np.array([fsum(a[1]) for a in atoms.values()]),
            "Q": np.array([fsum(a[2]) for a in atoms.values()]),
            "rho_deviation": rho_dev, "n_configurations": len(confs),
            "mass_error": max(abs(fsum(c["p"] for c in confs) - 1), abs(fsum(c["q"] for c in confs) - 1))}


def atoms_for(P):
    """Atoms of both country types (0 = KGZ, 1 = TJK) for every latent state: {(type, l): atoms}."""
    return {(t, l): country_atoms(P, t, k, s) for t in range(2) for l, (k, s) in enumerate(LATENT)}


# =============================================================================== 2. exhaustive route
def _aligned(arrays):
    """Reshape 1-d arrays so that they broadcast to the n-d grid of atom tuples (axis i = country i)."""
    n = len(arrays)
    return [a.reshape([len(a) if j == i else 1 for j in range(n)]) for i, a in enumerate(arrays)]


def exhaustive_unit_moments(n, target, atoms_by_l):
    """Per latent state: E_q[f U | l] and E_q[f U^2 | l], U = C(n, m) / e_m(rho), by enumerating every forced
    m-subset and every tuple of per-country atoms (probability: Q for the forced countries, P for the others)."""
    m = n if target == "all_exhausted" else 2
    subsets = list(itertools.combinations(range(n), m))
    C = comb(n, m)
    A1, A2 = np.zeros(NLAT), np.zeros(NLAT)
    n_support_violations = 0
    for l in range(NLAT):
        at = atoms_by_l[l]
        rho = _aligned([a["rho"] for a in at])
        n_ex = sum(_aligned([a["ex"].astype(np.int64) for a in at]))
        if m == n:
            f = n_ex == n
            e_m = reduce(np.multiply, rho)
        else:
            f = n_ex >= 2
            e_m = sum(rho[i] * rho[j] for i in range(n) for j in range(i + 1, n))
        e_m = np.broadcast_to(e_m, f.shape)
        p_nominal = reduce(np.multiply.outer, [a["P"] for a in at])
        n_support_violations += int(np.count_nonzero(f & (p_nominal > 0) & ~(e_m > 0)))   # q > 0 wherever p f > 0
        with np.errstate(divide="ignore", invalid="ignore"):
            U = np.where(f, C / e_m, 0.0)
        for F in subsets:
            prob = reduce(np.multiply.outer, [at[i]["Q"] if i in F else at[i]["P"] for i in range(n)])
            if not np.all(np.isfinite(U[prob > 0])):
                n_support_violations += 1
            A1[l] += float(np.sum(prob * f * U)) / C
            A2[l] += float(np.sum(prob * f * U ** 2)) / C
    return A1, A2, n_support_violations


# =============================================================================== 3. multiset route
def _compositions(total, parts):
    if parts == 1:
        yield (total,)
        return
    for x in range(total + 1):
        for rest in _compositions(total - x, parts - 1):
            yield (x,) + rest


def _multiset_table(atoms, count):
    """All multisets of `count` iid countries over the atoms: rows (log probability, # exhausted, sum rho, sum rho^2)."""
    P, rho, ex = atoms["P"], atoms["rho"], atoms["ex"]
    rows = []
    for comp in _compositions(count, len(P)):
        c = np.array(comp)
        if np.any((c > 0) & (P <= 0)):
            continue
        log_p = lgamma(count + 1) - sum(lgamma(x + 1) for x in c) + float(np.sum(c[c > 0] * np.log(P[c > 0])))
        rows.append((log_p, int(c[ex].sum()), float(np.sum(c * rho)), float(np.sum(c * rho ** 2))))
    return np.array(rows)


def multiset_unit_moments(n, target, atoms_by_type):
    """Per latent state: E_p[f | l] = E_q[f U | l] and E_p[f U | l] = E_q[f U^2 | l] from the nominal law.

    "all exhausted": U = 1 / prod(rho), a product over countries. "at least 2": U = C(n, 2) / e_2(rho) with
    e_2 = (S1^2 - S2) / 2, summed over multisets of atoms within each of the two country types.
    """
    A1, A2 = np.zeros(NLAT), np.zeros(NLAT)
    for l in range(NLAT):
        if target == "all_exhausted":
            tab = [atoms_by_type[(i % 2, l)] for i in range(n)]
            A1[l] = reduce(lambda x, y: x * y, (float(np.sum(a["P"][a["ex"]])) for a in tab))
            A2[l] = reduce(lambda x, y: x * y, (float(np.sum(a["P"][a["ex"]] / a["rho"][a["ex"]])) for a in tab))
            continue
        a_tab = _multiset_table(atoms_by_type[(0, l)], (n + 1) // 2)
        b_tab = _multiset_table(atoms_by_type[(1, l)], n // 2)
        prob = np.exp(a_tab[:, 0][:, None] + b_tab[:, 0][None, :])
        n_ex = a_tab[:, 1][:, None] + b_tab[:, 1][None, :]
        s1 = a_tab[:, 2][:, None] + b_tab[:, 2][None, :]
        s2 = a_tab[:, 3][:, None] + b_tab[:, 3][None, :]
        e2 = 0.5 * (s1 * s1 - s2)
        f = n_ex >= 2
        A1[l] = float(np.sum(prob[f]))
        A2[l] = comb(n, 2) * float(np.sum(prob[f] / e2[f]))
    return A1, A2


def nominal_conditionals(n, target, atoms_by_type):
    """P(target | l) from the nominal law only: Poisson-binomial of the countries' exhausted probabilities."""
    g = np.zeros(NLAT)
    for l in range(NLAT):
        pb = np.array([1.0])
        for i in range(n):
            a = atoms_by_type[(i % 2, l)]
            e = float(np.sum(a["P"][a["ex"]]))
            pb = np.convolve(pb, [1 - e, e])
        g[l] = float(pb[n]) if target == "all_exhausted" else float(pb[2:].sum())
    return g


# =============================================================================== 4. comparison with the repository
def repository_values(n, target):
    """The repository's own exact moments, design and reference values (imported here and only here)."""
    from jointloss import scaling_is as SI
    from jointloss.scaling import targets
    Pr = SI.primitives(n)
    D = SI.bb_design(n, target)
    M1_l, M2_l, _ = SI.bb_latent_moments(D)
    M1, M2 = SI.bb_exact_moments(D)
    _, g = SI.conditional_targets(n)
    return {"dp": float(targets(n)[target]), "pi": np.array(D["pi"]), "plat": np.exp(D["lp"]), "M1": M1, "M2": M2,
            "M1_l": np.array(M1_l), "M2_l": np.array(M2_l), "g": np.array(g[target]),
            "primitives": {"lam0": float(Pr["lam0"]), "pS": float(Pr["pS"]), "p_own": float(Pr["p_own"]),
                           "lam_own": [float(x) for x in Pr["lam_own"]], "w": np.array(Pr["w"])}}


def rel(x, y):
    """|x - y| / |y| (for arrays: the largest over entries; entries of y that are 0 must have x = 0 too)."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    return float(np.max(np.abs(x - y) / np.where(y != 0, np.abs(y), 1.0)))


def assemble(A1, A2, plat, pi):
    """Per-latent contributions and totals: M1 = sum p(l) A1(l), M2 = sum p(l)^2 / pi(l) A2(l)."""
    c1, c2 = plat * A1, plat ** 2 / pi * A2
    return c1, c2, float(c1.sum()), float(c2.sum())


def check_cell(n, target, P, atoms_by_type):
    t0 = time.perf_counter()
    R = repository_values(n, target)
    a, plat, pi = R["dp"], R["plat"], R["pi"]
    own_plat = latent_law(P)
    m = n if target == "all_exhausted" else 2
    g_nominal = nominal_conditionals(n, target, atoms_by_type)
    A1_ms, A2_ms = multiset_unit_moments(n, target, atoms_by_type)
    routes = {"multiset": (A1_ms, A2_ms)}
    support_violations = 0
    exhaustive_seconds = None
    if n <= N_EXHAUSTIVE_MAX:
        t1 = time.perf_counter()
        atoms_by_l = [[atoms_by_type[(i % 2, l)] for i in range(n)] for l in range(NLAT)]
        A1_ex, A2_ex, support_violations = exhaustive_unit_moments(n, target, atoms_by_l)
        exhaustive_seconds = time.perf_counter() - t1
        routes["exhaustive"] = (A1_ex, A2_ex)
    cell = {"n": n, "target": target, "forced_subset_size": m, "subsets": comb(n, m), "dp": a,
            "pi": pi.tolist(),
            "repository": {"M1": R["M1"], "M2": R["M2"], "relvar": R["M2"] / a ** 2 - 1,
                           "M1_rel_diff_vs_dp": abs(R["M1"] / a - 1)},
            "independent_target_probability": float(np.sum(own_plat * g_nominal)),
            "independent_target_probability_rel_diff_vs_dp": abs(float(np.sum(own_plat * g_nominal)) / a - 1)}
    for name, (A1, A2) in routes.items():
        c1, c2, M1, M2 = assemble(A1, A2, plat, pi)
        _, _, M1_own, _ = assemble(A1, A2, own_plat, pi)
        cell[name] = {"M1": M1, "M2": M2, "relvar": M2 / a ** 2 - 1,
                      "M1_with_independent_latent_law": M1_own,
                      "M1_rel_diff_vs_repository": abs(M1 / R["M1"] - 1),
                      "M2_rel_diff_vs_repository": abs(M2 / R["M2"] - 1),
                      "relvar_abs_diff_vs_repository": abs((M2 / a ** 2 - 1) - (R["M2"] / a ** 2 - 1)),
                      "M1_rel_diff_vs_dp": abs(M1 / a - 1),
                      "per_latent_M1_max_rel_diff_vs_repository": rel(c1, R["M1_l"]),
                      "per_latent_M2_max_rel_diff_vs_repository": rel(c2, R["M2_l"]),
                      "per_latent_P_target_max_rel_diff_vs_nominal_enumeration": rel(A1, g_nominal),
                      "per_latent_P_target_max_rel_diff_vs_conditional_dp": rel(A1, R["g"])}
    if "exhaustive" in routes:
        cell["exhaustive"]["M1_rel_diff_vs_multiset"] = abs(cell["exhaustive"]["M1"] / cell["multiset"]["M1"] - 1)
        cell["exhaustive"]["M2_rel_diff_vs_multiset"] = abs(cell["exhaustive"]["M2"] / cell["multiset"]["M2"] - 1)
        cell["exhaustive"]["per_latent_E_q_fU2_max_rel_diff_vs_multiset"] = rel(routes["exhaustive"][1], A2_ms)
        cell["exhaustive"]["support_violations"] = support_violations
        cell["exhaustive"]["per_latent_E_q_fU"] = routes["exhaustive"][0].tolist()
        cell["exhaustive"]["exhaustive_seconds"] = exhaustive_seconds
    cell["per_latent_P_target_nominal_enumeration"] = g_nominal.tolist()
    atoms = [atoms_by_type[(t, l)] for t in range(2) for l in range(NLAT)]
    pr = R["primitives"]
    cell["input_checks"] = {
        "primitives_max_rel_diff_vs_repository": max(
            rel(P["lam0"], pr["lam0"]), rel(P["p_shared_rain"], pr["pS"]), rel(P["p_own_rain"], pr["p_own"]),
            rel(P["lam_own"], pr["lam_own"]), float(np.max(np.abs(np.array(P["w"]) - pr["w"])))),
        "latent_law_max_rel_diff_vs_repository": rel(own_plat, plat),
        "rho_closed_form_max_rel_deviation": max(x["rho_deviation"] for x in atoms),
        "probability_sums_max_abs_error": max(x["mass_error"] for x in atoms),
        "max_atom_count_of_one_country_and_latent_state": max(len(x["rho"]) for x in atoms),
        "max_configuration_count_of_one_country_and_latent_state": max(x["n_configurations"] for x in atoms)}
    cell["cell_seconds"] = time.perf_counter() - t0
    return cell


def summarise(cells):
    """Largest differences over all cells, per target and route, and the pass flag."""
    out = {}
    for target in TARGETS:
        rows = [c for c in cells if c["target"] == target]
        s = {"n": [c["n"] for c in rows], "n_exhaustive": [c["n"] for c in rows if "exhaustive" in c]}
        for route in ("multiset", "exhaustive"):
            rr = [c[route] for c in rows if route in c]
            s[route] = {key: max(r[key] for r in rr) for key in (
                "M1_rel_diff_vs_repository", "M2_rel_diff_vs_repository", "relvar_abs_diff_vs_repository",
                "M1_rel_diff_vs_dp", "per_latent_M1_max_rel_diff_vs_repository",
                "per_latent_M2_max_rel_diff_vs_repository",
                "per_latent_P_target_max_rel_diff_vs_nominal_enumeration",
                "per_latent_P_target_max_rel_diff_vs_conditional_dp")}
        s["exhaustive_vs_multiset"] = {key: max(c["exhaustive"][key] for c in rows if "exhaustive" in c) for key in (
            "M1_rel_diff_vs_multiset", "M2_rel_diff_vs_multiset", "per_latent_E_q_fU2_max_rel_diff_vs_multiset")}
        s["independent_target_probability_rel_diff_vs_dp"] = max(
            c["independent_target_probability_rel_diff_vs_dp"] for c in rows)
        s["exhaustive_support_violations"] = sum(c["exhaustive"]["support_violations"] for c in rows if "exhaustive" in c)
        routes = ("multiset", "exhaustive")
        s["headline"] = {                                   # the figures that docs/SCALING_IS.md quotes
            "first_and_second_moment_max_rel_diff_vs_repository": max(
                s[r][k] for r in routes for k in ("M1_rel_diff_vs_repository", "M2_rel_diff_vs_repository")),
            "relative_variance_max_abs_diff_vs_repository": max(s[r]["relvar_abs_diff_vs_repository"] for r in routes),
            "per_latent_unbiasedness_max_rel_diff": s["exhaustive"]["per_latent_P_target_max_rel_diff_vs_nominal_enumeration"],
            "first_moment_max_rel_diff_vs_dp": max(s[r]["M1_rel_diff_vs_dp"] for r in routes)}
        out[target] = s
    allc = [c["input_checks"] for c in cells]
    out["input_checks"] = {
        "primitives_max_rel_diff_vs_repository": max(c["primitives_max_rel_diff_vs_repository"] for c in allc),
        "latent_law_max_rel_diff_vs_repository": max(c["latent_law_max_rel_diff_vs_repository"] for c in allc),
        "rho_closed_form_max_rel_deviation": max(c["rho_closed_form_max_rel_deviation"] for c in allc),
        "probability_sums_max_abs_error": max(c["probability_sums_max_abs_error"] for c in allc)}
    totals = ("M1_rel_diff_vs_repository", "M2_rel_diff_vs_repository", "relvar_abs_diff_vs_repository",
              "per_latent_P_target_max_rel_diff_vs_nominal_enumeration",
              "per_latent_P_target_max_rel_diff_vs_conditional_dp")
    per_latent = ("per_latent_M1_max_rel_diff_vs_repository", "per_latent_M2_max_rel_diff_vs_repository")
    versus_repo = [out[t][r][k] for t in TARGETS for r in ("multiset", "exhaustive") for k in totals]
    versus_repo += [v for t in TARGETS for v in out[t]["exhaustive_vs_multiset"].values()]
    versus_repo_latent = [out[t][r][k] for t in TARGETS for r in ("multiset", "exhaustive") for k in per_latent]
    versus_dp = [out[t][r]["M1_rel_diff_vs_dp"] for t in TARGETS for r in ("multiset", "exhaustive")]
    versus_dp += [out[t]["independent_target_probability_rel_diff_vs_dp"] for t in TARGETS]
    atom_checks = [out["input_checks"][k] for k in ("primitives_max_rel_diff_vs_repository",
                                                    "latent_law_max_rel_diff_vs_repository",
                                                    "rho_closed_form_max_rel_deviation",
                                                    "probability_sums_max_abs_error")]
    out["pass"] = bool(max(versus_repo) <= TOL_ENUM and max(versus_repo_latent) <= TOL_LATENT
                       and max(versus_dp) <= TOL_DP and max(atom_checks) <= TOL_ATOM
                       and all(out[t]["exhaustive_support_violations"] == 0 for t in TARGETS))
    out["largest_difference_enumeration_vs_repository"] = float(max(versus_repo))
    out["largest_difference_per_latent_vs_repository"] = float(max(versus_repo_latent))
    out["largest_difference_vs_dp"] = float(max(versus_dp))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out-dir", default=str(OUT_DIR),
                    help="output folder (default results/classical_extension; relative paths are taken from the repo root)")
    args = ap.parse_args()
    out_dir = Path(args.out_dir)
    out_dir = out_dir if out_dir.is_absolute() else REPO / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    cells = []
    for n in NS:
        P = primitives(n)
        atoms_by_type = atoms_for(P)
        for target in TARGETS:
            cell = check_cell(n, target, P, atoms_by_type)
            cells.append(cell)
            ex = cell.get("exhaustive")
            print(f"n={n:2d} {target:21s} relvar repo {cell['repository']['relvar']:.6f}  "
                  f"multiset {cell['multiset']['relvar']:.6f}" + (f"  exhaustive {ex['relvar']:.6f}" if ex else "")
                  + f"   M1 rel diff multiset {cell['multiset']['M1_rel_diff_vs_repository']:.1e}"
                  + (f", exhaustive {ex['M1_rel_diff_vs_repository']:.1e}" if ex else "")
                  + f";  M2 rel diff multiset {cell['multiset']['M2_rel_diff_vs_repository']:.1e}"
                  + (f", exhaustive {ex['M2_rel_diff_vs_repository']:.1e}" if ex else ""), flush=True)
    summary = summarise(cells)
    res = {
        "meta": {
            "title": "Black-box sampler (BB): exact moments of the repository against an independent enumeration",
            "script": "analysis/scaling_enumeration_check.py", "generated_with": "Claude Code (Sonnet 5.5, Stage 3)",
            "supports": "docs/SCALING_IS.md, Section 5 (Diagnostics and failures), bullet Unbiasedness",
            "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
            "random_streams": "none: exact enumeration, no random numbers, no seeds",
            "scenario": "adb-base", "years": SC.years, "cap": CAP, "ns": list(NS), "targets": list(TARGETS),
            "exhaustive_route_max_n": N_EXHAUSTIVE_MAX,
            "latent_states": [list(x) for x in LATENT], "latent_index": "2 * k + s, k = min(K, 4)",
            "tolerances": {"enumeration_vs_repository": TOL_ENUM, "per_latent_vs_repository": TOL_LATENT,
                           "vs_dp": TOL_DP, "atom_checks": TOL_ATOM},
            "routes": {
                "exhaustive": "every latent state, every forced m-subset, every tuple of per-country atoms; "
                              "E_q[f U] and E_q[f U^2] with U = C(n, m) / e_m(rho); no identity used",
                "multiset": "nominal law, multisets of atoms per country type; E_q[f U] = E_p[f], "
                            "E_q[f U^2] = E_p[f U]",
                "repository": "jointloss.scaling_is.bb_exact_moments (own-count enumeration for all_exhausted, "
                              "_bb_pairs_moment for at_least_2_exhausted)"},
            "moments": "M1 = E_q[f w] and M2 = E_q[f w^2] of one query's contribution; M1 equals the target "
                       "probability when the estimator is unbiased; w = p(l) / pi(l) * C(n, m) / e_m(rho)",
            "relvar": "M2 / a^2 - 1 with a = jointloss.scaling.targets(n) (the DP), as in benchmark_scaling_is.py",
            "design_input": "pi(l) and p(l) of the repository's design (scaling_is.bb_design) are inputs: M2 depends "
                            "on pi; M1 does not (M1_with_independent_latent_law uses the independent p(l))",
            "glossary": {
                "U": "C(n, m) / e_m(rho), the balance-heuristic weight without its latent factor: w = p(l) / pi(l) * U",
                "per_latent_E_q_fU": "E_q[f U | l] by the exhaustive route; unbiasedness state by state means that it "
                                     "equals P(target | l)",
                "per_latent_P_target_nominal_enumeration": "P(target | l) from the independent nominal enumeration "
                                                           "(Poisson-binomial of the atoms' exhausted probabilities)",
                "independent_target_probability": "sum over l of the independent p(l) P(target | l)",
                "per_latent_*_vs_repository": "largest relative difference over the 10 latent states of the "
                                             "contributions p(l) A1(l) (M1) and p(l)^2 / pi(l) A2(l) (M2)",
                "summary.*.headline": "the figures that docs/SCALING_IS.md Section 5 quotes"},
            "labels": {"estimator": "BB: practical, black-box at the primitive level (scaling_is.METHODS)",
                       "this_check": "exact moments by enumeration: verification only, structure-aware, no sampling, "
                                     "no query count, no quantum emulation"},
            "elapsed_seconds_wall": time.perf_counter() - t0},
        "summary": summary,
        "cells": cells}
    with open(out_dir / "scaling_enumeration_check.json", "w") as f:
        json.dump(res, f, indent=1)
    print(f"wrote {out_dir / 'scaling_enumeration_check.json'}  ({time.perf_counter() - t0:.1f} s)  "
          f"pass = {summary['pass']}  largest difference enumeration vs repository "
          f"{summary['largest_difference_enumeration_vs_repository']:.1e} (per latent state "
          f"{summary['largest_difference_per_latent_vs_repository']:.1e}), vs DP {summary['largest_difference_vs_dp']:.1e}")
    if not summary["pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
