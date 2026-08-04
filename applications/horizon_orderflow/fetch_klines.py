"""Fetch 1-minute Binance spot klines WITH the real signed taker-flow field.

Endpoint (public, keyless, re-verified 2026-08-04):
    GET https://api.binance.com/api/v3/klines
    params: symbol, interval=1m, startTime (ms), limit (max 1000; asking for
    1500 silently returns 1000).  Request weight 2, limit 6000/min.

Kline row layout (verified against a live response, not assumed):
    0 openTime(ms) 1 open 2 high 3 low 4 close 5 volume(base)
    6 closeTime(ms) 7 quoteVolume 8 numTrades
    9 takerBuyBaseVolume 10 takerBuyQuoteVolume 11 ignore

Field 9 is the genuine market-taking BUY volume (aggressor side known from the
matching engine), so signed order flow is
    q_t = takerBuy_t - takerSell_t = 2*field9 - field5,
which is trade-direction data, not a Lee-Ready / tick-rule proxy.

Output: data/crypto_m1/{symbol}_1m.npz  (gitignored; ~2M rows/symbol)
    open_ms int64, close float64, volume float64, taker_buy float64,
    n_trades int64, quote_volume float64
"""
from __future__ import annotations

import datetime as dt
import pathlib
import sys
import time

import numpy as np
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "crypto_m1"
OUT.mkdir(parents=True, exist_ok=True)

URL = "https://api.binance.com/api/v3/klines"
S = requests.Session()
S.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})


def fetch(symbol: str, start_ms: int, end_ms: int) -> list[list]:
    out: list[list] = []
    cur = start_ms
    nreq = 0
    t0 = time.time()
    while cur < end_ms:
        for attempt in range(6):
            try:
                r = S.get(URL, params={"symbol": symbol, "interval": "1m",
                                       "startTime": cur, "endTime": end_ms,
                                       "limit": 1000}, timeout=45)
                if r.status_code in (418, 429):
                    time.sleep(5 * (attempt + 1))
                    continue
                r.raise_for_status()
                batch = r.json()
                break
            except Exception as e:  # transient network / 5xx
                if attempt == 5:
                    raise
                print(f"  retry {attempt} after {type(e).__name__}", flush=True)
                time.sleep(2 * (attempt + 1))
        if not batch:
            break
        out.extend(batch)
        cur = batch[-1][0] + 60_000  # next minute after last openTime
        nreq += 1
        if nreq % 100 == 0:
            print(f"  {symbol}: {nreq} req, {len(out)} bars, "
                  f"at {dt.datetime.fromtimestamp(cur/1000, dt.timezone.utc):%Y-%m-%d}, "
                  f"{time.time()-t0:.0f}s", flush=True)
        time.sleep(0.05)
    return out


def main() -> None:
    years = float(sys.argv[1]) if len(sys.argv) > 1 else 4.0
    symbols = sys.argv[2].split(",") if len(sys.argv) > 2 else ["BTCUSDT", "ETHUSDT"]
    now = dt.datetime.now(dt.timezone.utc).replace(second=0, microsecond=0)
    end = int(now.timestamp() * 1000)
    start = int((now - dt.timedelta(days=365.25 * years)).timestamp() * 1000)
    for sym in symbols:
        print(f"fetching {sym} 1m from "
              f"{dt.datetime.fromtimestamp(start/1000, dt.timezone.utc)}", flush=True)
        rows = fetch(sym, start, end)
        # dedupe on openTime, sort
        ded = {int(r[0]): r for r in rows}
        keys = sorted(ded)
        arr = [ded[k] for k in keys]
        np.savez_compressed(
            OUT / f"{sym}_1m.npz",
            open_ms=np.array([int(r[0]) for r in arr], dtype=np.int64),
            close=np.array([float(r[4]) for r in arr], dtype=np.float64),
            volume=np.array([float(r[5]) for r in arr], dtype=np.float64),
            taker_buy=np.array([float(r[9]) for r in arr], dtype=np.float64),
            quote_volume=np.array([float(r[7]) for r in arr], dtype=np.float64),
            n_trades=np.array([int(r[8]) for r in arr], dtype=np.int64),
        )
        print(f"wrote {sym}: {len(arr)} bars "
              f"{dt.datetime.fromtimestamp(keys[0]/1000, dt.timezone.utc)} .. "
              f"{dt.datetime.fromtimestamp(keys[-1]/1000, dt.timezone.utc)}", flush=True)


if __name__ == "__main__":
    main()
