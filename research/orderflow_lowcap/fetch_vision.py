"""Bulk 1-minute USDT-M perpetual klines (with the genuine signed taker field)
from Binance's public archive, which is far faster than paginating the REST
endpoint for 24 months x N symbols.

    https://data.binance.vision/data/futures/um/monthly/klines/{SYM}/1m/{SYM}-1m-YYYY-MM.zip

Futures kline CSV layout (same 12 columns as the REST response):
    0 open_time 1 open 2 high 3 low 4 close 5 volume(base)
    6 close_time 7 quote_volume 8 count
    9 taker_buy_volume(base) 10 taker_buy_quote_volume 11 ignore

Column 9 is aggressor-side BUY base volume straight from the matching engine,
so q_t = (2*col9 - col5)/col5 is real trade direction, not a tick-rule proxy --
the same field the BTC/ETH spot run used.

Two archive quirks handled explicitly rather than assumed away:
  * files from ~2025 on carry a header row;
  * some months are stamped in MICROseconds instead of milliseconds.
Both are detected from the data.

Usage:  python fetch_vision.py SYM [SYM ...]
Output: data/crypto_lowcap/{SYM}_1m.npz   (gitignored)
"""
from __future__ import annotations

import io
import pathlib
import sys
import zipfile

import numpy as np
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "crypto_lowcap"
DATA.mkdir(parents=True, exist_ok=True)
VISION = "https://data.binance.vision/data/futures/um/monthly/klines"

MONTHS = [(y, m) for y in (2024, 2025, 2026) for m in range(1, 13)]
MONTHS = [ym for ym in MONTHS if (2024, 8) <= ym <= (2026, 7)]


def month(sym: str, y: int, m: int) -> np.ndarray | None:
    url = f"{VISION}/{sym}/1m/{sym}-1m-{y}-{m:02d}.zip"
    r = requests.get(url, timeout=180)
    if r.status_code != 200:
        return None
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        raw = z.read(z.namelist()[0]).decode()
    lines = raw.splitlines()
    if lines and not (lines[0][:1].isdigit()):
        lines = lines[1:]
    cols = [0, 4, 5, 9]
    out = np.empty((len(lines), 4), dtype=np.float64)
    for i, ln in enumerate(lines):
        p = ln.split(",")
        out[i] = (float(p[0]), float(p[4]), float(p[5]), float(p[9]))
    # microsecond-stamped months -> milliseconds
    if out.size and out[0, 0] > 1e14:
        out[:, 0] /= 1000.0
    return out


def fetch(sym: str) -> None:
    dst = DATA / f"{sym}_1m.npz"
    if dst.exists():
        print(f"{sym}: cached")
        return
    parts = []
    for y, m in MONTHS:
        a = month(sym, y, m)
        if a is None:
            print(f"{sym} {y}-{m:02d}: MISSING")
            continue
        parts.append(a)
    if not parts:
        print(f"{sym}: nothing fetched")
        return
    a = np.concatenate(parts)
    a = a[np.argsort(a[:, 0])]
    _, keep = np.unique(a[:, 0], return_index=True)
    a = a[np.sort(keep)]
    np.savez_compressed(dst, open_ms=a[:, 0].astype(np.int64), close=a[:, 1],
                        volume=a[:, 2], taker_buy=a[:, 3])
    step = np.diff(a[:, 0]) // 60_000
    print(f"{sym}: {a.shape[0]:,} rows, gaps={int((step != 1).sum())}, "
          f"span {a[0,0]:.0f}..{a[-1,0]:.0f}")


if __name__ == "__main__":
    for s in sys.argv[1:]:
        fetch(s)
