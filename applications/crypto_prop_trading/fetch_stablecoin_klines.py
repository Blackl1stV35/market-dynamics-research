#!/usr/bin/env python
"""Fetch full-history 1h spot klines for the stablecoin-depeg candidate.

Pulls from the free, unauthenticated Binance REST endpoint
  https://api.binance.com/api/v3/klines
paginating forward on startTime until the exchange stops returning new bars.

SURVIVORSHIP NOTE: the delisted / halted symbols (status "BREAK" in exchangeInfo)
BUSDUSDT, USTUSDT and DAIUSDT are fetched here DELIBERATELY.  Testing only the
stablecoins that still trade today would omit exactly the ones that failed to revert,
which is the headline bias risk for this candidate.  Verified 2026-09-07 that the REST
klines endpoint still serves their full history.

Output: data/crypto_stablecoin/<SYM>_spot_1h.csv with the same column layout as this
repo's existing data/crypto_perpbasis/*_spot_1h.csv files.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import pathlib
import sys
import time

import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "crypto_stablecoin"
OUT.mkdir(parents=True, exist_ok=True)

S = requests.Session()
S.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})

SYMBOLS = [
    # primary universe (all TRADING as of 2026-09-07)
    "USDCUSDT", "TUSDUSDT", "FDUSDUSDT", "USDPUSDT",
    # survivorship controls (status BREAK -- delisted/halted, history still served)
    "BUSDUSDT", "USTUSDT", "DAIUSDT",
    # conditioning asset for the secondary (Hui/Wong/Lo) arm -- full history
    "BTCUSDT",
]

COLS = ["open_time_ms", "open", "high", "low", "close", "volume",
        "close_time_ms", "quote_volume", "n_trades"]


def fetch(sym: str, interval: str = "1h") -> list[list]:
    rows: list[list] = []
    start = 0
    last_open = -1
    while True:
        for attempt in range(6):
            try:
                r = S.get("https://api.binance.com/api/v3/klines",
                          params={"symbol": sym, "interval": interval,
                                  "startTime": start, "limit": 1000}, timeout=60)
                if r.status_code == 200:
                    break
                if r.status_code in (418, 429):
                    time.sleep(5 * (attempt + 1))
                    continue
                print(f"  {sym} HTTP {r.status_code}: {r.text[:120]}")
                return rows
            except Exception as exc:                                   # noqa: BLE001
                print(f"  {sym} retry {attempt}: {exc}")
                time.sleep(2 * (attempt + 1))
        else:
            return rows
        d = r.json()
        if not d:
            break
        d = [k for k in d if k[0] > last_open]
        if not d:
            break
        rows.extend(d)
        last_open = rows[-1][0]
        start = last_open + 1
        if len(d) < 1000 and start > int(time.time() * 1000) - 3_600_000:
            break
        time.sleep(0.08)
    return rows


def main() -> None:
    meta = {}
    for sym in SYMBOLS:
        path = OUT / f"{sym}_spot_1h.csv"
        if path.exists() and "--force" not in sys.argv:
            n = sum(1 for _ in path.open()) - 1
            print(f"{sym:10s} cached ({n} bars) -- skip")
            continue
        t0 = time.time()
        rows = fetch(sym)
        if not rows:
            print(f"{sym:10s} NO DATA")
            continue
        with path.open("w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(COLS)
            for k in rows:
                w.writerow([k[0], k[1], k[2], k[3], k[4], k[5], k[6], k[7], k[8]])
        first = dt.datetime.fromtimestamp(rows[0][0] / 1000, dt.timezone.utc)
        last = dt.datetime.fromtimestamp(rows[-1][0] / 1000, dt.timezone.utc)
        meta[sym] = {"n_bars": len(rows), "first": first.isoformat(),
                     "last": last.isoformat()}
        print(f"{sym:10s} {len(rows):7d} bars  {first:%Y-%m-%d} .. {last:%Y-%m-%d} "
              f"({time.time()-t0:.0f}s)")
    if meta:
        mp = OUT / "manifest.json"
        old = json.loads(mp.read_text()) if mp.exists() else {}
        old.update(meta)
        old["fetched_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
        mp.write_text(json.dumps(old, indent=1))
    print("done ->", OUT)


if __name__ == "__main__":
    main()
