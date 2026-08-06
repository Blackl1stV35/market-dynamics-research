"""
Problem 7 / applied test — INSTRUMENT SCREENING, round 2 (sharper OU diagnostics).

Still SCREENING SUBSAMPLE ONLY (first 40% of rows). No profitability computed anywhere.

Adds the three diagnostics that actually discriminate "single OU" from "something else":
  (D1) horizon-consistency of kappa:  kappa_h := -ln(acf(h))/h  must be FLAT in h.
  (D2) s-consistency:  ratio  s_MLE / s_sample  must be 1 (Lemma 2 says the two
       estimators coincide to first order under a true OU; they diverge badly if the
       series is a fast + slow two-factor mixture).
  (D3) heteroskedasticity across the sample: ratio of innovation sd in the last third
       to the first third of the screening window.
Plus deterministic-seasonality R^2 and the alternative scale-free spread definitions.
"""
import json
import os

import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import adfuller

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "..", "data", "futures", "eia_nymex")
SCREEN_FRAC = 0.40
LAGS = [1, 2, 5, 10, 21, 42, 63]


def ou_fit(x):
    y0, y1 = x[:-1], x[1:]
    X = np.column_stack([np.ones(len(y0)), y0])
    beta, *_ = np.linalg.lstsq(X, y1, rcond=None)
    rho = float(beta[1])
    resid = y1 - X @ beta
    vinn = float(np.sqrt(np.mean(resid**2)))
    return rho, vinn, float(beta[0] / (1 - rho))


def acf(x, k):
    z = x - x.mean()
    return float(np.dot(z[:-k], z[k:]) / np.dot(z, z))


def diag(name, x, dates, tick):
    x = np.asarray(x, float)
    ok = np.isfinite(x)
    x, dates = x[ok], dates[ok]
    n = len(x)
    sn = int(round(SCREEN_FRAC * n))
    xs, ds = x[:sn], pd.DatetimeIndex(dates[:sn])

    rho, vinn, mu = ou_fit(xs)
    s_mle = vinn / np.sqrt(1 - rho**2) if abs(rho) < 1 else np.nan
    s_samp = float(np.std(xs, ddof=1))

    kap = {}
    for h in LAGS:
        r = acf(xs, h)
        kap[h] = float(-np.log(r) / h) if r > 0 else np.nan
    kv = np.array([kap[h] for h in LAGS if np.isfinite(kap[h])])
    flat = float(np.nanmax(kv) / np.nanmin(kv)) if len(kv) > 1 else np.nan

    third = sn // 3
    d = np.diff(xs)
    het = float(np.std(d[-third:]) / np.std(d[:third]))

    mon = ds.month
    dm = pd.get_dummies(mon).values.astype(float)
    bb, *_ = np.linalg.lstsq(dm, xs, rcond=None)
    r2s = float(1 - np.sum((xs - dm @ bb) ** 2) / np.sum((xs - xs.mean()) ** 2))

    return dict(
        name=name, n=n, n_screen=sn,
        screen=f"{ds[0].date()}..{ds[-1].date()}",
        test=f"{pd.Timestamp(dates[sn]).date()}..{pd.Timestamp(dates[-1]).date()}",
        adf_p=float(adfuller(xs, regression="c", autolag="AIC")[1]),
        rho1=rho, hl_lag1=float(np.log(2) / -np.log(rho)) if 0 < rho < 1 else np.nan,
        kappa_h={str(h): kap[h] for h in LAGS},
        kappa_flatness=flat,
        s_mle=float(s_mle), s_sample=s_samp, s_ratio=float(s_mle / s_samp),
        hetero_last_over_first=het, r2_season=r2s,
        tick=tick, c_2tick_on_s_sample=float(2 * tick / s_samp) if tick else np.nan,
    )


def main():
    rows = []
    for inst in ["CL", "HO", "RB", "NG"]:
        df = pd.read_csv(os.path.join(DATA, f"{inst}.csv"), parse_dates=["date"])
        df = df.dropna(subset=["c1", "c2"]).reset_index(drop=True)
        dts = df["date"].values
        c1, c2 = df["c1"].values, df["c2"].values
        # observed price grid: are all settlements on a k-decimal grid?
        gran = {k: float(np.mean(np.abs(np.round(c1, k) - c1) < 1e-9)) for k in (2, 3, 4)}
        tick = 0.01 if gran[2] > 0.999 else (0.001 if gran[3] > 0.999 else 0.0001)
        rows.append(dict(diag(f"{inst}:c2-c1", c2 - c1, dts, tick), grid=gran))
        with np.errstate(divide="ignore", invalid="ignore"):
            pos = (c1 > 0) & (c2 > 0)
            lr = np.where(pos, np.log(np.where(pos, c2, 1) / np.where(pos, c1, 1)), np.nan)
        rows.append(dict(diag(f"{inst}:log(c2/c1)", lr, dts, np.nan), grid=gran))
        if inst == "CL":
            m = df["c3"].notna().values
            fly = np.where(m, c1 - 2 * c2 + df["c3"].values, np.nan)
            rows.append(dict(diag("CL:fly", fly, dts, tick), grid=gran))

    with open(os.path.join(HERE, "screen2_results.json"), "w") as fh:
        json.dump(rows, fh, indent=1, default=float)

    t = pd.DataFrame(rows)
    print(t[["name", "n_screen", "screen", "adf_p", "hl_lag1", "kappa_flatness",
             "s_ratio", "hetero_last_over_first", "r2_season", "c_2tick_on_s_sample"]]
          .to_string(index=False, float_format=lambda v: f"{v:.4g}"))
    print("\nkappa_h  (flat in h  <=>  single OU):")
    for r in rows:
        print(f"  {r['name']:16s} " + "  ".join(f"h={h}:{r['kappa_h'][str(h)]:.4f}"
                                                for h in LAGS if np.isfinite(r['kappa_h'][str(h)])))
    print("\nprice grid occupancy (frac of c1 settlements on a k-dp grid):")
    for inst_row in rows:
        if inst_row["name"].endswith("c2-c1"):
            print(f"  {inst_row['name']:16s} {inst_row['grid']}  -> tick={inst_row['tick']}")


if __name__ == "__main__":
    main()
