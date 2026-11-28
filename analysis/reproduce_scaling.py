"""Stage 2, task 1: reproduce the scaling study and put IQAE calls at both confidence levels on record.

Run from the repo root:   python analysis/reproduce_scaling.py        (about 2 minutes, one CPU core)
Writes only results/classical_extension/reproduction.json. Never writes to results/ itself.

1. jointloss.scaling.validate_n2(): conditional DP vs the brief's exact enumeration, n = 2, five scenarios.
2. analysis/verify_scaling_ctmc.py: independent full-term CTMC on 5^n quake states, n = 3, 4, 5 (subprocess).
3. run_scaling.py in a throwaway copy: jointloss/ and run_scaling.py are extracted from git HEAD into a
   temporary directory and run there, so the repository's results/scaling.json is never touched. The
   copy's "targets" and "budget_10pct" are compared with the committed results/scaling.json.
4. IQAE calls for 10% relative RMSE with the team's calibration rule (jointloss.scaling.qae_calls: precision
   sweep (1.0, ..., 0.08), 100 emulated runs per point, C = median(mean calls x realised relative RMSE),
   calls = C / 0.1). scaling.qae_calls has no alpha argument, so `qae_calls_alpha` below repeats it line by
   line with alpha passed to jointloss.iqae.iqae. Replayed with seed 2026 in run_scaling.py's order it must
   reproduce the committed alpha = 0.05 numbers exactly; it is then run at alpha = 1e-6 (fresh seed 2026,
   same order), the confidence level the official entry adopted (docs/OFFICIAL_BENCHMARK.md).
"""
import io
import json
import re
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from jointloss.iqae import iqae                      # noqa: E402
from jointloss.scaling import validate_n2           # noqa: E402

OUT = REPO / "results" / "classical_extension" / "reproduction.json"
SEED = 2026                                          # run_scaling.py's seed
NS_QAE = [2, 3, 4, 5, 6, 8, 10, 12, 15, 20]          # run_scaling.py's NS_QAE
SWEEP = (1.0, 0.7, 0.5, 0.35, 0.25, 0.18, 0.12, 0.08)


def qae_calls_alpha(a, rng, alpha, rel=0.1, reps=100, sweep=SWEEP):
    """jointloss.scaling.qae_calls, line by line, with the IQAE confidence level alpha exposed."""
    pts = []
    for r in sweep:
        runs = [iqae(a, r * a, rng, alpha=alpha) for _ in range(reps)]
        est = np.array([x["estimate"] for x in runs])
        rmse = float(np.sqrt(np.mean((est - a) ** 2)) / a)
        pts.append((float(np.mean([x["calls"] for x in runs])), rmse))
    C = float(np.median([c * e for c, e in pts]))
    return C / rel, pts


def team_table(targets_by_n, alpha):
    """Replay run_scaling.py's step 3 loop (same order, same keys, fresh rng with SEED)."""
    rng = np.random.default_rng(SEED)
    tab = {}
    for n in NS_QAE:
        row = {}
        for key in ("all_exhausted", "at_least_2_exhausted", "loss_exceed_T"):
            if key != "all_exhausted" and n not in (2, 5, 10, 20):
                continue
            a = targets_by_n[str(n)][key]
            calls, pts = qae_calls_alpha(a, rng, alpha)
            row[key] = {"a": a, "mc_samples": (1 - a) / (0.01 * a), "qae_calls": calls, "iqae_points": pts}
        tab[str(n)] = row
    return tab


def throwaway_run_scaling():
    """Extract jointloss/ and run_scaling.py from HEAD into a temp dir and run run_scaling.py there."""
    head = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True,
                          check=True).stdout.strip()
    tar = subprocess.run(["git", "-C", str(REPO), "archive", "--format=tar", "HEAD", "jointloss", "run_scaling.py"],
                         capture_output=True, check=True).stdout
    with tempfile.TemporaryDirectory(prefix="scaling_throwaway_") as tmp:
        with tarfile.open(fileobj=io.BytesIO(tar)) as tf:
            tf.extractall(tmp, filter="data")
        (Path(tmp) / "results").mkdir()
        t0 = time.time()
        proc = subprocess.run([sys.executable, "run_scaling.py"], cwd=tmp, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr[-2000:])
        rerun = json.loads((Path(tmp) / "results" / "scaling.json").read_text())
    return head, rerun, time.time() - t0


