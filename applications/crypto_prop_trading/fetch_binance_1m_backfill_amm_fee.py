#!/usr/bin/env python
"""Back-fill Binance spot 1-minute CLOSES for ETHUSDT and BTCUSDT over 2021-05 .. 2023-12.

Why: the AMM dynamic-fee test needs an external reference price at 1-minute granularity over the
FULL Uniswap v3 pool span (2021-05-05 .. 2026-09-08).  On disk already:
    data/crypto_lowcap/{ETH,BTC}USDT_1m.npz          2024-08-01 .. 2026-07-31
    data/crosschain_oev/binance_1m_fill_{ETH,BTC}USDT.npz  2024-01-01..2024-08-01 and 2026-08-01..2026-09-08
so only 2021-05-01 .. 2024-01-01 is missing.

SOURCE: data.binance.vision public S3 archive, MONTHLY spot 1m kline zips (no auth, no API key).
Column layout verified live 2026-09-10 on ETHUSDT-1m-2021-05.zip:
    0 open_time_ms, 1 open, 2 high, 3 low, 4 close, 5 volume, 6 close_time_ms, ...
Timestamps are milliseconds in this era (13 digits); a microsecond-unit guard is applied anyway
because Binance switched some archives to microseconds in 2025.

OUT: data/uniswap_v3_lp/binance_1m_backfill_<SYM>.npz  (open_ms int64, close float64)
"""
from __future__ import annotations

import datetime as dt
import io
import pathlib
import sys
import time
import zipfile

import numpy as np
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "uniswap_v3_lp"
OUT.mkdir(parents=True, exist_ok=True)
S = requests.Session()
S.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})
BASE = "https://data.binance.vision/data/spot/monthly/klines"


def months(a: str, b: str) -> list[str]:
    y0, m0 = int(a[:4]), int(a[5:7])
    y1, m1 = int(b[:4]), int(b[5:7])
    out = []
    while (y0, m0) < (y1, m1):
        out.append(f"{y0:04d}-{m0:02d}")
        m0 += 1
        if m0 == 13:
            m0 = 1
            y0 += 1
    return out


def norm_ms(x: np.ndarray) -> np.ndarray:
    """Binance archives are ms before ~2025 and us after; normalise to ms."""
    x = x.astype(np.int64)
    if x.size and x[0] > 1_000_000_000_000_000:      # 16 digits -> microseconds
        x = x // 1000
    return x


def one(sym: str, mo: str):
    url = f"{BASE}/{sym}/1m/{sym}-1m-{mo}.zip"
    for k in range(5):
        try:
            r = S.get(url, timeout=120)
        except Exception as e:                        # noqa: BLE001
            print(f"  retry {sym} {mo}: {type(e).__name__}", flush=True)
            time.sleep(2 * (k + 1))
            continue
        if r.status_code == 404:
            return None
        if r.status_code != 200:
            time.sleep(2 * (k + 1))
            continue
        z = zipfile.ZipFile(io.BytesIO(r.content))
        name = z.namelist()[0]
        a = np.genfromtxt(io.BytesIO(z.read(name)), delimiter=",", usecols=(0, 4), dtype=float, invalid_raise=False)
        if a.ndim != 2 or a.shape[0] < 10:
            return None
        return norm_ms(a[:, 0]), a[:, 1].astype(float)
    raise RuntimeError(url)


def main():
    mos = months("2021-05", "2024-01")
    for sym in ("ETHUSDT", "BTCUSDT"):
        T, C = [], []
        for mo in mos:
            r = one(sym, mo)
            if r is None:
                print(f"  MISSING {sym} {mo}", flush=True)
                continue
            T.append(r[0]); C.append(r[1])
            print(f"  {sym} {mo}: {r[0].size} bars", flush=True)
            time.sleep(0.05)
        T = np.concatenate(T); C = np.concatenate(C)
        o = np.argsort(T)
        T, C = T[o], C[o]
        u, idx = np.unique(T, return_index=True)
        T, C = T[idx], C[idx]
        np.savez(OUT / f"binance_1m_backfill_{sym}.npz", open_ms=T, close=C)
        print(f"WROTE {sym} n={T.size} "
              f"{dt.datetime.fromtimestamp(T[0] / 1000, dt.timezone.utc)} .. "
              f"{dt.datetime.fromtimestamp(T[-1] / 1000, dt.timezone.utc)}", flush=True)


if __name__ == "__main__":
    sys.exit(main())
