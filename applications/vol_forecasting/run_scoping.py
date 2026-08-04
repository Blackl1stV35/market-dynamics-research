"""STAGE 1 SCOPING: does the problem-2-corrected hyper-rough machinery forecast
realized variance out of sample better than dumb baselines?

Protocol (fixed before looking at any test-set number):
  * daily RV series built by build_rv.py
  * expanding-window out-of-sample: initial training block, then walk forward; every
    REFIT_EVERY days all models are re-estimated on data strictly up to the forecast
    origin.  No test observation ever enters an estimation.
  * target at origin t, horizon h:  y = (1/h) * sum_{i=1..h} RV_{t+i}
  * losses: QLIKE (variance scale) and MSE on log RV; every model gets the same
    in-sample-only additive bias correction in log space, so no model is penalised for
    a Jensen/scale offset it does not own.
  * Diebold-Mariano with Newey-West HAC (lag h+10).

Models
  const      : train-mean RV                                       (floor)
  ewma       : EWMA on RV, decay fit in-sample by QLIKE            (dumb baseline 1)
  garch11    : GARCH(1,1) QMLE on daily returns                    (dumb baseline 2)
  har        : Corsi HAR-RV in logs, direct h-step regression      (standard workhorse)
  rfsv       : Gatheral-Jaisson-Rosenbaum rough-vol forecast formula, H from the GJR
               pipeline on the training window          (standard rough-vol forecaster)
  ar_yw      : BLUP on log RV using the EMPIRICAL training ACF     (nonparametric control
               isolating "generic linear long-memory prediction")
  hyperrough : BLUP on log RV using the THEORY-IMPLIED ACF of the hyper-rough Heston
               limit (alpha, lambda, nugget calibrated in-sample) <-- the thing on test
"""
import json
import os
import sys
from math import erfc, sqrt

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.signal import lfilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hyperrough import fit_hyperrough, gjr_hurst, build_cache

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")

SERIES = {"XAUUSD": 800, "USDJPY": 500, "GBPJPY": 500, "BTC": 1500}
HORIZONS = [1, 5, 22]
REFIT_EVERY = 126
NLAG_BLUP = 100
NLAG_FIT = 120
MODELS = ["const", "ewma", "garch11", "har", "rfsv", "ar_yw", "hyperrough", "hr_a45"]
ALPHA_MAX_HYPER = 0.45      # empirically measured Hawkes-kernel range (hyper-rough)


# ---------------------------------------------------------------- utilities
def blup_weights(acf, h, p=NLAG_BLUP):
    """Best linear predictor of (1/h) sum_{i=1..h} x_{T+i} from x_T ... x_{T-p+1}."""
    idx = np.abs(np.arange(p)[:, None] - np.arange(p)[None, :])
    G = acf[idx].copy()
    G[np.diag_indices(p)] += 1e-8
    c = np.array([acf[np.arange(1, h + 1) + j].mean() for j in range(p)])
    return np.linalg.solve(G, c)


def lagmat_full(x, p):
    """rows indexed by t (t >= p-1): [x_t, x_{t-1}, ..., x_{t-p+1}]."""
    n = len(x)
    idx = np.arange(p - 1, n)[:, None] - np.arange(p)[None, :]
    return x[idx], p - 1          # matrix, and the offset of its first row


def garch_var_path(r, om, a, b, v0):
    """sigma^2_t for t=0..n-1 with sigma^2_t = om + a r_{t-1}^2 + b sigma^2_{t-1}."""
    u = np.empty(len(r))
    u[0] = v0
    u[1:] = om + a * r[:-1] ** 2
    return lfilter([1.0], [1.0, -b], u)


def fit_garch11(r):
    r = np.asarray(r, float) - np.mean(r)
    v = float(np.var(r))

    def nll(th):
        a = 1 / (1 + np.exp(-th[1]))
        b = (1 - a) / (1 + np.exp(-th[2]))          # guarantees a+b<1
        om = np.exp(th[0])
        s = np.maximum(garch_var_path(r, om, a, b, v), 1e-16)
        return 0.5 * float(np.sum(np.log(s) + r ** 2 / s))

    best, bx = np.inf, None
    for a0, b0 in ((0.08, 0.90), (0.05, 0.94), (0.15, 0.80)):
        x0 = [np.log(v * (1 - a0 - b0)), np.log(a0 / (1 - a0)),
              np.log((b0 / (1 - a0)) / (1 - b0 / (1 - a0)))]
        try:
            o = minimize(nll, x0, method="Nelder-Mead",
                         options={"maxiter": 2000, "fatol": 1e-7, "xatol": 1e-6})
            if o.fun < best:
                best, bx = o.fun, o.x
        except Exception:
            pass
    a = 1 / (1 + np.exp(-bx[1]))
    b = (1 - a) / (1 + np.exp(-bx[2]))
    return float(np.exp(bx[0])), float(a), float(b), v


