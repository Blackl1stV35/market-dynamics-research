"""Fetch BTCUSDT-PERP 2019-09-08 (onboard) .. 2019-12-31 from the REST endpoint.

design.md §4.4 assumes the primary instrument has ~82.8 months of history back to
the 2019-09 launch.  Binance's public *archive* (data.binance.vision) has no
USDT-M futures 1m file before 2020-01, so this script pulls the missing launch
window from fapi/v1/klines instead -- not to use it, but so the G2 data-QC gate
can decide whether to include it on evidence rather than on the archive's
availability.

Output: data/problem8/BTCUSDT_perp_1m_2019.npz (gitignored)
"""
from __future__ import annotations

import pathlib
import time

import numpy as np
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "problem8"
OUT.mkdir(parents=True, exist_ok=True)

FAPI = "https://fapi.binance.com/fapi/v1/klines"
START_MS = 1567965300000            # onboardDate, 2019-09-08 17:55 UTC
END_MS = 1577836800000              # 2020-01-01 00:00 UTC
COLS = [0, 1, 2, 3, 4, 5, 7, 8, 9]
NAMES = ["open_ms", "open", "high", "low", "close", "volume",
         "quote_volume", "count", "taker_buy"]

S = requests.Session()
S.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})


def main() -> None:
    dst = OUT / "BTCUSDT_perp_1m_2019.npz"
    if dst.exists():
        print("cached"); return
    rows, cur = [], START_MS
    while cur < END_MS:
        for attempt in range(5):
            r = S.get(FAPI, params={"symbol": "BTCUSDT", "interval": "1m",
                                    "startTime": cur, "endTime": END_MS,
                                    "limit": 1500}, timeout=45)
            if r.status_code == 200:
                break
            time.sleep(2.0 * (attempt + 1))
        else:
            raise RuntimeError("REST failed")
        batch = r.json()
        if not batch:
            break
        rows.extend([[float(k[c]) for c in COLS] for k in batch])
        nxt = int(batch[-1][0]) + 60_000
        if nxt <= cur:
            break
        cur = nxt
    a = np.asarray(rows, dtype=np.float64)
    a = a[np.argsort(a[:, 0], kind="stable")]
    _, keep = np.unique(a[:, 0], return_index=True)
    a = a[np.sort(keep)]
    np.savez_compressed(dst, open_ms=a[:, 0].astype(np.int64),
                        **{n: a[:, i] for i, n in enumerate(NAMES) if n != "open_ms"})
    print(f"{a.shape[0]:,} rows, span {a[0,0]:.0f}..{a[-1,0]:.0f} -> {dst}")


if __name__ == "__main__":
    main()
