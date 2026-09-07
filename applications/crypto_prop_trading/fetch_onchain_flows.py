"""Fetch CoinMetrics community-tier exchange-flow metrics for BTC and ETH.

Public, UNAUTHENTICATED endpoint: https://community-api.coinmetrics.io/v4/
No API key, secret or token is used and none is stored.

Structure (paging / retry / caching) is modelled on
`applications/problem7_statarb_perpbasis/fetch_data.py` -- same `_get` retry
wrapper shape, same "walk the page token until exhausted" loop, same
write-raw-to-disk-then-never-refetch caching discipline.

Metrics pulled (all daily, all UTC-midnight-stamped):
    FlowInExNtv   coins flowing ONTO  exchanges that day, native units
    FlowOutExNtv  coins flowing OFF   exchanges that day, native units
    SplyExNtv     coin supply HELD ON exchanges (level) -- used as an independent
                  internal-consistency check on the flow sign convention and on
                  the day-stamping convention (see check [B]/[C] in the main script)
    FlowInExUSD   CoinMetrics' own USD conversion of the inflow  -- cross-check
    FlowOutExUSD  CoinMetrics' own USD conversion of the outflow -- cross-check
    PriceUSD      CoinMetrics reference price -- cross-check against Binance close

Every row's `-status` and `-status-time` companion fields are preserved verbatim,
because the data-vintage (flash/reviewed/revised) audit is the highest-risk bug
class for this candidate and cannot be done after the fact if they are discarded.

Output -> data/crypto_onchain_flows/<asset>_flows.json  (+ PROVENANCE.md)
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import time

import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "crypto_onchain_flows"
OUT.mkdir(parents=True, exist_ok=True)

BASE = "https://community-api.coinmetrics.io/v4"
ASSETS = ["btc", "eth"]
METRICS = ["FlowInExNtv", "FlowOutExNtv", "SplyExNtv",
           "FlowInExUSD", "FlowOutExUSD", "PriceUSD"]
START = "2015-01-01"

S = requests.Session()
S.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})


def _get(url: str, params: dict, tries: int = 5):
    for i in range(tries):
        r = S.get(url, params=params, timeout=90)
        if r.status_code == 200:
            return r.json()
        if r.status_code in (429, 500, 502, 503, 504):
            time.sleep(2.0 * (i + 1))
            continue
        raise RuntimeError(f"{url} {r.status_code} {r.text[:300]}")
    raise RuntimeError(f"{url} failed after {tries} tries")


def pull(asset: str) -> list[dict]:
    """Walk the next_page_token chain until exhausted."""
    url = f"{BASE}/timeseries/asset-metrics"
    rows, tok = [], None
    while True:
        p = {"assets": asset, "metrics": ",".join(METRICS), "frequency": "1d",
             "page_size": 10000, "start_time": START, "paging_from": "start"}
        if tok:
            p["next_page_token"] = tok
        j = _get(url, p)
        rows.extend(j.get("data", []))
        tok = j.get("next_page_token")
        if not tok:
            break
        time.sleep(0.2)
    return rows


def main() -> None:
    stamp = dt.datetime.now(dt.timezone.utc).isoformat()
    meta = {}
    for a in ASSETS:
        f = OUT / f"{a}_flows.json"
        if f.exists():
            rows = json.loads(f.read_text())["data"]
            print(f"{a}: cached, {len(rows)} rows "
                  f"{rows[0]['time'][:10]}..{rows[-1]['time'][:10]}")
        else:
            rows = pull(a)
            f.write_text(json.dumps(
                {"pulled_utc": stamp, "endpoint": f"{BASE}/timeseries/asset-metrics",
                 "params": {"assets": a, "metrics": METRICS, "frequency": "1d",
                            "start_time": START},
                 "auth": "none (public community tier)",
                 "data": rows}, indent=0))
            print(f"{a}: fetched {len(rows)} rows "
                  f"{rows[0]['time'][:10]}..{rows[-1]['time'][:10]} -> {f.name}")
        meta[a] = dict(n=len(rows), first=rows[0]["time"][:10], last=rows[-1]["time"][:10])
    (OUT / "fetch_meta.json").write_text(json.dumps(
        {"pulled_utc": stamp, "assets": meta}, indent=1))


if __name__ == "__main__":
    main()
