"""Fetch CoinMetrics community-tier MVRV (CapMVRVCur) + PriceUSD for BTC and ETH.

Public, UNAUTHENTICATED endpoint: https://community-api.coinmetrics.io/v4/
No API key, secret or token is used and none is stored.

Structure (paging / retry / caching) is CLONED from this directory's own
`fetch_onchain_flows.py` (which in turn modelled it on
applications/problem7_statarb_perpbasis/fetch_data.py) -- same `_get` retry
wrapper, same "walk the page token until exhausted" loop, same
write-raw-to-disk-then-never-refetch caching discipline.  The ONLY change is the
metric list.

Metrics pulled (daily, UTC-stamped):
    CapMVRVCur  Capitalization, MVRV, current supply = (sum USD value of current
                supply) / (sum realized USD value of current supply).  This is the
                ratio the candidate's rule consumes.  The paywalled component
                CapRealUSD is NOT available on the free tier -- CoinMetrics does the
                realized-cap arithmetic internally and serves only the ratio.
    PriceUSD    CoinMetrics reference price -- used (a) for the EXTENDED-HISTORY arm
                that predates local Binance data and (b) for the timestamp-convention
                audit against the Binance bars.
    CapMrktCurUSD  free-tier market cap -- used ONLY as an internal consistency probe
                on the MVRV definition (see check [A3] in the main script).

Any `-status` / `-status-time` companion fields the API returns are preserved
verbatim.  NOTE: unlike the exchange-flow metrics, CapMVRVCur exposes NO vintage
flag; absence of a flag is NOT proof of no revision and is disclosed as an
unquantified risk in the main script, not silently ignored.

Output -> data/crypto_mvrv/<asset>_mvrv.json
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import time

import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "crypto_mvrv"
OUT.mkdir(parents=True, exist_ok=True)

BASE = "https://community-api.coinmetrics.io/v4"
ASSETS = ["btc", "eth"]
METRICS = ["CapMVRVCur", "PriceUSD", "CapMrktCurUSD"]
START = "2010-01-01"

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
        f = OUT / f"{a}_mvrv.json"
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
        keys = sorted({k for r in rows[:50] for k in r})
        meta[a] = dict(n=len(rows), first=rows[0]["time"][:10],
                       last=rows[-1]["time"][:10], columns=keys)
        print(f"    columns seen: {keys}")
    (OUT / "fetch_meta.json").write_text(json.dumps(
        {"pulled_utc": stamp, "assets": meta,
         "vintage_note": ("CapMVRVCur returned NO -status/-status-time companion "
                          "field. Absence of a vintage flag is NOT proof of no "
                          "revision; disclosed as unquantified in the main script.")},
        indent=1))


if __name__ == "__main__":
    main()
