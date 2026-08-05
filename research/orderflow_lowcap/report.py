"""Joins the step-1 screen (candidates.json) to the step-2/3 measurements
(flowshare.json) and prints the three tables the scoping note reports:

  T1  the screen: size, observed spread, realistic round-trip cost
  T2  step 2 -- flow-driven share of return variance vs BTC/ETH  (the gate)
  T3  step 3 -- the flow-driven momentum band, its flip, and its gross edge in
      bp against that pair's own measured cost

Round-trip cost = 2 x taker fee + 1 full spread.  Binance USDT-M perpetual
taker fee is 0.05% per side at VIP0 (0.045% paying fees in BNB); the spread is
the mean of 8 live bookTicker snapshots taken by select_candidates.py.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "results"

BASE = ["BTCUSDT", "ETHUSDT"]
CAND = ["1000PEPEUSDT", "LINKUSDT", "XMRUSDT", "ARBUSDT", "NEARUSDT"]
FEE_RT_BP = 10.0


def main() -> None:
    cj = json.load(open(OUT / "candidates.json"))
    fs = json.load(open(OUT / "flowshare.json"))
    scr = {r["symbol"]: r for r in cj["all_rows"]}

    print("\nT1  screen (live Binance USDT-M perpetual, keyless public endpoints)")
    print(f"{'symbol':<14}{'24h $vol':>14}{'x smaller':>11}{'spread bp':>11}"
          f"{'tick bp':>9}{'RT cost bp':>12}{'yrs':>6}")
    for s in BASE + CAND:
        r = scr[s]
        x = cj["ref_vol_usd"] / r["quote_vol_24h_usd"]
        print(f"{s:<14}{r['quote_vol_24h_usd']:>14,.0f}{x:>11.1f}"
              f"{r['spread_bp_mean']:>11.2f}{r['tick_bp']:>9.2f}"
              f"{FEE_RT_BP + r['spread_bp_mean']:>12.2f}{r['years_listed']:>6.1f}")

    print("\nT2  flow-driven share of return variance   (THE GATE)")
    print(f"{'symbol':<14}{'share 2^12':>11}{'debiased':>10}{'share 2^17':>11}"
          f"{'debiased':>10}{'coh med':>9}{'hi-band':>9}{'sig1m bp':>10}"
          f"{'tick/sig':>9}{'empty':>8}")
    rows = {}
    for s in BASE + CAND:
        if s not in fs:
            continue
        o = fs[s]
        da, dm = o["dec_alt"], o["dec_main"]
        sig = 1e4 * o["r_std"]
        rows[s] = dict(share=da["flow_share_debiased"], sig=sig)
        print(f"{s:<14}{da['flow_share']:>11.3f}{da['flow_share_debiased']:>10.3f}"
              f"{dm['flow_share']:>11.3f}{dm['flow_share_debiased']:>10.3f}"
              f"{da['coh_median']:>9.3f}{da['flow_share_hi_debiased']:>9.3f}"
              f"{sig:>10.2f}{scr[s]['tick_bp'] / sig:>9.3f}"
              f"{o['empty_minute_frac']:>8.4f}")
    base = np.mean([rows[s]["share"] for s in BASE if s in rows])
    print(f"\n   BTC/ETH mean debiased share (2^12) = {base:.3f}")
    for s in CAND:
        if s in rows:
            print(f"   {s:<14} ratio vs BTC/ETH = {rows[s]['share'] / base:6.3f}")

    print("\nT3  flow-driven momentum band and its economics")
    print(f"{'symbol':<14}{'flip min':>10}{'peak edge bp':>14}{'at l':>7}"
          f"{'RT cost bp':>12}{'edge/cost':>11}{'t(l=3)':>9}{'fracpos':>9}")
    for s in BASE + CAND:
        if s not in fs:
            continue
        o = fs[s]
        b = o["band_alt"]
        flips = b["flow_flips"]
        flip = flips[0][0] if flips and flips[0][1] == 1 else float("nan")
        lags = np.array(b["lags"])
        A = np.array(b["A_flow"])
        e = np.array(b["edge_bp"])
        # the initial momentum band = the leading run of A_flow > 0 from l = 1
        k = 0
        while k < A.size and A[k] > 0:
            k += 1
        pk = float(e[:k].max()) if k else 0.0
        pl = int(lags[:k][int(np.argmax(e[:k]))]) if k else -1
        cost = FEE_RT_BP + scr[s]["spread_bp_mean"]
        ch = o["chunk_alt"]
        j = ch["lags"].index(3)
        print(f"{s:<14}{flip:>10.2f}{pk:>14.3f}{pl:>7d}{cost:>12.2f}"
              f"{pk / cost:>11.3f}{ch['t'][j]:>9.2f}{ch['frac_pos'][j]:>9.2f}")

    print("\nT2b  gate stability: flow share (2^12, debiased) per half-year, and"
          "\n     Spearman(flow share, log 24h volume) across all 7 symbols")
    for s in BASE + CAND:
        if s in fs and "share_subperiods" in fs[s]:
            v = fs[s]["share_subperiods"]
            print(f"   {s:<14}" + "".join(f"{x:8.3f}" for x in v)
                  + f"   min={min(v):.3f} max={max(v):.3f}")
    syms = [s for s in BASE + CAND if s in fs]
    sh = np.array([fs[s]["dec_alt"]["flow_share_debiased"] for s in syms])
    vo = np.array([scr[s]["quote_vol_24h_usd"] for s in syms])
    rk = lambda a: np.argsort(np.argsort(a)).astype(float)
    rho = float(np.corrcoef(rk(sh), rk(vo))[0, 1])
    print(f"   Spearman rho = {rho:+.3f}  "
          f"({'MORE volume -> MORE flow share' if rho > 0 else 'less volume -> more flow share'})")

    print("\nT4  total-return economics (not flow-decomposed), 2^17 grid")
    print(f"{'symbol':<14}{'best edge bp':>13}{'at l (min)':>11}{'RT cost bp':>12}"
          f"{'edge/cost':>11}{'l=1295 bp':>11}")
    for s in BASE + CAND:
        if s not in fs:
            continue
        b = fs[s]["band_main"]
        lags = np.array(b["lags"])
        edge_tot = np.array(b["edge_total_bp"])
        k = int(np.nanargmax(edge_tot))
        cost = FEE_RT_BP + scr[s]["spread_bp_mean"]
        j = int(np.argmin(np.abs(lags - 1295)))
        print(f"{s:<14}{edge_tot[k]:>13.2f}{lags[k]:>11d}{cost:>12.2f}"
              f"{edge_tot[k] / cost:>11.3f}{edge_tot[j]:>11.2f}")

    print("\nT3b  robustness of the flow-band flip (nperseg / debiasing)")
    for s in BASE + CAND:
        if s not in fs:
            continue
        o = fs[s]
        f_ = lambda k: (o[k]["flow_flips"][0][0]
                        if o[k]["flow_flips"] and o[k]["flow_flips"][0][1] == 1
                        else None)
        print(f"   {s:<14} 2^17={f_('band_main')}  2^12={f_('band_alt')}  "
              f"2^12-debiased={f_('band_alt_debiased')}")


if __name__ == "__main__":
    main()
