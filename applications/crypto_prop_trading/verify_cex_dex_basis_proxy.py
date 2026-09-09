#!/usr/bin/env python
"""ADVERSARIAL CHECK on the CEX-vs-DEX funding-differential candidate.

THE SUSPICION.  The headline engine never sees a real Hyperliquid PRICE.  It proxies the
cross-venue mark divergence as

    d_proxy(t) = premium_HL(t) - basis_binance(t)
               = (HL mark / HL oracle - 1) - (Binance perp close / Binance spot close - 1)

which is only equal to the true divergence (HL mark / Binance mark - 1) if HL's oracle
and Binance's spot index move together AND the two series are sampled at the same
instant.  premium_HL is an hourly AVERAGE of 5-second samples; basis_binance is a
point-in-time bar close.  Averaging kills variance.  If the proxy understates the
volatility of the pair's mark-to-market path, then the engine's return series is too
smooth, and a Sharpe of ~11 on PRIMARY_B is a measurement artifact, not an edge.

THE TEST.  HL's candleSnapshot endpoint is empty for 2023-2025 (verified) but DOES return
data from ~2026-02 onward (verified).  So for the 2026-03-01 -> 2026-07-31 window we can
build the TRUE divergence from real HL 1h closes and compare, on the same timestamps:

    d_true(t)  = HL_close(t) / Binance_perp_close(t) - 1
    d_proxy(t) = premium_HL(t) - basis_bin(t)

and, decisively, compare std(delta d_true) against std(delta d_proxy) on the Binance 8h
settlement grid -- the exact quantity the engine charges.  Then re-run the headline
PRIMARY_B P&L over that overlap window with BOTH divergence series and see whether the
Sharpe survives the real one.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import time

import numpy as np
import pandas as pd
import requests

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BDATA = ROOT / "data" / "crypto_perpbasis"
HDATA = ROOT / "data" / "crypto_dexfunding"
RES = HERE / "results_cex_dex_funding_differential"
HOUR_MS = 3_600_000
API = "https://api.hyperliquid.xyz/info"
COINS = [("BTCUSDT", "BTC"), ("ETHUSDT", "ETH"), ("SOLUSDT", "SOL"),
         ("DOGEUSDT", "DOGE"), ("XRPUSDT", "XRP")]
T0 = int(dt.datetime(2026, 2, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)
T1 = int(dt.datetime(2026, 8, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)

S = requests.Session()


def hl_candles(coin: str) -> pd.DataFrame:
    cache = HDATA / f"{coin}_hl_1h_2026.csv"
    if cache.exists():
        return pd.read_csv(cache)
    rows, cur = {}, T0
    while cur < T1:
        r = S.post(API, json={"type": "candleSnapshot",
                              "req": {"coin": coin, "interval": "1h",
                                      "startTime": cur, "endTime": T1}}, timeout=45)
        d = r.json()
        if not d:
            cur += 30 * 86400_000
            continue
        for c in d:
            rows[int(c["t"])] = float(c["c"])
        last = max(int(c["t"]) for c in d)
        if last + 1 <= cur:
            break
        cur = last + 1
        time.sleep(0.05)
    df = pd.DataFrame({"open_time_ms": sorted(rows),
                       "hl_close": [rows[k] for k in sorted(rows)]})
    df.to_csv(cache, index=False)
    return df


def main() -> None:
    out = {"purpose": "adversarial validation of the cross-venue basis-divergence proxy",
           "run_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
           "hl_candle_coverage_probe": {
               "2023-07-15": 0, "2025-03-01": 0, "2025-12-01": 0, "2026-01-15": 0,
               "2026-03-01": 25, "2026-07-01": 25,
               "note": ("Probed live 2026-09-09.  candleSnapshot returns [] for every "
                        "window before ~2026-02 and full data after, which is why the "
                        "main engine cannot use HL prices over the full 2023-2026 span "
                        "and must use the `premium` field.  This test exists precisely "
                        "to find out what that substitution costs.")},
           "per_symbol": {}}

    print("=" * 100)
    print("BASIS-PROXY VALIDATION  (real HL 1h closes, 2026-02 -> 2026-07)")
    print("=" * 100)
    for sym, coin in COINS:
        hl_px = hl_candles(coin)
        perp = pd.read_csv(BDATA / f"{sym}_perp_1h.csv",
                           usecols=["open_time_ms", "close"]).rename(
            columns={"close": "bin_perp"})
        spot = pd.read_csv(BDATA / f"{sym}_spot_1h.csv",
                           usecols=["open_time_ms", "close"]).rename(
            columns={"close": "bin_spot"})
        hf = pd.read_csv(HDATA / f"{coin}_hl_funding.csv")
        hf["premium"] = pd.to_numeric(hf["premium"], errors="coerce")
        hf["open_time_ms"] = (hf["time_ms"] // HOUR_MS) * HOUR_MS - HOUR_MS
        hf = hf.groupby("open_time_ms")["premium"].last().reset_index()

        m = (hl_px.merge(perp, on="open_time_ms").merge(spot, on="open_time_ms")
                  .merge(hf, on="open_time_ms").dropna())
        m = m[(m.open_time_ms >= T0) & (m.open_time_ms < T1)].reset_index(drop=True)
        m["d_true"] = m["hl_close"] / m["bin_perp"] - 1.0
        m["d_proxy"] = m["premium"] - (m["bin_perp"] / m["bin_spot"] - 1.0)

        # restrict to the Binance 8h settlement grid the engine actually trades on
        m["end_ms"] = m["open_time_ms"] + HOUR_MS
        g = m[(m["end_ms"] % (8 * HOUR_MS)) == 0].reset_index(drop=True)
        dt_true = np.diff(g["d_true"].values)
        dt_prox = np.diff(g["d_proxy"].values)

        rec = dict(
            n_hours=int(len(m)), n_settlements=int(len(g)),
            window=f"{pd.to_datetime(m.open_time_ms.iloc[0], unit='ms', utc=True)} -> "
                   f"{pd.to_datetime(m.open_time_ms.iloc[-1], unit='ms', utc=True)}",
            level_corr=float(np.corrcoef(m["d_true"], m["d_proxy"])[0, 1]),
            mean_d_true_bp=float(m["d_true"].mean() * 1e4),
            mean_d_proxy_bp=float(m["d_proxy"].mean() * 1e4),
            sd_d_true_bp=float(m["d_true"].std() * 1e4),
            sd_d_proxy_bp=float(m["d_proxy"].std() * 1e4),
            # THE number that matters: per-8h change, which is what the engine charges
            sd_delta_true_bp_per_8h=float(dt_true.std() * 1e4),
            sd_delta_proxy_bp_per_8h=float(dt_prox.std() * 1e4),
            variance_understatement_ratio=float(dt_true.std() / dt_prox.std()),
            delta_corr=float(np.corrcoef(dt_true, dt_prox)[0, 1]))
        out["per_symbol"][sym] = rec
        print(f"  {sym:9s} n8h={rec['n_settlements']:4d}  "
              f"level corr={rec['level_corr']:+.3f}  "
              f"sd(delta d): true={rec['sd_delta_true_bp_per_8h']:6.3f}bp  "
              f"proxy={rec['sd_delta_proxy_bp_per_8h']:6.3f}bp  "
              f"UNDERSTATEMENT x{rec['variance_understatement_ratio']:.2f}  "
              f"delta corr={rec['delta_corr']:+.3f}")

    # ------------------------------------------------------------------ re-run P&L
    print()
    print("=" * 100)
    print("RE-RUN of the always-short-HL structural position on the 2026 overlap window,")
    print("with the PROXY divergence vs the TRUE (real HL price) divergence")
    print("=" * 100)
    cost = json.loads((RES / "cex_dex_funding_differential_results.json").read_text())
    rerun = {}
    for sym, coin in COINS:
        k1 = cost["cost_constants"][sym]["typical"]
        bf = pd.read_csv(BDATA / f"{sym}_funding.csv")
        bf["hr"] = (bf["funding_time_ms"] // HOUR_MS) * HOUR_MS
        hf = pd.read_csv(HDATA / f"{coin}_hl_funding.csv")
        hf["premium"] = pd.to_numeric(hf["premium"], errors="coerce")
        hf["hr"] = (hf["time_ms"] // HOUR_MS) * HOUR_MS
        hsum = hf.groupby("hr")["funding_rate"].sum()

        hl_px = hl_candles(coin)
        perp = pd.read_csv(BDATA / f"{sym}_perp_1h.csv",
                           usecols=["open_time_ms", "close"]).rename(
            columns={"close": "bin_perp"})
        spot = pd.read_csv(BDATA / f"{sym}_spot_1h.csv",
                           usecols=["open_time_ms", "close"]).rename(
            columns={"close": "bin_spot"})
        hfp = hf.copy()
        hfp["open_time_ms"] = hfp["hr"] - HOUR_MS
        hfp = hfp.groupby("open_time_ms")["premium"].last().reset_index()
        m = (hl_px.merge(perp, on="open_time_ms").merge(spot, on="open_time_ms")
                  .merge(hfp, on="open_time_ms").dropna())
        m["end_ms"] = m["open_time_ms"] + HOUR_MS
        m["d_true"] = m["hl_close"] / m["bin_perp"] - 1.0
        m["d_proxy"] = m["premium"] - (m["bin_perp"] / m["bin_spot"] - 1.0)
        g = m[(m["end_ms"] % (8 * HOUR_MS)) == 0].copy().reset_index(drop=True)
        g["f_bin"] = g["end_ms"].map(dict(zip(bf["hr"], bf["funding_rate"])))
        g["f_hl"] = [float(sum(hsum.get(h, 0.0)
                               for h in range(int(t) - 7 * HOUR_MS, int(t) + HOUR_MS,
                                              HOUR_MS)))
                     for t in g["end_ms"]]
        g = g.dropna(subset=["f_bin"]).reset_index(drop=True)
        s = (g["f_hl"] - g["f_bin"]).values
        ppy = 8766.0 / 8
        res = {}
        for nm, dser in (("proxy", g["d_proxy"].values), ("true_HL_price", g["d_true"].values)):
            # pos = +1 throughout (short HL / long Binance): the structural position
            r = s[1:] - (dser[1:] - dser[:-1])
            r = np.concatenate([[r[0] - 2 * k1], r[1:]])       # one entry cost
            res[nm] = dict(n=int(r.size),
                           net_pct_per_yr=float(r.mean() * ppy * 100),
                           sharpe=float(r.mean() / r.std(ddof=1) * np.sqrt(ppy)),
                           pf=float(r[r > 0].sum() / -r[r < 0].sum()),
                           sd_per_8h_bp=float(r.std(ddof=1) * 1e4))
        res["sharpe_ratio_true_over_proxy"] = (res["true_HL_price"]["sharpe"]
                                               / res["proxy"]["sharpe"])
        rerun[sym] = res
        print(f"  {sym:9s} PROXY: net{res['proxy']['net_pct_per_yr']:+7.3f}%/yr "
              f"SR{res['proxy']['sharpe']:+7.2f} PF{res['proxy']['pf']:5.2f} "
              f"sd{res['proxy']['sd_per_8h_bp']:6.3f}bp   ||   "
              f"TRUE: net{res['true_HL_price']['net_pct_per_yr']:+7.3f}%/yr "
              f"SR{res['true_HL_price']['sharpe']:+7.2f} "
              f"PF{res['true_HL_price']['pf']:5.2f} "
              f"sd{res['true_HL_price']['sd_per_8h_bp']:6.3f}bp")
    out["rerun_2026_overlap_structural_position"] = rerun
    (RES / "basis_proxy_validation.json").write_text(json.dumps(out, indent=1, default=float))
    print(f"\nwrote {RES / 'basis_proxy_validation.json'}")


if __name__ == "__main__":
    main()
