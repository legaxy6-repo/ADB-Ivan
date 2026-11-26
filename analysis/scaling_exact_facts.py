"""Stage 3: exact facts of the Stage 2 model that docs/SCALING_IS.md quotes, with a committed printout (no sampling, fast).

Run from the repo root:   python analysis/scaling_exact_facts.py [--out-dir DIR]      (about 1 second, one core)
Reads results/classical_extension/scaling_is.json (the committed Stage 2 results, always from the repository, whatever
--out-dir is); writes results/classical_extension/scaling_exact_facts.json (by default).
Seeds: none. No random numbers are drawn, there is no sampling and nothing quantum: every number is an exact property of
the model (jointloss/scaling.py) or of the black-box design BB (jointloss/scaling_is.py: practical, primitive level),
computed from that committed code, which is imported unmodified. The comparisons with scaling.setup's conditional laws are
verification only (structure-aware); no design uses them. Two kinds of number are read from scaling_is.json instead of
being computed: the effect of the cancellation error on P(all 20 exhausted), and the exact shares of the latent states (both
are also explained or recomputed here as a cross-check).

Supports docs/SCALING_IS.md (sections):
  Sec. 1, 2.4  "scaling.setup computes P(K >= 4) as 1 - sum pK[:4], which carries a 3.3e-7 relative cancellation error
               (K >= 4 has probability 2.6e-10). The effect on P(all 20 exhausted) is 4e-9 relative."
               -> "cancellation_pK4": pK[4] of scaling.setup against the Poisson tail in 60-digit arithmetic (decimal
               module, independent of numpy); the 4e-9 is the committed exact_first_moment_rel_err of scaling_is.json.
  Sec. 2.3     "the crude per-country quake law [of the black-box design, loss target] is a one-event truncation of
               P(a_i | K), within 0.004 of it in total variation."
               -> "crude_quake_law_tv": TV = 1/2 sum |q0 csd(k) + (1 - q0) csd(k + 1) - P(a_i | K = k)| for both country
               types and k = 0..4, tied to bb_design by rebuilding its loss-target scores from the same crude law.
  Sec. 2.3     "the spread of P_w(X >= need) across earlier draws ... a per-country factor of 1.02-1.3 that compounds over n
               countries for 'all exhausted': the exact relvar is 0.43 at n = 2 and 25.8 at n = 20."
               -> "per_country_factor" (q2 / q1^2 of scaling_is._bb_country_moments) and "relvar_all_exhausted" (the exact
               relvar of BB, its effective per-country factor (1 + relvar)^(1/n), and the exact split of 1 + relvar into
               the two sources the text names).
  Sec. 2.5, 5  "latent states of probability 6e-7 (two shared events plus shared rain) and 2e-9 (three)", "1.3e-4 (one
               shared event plus shared rain, dominant for n <= 6)".
               -> "latent_state_probabilities" (pK[k] pS from scaling.setup) and "dominant_latent_state" (exact share of
               each latent state in P(all n exhausted), from scaling_is.json and recomputed by BB's own enumeration).
Scope: adb-base, 3-year term, one regional factor, countries cloned alternately from KGZ and TJK, n on the Stage 2 grid
(meta.ns of scaling_is.json). Query counts and quantum emulation do not enter. "headline" repeats, without new
computation, the numbers the doc quotes.

This work was done with Claude Code (Sonnet 5.5, Stage 3).
"""
import argparse
import json
import math
import sys
import time
from decimal import Decimal, localcontext
from pathlib import Path

import numpy as np
import scipy
from scipy.stats import norm

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from jointloss import scaling_is as SI                                              # noqa: E402
from jointloss.scaling import CAP, KEYS, capped_sum_of_draws, setup, targets        # noqa: E402

COMMITTED = REPO / "results" / "classical_extension"            # where the committed scaling_is.json is read from
DIGITS = 60                                                      # decimal precision of the independent tail check
KS = list(range(CAP + 1))                                        # k shared events; k = 4 stands for K >= 4
LABEL = [f"K{'>=4' if k == CAP else k},S{s}" for k, s in SI.LATENT]   # the latent labels of scaling_is.json


def _f(x):
    return float(x)


