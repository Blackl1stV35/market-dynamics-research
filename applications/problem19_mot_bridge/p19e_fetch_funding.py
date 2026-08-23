"""
Problem 19 applied bridge, crypto round: pull the REAL historical BTC/ETH index
level and perpetual funding (= the carry that defines the forward), from
Deribit's public `get_funding_rate_history`.

Why this endpoint and not the price chart: the theory's identity (C') is stated
on the FORWARD-normalised return  R = ln( S_E / F_{W,E} ),  so a historical test
needs the historical forward, i.e. the historical cost of carry.  Deribit's
funding-rate history carries exactly that (`interest_1h`), and -- usefully --
each record also carries the contemporaneous `index_price`, which is the very
index the options and DVOL are written on.  So one endpoint gives both the real
underlying series and the real carry series, with no proxying by the perpetual's
own traded price.

Records are hourly and the endpoint caps a call at 744 rows (31 days), so this
walks the window forward.  Output is aggregated to DAILY:
    date, index_close (last hourly index of the UTC day), carry_day = sum interest_1h
"""
import json
import os
import time
from datetime import datetime, timedelta, timezone

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data_crypto")
BASE = "https://www.deribit.com/api/v2/public/"
START = datetime(2021, 3, 1, tzinfo=timezone.utc)


def call(method, **p):
    for a in range(6):
        try:
            r = requests.get(BASE + method, params=p, timeout=60)
            if r.status_code == 200 and "result" in r.json():
                return r.json()["result"]
        except Exception:
            pass
        time.sleep(1.0 * (a + 1))
    raise RuntimeError(method)


def pull(instrument):
    t = START
    end = datetime.now(timezone.utc)
    daily = {}
    n = 0
    while t < end:
        t2 = min(t + timedelta(days=30), end)
        res = call("get_funding_rate_history", instrument_name=instrument,
                   start_timestamp=int(t.timestamp() * 1000),
                   end_timestamp=int(t2.timestamp() * 1000))
        for r in res:
            d = datetime.fromtimestamp(r["timestamp"] / 1000, timezone.utc)
            key = d.strftime("%Y-%m-%d")
            e = daily.setdefault(key, dict(carry=0.0, last_ts=0, index=None, nh=0))
            e["carry"] += float(r.get("interest_1h") or 0.0)
            e["nh"] += 1
            if r["timestamp"] >= e["last_ts"]:
                e["last_ts"] = r["timestamp"]
                e["index"] = float(r["index_price"])
        n += len(res)
        t = t2
        time.sleep(0.15)
    rows = [[k, v["index"], v["carry"], v["nh"]] for k, v in sorted(daily.items())]
    return rows, n


if __name__ == "__main__":
    stamp = datetime.now(timezone.utc).isoformat()
    for ccy in ("BTC", "ETH"):
        rows, n = pull(f"{ccy}-PERPETUAL")
        obj = dict(pulled_utc=stamp, instrument=f"{ccy}-PERPETUAL",
                   endpoint="get_funding_rate_history",
                   field_order=["date_utc", "index_close", "carry_sum_interest_1h",
                                "n_hourly_records"],
                   n_hourly=n, count=len(rows),
                   first=rows[0][0], last=rows[-1][0], data=rows)
        p = os.path.join(DATA, f"{ccy.lower()}_index_funding_daily.json")
        with open(p, "w") as f:
            json.dump(obj, f)
        print(f"{ccy}: {len(rows)} days ({rows[0][0]} .. {rows[-1][0]}) "
              f"from {n} hourly records -> {os.path.getsize(p)/1e6:.2f} MB")
