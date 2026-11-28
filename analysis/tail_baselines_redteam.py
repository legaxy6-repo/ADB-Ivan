"""Red-team check of the rare-tail claim ("IW-IQAE is 4-9x more accurate than the best classical method").

Run from the repo root:   python analysis/tail_baselines_redteam.py      (~2-3 min, one CPU core)

What it checks, target = both bonds exhausted, all five scenarios:
  1. Exact relative variance (enumeration over all 10^6 paths) of classical importance sampling with
     (a) the brief's proposal (the repo's best classical on this target) and
     (b) a one-parameter exponential tilt q ~ p * exp(theta * annual_loss), theta chosen by the standard
         large-deviation rule E_q[annual loss] = (max term loss) / 3. No sampling, no tuning.
     Classical relative RMSE at n paths = sqrt(relvar / n), evaluated at the repo's equal-budget M.
  2. IW-QAE gain sqrt(1/W) for the same two proposals (W = max path weight on the event).
     For the exponential tilt, W also has a closed form (no enumeration needed when scaling up).
  3. adb-base: emulated IW-IQAE runs with both proposals, reporting median / p95 / worst error,
     not only RMSE, because rare IQAE confidence-interval misses dominate the RMSE.
Quantum numbers are ideal-circuit measurement statistics (same emulation as the repo), not hardware.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from jointloss.baselines import _invert, _walk  # noqa: E402
from jointloss.iqae import iqae  # noqa: E402
from jointloss.model import SCENARIOS, annual_distribution, annual_loss, exact_targets, target_functions  # noqa: E402
from jointloss.qae import path_payoffs, term_path_distribution  # noqa: E402
from jointloss.weighted import brief_proposal, encode  # noqa: E402

J = 4                     # both_exhausted_prob
DELTA = 0.25              # same log-weight grid as the repo
rng = np.random.default_rng(2026)


def exp_tilt(sc, p):
    """q ~ p exp(theta * loss) with E_q[annual loss] = max term loss / 3 (bisection on theta)."""
    loss = annual_loss(sc)
    target = 2 * (sc.eq_limit + sc.rain_limit) / 3
    lo, hi = 0.0, 1.0
    for _ in range(80):
        th = (lo + hi) / 2
        q = p * np.exp(th * loss)
        q /= q.sum()
        lo, hi = (th, hi) if q @ loss < target else (lo, th)
    return q, th


def exact_relvar_and_gain(p, q, f, P, a):
    ev = f > 0
    lr = np.log(p) - np.log(q)
    LW = (lr[:, None, None] + lr[None, :, None] + lr[None, None, :]).reshape(-1)[ev]
    w = np.exp(LW)
    return float(np.sum(P[ev] * w) / a**2 - 1), float(np.sqrt(1 / w.max()))


def err_summary(est, truth):
    e = np.abs(np.asarray(est) - truth) / truth
    return float(np.sqrt(np.mean(e**2))), float(np.median(e)), float(np.quantile(e, 0.95)), float(e.max())


def main():
    repo = json.load(open("results/v2_results.json"))["equal_budget_all_scenarios"]
    print("1-2) Exact comparison at the repo's equal budget M (target: both bonds exhausted)\n")
    print(f"{'scenario':17s} {'M':>8s} | {'repo IW-IQAE':>12s} {'repo best cl.':>13s} | "
          f"{'IS brief':>8s} {'IS exp-tilt':>11s} | {'QAE gain brief':>14s} {'QAE gain tilt':>13s}")
    for name, sc in SCENARIOS.items():
        p = annual_distribution(sc)
        f = path_payoffs(target_functions(sc))[J]
        P = term_path_distribution(p)
        a = float(P @ f)
        q_tilt, _ = exp_tilt(sc, p)
        rv_b, g_b = exact_relvar_and_gain(p, brief_proposal(sc, p), f, P, a)
        rv_t, g_t = exact_relvar_and_gain(p, q_tilt, f, P, a)
        row = repo[name]["both_exhausted_prob"]
        M = row["budget"]
        best_cl = min(v for k, v in row.items() if k not in ("budget", "IW-IQAE", "IW-IQAE coverage"))
        print(f"{name:17s} {M:8,d} | {row['IW-IQAE']:12.3f} {best_cl:13.3f} | "
              f"{np.sqrt(rv_b / M):8.3f} {np.sqrt(rv_t / M):11.3f} | {g_b:14.2f} {g_t:13.2f}")
    print("   (IS columns = exact relative RMSE sqrt(relvar/M); repo columns = measured RMSE from v2_results.json)")

    print("\n3) adb-base emulated runs (300 IW-IQAE runs per row; classical exp-tilt IS at the same mean budget)")
    sc = SCENARIOS["adb-base"]
    p, F = annual_distribution(sc), target_functions(sc)
    truth = exact_targets(sc)[J]
    q_tilt, th = exp_tilt(sc, p)
    print(f"   theta = {th:.4f}")
    for label, q, targets in (("IW-IQAE, brief proposal (repo)", brief_proposal(sc, p), (0.10, 0.05)),
                              ("IW-IQAE, exponential tilt", q_tilt, (0.05, 0.03))):
        e = encode(sc, J, q, DELTA, p, F)
        assert abs(e["bias_rel"]) < 1e-9
        for r in targets:
            runs = [iqae(e["a_enc"], r * e["a_enc"], rng) for _ in range(300)]
            est = np.array([x["estimate"] for x in runs]) * e["scale"] * e["W"]
            calls = int(np.mean([x["calls"] for x in runs]))
            rm, md, p95, mx = err_summary(est, truth)
            st = [_invert(rng.random((calls, 3)), np.cumsum(q_tilt)) for _ in range(200)]
            cl = [float((F[J, _walk(s)] * np.prod(p[s] / q_tilt[s], axis=1)).mean()) for s in st]
            crm, cmd, _, _ = err_summary(cl, truth)
            print(f"   {label:32s} target {r:.2f}: calls {calls:8,d}  RMSE {rm:.4f}  median {md:.4f}  "
                  f"p95 {p95:.4f}  worst {mx:.3f}  | classical exp-tilt IS RMSE {crm:.4f} median {cmd:.4f}")


if __name__ == "__main__":
    main()
