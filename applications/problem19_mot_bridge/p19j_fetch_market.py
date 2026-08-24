"""
The one new fetch this round needs: Deribit's live OPTION COMBO book.

Round 2 benchmarked the model-free band against the quoted bid-ask of a single
listed VANILLA, and said in its own section 3.1 that this is a lower bound on
the spread the structure would actually face.  This round trades a call SPREAD,
and a call spread has its own real listed market on Deribit -- the exchange
quotes multi-leg strategy instruments (`BTC-CS-<expiry>-<K1>_<K2>` is a vertical
call spread) with their own order books and their own bid-ask.  Comparing an
exotic call spread's model-free band against a REAL call spread's REAL quoted
spread is a strictly more apples-to-apples benchmark than round 2 could build,
and it is the comparison this round exists to make.

All endpoints are the same PUBLIC, UNAUTHENTICATED JSON-RPC endpoints under
https://www.deribit.com/api/v2/public/ that rounds 1-4 used.  No API key,
secret, token or account credential is used, sent, or stored.

Pulled into data_crypto/:
  {ccy}_book_summary_option_combos.json   the live listed option-combo book
  {ccy}_book_summary_options_r6.json      the live vanilla chain, re-pulled so
                                          the combo quotes and the leg quotes
                                          are from the SAME instant (the
                                          committed round-1 chain is a day old)
  {ccy}_index_r6.json                     the spot index at pull time
"""
import json
import os
import time
from datetime import datetime, timezone

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data_crypto")
BASE = "https://www.deribit.com/api/v2/public/"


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
        except Exception:
            if attempt == 4:
                raise
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"{method} failed")


def save(name, obj):
    p = os.path.join(DATA, name)
    with open(p, "w") as f:
        json.dump(obj, f)
    print(f"  -> {name}  ({os.path.getsize(p)/1024:.0f} kB)")


def main():
    stamp = datetime.now(timezone.utc).isoformat()
    print(f"fetching Deribit public data at {stamp}")
    for ccy in ("BTC", "ETH"):
        lo = ccy.lower()
        combos = call("get_book_summary_by_currency", currency=ccy,
                      kind="option_combo")
        save(f"{lo}_book_summary_option_combos.json",
             dict(pulled_utc=stamp, currency=ccy, result=combos))
        opts = call("get_book_summary_by_currency", currency=ccy, kind="option")
        save(f"{lo}_book_summary_options_r6.json",
             dict(pulled_utc=stamp, currency=ccy, result=opts))
        ix = call("get_index_price", index_name=f"{lo}_usd")
        save(f"{lo}_index_r6.json", dict(pulled_utc=stamp, result=ix))
        print(f"  {ccy}: {len(combos)} option combos, {len(opts)} vanillas, "
              f"index {ix['index_price']:.2f}")


if __name__ == "__main__":
    main()
