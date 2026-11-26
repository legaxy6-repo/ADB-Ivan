"""Stage 3: crossover precisions of the Stage 2 scaling study, from the committed budgets (no sampling, instant).

Run from the repo root:   python analysis/scaling_crossover.py     (about 1 second)
Reads results/classical_extension/scaling_is.json; writes results/classical_extension/scaling_crossover.json.
Supports docs/SCALING_IS.md section 6 item 8 and section 8 ("Precision"), whose crossover ranges had no committed table.

Importance-sampling cost grows like 1/eps^2 and ideal IQAE's like 1/eps. Let N_IS be the exact-variance budget of a sampler
for 10% relative RMSE (= relvar / 0.01) and B the IQAE budget for 10% (the interpolated number (ii) of docs/SCALING_IS.md
2.7, the one in the tables and the plot). The two cost curves
    N_IS(eps) = N_IS (0.1 / eps)^2        N_IQAE(eps) = B (0.1 / eps)
meet at   eps* = 0.1 * N_IS / B = relvar / (0.1 B):  below this relative RMSE ideal IQAE needs fewer queries than that
sampler; above it the sampler needs fewer. One eps* per (target, n, alpha, sampler).
Which samplers count: only genuine sampling designs. The designs that evaluate the exact conditional probabilities of every
latent state (marked double-dagger in the docs: GL and GLP for "all exhausted" at every n and for "at least 2" at n = 2; the
rule is analysis/benchmark_scaling_is.py::design_is_dp, imported here) and conditional MC (marked section sign; its design is
the DP) are listed but excluded from the "genuine" minimum. Per cell the best (smallest eps*) genuine sampler is the number
that matters: it is the hardest sampler for IQAE to beat.
Scope of every number: ideal (noiseless) emulation of IQAE, oracle-assisted calibration, query counts only, both IQAE alpha
(0.05 and 1e-6); the IQAE oracle exists only for P(all n exhausted) (the other two targets assume oracles that are not
built); precision here is relative RMSE; one regional factor, adb-base, cloned countries (n = 2..20).
"""
import argparse
import json
import platform
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "analysis"))
from benchmark_scaling_is import design_is_dp          # noqa: E402  (the repo's own rule for the double-dagger designs)

OUT_DIR = REPO / "results" / "classical_extension"
SAMPLERS = ("BB", "GL", "GLP", "CMC")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out-dir", default=str(OUT_DIR))
    args = ap.parse_args()
    src = json.loads((OUT_DIR / "scaling_is.json").read_text(encoding="utf-8"))
    ns = [str(n) for n in src["meta"]["ns"]]
    alphas = [str(a) for a in src["meta"]["alphas"]]
    cells, summary = {}, {}
    for target in ("all_exhausted", "at_least_2_exhausted", "loss_exceed_T"):
        cells[target] = {}
        flat = []
        for n in ns:
            cell = src["results"][n][target]
            cells[target][n] = {}
            for alpha in alphas:
                B = cell["iqae"][alpha]["interpolated"]["budget"]
                row = {"iqae_budget_10pct": B, "samplers": {}}
                best = None
                for m in SAMPLERS:
                    c = cell["classical"].get(m)
                    if not c:
                        continue
                    N = c["exact_budget"]
                    eps = 0.1 * N / B * 100.0                                  # percent relative RMSE
                    dp = design_is_dp(m, target, int(n)) or m == "CMC"
                    row["samplers"][m] = {"exact_budget_10pct": N, "eps_star_percent": eps,
                                          "excluded_as": ("double-dagger (design contains the DP)" if design_is_dp(m, target, int(n))
                                                          else "section sign (conditional MC, design is the DP)") if dp else None}
                    if not dp and (best is None or eps < best[1]):
                        best = (m, eps)
                row["best_genuine_sampler"] = best[0] if best else None
                row["eps_star_percent_best_genuine"] = best[1] if best else None
                cells[target][n][alpha] = row
                if best:
                    flat.append((int(n), alpha, best[0], best[1]))

        def rng(sel):
            v = [(e, n, a, m) for (n, a, m, e) in flat if sel(n, a)]
            if not v:
                return None
            lo, hi = min(v), max(v)
            return {"min_percent": lo[0], "min_at": {"n": lo[1], "alpha": lo[2], "sampler": lo[3]},
                    "max_percent": hi[0], "max_at": {"n": hi[1], "alpha": hi[2], "sampler": hi[3]}, "cells": len(v)}

        summary[target] = {"all_n_both_alpha": rng(lambda n, a: True),
                           "n_equals_2": rng(lambda n, a: n == 2),
                           "n_at_least_5": rng(lambda n, a: n >= 5),
                           **{f"all_n_alpha_{a}": rng(lambda n, aa, a=a: aa == a) for a in alphas},
                           **{f"n_at_least_5_alpha_{a}": rng(lambda n, aa, a=a: n >= 5 and aa == a) for a in alphas}}
    out = {"meta": {"title": "Crossover precisions eps* of the Stage 2 scaling study (ideal IQAE overtakes importance sampling below eps*)",
                    "script": "analysis/scaling_crossover.py", "source": "results/classical_extension/scaling_is.json",
                    "formula": "eps* = 0.1 * N_IS(10%) / B_IQAE(10%) = relvar / (0.1 B), in percent relative RMSE",
                    "iqae_budget": "interpolated (ii) at 10% relative RMSE, ideal emulation, oracle-assisted calibration, query counts",
                    "alphas": alphas, "ns": [int(n) for n in ns],
                    "genuine_rule": "samplers marked double-dagger (analysis/benchmark_scaling_is.py::design_is_dp) and conditional MC are excluded",
                    "python": platform.python_version()},
           "ranges": summary, "cells": cells}
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "scaling_crossover.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"wrote {out_dir / 'scaling_crossover.json'}")
    for t, s in summary.items():
        a = s["all_n_both_alpha"]
        n2, n5 = s["n_equals_2"], s["n_at_least_5"]
        print(f"{t:22s} all n, both alpha: {a['min_percent']:.4g}% ({a['min_at']['sampler']}, n={a['min_at']['n']}, alpha={a['min_at']['alpha']}) "
              f"to {a['max_percent']:.4g}% ({a['max_at']['sampler']}, n={a['max_at']['n']}, alpha={a['max_at']['alpha']}); "
              f"n=2: {n2['min_percent']:.4g}-{n2['max_percent']:.4g}%; n>=5: {n5['min_percent']:.4g}-{n5['max_percent']:.4g}%")


if __name__ == "__main__":
    main()
