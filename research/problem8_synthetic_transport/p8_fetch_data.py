"""Problem 8 / gate stage -- primary-instrument data acquisition.

Extends `research/orderflow_lowcap/fetch_vision.py` (commit bdbcef7, branch
applications/orderflow-lowcap-scoping) rather than rewriting it: same public
Binance-Vision monthly archive, same two archive quirks handled the same way
(header rows from ~2025 on; microsecond-stamped months), same npz output
format.  Two deliberate extensions, both required by design.md:

  * history back to the perpetual's launch (design §4.4: BTCUSDT-PERP onboards
    2019-09, ~82.8 months, and the frozen fold geometry needs 78 of them);
  * `high`/`low`/`open` retained, because design §3.1's fine branch has a
    "log range proxy" channel that the close-only extraction cannot supply,
    and because the Corwin-Schultz spread estimator used to re-measure the
    §6.3 cost table needs them.

Futures kline CSV layout (12 columns, same as the REST response):
    0 open_time 1 open 2 high 3 low 4 close 5 volume(base)
    6 close_time 7 quote_volume 8 count
    9 taker_buy_volume(base) 10 taker_buy_quote_volume 11 ignore

Usage:  python p8_fetch_data.py BTCUSDT [ETHUSDT ...]
Output: data/problem8/{SYM}_perp_1m.npz   (gitignored)
"""
from __future__ import annotations

import concurrent.futures as cf
import io
import pathlib
import sys
import zipfile

import numpy as np
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "problem8"
DATA.mkdir(parents=True, exist_ok=True)
VISION = "https://data.binance.vision/data/futures/um/monthly/klines"

# design §4.4: from the perpetual's launch to the last complete month.
FIRST = (2019, 9)
LAST = (2026, 7)

COLS = [0, 1, 2, 3, 4, 5, 7, 8, 9]  # open_ms, o, h, l, c, vol, qvol, count, taker_buy
NAMES = ["open_ms", "open", "high", "low", "close", "volume",
         "quote_volume", "count", "taker_buy"]


def _months(first, last):
    y, m = first
    out = []
    while (y, m) <= last:
        out.append((y, m))
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def month(sym: str, y: int, m: int, tries: int = 4) -> np.ndarray | None:
    url = f"{VISION}/{sym}/1m/{sym}-1m-{y}-{m:02d}.zip"
    for k in range(tries):
        try:
            r = requests.get(url, timeout=300)
        except Exception:
            continue
        if r.status_code == 404:
            return None
        if r.status_code != 200:
            continue
        try:
            with zipfile.ZipFile(io.BytesIO(r.content)) as z:
                raw = z.read(z.namelist()[0]).decode()
        except Exception:
            continue
        lines = raw.splitlines()
        if lines and not lines[0][:1].isdigit():
            lines = lines[1:]
        out = np.empty((len(lines), len(COLS)), dtype=np.float64)
        for i, ln in enumerate(lines):
            p = ln.split(",")
            out[i] = [float(p[c]) for c in COLS]
        if out.size and out[0, 0] > 1e14:      # microsecond-stamped month
            out[:, 0] /= 1000.0
        return out
    raise RuntimeError(f"{url}: failed after {tries} tries")


def fetch(sym: str, workers: int = 6) -> None:
    dst = DATA / f"{sym}_perp_1m.npz"
    if dst.exists():
        print(f"{sym}: cached -> {dst}", flush=True)
        return
    months = _months(FIRST, LAST)
    parts: dict[tuple[int, int], np.ndarray] = {}
    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(month, sym, y, m): (y, m) for y, m in months}
        for fu in cf.as_completed(futs):
            ym = futs[fu]
            a = fu.result()
            if a is None:
                print(f"{sym} {ym[0]}-{ym[1]:02d}: absent (pre-launch or missing)",
                      flush=True)
            else:
                parts[ym] = a
                print(f"{sym} {ym[0]}-{ym[1]:02d}: {a.shape[0]:,} rows", flush=True)
    if not parts:
        raise SystemExit(f"{sym}: nothing fetched")
    a = np.concatenate([parts[ym] for ym in sorted(parts)])
    a = a[np.argsort(a[:, 0], kind="stable")]
    _, keep = np.unique(a[:, 0], return_index=True)
    a = a[np.sort(keep)]
    np.savez_compressed(
        dst, open_ms=a[:, 0].astype(np.int64),
        **{n: a[:, i] for i, n in enumerate(NAMES) if n != "open_ms"})
    step = np.diff(a[:, 0]) // 60_000
    print(f"{sym}: {a.shape[0]:,} rows, non-unit steps={int((step != 1).sum())}, "
          f"span {a[0,0]:.0f}..{a[-1,0]:.0f} -> {dst}", flush=True)


if __name__ == "__main__":
    for s in sys.argv[1:] or ["BTCUSDT"]:
        fetch(s)
