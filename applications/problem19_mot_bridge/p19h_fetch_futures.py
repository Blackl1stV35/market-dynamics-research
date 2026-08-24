"""
Problem 19 applied bridge, crypto round 4: pull Deribit's HISTORICAL DATED
FUTURES prices.

Round 3's audit item B5 records: "Deribit publishes no free historical
dated-futures basis, so the residual error of that alternative ... CANNOT be
measured with the data in this repository."  That is true of the data the
repository held; it is NOT true of Deribit's public API.  `get_instruments`
with `expired=true` returns only instruments that expired in the last day (it
returned exactly one, `BTC-23AUG26`, when probed on 2026-08-23), which is
presumably why the earlier round concluded the history was unavailable.  But
`public/get_tradingview_chart_data` serves the full daily OHLCV history of an
EXPIRED dated future when the instrument is named explicitly -- verified on
`BTC-31DEC21`, which returns real bars with real volume from 2021-03-26 to its
2021-12-30 last trading day and then flatlines at its 47,095.0 settlement.

So the instrument names have to be GUESSED rather than listed.  Deribit's
dated futures are named `<CCY>-<D><MON><YY>` (no leading zero on the day, e.g.
`BTC-4SEP26`) and expire at 08:00 UTC.  Every listed dated future in the sample
period expires on a Friday, so this script simply tries every Friday from 2021
to 2027 and keeps whatever comes back with real volume.

Endpoint is PUBLIC and UNAUTHENTICATED, like every other pull in this project.
No API key, secret or token is used or stored.

Currency (round-4-final-cleanup): originally BTC-only.  `sys.argv[3]` (default
"BTC") selects the currency, so the identical procedure can pull `ETH-*`
dated futures -- ETH inherited round 2's one-day-look-ahead forward and this
is what closes that gap (see `deribit_btc_forward_construction_fix.md` and the
final-cleanup note).

Output: `data_crypto/<ccy>_dated_futures_daily.json`
    {instrument: {"expiry": "YYYY-MM-DD",
                  "bars": [[date_utc, close, volume], ...]}}
Only bars with volume > 0 are kept -- a post-expiry bar repeats the settlement
price forever with volume 0, and keeping those would silently manufacture a
quoted price on days the instrument no longer traded.
"""
import json
import os
import sys
import time
from datetime import date, datetime, timedelta, timezone

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data_crypto")
BASE = "https://www.deribit.com/api/v2/public/"
MON = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
       "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def name_for(d, ccy="BTC"):
    return f"{ccy}-{d.day}{MON[d.month - 1]}{d.year % 100:02d}"


def fridays(y0, y1):
    d = date(y0, 1, 1)
    while d.weekday() != 4:
        d += timedelta(days=1)
    out = []
    while d.year < y1:
        out.append(d)
        d += timedelta(days=7)
    return out


def chart(instrument, t0, t1):
    p = dict(instrument_name=instrument, resolution="1D",
             start_timestamp=int(t0.timestamp() * 1000),
             end_timestamp=int(t1.timestamp() * 1000))
    for a in range(4):
        try:
            r = requests.get(BASE + "get_tradingview_chart_data",
                             params=p, timeout=45)
            j = r.json()
            if "result" in j and j["result"].get("status") == "ok":
                return j["result"]
            if "error" in j:
                return None
        except Exception:
            pass
        time.sleep(0.8 * (a + 1))
    return None


if __name__ == "__main__":
    y0 = int(sys.argv[1]) if len(sys.argv) > 1 else 2021
    y1 = int(sys.argv[2]) if len(sys.argv) > 2 else 2027
    CCY = sys.argv[3] if len(sys.argv) > 3 else "BTC"
    out, n_try, n_hit = {}, 0, 0
    for e in fridays(y0, y1):
        nm = name_for(e, CCY)
        n_try += 1
        # a dated future is listed at most ~9 months before it expires
        t0 = datetime(e.year, e.month, e.day, tzinfo=timezone.utc) - timedelta(days=400)
        t1 = datetime(e.year, e.month, e.day, 8, tzinfo=timezone.utc)
        res = chart(nm, t0, t1)
        time.sleep(0.12)
        if res is None:
            continue
        ticks, close, vol = res["ticks"], res["close"], res.get("volume") or []
        bars = []
        for j, ms in enumerate(ticks):
            v = float(vol[j]) if j < len(vol) else 0.0
            if v <= 0.0:
                continue
            d = datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%d")
            bars.append([d, float(close[j]), v])
        if not bars:
            continue
        n_hit += 1
        out[nm] = dict(expiry=e.isoformat(), bars=bars)
        print(f"  {nm:14} {len(bars):5d} bars  {bars[0][0]} .. {bars[-1][0]}",
              flush=True)
    obj = dict(pulled_utc=datetime.now(timezone.utc).isoformat(),
               endpoint="get_tradingview_chart_data (public, unauthenticated)",
               note=f"daily bars of DATED {CCY} futures; volume>0 bars only",
               tried=n_try, found=n_hit, instruments=out)
    p = os.path.join(DATA, f"{CCY.lower()}_dated_futures_daily.json")
    with open(p, "w") as f:
        json.dump(obj, f)
    print(f"\n{n_hit}/{n_try} instruments -> {p} "
          f"({os.path.getsize(p)/1e6:.2f} MB)")