# ---------------------------------------------------------------------------------------- (1) crude quake law
def crude_law(P, i, k):
    """BB's crude per-country quake law for the loss target (the loss branch of scaling_is.bb_design): at most one own
    event, i.e. no own event (probability q0) gives k shared steps, otherwise exactly one own event gives k + 1 steps."""
    wi = np.concatenate([[0.0], P["w"][i]])
    q0 = math.exp(-P["lam_own"][i])
    return q0 * capped_sum_of_draws(k, wi) + (1 - q0) * capped_sum_of_draws(k + 1, wi)


def loss_scores_from_crude_laws(P, n):
    """The loss-target score h(l) of bb_design rebuilt from crude_law: normal approximation of the summed loss.
    It must equal bb_design(n, 'loss_exceed_T')['h_crude']; that is what ties crude_law to the design."""
    Lq = P["eq_step"] * np.arange(CAP + 1)
    h = np.zeros(SI.NLAT)
    for l, (k, s) in enumerate(SI.LATENT):
        pr = 1.0 if s else P["p_own"]
        mu = var = 0.0
        for i in range(n):
            la = crude_law(P, i, k)
            mu += la @ Lq + P["rain_amt"] * pr
            var += la @ Lq ** 2 - (la @ Lq) ** 2 + P["rain_amt"] ** 2 * pr * (1 - pr)
        h[l] = float(norm.sf((P["T"] - mu) / math.sqrt(var))) if var > 0 else float(mu > P["T"])
    return h


def crude_quake_law_tv(ns):
    by_n, tie = {}, {}
    for n in ns:
        P, S = SI.primitives(n), setup(n)
        by_n[str(n)] = {KEYS[t]: [0.5 * _f(np.abs(crude_law(P, t, k) - S["a_given_K"][t][k]).sum()) for k in KS]
                        for t in (0, 1)}
        h_design = SI.bb_design(n, "loss_exceed_T")["h_crude"]
        tie[str(n)] = _f(np.max(np.abs(loss_scores_from_crude_laws(P, n) - h_design) / np.maximum(np.abs(h_design), 1e-300)))
    cells = [(by_n[str(n)][KEYS[t]][k], n, KEYS[t], k) for n in ns for t in (0, 1) for k in KS]
    top = max(cells, key=lambda c: (c[0], -c[1]))
    best = {typ: max((c for c in cells if c[2] == typ), key=lambda c: (c[0], -c[1])) for typ in KEYS}
    return {
        "definition": "TV = 1/2 sum_a |la(a) - P(a_i = a | K = k)| over a = 0..4 (a = 4 is the cap); la = q0 csd(k) + (1 - q0) "
                      "csd(k + 1) with q0 = exp(-lam_own_i) and csd = scaling.capped_sum_of_draws; P(a_i | K = k) = "
                      "scaling.setup(n)['a_given_K'][i][k]; k = 4 means K >= 4",
        "k_values": KS, "country_types": list(KEYS),
        "tv_by_n": by_n,
        "max_over_n_types_k": {"value": _f(top[0]), "country_type": top[2], "k": top[3],
                               "n_values_within_1e-6_relative": [c[1] for c in cells if c[2:] == top[2:] and c[0] >= top[0] * (1 - 1e-6)]},
        "max_by_country_type": {typ: {"value": _f(c[0]), "k": c[3]} for typ, c in best.items()},
        "max_by_k_over_n_and_types": [_f(max(c[0] for c in cells if c[3] == k)) for k in KS],
        "max_for_k_at_least_3": _f(max(c[0] for c in cells if c[3] >= 3)),
        "note_k_at_least_3": "zero in exact arithmetic: with k >= 3 shared steps (each >= 1) a single own event already reaches "
                             "the cap, so la and P(a_i | K) coincide; the value above is floating-point rounding",
        "tie_to_bb_design_max_rel_diff_of_loss_scores": {"by_n": tie, "max": max(tie.values())},
    }


