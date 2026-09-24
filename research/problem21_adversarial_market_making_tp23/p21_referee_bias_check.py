"""
Referee-round check of Corollary CR-1' (2026-09-25). The note's original Corollary claimed
that, conditionally on N_t(x)>0, F-hat_t(x) is the mean of N_t(x) iid Bernoulli(F(x)) draws.
The referee objected that the coverage band (hence N_t(x)) depends on past F-hat, so this is
an adaptive-stopping situation and the conditional statement is false. This script

  (1) verifies the objection EXACTLY on a two-step toy rule by full enumeration, and
  (2) MEASURES the effect on the actual CR-ETP (small burn-in) on Beta(2,2), constant M=0.5,
      T=15000, 300 seeds: correlation between the coverage count N_T(x) and the estimation
      error F-hat_T(x)-F(x), and the mean error conditional on low vs high N.

CR-ETP itself is not modified. V is reproduced from the seed (V is the first draw of the rng
inside cr_etp), and counts/sums are rebuilt offline from the returned (B_t,A_t) exactly as
cr_etp's update rule defines them.
"""
import itertools
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from p21_common import make_F
from p21_algorithms import cr_etp, _grid

# ---------------------------------------------------------------- (1) exact toy enumeration
toy = {}
for p in (0.3, 0.5, 0.7):
    # rule: round 1 always covers x; round 2 covers x iff X_1 = 1. X_i iid Bernoulli(p).
    e_all, e_n1, p_n1, e_n2, p_n2 = 0.0, 0.0, 0.0, 0.0, 0.0
    # outcomes (X_2 is only observed when X_1 = 1):
    #   X_1=0            prob 1-p      -> N=1, Fhat = 0
    #   X_1=1, X_2=0     prob p(1-p)   -> N=2, Fhat = 1/2
    #   X_1=1, X_2=1     prob p^2      -> N=2, Fhat = 1
    for w, n, fh in ((1 - p, 1, 0.0), (p * (1 - p), 2, 0.5), (p * p, 2, 1.0)):
        e_all += w * fh
        if n == 1:
            e_n1 += w * fh
            p_n1 += w
        else:
            e_n2 += w * fh
            p_n2 += w
    toy[str(p)] = {
        "E[Fhat]": e_all,
        "p": p,
        "E[Fhat | N=1]": e_n1 / p_n1,
        "E[Fhat | N=2]": e_n2 / p_n2,
        "closed form E[Fhat]=p(1+p)/2": p * (1 + p) / 2,
        "closed form E[Fhat|N=2]=(1+p)/2": (1 + p) / 2,
    }
print("TOY (exact enumeration):")
for k, v in toy.items():
    print(" ", k, v)

# ---------------------------------------------------------------- (2) measurement on CR-ETP
T = 15000
N_SEEDS = 300
cdf, sampler = make_F("beta22")
M = np.full(T, 0.5)
grid = _grid(T)
G = len(grid)
kappa0 = int(np.ceil(np.sqrt(T)))
Ftrue = cdf(grid)

Fhat_all = np.zeros((N_SEEDS, G))
N_all = np.zeros((N_SEEDS, G))
for s in range(N_SEEDS):
    seq = [515151, s]
    B, A = cr_etp(cdf, sampler, M, np.random.default_rng(seq))
    V = sampler(np.random.default_rng(seq), T)  # first draw of the rng == V used inside cr_etp
    counts = np.full(G, float(kappa0))
    sums = (V[:kappa0][:, None] <= grid[None, :]).sum(0).astype(float)
    Vt = V[kappa0:]
    mask = (grid[None, :] >= B[kappa0:, None]) & (grid[None, :] <= A[kappa0:, None])
    counts += mask.sum(0)
    sums += (mask & (Vt[:, None] <= grid[None, :])).sum(0)
    Fhat_all[s] = sums / counts
    N_all[s] = counts

err = Fhat_all - Ftrue[None, :]
# grid points of interest: near the true optimal bid (0.317) and ask (0.683), plus off-optimum points
targets = [0.10, 0.20, 0.30, 0.317, 0.35, 0.45, 0.60, 0.683, 0.75, 0.90]
rows = []
for x in targets:
    j = int(np.argmin(np.abs(grid - x)))
    n = N_all[:, j]
    e = err[:, j]
    if np.std(n) < 1e-9:
        rows.append({"x": float(grid[j]), "note": "N constant across seeds (always covered)", "mean_N": float(n.mean())})
        continue
    corr = float(np.corrcoef(n, e)[0, 1])
    med = np.median(n)
    lo, hi = e[n <= med], e[n > med]
    # bootstrap SE of corr
    rng = np.random.default_rng(3)
    bc = []
    for _ in range(300):
        idx = rng.integers(0, N_SEEDS, N_SEEDS)
        if np.std(n[idx]) > 0 and np.std(e[idx]) > 0:
            bc.append(np.corrcoef(n[idx], e[idx])[0, 1])
    rows.append({
        "x": float(grid[j]),
        "F_true": float(Ftrue[j]),
        "mean_N": float(n.mean()), "min_N": float(n.min()), "max_N": float(n.max()),
        "mean_err_all": float(e.mean()), "se_err_all": float(e.std(ddof=1) / np.sqrt(N_SEEDS)),
        "corr_N_err": corr, "corr_boot_se": float(np.std(bc)) if bc else float("nan"),
        "mean_err_lowN": float(lo.mean()) if len(lo) else float("nan"), "n_lowN": int(len(lo)),
        "mean_err_highN": float(hi.mean()) if len(hi) else float("nan"), "n_highN": int(len(hi)),
        "se_err_lowN": float(lo.std(ddof=1) / np.sqrt(len(lo))) if len(lo) > 1 else float("nan"),
        "se_err_highN": float(hi.std(ddof=1) / np.sqrt(len(hi))) if len(hi) > 1 else float("nan"),
    })
    r = rows[-1]
    print("x=%.3f Ftrue=%.3f meanN=%.0f [%.0f..%.0f] meanErr=%.4f(se %.4f) corr(N,err)=%.3f(se %.3f) "
          "lowN err=%.4f(n=%d,se %.4f) highN err=%.4f(n=%d,se %.4f)" % (
              r["x"], r["F_true"], r["mean_N"], r["min_N"], r["max_N"], r["mean_err_all"], r["se_err_all"],
              r["corr_N_err"], r["corr_boot_se"], r["mean_err_lowN"], r["n_lowN"], r["se_err_lowN"],
              r["mean_err_highN"], r["n_highN"], r["se_err_highN"]), flush=True)

out = {"toy_exact_enumeration": toy,
       "setup": {"F": "beta22", "M": "constant 0.5", "T": T, "kappa0": kappa0, "n_seeds": N_SEEDS,
                 "seed_scheme": "default_rng([515151, s])"},
       "cr_etp_measurement": rows}
with open(os.path.join(os.path.dirname(__file__), "results", "p21_referee_bias_check.json"), "w") as f:
    json.dump(out, f, indent=1)
print("done")