def max_rel(a, b):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    return float(np.max(np.abs(a - b) / np.abs(a)))


def main():
    t_start = time.time()
    committed = json.loads((REPO / "results" / "scaling.json").read_text())
    rep = {"what": "Stage 2 task 1 reproduction (analysis/reproduce_scaling.py)",
           "python": sys.version.split()[0], "numpy": np.__version__}

    v = validate_n2()
    rep["validate_n2"] = {"max_rel_diff_by_scenario": {k: r["max_rel_diff"] for k, r in v.items()},
                          "max_rel_diff": max(r["max_rel_diff"] for r in v.values())}
    print("validate_n2 max rel diff:", rep["validate_n2"]["max_rel_diff"], flush=True)

    out = subprocess.run([sys.executable, str(REPO / "analysis" / "verify_scaling_ctmc.py")], cwd=REPO,
                         capture_output=True, text=True, check=True).stdout
    ctmc = {m.group(1): float(m.group(2)) for m in re.finditer(r"n=(\d+): max rel diff vs team's scaling.py = (\S+)", out)}
    rep["ctmc_cross_check"] = {"max_rel_diff_by_n": ctmc, "stdout": out.strip().splitlines()}
    print("CTMC cross-check:", ctmc, flush=True)

    head, rerun, secs = throwaway_run_scaling()
    tg = max(max_rel([committed["targets"][n][k] for k in committed["targets"][n]],
                     [rerun["targets"][n][k] for k in committed["targets"][n]]) for n in committed["targets"])
    bd, pts = 0.0, 0.0
    for n, row in committed["budget_10pct"].items():
        for key, x in row.items():
            y = rerun["budget_10pct"][n][key]
            bd = max(bd, max_rel([x["a"], x["mc_samples"], x["qae_calls"], x["ratio_mc_over_qae"]],
                                 [y["a"], y["mc_samples"], y["qae_calls"], y["ratio_mc_over_qae"]]))
            pts = max(pts, max_rel(x["iqae_points"], y["iqae_points"]))
    rep["run_scaling_throwaway"] = {"source_commit": head, "seconds": round(secs, 1),
                                    "targets_max_rel_diff": tg, "budget_10pct_max_rel_diff": bd,
                                    "iqae_points_max_rel_diff": pts,
                                    "oracle_statevector_rel_diff": {n: x["rel_diff"] for n, x in
                                                                     rerun["validation_oracle_statevector"].items()}}
    print("throwaway run_scaling: targets", tg, "budget_10pct", bd, "iqae points", pts, flush=True)

    t05 = team_table(committed["targets"], 0.05)
    rep_05 = max(max_rel([t05[n][k]["qae_calls"]], [committed["budget_10pct"][n][k]["qae_calls"]])
                 for n in t05 for k in t05[n])
    print("replica at alpha = 0.05 vs committed qae_calls: max rel diff", rep_05, flush=True)
    t6 = team_table(committed["targets"], 1e-6)
    rows = {}
    for n in t6:
        rows[n] = {}
        for k in t6[n]:
            c05, c6 = committed["budget_10pct"][n][k]["qae_calls"], t6[n][k]["qae_calls"]
            rows[n][k] = {"a": t6[n][k]["a"], "mc_samples": t6[n][k]["mc_samples"],
                          "qae_calls_alpha_0.05": c05, "qae_calls_alpha_1e-6": c6, "ratio_1e-6_over_0.05": c6 / c05,
                          "iqae_points_alpha_1e-6": t6[n][k]["iqae_points"]}
            print(f"n={n:>2} {k:22s} IQAE calls alpha=0.05 {c05:10.4g}   alpha=1e-6 {c6:10.4g}   x{c6 / c05:.2f}",
                  flush=True)
    rep["iqae_team_calibration"] = {
        "rule": "scaling.qae_calls: 100 runs per precision target r in the sweep, C = median(mean calls x relative "
                "RMSE), calls for 10% = C / 0.1; emulated ideal IQAE (jointloss.iqae.iqae), 100 shots per round",
        "seed": SEED, "sweep": list(SWEEP),
        "replica_alpha_0.05_vs_committed_max_rel_diff": rep_05, "table": rows}
    rep["seconds"] = round(time.time() - t_start, 1)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(rep, indent=1))
    print("wrote", OUT.relative_to(REPO), "in", rep["seconds"], "s")


if __name__ == "__main__":
    main()