# ---------------------------------------------------------------------------------------- (2) per-country factor
def per_country_factor(ns):
    """q2 / q1^2 of scaling_is._bb_country_moments: q1 = E_p[1{exhausted}], q2 = E_p[1{exhausted} / rho] of one country
    under mechanism (k, s); 1 / rho is the likelihood ratio of the completion proposal."""
    n0 = ns[0]
    f, detail, q1_vs_setup = {}, {}, 0.0
    for n in ns:
        P, S = SI.primitives(n), setup(n)
        f[n] = {}
        for t in (0, 1):
            f[n][t] = {}
            for k in KS:
                for s in (0, 1):
                    q1, q2 = SI._bb_country_moments(P, t, k, s)
                    f[n][t][(k, s)] = q2 / q1 ** 2
                    if n == n0:
                        detail[(t, k, s)] = (_f(q1), _f(q2))
                    exact = S["a_given_K"][t][k][CAP] * (1.0 if s else S["p_own_rain"])      # P(a_i = 4 | K = k) P(r_i | s)
                    q1_vs_setup = max(q1_vs_setup, abs(q1 / exact - 1.0))
    # extremes over (n, type, k < 4) at s = 1 (the factor does not depend on s: checked below); smallest n among ties
    cells = [(f[n][t][(k, 1)], n, KEYS[t], k) for n in ns for t in (0, 1) for k in KS if k < CAP]
    lo, hi = min(cells, key=lambda c: (c[0], c[1])), max(cells, key=lambda c: (c[0], -c[1]))
    first = [c for c in cells if c[1] == n0]
    lo1, hi1 = min(first, key=lambda c: (c[0], c[1])), max(first, key=lambda c: (c[0], -c[1]))
    spread = max(max(f[n][t][(k, s)] for n in ns) / min(f[n][t][(k, s)] for n in ns) - 1.0
                 for t in (0, 1) for k in KS for s in (0, 1))
    return {
        "definition": "factor(k, s, type) = q2 / q1^2, q1 = E_p[1{E_i}], q2 = E_p[1{E_i} / rho_i] under mechanism (k, s), by "
                      "enumeration over the own-event count (scaling_is._bb_country_moments); rho_i is the per-country "
                      "likelihood ratio of the completion proposal, 0 when country i is not exhausted",
        "k_values": KS, "country_types": list(KEYS),
        f"detail_n{n0}": {KEYS[t]: {f"S{s}": {"q1": [detail[(t, k, s)][0] for k in KS], "q2": [detail[(t, k, s)][1] for k in KS],
                                              "q2_over_q1_squared": [_f(f[n0][t][(k, s)]) for k in KS]} for s in (0, 1)}
                          for t in (0, 1)},
        "factor_S1_by_n": {str(n): {KEYS[t]: [_f(f[n][t][(k, 1)]) for k in KS] for t in (0, 1)} for n in ns},
        f"range_k0_to_k3_n{n0}": {"min": {"value": _f(lo1[0]), "country_type": lo1[2], "k": lo1[3]},
                                  "max": {"value": _f(hi1[0]), "country_type": hi1[2], "k": hi1[3]}},
        "range_k0_to_k3_all_n": {"min": {"value": _f(lo[0]), "n": lo[1], "country_type": lo[2], "k": lo[3]},
                                 "max": {"value": _f(hi[0]), "n": hi[1], "country_type": hi[2], "k": hi[3]}},
        "max_relative_spread_over_n_of_any_factor": _f(spread),
        "k4_max_abs_deviation_from_1": _f(max(abs(f[n][t][(CAP, s)] - 1.0) for n in ns for t in (0, 1) for s in (0, 1))),
        "max_abs_difference_between_S0_and_S1": _f(max(abs(f[n][t][(k, 0)] - f[n][t][(k, 1)])
                                                       for n in ns for t in (0, 1) for k in KS)),
        "q1_vs_scaling_setup_max_rel_diff": _f(q1_vs_setup),
    }, f


