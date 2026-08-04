r"""
Stratified M1 BID+ASK day sample (intraday SHAPE of the spread).

The monthly hourly files (`download_hourly_months.py`) give the full-window spread
LEVEL cheaply, but they sample only the last minute of each hour, which misplaces the
17:00-NY rollover spike (the widening straddles the hour boundary). The intraday
shape therefore has to come from real M1 days.

The M1 endpoint is severely rate-limited (15-35 s per success, 503 above ~4 in
flight), so this pulls a deterministic stratified sample: `--per-quarter` days per
calendar quarter, spread across weekdays, 2020Q1..2026Q2. Seeded, so re-running hits
exactly the same files.

Record layout: `>IIIIIf` = (seconds_from_midnight, OPEN, CLOSE, LOW, HIGH, volume).

Output: data/price_taker/m1_sample/{SYM}_m1_sample.npz with per-minute
  key int64, bid_o/c/l/h int32, ask_o/c/l/h int32  (inner join on key)
"""
import argparse
import json
import lzma
import struct
import threading
import time
from datetime import date, timedelta
from pathlib import Path
from queue import Queue
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import numpy as np

BASE = "https://datafeed.dukascopy.com/datafeed"
UA = {"User-Agent": "Mozilla/5.0 (compatible; price-taker-cost/2.0)"}
OUTDIR = Path(__file__).resolve().parents[2] / "data" / "price_taker" / "m1_sample"
RAWDIR = OUTDIR / "raw"


def sample_days(per_quarter, seed=20260805):
    rng = np.random.default_rng(seed)
    days = []
    for y in range(2020, 2027):
        for q in range(4):
            m0 = 3 * q + 1
            if (y, m0) > (2026, 4):
                continue
            start = date(y, m0, 1)
            end = date(y + (m0 + 3 > 12), (m0 + 3 - 1) % 12 + 1, 1) - timedelta(days=1)
            cand = []
            d = start
            while d <= end:
                if d.weekday() < 5:
                    cand.append(d)
                d += timedelta(days=1)
            pick = rng.choice(len(cand), size=min(per_quarter, len(cand)), replace=False)
            days.extend(sorted(cand[i] for i in pick))
    return days


def fetch(url, retries=8):
    for a in range(retries):
        try:
            with urlopen(Request(url, headers=UA), timeout=120) as r:
                return r.read()
        except HTTPError as e:
            if e.code == 404:
                return None
            if a == retries - 1:
                return "FAIL"
            time.sleep(2.0 * (1.7 ** a))
        except (URLError, OSError):
            if a == retries - 1:
                return "FAIL"
            time.sleep(2.0 * (1.7 ** a))
    return "FAIL"


def day_file(sym, side, d):
    RAWDIR.mkdir(parents=True, exist_ok=True)
    p = RAWDIR / f"{sym}_{side}_{d.isoformat()}.npy"
    if p.exists():
        return p
    url = f"{BASE}/{sym}/{d.year}/{d.month - 1:02d}/{d.day:02d}/{side}_candles_min_1.bi5"
    blob = fetch(url)
    if blob == "FAIL":
        return None
    if blob is None or not blob:
        np.save(p, np.zeros((0, 5), dtype=np.int64))
        return p
    try:
        raw = lzma.decompress(blob)
    except Exception:
        return None
    base = d.toordinal() * 1440
    rows = []
    for i in range(len(raw) // 24):
        secs, o, c, l, h = struct.unpack_from(">IIIII", raw, i * 24)
        if c == 0:
            continue
        rows.append((base + secs // 60, o, c, l, h))
    np.save(p, np.array(rows, dtype=np.int64).reshape(-1, 5))
    return p


def worker(q, results, lock):
    while True:
        item = q.get()
        if item is None:
            q.task_done()
            return
        sym, side, d = item
        try:
            p = day_file(sym, side, d)
            ok = p is not None
        except Exception:                                   # noqa: BLE001
            ok = False
        with lock:
            results.append((sym, side, d.isoformat(), ok))
            n = len(results)
            if n % 10 == 0:
                print(f"  ...{n} files done", flush=True)
        q.task_done()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbols", default="USDJPY,XAUUSD,GBPJPY")
    ap.add_argument("--per-quarter", type=int, default=2)
    ap.add_argument("--threads", type=int, default=3)
    a = ap.parse_args()
    days = sample_days(a.per_quarter)
    print(f"{len(days)} sample days: {days[0]} .. {days[-1]}", flush=True)
    q = Queue()
    for sym in a.symbols.split(","):
        for d in days:
            for side in ("BID", "ASK"):
                q.put((sym, side, d))
    results, lock = [], threading.Lock()
    ths = [threading.Thread(target=worker, args=(q, results, lock), daemon=True)
           for _ in range(a.threads)]
    for t in ths:
        t.start()
    q.join()
    for _ in ths:
        q.put(None)
    ok = sum(1 for r in results if r[3])
    print(f"done: {ok}/{len(results)} files", flush=True)
    (OUTDIR / "sample_manifest.json").write_text(json.dumps(
        {"days": [d.isoformat() for d in days], "results": results}, indent=1))


if __name__ == "__main__":
    main()
