"""Stage 2 provenance check: what the loss target's crude quake law does to the black-box sampler (BB, design (b)).

Supports docs/SCALING_IS.md, section 2.3 and the "Provenance" bullet of the limitations.
The doc says that the loss target's crude per-country quake law "adds at most one own event to the k shared steps", that
this law is "a one-event truncation of P(a_i | K), within 0.004 of it in total variation", and that "a reviewer found that
dropping the own event for k >= 1 (shared steps only, as for the count targets, keeping one own event at k = 0) would
change the sampler's exact relative variance by at most about 3% (3.1% at n = 3)". The reviewer's script (part A of a
review-agent file, impact.py, run for n = 2, 3, 6, 10, 20) was never committed and its output was not saved. This script
recomputes the quantity, for every n = 2..20, and the total-variation figure.
Written with Claude Code (Sonnet 5.5, Stage 3).

Run from the repo root:   python analysis/scaling_truncation_check.py [--out-dir DIR]
Writes only <out-dir>/scaling_truncation_check.json (default results/classical_extension). About 15 s on one core
(the exact part takes well under a second; the rest is the Monte Carlo cross-check). Seeds: SeedSequence(ENTROPY,
spawn_key=(domain, n, design id)), written into the json; the exact part uses no random numbers. Every wall-clock
value in the json sits under a key whose name contains "seconds".

Target: loss_exceed_T = P(L > T), T = 40 n USD m, adb-base, single regional factor (jointloss/scaling.py).
Method: BB, design (b), "practical, black-box at the primitive level" (jointloss.scaling_is.METHODS). One query = one
sampled 3-year portfolio term outcome, so the queries for 10% relative RMSE are relvar / 0.01, with relvar the exact
one-sample relative variance. No quantum quantity is computed here.

What is computed
  1. For every n: the exact relvar of the shipped BB sampler (scaling_is.bb_design + bb_exact_moments) and of the variant
     whose crude per-country quake law ignores own events for k >= 1 shared events (one own event is kept at k = 0, as in
     the shipped design and as for the count targets). The variant changes only the latent mixture pi (the loss target's
     inner draws are nominal), so bb_exact_moments applies to it unchanged. Both h and pi are built from primitives only,
     by a local copy of the loss branch of bb_design (jointloss/scaling_is.py is not modified); the copy with the shipped
     law must reproduce bb_design's h_crude and pi to rounding, which the script asserts.
  2. The total-variation distance between the crude per-country law and the exact P(a_i | K = k) of scaling.setup.
  3. The per-latent anatomy of the change at the n where it is largest.
  4. A Monte Carlo cross-check at n = 2, 3, 4 that bb_exact_moments is the second moment of the samplers that bb_sample
     really draws (shipped and variant): about 1% resolution at n = 2, 3 (6% at n = 4, a heavier tail), so it cannot see a
     few-percent difference between the two designs; the exact computation does. The z statistics are compared with the
     threshold 3.5 that the Stage 2 benchmark itself uses for the bias of its replications (benchmark_scaling_is._summ).
The exact answer and the exact conditional probabilities enter only the verification (relvar, total variation, the
comparison with the Stage 2 json), never a design. Neither jointloss.tilt nor the official benchmark package is imported.
"""
import argparse
import json
import math
import platform
import sys
import time
from pathlib import Path

import numpy as np
import scipy
from scipy.stats import norm

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from jointloss import scaling_is as SI                                              # noqa: E402
from jointloss.scaling import CAP, KEYS, capped_sum_of_draws, setup, targets        # noqa: E402

TARGET = "loss_exceed_T"
NS = list(range(2, 21))                                    # every portfolio size of the Stage 2 study
NS_BENCHMARK = [2, 3, 4, 5, 6, 8, 10, 12, 15, 20]          # the grid of analysis/benchmark_scaling_is.py
REL = 0.1                                                  # 10% relative RMSE, the study's precision
MC_NS = (2, 3, 4)                                          # the smallest portfolios, where the exact change is largest
MC_BATCHES, MC_DRAWS = 40, 100_000                         # 4e6 draws per design and n
Z_MAX = 3.5                                                # the benchmark's own bound on |z| of a replication bias
TOL_REPRO = 1e-14                                          # local copy of the design vs scaling_is.bb_design (absolute)
TOL_MOMENT = 1e-9                                          # exact moments vs the exact answer, the Stage 2 json (relative)
ENTROPY = 20261126
DOMAIN_MC = 1
DESIGN_ID = {"shipped": 1, "variant": 2}
OUT_NAME = "scaling_truncation_check.json"