def relvar_all_exhausted(ns, src, f):
    """Exact relative variance of BB on P(all n exhausted), recomputed (as analysis/benchmark_scaling_is.py does) and read
    from scaling_is.json, with the exact identity 1 + relvar = sum_l share_l^2 / pi_l * prod_i f_i(l): mismatch between
    the design weights pi and the exact shares (set f = 1), and the per-country factors (set pi = share). Not additive."""
    out, diff, split_err = {}, 0.0, 0.0
    for n in ns:
        D = SI.bb_design(n, "all_exhausted")
        M1v, M2v, _ = SI.bb_latent_moments(D)
        a = targets(n)["all_exhausted"]
        relvar = float(M2v.sum() / a ** 2 - 1)
        committed = src["results"][str(n)]["all_exhausted"]["classical"]["BB"]["exact_relvar"]
        diff = max(diff, abs(relvar / committed - 1.0))
        share, pi = M1v / M1v.sum(), D["pi"]
        n_kgz, n_tjk = (n + 1) // 2, n // 2                                # country i is KGZ for even i, TJK for odd i
        F = np.array([f[n][0][(k, s)] ** n_kgz * f[n][1][(k, s)] ** n_tjk for k, s in SI.LATENT])
        total = float(np.sum(share ** 2 / pi * F) - 1.0)
        split_err = max(split_err, abs(total / (M2v.sum() / M1v.sum() ** 2 - 1.0) - 1.0))
        out[str(n)] = {"relvar_recomputed": relvar, "relvar_in_scaling_is_json": committed,
                       "effective_factor_per_country": float((1.0 + committed) ** (1.0 / n)),
                       "relvar_from_per_country_factors_only": float(np.sum(share * F) - 1.0),
                       "relvar_from_pi_mismatch_only": float(np.sum(share ** 2 / pi) - 1.0)}
    return {
        "definition": "relvar = M2 / a^2 - 1 with M2 from scaling_is.bb_latent_moments and a = scaling.targets(n); "
                      "effective_factor_per_country = (1 + relvar)^(1/n); share_l = exact share of latent state l in "
                      "P(all n exhausted); f_i(l) = q2 / q1^2 as in per_country_factor; the two 'only' entries set "
                      "pi = share (factors only) or f = 1 (mismatch only) in the identity; they do not add up to relvar",
        "source_in_scaling_is_json": "results/classical_extension/scaling_is.json results[n].all_exhausted.classical.BB.exact_relvar",
        "by_n": out,
        "max_rel_diff_recomputed_vs_json": diff,
        "max_rel_diff_of_identity": split_err,
    }


# ---------------------------------------------------------------------------------------- (3) cancellation error
def poisson_tail_decimal(lam, m=CAP, digits=DIGITS):
    """P(Poisson(lam) >= m) in `digits`-digit decimal arithmetic, from the double lam taken exactly: once as
    1 - sum_{k<m} (the formula scaling.setup uses, here without rounding), once as the direct series (no cancellation)."""
    with localcontext() as ctx:
        ctx.prec = digits
        x = lam if isinstance(lam, Decimal) else Decimal(lam)
        e = (-x).exp()
        formula = Decimal(1) - sum((e * x ** k / math.factorial(k) for k in range(m)), Decimal(0))
        series = sum((e * x ** k / math.factorial(k) for k in range(m, m + 40)), Decimal(0))
        return formula, series


