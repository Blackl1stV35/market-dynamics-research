"""
Synthetic ground-truth validation, RUN BEFORE any held-out quantity exists.

Model M (attempt2_hedgeratio.md section 1), simulated by its EXACT bar transition
(no Euler sub-stepping):

    dP^B = sigma_B dW^B                      (leg B: driftless I(1))
    dX   = kappa(mu - X)dt + sigma dW,  d<W,W^B> = chi dt
    P^A  = X + beta0 P^B

Trader: Engle-Granger step 1 (OLS of P^A on (1, P^B)) on a window of n bars.

V0  does the pipeline recover Gamma_2 = E[E^2] = (1-chi^2) g1 phi_mu + chi^2 g3/4 ?
    (the number the whole hedge-ratio channel is carried by; attempt2 section 11.2
     measured 10.561 at Theta=400 / chi=0 against the limit 10.7583, so a ~2 %
     finite-Theta deficit is EXPECTED and must be reproduced, not fitted away)
V1  the nested beta0-proxy: on real data beta0 is unknown, so e is estimated as
    beta_T - beta_TL with T_L >> T on a window ending at the same anchor.  Measure
    Lambda := E[(beta_T-beta_TL)^2]/E[(beta_T-beta0)^2] as a function of T_L/T, chi.
V2  size of the chi-grading test when the truth is chi = 0 for every pair but chi is
    ESTIMATED per pair (does estimation of chi manufacture the predicted grading?)
V3  drift contamination: leg B with a drift at the pre-registered gate threshold.
V4  power of the 4-channel-vs-2-channel discrimination at the real design geometry.

Seed 20260811.  float64 for every regression (the OLS is on levels); float32 only
for stored null arrays.  No multiprocessing (vectorised over replications, chunked
to keep peak RSS under ~200 MB).
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUTD = os.path.join(HERE, "results")
G1, G2c, G3 = 10.758257848201532, 2.0, 197.129138132965
SEED = 20260811


def phi_mu(x):
    return (x / 2.0) / np.tanh(x / 2.0) if x > 0 else 1.0


def gamma2(chi, kdt):
    return (1 - chi ** 2) * G1 * phi_mu(kdt) + chi ** 2 * G3 / 4.0


def gamma0(chi, kdt):
    # Gamma_0 + 2 Gamma_1 = 2 phi_mu (1-chi^2) + (2+g1) chi^2   (Theorem 4)
    return 2 * phi_mu(kdt) * (1 - chi ** 2) + (2 + G1) * chi ** 2


def simulate(rng, reps, n, kappa, s, sigB, chi, driftB=0.0):
    """Exact bar transition.  Returns X (reps,n) and PB (reps,n), float64."""
    ek = np.exp(-kappa)
    sd_i = s * np.sqrt(1 - ek ** 2)
    r = np.sqrt(2.0) * (1 - ek) / (np.sqrt(kappa) * np.sqrt(1 - ek ** 2))
    rho = np.clip(chi * r, -0.999999, 0.999999)
    z1 = rng.standard_normal((reps, n))
    z2 = rng.standard_normal((reps, n))
    dPB = sigB * z1 + driftB
    PB = np.cumsum(dPB, axis=1)
    inn = sd_i * (rho * z1 + np.sqrt(1 - rho ** 2) * z2)
    X = np.empty((reps, n))
    x = rng.standard_normal(reps) * s          # stationary start
    for i in range(n):
        x = ek * x + inn[:, i]
        X[:, i] = x
    return X, PB


def ols_beta(Y, Z):
    """Vectorised OLS slope of Y on (1, Z), row-wise."""
    Zc = Z - Z.mean(axis=1, keepdims=True)
    Yc = Y - Y.mean(axis=1, keepdims=True)
    return (Zc * Yc).sum(axis=1) / (Zc * Zc).sum(axis=1)


def v0(rng, cells, reps=6000, chunk=500):
    out = []
    for (kappa, n, chi) in cells:
        s, sigB = 1.0, 1.0
        acc = []
        acc_m = []
        for _ in range(0, reps, chunk):
            X, PB = simulate(rng, chunk, n, kappa, s, sigB, chi)
            PA = X + 0.0 * PB
            b = ols_beta(PA, PB)
            e = b                                    # beta0 = 0
            acc.append(e)
            # realised location error m_hat = (mu_hat + e*PB_0 - mu)/s at the anchor
            mu_hat = PA.mean(axis=1) - b * PB.mean(axis=1)
            m_hat = (mu_hat + b * PB[:, -1]) / s
            acc_m.append(m_hat)
        e = np.concatenate(acc)
        m = np.concatenate(acc_m)
        T = float(n)
        Theta = kappa * T
        g2_emp = float(np.mean(e ** 2) * sigB ** 2 * kappa * T ** 2 / (2 * s ** 2))
        g2_pred = gamma2(chi, kappa)
        loc_emp = float(Theta * np.mean(m ** 2) / 2.0)
        loc_pred = 1 * phi_mu(kappa) + gamma0(chi, kappa)
        out.append(dict(kappa=kappa, n=n, Theta=Theta, chi=chi,
                        Gamma2_emp=g2_emp, Gamma2_pred=g2_pred,
                        ratio=g2_emp / g2_pred,
                        se=float(np.std(e ** 2, ddof=1) / np.sqrt(e.size)
                                 * sigB ** 2 * kappa * T ** 2 / (2 * s ** 2)),
                        loc_emp=loc_emp, loc_pred=loc_pred,
                        loc_ratio=loc_emp / loc_pred, reps=reps))
        print("V0", out[-1], flush=True)
    return out


def v1(rng, kappa, n_T, ratios, chis, reps=6000, chunk=500):
    out = []
    for chi in chis:
        for rr in ratios:
            n_L = n_T * rr
            acc_e, acc_d = [], []
            for _ in range(0, reps, chunk):
                X, PB = simulate(rng, chunk, n_L, kappa, 1.0, 1.0, chi)
                PA = X
                bL = ols_beta(PA, PB)
                bT = ols_beta(PA[:, -n_T:], PB[:, -n_T:])
                acc_e.append(bT)
                acc_d.append(bT - bL)
            e = np.concatenate(acc_e)
            d = np.concatenate(acc_d)
            lam = float(np.mean(d ** 2) / np.mean(e ** 2))
            out.append(dict(chi=chi, TL_over_T=rr, n_T=n_T, Theta_T=kappa * n_T,
                            Lambda=lam,
                            se=float(np.std(d ** 2, ddof=1) / np.sqrt(d.size)
                                     / np.mean(e ** 2)),
                            Gamma2_from_proxy=float(np.mean(d ** 2) * kappa
                                                    * n_T ** 2 / 2.0),
                            Gamma2_true=gamma2(chi, kappa)))
            print("V1", out[-1], flush=True)
    return out


def v2(rng, kappa, n_T, n_L, npairs=6, nanchor=30, runs=400):
    """Size of the chi-grading test when the truth is chi = 0 everywhere.

    Statistic: OLS slope of log(Gamma2_hat_pair) on chi_hat_pair^2 across pairs,
    where BOTH are estimated from the same simulated data.  Under the theorem the
    slope is +log(G3/4 / (G1)) > 0 ; under chi = 0 truth it must be centred on 0.
    """
    slopes = []
    for _ in range(runs):
        gs, cs = [], []
        for _p in range(npairs):
            X, PB = simulate(rng, nanchor, n_L, kappa, 1.0, 1.0, 0.0)
            PA = X
            bL = ols_beta(PA, PB)
            bT = ols_beta(PA[:, -n_T:], PB[:, -n_T:])
            d = bT - bL
            gs.append(np.mean(d ** 2) * kappa * n_T ** 2 / 2.0)
            r = PA[:, -n_T:] - bT[:, None] * PB[:, -n_T:]
            dr = np.diff(r, axis=1)
            dx = np.diff(PB[:, -n_T:], axis=1)
            ch = np.mean([np.corrcoef(dr[i], dx[i])[0, 1] for i in range(nanchor)])
            cs.append(ch)
        gs, cs = np.array(gs), np.array(cs) ** 2
        cc = cs - cs.mean()
        slopes.append(float((cc * (np.log(gs) - np.log(gs).mean())).sum()
                            / max((cc * cc).sum(), 1e-12)))
    sl = np.array(slopes, dtype=np.float32)
    return dict(mean_slope=float(sl.mean()), sd=float(sl.std(ddof=1)),
                q05=float(np.quantile(sl, 0.05)), q50=float(np.quantile(sl, 0.5)),
                q95=float(np.quantile(sl, 0.95)),
                frac_pos=float((sl > 0).mean()), runs=runs, npairs=npairs,
                nanchor=nanchor,
                theorem_slope=float(np.log(G3 / 4.0) - np.log(G1)))


def v3(rng, kappa, n_T, n_L, chi, tns, reps=4000, chunk=500):
    """Leg-B drift contamination at drift-to-noise levels tn = |mu_B| sqrt(n)/sigma_B."""
    out = []
    for tn in tns:
        driftB = tn / np.sqrt(n_T)
        acc = []
        for _ in range(0, reps, chunk):
            X, PB = simulate(rng, chunk, n_L, kappa, 1.0, 1.0, chi, driftB=driftB)
            bL = ols_beta(X, PB)
            bT = ols_beta(X[:, -n_T:], PB[:, -n_T:])
            acc.append(bT - bL)
        d = np.concatenate(acc)
        out.append(dict(drift_tn=tn, chi=chi,
                        Gamma2_proxy=float(np.mean(d ** 2) * kappa * n_T ** 2 / 2.0)))
        print("V3", out[-1], flush=True)
    return out


def main():
    os.makedirs(OUTD, exist_ok=True)
    rng = np.random.default_rng(SEED)
    res = {}
    res["V0"] = v0(rng, [(0.05, 2000, 0.0), (0.05, 8000, 0.0),
                         (0.05, 8000, 0.5), (0.05, 8000, 0.8),
                         (0.01, 5376, 0.0), (0.01, 5376, 0.5)])
    res["V1"] = v1(rng, 0.05, 2000, [2, 4, 8], [0.0, 0.5])
    res["V2"] = v2(rng, 0.05, 2000, 8000)
    print("V2", res["V2"], flush=True)
    res["V3"] = v3(rng, 0.05, 2000, 8000, 0.0, [0.0, 0.75, 1.5, 3.0])
    with open(os.path.join(OUTD, "synthetic_validation.json"), "w") as f:
        json.dump(res, f, indent=1)
    print("done", flush=True)


if __name__ == "__main__":
    main()
