#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
v1_inputs.py -- INDEPENDENT reader of the cached daily inputs (does not import crypto_500.py, the engine, or the
candidate modules).  Writes verify/inputs_indep.npz.

Reads (read-only) D:/market-dynamics-research/data/gmx_pdlp/{ETH,BTC,SOL}_{oi_hourly,poolvalue_hourly,poolstate_daily}.csv
and D:/market-dynamics-research/data/crypto_perpbasis/{ETH,BTC,SOL}USDT_{perp_1h,funding}*.csv .

Also extracts, for the intraday-margin test, the hourly perp high/low aligned to each UTC day.
"""
import sys
sys.dont_write_bytecode = True
import os, csv, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
GMX = "D:/market-dynamics-research/data/gmx_pdlp"
PB = "D:/market-dynamics-research/data/crypto_perpbasis"
DAY = 86400
DAYMS = 86_400_000
POOLS = ["ETH", "BTC", "SOL"]
DEC = {"ETH": (18, 6, 18), "BTC": (8, 6, 8), "SOL": (9, 6, 9)}   # long, short, index token decimals (GMX market config)
BIN = {"ETH": "ETHUSDT", "BTC": "BTCUSDT", "SOL": "SOLUSDT"}


def read_csv_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        for row in r:
            yield row


def pool_daily(sym):
    ldec, sdec, idec = DEC[sym]
    px_scale = 10.0 ** (30 - idec)
    oi = {}
    for row in read_csv_rows(f"{GMX}/{sym}_oi_hourly.csv"):
        ts = int(row["snapshotTimestamp"])
        if ts % DAY == 0 and ts not in oi:
            px = (float(row["indexTokenMinPrice"]) + float(row["indexTokenMaxPrice"])) / 2.0 / px_scale
            oi[ts] = (px, float(row["longOpenInterestInTokens"]) / 10.0 ** idec,
                      float(row["shortOpenInterestInTokens"]) / 10.0 ** idec)
    pv = {}
    for row in read_csv_rows(f"{GMX}/{sym}_poolvalue_hourly.csv"):
        ts = int(row["snapshotTimestamp"])
        if ts % DAY == 0 and ts not in pv:
            pv[ts] = float(row["lastPoolValue"]) / 1e30
    ps = {}
    for row in read_csv_rows(f"{GMX}/{sym}_poolstate_daily.csv"):
        ts = int(row["ts"])
        if ts not in ps:
            ps[ts] = (float(row["long_amt"]) / 10.0 ** ldec, float(row["pipa"]) / 10.0 ** idec,
                      float(row["supply"]) / 1e18)
    out = {}
    for ts in sorted(set(oi) & set(pv) & set(ps)):
        px, ltok, stok = oi[ts]
        long_amt, pipa, supply = ps[ts]
        v = pv[ts]
        if not (v > 0 and supply > 0):
            continue
        delta_tok = long_amt - pipa - (ltok - stok)
        out[ts] = dict(gm=v / supply, D=delta_tok * px / v, pool_value=v, idx_px=px)
    return out


def perp_rows(sym):
    """daily-open series + hourly high/low; first occurrence wins across [main, tail_0908, tail_0910]."""
    b = BIN[sym]
    files = [f"{PB}/{b}_perp_1h.csv", f"{PB}/{b}_perp_1h_tail_20260908.csv", f"{PB}/{b}_perp_1h_tail_20260910.csv"]
    seen = {}
    for p in files:
        if not os.path.exists(p):
            continue
        for row in read_csv_rows(p):
            t = int(row["open_time_ms"])
            if t not in seen:
                seen[t] = (float(row["open"]), float(row["high"]), float(row["low"]), float(row["close"]))
    return seen


def funding_prints(sym):
    b = BIN[sym]
    files = [f"{PB}/{b}_funding.csv", f"{PB}/{b}_funding_tail_20260908.csv", f"{PB}/{b}_funding_tail_20260910.csv"]
    seen = {}
    for p in files:
        if not os.path.exists(p):
            continue
        for row in read_csv_rows(p):
            ft = int(row["funding_time_ms"])
            k = ft // 1000
            if k not in seen:
                seen[k] = (ft, float(row["funding_rate"]))
    return sorted(seen.values())


def main():
    pools = {s: pool_daily(s) for s in POOLS}
    common = sorted(set.intersection(*[set(pools[s]) for s in POOLS]))
    perp = {s: perp_rows(s) for s in POOLS}
    fund = {s: funding_prints(s) for s in POOLS}

    # contiguous daily grid
    ts_all = np.arange(common[0], common[-1] + DAY, DAY)
    idx = [t for t in ts_all if t in pools["ETH"] and t in pools["BTC"] and t in pools["SOL"]]
    missing_pool_days = int(len(ts_all) - len(idx))

    def daily_open(s, t):
        r = perp[s].get(int(t) * 1000)
        return r[0] if r else np.nan

    # funding aggregated two ways.  A: the engine's stated convention  day=(ft-1)//DAYMS (mixes .000 vs .00x ms stamps)
    #                                B: strict forward-exclusive: a print at 00:00 of day t+1 belongs to day t
    def fund_daily(s, mode):
        d = {}
        for ft, r in fund[s]:
            if mode == "A":
                k = (ft - 1) // DAYMS
            else:
                k = (ft - 60_000) // DAYMS          # 00:00:00.00x of day t+1 -> day t;  08:00/16:00 stay in their own day
            d[k * DAY] = d.get(k * DAY, 0.0) + r
        return d

    fA = {s: fund_daily(s, "A") for s in POOLS}
    fB = {s: fund_daily(s, "B") for s in POOLS}

    T0 = len(idx)
    GM = np.array([[pools[s][t]["gm"] for s in POOLS] for t in idx])
    D = np.array([[pools[s][t]["D"] for s in POOLS] for t in idx])
    PX = np.array([[daily_open(s, t) for s in POOLS] for t in idx])
    FA = np.array([[fA[s].get(int(t), np.nan) for s in POOLS] for t in idx])
    FB = np.array([[fB[s].get(int(t), np.nan) for s in POOLS] for t in idx])

    # valid span exactly as the strategy needs it: D finite, next-day GM ratio finite, next-day perp finite
    def fwd(v):
        return np.vstack([v[1:], np.full((1, v.shape[1]), np.nan)])
    valid = np.isfinite(D).all(1) & np.isfinite(fwd(GM)).all(1) & np.isfinite(fwd(PX)).all(1) & np.isfinite(PX).all(1)
    vi = np.where(valid)[0]
    f0, l0 = int(vi[0]), int(vi[-1])
    sl = slice(f0, l0 + 1)
    ts = np.array(idx)[sl]
    # hourly high/low: for each day t collect the 24 hourly bars starting at t*1000 ms (open_time in [t, t+1day))
    HL = np.full((len(ts), 24, 3, 2), np.nan)     # [day, hour, pool, (high, low)]
    for j, s in enumerate(POOLS):
        for di, t in enumerate(ts):
            for h in range(24):
                r = perp[s].get((int(t) + h * 3600) * 1000)
                if r:
                    HL[di, h, j, 0] = r[1]
                    HL[di, h, j, 1] = r[2]
    dates = [np.datetime_as_string(np.datetime64(int(t), "s"), unit="D") for t in ts]
    # funding print statistics (how many prints land in a day-bin, and 00:00 stamps with ms>0)
    stats = {}
    for s in POOLS:
        cnt = {}
        for ft, r in fund[s]:
            k = (ft - 1) // DAYMS
            cnt[k] = cnt.get(k, 0) + 1
        vals = np.array([cnt.get(int(t) // DAY, 0) for t in ts])
        zero_ms = sum(1 for ft, r in fund[s] if ft % DAYMS == 0)
        pos_ms_midnight = sum(1 for ft, r in fund[s] if 0 < ft % DAYMS < 60_000)
        stats[s] = dict(n_prints=len(fund[s]),
                        days_with_3_prints_A=int((vals == 3).sum()), days_with_2_prints_A=int((vals == 2).sum()),
                        days_with_4_prints_A=int((vals == 4).sum()), days_other_A=int(((vals != 3) & (vals != 2) & (vals != 4)).sum()),
                        n_midnight_prints_stamped_exactly_000ms=int(sum(1 for ft, r in fund[s] if ft % DAYMS == 0)),
                        n_midnight_prints_stamped_1_to_59999ms=int(pos_ms_midnight))
    np.savez_compressed(os.path.join(HERE, "inputs_indep.npz"), ts=ts, D=D[sl], GM=GM[sl], PX=PX[sl], FA=FA[sl], FB=FB[sl], HL=HL)
    info = dict(first=dates[0], last=dates[-1], T=len(dates), missing_pool_days_in_grid=missing_pool_days,
                nan_FA_last=int(np.isnan(FA[sl][:-1]).sum()), nan_FB_last=int(np.isnan(FB[sl][:-1]).sum()),
                funding_bin_stats=stats,
                sum_funding_A_vs_B=[float(np.nansum(FA[sl][:-1, j])) for j in range(3)] + [float(np.nansum(FB[sl][:-1, j])) for j in range(3)],
                px_summary={s: dict(min=float(np.nanmin(PX[sl][:, j])), max=float(np.nanmax(PX[sl][:, j])),
                                    first=float(PX[sl][0, j]), last=float(PX[sl][-1, j])) for j, s in enumerate(POOLS)},
                D_summary={s: dict(min=float(D[sl][:, j].min()), mean=float(D[sl][:, j].mean()), max=float(D[sl][:, j].max()))
                           for j, s in enumerate(POOLS)})
    json.dump(info, open(os.path.join(HERE, "inputs_indep_info.json"), "w"), indent=1)
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
