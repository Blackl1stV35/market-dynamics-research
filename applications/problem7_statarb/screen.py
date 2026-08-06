"""
Problem 7 / applied test — INSTRUMENT SCREENING ONLY.

Computes stationarity / OU-specification diagnostics on the SCREENING SUBSAMPLE
(chronologically first 40% of each instrument's rows). Deliberately computes NO
profitability quantity of any kind, and never touches the held-out 60%.

Candidate series (all fixed, known weights -- no estimated hedge ratio, which is the
error source the theorem does NOT cover):
  * calendar spread   b = c2 - c1                (weights +1,-1)
  * butterfly (CL)    f = c1 - 2*c2 + c3         (weights +1,-2,+1)

Output: screen_results.json
"""
import json
import os

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import dawsn
from statsmodels.tsa.stattools import adfuller, kpss

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "..", "data", "futures", "eia_nymex")
SCREEN_FRAC = 0.40


def D(a):
    return np.sqrt(2.0) * dawsn(a / np.sqrt(2.0))


def a_star(c):
    """Unique root of c = 2a - 2D(a) (Bertram optimum, standardised units)."""
    if c <= 0:
        return 0.0
    f = lambda a: 2 * a - 2 * D(a) - c
    hi = max(2.0, c)
    while f(hi) < 0:
        hi *= 2
    return brentq(f, 1e-12, hi, xtol=1e-14, rtol=1e-15)


def Q(c):
    a = a_star(c)
    return 2 * a / (2 * a - c)


def A_const(c, x=0.0):
    """script-A(c, kappa*Delta) = Q [ 1/4 Psi'^2 phi_s + phi_mu ]."""
    a = a_star(c)
    dstar = a - c / 2.0
    aprime = 1.0 / (2 * a * dstar)
    psip = a - c * aprime
    phis = 1.0 if x == 0 else x / np.tanh(x)
    phimu = 1.0 if x == 0 else (x / 2) / np.tanh(x / 2)
    return Q(c) * (0.25 * psip**2 * phis + phimu), psip, a


def ou_fit(x):
    """Exact-discretisation Gaussian AR(1) MLE == OLS with intercept (Delta = 1 step)."""
    y0, y1 = x[:-1], x[1:]
    n = len(y0)
    X = np.column_stack([np.ones(n), y0])
    beta, *_ = np.linalg.lstsq(X, y1, rcond=None)
    rho = float(beta[1])
    resid = y1 - X @ beta
    vinn = float(np.sqrt(np.mean(resid**2)))
    mu = float(beta[0] / (1 - rho)) if rho < 1 else np.nan
    kappa = float(-np.log(rho)) if 0 < rho < 1 else np.nan
    s_stat = float(vinn / np.sqrt(1 - rho**2)) if abs(rho) < 1 else np.nan
    sigma = float(np.sqrt(2 * kappa) * s_stat) if np.isfinite(kappa) else np.nan
    return dict(rho=rho, kappa=kappa, half_life=float(np.log(2) / kappa) if np.isfinite(kappa) else np.nan,
                mu=mu, s_stat=s_stat, sigma=sigma, v_inn=vinn, n=n,
                s_sample=float(np.std(x, ddof=1)))


def tick_size(p):
    d = np.abs(np.diff(p))
    d = d[d > 1e-12]
    # data are published to 2-3 dp; recover the grid as the modal small increment
    r = np.round(d, 6)
    vals, cnt = np.unique(r[r <= np.percentile(r, 20)], return_counts=True)
    return float(vals[np.argmax(cnt)]) if len(vals) else np.nan


def acf(x, lags):
    x = x - x.mean()
    d = np.dot(x, x)
    return {int(k): float(np.dot(x[:-k], x[k:]) / d) for k in lags}


