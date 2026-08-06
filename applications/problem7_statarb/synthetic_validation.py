"""
Problem 7 applied test — NULL AND PIPELINE VALIDATION ON SYNTHETIC GROUND TRUTH.

Run BEFORE any real-data result. Touches no real data at all.

V0  pipeline sanity: with independent training draws and the EXACT long-run rate
    formula (attempt1 eq. 2), does the pipeline reproduce Theorem 3's A(c, kD)?
V1  finite-tau bias: replacing the exact long-run rate by a tau-day backtest with
    forced terminal liquidation -- does R(T) still trace 1/T, and what does it do
    to the fitted a_hat?
V2  coverage of the block bootstrap under the REAL design (one path, heavily
    overlapping anchors). This is the anti-conservativeness check.
V3  size of the increment-permutation placebo null on a random-walk DGP.
V4  power / tolerance calibration: distribution of a_hat/(A/kappa), of the
    model-selection winner, and of the s-channel share, under OU ground truth
    with the real test's sample size.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import (FORMS, a_star, backtest, band, block_bootstrap_idx, fit_curve,
                    fit_ou, long_run_rate, oracle_rate, run_grid, script_A)

HERE = os.path.dirname(os.path.abspath(__file__))

KAPPA = 0.045          # per trading day  (half-life 15.4 d; RB/HO/NG screening range)
SIGMA = 1.0
MU = 0.0
S = SIGMA / np.sqrt(2 * KAPPA)
T_GRID = [40, 63, 100, 160, 250, 400, 630, 1000]
TAU = 504
STEP = 21
NTEST = 5000           # ~ CL/HO/NG held-out length
BLOCK = 24             # anchor-axis block = 24 anchors = 504 trading days = tau


def ou_path(n, rng, kappa=KAPPA, sigma=SIGMA, mu=MU):
    from scipy.signal import lfilter
    rho = np.exp(-kappa)
    sd = sigma * np.sqrt((1 - rho**2) / (2 * kappa))
    e = rng.normal(0, sd, n)
    e[0] = rng.normal(0, sigma / np.sqrt(2 * kappa))
    return mu + lfilter([1.0], [1.0, -rho], e)


def rw_path(n, rng, sigma=SIGMA):
    return np.concatenate([[0.0], np.cumsum(rng.normal(0, sigma, n - 1))])


def v0_exact(ctilde, reps, rng):
    """Theorem 3 recovery using the EXACT long-run rate of each plug-in policy."""
    c = ctilde / S
    Pi = oracle_rate(KAPPA, SIGMA, ctilde)
    A_th, share_th, _, _, _ = script_A(c, KAPPA)
    out = {}
    for T in T_GRID:
        r = np.empty(reps)
        for i in range(reps):
            _, mh, sh, _ = fit_ou(ou_path(T + 1, rng))
            lo, hi, H = band(sh, mh, ctilde)
            r[i] = long_run_rate(H / S, (mh - MU) / S, ctilde / S, KAPPA, S)
        R = r.mean()
        out[T] = dict(R=float(R), ratio=float(R / Pi),
                      A_emp=float((1 - R / Pi) * KAPPA * T))
    return dict(c=float(c), A_theory=float(A_th), s_share_theory=float(share_th),
                oracle=float(Pi), by_T=out)


def v1_finite_tau(ctilde, reps, rng, tau=TAU):
    """Same but with a tau-day backtest (forced terminal liquidation) instead."""
    Pi = oracle_rate(KAPPA, SIGMA, ctilde)
    out = {}
    for T in T_GRID:
        r = np.empty(reps)
        for i in range(reps):
            p = ou_path(T + tau, rng)
            _, mh, sh, _ = fit_ou(p[:T])
            lo, hi, _ = band(sh, mh, ctilde)
            r[i] = backtest(p[T:], lo, hi, ctilde)[0] / tau
        out[T] = dict(R=float(r.mean()), se=float(r.std(ddof=1) / np.sqrt(reps)),
                      ratio=float(r.mean() / Pi))
    Rbar = np.array([out[T]["R"] for T in T_GRID])
    return dict(oracle=float(Pi), by_T=out, curve=fit_curve(Rbar, T_GRID))


def anchors_for(n, Tmax=max(T_GRID), tau=TAU, step=STEP):
    return list(range(Tmax, n - tau + 1, step))


def v2_coverage(ctilde, n_paths, boot, rng, truth_reps=3000):
    """Does the circular-block bootstrap CI over anchors cover the truth at 90%?"""
    # 'truth' = finite-tau R(T) from INDEPENDENT windows, huge sample
    truth = {}
    for T in T_GRID:
        r = np.empty(truth_reps)
        for i in range(truth_reps):
            p = ou_path(T + TAU, rng)
            _, mh, sh, _ = fit_ou(p[:T])
            lo, hi, _ = band(sh, mh, ctilde)
            r[i] = backtest(p[T:], lo, hi, ctilde)[0] / TAU
        truth[T] = float(r.mean())
    cov_naive = np.zeros(len(T_GRID))
    cov_block = np.zeros(len(T_GRID))
    for _ in range(n_paths):
        x = ou_path(NTEST, rng)
        anc = anchors_for(NTEST)
        R = run_grid(x, anc, T_GRID, TAU, ctilde, variants=("full",))["full"]
        na = R.shape[0]
        for name, blk, acc in (("naive", 1, cov_naive), ("block", BLOCK, cov_block)):
            idx = block_bootstrap_idx(na, blk, boot, rng)
            bs = R[idx].mean(axis=1)                       # (boot, len(T))
            lo = np.quantile(bs, 0.05, axis=0)
            hi = np.quantile(bs, 0.95, axis=0)
            for j, T in enumerate(T_GRID):
                acc[j] += (lo[j] <= truth[T] <= hi[j])
    return dict(truth={str(T): truth[T] for T in T_GRID},
                cov_naive_iid_bootstrap=(cov_naive / n_paths).tolist(),
                cov_block_bootstrap=(cov_block / n_paths).tolist(),
                n_paths=n_paths, nominal=0.90)


def placebo_p(x, anc, ctilde, reps, rng, tradable=None):
    """Increment-permutation placebo: same pipeline on a series whose increments are
    randomly reordered (destroys mean reversion, keeps the marginal increment law)."""
    real = run_grid(x, anc, T_GRID, TAU, ctilde, variants=("full",))["full"].mean(axis=0)
    d = np.diff(x)
    null = np.empty((reps, len(T_GRID)))
    for r in range(reps):
        y = np.concatenate([[x[0]], x[0] + np.cumsum(rng.permutation(d))])
        null[r] = run_grid(y, anc, T_GRID, TAU, ctilde, variants=("full",))["full"].mean(axis=0)
    p = (1 + (null >= real).sum(axis=0)) / (reps + 1)
    return real, null, p


def v3_placebo_size(ctilde, n_paths, reps, rng):
    """On a pure random walk the placebo p should be ~Uniform: rejection rate ~= 5%."""
    rej = np.zeros(len(T_GRID))
    for _ in range(n_paths):
        x = rw_path(NTEST, rng, sigma=SIGMA * np.sqrt(1.0))
        anc = anchors_for(NTEST)
        _, _, p = placebo_p(x, anc, ctilde, reps, rng)
        rej += (p <= 0.05)
    return dict(rejection_rate=(rej / n_paths).tolist(), nominal=0.05, n_paths=n_paths)


def v4_calibration(ctilde, n_paths, rng):
    c = ctilde / S
    A_th, share_th, _, _, _ = script_A(c, KAPPA)
    a_pred = A_th / KAPPA
    a_hats, winners, shares, slopes = [], [], [], []
    for _ in range(n_paths):
        x = ou_path(NTEST, rng)
        anc = anchors_for(NTEST)
        G = run_grid(x, anc, T_GRID, TAU, ctilde)
        Rb = G["full"].mean(axis=0)
        f = fit_curve(Rb, T_GRID, "inv_T")
        a_hats.append(f["a_hat"]); slopes.append(f["slope"])
        sse = {k: fit_curve(Rb, T_GRID, k)["sse"] for k in FORMS}
        winners.append(min(sse, key=sse.get))
        ref = G["full"][:, -1].mean()
        sh_mu = ref - G["mu"].mean(axis=0)
        sh_s = ref - G["s"].mean(axis=0)
        j = T_GRID.index(100)
        tot = sh_mu[j] + sh_s[j]
        shares.append(float(sh_s[j] / tot) if tot != 0 else np.nan)
    a = np.array(a_hats, float)
    ok = np.isfinite(a)
    sh = np.array(shares, float)
    return dict(c=float(c), A_theory=float(A_th), a_pred_days=float(a_pred),
                a_hat_q=[float(np.quantile(a[ok], q)) for q in (.05, .25, .5, .75, .95)],
                a_ratio_q=[float(np.quantile(a[ok] / a_pred, q)) for q in (.05, .5, .95)],
                frac_slope_negative=float(np.mean(np.array(slopes) < 0)),
                winner_counts={k: int(sum(w == k for w in winners)) for k in FORMS},
                s_share_theory=float(share_th),
                s_share_q=[float(np.nanquantile(sh, q)) for q in (.05, .5, .95)],
                n_paths=n_paths)


def main():
    rng = np.random.default_rng(20260806)
    res = {"params": dict(kappa=KAPPA, sigma=SIGMA, s=float(S), T_grid=T_GRID,
                          tau=TAU, step=STEP, n_test=NTEST, block=BLOCK)}
    for lab, ctil in (("c0p03", 0.03 * S), ("c0p12", 0.12 * S)):
        res[f"V0_{lab}"] = v0_exact(ctil, 20000, rng)
        print(lab, "V0 done", flush=True)
        res[f"V1_{lab}"] = v1_finite_tau(ctil, 20000, rng)
        print(lab, "V1 done", flush=True)
    ctil = 0.12 * S
    res["V2"] = v2_coverage(ctil, 200, 800, rng)
    print("V2 done", flush=True)
    res["V3"] = v3_placebo_size(ctil, 30, 99, rng)
    print("V3 done", flush=True)
    res["V4"] = v4_calibration(ctil, 400, rng)
    print("V4 done", flush=True)
    with open(os.path.join(HERE, "synthetic_validation_results.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    print(json.dumps({k: v for k, v in res.items() if k in
                      ("V0_c0p12", "V1_c0p12", "V2", "V3", "V4")}, indent=1, default=float)[:4000])


if __name__ == "__main__":
    main()
