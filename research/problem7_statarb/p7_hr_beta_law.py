"""
Problem 7 / OP1 attempt 2 -- Monte-Carlo verification of the hedge-ratio error law.

Model M (attempt2_hedgeratio.md section 2):
    dP^B_t = sigma_B dW^B_t                                   (leg B: driftless I(1))
    X_t    = P^A_t - beta0 P^B_t,   dX = kappa(mu - X)dt + sigma dW,   d<W,W^B> = chi dt
Training window [-T, 0] sampled at spacing Delta (n = T/Delta points).
Engle-Granger step 1: OLS of P^A on (1, P^B) over the window  =>  beta_hat, and
                      mu_hat = OLS intercept = mean of the residual X_hat = P^A - beta_hat P^B.

CLAIMS UNDER TEST (Prop 2 and Lemma 3 of the note), with Theta := kappa T:

  (C1)  e := beta_hat - beta0 = sigma/(kappa sigma_B T) * E + O_p(T^{-3/2}),
        E = [ chi Lp/2 + sqrt(1-chi^2) sqrt(J) zeta ] / J        (Brownian functionals)
  (C2)  nu_0 := -(e/s) * (P^B_0 - mean P^B) satisfies  Theta E[nu_0^2] / 2 -> Gamma0
  (C3)  sigma_nu := |e| sigma_B / (s sqrt(kappa)) satisfies  Theta^2 E[sigma_nu^2]/2 -> Gamma2
  (C4)  m0 := (mean X - mu)/s satisfies  -Theta E[m0 nu_0] / 2 -> Gamma1
  (C5)  the OLS residual variance is biased DOWN:
            E[s_hat_resid^2]/s^2 = E[s_hat_X^2]/s^2 - 2 E[E^2 J]/Theta,
        E[E^2 J] = (1-chi^2) + chi^2/4 E[Lp^2/J]  ("the cointegrating regressor costs
        the equivalent of 2/kappa of data, not one observation")
  (C6)  the Gaussian part of E scales with the sampling factor phi_mu(kappa Delta),
        so Gamma0, Gamma2 -> phi_mu * Gamma0, phi_mu * Gamma2 at chi = 0.

Exact constants from p7_hr_constants_exact.py (re-verified independently 2026-08-09 by
p7_hr_gconstants_verify.py):
    g1 = 10.75825785, g2 = 2 (exact), g3 = 197.1291381, g4 = 37.53561312, g5 = 3.374354567
    Gamma0 = (1-chi^2) g2 + chi^2/4 g4,  Gamma1 = chi^2/2 g5,  Gamma2 = (1-chi^2) g1 + chi^2/4 g3

TWO PREDICTION BUGS IN THE PRESERVED VERSION OF THIS FILE, fixed 2026-08-09:
  * E[E] was predicted as chi/2.  It is chi*g1/2:  E[E] = (chi/2) E[Lp/J] and
    E[Lp/J] = E[1/J] = g1, because the time reversal r -> 1-r maps Wt(r) -> Wt(1-r) in
    law, fixing J and swapping the two endpoints, so E[(Wt(1)^2 - Wt(0)^2)/J] = 0.
  * Gamma0 and Gamma2 were predicted as NaN whenever chi != 0 (the sampling factor
    phi_mu was only applied at chi = 0).  phi_mu multiplies the (1-chi^2) part -- the
    Gaussian/orthogonal part of E, whose conditional variance is the long-run variance
    of the OU sampled at spacing Delta.  The chi^2 part's Delta-dependence is NOT
    derived here; all chi != 0 cells therefore run at kappa*Delta = 0.05, where
    phi_mu = 1.000208, so any such correction is bounded by 2e-4 and invisible.

ALSO NEW (2026-08-09), and used as an extra check below:
    g4/4 + g5 - g2 - g1 = 0  EXACTLY  =>  Gamma0 + 2 Gamma1 = 2 + g1 chi^2 ,
so the entire *static* hedge-ratio penalty is carried by the single constant g1.
"""
import json
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "p7_hr_beta_law_results.json")
SEED = 20260807

