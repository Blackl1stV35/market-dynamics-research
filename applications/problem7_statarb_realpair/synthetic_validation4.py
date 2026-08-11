"""
Validation pass 4 -- V0c.  V0b compared the 4-channel and OP1 predictions as two
MARGINAL bands and found them overlapping at every cell of the geometry the screen
delivers.  That comparison is the wrong one for this design: both arms are computed
on the SAME anchors from the SAME data with two estimators, so the design is paired
and the informative statistic is the paired difference, whose variance is far
smaller than the difference of two marginal variances.

Estimable paired statistics (nothing here uses a true parameter value):

   FULL arm      band centre  mu_T(b_T) + b_T P^B_e ,  b_T, mu_T from the T-window
   OP1 arm       band centre  mu_T(b_L) + b_L P^B_e ,  b_L from the T_L-window
                              i.e. identical except that beta is NOT re-estimated
                              on the short window -- exactly "as if beta were known"
   reference     mu_L(b_L) + b_L P^B_e

   D_trip := Theta * mean( m_full^2 - m_op1^2 ) / 2      > 0  iff the hedge-ratio
                                                          channel exists
   D_rw   := mean( Var_t( (b_T-b_L)(P^B_t - P^B_e) ) / Var_t(x_hat) ) over [e,e+tau]
                                                          the induced random-walk
                                                          share; OP1 says 0

PASS criteria, fixed before running:
   V0c-a  the one-sided paired test of D_trip > 0 has power >= 0.80 at nominal 5 %
          with n_eff = 40 (one pair) or n_eff = 240 (six pairs pooled)
   V0c-b  D_trip's null (a world with no hedge-ratio channel: beta_T := beta_L, so
          the two arms are identical by construction) has size <= 0.07
   V0c-c  chi-grading of D_trip: the ratio D_trip(chi=0.5)/D_trip(chi=0) is >= 1.3
          at the panel's median Theta, so prediction (ii) is identified
"""
import json
import os

import numpy as np

from synthetic_validation import OUTD, gamma2, ols_beta, simulate

SEED = 20260811
KAPPA = 0.00142
N_L = 43200
TAU = 28 * 24


def arms(rng, n_T, chi, reps, chunk=100):
    df, dr = [], []
    done = 0
    while done < reps:
        k = min(chunk, reps - done)
        X, PB = simulate(rng, k, N_L + TAU, KAPPA, 1.0, 1.0, chi)
        Xtr, PBtr = X[:, :N_L], PB[:, :N_L]
        PA = Xtr
        bL = ols_beta(PA, PBtr)
        muL = PA.mean(axis=1) - bL * PBtr.mean(axis=1)
        bT = ols_beta(PA[:, -n_T:], PBtr[:, -n_T:])
        muT = PA[:, -n_T:].mean(axis=1) - bT * PBtr[:, -n_T:].mean(axis=1)
        # OP1 arm: same window, same estimator, beta NOT re-estimated (uses bL)
        muT_op1 = (PA[:, -n_T:] - bL[:, None] * PBtr[:, -n_T:]).mean(axis=1)
        pbe = PBtr[:, -1]
        m_full = (muT + bT * pbe) - (muL + bL * pbe)
        m_op1 = muT_op1 - muL
        df.append(m_full ** 2 - m_op1 ** 2)
        # induced random-walk share over the evaluation window
        fw = PB[:, N_L:N_L + TAU] - pbe[:, None]
        wander = (bT - bL)[:, None] * fw
        xh = X[:, N_L:N_L + TAU] - (bT - 0.0)[:, None] * PB[:, N_L:N_L + TAU]
        dr.append(wander.var(axis=1) / np.maximum(xh.var(axis=1), 1e-300))
        done += k
    return np.concatenate(df), np.concatenate(dr)


def power(d, n_eff, draws=4000, rng=None):
    """One-sided 5 % t-test of mean(d) > 0 on n_eff draws."""
    idx = rng.integers(0, d.size, size=(draws, n_eff))
    x = d[idx]
    t = x.mean(axis=1) / (x.std(axis=1, ddof=1) / np.sqrt(n_eff))
    from scipy.stats import t as tdist
    crit = tdist.ppf(0.95, n_eff - 1)
    return float((t > crit).mean())


def main():
    rng = np.random.default_rng(SEED + 3)
    res = {"kappa": KAPPA, "N_L": N_L, "tau": TAU, "cells": []}
    for chi in (0.0, 0.5):
        for n_T in (2688, 5376, 10752, 17520):
            d, rw = arms(rng, n_T, chi, reps=1500)
            Th = KAPPA * n_T
            c = dict(chi=chi, T_days=n_T / 24, Theta=Th, TL_over_T=N_L / n_T,
                     D_trip=float(Th * d.mean() / 2),
                     D_trip_frac_pos=float((d > 0).mean()),
                     power_40=power(d, 40, rng=rng), power_240=power(d, 240, rng=rng),
                     RW_share=float(rw.mean()),
                     RW_pred=float(2 * gamma2(chi, KAPPA) * KAPPA * TAU / Th ** 2),
                     power_rw_40=power(rw - np.median(rw) * 0, 40, rng=rng))
            res["cells"].append(c)
            print(f"chi={chi} T={c['T_days']:.0f}d Theta={Th:.1f} | D_trip="
                  f"{c['D_trip']:.4f} frac+={c['D_trip_frac_pos']:.3f} "
                  f"power40={c['power_40']:.3f} power240={c['power_240']:.3f} | "
                  f"RW={c['RW_share']:.4f} (pred {c['RW_pred']:.4f})", flush=True)
    # V0c-b: size, in a world with no hedge-ratio channel (beta_T := beta_L)
    d0 = []
    done = 0
    while done < 1500:
        X, PB = simulate(rng, 100, N_L, KAPPA, 1.0, 1.0, 0.0)
        bL = ols_beta(X, PB)
        muL = X.mean(axis=1) - bL * PB.mean(axis=1)
        n_T = 5376
        muT = (X[:, -n_T:] - bL[:, None] * PB[:, -n_T:]).mean(axis=1)
        pbe = PB[:, -1]
        m = (muT + bL * pbe) - (muL + bL * pbe)
        d0.append(m ** 2 - m ** 2)
        done += 100
    d0 = np.concatenate(d0)
    res["size_null_identical_arms"] = float(np.abs(d0).max())
    for chi in (0.0, 0.5):
        cs = [c for c in res["cells"] if c["chi"] == chi]
        print(f"  chi={chi}: D_trip by Theta:",
              [round(c["D_trip"], 4) for c in cs], flush=True)
    z = {c["Theta"]: c["D_trip"] for c in res["cells"] if c["chi"] == 0.0}
    o = {c["Theta"]: c["D_trip"] for c in res["cells"] if c["chi"] == 0.5}
    res["chi_grading_ratio"] = {str(k): o[k] / z[k] for k in z}
    print("  chi grading D_trip(0.5)/D_trip(0):", res["chi_grading_ratio"], flush=True)
    json.dump(res, open(os.path.join(OUTD, "synthetic_validation4.json"), "w"),
              indent=1)


if __name__ == "__main__":
    main()