def cancellation_pK4(ns, src):
    rows = {}
    for n in ns:
        S = setup(n)
        lam = float(S["sc"].years * S["c"])                                # the rate scaling.setup passes to its Poisson pmf
        formula, series = poisson_tail_decimal(lam)
        with localcontext() as ctx:
            ctx.prec = DIGITS
            lam_exact = Decimal(S["sc"].years) * Decimal(S["c"])           # the exact product years * c, not a double
            _, series_exact_rate = poisson_tail_decimal(lam_exact)
            p4 = Decimal(float(S["pK"][CAP]))
            direct = Decimal(SI._pois_tail(CAP, lam))                      # scaling_is.latent_logp's direct float sum
            rows[str(n)] = {
                "lam0": lam,
                "pK4_scaling_setup": _f(S["pK"][CAP]),
                "poisson_tail_decimal_60": format(series, ".25e"),
                "poisson_tail_decimal_60_as_float": _f(series),
                "poisson_tail_direct_float_sum": _f(direct),
                "rel_err_scaling_setup": _f((p4 - series) / series),
                "rel_err_scaling_setup_exact_rate": _f((p4 - series_exact_rate) / series_exact_rate),
                "abs_err_scaling_setup": _f(p4 - series),
                "abs_err_in_units_of_2_pow_minus_53": _f((p4 - series) / Decimal(2) ** -53),
                "rel_err_direct_float_sum": _f((direct - series) / series),
                "decimal_1_minus_sum_vs_series_rel_diff": _f(abs(formula - series) / series),
            }
    errs = [r["rel_err_scaling_setup"] for r in rows.values()]
    n_last = max(ns)
    classical = src["results"][str(n_last)]["all_exhausted"]["classical"]
    committed = {m: classical[m]["exact_first_moment_rel_err"] for m in ("BB", "GL", "GLP", "CMC")}
    bb = classical["BB"]["bb_design"]
    k4_share = sum(s for lab, s in zip(bb["latent"], bb["exact_share"]) if lab.startswith("K>=4"))
    return {
        "definition": "rel_err = (pK[4] of scaling.setup - Poisson tail) / Poisson tail, the tail evaluated in 60-digit decimal "
                      "arithmetic (decimal module) at the double rate lam0 = years * c that scaling.setup uses; scaling.setup "
                      "computes pK[4] as 1 - sum(pK[:4]). _exact_rate: the same with the exact product years * c",
        "by_n": rows,
        "rel_err_scaling_setup_range_over_n": {"min": min(errs), "max": max(errs)},
        "pK4_range_over_n": {"min": min(r["pK4_scaling_setup"] for r in rows.values()),
                             "max": max(r["pK4_scaling_setup"] for r in rows.values())},
        "max_abs_rel_err_direct_float_sum": max(abs(r["rel_err_direct_float_sum"]) for r in rows.values()),
        f"effect_on_P_all_exhausted_n{n_last}": {
            "source": f"results/classical_extension/scaling_is.json results[{n_last}].all_exhausted.classical.<method>."
                      "exact_first_moment_rel_err (read, not recomputed)",
            "rel_err_in_scaling_is_json_by_method": committed,
            "consistency_check": {"exact_share_of_K_ge_4_states": k4_share,
                                  "share_times_abs_rel_err_pK4": k4_share * abs(rows[str(n_last)]["rel_err_scaling_setup"]),
                                  "note": "explains the committed value (the K >= 4 states carry that share of P(all exhausted) "
                                          "and their probability is off by rel_err); it is not the source of the cited value"}},
    }


# ---------------------------------------------------------------------------------------- (4) latent states
def latent_state_probabilities(ns):
    law = {}
    for n in ns:
        S = setup(n)
        law[str(n)] = {LABEL[l]: _f(S["pK"][k] * (S["pS"] if s else 1 - S["pS"])) for l, (k, s) in enumerate(SI.LATENT)}
    rng = {}
    for lab in ("K1,S1", "K2,S1", "K3,S1"):
        v = [law[str(n)][lab] for n in ns]
        rng[lab] = {"min": min(v), "max": max(v)}
    return {"definition": "P(K = k, S = 1) = pK[k] * pS of scaling.setup(n), k = 4 means K >= 4 (the DP's latent law, as "
                          "in scaling.targets)",
            "by_n": law, "S1_states_range_over_n": rng}


def dominant_latent_state(ns, src):
    out, where, diff = {}, {}, 0.0
    for n in ns:
        bb = src["results"][str(n)]["all_exhausted"]["classical"]["BB"]["bb_design"]
        assert bb["latent"] == LABEL
        share = np.array(bb["exact_share"])
        M1v = SI.bb_latent_moments(SI.bb_design(n, "all_exhausted"))[0]
        again = M1v / M1v.sum()                                            # BB's own-count enumeration, not scaling.setup's
        diff = max(diff, _f(np.max(np.abs(share - again))))
        order = sorted(range(SI.NLAT), key=lambda l: -share[l])
        l1, l2 = order[0], order[1]
        out[str(n)] = {"largest": {"state": LABEL[l1], "share": _f(share[l1])},
                       "second": {"state": LABEL[l2], "share": _f(share[l2])},
                       "largest_recomputed": LABEL[int(np.argmax(again))]}
        where.setdefault(LABEL[l1], []).append(n)
    return {"definition": "exact share of each latent state in P(all n exhausted), p(l) P(all | l) / a: read from "
                          "scaling_is.json results[n].all_exhausted.classical.BB.bb_design.exact_share and cross-checked by "
                          "scaling_is.bb_latent_moments (an enumeration independent of scaling.setup's convolutions)",
            "by_n": out, "n_where_state_is_largest": where, "max_abs_share_diff_json_vs_recomputed": diff}