def diagnose(name, series, dates, inst, tick, screen_n, extra=None):
    x = np.asarray(series, float)
    ok = np.isfinite(x)
    x, dates = x[ok], dates[ok]
    xs = x[:screen_n]
    ds = dates[:screen_n]
    fit = ou_fit(xs)
    kT = fit["kappa"] * len(xs) if np.isfinite(fit["kappa"]) else np.nan

    adf = adfuller(xs, regression="c", autolag="AIC")
    try:
        kp = kpss(xs, regression="c", nlags="auto")
        kpss_stat, kpss_p = float(kp[0]), float(kp[1])
    except Exception:
        kpss_stat, kpss_p = np.nan, np.nan

    lags = [1, 5, 10, 21, 63, 126]
    emp = acf(xs, lags)
    theo = {int(k): float(fit["rho"] ** k) for k in lags}

    # regime stability: ADF rejection rate over disjoint 500-day sub-windows
    W = 500
    rej, tot = 0, 0
    for i in range(0, len(xs) - W + 1, W):
        sub = xs[i:i + W]
        try:
            if adfuller(sub, regression="c", autolag="AIC")[1] < 0.05:
                rej += 1
        except Exception:
            pass
        tot += 1

    # monthly seasonality of the level (R^2 of month dummies), screening subsample
    mon = pd.DatetimeIndex(ds).month
    dm = pd.get_dummies(mon).values.astype(float)
    bb, *_ = np.linalg.lstsq(dm, xs, rcond=None)
    r2_season = float(1 - np.sum((xs - dm @ bb) ** 2) / np.sum((xs - xs.mean()) ** 2))

    out = dict(name=name, inst=inst, n_total=int(len(x)), n_screen=int(len(xs)),
               screen_start=str(pd.Timestamp(ds[0]).date()), screen_end=str(pd.Timestamp(ds[-1]).date()),
               test_start=str(pd.Timestamp(dates[screen_n]).date()), test_end=str(pd.Timestamp(dates[-1]).date()),
               n_test=int(len(x) - screen_n),
               tick=tick, adf_stat=float(adf[0]), adf_p=float(adf[1]),
               kpss_stat=kpss_stat, kpss_p=kpss_p,
               kappa_per_day=fit["kappa"], half_life_days=fit["half_life"],
               mu=fit["mu"], s_stat=fit["s_stat"], sigma_per_sqrtday=fit["sigma"],
               rho1=fit["rho"], kappaT_screen=float(kT),
               acf_emp=emp, acf_ou=theo,
               adf_subwindow_reject_frac=float(rej / tot) if tot else np.nan,
               n_subwindows=tot, r2_month_dummies=r2_season)

    for mult, lab in [(1, "1tick"), (2, "2tick"), (4, "4tick")]:
        ctil = mult * tick
        c = ctil / fit["s_stat"]
        Aval, psip, ast = A_const(c, x=fit["kappa"])
        Pi = fit["sigma"] * np.sqrt(fit["kappa"] / np.pi) * np.exp(-ast**2 / 2)
        out[f"cost_{lab}"] = dict(
            c_tilde=float(ctil), c=float(c), a_star=float(ast),
            A=float(Aval), Psi_prime=float(psip),
            s_channel_share=float(0.25 * psip**2 * (fit["kappa"] / np.tanh(fit["kappa"]) if fit["kappa"] > 0 else 1.0)
                                   / (0.25 * psip**2 * (fit["kappa"] / np.tanh(fit["kappa"]) if fit["kappa"] > 0 else 1.0)
                                      + ((fit["kappa"] / 2) / np.tanh(fit["kappa"] / 2) if fit["kappa"] > 0 else 1.0))),
            oracle_rate_per_day=float(Pi), oracle_rate_per_year=float(Pi * 252),
            kappaT_star_delta10=float(Aval / 0.10),
            T_star_days_delta10=float(Aval / 0.10 / fit["kappa"]))
    if extra:
        out.update(extra)
    return out


def main():
    res = []
    for inst in ["CL", "HO", "RB", "NG"]:
        df = pd.read_csv(os.path.join(DATA, f"{inst}.csv"), parse_dates=["date"])
        df = df.dropna(subset=["c1", "c2"]).reset_index(drop=True)
        n = len(df)
        sn = int(round(SCREEN_FRAC * n))
        tick = tick_size(df["c1"].values)
        hand = df["is_handover"].astype(str).str.lower().eq("true").values
        b = (df["c2"] - df["c1"]).values
        db = np.diff(b)
        jump = dict(
            mean_abs_dspread_handover=float(np.nanmean(np.abs(db[hand[1:]]))),
            mean_abs_dspread_other=float(np.nanmean(np.abs(db[~hand[1:]]))),
            n_handover=int(hand.sum()))
        res.append(diagnose(f"{inst}_c2mc1", b, df["date"].values.astype("datetime64[ns]"),
                            inst, tick, sn, extra=jump))
        if "c3" in df.columns and df["c3"].notna().sum() > 1000:
            d2 = df.dropna(subset=["c3"]).reset_index(drop=True)
            n2 = len(d2)
            f = (d2["c1"] - 2 * d2["c2"] + d2["c3"]).values
            res.append(diagnose(f"{inst}_fly", f, d2["date"].values.astype("datetime64[ns]"),
                                inst, tick, int(round(SCREEN_FRAC * n2))))
    with open(os.path.join(HERE, "screen_results.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)

    cols = ["name", "n_total", "n_screen", "screen_start", "screen_end", "tick", "adf_p", "kpss_p",
            "half_life_days", "kappaT_screen", "s_stat", "adf_subwindow_reject_frac",
            "r2_month_dummies"]
    print(pd.DataFrame(res)[cols].to_string(index=False))
    print()
    for r in res:
        k = r["cost_2tick"]
        print(f"{r['name']:12s} c(2tick)={k['c']:8.4f}  a*={k['a_star']:6.3f}  A={k['A']:8.3f}  "
              f"oracle $/yr={k['oracle_rate_per_year']:9.3f}  T*(10%)={k['T_star_days_delta10']:9.1f}d  "
              f"s-share={k['s_channel_share']:.3f}")
    print()
    for r in res:
        print(f"{r['name']:12s} acf_emp={ {k: round(v,3) for k,v in r['acf_emp'].items()} }")
        print(f"{'':12s} acf_ou = { {k: round(v,3) for k,v in r['acf_ou'].items()} }")


if __name__ == "__main__":
    main()