# ------------------------------------------------------------------------------- designs (local copy)
def crude_country_law(P, i, k, own):
    """Crude law of country i's capped quake total given k shared events (a local copy of the lines in bb_design).

    own = "one":  q0 * (k shared steps) + (1 - q0) * (k + 1 steps): at most one own event (the shipped law);
    own = "none": k shared steps only, own events ignored (the variant for k >= 1).
    """
    wi = np.concatenate([[0.0], P["w"][i]])
    if own == "one":
        q0 = math.exp(-P["lam_own"][i])
        return q0 * capped_sum_of_draws(k, wi) + (1 - q0) * capped_sum_of_draws(k + 1, wi)
    return capped_sum_of_draws(k, wi)


def crude_h(P, n, drop_own_for_k_ge_1):
    """Mechanism score h(l), l = (k, s): normal approximation of the loss sum from the crude per-country laws.

    Same arithmetic, in the same order, as the loss branch of scaling_is.bb_design. With drop_own_for_k_ge_1 the law
    uses shared steps only for k >= 1 and keeps the one-own-event law at k = 0.
    """
    Lq = P["eq_step"] * np.arange(CAP + 1)
    h = np.zeros(SI.NLAT)
    for l, (k, s) in enumerate(SI.LATENT):
        own = "none" if (drop_own_for_k_ge_1 and k >= 1) else "one"
        pr = 1.0 if s else P["p_own"]
        mu_t = var_t = 0.0
        for i in range(n):
            la = crude_country_law(P, i, k, own)
            mu_t += la @ Lq + P["rain_amt"] * pr
            var_t += la @ Lq ** 2 - (la @ Lq) ** 2 + P["rain_amt"] ** 2 * pr * (1 - pr)
        h[l] = float(norm.sf((P["T"] - mu_t) / math.sqrt(var_t))) if var_t > 0 else float(mu_t > P["T"])
    return h


def loss_pi(plat, h, beta):
    """Latent mixture of the loss target: beta p + (1 - beta) p sqrt(h) / sum(p sqrt(h)), normalised."""
    m = plat * np.sqrt(h)
    pi = beta * plat + (1 - beta) * m / m.sum()
    return pi / pi.sum()


def with_pi(D, h, pi):
    """The same BB design with another latent mixture (inner draws stay nominal for the loss target)."""
    Dv = dict(D)
    Dv["h_crude"], Dv["pi"] = h, pi
    return Dv


def label(k, s):
    return f"K{'>=4' if k == CAP else k},S{s}"


# ------------------------------------------------------------------------------- 1. exact relvar for every n
def exact_row(n, committed):
    D = SI.bb_design(n, TARGET)                                    # the shipped design
    P, plat, beta = D["P"], np.exp(D["lp"]), D["beta"]
    a = targets(n)[TARGET]                                         # exact answer: verification only
    h_ship = crude_h(P, n, False)
    pi_ship = loss_pi(plat, h_ship, beta)
    rec_h = float(np.abs(h_ship - D["h_crude"]).max())
    rec_pi = float(np.abs(pi_ship - D["pi"]).max())
    assert rec_h <= TOL_REPRO and rec_pi <= TOL_REPRO, (n, rec_h, rec_pi)   # the copy reproduces the shipped design
    h_var = crude_h(P, n, True)
    pi_var = loss_pi(plat, h_var, beta)
    assert np.array_equal(h_var[:2], h_ship[:2])                   # k = 0 untouched
    Dv = with_pi(D, h_var, pi_var)
    out = {"a": a, "local_copy_reproduces_bb_design": True,
           "max_abs_pi_diff_variant_minus_shipped": float(np.abs(pi_var - pi_ship).max()),
           "min_pi_over_p_shipped": float((pi_ship / plat).min()), "min_pi_over_p_variant": float((pi_var / plat).min())}
    for name, d in (("shipped", D), ("variant", Dv)):
        M1, M2 = SI.bb_exact_moments(d)
        relvar = M2 / a ** 2 - 1.0
        out[name] = {"relvar": relvar, "queries_for_10pct_rmse": relvar / REL ** 2,
                     "first_moment_equals_exact_answer": bool(abs(M1 / a - 1.0) < TOL_MOMENT), "second_moment": M2}
    out["ratio_variant_over_shipped"] = out["variant"]["relvar"] / out["shipped"]["relvar"]
    out["relative_change"] = out["ratio_variant_over_shipped"] - 1.0
    out["relative_change_percent"] = 100.0 * out["relative_change"]
    if n in committed:
        out["stage2_json_relvar"] = committed[n]
        out["agrees_with_stage2_json"] = bool(abs(out["shipped"]["relvar"] / committed[n] - 1.0) < TOL_MOMENT)
    return out, D, Dv


