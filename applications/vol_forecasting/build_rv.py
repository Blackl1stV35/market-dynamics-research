"""Build daily realized-variance series for the vol-forecasting scoping test.

Sources (all already in this repo or the sibling xauusd_system repo; no new data
acquisition):
  * XAUUSD / USDJPY / GBPJPY  M1 OHLCV bars -> true intraday realized variance
    (sum of squared 5-minute log returns within each UTC-server day).
  * BTC daily OHLC -> Garman-Klass range-based RV proxy (no intraday history here,
    but 11 years of it, which is what we want the long out-of-sample from).

Output: applications/vol_forecasting/results/rv_<SYMBOL>.csv  with columns
  date, rv (daily realized variance of log price), ret (close-to-close log return)

RV is left in "per day" units (variance of a daily log return), not annualised.
"""
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")
XAU = r"D:\xauusd_system"
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))

M1_SOURCES = {
    "XAUUSD": os.path.join(XAU, "bars_2020_2026.csv"),
    "USDJPY": os.path.join(XAU, "bars_USDJPY_full.csv"),
    "GBPJPY": os.path.join(XAU, "bars_GBPJPY_full.csv"),
}

SAMPLE_MIN = 5      # intraday sampling interval in minutes (microstructure-noise guard)
MIN_MOVES_PER_DAY = 100  # a full FX day has 288 five-minute returns

# The MT5 export is padded to a full 1440 bars/day: Saturdays and Sunday 00:00-22:00
# are repeats of the last real price.  Real trading runs Sun 22:00 -> Fri 21:00 in the
# file's timestamps, so the trading day is the 22:00->22:00 window; shifting by +2h
# makes calendar Mon..Fri line up with the five real 24h sessions.
SESSION_SHIFT_H = 2


def build_m1(symbol, path):
    df = pd.read_csv(path, usecols=["datetime", "close"],
                     dtype={"close": np.float64})
    dt = pd.to_datetime(df["datetime"], format="%Y.%m.%d %H:%M")
    df = pd.DataFrame({"dt": dt, "close": df["close"].values})
    df = df[np.isfinite(df["close"]) & (df["close"] > 0)]
    # subsample to SAMPLE_MIN grid
    keep = (df["dt"].dt.minute % SAMPLE_MIN) == 0
    df = df.loc[keep].copy()
    df["date"] = (df["dt"] + pd.Timedelta(hours=SESSION_SHIFT_H)).dt.normalize()
    df["lp"] = np.log(df["close"].values)
    df = df.sort_values("dt")

    # within-day squared log returns (first bar of a day starts a new chain, so the
    # overnight gap is excluded -- standard intraday-RV convention)
    dlp = df["lp"].diff()
    same_day = df["date"].eq(df["date"].shift(1))
    r2 = np.where(same_day.values, dlp.values ** 2, np.nan)
    tmp = pd.DataFrame({"date": df["date"].values, "r2": r2})
    tmp = tmp.dropna()
    g = tmp.groupby("date")["r2"]
    rv = g.sum()
    # count *real* (nonzero) 5-min moves so padded/holiday days are dropped
    nmove = tmp.assign(m=(tmp["r2"] > 0).astype(int)).groupby("date")["m"].sum()
    rv = rv[nmove.reindex(rv.index).values >= MIN_MOVES_PER_DAY]

    # daily close-to-close return (for GARCH), from the last M1 close of each day
    lastclose = df.groupby("date")["lp"].last()
    lastclose = lastclose.reindex(rv.index)
    ret = lastclose.diff()

    out = pd.DataFrame({"date": rv.index, "rv": rv.values, "ret": ret.values})
    out = out.dropna()
    out = out[out["rv"] > 0]
    return out


def build_btc():
    path = os.path.join(REPO, "data", "crypto", "btc_1d.csv")
    df = pd.read_csv(path, parse_dates=["date"])
    # drop rows with impossible OHLC (one Coinbase bad tick: 2017-04-15 low = 0.06)
    ok = ((df["low"] > 0) & (df["low"] <= df[["open", "close"]].min(axis=1) * 1.001)
          & (df["high"] >= df[["open", "close"]].max(axis=1) * 0.999)
          & (np.log(df["high"] / df["low"]) < 1.5))
    df = df.loc[ok].reset_index(drop=True)
    o, h, l, c = (np.log(df[k].values.astype(float)) for k in ("open", "high", "low", "close"))
    # Garman-Klass daily variance estimator (~7x more efficient than r^2; the best
    # RV proxy available from daily OHLC alone)
    gk = 0.5 * (h - l) ** 2 - (2 * np.log(2) - 1) * (c - o) ** 2
    ret = np.diff(c, prepend=np.nan)
    out = pd.DataFrame({"date": df["date"].values, "rv": gk, "ret": ret})
    out = out.dropna()
    out = out[out["rv"] > 0]
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    for sym, path in M1_SOURCES.items():
        if not os.path.exists(path):
            print(f"SKIP {sym}: {path} missing")
            continue
        d = build_m1(sym, path)
        d.to_csv(os.path.join(OUT, f"rv_{sym}.csv"), index=False)
        print(f"{sym}: {len(d)} days  {d['date'].min().date()}..{d['date'].max().date()} "
              f"mean sqrt(rv)={np.sqrt(d['rv'].mean())*100:.3f}%/day")
    d = build_btc()
    d.to_csv(os.path.join(OUT, "rv_BTC.csv"), index=False)
    print(f"BTC: {len(d)} days  {d['date'].min().date()}..{d['date'].max().date()} "
          f"mean sqrt(rv)={np.sqrt(d['rv'].mean())*100:.3f}%/day")


if __name__ == "__main__":
    main()