def headline(out, ns):
    """The numbers the doc quotes, copied from the sections above (no new computation)."""
    n_lo, n_hi = ns[0], ns[-1]
    tv, pc, rv = out["crude_quake_law_tv"], out["per_country_factor"], out["relvar_all_exhausted"]["by_n"]
    cn, lp, dm = out["cancellation_pK4"], out["latent_state_probabilities"]["by_n"], out["dominant_latent_state"]["by_n"]
    return {
        "crude_law_tv_max": tv["max_over_n_types_k"]["value"],
        "crude_law_tv_max_at": {"country_type": tv["max_over_n_types_k"]["country_type"], "k": tv["max_over_n_types_k"]["k"]},
        "crude_law_tv_max_by_country_type": {t: v["value"] for t, v in tv["max_by_country_type"].items()},
        "crude_law_tv_k_at_least_3": tv["max_for_k_at_least_3"],
        "per_country_factor_range_k0_to_k3": {"min": pc[f"range_k0_to_k3_n{n_lo}"]["min"]["value"],
                                              "max": pc[f"range_k0_to_k3_n{n_lo}"]["max"]["value"]},
        "per_country_factor_k4_max_abs_deviation_from_1": pc["k4_max_abs_deviation_from_1"],
        f"relvar_all_exhausted_n{n_lo}": rv[str(n_lo)]["relvar_in_scaling_is_json"],
        f"relvar_all_exhausted_n{n_hi}": rv[str(n_hi)]["relvar_in_scaling_is_json"],
        f"effective_factor_per_country_n{n_lo}": rv[str(n_lo)]["effective_factor_per_country"],
        f"effective_factor_per_country_n{n_hi}": rv[str(n_hi)]["effective_factor_per_country"],
        f"pK4_scaling_setup_n{n_lo}": cn["by_n"][str(n_lo)]["pK4_scaling_setup"],
        f"poisson_tail_decimal_n{n_lo}": cn["by_n"][str(n_lo)]["poisson_tail_decimal_60_as_float"],
        f"rel_err_pK4_n{n_lo}": cn["by_n"][str(n_lo)]["rel_err_scaling_setup"],
        f"rel_err_pK4_n{n_hi}": cn["by_n"][str(n_hi)]["rel_err_scaling_setup"],
        "rel_err_pK4_range_over_n": cn["rel_err_scaling_setup_range_over_n"],
        f"effect_on_P_all_exhausted_n{n_hi}_in_scaling_is_json": cn[f"effect_on_P_all_exhausted_n{n_hi}"]["rel_err_in_scaling_is_json_by_method"],
        f"P_K1_S1_n{n_lo}": lp[str(n_lo)]["K1,S1"], f"P_K2_S1_n{n_lo}": lp[str(n_lo)]["K2,S1"],
        f"P_K3_S1_n{n_lo}": lp[str(n_lo)]["K3,S1"],
        "largest_latent_state_of_P_all_exhausted": {n: [dm[n]["largest"]["state"], dm[n]["largest"]["share"]]
                                                    for n in dm if int(n) <= 6},
    }


