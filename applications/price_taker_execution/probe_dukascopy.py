r"""
Stage-1 feasibility probe: is there real, usable, time-varying bid-ask spread data
for the xauusd_system instruments (XAUUSD / USDJPY / GBPJPY)?

The repo d:\xauusd_system already downloads Dukascopy BID M1 candles
(download_dukascopy.py, URL .../BID_candles_min_1.bi5). Dukascopy publishes the
matching ASK_candles_min_1.bi5 at the identical path, and per-hour tick files
({hh}h_ticks.bi5) that carry ask AND bid on every tick.

This probe VERIFIES (does not assume):
  1. ASK M1 candles exist for all three instruments over the 2020-2026 window
     already downloaded as BID.
  2. ask_close - bid_close is a sane, strictly-positive spread series.
  3. That M1-candle-derived spread agrees with true tick-level spread
     (the candle closes are the last tick of the minute on both sides, so they
     should be the same tick -> exact agreement, not an approximation).
  4. Spread varies materially by hour-of-day / session.

Writes probe_results.json next to this file.
"""
import json
import lzma
import struct
import sys
import time
from datetime import date
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError

BASE = "https://datafeed.dukascopy.com/datafeed"
UA = {"User-Agent": "Mozilla/5.0 (compatible; price-taker-cost-probe/1.0)"}
CANDLE_FMT = ">IIIIIf"   # sec_from_midnight, o, h, l, c, volume
CANDLE_SZ = 24
TICK_FMT = ">IIIff"      # ms_from_hour, ask, bid, askvol, bidvol
TICK_SZ = 20

# Divisors copied verbatim from d:\xauusd_system\download_dukascopy.py
DIV = {"XAUUSD": 1000.0, "USDJPY": 1000.0, "GBPJPY": 1000.0}
PIP = {"XAUUSD": 0.01, "USDJPY": 0.01, "GBPJPY": 0.01}   # "pip" as used by that repo's cost table


def fetch(url, retries=4):
    last = None
    for a in range(retries):
        try:
            with urlopen(Request(url, headers=UA), timeout=45) as r:
                return r.read()
        except HTTPError as e:
            if e.code == 404:
                return None
            last = e
        except Exception as e:
            last = e
        time.sleep(1.5 * (a + 1))
    raise RuntimeError(f"{url}: {last}")