def committed_relvars():
    """BB loss-target exact relvars stored in the committed results/classical_extension/scaling_is.json (if present)."""
    p = REPO / "results" / "classical_extension" / "scaling_is.json"
    if not p.exists():
        return {}
    res = json.loads(p.read_text(encoding="utf-8"))["results"]
    out = {}
    for n, blk in res.items():
        try:
            out[int(n)] = float(blk[TARGET]["classical"]["BB"]["exact_relvar"])
        except KeyError:
            pass
    return out


# ------------------------------------------------------------------------------- 2. total variation
def total_variation(n):
    """TV between the crude one-own-event law and the exact P(a_i | K = k) (scaling.setup), per country type and k."""
    P, S = SI.primitives(n), setup(n)
    rows = []
    for i in range(min(n, 2)):
        lam = float(P["lam_own"][i])
        for k in range(CAP + 1):
            crude = crude_country_law(P, i, k, "one")
            exact = S["a_given_K"][i][k]
            rows.append({"country": KEYS[i], "k": "K>=4" if k == CAP else k,
                         "tv": round(0.5 * float(np.abs(crude - exact).sum()), 12),      # rounds rounding noise to 0
                         "p_own_events_ge_2": 1.0 - math.exp(-lam) * (1.0 + lam)})
    return rows


# ------------------------------------------------------------------------------- 3. per-latent anatomy
def latent_anatomy(n, D, Dv):
    P, plat = D["P"], np.exp(D["lp"])
    g = SI.conditional_targets(n)[1][TARGET]                       # exact P(L > T | latent state): verification only
    _, M2s, _ = SI.bb_latent_moments(D)
    _, M2v, _ = SI.bb_latent_moments(Dv)
    rows = []
    for l, (k, s) in enumerate(SI.LATENT):
        rows.append({"latent": label(k, s), "p": float(plat[l]), "g_exact": float(g[l]),
                     "h_shipped": float(D["h_crude"][l]), "h_variant": float(Dv["h_crude"][l]),
                     "pi_shipped": float(D["pi"][l]), "pi_variant": float(Dv["pi"][l]),
                     "second_moment_share_shipped": float(M2s[l] / M2s.sum()),
                     "second_moment_share_variant": float(M2v[l] / M2v.sum()),
                     "second_moment_variant_minus_shipped": float(M2v[l] - M2s[l])})
    return rows


# ------------------------------------------------------------------------------- 4. Monte Carlo cross-check
def mc_check(D, n, a, design):
    """Empirical first and second moment of the estimator y = f w drawn by scaling_is.bb_sample, in batches."""
    ss = np.random.SeedSequence(ENTROPY, spawn_key=(DOMAIN_MC, n, DESIGN_ID[design]))
    m1, m2 = [], []
    for child in ss.spawn(MC_BATCHES):
        f, logw = SI.bb_sample(D, MC_DRAWS, np.random.default_rng(child))
        y = np.where(f > 0, np.exp(logw), 0.0)
        m1.append(float(y.mean()))
        m2.append(float((y ** 2).mean()))
    m1, m2 = np.array(m1), np.array(m2)
    se1, se2 = m1.std(ddof=1) / math.sqrt(MC_BATCHES), m2.std(ddof=1) / math.sqrt(MC_BATCHES)
    M1, M2 = SI.bb_exact_moments(D)
    return {"seed_spawn_key": [DOMAIN_MC, n, DESIGN_ID[design]],
            "mean_hat": float(m1.mean()), "mean_exact": a, "z_mean": float((m1.mean() - a) / se1),
            "second_moment_hat": float(m2.mean()), "second_moment_exact": M2,
            "second_moment_rel_se": float(se2 / M2), "z_second_moment": float((m2.mean() - M2) / se2),
            "relvar_hat": float(m2.mean() / a ** 2 - 1.0), "relvar_exact": M2 / a ** 2 - 1.0}


