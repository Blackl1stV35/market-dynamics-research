r"""
Stage 2 data acquisition: Dukascopy M1 BID **and** ASK candles, full precision.

Stage 1 (`data_feasibility.md`) verified that `ASK_candles_min_1.bi5` exists at the
identical URL path where `d:\xauusd_system\download_dukascopy.py` already pulls
`BID_candles_min_1.bi5`, same LZMA container, same 24-byte `>IIIIIf` record, same
seconds-from-midnight key.

Why BID is downloaded too, rather than reusing the repo's `bars_*.csv`:
`download_dukascopy.py:114` rounds to `dp = 5 if price_div >= 100000.0 else 2`.
For USDJPY/GBPJPY/XAUUSD the divisor is 1000 (3 decimals of true precision) but the
CSV stores 2 decimals. The true USDJPY spread is ~0.003-0.008 -- i.e. *below* the
CSV's 0.01 quantum. Computing `ask_csv - bid_csv` would therefore be pure rounding
noise. Both sides are pulled at raw integer precision and the spread is formed from
raw integers.

Storage: a flat append-only binary of 20-byte records `<qiii` =
(minute_key int64, high int32, low int32, close int32), where
`minute_key = date.toordinal()*1440 + hour*60 + minute` (identical convention to
`research/stage4_cost_adjusted.py:_parse_datekey`) and the int32s are the raw
Dukascopy integers (divide by 1000.0 for price). Append-only => resumable.

Usage:
    python download_bid_ask_m1.py --symbol USDJPY --from 2020-01-01 --to 2026-07-08
"""
import argparse
import json
import lzma
import struct
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE = "https://datafeed.dukascopy.com/datafeed"
UA = {"User-Agent": "Mozilla/5.0 (compatible; price-taker-cost/2.0)"}
REC_FMT = ">IIIIIf"
REC_SIZE = struct.calcsize(REC_FMT)      # 24
OUT_FMT = "<qiii"
OUT_SIZE = struct.calcsize(OUT_FMT)      # 20
OUTDIR = Path(__file__).resolve().parents[2] / "data" / "price_taker"


def fetch(url, retries=7, base_delay=1.0):
    """Returns bytes, or None for a genuine 404 (weekend/holiday)."""
    for attempt in range(retries):
        try:
            with urlopen(Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except HTTPError as e:
            if e.code == 404:
                return None
            # 503 = rate limit; back off hard
            if attempt == retries - 1:
                raise
            time.sleep(base_delay * (2 ** attempt))
        except (URLError, OSError):
            if attempt == retries - 1:
                raise
            time.sleep(base_delay * (2 ** attempt))
    return None


def day_records(sym, side, d):
    url = f"{BASE}/{sym}/{d.year}/{d.month - 1:02d}/{d.day:02d}/{side}_candles_min_1.bi5"
    blob = fetch(url)
    if blob is None or len(blob) == 0:
        return []
    try:
        raw = lzma.decompress(blob)
    except Exception:
        return []
    if len(raw) % REC_SIZE:
        return []
    day_key = d.toordinal() * 1440
    out = []
    for i in range(len(raw) // REC_SIZE):
        secs, o, h, l, c, vol = struct.unpack_from(REC_FMT, raw, i * REC_SIZE)
        if c == 0:
            continue
        out.append((day_key + secs // 60, h, l, c))
    return out


def resume_point(path):
    """Last day already written (as a date), or None."""
    if not path.exists() or path.stat().st_size < OUT_SIZE:
        return None
    with open(path, "rb") as f:
        f.seek(-OUT_SIZE, 2)
        key, _, _, _ = struct.unpack(OUT_FMT, f.read(OUT_SIZE))
    return date.fromordinal(key // 1440)


def run(sym, side, d0, d1, delay):
    OUTDIR.mkdir(parents=True, exist_ok=True)
    path = OUTDIR / f"{sym}_{side}_m1.bin"
    log = OUTDIR / f"{sym}_{side}_m1.log.json"
    rp = resume_point(path)
    start = (rp + timedelta(days=1)) if rp else d0
    if start > d1:
        print(f"[{sym} {side}] already complete through {rp}")
        return
    if rp:
        # Truncate any partial trailing day is unnecessary: days are written
        # atomically (one write() per day) and resume starts at rp+1.
        print(f"[{sym} {side}] resuming at {start} (last complete day {rp})")
    empty_days, fail_days, n_rec = [], [], 0
    if log.exists():
        prev = json.loads(log.read_text())
        empty_days = prev.get("empty_days", [])
        fail_days = prev.get("fail_days", [])
        n_rec = prev.get("n_records", 0)
    d = start
    t0 = time.time()
    with open(path, "ab") as f:
        while d <= d1:
            try:
                recs = day_records(sym, side, d)
            except Exception as e:                       # noqa: BLE001
                fail_days.append(d.isoformat())
                recs = []
                print(f"\n[{sym} {side}] FAIL {d}: {type(e).__name__} {e}")
            if recs:
                f.write(b"".join(struct.pack(OUT_FMT, *r) for r in recs))
                f.flush()
                n_rec += len(recs)
            else:
                empty_days.append(d.isoformat())
            if d.day == 1 or d == d1:
                el = time.time() - t0
                print(f"[{sym} {side}] {d}  recs={n_rec:,}  {el/60:.1f}min", flush=True)
                log.write_text(json.dumps({"symbol": sym, "side": side,
                                           "from": d0.isoformat(), "to": d1.isoformat(),
                                           "through": d.isoformat(),
                                           "n_records": n_rec,
                                           "empty_days": empty_days,
                                           "fail_days": fail_days}, indent=1))
            d += timedelta(days=1)
            time.sleep(delay)
    log.write_text(json.dumps({"symbol": sym, "side": side,
                               "from": d0.isoformat(), "to": d1.isoformat(),
                               "through": d1.isoformat(), "complete": True,
                               "n_records": n_rec, "empty_days": empty_days,
                               "fail_days": fail_days}, indent=1))
    print(f"[{sym} {side}] DONE {n_rec:,} records, {len(fail_days)} failed days")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbol", required=True)
    ap.add_argument("--from", dest="d0", required=True)
    ap.add_argument("--to", dest="d1", required=True)
    ap.add_argument("--sides", default="BID,ASK")
    ap.add_argument("--delay", type=float, default=0.15)
    a = ap.parse_args()
    d0 = datetime.strptime(a.d0, "%Y-%m-%d").date()
    d1 = datetime.strptime(a.d1, "%Y-%m-%d").date()
    for side in a.sides.split(","):
        run(a.symbol, side, d0, d1, a.delay)
    sys.exit(0)
