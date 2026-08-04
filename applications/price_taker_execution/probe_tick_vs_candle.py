r"""
Does the cheap route (M1 ASK - M1 BID candle closes) reproduce the expensive route
(true tick-level spread)? Full 24h of one liquid day, XAUUSD + USDJPY + GBPJPY.

If the M1-candle spread is an unbiased, low-error estimate of the minute's true
time-weighted spread, stage 2 can use ~6.6k HTTP requests (M1 ASK candles for
2020-2026 x 3 symbols) instead of ~112k (hourly tick files), and the spread series
joins row-for-row onto the bars_*.csv files this program already has.
"""
import json
import lzma
import struct
import time
from collections import defaultdict
from datetime import date
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError

BASE = "https://datafeed.dukascopy.com/datafeed"
UA = {"User-Agent": "Mozilla/5.0 (compatible; price-taker-cost-probe/1.0)"}
DIV = {"XAUUSD": 1000.0, "USDJPY": 1000.0, "GBPJPY": 1000.0}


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


def ticks(sym, d, hour):
    raw = fetch(f"{BASE}/{sym}/{d.year}/{d.month-1:02d}/{d.day:02d}/{hour:02d}h_ticks.bi5")
    if not raw:
        return []
    b = lzma.decompress(raw)
    return [struct.unpack_from(">IIIff", b, i * 20) for i in range(len(b) // 20)]


def main(day=date(2025, 5, 14)):
    res = {}
    for sym in ("XAUUSD", "USDJPY", "GBPJPY"):
        div = DIV[sym]
        bid = candles(sym, day, "BID")
        ask = candles(sym, day, "ASK")
        cand = {s: (ask[s] - bid[s]) / div for s in set(bid) & set(ask)}

        # per-minute time-weighted mean tick spread
        tw = {}
        simple = {}
        nticks = {}
        for h in range(24):
            tk = ticks(sym, day, h)
            if not tk:
                continue
            by_min = defaultdict(list)
            for ms, a, b_, av, bv in tk:
                by_min[h * 3600 + (ms // 60000) * 60].append((ms, (a - b_) / div))
            for s, rows in by_min.items():
                rows.sort()
                # time-weight each quote by how long it stood, inside the minute
                minute_start_ms = ((rows[0][0] // 60000) * 60000)
                end = minute_start_ms + 60000
                tot = 0.0
                wsum = 0.0
                for i, (ms, sp) in enumerate(rows):
                    nxt = rows[i + 1][0] if i + 1 < len(rows) else end
                    w = max(nxt - ms, 0)
                    tot += w
                    wsum += w * sp
                tw[s] = wsum / tot if tot > 0 else sum(x[1] for x in rows) / len(rows)
                simple[s] = sum(x[1] for x in rows) / len(rows)
                nticks[s] = len(rows)
            time.sleep(0.15)

        common = sorted(set(cand) & set(tw))
        if not common:
            res[sym] = {"n": 0}
            continue
        errs = [cand[s] - tw[s] for s in common]
        errs_s = sorted(errs)
        n = len(errs_s)
        abse = sorted(abs(e) for e in errs)
        mean_tw = sum(tw[s] for s in common) / n
        mean_cand = sum(cand[s] for s in common) / n
        # daily aggregate comparison (what a session/hour model would actually use)
        by_hour_c, by_hour_t = defaultdict(list), defaultdict(list)
        for s in common:
            by_hour_c[s // 3600].append(cand[s])
            by_hour_t[s // 3600].append(tw[s])
        hour_rows = {}
        for h in sorted(by_hour_c):
            c = by_hour_c[h]
            t = by_hour_t[h]
            hour_rows[h] = {"n": len(c), "cand_mean": sum(c) / len(c), "tick_tw_mean": sum(t) / len(t),
                            "rel_err": (sum(c) / len(c) - sum(t) / len(t)) / (sum(t) / len(t))}
        res[sym] = {
            "n_minutes": n,
            "mean_candle_spread": mean_cand,
            "mean_tick_tw_spread": mean_tw,
            "bias_abs": mean_cand - mean_tw,
            "bias_rel": (mean_cand - mean_tw) / mean_tw,
            "mae": sum(abse) / n,
            "mae_rel": (sum(abse) / n) / mean_tw,
            "p50_abs_err": abse[n // 2],
            "p95_abs_err": abse[int(0.95 * n)],
            "corr": None,
            "by_hour": hour_rows,
            "mean_ticks_per_min": sum(nticks[s] for s in common) / n,
        }
        # Pearson corr
        mc, mt = mean_cand, mean_tw
        num = sum((cand[s] - mc) * (tw[s] - mt) for s in common)
        dc = sum((cand[s] - mc) ** 2 for s in common) ** 0.5
        dt = sum((tw[s] - mt) ** 2 for s in common) ** 0.5
        res[sym]["corr"] = num / (dc * dt) if dc and dt else None
        r = res[sym]
        print(f"{sym}: n={n} cand_mean={mc:.5f} tick_tw_mean={mt:.5f} "
              f"bias={r['bias_rel']*100:+.2f}% MAE={r['mae']:.5f} ({r['mae_rel']*100:.1f}% of level) "
              f"corr={r['corr']:.4f} ticks/min={r['mean_ticks_per_min']:.0f}")

    out = Path(__file__).with_name("tick_vs_candle.json")
    out.write_text(json.dumps({"day": day.isoformat(), "result": res}, indent=1))
    print("wrote", out)


if __name__ == "__main__":
    main()
