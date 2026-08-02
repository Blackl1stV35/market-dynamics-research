"""
Build the analysis panel for the crypto perp-funding / adverse-selection application.

Inputs (reused, not re-fetched): data/crypto/{btc,eth}_1d.csv, data/crypto/{btc,eth}_funding.csv
Output: applications/crypto_adverse_selection/results/panel_{btc,eth}.csv

All variables are constructed causally (no look-ahead): F_t, dF_t, M_t and OF_t use only
information available by the close of day t; R_t^h is the strictly-forward label.

Column definitions (see attempt1.md Part B for the pre-registration these feed):
  ret            r_t   = ln(close_t) - ln(close_{t-1})
  fund           F_t   = sum of the day's funding-rate prints (typically 3 x 8h prints)
  fund_ma7       trailing 7-day mean of fund, ending at t
  fund_accel     dF_t  = fund_ma7[t] - fund_ma7[t-7]   (week-over-week change in funding)
  mom7           M_t^(7) = ln(close_t) - ln(close_{t-7})
  mom14          M_t^(14) = ln(close_t) - ln(close_{t-14})
  of7            OF_t  = sum_{tau=t-6..t} sign(ret_tau) * (volume_tau / trailing63_median_volume)
  fwd_ret_h      R_t^h = ln(close_{t+h}) - ln(close_t), h in {1,3,7,14}
"""
import numpy as np
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "crypto"
OUT = Path(__file__).resolve().parent / "results"
OUT.mkdir(exist_ok=True)

HORIZONS = [1, 3, 7, 14]


def load_ohlcv(sym):
    o = pd.read_csv(DATA / f"{sym}_1d.csv")
    o["date"] = pd.to_datetime(o["date"]).dt.normalize()
    o = o.sort_values("date").drop_duplicates("date").reset_index(drop=True)
    assert (o["date"].diff().dropna() == pd.Timedelta(days=1)).all(), "gap in OHLCV daily index"
    return o


def load_funding(sym):
    f = pd.read_csv(DATA / f"{sym}_funding.csv")
    f["funding_time_utc"] = pd.to_datetime(f["funding_time_utc"], utc=True, format="ISO8601")
    f["date"] = f["funding_time_utc"].dt.tz_localize(None).dt.normalize()
    daily = f.groupby("date")["funding_rate"].sum().rename("fund").reset_index()
    return daily


def build_panel(sym):
    o = load_ohlcv(sym)
    fnd = load_funding(sym)

    df = o.merge(fnd, on="date", how="inner")  # inner: restrict to the funding-covered era
    df = df.sort_values("date").reset_index(drop=True)

    df["close"] = df["close"].astype(float)
    df["volume"] = df["volume"].astype(float)
    df["logc"] = np.log(df["close"])
    df["ret"] = df["logc"].diff()

    # funding smoothing / acceleration (trailing only, causal)
    df["fund_ma7"] = df["fund"].rolling(7, min_periods=7).mean()
    df["fund_accel"] = df["fund_ma7"] - df["fund_ma7"].shift(7)

    # momentum controls
    df["mom7"] = df["logc"] - df["logc"].shift(7)
    df["mom14"] = df["logc"] - df["logc"].shift(14)

    # order-flow-style proxy from OHLCV alone (Lee-Ready-style sign proxy x size,
    # volume-normalized by a trailing, past-inclusive 63d median to remove the secular
    # volume trend -- causal, uses only data up to and including tau)
    sign_ret = np.sign(df["ret"]).fillna(0.0)
    vol_med63 = df["volume"].rolling(63, min_periods=30).median()
    norm_vol = df["volume"] / vol_med63
    signed_norm_vol = sign_ret * norm_vol
    df["of7"] = signed_norm_vol.rolling(7, min_periods=7).sum()

    # forward return labels (strictly future, not used in any predictor)
    for h in HORIZONS:
        df[f"fwd_ret_{h}"] = df["logc"].shift(-h) - df["logc"]

    keep = ["date", "close", "volume", "ret", "fund", "fund_ma7", "fund_accel",
            "mom7", "mom14", "of7"] + [f"fwd_ret_{h}" for h in HORIZONS]
    panel = df[keep].copy()
    return panel


def main():
    for sym in ["btc", "eth"]:
        panel = build_panel(sym)
        out_path = OUT / f"panel_{sym}.csv"
        panel.to_csv(out_path, index=False)
        n_complete = panel.dropna(subset=["fund_accel", "mom14", "of7", "fwd_ret_14"]).shape[0]
        print(f"{sym}: {len(panel)} raw rows, {n_complete} rows with all predictors+labels non-NaN, "
              f"date range {panel['date'].min().date()} .. {panel['date'].max().date()}")
        print(f"  -> {out_path}")


if __name__ == "__main__":
    main()
