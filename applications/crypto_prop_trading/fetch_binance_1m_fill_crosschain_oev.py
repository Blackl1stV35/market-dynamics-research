#!/usr/bin/env python
"""Fill the 1-minute Binance spot gaps around data/crypto_lowcap/{BTC,ETH}USDT_1m.npz (2024-08-01..2026-07-31)
for the cross-chain OEV test's disposal mark: 2024-01-01..2024-07-31 and 2026-08-01..now.
Public /api/v3/klines, no auth, 1000 candles per request.  Output: data/crosschain_oev/binance_1m_fill_<SYM>.npz
(open_ms int64, close float64), same layout as the lowcap files."""
import datetime as dt, json, pathlib, sys, time, urllib.request
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "crosschain_oev"
OUT.mkdir(parents=True, exist_ok=True)
H = {"User-Agent": "Mozilla/5.0 research-probe/1.0"}


def get(url):
    for i in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60) as r:
                return json.loads(r.read())
        except Exception as e:  # noqa: BLE001
            time.sleep(2 * (i + 1))
    raise RuntimeError(url)


def pull(sym, t0, t1):
    ts, cl = [], []
    cur = t0
    n = 0
    while cur < t1:
        rows = get(f"https://api.binance.com/api/v3/klines?symbol={sym}&interval=1m&startTime={cur}&endTime={t1 - 1}&limit=1000")
        n += 1
        if not rows:
            break
        for r in rows:
            ts.append(int(r[0])); cl.append(float(r[4]))
        cur = int(rows[-1][0]) + 60_000
        if n % 50 == 0:
            print(sym, dt.datetime.fromtimestamp(cur / 1000, dt.timezone.utc), flush=True)
        time.sleep(0.12)
    return np.array(ts, np.int64), np.array(cl, float)


def main():
    now_ms = int(time.time() * 1000) // 60_000 * 60_000
    spans = [(int(dt.datetime(2024, 1, 1, tzinfo=dt.timezone.utc).timestamp() * 1000), int(dt.datetime(2024, 8, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)),
             (int(dt.datetime(2026, 8, 1, tzinfo=dt.timezone.utc).timestamp() * 1000), now_ms)]
    for sym in ("ETHUSDT", "BTCUSDT"):
        T, C = [], []
        for a, b in spans:
            t, c = pull(sym, a, b); T.append(t); C.append(c)
            print(sym, "span", dt.datetime.fromtimestamp(a / 1000, dt.timezone.utc).date(), "->", dt.datetime.fromtimestamp(b / 1000, dt.timezone.utc).date(), "rows", t.size, flush=True)
        T = np.concatenate(T); C = np.concatenate(C)
        np.savez(OUT / f"binance_1m_fill_{sym}.npz", open_ms=T, close=C)
        print("wrote", sym, T.size, flush=True)


if __name__ == "__main__":
    main()