# ---------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out-dir", default="results/classical_extension",
                    help="where scaling_exact_facts.json is written (a relative path is resolved against the repository root)")
    args = ap.parse_args()
    out_dir = Path(args.out_dir)
    if not out_dir.is_absolute():
        out_dir = REPO / out_dir
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    t0 = time.perf_counter()
    src = json.loads((COMMITTED / "scaling_is.json").read_text(encoding="utf-8"))
    ns = [int(n) for n in src["meta"]["ns"]]
    assert ns[0] == 2 and 20 in ns, "the doc's n = 2 and n = 20 must be on the grid"
    meta = {"title": "Exact facts of the Stage 2 model quoted in docs/SCALING_IS.md (no sampling)",
            "script": "analysis/scaling_exact_facts.py",
            "scope": "adb-base, 3-year term, one regional factor, countries cloned alternately from KGZ and TJK; exact "
                     "properties of the model and of the black-box design BB; no estimator, no query count, no quantum emulation",
            "ns": ns, "k_values": KS, "country_types": list(KEYS), "latent_labels": LABEL,
            "source_json": "results/classical_extension/scaling_is.json", "source_json_commit": src["meta"]["commit"],
            "decimal_digits": DIGITS, "seeds": "none: no random numbers are drawn",
            "python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__,
            "ai_use": "Claude Code (Sonnet 5.5, Stage 3)"}
    factor, f = per_country_factor(ns)
    sections = {"crude_quake_law_tv": crude_quake_law_tv(ns),
                "per_country_factor": factor,
                "relvar_all_exhausted": relvar_all_exhausted(ns, src, f),
                "cancellation_pK4": cancellation_pK4(ns, src),
                "latent_state_probabilities": latent_state_probabilities(ns),
                "dominant_latent_state": dominant_latent_state(ns, src)}
    out = {"meta": meta, "headline": headline(sections, ns), **sections}
    meta["total_seconds"] = round(time.perf_counter() - t0, 3)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "scaling_exact_facts.json"
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print(f"wrote {path} in {out['meta']['total_seconds']} s")

    h = out["headline"]
    tv, pc = out["crude_quake_law_tv"], out["per_country_factor"]
    print("(1) crude quake law vs P(a_i | K), total variation: max %.5f (%s, k = %d, n in %s); by type %s; k >= 3: %.1e" % (
        h["crude_law_tv_max"], tv["max_over_n_types_k"]["country_type"], tv["max_over_n_types_k"]["k"],
        tv["max_over_n_types_k"]["n_values_within_1e-6_relative"],
        {t: round(v, 5) for t, v in h["crude_law_tv_max_by_country_type"].items()}, h["crude_law_tv_k_at_least_3"]))
    r = pc[f"range_k0_to_k3_n{ns[0]}"]
    print("(2) q2/q1^2, k = 0..3, n = %d: %.4f (%s, k = %d) to %.4f (%s, k = %d); all n: %.4f to %.4f; k = 4: 1 + %.1e" % (
        ns[0], r["min"]["value"], r["min"]["country_type"], r["min"]["k"], r["max"]["value"], r["max"]["country_type"],
        r["max"]["k"], pc["range_k0_to_k3_all_n"]["min"]["value"], pc["range_k0_to_k3_all_n"]["max"]["value"],
        pc["k4_max_abs_deviation_from_1"]))
    print("    relvar of BB on P(all exhausted): n = %d %.4f, n = %d %.4f; effective factor (1 + relvar)^(1/n) %.4f, %.4f" % (
        ns[0], h[f"relvar_all_exhausted_n{ns[0]}"], ns[-1], h[f"relvar_all_exhausted_n{ns[-1]}"],
        h[f"effective_factor_per_country_n{ns[0]}"], h[f"effective_factor_per_country_n{ns[-1]}"]))
    print("(3) pK[4] at n = %d: setup %.8e, Poisson tail %.8e, relative error %.4e; over n: %.3e to %.3e; committed effect on "
          "P(all %d exhausted): %.3e" % (ns[0], h[f"pK4_scaling_setup_n{ns[0]}"], h[f"poisson_tail_decimal_n{ns[0]}"],
                                         h[f"rel_err_pK4_n{ns[0]}"], h["rel_err_pK4_range_over_n"]["min"],
                                         h["rel_err_pK4_range_over_n"]["max"], ns[-1],
                                         h[f"effect_on_P_all_exhausted_n{ns[-1]}_in_scaling_is_json"]["GL"]))
    print("(4) n = %d: P(K=1,S=1) %.3e, P(K=2,S=1) %.3e, P(K=3,S=1) %.3e" % (
        ns[0], h[f"P_K1_S1_n{ns[0]}"], h[f"P_K2_S1_n{ns[0]}"], h[f"P_K3_S1_n{ns[0]}"]))
    for n, d in out["dominant_latent_state"]["by_n"].items():
        print("    n = %2s: largest share of P(all exhausted) %s %.4f, then %s %.4f" % (
            n, d["largest"]["state"], d["largest"]["share"], d["second"]["state"], d["second"]["share"]))


if __name__ == "__main__":
    main()