# ------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out-dir", default="results/classical_extension",
                    help="output folder, relative to the repository root unless absolute")
    args = ap.parse_args()
    out_dir = Path(args.out_dir)
    if not out_dir.is_absolute():
        out_dir = REPO / out_dir
    t_start = time.time()

    committed = committed_relvars()
    per_n, designs = {}, {}
    for n in NS:
        row, D, Dv = exact_row(n, committed)
        per_n[str(n)] = row
        designs[n] = (D, Dv)
    exact_seconds = time.time() - t_start

    chg = {n: per_n[str(n)]["relative_change"] for n in NS}
    n_star = max(NS, key=lambda n: abs(chg[n]))
    bench = [n for n in NS_BENCHMARK if n in chg]
    n_star_bench = max(bench, key=lambda n: abs(chg[n]))
    tv = {n: total_variation(n) for n in NS}
    tv_max_by_n = {str(n): max(r["tv"] for r in tv[n]) for n in NS}
    n_tv = max(NS, key=lambda n: tv_max_by_n[str(n)])
    tv_arg = max(tv[n_tv], key=lambda r: r["tv"])
    json_flags = [per_n[str(n)]["agrees_with_stage2_json"] for n in NS if "agrees_with_stage2_json" in per_n[str(n)]]
    summary = {
        "ns_benchmark_grid": bench,
        "max_abs_relative_change": abs(chg[n_star]), "n_at_max": n_star, "relative_change_at_max": chg[n_star],
        "relvar_shipped_at_max": per_n[str(n_star)]["shipped"]["relvar"],
        "relvar_variant_at_max": per_n[str(n_star)]["variant"]["relvar"],
        "max_abs_relative_change_benchmark_grid": abs(chg[n_star_bench]), "n_at_max_benchmark_grid": n_star_bench,
        "n_variant_has_smaller_relvar": [n for n in NS if chg[n] < 0],
        "n_variant_has_larger_relvar": [n for n in NS if chg[n] > 0],
        "largest_increase_relative": max(chg.values()), "largest_decrease_relative": min(chg.values()),
        "total_variation_max": tv_arg["tv"],
        "total_variation_max_at": {"n": n_tv, "country": tv_arg["country"], "k": tv_arg["k"]},
        "total_variation_min_over_n_of_max": min(tv_max_by_n.values()),
        "local_copy_reproduces_bb_design_all_n": all(per_n[str(n)]["local_copy_reproduces_bb_design"] for n in NS),
        "first_moments_equal_exact_answer_all_n": all(per_n[str(n)][d]["first_moment_equals_exact_answer"]
                                                      for n in NS for d in ("shipped", "variant")),
        "min_pi_over_p_any_design": min(min(per_n[str(n)]["min_pi_over_p_shipped"],
                                            per_n[str(n)]["min_pi_over_p_variant"]) for n in NS),
        "agrees_with_stage2_json_all_benchmark_n": all(json_flags) if json_flags else None,
    }
    rounded = {"note": "the same quantities rounded to the precision used in docs/SCALING_IS.md",
               "max_abs_relative_change_percent_1dp": round(100 * summary["max_abs_relative_change"], 1),
               "n_at_max": n_star,
               "relvar_shipped_at_max_1dp": round(summary["relvar_shipped_at_max"], 1),
               "relvar_variant_at_max_1dp": round(summary["relvar_variant_at_max"], 1),
               "total_variation_max_4dp": round(summary["total_variation_max"], 4)}

    t_mc = time.time()
    mc = {"note": "empirical vs exact second moment of the estimator that scaling_is.bb_sample draws; it resolves the "
                  "second moment only to second_moment_rel_se, so it cannot resolve the few-percent difference between "
                  "the two designs, which the exact computation gives",
          "entropy": ENTROPY, "spawn_key_layout": "(domain, n, design id)", "domain": DOMAIN_MC,
          "design_id": DESIGN_ID, "batches": MC_BATCHES, "draws_per_batch": MC_DRAWS,
          "draws_per_design": MC_BATCHES * MC_DRAWS, "per_n": {}}
    for n in MC_NS:
        D, Dv = designs[n]
        a = per_n[str(n)]["a"]
        mc["per_n"][str(n)] = {"shipped": mc_check(D, n, a, "shipped"), "variant": mc_check(Dv, n, a, "variant")}
    mc["max_abs_z"] = max(abs(v[d][z]) for v in mc["per_n"].values() for d in ("shipped", "variant")
                          for z in ("z_mean", "z_second_moment"))
    mc["z_threshold"] = Z_MAX
    mc["all_abs_z_below_threshold"] = bool(mc["max_abs_z"] < Z_MAX)
    mc["seconds"] = time.time() - t_mc

    loaded = sorted(m for m in sys.modules if m.split(".")[0] in ("qjlb", "qiskit"))
    res = {"meta": {"script": "analysis/scaling_truncation_check.py",
                    "supports": "docs/SCALING_IS.md section 2.3 (black-box design (b): the loss target's crude quake "
                                "law) and the Provenance bullet of the limitations",
                    "target": "loss_exceed_T = P(L > T), T = 40 n USD m; scenario adb-base, single regional factor",
                    "method": "BB, design (b): practical, black-box at the primitive level; one query = one sampled "
                              "3-year portfolio term outcome; queries for 10% relative RMSE = relvar / 0.01",
                    "variant": "crude per-country quake law with shared steps only for k >= 1 shared events, one own "
                               "event kept at k = 0; same sampler otherwise (only the latent mixture pi changes)",
                    "quantum": "none computed here",
                    "ns": NS, "ns_benchmark_grid": NS_BENCHMARK, "rel": REL, "mc_ns": list(MC_NS),
                    "tolerances": {"local_copy_vs_bb_design_abs": TOL_REPRO, "moments_vs_answer_rel": TOL_MOMENT,
                                   "monte_carlo_abs_z": Z_MAX},
                    "seeds": {"entropy": ENTROPY, "spawn_key_layout": "(domain, n, design id)",
                              "domains": {"monte_carlo": DOMAIN_MC}, "design_id": DESIGN_ID,
                              "exact_part": "no random numbers"},
                    "modules_loaded_matching_qjlb_or_qiskit": loaded,
                    "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__},
           "results": {"summary": summary, "rounded": rounded, "per_n": per_n,
                       "total_variation": {"definition": "0.5 * sum over a = 0..4 of |crude(a) - exact(a)|, crude = the "
                                           "shipped one-own-event law, exact = scaling.setup(n)['a_given_K'][i][k]; "
                                           "country types alternate KGZ / TJK",
                                           "max_by_n": tv_max_by_n, "rows_at_n_of_max_change": tv[n_star],
                                           "n_of_rows": n_star},
                       "latent_anatomy": {"n": n_star, "rows": latent_anatomy(n_star, *designs[n_star])},
                       "monte_carlo_check": mc}}
    res["meta"]["exact_seconds"] = exact_seconds
    res["meta"]["total_seconds"] = time.time() - t_start

    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / OUT_NAME, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1)
        f.write("\n")

    print("exact one-sample relative variance of BB on P(L > 40 n), shipped vs own events dropped for k >= 1")
    print("   n    relvar shipped   relvar variant   change")
    for n in NS:
        r = per_n[str(n)]
        print(f"  {n:2d}   {r['shipped']['relvar']:14.5f}   {r['variant']['relvar']:14.5f}   "
              f"{r['relative_change_percent']:+7.3f}%")
    print(f"largest |change| {100 * summary['max_abs_relative_change']:.3f}% at n = {n_star} "
          f"(benchmark grid: {100 * summary['max_abs_relative_change_benchmark_grid']:.3f}% at n = {n_star_bench})")
    print(f"total variation, crude vs exact P(a_i | K = k): max {summary['total_variation_max']:.5f} "
          f"({tv_arg['country']}, k = {tv_arg['k']})")
    print(f"Monte Carlo cross-check max |z| = {mc['max_abs_z']:.2f}; wrote {out_dir / OUT_NAME} "
          f"({res['meta']['total_seconds']:.1f} s)")


if __name__ == "__main__":
    main()
