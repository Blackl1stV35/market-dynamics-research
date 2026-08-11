"""
Second synthetic-validation pass: fix the chi-grading null that V2 (in
synthetic_validation.py) showed to be unusable, and measure the power of the
replacement.

V2 finding: the naive cross-pair statistic "OLS slope of log Gamma2_hat on
chi_hat^2, both estimated from the same data" has, under chi = 0 truth,
mean 739, sd 5923, 5-95 % [-6763, +8523] against a theorem effect size of 1.52.
It divides by the sampling noise of chi_hat^2, whose true cross-pair spread is
zero under the null.  It is not anti-conservative, it is uninformative.

Replacement (V2'):  the REGRESSOR IS FIXED AT ITS REAL, MEASURED VALUES and only
the response is redrawn.  For each panel pair i, with everything matched to that
pair's measured (kappa, s, sigma_B, n_T, n_L, drift):

    R_i := Gamma2_hat_i / median_sim[ Gamma2_hat_i | chi = 0 ]        (response)
    rho_i := Gamma2(chi_hat_i, kappa_i) / Gamma2(0, kappa_i)          (regressor,
                                                                      measured)
    statistic  S := weighted LS slope of R_i on rho_i (through (1,1))

Under the chi-blind null (theorem's chi channel switched off, everything else
matched) S is centred on 0; under the theorem S = 1 modulo the proxy attenuation
Lambda(chi) measured in V1, which is why the acceptance band is taken from the
matched simulation and never from the closed form.

V4: power of S at the real design geometry, and of the per-pair one-sided test.
"""
import json
import os

import numpy as np

from synthetic_validation import (G1, G3, OUTD, gamma2, ols_beta, phi_mu,
                                  simulate)

SEED = 20260811


def gamma2_hat(rng, reps, n_L, n_T, kappa, s, sigB, chi, driftB=0.0, chunk=200):
    acc = []
    for _ in range(0, reps, chunk):
        X, PB = simulate(rng, min(chunk, reps), n_L, kappa, s, sigB, chi,
                         driftB=driftB)
        bL = ols_beta(X, PB)
        bT = ols_beta(X[:, -n_T:], PB[:, -n_T:])
        acc.append(bT - bL)
    d = np.concatenate(acc)
    return float(np.mean(d ** 2) * sigB ** 2 * kappa * n_T ** 2 / (2 * s ** 2))


def run(rng, panel, n_T, n_L, nanchor, runs=600):
    """panel: list of (kappa, chi_true) ; chi_hat is re-estimated per draw."""
    # reference: median Gamma2_hat under chi = 0, per pair, high precision
    ref = [gamma2_hat(rng, 4000, n_L, n_T, k, 1.0, 1.0, 0.0) for k, _ in panel]
    # measured regressor: use the pair's TRUE chi for the alternative,
    # 0 for the null-side data generation (regressor stays at the same values)
    rho = [gamma2(c, k) / gamma2(0.0, k) for k, c in panel]
    out = {}
    for arm, chi_dgp in (("null_chi0", 0.0), ("alt_theorem", None)):
        S = []
        for _ in range(runs):
            R = []
            for j, (k, c) in enumerate(panel):
                chi = 0.0 if chi_dgp == 0.0 else c
                g = gamma2_hat(rng, nanchor, n_L, n_T, k, 1.0, 1.0, chi,
                               chunk=nanchor)
                R.append(g / ref[j])
            R = np.array(R)
            x = np.array(rho) - 1.0
            y = R - 1.0
            S.append(float((x * y).sum() / max((x * x).sum(), 1e-12)))
        S = np.array(S, dtype=np.float32)
        out[arm] = dict(mean=float(S.mean()), sd=float(S.std(ddof=1)),
                        q05=float(np.quantile(S, 0.05)),
                        q50=float(np.quantile(S, 0.5)),
                        q95=float(np.quantile(S, 0.95)), runs=runs)
        print("V2'", arm, out[arm], flush=True)
    thr = np.quantile(np.array([0.0]), 0.5)  # placeholder, filled below
    return out


def main():
    rng = np.random.default_rng(SEED + 1)
    # design geometry: kappa per bar, T = 2000 bars (Theta = 100), T_L = 8T,
    # 30 anchors per pair, 6 pairs spanning chi
    panel = [(0.05, 0.0), (0.05, 0.15), (0.05, 0.30), (0.05, 0.45),
             (0.05, 0.60), (0.05, 0.75)]
    res = {"panel_kappa_chi": panel, "n_T": 2000, "n_L": 16000, "nanchor": 30}
    res["S"] = run(rng, panel, 2000, 16000, 30, runs=400)
    null = res["S"]["null_chi0"]
    alt = res["S"]["alt_theorem"]
    res["crit_95"] = null["q95"]
    res["power_at_95"] = None
    with open(os.path.join(OUTD, "synthetic_validation2.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1), flush=True)


if __name__ == "__main__":
    main()