G1, G2, G3, G4, G5 = 10.75825784820153, 2.0, 197.1291381329655, 37.53561312480432, 3.374354567000453
# E[Lp^2 / J] : needed for (C5) at chi != 0; computed alongside in the exact script's basis.
# Int (u/sinh u)^{1/2} * u * [4(S1^2-S2^2)+1] du  -- recomputed here by the same quadrature.


def E_Lp2_over_J():
    import mpmath as mp
    mp.mp.dps = 30

    def f(u):
        u = mp.mpf(u)
        if u < mp.mpf("1e-12"):
            S1, S2, L = mp.mpf(1) / 3, -mp.mpf(1) / 6, mp.mpf(1)
        else:
            S1 = mp.coth(u) / u - 1 / u ** 2
            S2 = 1 / (u * mp.sinh(u)) - 1 / u ** 2
            L = mp.sqrt(u / mp.sinh(u))
        return L * (4 * (S1 ** 2 - S2 ** 2) + 1) * u
    return float(mp.quad(f, [0, 1, 5, 20, 60, mp.inf]))


def phi_mu(x):
    x = float(x)
    return 1.0 if x < 1e-9 else (x / 2.0) / np.tanh(x / 2.0)


def gammas(chi, pm=1.0):
    """(Gamma0, Gamma1, Gamma2) at correlation chi and sampling factor pm = phi_mu(kappa*Delta).
    pm multiplies the (1-chi^2) [orthogonal-Gaussian] part only."""
    c2 = chi * chi
    return ((1 - c2) * pm * G2 + c2 / 4 * G4,
            c2 / 2 * G5,
            (1 - c2) * pm * G1 + c2 / 4 * G3)


def var_mean_ar1(rho, npts):
    """Exact Var(sample mean)/s^2 for a stationary AR(1) with npts observations."""
    return (1.0 / npts) * ((1 + rho) / (1 - rho)
                           - 2 * rho * (1 - rho ** npts) / (npts * (1 - rho) ** 2))


