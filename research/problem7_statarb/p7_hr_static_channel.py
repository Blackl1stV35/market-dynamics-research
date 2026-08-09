"""
Problem 7 / OP1 attempt 2 -- ISOLATED test of the STATIC location constant

        A_loc + B  =  Q(c) [ phi_mu + Gamma0 + 2 Gamma1 ]  =  Q(c) [ 3 + g1 chi^2 ]
                                                              (continuous record, Theorem 4)

Companion to p7_hr_dynamic_channel.py, same idea: switch everything else off and draw the
Brownian functionals DIRECTLY from their limit law, so that the only approximation under test
is the 1/Theta expansion itself -- no OU training path, no time discretisation, no Theta-
dependent remainder from Proposition 1.

The trader is given the exact s; only the location is wrong, and it is wrong by

        m_hat = sqrt(2/Theta) * M ,      M := xi + E * Wt(1) ,
        xi    := chi W^c(1) + sqrt(1-chi^2) V(1) ,      E := [chi Lp/2 + sqrt(1-chi^2) sqrt(J) zeta]/J

with zeta and V(1) independent standard normals, independent of W^c.  (They ARE independent of
each other given W^c: Cov(Int Wt dV, V(1)) = Int_0^1 Wt(r) dr = 0 because Wt is demeaned --
the same cancellation that kills the (1-chi^2) part of Gamma1.)

Two things are tested at once:
  (T-A)  E[M^2] = 1 + Gamma0 + 2 Gamma1 = 3 + g1 chi^2       <- Theorem 4, directly
  (T-B)  shortfall(Theta) / ( Q(c)(3 + g1 chi^2) / Theta ) -> 1  as Theta -> infinity

Run:  python p7_hr_static_channel.py
"""
import json
import os
import numpy as np
import op1_core as OC

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "p7_hr_static_channel_results.json")
SEED = 5150_20260809
G1, G2, G3, G4, G5 = 10.75825784820153, 2.0, 197.1291381329655, 37.53561312480432, 3.374354567000453


def draw_M(n, chi, rng, K=8000, budget=4_000_000):
    """Exact-in-law draws of M = xi + E Wt(1)  (spectral truncation at K, tails added back)."""
    k = np.arange(1, K + 1)
    lam = 1.0 / (k * np.pi) ** 2
    p = np.sqrt(2.0) * (-1.0) ** k / (k * np.pi)
    q = np.sqrt(2.0) / (k * np.pi)
    J_tail = 1.0 / 6.0 - float(lam.sum())
    vP = 1.0 / 3.0 - float((p ** 2).sum())
    cPQ = -1.0 / 6.0 - float((p * q).sum())
    wt, Vt = np.linalg.eigh(np.array([[vP, cPQ], [cPQ, vP]]))
    Lt = Vt @ np.diag(np.sqrt(np.maximum(wt, 0.0)))
    chunk = max(1, int(budget // K))
    outM, outE = [], []
    done = 0
    while done < n:
        b = min(chunk, n - done)
        xi = rng.standard_normal((b, K))
        J = (xi * xi) @ lam + J_tail
        zt = rng.standard_normal((b, 2)) @ Lt.T
        P = xi @ p + zt[:, 0]
        Qq = xi @ q + zt[:, 1]
        Lp = P * P - Qq * Qq + 1.0
        zeta = rng.standard_normal(b)
        V1 = rng.standard_normal(b)
        E = (chi * Lp / 2.0 + np.sqrt(1.0 - chi * chi) * np.sqrt(J) * zeta) / J
        xi_ = chi * (P - Qq) + np.sqrt(1.0 - chi * chi) * V1
        outM.append(xi_ + E * P)
        outE.append(E)
        done += b
    return np.concatenate(outM), np.concatenate(outE)


def shortfall_static(M, c, Theta, n_xi=1):
    """1 - R/Pi* with only the location error active; loss accumulated directly."""
    A = OC.a_star(c)
    Pi = OC.Pi_star(c)
    tot, tot2, N = 0.0, 0.0, len(M)
    step = 200_000
    for i0 in range(0, N, step):
        m = M[i0:i0 + step] * np.sqrt(2.0 / Theta)
        with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
            val = 2.0 * (2.0 * A - c) / (OC.SQRT2PI * (OC.G(m + A) - OC.G(m - A)))
        val = np.where(np.isfinite(val), val, 0.0)
        per = Pi - val
        tot += float(per.sum()); tot2 += float((per ** 2).sum())
    mean = tot / N
    se = float(np.sqrt(max(tot2 / N - mean ** 2, 0.0) / N))
    return mean / Pi, se / Pi


def main():
    rng = np.random.default_rng(SEED)
    res = {"cells": [], "theorem4": []}
    n_draw = 4_000_000
    print("Isolated static location channel.  Predicted shortfall = Q(c)(3 + g1 chi^2)/Theta")
    print("(only the location is wrong; s is given exactly; no wander)\n")
    for chi in (0.0, 0.5, 0.8):
        M, E = draw_M(n_draw, chi, rng)
        m2 = float(np.mean(M ** 2))
        m2se = float(np.std(M ** 2) / np.sqrt(len(M)))
        pred_m2 = 3.0 + G1 * chi ** 2
        res["theorem4"].append({"chi": chi, "E_M2": m2, "se": m2se, "pred": pred_m2,
                                "z": (m2 - pred_m2) / m2se, "n": len(M),
                                "E_E2": float(np.mean(E ** 2)),
                                "Gamma2_pred": (1 - chi ** 2) * G1 + chi ** 2 / 4 * G3})
        print(f"chi = {chi}:  (T-A) E[M^2] = {m2:.4f} +- {m2se:.4f}   "
              f"vs 3 + g1 chi^2 = {pred_m2:.4f}   z = {(m2-pred_m2)/m2se:+.2f}")
        for c in (0.3, 1.0):
            Q = OC.Qcurv(c)
            print(f"   c = {c} (Q = {Q:.4f}):  {'Theta':>9} {'shortfall':>12} {'se':>10} "
                  f"{'pred':>12} {'ratio':>8}")
            for Theta in (25.0, 50.0, 100.0, 400.0, 1600.0, 6400.0, 25600.0):
                sf, se = shortfall_static(M, c, Theta)
                pred = Q * pred_m2 / Theta
                res["cells"].append({"chi": chi, "c": c, "Theta": Theta, "shortfall": sf,
                                     "se": se, "pred": pred, "ratio": sf / pred, "Q": Q,
                                     "n": len(M)})
                print(f"                          {Theta:>9.0f} {sf:>12.6f} {se:>10.6f} "
                      f"{pred:>12.6f} {sf/pred:>8.4f}", flush=True)
        print()
    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)
    print(f"written: {OUT}")


if __name__ == "__main__":
    main()