def candles(sym, d, side):
    url = f"{BASE}/{sym}/{d.year}/{d.month-1:02d}/{d.day:02d}/{side}_candles_min_1.bi5"
    raw = fetch(url)
    if not raw:
        return {}
    b = lzma.decompress(raw)
    out = {}
    for i in range(len(b) // CANDLE_SZ):
        s, o, h, l, c, v = struct.unpack_from(CANDLE_FMT, b, i * CANDLE_SZ)
        if c == 0:
            continue
        out[s] = (o, h, l, c, v)
    return out


def ticks(sym, d, hour):
    url = f"{BASE}/{sym}/{d.year}/{d.month-1:02d}/{d.day:02d}/{hour:02d}h_ticks.bi5"
    raw = fetch(url)
    if not raw:
        return []
    b = lzma.decompress(raw)
    if len(b) % TICK_SZ:
        return []
    out = []
    for i in range(len(b) // TICK_SZ):
        ms, ask, bid, av, bv = struct.unpack_from(TICK_FMT, b, i * TICK_SZ)
        out.append((ms, ask, bid, av, bv))
    return out


SAMPLE_DAYS = [
    date(2020, 3, 17),   # COVID crisis week
    date(2020, 10, 14),
    date(2021, 6, 16),   # FOMC
    date(2022, 3, 16),   # FOMC, first hike
    date(2022, 10, 12),
    date(2023, 5, 17),
    date(2024, 8, 5),    # yen carry unwind
    date(2025, 5, 14),
    date(2026, 1, 14),
    date(2026, 6, 10),
]


def main():
    res = {"days": {}, "by_hour": {}, "tick_check": {}, "meta": {}}
    for sym in ("XAUUSD", "USDJPY", "GBPJPY"):
        div = DIV[sym]
        hour_acc = {h: [] for h in range(24)}
        day_rows = []
        for d in SAMPLE_DAYS:
            try:
                bid = candles(sym, d, "BID")
                ask = candles(sym, d, "ASK")
            except RuntimeError as e:
                print(f"  {sym} {d} NETWORK FAIL {e}", file=sys.stderr)
                continue
            common = sorted(set(bid) & set(ask))
            if not common:
                day_rows.append({"date": d.isoformat(), "n_bid": len(bid),
                                 "n_ask": len(ask), "n_common": 0})
                continue
            sp = []
            for s in common:
                x = (ask[s][3] - bid[s][3]) / div
                sp.append(x)
                hour_acc[s // 3600].append(x)
            sp.sort()
            n = len(sp)
            day_rows.append({
                "date": d.isoformat(), "n_bid": len(bid), "n_ask": len(ask),
                "n_common": n,
                "mean": sum(sp) / n,
                "median": sp[n // 2],
                "p05": sp[int(0.05 * n)], "p95": sp[int(0.95 * n)],
                "min": sp[0], "max": sp[-1],
                "n_nonpositive": sum(1 for x in sp if x <= 0),
            })
            print(f"  {sym} {d} n={n} median={sp[n//2]:.5f} p95={sp[int(0.95*n)]:.5f}")
        res["days"][sym] = day_rows
        hb = {}
        for h, v in hour_acc.items():
            if not v:
                continue
            v2 = sorted(v)
            hb[h] = {"n": len(v2), "mean": sum(v2) / len(v2), "median": v2[len(v2) // 2],
                     "p95": v2[int(0.95 * len(v2))]}
        res["by_hour"][sym] = hb

    # --- tick-vs-candle cross-check on one liquid day/hour per symbol ---
    d = date(2025, 5, 14)
    for sym in ("XAUUSD", "USDJPY", "GBPJPY"):
        div = DIV[sym]
        try:
            bid = candles(sym, d, "BID")
            ask = candles(sym, d, "ASK")
        except RuntimeError:
            continue
        chk = {}
        for hour in (2, 13):     # thin Asia hour, liquid London/NY overlap
            try:
                tk = ticks(sym, d, hour)
            except RuntimeError:
                continue
            if not tk:
                chk[hour] = {"n_ticks": 0}
                continue
            # tick-level spread stats
            tsp = sorted((a - b) / div for _, a, b, _, _ in tk)
            # last tick of each minute -> compare to candle close spread
            last_of_min = {}
            for ms, a, b, _, _ in tk:
                last_of_min[hour * 3600 + (ms // 60000) * 60] = (a - b) / div
            diffs = []
            for s, v in last_of_min.items():
                if s in bid and s in ask:
                    diffs.append(abs(v - (ask[s][3] - bid[s][3]) / div))
            chk[hour] = {
                "n_ticks": len(tk),
                "tick_median_spread": tsp[len(tsp) // 2],
                "tick_mean_spread": sum(tsp) / len(tsp),
                "n_minutes_compared": len(diffs),
                "max_abs_diff_candle_vs_lasttick": max(diffs) if diffs else None,
                "mean_abs_diff_candle_vs_lasttick": (sum(diffs) / len(diffs)) if diffs else None,
                "ticks_per_minute": len(tk) / 60.0,
            }
            print(f"  TICKCHECK {sym} {d} {hour:02d}h ticks={len(tk)} "
                  f"tick_med={tsp[len(tsp)//2]:.5f} maxdiff={chk[hour]['max_abs_diff_candle_vs_lasttick']}")
        res["tick_check"][sym] = chk

    out = Path(__file__).with_name("probe_results.json")
    out.write_text(json.dumps(res, indent=1))
    print("wrote", out)


if __name__ == "__main__":
    main()
