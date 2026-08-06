"""Fetch 5-minute perp+spot klines for DOGEUSDT.

Needed only for pre-registration section 10 robustness arm 1 (`Delta in {5 min, 1 h}`
beside the 15-minute primary).  The 1-hour and 15-minute panels were fetched before
the pre-registration was frozen; the 5-minute one was not, so it is fetched here at
execution time.  Identical window, endpoints, symbol and universe rule to
`fetch_data.py`; only the `interval` argument differs.

Rows are streamed straight to the CSV rather than accumulated (585 k bars per leg
would not fit comfortably in memory on the machine this ran on).
"""
import csv
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "research" / "problem7_statarb"))
from fetch_data import API, END_MS, FAPI, START_MS, S                  # noqa: E402
from p7_pb_lib import DATA as OUT                                      # noqa: E402

SYMS = ["DOGEUSDT"]
HDR = ["open_time_ms", "open", "high", "low", "close", "volume",
       "close_time_ms", "quote_volume", "n_trades"]


def _get(url, params, tries=12):
    for i in range(tries):
        r = S.get(url, params=params, timeout=60)
        if r.status_code == 200:
            return r.json()
        if r.status_code in (418, 429, 500, 502, 503, 504):
            time.sleep(5.0 * (i + 1))
            continue
        raise RuntimeError(f"{url} {r.status_code} {r.text[:200]}")
    raise RuntimeError(f"{url} failed after {tries} tries")


def stream(base_url, path, symbol, interval, out_path, limit=1500):
    """Resumable: continues from the last open_time already on disk."""
    n, last = 0, -1
    if out_path.exists():
        with out_path.open() as fh:
            for line in fh:
                pass
        try:
            last = int(line.split(",")[0])
            n = sum(1 for _ in out_path.open()) - 1
        except Exception:                                          # noqa: BLE001
            last, n = -1, 0
    cur = START_MS if last < 0 else last + 1
    mode = "a" if last >= 0 else "w"
    with out_path.open(mode, newline="") as fh:
        w = csv.writer(fh)
        if mode == "w":
            w.writerow(HDR)
        while cur < END_MS:
            batch = _get(f"{base_url}{path}",
                         {"symbol": symbol, "interval": interval,
                          "startTime": cur, "endTime": END_MS, "limit": limit})
            if not batch:
                break
            for k in batch:
                if k[0] > last:
                    w.writerow([k[0], k[1], k[2], k[3], k[4], k[5], k[6], k[7], k[8]])
                    last = k[0]
                    n += 1
            fh.flush()
            cur = batch[-1][0] + 1
            time.sleep(0.15)
    print(f"  wrote {out_path.name}: {n} bars", flush=True)


if __name__ == "__main__":
    for sym in SYMS:
        print(sym, flush=True)
        stream(FAPI, "/fapi/v1/klines", sym, "5m", OUT / f"{sym}_perp_5m.csv")
        stream(API, "/api/v3/klines", sym, "5m", OUT / f"{sym}_spot_5m.csv", 1000)
    print("done")
