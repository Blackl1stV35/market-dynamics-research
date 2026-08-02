"""Fetch daily OHLCV for the futures-execution application (roll-window test).

Sources (verified working, keyless, 2026-08-02):
  Yahoo Finance v8 chart API, https://query1.finance.yahoo.com/v8/finance/chart/{sym}
  (Stooq was also tried and is behind a JavaScript proof-of-work anti-bot gate as of
  2026-08-02 -- not used. Yahoo individual futures contracts exist only while listed;
  expired contracts are purged, so only CONTINUOUS front-month series are available.)

Series fetched (daily bars, exchange-local session dates):
  ES=F   e-mini S&P 500 continuous front month (CME), from 2000-09
  ^GSPC  S&P 500 cash index
  GC=F   COMEX gold continuous front month, from 2000-08
  GLD    SPDR Gold Shares ETF (spot-gold proxy; 1/10 oz minus ~0.40%/yr expense drag),
         from 2004-11

Output: data/futures/{name}.csv with columns date,open,high,low,close,volume
"""
import json
import time
import urllib.request
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "data" / "futures"
OUT.mkdir(parents=True, exist_ok=True)

SERIES = {
    "es_f": "ES=F",
    "gspc": "^GSPC",
    "gc_f": "GC=F",
    "gld": "GLD",
}

UA = {"User-Agent": "Mozilla/5.0 (research; market-dynamics-research repo)"}


def fetch(sym: str):
    url = ("https://query1.finance.yahoo.com/v8/finance/chart/"
           + urllib.parse.quote(sym)
           + "?period1=0&period2=%d&interval=1d" % int(time.time()))
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        d = json.load(r)
    res = d["chart"]["result"][0]
    ts = res["timestamp"]
    q = res["indicators"]["quote"][0]
    gmtoff = res["meta"]["gmtoffset"]
    rows = []
    for i, t in enumerate(ts):
        # session date in exchange-local time
        dt = datetime.fromtimestamp(t + gmtoff, tz=timezone.utc).date()
        c = q["close"][i]
        if c is None:
            continue
        rows.append((dt.isoformat(), q["open"][i], q["high"][i], q["low"][i],
                     c, q["volume"][i]))
    # dedupe by date (keep last) and sort
    dd = {}
    for r_ in rows:
        dd[r_[0]] = r_
    return sorted(dd.values())


def main():
    for name, sym in SERIES.items():
        rows = fetch(sym)
        p = OUT / f"{name}.csv"
        with open(p, "w") as f:
            f.write("date,open,high,low,close,volume\n")
            for r_ in rows:
                f.write(",".join("" if v is None else str(v) for v in r_) + "\n")
        print(f"{name} ({sym}): {len(rows)} rows {rows[0][0]} .. {rows[-1][0]} -> {p}")
        time.sleep(1.0)


if __name__ == "__main__":
    main()
