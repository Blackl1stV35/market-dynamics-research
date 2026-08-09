"""
Problem 7 / OP1 attempt 2 -- ISOLATED test of the DYNAMIC hedge-ratio constant

        C(c, chi) = Q(c) Gamma2 / 2 ,     shortfall_dyn = C * (kappa tau) / Theta^2 .

The point of this script is to check that C is the correct LEADING coefficient, i.e. that

        shortfall_dyn(lambda) / (C lambda)  ->  1   as   lambda := kappa tau / Theta^2 -> 0,

which the end-to-end runs in p7_hr_rate_mc.py cannot show cleanly because there the
static O(1/Theta) channels dominate and lambda cannot be driven small independently.

Design.  Everything except the random-walk wander is switched OFF: the trader is given the
exact s and the exact mu, and only the hedge ratio is estimated.  Then the realised rate
over [0, tau] under the adiabatic hypothesis (H3) is exactly

        R(lambda)/Pi*  =  Int_0^1  E[ Phi( a*(c), sqrt(2 lambda) |E| sqrt(v) xi ; c ) ] dv / Pi*

with xi ~ N(0,1) and E the Brownian functional of claim C1.  E is drawn DIRECTLY from its
Karhunen-Loeve representation (no OU training path, no time discretisation, no Theta), so
this is an exact evaluation of the lambda-expansion and nothing else.

    Wt(r) = sum_k sqrt(lam_k) xi_k phi_k(r),  lam_k = (k pi)^-2,  phi_k = sqrt2 cos(k pi r)
    J = sum lam_k xi_k^2,  P = Wt(1),  Q = Wt(0),  Lp = P^2 - Q^2 + 1
    E = [ chi Lp/2 + sqrt(1-chi^2) sqrt(J) zeta ] / J

The displacement variance at trading-time fraction v is 2 lambda E^2 v, whose average over
v is lambda E[E^2] = lambda Gamma2, giving the predicted loss (Q/2) lambda Gamma2 = C lambda.

Run:  python p7_hr_dynamic_channel.py
"""
import json
import os
import numpy as np
import op1_core as OC

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "p7_hr_dynamic_channel_results.json")
SEED = 909_20260809
G1, G3 = 10.75825784820153, 197.1291381329655


def draw_E(n, chi, rng, K=8000, budget=4_000_000):
    """Exact-in-law draws of the Brownian functional E (spectral truncation at K modes,
    with the O(1/K) tails of J, P, Q added back exactly as in p7_hr_gconstants_verify)."""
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
    out = []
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
        out.append((chi * Lp / 2.0 + np.sqrt(1.0 - chi * chi) * np.sqrt(J) * zeta) / J)
        done += b
    return np.concatenate(out)


def shortfall_dyn(Evals, c, lam, n_v=12, n_xi=24):
    """1 - R/Pi* with only the random-walk wander active.

    The LOSS Pi* - Phi is accumulated directly rather than forming 1 - mean(Phi)/Pi*:
    at lambda = 1e-5 the shortfall is ~1e-4, so the naive difference would lose four
    digits to cancellation."""
    xv, wv = np.polynomial.legendre.leggauss(n_v)
    v = 0.5 * (xv + 1.0)
    wv = 0.5 * wv
    xh, wh = np.polynomial.hermite_e.hermegauss(n_xi)
    wh = wh / np.sqrt(2.0 * np.pi)
    A = OC.a_star(c)
    Pi = OC.Pi_star(c)
    tot, tot2, N = 0.0, 0.0, len(Evals)
    step = 4000
    for i0 in range(0, N, step):
        Ee = np.abs(Evals[i0:i0 + step])[:, None, None]
        sd = Ee * np.sqrt(2.0 * lam) * np.sqrt(v[None, :, None])
        m = sd * xh[None, None, :]
        with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
            val = 2.0 * (2.0 * A - c) / (OC.SQRT2PI * (OC.G(m + A) - OC.G(m - A)))
        val = np.where(np.isfinite(val), val, 0.0)
        per = ((Pi - val) * wh[None, None, :]).sum(axis=2) @ wv     # loss, >= 0
        tot += float(per.sum()); tot2 += float((per ** 2).sum())
    mean = tot / N
    se = float(np.sqrt(max(tot2 / N - mean ** 2, 0.0) / N))
    return mean / Pi, se / Pi


def main():
    rng = np.random.default_rng(SEED)
    res = {"cells": []}
    n_draw = 150_000
    print("Isolated dynamic channel:  shortfall vs  C * lambda,  lambda = kappa tau / Theta^2")
    print("(only the hedge ratio is estimated; s and mu are given exactly)\n")
    for c in (0.3, 1.0):
        for chi in (0.0, 0.5):
            Ev = draw_E(n_draw, chi, rng)
            Gam2 = (1 - chi ** 2) * G1 + chi ** 2 / 4 * G3
            C = OC.Qcurv(c) * Gam2 / 2.0
            print(f"c = {c}, chi = {chi}:   Gamma2 = {Gam2:.4f} "
                  f"(MC E[E^2] = {np.mean(Ev**2):.4f}),  C = {C:.4f}")
            print(f"    {'lambda':>10} {'disp var':>10} {'shortfall':>12} {'se':>10} "
                  f"{'C*lambda':>11} {'ratio':>8}")
            for lam in (1e-5, 3e-5, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2):
                sf, se = shortfall_dyn(Ev, c, lam)
                pred = C * lam
                res["cells"].append({"c": c, "chi": chi, "lambda": lam, "shortfall": sf,
                                     "se": se, "pred": pred, "ratio": sf / pred,
                                     "disp_var": Gam2 * lam, "C": C, "Gamma2": Gam2,
                                     "n_draw": n_draw})
                print(f"    {lam:>10.1e} {Gam2*lam:>10.2e} {sf:>12.6f} {se:>10.6f} "
                      f"{pred:>11.6f} {sf/pred:>8.4f}", flush=True)
            print()
    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)
    print(f"written: {OUT}")


if __name__ == "__main__":
    main()
