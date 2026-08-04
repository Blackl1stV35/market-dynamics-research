"""Mechanism diagnostics for the scoping result.

Two questions the loss table alone cannot answer:
  D1. Is the hyper-rough exponent alpha identified at all from DAILY realized variance?
      (Compare the BLUP forecasts produced by the model at alpha = 0.15/0.30/0.45/0.70,
      each with its own best-fitting lambda and nugget.)
  D2. Is the theory forecast actually a different object from the standard forecasts, or
      is it numerically the same weighted average?  (Correlations between OOS forecasts.)
"""
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hyperrough import build_cache, level_to_log_acf, ALPHA_GRID, LOGLAM_GRID
from run_scoping import blup_weights, lagmat_full, NLAG_BLUP, HORIZONS, SERIES

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
ALPHAS = [0.15, 0.30, 0.45, 0.70, 0.90]


def fit_at_alpha(x, alpha, nlags=120):
    """Best (lambda, nugget) for a FIXED alpha, on the log-RV ACF of x."""
    rho_tab, ag, lg = build_cache()
    ia = int(np.argmin(np.abs(ag - alpha)))
    xc = x - x.mean()
    den = float(xc @ xc)
    emp = np.array([float(xc[:len(xc) - l] @ xc[l:]) / den for l in range(nlags + 1)])
    sig2 = float(np.var(x))
    best = (np.inf, None)
    for nug in np.arange(0.0, 0.90, 0.02):
        cand = level_to_log_acf((1 - nug) * rho_tab[ia, :, :nlags + 1], sig2)
        sse = ((cand[:, 1:] - emp[None, 1:]) ** 2).sum(axis=1)
        j = int(np.argmin(sse))
        if sse[j] < best[0]:
            best = (float(sse[j]), (j, float(nug)))
    j, nug = best[1]
    acf = level_to_log_acf((1 - nug) * rho_tab[ia, j], sig2)
    acf[0] = 1.0
    return {"alpha": float(ag[ia]), "lam": float(10 ** lg[j]), "nugget": nug,
            "sse": best[0], "acf": acf}


def main():
    out = {}
    for sym, train0 in SERIES.items():
        p = os.path.join(RES, f"rv_{sym}.csv")
        if not os.path.exists(p):
            continue
        rv = pd.read_csv(p)["rv"].values.astype(float)
        x = np.log(rv)
        LAGS, LOFF = lagmat_full(x, NLAG_BLUP)
        xtr = x[:train0 + 1]
        mu = xtr.mean()
        ss = np.arange(train0, len(x))
        rows = LAGS[ss - LOFF]

        sym_out = {"acf_sse_by_alpha": {}, "forecast_corr_by_alpha": {},
                   "oos_forecast_corr": {}}
        fits = {a: fit_at_alpha(xtr, a) for a in ALPHAS}
        for a, f in fits.items():
            sym_out["acf_sse_by_alpha"][str(a)] = {
                "sse": f["sse"], "lam": f["lam"], "nugget": f["nugget"]}

        # D1: how different are the resulting forecasts?
        for h in HORIZONS:
            fc = {}
            for a, f in fits.items():
                w = blup_weights(f["acf"], h)
                fc[a] = mu + (rows - mu) @ w
            keys = list(fc)
            M = np.corrcoef(np.array([fc[k] for k in keys]))
            sym_out["forecast_corr_by_alpha"][str(h)] = {
                "alphas": keys,
                "min_pairwise_corr": float(M[np.triu_indices(len(keys), 1)].min()),
                "corr_a015_vs_a070": float(np.corrcoef(fc[0.15], fc[0.70])[0, 1]),
                "sd_ratio_a015_a070": float(np.std(fc[0.15]) / np.std(fc[0.70]))}

        # D2: correlation of the realised OOS forecasts across model families
        for h in HORIZONS:
            fp = os.path.join(RES, f"fc_{sym}_h{h}.npz")
            if not os.path.exists(fp):
                continue
            z = np.load(fp)
            names = ["har", "rfsv", "ar_yw", "hyperrough", "hr_a45", "ewma", "garch11"]
            A = np.array([z[f"lg_{m}"] for m in names])
            C = np.corrcoef(A)
            sym_out["oos_forecast_corr"][str(h)] = {
                f"{names[i]}~{names[j]}": float(C[i, j])
                for i in range(len(names)) for j in range(i + 1, len(names))
                if "hyper" in names[i] or "hyper" in names[j] or "hr_a45" in (names[i], names[j])}
        out[sym] = sym_out
        print(f"== {sym}")
        print("   ACF SSE by fixed alpha: " +
              "  ".join(f"a={a}:{fits[a]['sse']:.3f}" for a in ALPHAS))
        for h in HORIZONS:
            d = sym_out["forecast_corr_by_alpha"][str(h)]
            print(f"   h={h:2d}  min pairwise corr of BLUP forecasts across alpha = "
                  f"{d['min_pairwise_corr']:.4f}  (a=.15 vs a=.70: {d['corr_a015_vs_a070']:.4f})")
        for h in HORIZONS:
            c = sym_out["oos_forecast_corr"].get(str(h), {})
            if c:
                print(f"   h={h:2d}  corr(hyperrough, har)={c.get('har~hyperrough', float('nan')):.4f} "
                      f"corr(hyperrough, rfsv)={c.get('rfsv~hyperrough', float('nan')):.4f} "
                      f"corr(hyperrough, ar_yw)={c.get('ar_yw~hyperrough', float('nan')):.4f} "
                      f"corr(hyperrough, hr_a45)={c.get('hyperrough~hr_a45', float('nan')):.4f}")

    with open(os.path.join(RES, "diagnostics.json"), "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
