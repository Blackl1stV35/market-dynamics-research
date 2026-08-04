r"""
Decision-relevant stage-1 arithmetic.

d:\xauusd_system\research\stage4_cost_adjusted.py applies a FLAT per-trade cost and
reports each symbol's exact breakeven round-trip cost (= raw mean per-trade edge):

    XAUUSD 0.180049   USDJPY 0.005664   GBPJPY 0.006470      (price units)
    assumed "typical": 0.35 / 0.015 / 0.025

Because bars_*.csv are BID candles and pnl = dir*(exit_bid - entry_bid), the true
cost is exactly ONE spread, charged on the ask-crossing leg (entry for a buy,
exit for a sell) -- not two. So the measured spread series is directly comparable
to those breakeven numbers.

This probe asks: over the real measured spread, what FRACTION OF THE CLOCK is each
symbol even theoretically tradeable (spread < breakeven), and how does that vary by
New York local hour (the FX rollover is 17:00 NY, so the model must be keyed on NY
time, not UTC)?

Saves the per-minute spread series to spread_sample.npz for reuse in stage 2.
"""
import json
import lzma
import struct
import time
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError

import numpy as np

BASE = "https://datafeed.dukascopy.com/datafeed"
UA = {"User-Agent": "Mozilla/5.0 (compatible; price-taker-cost-probe/1.0)"}
DIV = {"XAUUSD": 1000.0, "USDJPY": 1000.0, "GBPJPY": 1000.0}
BREAKEVEN = {"XAUUSD": 0.180049, "USDJPY": 0.005664, "GBPJPY": 0.006470}
ASSUMED = {"XAUUSD": {"optimistic": 0.15, "typical": 0.35, "pessimistic": 0.612},
           "USDJPY": {"optimistic": 0.005, "typical": 0.015, "pessimistic": 0.030},
           "GBPJPY": {"optimistic": 0.010, "typical": 0.025, "pessimistic": 0.050}}

# 24 days spread over the 2020-2026 backtest window, 2 per calendar half-year,
# deliberately mixing DST and non-DST, quiet and event days.
DAYS = [date(2020, 2, 12), date(2020, 3, 17), date(2020, 6, 10), date(2020, 10, 14),
        date(2021, 1, 20), date(2021, 6, 16), date(2021, 9, 22), date(2021, 12, 15),
        date(2022, 3, 16), date(2022, 7, 13), date(2022, 10, 12), date(2022, 12, 14),
        date(2023, 2, 15), date(2023, 5, 17), date(2023, 9, 20), date(2023, 11, 15),
        date(2024, 3, 20), date(2024, 8, 5), date(2024, 9, 18), date(2024, 12, 18),
        date(2025, 1, 15), date(2025, 5, 14), date(2025, 7, 16), date(2025, 10, 15),
        date(2026, 1, 14), date(2026, 3, 18), date(2026, 5, 13), date(2026, 6, 10)]


def fetch(url, retries=5):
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
        time.sleep(2.0 * (a + 1))
    print("  FETCH FAIL", url, last)
    return None


def candles(sym, d, side):
    raw = fetch(f"{BASE}/{sym}/{d.year}/{d.month-1:02d}/{d.day:02d}/{side}_candles_min_1.bi5")
    if not raw:
        return {}
    b = lzma.decompress(raw)
    out = {}
    for i in range(len(b) // 24):
        s, o, h, l, c, v = struct.unpack_from(">IIIIIf", b, i * 24)
        if c:
            out[s] = c
    return out


# --- US eastern time without pytz: 2nd Sun Mar 02:00 -> 1st Sun Nov 02:00 is EDT ---
def _nth_sunday(y, m, n):
    d = date(y, m, 1)
    d += timedelta(days=(6 - d.weekday()) % 7)      # first Sunday
    return d + timedelta(days=7 * (n - 1))


def ny_offset_hours(dt_utc):
    y = dt_utc.year
    start = datetime(_nth_sunday(y, 3, 2).year, 3, _nth_sunday(y, 3, 2).day, 7, tzinfo=timezone.utc)
    end = datetime(_nth_sunday(y, 11, 1).year, 11, _nth_sunday(y, 11, 1).day, 6, tzinfo=timezone.utc)
    return -4 if start <= dt_utc < end else -5


def main():
    store = {}
    summary = {}
    for sym in ("XAUUSD", "USDJPY", "GBPJPY"):
        div = DIV[sym]
        recs = []          # (utc_epoch_min, spread)
        for d in DAYS:
            bid = candles(sym, d, "BID")
            ask = candles(sym, d, "ASK")
            common = set(bid) & set(ask)
            if not common:
                print(f"  {sym} {d}: no data")
                continue
            base = datetime(d.year, d.month, d.day, tzinfo=timezone.utc)
            for s in common:
                recs.append((int(base.timestamp()) // 60 + s // 60, (ask[s] - bid[s]) / div))
            time.sleep(0.2)
        recs.sort()
        t = np.array([r[0] for r in recs], dtype=np.int64)
        sp = np.array([r[1] for r in recs], dtype=np.float64)
        store[sym + "_min"] = t
        store[sym + "_spread"] = sp

        be = BREAKEVEN[sym]
        ny_h = np.array([(datetime.fromtimestamp(int(x) * 60, tz=timezone.utc).hour
                          + ny_offset_hours(datetime.fromtimestamp(int(x) * 60, tz=timezone.utc))) % 24
                         for x in t])
        rows = {}
        for h in range(24):
            m = ny_h == h
            if not m.any():
                continue
            v = sp[m]
            rows[h] = {"n": int(m.sum()), "median": float(np.median(v)),
                       "mean": float(v.mean()), "p95": float(np.percentile(v, 95)),
                       "frac_below_breakeven": float((v < be).mean())}
        summary[sym] = {
            "n_days": len(DAYS), "n_minutes": int(len(sp)),
            "breakeven_cost": be,
            "assumed": ASSUMED[sym],
            "spread_median": float(np.median(sp)), "spread_mean": float(sp.mean()),
            "spread_p05": float(np.percentile(sp, 5)), "spread_p95": float(np.percentile(sp, 95)),
            "frac_minutes_below_breakeven": float((sp < be).mean()),
            "frac_minutes_below_assumed_typical": float((sp < ASSUMED[sym]["typical"]).mean()),
            "median_over_breakeven": float(np.median(sp) / be),
            "assumed_typical_over_breakeven": ASSUMED[sym]["typical"] / be,
            "by_ny_hour": rows,
        }
        s = summary[sym]
        print(f"\n{sym}: n={s['n_minutes']} median={s['spread_median']:.5f} "
              f"breakeven={be:.5f} -> median/breakeven={s['median_over_breakeven']:.2f}x "
              f"(assumed typical was {s['assumed_typical_over_breakeven']:.2f}x)  "
              f"minutes below breakeven={s['frac_minutes_below_breakeven']*100:.1f}%")
        best = sorted(rows.items(), key=lambda kv: -kv[1]["frac_below_breakeven"])[:3]
        worst = sorted(rows.items(), key=lambda kv: kv[1]["median"])[-3:]
        print("   best NY hours (frac below breakeven):",
              [(h, round(v["frac_below_breakeven"], 3)) for h, v in best])
        print("   widest NY hours (median spread):",
              [(h, round(v["median"], 5)) for h, v in worst])

    p = Path(__file__).with_name("spread_sample.npz")
    np.savez_compressed(p, **store)
    Path(__file__).with_name("breakeven_clock.json").write_text(json.dumps(summary, indent=1))
    print("\nwrote", p, "and breakeven_clock.json")


if __name__ == "__main__":
    main()
