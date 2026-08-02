"""Layer 2 (structural): rolling NLS calibration of the noisy BH two-type model.

Model D (attempt1.md eqs (1)-(4)), C = 0, fitted on the EWMA-deviation series:

    x_{t+1} = (g/R) * G(beta * phi_t) * x_t + eps,
    phi_t   = (x_t - R x_{t-1}) * g * x_{t-2} / (a*sigma^2),
    G(z)    = 1/(1+exp(-z)).

Key reparametrization (exact): phi_t = g * psi_t with
    psi_t := (x_t - R x_{t-1}) * x_{t-2} / (a*sigma^2),
so only theta := beta*g enters the logit, and for FIXED theta the slope
s := g/R has a closed-form OLS solution s = <z, x_+>/<z, z>, z_t = G(theta
psi_t) x_t. NLS therefore reduces to a 1-D scan over theta. Recovered
parameters: g = s*R, beta = theta/g.

Identification caveats (stated up front, quantified by the MC null below):
  * The fundamental proxy is a causal EWMA => under a pure random-walk null
    the deviation has mechanical AR slope lam = 2^(-1/H). NLS then returns
    g ~= 2*R*lam ~= 2 REGARDLESS of any chartist content: the LEVEL of g is
    not identified against the proxy. What is identified:
      (i)  the implied average root  rho*n2_bar = mean((g/R) G(theta psi))
           in EXCESS of the null's lam, and
      (ii) the state-dependence gain DSSE = (SSE_{theta=0}-SSE_{theta*})/
           SSE_{theta=0} — does making the slope depend on recent chartist
           profitability (the BH mechanism) improve fit more than it does on
           a matched random walk?
    Both are calibrated against an IID-bootstrap RW null pushed through the
    IDENTICAL pipeline.
  * a*sigma^2 is set to the window variance of (x_t - R x_{t-1}) (risk-
    normalized fitness); C = 0 (no fundamentalist information cost). Flagged.

Outputs -> results/layer2_{asset}.csv, layer2_summary.json
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd

from estimate import load_close, load_daily_R, EWMA_HALFLIFE

HERE = pathlib.Path(__file__).resolve().parent
RES = HERE / "results"

WIN = 730          # window length (days)
STEP = 30          # window step
# theta is scanned in units of 1/sd(psi) per window: theta*psi then has sd
# theta_tilde, spanning near-linear (0.01) to fully saturated (10) switching.
THETA_TILDE_GRID = np.concatenate(([0.0], np.geomspace(0.01, 10.0, 61)))
N_MC = 100
SEED = 20260803


def deviation_series(p: np.ndarray, halflife: int = EWMA_HALFLIFE):
    lam = 0.5 ** (1.0 / halflife)
    F = np.empty_like(p)
    F[0] = p[0]
    for i in range(1, len(p)):
        F[i] = lam * F[i - 1] + (1 - lam) * p[i]
    x = np.empty_like(p)
    x[0] = 0.0
    x[1:] = p[1:] - F[:-1]
    return x, lam


def G(z):
    return 1.0 / (1.0 + np.exp(-np.clip(z, -60, 60)))


def fit_window(x: np.ndarray, R: float):
    """x: deviation series for one window (length >= 4). Returns dict."""
    x0, x1, x2, x3 = x[3:], x[2:-1], x[1:-2], x[:-3]
    # target x0 = x_{t+1}; regressor state (x1, x2, x3) = (x_t, x_{t-1}, x_{t-2})
    resid = x1 - R * x2
    a_sig = np.var(resid)
    if a_sig <= 0:
        return None
    psi = resid * x3 / a_sig
    psi_sd = float(np.std(psi))
    if psi_sd <= 0:
        return None
    best = None
    sse0 = None
    for theta_t in THETA_TILDE_GRID:
        theta = theta_t / psi_sd
        z = G(theta * psi) * x1
        zz = z @ z
        if zz <= 0:
            continue
        s = (z @ x0) / zz
        sse = x0 @ x0 - s * s * zz
        if theta_t == 0.0:
            sse0 = sse
        if best is None or sse < best["sse"]:
            best = {"theta": theta, "theta_t": theta_t, "s": s, "sse": sse}
    theta, s = best["theta"], best["s"]
    g = s * R
    beta = theta / g if g > 0 else np.nan
    mean_root = float(np.mean(s * G(theta * psi)))
    dsse_rel = float((sse0 - best["sse"]) / sse0) if sse0 and sse0 > 0 else 0.0
    return {"g_hat": g, "beta_hat": beta, "theta_hat": theta,
            "theta_tilde_hat": best["theta_t"], "psi_sd": psi_sd,
            "mean_root": mean_root, "dsse_rel": dsse_rel}


def run_pipeline(p: np.ndarray, Rt: np.ndarray):
    x, lam = deviation_series(p)
    rows = []
    for end in range(WIN, len(p), STEP):
        w = x[end - WIN:end]
        R = float(np.mean(Rt[end - WIN:end]))
        f = fit_window(w, R)
        if f is None:
            continue
        f["end_idx"] = end
        f["R"] = R
        f["R_sq"] = R * R
        rows.append(f)
    return rows, lam


def main():
    rng = np.random.default_rng(SEED)
    Rser = load_daily_R()
    summary = {}
    for asset in ("btc", "eth"):
        close = load_close(asset)
        p = np.log(close.values)
        dates = close.index
        Rt = Rser.reindex(dates).ffill().bfill().values

        rows, lam = run_pipeline(p, Rt)
        df = pd.DataFrame(rows)
        df["date"] = [dates[i - 1] for i in df["end_idx"]]
        df.to_csv(RES / f"layer2_{asset}.csv", index=False)

        # MC null: RW with IID-bootstrapped increments, identical pipeline
        r = np.diff(p)
        mu, pool = r.mean(), r - r.mean()
        null_mean_root, null_dsse, null_g = [], [], []
        for _ in range(N_MC):
            inc = mu + rng.choice(pool, size=len(p) - 1, replace=True)
            y = np.concatenate(([p[0]], p[0] + np.cumsum(inc)))
            nrows, _ = run_pipeline(y, Rt)
            null_mean_root.append(np.mean([q["mean_root"] for q in nrows]))
            null_dsse.append(np.mean([q["dsse_rel"] for q in nrows]))
            null_g.append(np.mean([q["g_hat"] for q in nrows]))
        summary[asset] = {
            "n_windows": len(df),
            "lam_mechanical": round(lam, 6),
            "g_hat_mean": round(float(df["g_hat"].mean()), 4),
            "g_hat_range": [round(float(df["g_hat"].min()), 4),
                            round(float(df["g_hat"].max()), 4)],
            "share_windows_g_gt_R2": round(
                float((df["g_hat"] > df["R_sq"]).mean()), 4),
            "mean_root_data": round(float(df["mean_root"].mean()), 5),
            "mean_root_null_mean": round(float(np.mean(null_mean_root)), 5),
            "mean_root_null_q95": round(float(np.quantile(null_mean_root, 0.95)), 5),
            "g_null_mean": round(float(np.mean(null_g)), 4),
            "dsse_rel_data_mean": round(float(df["dsse_rel"].mean()), 5),
            "dsse_rel_null_mean": round(float(np.mean(null_dsse)), 5),
            "dsse_rel_null_q95": round(float(np.quantile(null_dsse, 0.95)), 5),
            "share_windows_theta_pos": round(
                float((df["theta_hat"] > 0).mean()), 4),
        }
        s = summary[asset]
        print(f"[{asset}] windows={s['n_windows']} ghat_mean={s['g_hat_mean']} "
              f"(null {s['g_null_mean']}) share g>R^2={s['share_windows_g_gt_R2']}")
        print(f"   mean_root data {s['mean_root_data']} vs null "
              f"{s['mean_root_null_mean']} (q95 {s['mean_root_null_q95']})")
        print(f"   dsse_rel data {s['dsse_rel_data_mean']} vs null "
              f"{s['dsse_rel_null_mean']} (q95 {s['dsse_rel_null_q95']})")

    with (RES / "layer2_summary.json").open("w") as f:
        json.dump(summary, f, indent=1)


if __name__ == "__main__":
    main()