def simulate(kappa, sigma, sigma_B, chi, T, dt, n_rep, rng, budget=2_000_000):
    """Exact-transition simulation of (X, P^B) on [-T,0]; returns per-path statistics."""
    n = int(round(T / dt))
    s = sigma / np.sqrt(2.0 * kappa)
    ed = np.exp(-kappa * dt)
    var_I = (1.0 - np.exp(-2.0 * kappa * dt)) / (2.0 * kappa)      # Var of the OU noise integral
    cov_IB = (1.0 - ed) / kappa                                     # Cov(int e^{-k.} dW^B, dW^B)
    # joint (dW^B, I_B): 2x2 covariance [[dt, cov],[cov, var_I]]
    C = np.array([[dt, cov_IB], [cov_IB, var_I]])
    Lc = np.linalg.cholesky(C)

    keys = ("e", "e2", "nu0", "nu02", "m0", "m02", "m0nu0", "mhat2",
            "sres2", "sX2", "Escal", "Escal2", "residdef")
    acc = {k: 0.0 for k in keys}
    acc2 = {k: 0.0 for k in keys}
    acc["one"] = 0.0
    chunk = max(20, int(budget // max(n, 1)))
    done = 0
    while done < n_rep:
        b = min(chunk, n_rep - done)
        z = rng.standard_normal((b, n, 2))
        zz = z @ Lc.T                                               # (dW^B, I_B)
        dWB, I_B = zz[:, :, 0], zz[:, :, 1]
        I_perp = rng.standard_normal((b, n)) * np.sqrt(var_I)
        I = chi * I_B + np.sqrt(1.0 - chi * chi) * I_perp

        # OU, started in stationarity at t = -T
        X = np.empty((b, n + 1))
        X[:, 0] = rng.standard_normal(b) * s
        # P^B, started at 0
        PB = np.empty((b, n + 1))
        PB[:, 0] = 0.0
        Xc = X[:, 0].copy()
        for j in range(n):
            Xc = Xc * ed + sigma * I[:, j]
            X[:, j + 1] = Xc
        PB[:, 1:] = np.cumsum(sigma_B * dWB, axis=1)

        # ---- OLS of P^A = X + beta0 P^B on (1, P^B); beta0 drops out of e
        PBm = PB.mean(axis=1, keepdims=True)
        Xm = X.mean(axis=1, keepdims=True)
        tPB = PB - PBm
        tX = X - Xm
        Sxx = (tPB * tPB).sum(axis=1)
        e = (tPB * tX).sum(axis=1) / Sxx                            # beta_hat - beta0
        resid = tX - e[:, None] * tPB
        sres2 = (resid ** 2).sum(axis=1) / (n + 1)
        sX2 = (tX ** 2).sum(axis=1) / (n + 1)

        m0 = Xm[:, 0] / s                                           # (mean X - mu)/s, mu = 0
        nu0 = -(e / s) * tPB[:, -1]                                 # tPB[:,-1] = P^B_0 - mean
        mhat = m0 - nu0
        Escal = e * (kappa * sigma_B * T / sigma)                   # should be =_d  E

        for k, v in (("e", e), ("e2", e ** 2), ("nu0", nu0), ("nu02", nu0 ** 2),
                     ("m0", m0), ("m02", m0 ** 2), ("m0nu0", m0 * nu0), ("mhat2", mhat ** 2),
                     ("sres2", sres2), ("sX2", sX2), ("Escal", Escal), ("Escal2", Escal ** 2),
                     ("residdef", (sX2 - sres2) / s ** 2)):
            acc[k] += float(v.sum())
            acc2[k] += float((v ** 2).sum())
        acc["one"] += b
        done += b
    N = acc["one"]
    out = {k: acc[k] / N for k in keys}
    se = {k: float(np.sqrt(max(acc2[k] / N - (acc[k] / N) ** 2, 0.0) / N)) for k in keys}
    return out, se, N


def main():
    rng = np.random.default_rng(SEED)
    res = {"cells": []}
    elp2j = E_Lp2_over_J()
    res["E_Lp2_over_J"] = elp2j

    # (kappa, sigma, sigma_B, chi, Theta, kappa*dt, n_rep)
    cells = [
        (1.0, 1.0, 1.0, 0.0, 100.0, 0.05, 60000),
        (1.0, 1.0, 1.0, 0.0, 400.0, 0.05, 60000),
        (1.0, 1.0, 1.0, 0.0, 1600.0, 0.05, 20000),   # Theta-convergence of the O(Theta^-1/2) rem.
        (1.0, 1.0, 3.0, 0.0, 400.0, 0.05, 60000),    # sigma_B changed: constants must be invariant
        (2.5, 0.7, 0.4, 0.0, 400.0, 0.05, 60000),    # different kappa, sigma
        (1.0, 1.0, 1.0, 0.5, 400.0, 0.05, 60000),
        (1.0, 1.0, 1.0, -0.5, 400.0, 0.05, 60000),   # must match chi = +0.5 (everything is chi^2)
        (1.0, 1.0, 1.0, 0.8, 400.0, 0.05, 60000),
        (1.0, 1.0, 1.0, 0.5, 1600.0, 0.05, 20000),
        (1.0, 1.0, 1.0, 0.0, 400.0, 1.0, 60000),     # coarse sampling: phi_mu(1) factor
        (1.0, 1.0, 1.0, 0.0, 400.0, 2.0, 60000),     # coarser still: phi_mu(2)
    ]
    for kappa, sigma, sigma_B, chi, Theta, kdt, n_rep in cells:
        T = Theta / kappa
        dt = kdt / kappa
        s = sigma / np.sqrt(2 * kappa)
        n = int(round(T / dt))
        st, se, N = simulate(kappa, sigma, sigma_B, chi, T, dt, n_rep, rng)
        pm = phi_mu(kdt)
        Gam0, Gam1, Gam2 = gammas(chi, pm)
        # exact discrete-sample-mean variance for the m0 channel (npts = n+1 points used)
        pm_exact = Theta / 2.0 * var_mean_ar1(np.exp(-kdt), n + 1)
        sc2 = sigma_B ** 2 / (s ** 2 * kappa)
        emp = {
            "Gamma0": Theta * st["nu02"] / 2.0,
            "Gamma1": -Theta * st["m0nu0"] / 2.0,
            "Gamma2": Theta ** 2 * st["e2"] * sc2 / 2.0,
            "E_mean": st["Escal"],
            "E2": st["Escal2"],
            "Gamma0_plus_2Gamma1": Theta * (st["nu02"] - 2 * st["m0nu0"]) / 2.0,
            "mhat2_scaled": Theta * st["mhat2"] / 2.0,
            "m02_scaled": Theta * st["m02"] / 2.0,
            "resid_var_deficit_x_Theta": Theta * st["residdef"],
        }
        emp_se = {
            "Gamma0": Theta * se["nu02"] / 2.0,
            "Gamma1": Theta * se["m0nu0"] / 2.0,
            "Gamma2": Theta ** 2 * se["e2"] * sc2 / 2.0,
            "E_mean": se["Escal"],
            "E2": se["Escal2"],
            "Gamma0_plus_2Gamma1": float("nan"),
            "mhat2_scaled": Theta * se["mhat2"] / 2.0,
            "m02_scaled": Theta * se["m02"] / 2.0,
            "resid_var_deficit_x_Theta": Theta * se["residdef"],
        }
        pred = {
            "Gamma0": Gam0,
            "Gamma1": Gam1,
            "Gamma2": Gam2,
            "E_mean": chi * G1 / 2.0,
            "E2": Gam2,
            # exact identity g4/4 + g5 - g2 - g1 = 0  =>  Gamma0 + 2 Gamma1 = 2 pm + g1 chi^2
            #                                             (pm on the (1-chi^2) part only)
            "Gamma0_plus_2Gamma1": (1 - chi ** 2) * pm * G2 + chi ** 2 * (G2 + G1),
            "mhat2_scaled": pm_exact + Gam0 + 2 * Gam1,
            "m02_scaled": pm_exact,
            "resid_var_deficit_x_Theta": 2.0 * ((1 - chi * chi) * pm + chi * chi / 4 * elp2j),
        }
        res["cells"].append({"kappa": kappa, "sigma": sigma, "sigma_B": sigma_B, "chi": chi,
                             "Theta": Theta, "kappa_dt": kdt, "n_rep": N, "phi_mu": pm,
                             "emp": emp, "emp_se": emp_se, "pred": pred})
        print(f"kappa={kappa} sig={sigma} sigB={sigma_B} chi={chi:+.1f} Theta={Theta:.0f} "
              f"k*dt={kdt}  (n_rep={N}, n_obs={n})")
        for k in ("E_mean", "E2", "Gamma2", "Gamma0", "Gamma1", "Gamma0_plus_2Gamma1",
                  "m02_scaled", "mhat2_scaled", "resid_var_deficit_x_Theta"):
            z = ((emp[k] - pred[k]) / emp_se[k]) if emp_se[k] and emp_se[k] == emp_se[k] \
                else float("nan")
            print(f"    {k:<26s} emp={emp[k]:11.5f} +-{emp_se[k]:9.5f}   "
                  f"pred={pred[k]:11.5f}   z={z:+6.2f}")
        print(flush=True)

    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)
    print(f"written: {OUT}")


if __name__ == "__main__":
    main()
