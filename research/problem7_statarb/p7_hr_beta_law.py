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

Exact constants from p7_hr_constants_exact.py:
    g1 = 10.75825785, g2 = 2 (exact), g3 = 197.1291381, g4 = 37.53561312, g5 = 3.374354567
    Gamma0 = (1-chi^2) g2 + chi^2/4 g4,  Gamma1 = chi^2/2 g5,  Gamma2 = (1-chi^2) g1 + chi^2/4 g3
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


def gammas(chi):
    c2 = chi * chi
    return ((1 - c2) * G2 + c2 / 4 * G4, c2 / 2 * G5, (1 - c2) * G1 + c2 / 4 * G3)


def simulate(kappa, sigma, sigma_B, chi, T, dt, n_rep, rng, chunk=400):
    """Exact-transition simulation of (X, P^B) on [-T,0]; returns per-path statistics."""
    n = int(round(T / dt))
    s = sigma / np.sqrt(2.0 * kappa)
    ed = np.exp(-kappa * dt)
    var_I = (1.0 - np.exp(-2.0 * kappa * dt)) / (2.0 * kappa)      # Var of the OU noise integral
    cov_IB = (1.0 - ed) / kappa                                     # Cov(int e^{-k.} dW^B, dW^B)
    # joint (dW^B, I_B): 2x2 covariance [[dt, cov],[cov, var_I]]
    C = np.array([[dt, cov_IB], [cov_IB, var_I]])
    Lc = np.linalg.cholesky(C)

    acc = {k: 0.0 for k in ("e", "e2", "nu0", "nu02", "m0", "m02", "m0nu0", "mhat2",
                            "sres2", "sX2", "one", "Escal", "Escal2")}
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
                     ("sres2", sres2), ("sX2", sX2), ("Escal", Escal), ("Escal2", Escal ** 2)):
            acc[k] += float(v.sum())
        acc["one"] += b
        done += b
    N = acc["one"]
    return {k: acc[k] / N for k in acc if k != "one"}, N


def main():
    rng = np.random.default_rng(SEED)
    res = {"cells": []}
    elp2j = E_Lp2_over_J()
    res["E_Lp2_over_J"] = elp2j

    # (kappa, sigma, sigma_B, chi, Theta, kappa*dt)
    cells = [
        (1.0, 1.0, 1.0, 0.0, 100.0, 0.02),
        (1.0, 1.0, 1.0, 0.0, 400.0, 0.02),
        (1.0, 1.0, 1.0, 0.0, 1600.0, 0.05),
        (1.0, 1.0, 3.0, 0.0, 400.0, 0.02),      # sigma_B changed: all constants must be invariant
        (2.5, 0.7, 0.4, 0.0, 400.0, 0.02),      # different kappa, sigma
        (1.0, 1.0, 1.0, 0.5, 400.0, 0.02),
        (1.0, 1.0, 1.0, -0.5, 400.0, 0.02),
        (1.0, 1.0, 1.0, 0.8, 400.0, 0.02),
        (1.0, 1.0, 1.0, 0.0, 400.0, 1.0),       # coarse sampling: phi_mu(1) factor
        (1.0, 1.0, 1.0, 0.0, 400.0, 2.0),       # coarser still: phi_mu(2)
    ]
    n_rep = 40000
    for kappa, sigma, sigma_B, chi, Theta, kdt in cells:
        T = Theta / kappa
        dt = kdt / kappa
        s = sigma / np.sqrt(2 * kappa)
        st, N = simulate(kappa, sigma, sigma_B, chi, T, dt, n_rep, rng)
        Gam0, Gam1, Gam2 = gammas(chi)
        pm = phi_mu(kdt)
        emp = {
            "Gamma0_emp": Theta * st["nu02"] / 2.0,
            "Gamma1_emp": -Theta * st["m0nu0"] / 2.0,
            "Gamma2_emp": Theta ** 2 * (st["e2"] * sigma_B ** 2 / (s ** 2 * kappa)) / 2.0,
            "E_mean_emp": st["Escal"],
            "E2_emp": st["Escal2"],
            "mhat2_scaled": Theta * st["mhat2"] / 2.0,
            "m02_scaled": Theta * st["m02"] / 2.0,
            "resid_var_deficit_x_Theta": Theta * (st["sX2"] - st["sres2"]) / s ** 2,
        }
        pred = {
            "Gamma0": Gam0 * (pm if chi == 0 else float("nan")),
            "Gamma1": Gam1,
            "Gamma2": Gam2 * (pm if chi == 0 else float("nan")),
            "E_mean": chi / 2.0,
            "E2": Gam2,
            "mhat2_scaled": (pm + 2 * Gam1 + Gam0 * (pm if chi == 0 else 1.0)),
            "m02_scaled": pm,
            "resid_var_deficit_x_Theta": 2.0 * ((1 - chi * chi) + chi * chi / 4 * elp2j)
                                         * (pm if chi == 0 else 1.0),
        }
        res["cells"].append({"kappa": kappa, "sigma": sigma, "sigma_B": sigma_B, "chi": chi,
                             "Theta": Theta, "kappa_dt": kdt, "n_rep": N,
                             "emp": emp, "pred": pred})
        print(f"kappa={kappa} sig={sigma} sigB={sigma_B} chi={chi:+.1f} Theta={Theta:.0f} "
              f"k*dt={kdt}  (n={N})")
        for k in ("Gamma0", "Gamma1", "Gamma2", "E_mean", "E2", "mhat2_scaled",
                  "m02_scaled", "resid_var_deficit_x_Theta"):
            ek = k + "_emp" if k + "_emp" in emp else k
            print(f"    {k:<30s} emp={emp[ek]:12.5f}   pred={pred[k]:12.5f}")
        print()

    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)
    print(f"written: {OUT}")


if __name__ == "__main__":
    main()
