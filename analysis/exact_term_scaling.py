"""Is exact computation really infeasible at 5 countries? Test the term-horizon CTMC method.

Run from the repo root:   python analysis/exact_term_scaling.py      (~5 s, one CPU core)


Capping is saturating, so min(min(x,4)+y, 4) = min(x+y, 4): the capped 3-year quake total is the CTMC run for
t=3 (row 0 of expm(3G)), no year-by-year convolution needed. Rain is independent of quake (brief step 6), and its
capped 3-year state is the annual formula with 3x rates. Step 1: check this reproduces the repo/brief for n=2.
Step 2: time it for n countries with pairwise shared quake events (placeholder dependence, since the brief
does not define n>2): sparse generator on 5^n states + expm_multiply.
"""
import itertools
import sys
import time
from pathlib import Path

import numpy as np
from scipy.linalg import expm
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import expm_multiply
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from jointloss.model import SCENARIOS, TAILS, COND, cp_rates, rain_annual, exact_targets, term_losses, STATES

def generator(lams, Ls, pairs):
    """lams[i]: jump rates (4,), Ls[i]: total rate, pairs: {(i,j): c_ij}. States = base-5 digits, capped at 4."""
    n = len(Ls); N = 5 ** n
    digits = np.array(list(itertools.product(range(5), repeat=n)))[:, ::-1]   # digit d of state = digits[:, d]
    pw = 5 ** np.arange(n)
    idx = np.arange(N)
    own = [Ls[i] - sum(c for (a, b), c in pairs.items() if i in (a, b)) for i in range(n)]
    assert min(own) > 0
    rows, cols, vals = [], [], []
    w = [l / L for l, L in zip(lams, Ls)]
    for i in range(n):
        for k in range(1, 5):
            tgt = idx + (np.minimum(digits[:, i] + k, 4) - digits[:, i]) * pw[i]
            rows.append(idx); cols.append(tgt); vals.append(np.full(N, own[i] * w[i][k - 1]))
    for (i, j), c in pairs.items():
        for k in range(1, 5):
            for l in range(1, 5):
                tgt = (idx + (np.minimum(digits[:, i] + k, 4) - digits[:, i]) * pw[i]
                       + (np.minimum(digits[:, j] + l, 4) - digits[:, j]) * pw[j])
                rows.append(idx); cols.append(tgt); vals.append(np.full(N, c * w[i][k - 1] * w[j][l - 1]))
    rows, cols, vals = np.concatenate(rows), np.concatenate(cols), np.concatenate(vals)
    G = coo_matrix((vals, (rows, cols)), shape=(N, N)).tocsr()
    G = G - coo_matrix((np.asarray(G.sum(1)).ravel(), (idx, idx)), shape=(N, N)).tocsr()
    return G, digits

# ---- step 1: n = 2 must reproduce the brief's Table 5 exactly
sc = SCENARIOS["adb-base"]
(l1, L1), (l2, L2) = cp_rates(TAILS["KGZ"]), cp_rates(TAILS["TJK"])
c = sc.m * 0.5 * (COND[0] * L1 + COND[1] * L2)
G, dig = generator([l1, l2], [L1, L2], {(0, 1): c})
quake_term = expm(3 * G.toarray())[0]                       # index = a + 5*b
rain_term = rain_annual(sc.q, 3 * sc.rain_mult, sc.rain_share)  # capped 3-year rain, [r1, r2]
d = np.zeros(100)
for s, (a, b, r1, r2) in enumerate(STATES):
    d[s] = quake_term[a + 5 * b] * rain_term[r1, r2]
L1v, L2v, L = term_losses(sc)
full = sc.eq_limit + sc.rain_limit
mine = np.array([d @ L, d @ ((L1v > 0) & (L2v > 0)), d @ (L > sc.T + 1e-9), d @ np.maximum(L - sc.T, 0),
                 d @ (np.isclose(L1v, full) & np.isclose(L2v, full))])
print("n=2 term-horizon CTMC vs repo exact (year-by-year convolution): max rel diff",
      f"{np.max(np.abs(mine - exact_targets(sc)) / exact_targets(sc)):.1e}")

# ---- step 2: timing for n countries (alternate KGZ/TJK parameters, pairwise shared events per brief eq. 4)
for n in range(3, 8):
    params = [cp_rates(TAILS["KGZ" if i % 2 == 0 else "TJK"]) for i in range(n)]
    lams, Ls = [p[0] for p in params], [p[1] for p in params]
    pairs = {(i, j): 0.5 * (COND[0] * Ls[i] + COND[1] * Ls[j]) / (n - 1) for i in range(n) for j in range(i + 1, n)}
    t0 = time.time()
    G, digits = generator(lams, Ls, pairs)
    e0 = np.zeros(G.shape[0]); e0[0] = 1.0
    pi = expm_multiply(3 * G.T.tocsr(), e0)
    dt = time.time() - t0
    p_all_exh_quake = pi[-1]                                 # all digits = 4
    print(f"n={n}: {5**n:>7,} quake states ({10**n:>12,} joint with rain), nnz {G.nnz:>11,}, "
          f"exact 3-year term dist in {dt:6.2f} s, mass {pi.sum():.12f}, P(all quake exhausted) {p_all_exh_quake:.3e}")
