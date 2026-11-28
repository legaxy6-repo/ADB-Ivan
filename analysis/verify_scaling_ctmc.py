"""Independent check of the team's jointloss/scaling.py (conditional DP over the regional factor) at n = 3, 4, 5,
using a different algorithm: the full 3-year CTMC on all 5^n capped quake states (own events per country, shared
events hitting all countries with independent sizes), rain from the brief's formulas, then all six targets.

Run from the repo root:   python analysis/verify_scaling_ctmc.py      (under 1 s)
"""
import itertools
import math
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import expm_multiply
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from jointloss.model import SCENARIOS, TAILS, COND, cp_rates
from jointloss.scaling import targets

sc = SCENARIOS["adb-base"]; Y = 3
for n in (3, 4, 5):
    P = [cp_rates(TAILS["KGZ" if i % 2 == 0 else "TJK"]) for i in range(n)]
    w = [lam / L for lam, L in P]; Lam = [L for _, L in P]
    cnd = [COND[i % 2] for i in range(n)]
    c = sc.m * float(np.mean([cnd[i] * Lam[i] for i in range(n)]))          # team's n-country shared rate
    N = 5 ** n
    dig = np.array(list(itertools.product(range(5), repeat=n)))[:, ::-1]
    pw = 5 ** np.arange(n); idx = np.arange(N)
    rows, cols, vals = [], [], []
    for i in range(n):
        for k in range(1, 5):
            rows.append(idx); cols.append(idx + (np.minimum(dig[:, i] + k, 4) - dig[:, i]) * pw[i])
            vals.append(np.full(N, (Lam[i] - c) * w[i][k - 1]))
    for ks in itertools.product(range(1, 5), repeat=n):                   # shared event: sizes per country
        tgt = idx.copy(); r = c
        for i, k in enumerate(ks):
            tgt = tgt + (np.minimum(dig[:, i] + k, 4) - dig[:, i]) * pw[i]; r *= w[i][k - 1]
        rows.append(idx); cols.append(tgt); vals.append(np.full(N, r))
    G = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(N, N)).tocsr()
    G = G - coo_matrix((np.asarray(G.sum(1)).ravel(), (idx, idx)), shape=(N, N)).tocsr()
    e0 = np.zeros(N); e0[0] = 1
    pq = expm_multiply(Y * G.T.tocsr(), e0)                                  # term law of capped quake steps
    mu = -math.log(1 - sc.q) * sc.rain_mult; cr = sc.rain_share * mu
    pS = 1 - math.exp(-Y * cr); po = 1 - math.exp(-Y * (mu - cr))
    n4 = (dig == 4).sum(1); n0 = (dig == 0).sum(1); A = dig.sum(1)
    res = {}
    res["all_exhausted"] = pq[n4 == n].sum() * (pS + (1 - pS) * po ** n)
    res["all_pay"] = pS + (1 - pS) * float(pq @ po ** n0)
    p2_S1 = pq[n4 >= 2].sum()
    p2_S0 = float(pq @ (1 - (1 - po) ** n4 - n4 * po * (1 - po) ** np.maximum(n4 - 1, 0)))
    res["at_least_2_exhausted"] = pS * p2_S1 + (1 - pS) * p2_S0
    rain_cnt = pS * np.eye(n + 1)[n] + (1 - pS) * np.array([math.comb(n, j) * po**j * (1 - po)**(n - j) for j in range(n + 1)])
    qA = np.bincount(A, weights=pq, minlength=4 * n + 1)
    e_unit, r_unit = sc.eq_limit / 4, sc.rain_limit
    Ls = (np.arange(4 * n + 1)[:, None] * e_unit + np.arange(n + 1)[None, :] * r_unit).ravel()
    Ps = (qA[:, None] * rain_cnt[None, :]).ravel()
    T = 40.0 * n
    res["expected_loss"] = float(Ps @ Ls)
    res["loss_exceed_T"] = float(Ps[Ls > T + 1e-9].sum())
    res["stop_loss"] = float(Ps @ np.maximum(Ls - T, 0))
    team = targets(n)
    diffs = {k: abs(res[k] - team[k]) / abs(team[k]) for k in res}
    print(f"n={n}: max rel diff vs team's scaling.py = {max(diffs.values()):.1e}   "
          + ", ".join(f"{k}={team[k]:.4g}" for k in ("all_exhausted", "at_least_2_exhausted", "loss_exceed_T")))
