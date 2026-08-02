"""Layer 3: perpetual-futures funding-rate cross-check of the BH mechanism.

The dichotomy's transient regime requires chartist DOMINANCE (n_2 near 1).
Perp funding is a direct, crypto-unique positioning observable: longs pay
shorts when the perp trades above index (crowded trend-chasing longs =>
positive funding; crowded shorts => negative). If Layer-1 explosive episodes
are really the model's transient regime, they should coincide with
positioning-extremity: |funding| elevated, sign aligned with the sign of the
price deviation (positive in melt-ups, negative in melt-downs).

Test: episode days (BSADF > cv95, from layer1) vs non-episode days over the
funding sample (2019-09+). Difference in mean |funding| and in signed
sign-alignment, with circular-block-bootstrap p-values (30d blocks).

Outputs -> results/layer3_funding.json (+ console table)
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "data" / "crypto"
RES = HERE / "results"

BLOCK = 30
N_BOOT = 2000
SEED = 20260804


def daily_funding(asset: str) -> pd.Series:
    df = pd.read_csv(DATA / f"{asset}_funding.csv")
    ts = pd.to_datetime(df["funding_time_utc"], format="ISO8601", utc=True)
    df["date"] = ts.dt.tz_convert(None).dt.normalize()
    return df.groupby("date")["funding_rate"].sum()  # daily carry (~3x8h)


def block_boot_pvalue(series: np.ndarray, mask: np.ndarray, stat_fn,
                      n_boot: int, block: int,
                      rng: np.random.Generator) -> float:
    """P(stat under null >= observed): circular block bootstrap of the
    series (mask held fixed), destroying the series/mask alignment."""
    obs = stat_fn(series, mask)
    T = len(series)
    n_blocks = int(np.ceil(T / block))
    count = 0
    for _ in range(n_boot):
        starts = rng.integers(0, T, size=n_blocks)
        idx = (starts[:, None] + np.arange(block)[None, :]).ravel() % T
        bs = series[idx[:T]]
        if stat_fn(bs, mask) >= obs:
            count += 1
    return (count + 1) / (n_boot + 1)


def main():
    rng = np.random.default_rng(SEED)
    out = {}
    for asset in ("btc", "eth"):
        l1 = pd.read_csv(RES / f"layer1_{asset}.csv", parse_dates=["date"])
        l1 = l1.set_index("date")
        f = daily_funding(asset)
        df = l1.join(f.rename("funding"), how="inner").dropna(
            subset=["funding", "bsadf", "cv95"])
        df["episode"] = df["bsadf"] > df["cv95"]
        df["align"] = np.sign(df["funding"]) * np.sign(df["log_dev_ewma"])

        fund = df["funding"].values
        mask = df["episode"].values
        align = df["align"].values

        def diff_absmean(s, m):
            return np.abs(s[m]).mean() - np.abs(s[~m]).mean()

        def diff_align(s, m):
            return s[m].mean() - s[~m].mean()

        n_ep = int(mask.sum())
        res = {
            "n_days": int(len(df)),
            "n_episode_days": n_ep,
            "funding_mean_episode_annualized": None,
            "funding_mean_rest_annualized": round(
                float(fund[~mask].mean() * 365), 4),
            "absfunding_mean_episode": None,
            "absfunding_mean_rest": round(float(np.abs(fund[~mask]).mean()), 6),
            "p_absfunding": None,
            "sign_align_episode": None,
            "sign_align_rest": round(float(align[~mask].mean()), 3),
            "p_align": None,
        }
        if n_ep >= 10:
            res["funding_mean_episode_annualized"] = round(
                float(fund[mask].mean() * 365), 4)
            res["absfunding_mean_episode"] = round(
                float(np.abs(fund[mask]).mean()), 6)
            res["p_absfunding"] = round(block_boot_pvalue(
                fund, mask, diff_absmean, N_BOOT, BLOCK, rng), 4)
            res["sign_align_episode"] = round(float(align[mask].mean()), 3)
            res["p_align"] = round(block_boot_pvalue(
                align, mask, diff_align, N_BOOT, BLOCK, rng), 4)
        out[asset] = res

        # per-episode annualized funding table
        eps = json.load(open(RES / "layer1_episodes.json"))[asset]["episodes_cv95"]
        table = []
        for e in eps:
            m = (df.index >= e["start"]) & (df.index <= e["end"])
            if m.sum() == 0:
                continue
            table.append({
                "start": e["start"], "end": e["end"],
                "funding_ann": round(float(df.loc[m, "funding"].mean() * 365), 3),
                "mean_dev": round(float(df.loc[m, "log_dev_ewma"].mean()), 3)})
        out[asset]["episodes"] = table

        print(f"[{asset}] funding sample {df.index[0].date()}..{df.index[-1].date()}, "
              f"{n_ep} episode days / {len(df)}")
        print(f"  |funding| episode {res['absfunding_mean_episode']} vs rest "
              f"{res['absfunding_mean_rest']}  (p={res['p_absfunding']})")
        print(f"  sign-align episode {res['sign_align_episode']} vs rest "
              f"{res['sign_align_rest']}  (p={res['p_align']})")
        for row in table:
            print(f"    {row['start']}..{row['end']}: funding_ann="
                  f"{row['funding_ann']:+.1%} mean_dev={row['mean_dev']:+.2f}")

    with (RES / "layer3_funding.json").open("w") as fjson:
        json.dump(out, fjson, indent=1)


if __name__ == "__main__":
    main()