def garch_hstep_mean(s_next, om, a, b, h):
    pers = a + b
    if h == 1:
        return s_next
    unc = om / max(1e-12, 1 - pers)
    geo = (1 - pers ** h) / (1 - pers)
    return unc + (s_next - unc) * geo / h


def ewma_path(rv, lam, v0):
    u = np.empty(len(rv))
    u[0] = v0
    u[1:] = (1 - lam) * rv[:-1]
    return lfilter([1.0], [1.0, -lam], u)


def qlike(y, f):
    f = np.maximum(f, 1e-18)
    return y / f - np.log(y / f) - 1.0


def nw_var(d, lag):
    d = d - d.mean()
    n = len(d)
    s = float(d @ d) / n
    for k in range(1, lag + 1):
        s += 2 * (1 - k / (lag + 1)) * float(d[k:] @ d[:-k]) / n
    return max(s, 1e-18) / n


def dm(loss_a, loss_b, lag):
    d = loss_a - loss_b
    t = d.mean() / np.sqrt(nw_var(d, lag))
    return float(t), float(erfc(abs(t) / sqrt(2)))


def _hac_ols(X, logy, lag):
    beta, *_ = np.linalg.lstsq(X, logy, rcond=None)
    e = logy - X @ beta
    XtXi = np.linalg.pinv(X.T @ X)
    Xe = X * e[:, None]
    S = Xe.T @ Xe
    for l in range(1, lag + 1):
        w = 1 - l / (lag + 1)
        A = Xe[l:].T @ Xe[:-l]
        S += w * (A + A.T)
    V = XtXi @ S @ XtXi
    return beta, np.sqrt(np.maximum(np.diag(V), 1e-30))


def encompass_multi(logy, F_base, f_new, lag):
    """Same idea with a MATRIX of baseline forecasts: does f_new add anything to the
    whole standard toolkit at once?"""
    X = np.column_stack([np.ones(len(logy)), F_base, f_new])
    beta, se = _hac_ols(X, logy, lag)
    t = beta[-1] / se[-1]
    return {"c_new": float(beta[-1]), "t_new": float(t),
            "p_new": float(erfc(abs(t) / sqrt(2))),
            "b_base": [float(v) for v in beta[1:-1]]}


def encompass(logy, f_base, f_new, lag):
    """Forecast-encompassing regression  log y = a + b*f_base + c*f_new.
    c = 0 means the new forecast carries NO information the baseline lacks.
    Newey-West HAC t-stat on c.  This is the direct form of the scoping question.
    """
    X = np.column_stack([np.ones(len(logy)), f_base, f_new])
    beta, *_ = np.linalg.lstsq(X, logy, rcond=None)
    e = logy - X @ beta
    n, k = X.shape
    XtXi = np.linalg.pinv(X.T @ X)
    S = (X * e[:, None]).T @ (X * e[:, None])
    for l in range(1, lag + 1):
        w = 1 - l / (lag + 1)
        A = (X[l:] * e[l:, None]).T @ (X[:-l] * e[:-l, None])
        S += w * (A + A.T)
    V = XtXi @ S @ XtXi
    se = np.sqrt(np.maximum(np.diag(V), 1e-30))
    return {"b_base": float(beta[1]), "c_new": float(beta[2]),
            "t_new": float(beta[2] / se[2]), "p_new": float(erfc(abs(beta[2] / se[2]) / sqrt(2))),
            "t_base": float(beta[1] / se[1])}


