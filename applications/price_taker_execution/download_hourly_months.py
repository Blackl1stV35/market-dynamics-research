r"""
Full-window spread LEVEL series: Dukascopy monthly hourly-candle files.

The per-day M1 endpoint (`{Y}/{M}/{D}/{SIDE}_candles_min_1.bi5`) is rate-limited to
the point of infeasibility for a 14,400-request pull (measured 15-35 s per successful
request, with 503s under any concurrency above ~4). The MONTHLY hourly endpoint
`{Y}/{M}/{SIDE}_candles_hour_1.bi5` returns a whole month of hourly candles in one
~2 s request, so the entire 2020-2026 window for 3 symbols x 2 sides costs ~470
requests instead of 14,400.

Record layout (verified, see `verify_ohlc_order.py`): 24-byte big-endian
`>IIIIIf` = (seconds_from_period_start, OPEN, CLOSE, LOW, HIGH, volume).
Note the field order: Dukascopy stores O,C,L,H -- NOT O,H,L,C.

Output: data/price_taker/hourly/{SYM}_{SIDE}_h1.npz with
  key   int64  = date.toordinal()*1440 + hour*60      (top of the hour)
  o,c,l,h int32 raw (divide by 1000.0)
"""
import argparse
import lzma
import struct
import time
from datetime import date, timedelta
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import numpy as np

BASE = "https://datafeed.dukascopy.com/datafeed"
UA = {"User-Agent": "Mozilla/5.0 (compatible; price-taker-cost/2.0)"}
OUTDIR = Path(__file__).resolve().parents[2] / "data" / "price_taker" / "hourly"


def fetch(url, retries=6):
    for a in range(retries):
        try:
            with urlopen(Request(url, headers=UA), timeout=90) as r:
                return r.read()
        except HTTPError as e:
            if e.code == 404:
                return None
            if a == retries - 1:
                raise
            time.sleep(1.5 * (2 ** a))
        except (URLError, OSError):
            if a == retries - 1:
                raise
            time.sleep(1.5 * (2 ** a))
    return None


def month_iter(d0, d1):
    y, m = d0.year, d0.month
    while (y, m) <= (d1.year, d1.month):
        yield y, m
        m += 1
        if m == 13:
            y, m = y + 1, 1


def run(sym, side, d0, d1, only_months=None):
    OUTDIR.mkdir(parents=True, exist_ok=True)
    out = OUTDIR / f"{sym}_{side}_h1.npz"
    keys, O, C, L, H = [], [], [], [], []
    have = set()
    if out.exists():                                    # resume
        z = np.load(out)
        keys, O, C, L, H = (list(z["key"]), list(z["o"]), list(z["c"]),
                            list(z["l"]), list(z["h"]))
        have = {(date.fromordinal(int(k) // 1440).year,
                 date.fromordinal(int(k) // 1440).month) for k in keys}
    missing = []
    for y, m in month_iter(d0, d1):
        if (y, m) in have:
            continue
        if only_months and m not in only_months:
            continue
        url = f"{BASE}/{sym}/{y}/{m - 1:02d}/{side}_candles_hour_1.bi5"
        try:
            blob = fetch(url)
        except Exception as e:                           # noqa: BLE001
            print(f"  {sym} {side} {y}-{m:02d}: FAIL {type(e).__name__}", flush=True)
            missing.append(f"{y}-{m:02d}")
            time.sleep(5.0)
            continue
        if not blob:
            print(f"  {sym} {side} {y}-{m:02d}: EMPTY", flush=True)
            continue
        raw = lzma.decompress(blob)
        base = date(y, m, 1).toordinal() * 1440
        n = len(raw) // 24
        for i in range(n):
            secs, o, c, l, h = struct.unpack_from(">IIIII", raw, i * 24)
            if c == 0:
                continue
            keys.append(base + secs // 60)
            O.append(o); C.append(c); L.append(l); H.append(h)
        print(f"  {sym} {side} {y}-{m:02d}: {n} recs", flush=True)
        np.savez_compressed(out, key=np.array(keys, dtype=np.int64),
                            o=np.array(O, dtype=np.int32), c=np.array(C, dtype=np.int32),
                            l=np.array(L, dtype=np.int32), h=np.array(H, dtype=np.int32))
        time.sleep(0.2)
    np.savez_compressed(out, key=np.array(keys, dtype=np.int64),
                        o=np.array(O, dtype=np.int32), c=np.array(C, dtype=np.int32),
                        l=np.array(L, dtype=np.int32), h=np.array(H, dtype=np.int32))
    print(f"{sym} {side} -> {out}  ({len(keys):,} hourly bars, missing={missing})", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbols", default="XAUUSD,USDJPY,GBPJPY")
    ap.add_argument("--from", dest="d0", default="2020-01-01")
    ap.add_argument("--to", dest="d1", default="2026-07-08")
    ap.add_argument("--sides", default="BID,ASK")
    ap.add_argument("--months", default="", help="e.g. 2,5,8,11 -- quarterly sampling")
    a = ap.parse_args()
    d0 = date(*map(int, a.d0.split("-")))
    d1 = date(*map(int, a.d1.split("-")))
    om = {int(x) for x in a.months.split(",")} if a.months else None
    for sym in a.symbols.split(","):
        for side in a.sides.split(","):
            run(sym, side, d0, d1, om)
