"""
Problem 25, step 5 -- one light real-data check tied to problem 20's CVaR sizing rule.

Problem 20's sizing rule is  kappa = CVaR_alpha(-X; P^) + r/alpha  (alpha=0.05), built on the EMPIRICAL CVaR of
hourly log returns.  The i.i.d. assumption behind its certified radius is problem 20 attempt 4's documented gap.
The present theorem says: from a mixing certificate ALONE the certified effective sample size is
N* = n / a*(n) (polynomially smaller than n); for any FIXED process with bounded clusters the loss is only ~1/theta.

What this script measures on REAL data (hourly XAUUSD, hourly BTC-USDT spot; existing repo files only):
  (i)   the empirical CVaR_5% and its bootstrap standard error under an i.i.d. bootstrap vs stationary (Politis-Romano)
        bootstrap with mean block length ell in {24, 72, 168, 500} hours:  VIF(ell) = (SE_block/SE_iid)^2, so that the
        data-implied effective sample size is n_eff = n / VIF;
  (ii)  the Ferro-Segers extremal index theta^ of the loss tail at three thresholds (problem 11 / problem 20 attempt 4
        formula, re-implemented from its docstring), giving the cluster size 1/theta^;
  (iii) the minimax certificate: a_{1/8}(n) and N* = n/a* for betabar(k) = k^-gamma, gamma in {1, 2}, with c0 = 1.
It CANNOT estimate a mixing coefficient beta(k) (not identifiable from one path at these sample sizes), so (iii) is a
comparison of two different objects: what the data show vs what a mixing certificate could guarantee.
Data quirk handled (documented in problem 20's applied bridge): 1-min XAUUSD contains flat filler bars (tick_volume==1)
on weekends; these are dropped before resampling so that hourly returns are real trading hours.
"""
import gc
import json
import math
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results", "p25_real_data_check.json")
XAU = r"D:\xauusd_system\bars_2020_2026.csv"
BTC = r"D:\market-dynamics-research\data\crypto_whalealert\BTCUSDT_spot_1h_full.csv"
ALPHA = 0.05
rng = np.random.Generator(np.random.PCG64DXSM(925925))


def load_xau_hourly():
    parts = []
    for ch in pd.read_csv(XAU, usecols=["datetime", "close", "tick_volume"], chunksize=400_000):
        ch = ch[ch["tick_volume"] > 1]                      # drop weekend filler bars
        dt = pd.to_datetime(ch["datetime"], format="%Y.%m.%d %H:%M")
        s = pd.Series(ch["close"].values.astype(np.float64), index=dt.dt.floor("h"))
        parts.append(s.groupby(level=0).last())
        del ch, dt, s
        gc.collect()
    s = pd.concat(parts)
    s = s[~s.index.duplicated(keep="last")].sort_index()
    return np.diff(np.log(s.values)), s.index[1:]


def load_btc_hourly():
    df = pd.read_csv(BTC, usecols=["open_time_ms", "close"])
    df = df.sort_values("open_time_ms")
    c = df["close"].values.astype(np.float64)
    return np.diff(np.log(c)), pd.to_datetime(df["open_time_ms"].values[1:], unit="ms")


def cvar(losses, alpha=ALPHA):
    k = max(1, int(math.ceil(alpha * len(losses))))
    part = np.partition(losses, len(losses) - k)[len(losses) - k:]
    return float(part.mean())


def stationary_bootstrap_idx(n, ell):
    restart = rng.random(n) < (1.0 / ell)
    restart[0] = True
    starts = rng.integers(0, n, size=n)
    t = np.arange(n)
    last_restart_t = np.maximum.accumulate(np.where(restart, t, 0))
    base = starts[last_restart_t]
    return (base + (t - last_restart_t)) % n


def fs_theta(pos):
    """Ferro & Segers (2003) intervals estimator, as in problem 11 / problem 20 attempt 4."""
    pos = np.asarray(pos)
    N = len(pos)
    if N < 5:
        return None
    Tg = np.diff(pos).astype(float)
    if np.max(Tg) <= 2:
        num = 2.0 * (np.sum(Tg)) ** 2
        den = (N - 1) * np.sum(Tg ** 2)
    else:
        Tm1 = Tg - 1.0
        num = 2.0 * (np.sum(Tm1)) ** 2
        den = (N - 1) * np.sum(Tm1 * (Tg - 2.0))
    if den <= 0:
        return None
    return float(min(1.0, num / den))


def a_c(n, bb, c):
    ok = lambda a: n * bb(a) <= c * a
    if ok(1):
        return 1
    hi = 2
    while not ok(hi):
        hi *= 2
    lo = hi // 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid
    return hi


def analyse(name, r, B=600):
    n = len(r)
    L = -r
    L = L[np.isfinite(L)]
    n = len(L)
    out = {"asset": name, "n": n, "cvar5_hat": cvar(L), "kappa_free_note": "CVaR only; r/alpha radius term not recomputed"}
    # iid bootstrap
    est = np.array([cvar(L[rng.integers(0, n, size=n)]) for _ in range(B)])
    se_iid = float(est.std(ddof=1))
    out["se_iid"] = se_iid
    out["block"] = {}
    for ell in (24, 72, 168, 500, 1000, 2000):
        est_b = np.array([cvar(L[stationary_bootstrap_idx(n, ell)]) for _ in range(B)])
        se_b = float(est_b.std(ddof=1))
        vif = (se_b / se_iid) ** 2
        out["block"][str(ell)] = {"se": se_b, "VIF": vif, "n_eff": n / vif}
    # extremal index of the LOSS tail (left tail of returns), time-ordered
    out["theta"] = {}
    for q in (0.95, 0.975, 0.99):
        u = np.quantile(L, q)
        pos = np.where(L > u)[0]
        th = fs_theta(pos)
        out["theta"][str(q)] = {"n_exceed": int(len(pos)), "theta_FS": th, "cluster_size_1_over_theta": (1.0 / th if th else None)}
    # minimax certificate for betabar = k^-gamma (c0 = 1)
    out["certificate"] = {}
    for gamma in (1.0, 2.0):
        bb = lambda k, g=gamma: min(1.0, k ** (-g))
        a_up = a_c(n, bb, 1.0 / 8.0)
        out["certificate"][str(gamma)] = {"a_star": a_up, "N_star": n / (2.0 * a_up), "n_over_Nstar": 2.0 * a_up}
    # autocorrelation of |r| and of the loss-exceedance indicator (descriptive)
    a = np.abs(r[np.isfinite(r)]); a = a - a.mean()
    out["acf_abs_returns"] = {str(k): float(np.dot(a[:-k], a[k:]) / np.dot(a, a)) for k in (1, 6, 24, 168, 720)}
    return out


def main():
    res = {}
    xr, xi = load_xau_hourly()
    print("XAUUSD hourly returns:", len(xr), xi[0], xi[-1])
    res["XAUUSD"] = analyse("XAUUSD hourly", xr)
    del xr
    gc.collect()
    br, bi = load_btc_hourly()
    print("BTC hourly returns:", len(br), bi[0], bi[-1])
    res["BTCUSDT"] = analyse("BTCUSDT hourly", br)
    for k, v in res.items():
        print("==", k)
        print(json.dumps(v, indent=1))
    os.makedirs(os.path.dirname(RES), exist_ok=True)
    with open(RES, "w") as f:
        json.dump(res, f, indent=1)
    print("wrote", RES)


if __name__ == "__main__":
    main()
