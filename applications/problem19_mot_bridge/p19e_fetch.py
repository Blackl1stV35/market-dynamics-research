"""
Problem 19 applied bridge, crypto round: pull REAL Deribit public data.

All endpoints used are UNAUTHENTICATED public endpoints on
https://www.deribit.com/api/v2/public/ .  No API key, no secret, no token is
used or stored anywhere in this file or in anything it writes.

What it pulls, into applications/problem19_mot_bridge/data_crypto/ :

  btc_book_summary_options.json   whole live BTC option chain in one call
  eth_book_summary_options.json   same for ETH
  btc_index.json / eth_index.json the spot index level at pull time
  dvol_btc_daily.json             FULL BTCDVOL daily history back to 2021-03-24
  dvol_eth_daily.json             FULL ETHDVOL daily history
  btc_perp_daily.json             BTC-PERPETUAL daily OHLC, 5y+
  eth_perp_daily.json             ETH-PERPETUAL daily OHLC, 5y+
  btc_book_summary_futures.json   futures curve (for the forward check)
  PROVENANCE.md                   what was pulled, when, from where

Deribit quoting convention, which this whole round hangs on (see the note, S1):
  * option prices are quoted in BTC (base currency), contract size 1 BTC;
  * the option's USD payoff at expiry is the ordinary vanilla (S_T - K)^+ --
    the BTC-settled payoff is (S_T-K)^+/S_T BTC, whose USD value at T is
    exactly (S_T-K)^+;
  * so the USD premium today is  price_BTC * SPOT index  (NOT * forward).
p19e_deribit.py verifies this empirically by put-call parity rather than
trusting the documentation.
"""

import json
import os
import time
from datetime import datetime, timezone

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data_crypto")
BASE = "https://www.deribit.com/api/v2/public/"

os.makedirs(DATA, exist_ok=True)


def call(method, **params):
    for attempt in range(5):
        try:
            r = requests.get(BASE + method, params=params, timeout=60)
            if r.status_code == 200:
                j = r.json()
                if "result" in j:
                    return j["result"]
                raise RuntimeError(f"{method}: {j}")
            time.sleep(1.5 * (attempt + 1))
        except Exception as e:
            if attempt == 4:
                raise
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"{method} failed")


def save(name, obj):
    p = os.path.join(DATA, name)
    with open(p, "w") as f:
        json.dump(obj, f)
    print(f"  wrote {name}  ({os.path.getsize(p)/1e6:.2f} MB)")


def ms(dt):
    return int(dt.replace(tzinfo=timezone.utc).timestamp() * 1000)


def pull_dvol(ccy):
    """
    Historical DVOL.  get_volatility_index_data is capped at 1000 candles per
    call and returns a `continuation` field; we walk BACKWARDS from now to the
    documented DVOL inception 2021-03-24 by moving the end timestamp.
    """
    end = int(time.time() * 1000)
    start = ms(datetime(2021, 1, 1))
    rows, seen = [], set()
    while True:
        r = call("get_volatility_index_data", currency=ccy,
                 start_timestamp=start, end_timestamp=end, resolution="43200")
        d = r.get("data", [])
        if not d:
            break
        new = [x for x in d if x[0] not in seen]
        for x in new:
            seen.add(x[0])
        rows.extend(new)
        oldest = min(x[0] for x in d)
        if not new or oldest <= start + 1:
            break
        end = oldest - 1
        time.sleep(0.25)
    rows.sort(key=lambda x: x[0])
    return dict(currency=ccy, resolution="43200(12h)->daily",
                field_order=["timestamp_ms", "open", "high", "low", "close"],
                count=len(rows),
                first_utc=datetime.utcfromtimestamp(rows[0][0] / 1000).isoformat() if rows else None,
                last_utc=datetime.utcfromtimestamp(rows[-1][0] / 1000).isoformat() if rows else None,
                data=rows)


def pull_chart(instrument, start_dt):
    end = int(time.time() * 1000)
    r = call("get_tradingview_chart_data", instrument_name=instrument,
             start_timestamp=ms(start_dt), end_timestamp=end, resolution="1D")
    return r


def main():
    stamp = datetime.now(timezone.utc).isoformat()
    print(f"Deribit public pull at {stamp}")

    for ccy in ("BTC", "ETH"):
        print(f"[{ccy}] option book summary")
        bs = call("get_book_summary_by_currency", currency=ccy, kind="option")
        save(f"{ccy.lower()}_book_summary_options.json",
             dict(pulled_utc=stamp, endpoint="get_book_summary_by_currency",
                  currency=ccy, kind="option", count=len(bs), result=bs))

        print(f"[{ccy}] futures book summary")
        fs = call("get_book_summary_by_currency", currency=ccy, kind="future")
        save(f"{ccy.lower()}_book_summary_futures.json",
             dict(pulled_utc=stamp, currency=ccy, kind="future",
                  count=len(fs), result=fs))

        print(f"[{ccy}] index")
        ix = call("get_index_price", index_name=f"{ccy.lower()}_usd")
        save(f"{ccy.lower()}_index.json", dict(pulled_utc=stamp, result=ix))

        print(f"[{ccy}] DVOL history")
        dv = pull_dvol(ccy)
        dv["pulled_utc"] = stamp
        save(f"dvol_{ccy.lower()}_daily.json", dv)
        print(f"    {dv['count']} candles, {dv['first_utc']} .. {dv['last_utc']}")

        print(f"[{ccy}] perpetual daily chart")
        ch = pull_chart(f"{ccy}-PERPETUAL", datetime(2020, 1, 1))
        ch["pulled_utc"] = stamp
        ch["instrument"] = f"{ccy}-PERPETUAL"
        save(f"{ccy.lower()}_perp_daily.json", ch)
        print(f"    {len(ch.get('ticks', []))} daily bars")

    print("[BTC] last settlements sample")
    st = call("get_last_settlements_by_currency", currency="BTC",
              type="settlement", count=100)
    save("btc_last_settlements.json", dict(pulled_utc=stamp, result=st))


if __name__ == "__main__":
    main()
