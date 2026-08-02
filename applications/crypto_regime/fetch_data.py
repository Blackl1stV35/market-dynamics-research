"""Fetch free, keyless historical crypto data for the BH-dichotomy first pass.

Sources (all public, no API key, verified working 2026-08-02):
  1. Binance spot klines   GET https://api.binance.com/api/v3/klines
     - BTCUSDT / ETHUSDT daily, from listing (2017-08-17) to present.
  2. Binance USDT-M perp funding rates  GET https://fapi.binance.com/fapi/v1/fundingRate
     - BTCUSDT perp funding from 2019-09, ETHUSDT from 2019-11 (8h cadence).
  3. Coinbase Exchange candles  GET https://api.exchange.coinbase.com/products/{p}/candles
     - BTC-USD from 2015, ETH-USD from 2016-05: used ONLY to extend coverage
       before Binance listing (the 2017 run-up's early months).
  4. FRED CSV  https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS3MO
     - 3-month T-bill yield, to build a daily gross reference return R(t).

Outputs (data/crypto/):
  btc_1d.csv, eth_1d.csv      columns: date, open, high, low, close, volume, source
  btc_funding.csv, eth_funding.csv   columns: funding_time_utc, funding_rate
  dgs3mo.csv                  columns: date, yield_pct

Rerunnable; each fetch overwrites its output file.
"""
from __future__ import annotations

import csv
import datetime as dt
import pathlib
import time

import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "crypto"
OUT.mkdir(parents=True, exist_ok=True)

S = requests.Session()
S.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})


def binance_klines(symbol: str, start_ms: int) -> list[list]:
    """All daily klines from start_ms to now. 1000/req pagination."""
    url = "https://api.binance.com/api/v3/klines"
    out, cur = [], start_ms
    while True:
        r = S.get(url, params={"symbol": symbol, "interval": "1d",
                               "startTime": cur, "limit": 1000}, timeout=30)
        r.raise_for_status()
        batch = r.json()
        if not batch:
            break
        out.extend(batch)
        cur = batch[-1][6] + 1  # closeTime + 1ms
        if len(batch) < 1000:
            break
        time.sleep(0.25)
    return out


def coinbase_candles(product: str, start: dt.date, end: dt.date) -> list[list]:
    """Daily candles [t, low, high, open, close, vol], max 300/req."""
    url = f"https://api.exchange.coinbase.com/products/{product}/candles"
    out, cur = [], start
    while cur < end:
        chunk_end = min(cur + dt.timedelta(days=290), end)
        r = S.get(url, params={
            "granularity": 86400,
            "start": cur.isoformat() + "T00:00:00Z",
            "end": chunk_end.isoformat() + "T00:00:00Z"}, timeout=30)
        r.raise_for_status()
        out.extend(r.json())
        cur = chunk_end
        time.sleep(0.35)
    # API returns newest-first per chunk; sort ascending, dedupe by ts
    ded = {row[0]: row for row in out}
    return [ded[k] for k in sorted(ded)]


def binance_funding(symbol: str, start_ms: int) -> list[dict]:
    """Full funding-rate history, forward pagination with explicit windows.

    NOTE: with an out-of-range startTime (e.g. 0) this endpoint silently
    returns the MOST RECENT records instead of the earliest — so we must
    start from a real listing-era timestamp and advance by explicit
    startTime/endTime windows (verified 2026-08-02).
    """
    url = "https://fapi.binance.com/fapi/v1/fundingRate"
    out: list[dict] = []
    cur = start_ms
    now_ms = int(time.time() * 1000)
    window = 180 * 86400_000  # 180 days ~ 540 records < 1000 cap
    while cur < now_ms:
        r = S.get(url, params={"symbol": symbol, "startTime": cur,
                               "endTime": min(cur + window, now_ms),
                               "limit": 1000}, timeout=30)
        r.raise_for_status()
        batch = r.json()
        if batch:
            out.extend(batch)
            cur = batch[-1]["fundingTime"] + 1
        else:
            cur += window
        time.sleep(0.25)
    ded = {row["fundingTime"]: row for row in out}
    return [ded[k] for k in sorted(ded)]


def write_ohlcv(path: pathlib.Path, rows: list[tuple]) -> None:
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "open", "high", "low", "close", "volume", "source"])
        w.writerows(rows)
    print(f"wrote {path.name}: {len(rows)} rows "
          f"({rows[0][0]} .. {rows[-1][0]})")


def fetch_asset(name: str, binance_sym: str, coinbase_prod: str,
                coinbase_start: dt.date,
                funding_start: dt.date = dt.date(2019, 9, 1)) -> None:
    kl = binance_klines(binance_sym, 0)
    b_rows = []
    for k in kl:
        d = dt.datetime.fromtimestamp(k[0] / 1000, dt.timezone.utc).date()
        b_rows.append((d.isoformat(), k[1], k[2], k[3], k[4], k[5], "binance"))
    first_binance = dt.date.fromisoformat(b_rows[0][0])
    cb = coinbase_candles(coinbase_prod, coinbase_start, first_binance)
    c_rows = []
    for t, lo, hi, op, cl, vol in cb:
        d = dt.datetime.fromtimestamp(t, dt.timezone.utc).date()
        if d < first_binance:
            c_rows.append((d.isoformat(), op, hi, lo, cl, vol, "coinbase"))
    write_ohlcv(OUT / f"{name}_1d.csv", c_rows + b_rows)

    start_ms = int(dt.datetime(funding_start.year, funding_start.month,
                               funding_start.day,
                               tzinfo=dt.timezone.utc).timestamp() * 1000)
    fr = binance_funding(binance_sym, start_ms)
    fpath = OUT / f"{name}_funding.csv"
    with fpath.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["funding_time_utc", "funding_rate"])
        for row in fr:
            ts = dt.datetime.fromtimestamp(row["fundingTime"] / 1000,
                                           dt.timezone.utc)
            w.writerow([ts.isoformat(), row["fundingRate"]])
    print(f"wrote {fpath.name}: {len(fr)} rows")


def fetch_fred() -> None:
    r = S.get("https://fred.stlouisfed.org/graph/fredgraph.csv",
              params={"id": "DGS3MO"}, timeout=30)
    r.raise_for_status()
    lines = r.text.strip().splitlines()
    path = OUT / "dgs3mo.csv"
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "yield_pct"])
        for line in lines[1:]:
            d, v = line.split(",")
            if v.strip() and d >= "2014-01-01":
                w.writerow([d, v])
    print(f"wrote {path.name}")


if __name__ == "__main__":
    fetch_asset("btc", "BTCUSDT", "BTC-USD", dt.date(2015, 7, 20))
    fetch_asset("eth", "ETHUSDT", "ETH-USD", dt.date(2016, 6, 1))
    fetch_fred()