# ---------------------------------------------------------------- per-symbol run
def run_symbol(sym, train0):
    df = pd.read_csv(os.path.join(RES, f"rv_{sym}.csv"), parse_dates=["date"])
    rv = df["rv"].values.astype(float)
    ret = df["ret"].values.astype(float)
    x = np.log(rv)
    n = len(rv)

    LAGS, LOFF = lagmat_full(x, NLAG_BLUP)
    # HAR design (all backward-looking)
    d5 = np.log(pd.Series(rv).rolling(5).mean().values)
    d22 = np.log(pd.Series(rv).rolling(22).mean().values)
    HARX = np.column_stack([np.ones(n), x, d5, d22])

    out = {"symbol": sym, "n": int(n), "train0": train0,
           "start": str(df["date"].iloc[0].date()), "end": str(df["date"].iloc[-1].date()),
           "horizons": {}}
    diag = []
    blockcache = {}

    for h in HORIZONS:
        cum = np.convolve(rv, np.ones(h), mode="valid") / h     # cum[k]=mean rv[k..k+h-1]
        origins = np.arange(train0, n - h)
        y = cum[origins + 1]

        F = {m: np.full(len(origins), np.nan) for m in MODELS}
        LG = {m: np.full(len(origins), np.nan) for m in MODELS}

        block_starts = list(range(0, len(origins), REFIT_EVERY))
        for bi, bs in enumerate(block_starts):
            be = min(bs + REFIT_EVERY, len(origins))
            tr_end = int(origins[bs]) + 1                # data indices 0..tr_end-1 known
            if tr_end not in blockcache:
                xtr = x[:tr_end]
                hr = fit_hyperrough(xtr, nlags=NLAG_FIT)
                hr45 = fit_hyperrough(xtr, nlags=NLAG_FIT, alpha_max=ALPHA_MAX_HYPER)
                xc = xtr - xtr.mean()
                den = float(xc @ xc)
                acf_emp = np.array([float(xc[:len(xc) - l] @ xc[l:]) / den
                                    for l in range(NLAG_BLUP + max(HORIZONS) + 2)])
                om, ga, gb, v0 = fit_garch11(ret[:tr_end])
                blockcache[tr_end] = dict(hr=hr, hr45=hr45, acf_emp=acf_emp,
                                          mu=float(xtr.mean()),
                                          Hgjr=gjr_hurst(xtr), garch=(om, ga, gb, v0),
                                          rvmean=float(rv[:tr_end].mean()))
            cc = blockcache[tr_end]
            hr, acf_emp, mu = cc["hr"], cc["acf_emp"], cc["mu"]
            om, ga, gb, v0 = cc["garch"]

            w_hr = blup_weights(hr["acf_log"], h)
            w_hr45 = blup_weights(cc["hr45"]["acf_log"], h)
            w_yw = blup_weights(acf_emp, h)
            j = np.arange(NLAG_BLUP)
            w_rfsv = 1.0 / ((j + 0.5 + h) * (j + 0.5) ** (cc["Hgjr"] + 0.5))
            w_rfsv /= w_rfsv.sum()

            # HAR: direct h-step OLS on rows fully realised inside the training data
            s_fit = np.arange(22, tr_end - h)
            beta, *_ = np.linalg.lstsq(HARX[s_fit], np.log(cum[s_fit + 1]), rcond=None)

            # EWMA decay by in-sample QLIKE at this horizon
            ss_is = np.arange(max(NLAG_BLUP, 25), tr_end - h)
            ytr = cum[ss_is + 1]
            bestq, lam_e = np.inf, 0.94
            for cand in np.arange(0.80, 0.9951, 0.005):
                f = ewma_path(rv[:tr_end], cand, cc["rvmean"])
                q = qlike(ytr, f[ss_is]).mean()
                if q < bestq:
                    bestq, lam_e = q, cand

            # full-length filtered paths (params frozen at train, inputs realised)
            ewma_full = ewma_path(rv, lam_e, cc["rvmean"])
            rmu = float(np.mean(ret[:tr_end]))
            gpath = garch_var_path(ret - rmu, om, ga, gb, v0)
            gnext = om + ga * (ret - rmu) ** 2 + gb * gpath        # sigma^2_{t+1} at t
            gfc = garch_hstep_mean(gnext, om, ga, gb, h)

            def logfc(model, ss):
                if model == "const":
                    return np.full(len(ss), np.log(cc["rvmean"]))
                if model == "ewma":
                    return np.log(np.maximum(ewma_full[ss], 1e-18))
                if model == "garch11":
                    return np.log(np.maximum(gfc[ss], 1e-18))
                if model == "har":
                    return HARX[ss] @ beta
                rows = LAGS[ss - LOFF]
                if model == "rfsv":
                    return rows @ w_rfsv
                if model == "ar_yw":
                    return mu + (rows - mu) @ w_yw
                if model == "hyperrough":
                    return mu + (rows - mu) @ w_hr
                if model == "hr_a45":
                    return mu + (rows - mu) @ w_hr45
                raise KeyError(model)

            corr_q, corr_m = {}, {}
            for m in MODELS:
                lf = logfc(m, ss_is)
                corr_q[m] = float(np.log(np.mean(ytr / np.exp(lf))))
                corr_m[m] = float(np.mean(np.log(ytr) - lf))

            ss_oos = origins[bs:be]
            for m in MODELS:
                lf = logfc(m, ss_oos)
                F[m][bs:be] = np.exp(lf + corr_q[m])
                LG[m][bs:be] = lf + corr_m[m]

            if bi in (0, len(block_starts) - 1):
                emp = hr["emp_acf"]
                diag.append({"h": h, "block": bi, "train_end": tr_end,
                             "alpha": hr["alpha"], "lam": hr["lam"],
                             "nugget": hr["nugget"], "H_gjr": cc["Hgjr"],
                             "alpha45_lam": cc["hr45"]["lam"],
                             "alpha45_nugget": cc["hr45"]["nugget"],
                             "alpha45_sse": cc["hr45"]["sse"],
                             "ewma_lambda": float(lam_e),
                             "garch": [om, ga, gb], "hr_acf_sse": hr["sse"],
                             "acf_emp_at": {str(l): float(emp[l]) for l in (1, 2, 5, 10, 22, 60, 120)},
                             "acf_hr_at": {str(l): float(hr["acf_log"][l]) for l in (1, 2, 5, 10, 22, 60, 120)},
                             "acf_hr45_at": {str(l): float(cc["hr45"]["acf_log"][l]) for l in (1, 2, 5, 10, 22, 60, 120)}})

        res = {m: {"qlike": float(np.mean(qlike(y, F[m]))),
                   "logmse": float(np.mean((np.log(y) - LG[m]) ** 2))} for m in MODELS}
        tests = {}
        for b in [m for m in MODELS if m != "hyperrough"]:
            tq, pq = dm(qlike(y, F["hyperrough"]), qlike(y, F[b]), h + 10)
            tm, pm = dm((np.log(y) - LG["hyperrough"]) ** 2,
                        (np.log(y) - LG[b]) ** 2, h + 10)
            tests[b] = {
                "qlike_dm_t": tq, "qlike_p": pq,
                "qlike_pct_improve": 100 * (res[b]["qlike"] - res["hyperrough"]["qlike"]) / res[b]["qlike"],
                "logmse_dm_t": tm, "logmse_p": pm,
                "logmse_pct_improve": 100 * (res[b]["logmse"] - res["hyperrough"]["logmse"]) / res[b]["logmse"]}
        enc = {}
        for b in ["har", "rfsv", "ar_yw", "ewma", "garch11"]:
            enc[f"{b}+hyperrough"] = encompass(np.log(y), LG[b], LG["hyperrough"], h + 10)
            enc[f"{b}+hr_a45"] = encompass(np.log(y), LG[b], LG["hr_a45"], h + 10)
        enc["hyperrough+har"] = encompass(np.log(y), LG["hyperrough"], LG["har"], h + 10)
        enc["har+ar_yw"] = encompass(np.log(y), LG["har"], LG["ar_yw"], h + 10)
        # joint: does the theory forecast add anything to the union of the standard ones?
        base = np.column_stack([LG["har"], LG["rfsv"], LG["ar_yw"]])
        enc["joint_std+hyperrough"] = encompass_multi(np.log(y), base, LG["hyperrough"], h + 10)
        enc["joint_std+hr_a45"] = encompass_multi(np.log(y), base, LG["hr_a45"], h + 10)
        np.savez(os.path.join(RES, f"fc_{sym}_h{h}.npz"), y=y,
                 **{f"lg_{m}": LG[m] for m in MODELS},
                 **{f"f_{m}": F[m] for m in MODELS})
        out["horizons"][str(h)] = {"n_oos": int(len(origins)), "losses": res,
                                   "dm": tests, "encompass": enc}
        print(f"  h={h:2d} n={len(origins):4d} QLIKE " +
              " ".join(f"{m}={res[m]['qlike']:.4f}" for m in MODELS))
        print(f"        logMSE " +
              " ".join(f"{m}={res[m]['logmse']:.4f}" for m in MODELS))

    out["diagnostics"] = diag
    return out


def main():
    build_cache()
    allres = {}
    for sym, t0 in SERIES.items():
        if not os.path.exists(os.path.join(RES, f"rv_{sym}.csv")):
            continue
        print(f"=== {sym} ===")
        allres[sym] = run_symbol(sym, t0)
    with open(os.path.join(RES, "scoping_results.json"), "w") as f:
        json.dump(allres, f, indent=1)
    print("written", os.path.join(RES, "scoping_results.json"))


if __name__ == "__main__":
    main()
