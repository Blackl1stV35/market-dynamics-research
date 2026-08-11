"""
Validation pass 3 -- feasibility of the design at the geometry the SCREEN actually
delivers, which is not the geometry pass 1 assumed.

screen2.py established (screening data only):
  * kappa_h is FLAT (0.00143 -> 0.00120 over h = 1 .. 720 bars, ratio 1.2) -- the
    cross-coin cointegration residual is a far better single OU than test 2's perp
    basis (flatness 3.4-168).  Model-M fidelity on this axis is good.
  * but it is SLOW: AR(1)-MLE half-life median 487 h = 20 d, so Theta = kappa*T is
    3-17 over any training span that leaves a usable held-out sample.  Theta = 400,
    where Theorem 7 is validated, is unreachable on 5.6 years of data.
  * and the beta0-proxy ratio T_L/T is capped by the same 5.6 years: T_L/T and Theta
    trade off directly against each other.

So the question that decides whether this test can run at all is:

  AT THETA = 3 .. 25 AND T_L/T = 2.5 .. 32, DO THE 4-CHANNEL AND OP1 PREDICTIONS
  STILL SEPARATE?

V0b answers it with the estimable statistics -- the ones the real pipeline can
compute, using the long-window proxy for beta0 and mu, never the true values:

  Trip_full  = Theta * mean( ((mu_T + b_T P^B_e) - (mu_L + b_L P^B_e))^2 ) / (2 s^2)
  Trip_op1   = Theta * mean( (mu_T - mu_L)^2 ) / (2 s^2)          (beta known: N3)
  G2_hat     = mean((b_T - b_L)^2) * sigB^2 * kappa * T^2 / (2 s^2)

PASS criteria, fixed before running:
  V0b-a  Trip_full / Trip_op1 >= 1.8 at the panel's median Theta (the theorem says
         3 + g1 chi^2 against phi_mu ~ 1, i.e. >= 3; >= 1.8 is the minimum
         separation at which the two matched bands can be disjoint at the design's
         anchor count).
  V0b-b  the N1 and N3 5-95 % bands of Trip must be DISJOINT at the design's anchor
         count (n_anchor = 40 non-overlapping-equivalent) for the median cell.
  V0b-c  the fitted slope of ln mean((b_T-b_L)^2) on ln T must be <= -1.5 under
         exact Model M at this geometry (i.e. the T^{-2} law is still visible
         through the proxy attenuation).
"""
import json
import os

import numpy as np

from synthetic_validation import G1, G3, OUTD, gamma2, ols_beta, phi_mu, simulate

SEED = 20260811
KAPPA = 0.00142                      # per bar, the screen's median AR(1)-MLE
N_L = 43200                          # 1800 d of history for the beta0 proxy
T_GRID = [1344, 2688, 5376, 10752, 17520]      # 56,112,224,448,730 days


def cell(rng, n_T, chi, reps, chunk=100):
    """Returns estimable statistics for FULL (beta estimated) and OP1 (beta known)."""
    tf, to, g2 = [], [], []
    done = 0
    while done < reps:
        k = min(chunk, reps - done)
        X, PB = simulate(rng, k, N_L, KAPPA, 1.0, 1.0, chi)
        PA = X                                     # beta0 = 0, mu = 0
        bL = ols_beta(PA, PB)
        muL = PA.mean(axis=1) - bL * PB.mean(axis=1)
        bT = ols_beta(PA[:, -n_T:], PB[:, -n_T:])
        muT = PA[:, -n_T:].mean(axis=1) - bT * PB[:, -n_T:].mean(axis=1)
        pbe = PB[:, -1]
        tf.append((muT + bT * pbe) - (muL + bL * pbe))
        # OP1 arm: beta known (= 0), so the trader estimates only the mean
        to.append(X[:, -n_T:].mean(axis=1) - X.mean(axis=1))
        g2.append(bT - bL)
        done += k
    tf, to, g2 = (np.concatenate(a) for a in (tf, to, g2))
    Th = KAPPA * n_T
    return dict(n_T=n_T, T_days=n_T / 24, Theta=Th, chi=chi, TL_over_T=N_L / n_T,
                trip_full=float(Th * np.mean(tf ** 2) / 2),
                trip_op1=float(Th * np.mean(to ** 2) / 2),
                G2_hat=float(np.mean(g2 ** 2) * KAPPA * n_T ** 2 / 2),
                G2_true=float(gamma2(chi, KAPPA)),
                mean_e2=float(np.mean(g2 ** 2)),
                tf2=tf ** 2, to2=to ** 2)


def band(x, n_anchor, draws=2000, rng=None):
    """5-95 % band of the mean of n_anchor draws of x (the anchor-count the real
    design has), by resampling the simulated population."""
    idx = rng.integers(0, x.size, size=(draws, n_anchor))
    m = x[idx].mean(axis=1)
    return float(np.quantile(m, 0.05)), float(np.quantile(m, 0.95))


def main():
    rng = np.random.default_rng(SEED + 2)
    res = {"kappa": KAPPA, "N_L": N_L, "T_grid": T_GRID, "cells": []}
    for chi in (0.0, 0.3, 0.5):
        for n_T in T_GRID:
            c = cell(rng, n_T, chi, reps=1200)
            Th = c["Theta"]
            lo_f, hi_f = band(Th * c.pop("tf2") / 2, 40, rng=rng)
            lo_o, hi_o = band(Th * c.pop("to2") / 2, 40, rng=rng)
            c.update(trip_ratio=c["trip_full"] / c["trip_op1"],
                     band_full=[lo_f, hi_f], band_op1=[lo_o, hi_o],
                     disjoint=bool(lo_f > hi_o))
            res["cells"].append(c)
            print(f"chi={chi} T={c['T_days']:.0f}d Theta={Th:.1f} "
                  f"TL/T={c['TL_over_T']:.1f} | trip_full={c['trip_full']:.3f} "
                  f"trip_op1={c['trip_op1']:.3f} ratio={c['trip_ratio']:.2f} "
                  f"disjoint={c['disjoint']} | G2_hat={c['G2_hat']:.2f} "
                  f"(true {c['G2_true']:.2f})", flush=True)
    for chi in (0.0, 0.3, 0.5):
        cs = [c for c in res["cells"] if c["chi"] == chi]
        lt = np.log([c["n_T"] for c in cs])
        le = np.log([c["mean_e2"] for c in cs])
        sl = float(np.polyfit(lt, le, 1)[0])
        res[f"slope_chi{chi}"] = sl
        print(f"  slope of ln mean(e^2) on ln T at chi={chi}: {sl:.3f}", flush=True)
    json.dump(res, open(os.path.join(OUTD, "synthetic_validation3.json"), "w"),
              indent=1)


if __name__ == "__main__":
    main()
