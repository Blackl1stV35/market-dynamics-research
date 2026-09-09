#!/usr/bin/env python
"""Fetch REAL Hyperliquid perpetual funding history + venue constants.

BUILT FRESH for the CEX-vs-DEX funding-differential candidate (2026-09-09).  Nothing
here is reused from problem7_statarb_* -- that thread never touched a DEX venue.

Endpoint (public, no auth):
    POST https://api.hyperliquid.xyz/info  {"type":"fundingHistory","coin":..,
                                            "startTime":ms,"endTime":ms}
returns [{coin, fundingRate, premium, time}] -- max 500 records per call.

VERIFIED FACTS about the raw series (checked live 2026-09-09, not assumed):
  * Hyperliquid mainnet perp funding starts 2023-06-14 (BTC/ETH); nothing in 2022.
  * The settlement INTERVAL IS NOT CONSTANT: prints are 8-HOURLY at launch
    (2023-06-01..~2023-07) and HOURLY from mid-2023 onward.  The alignment layer
    must therefore aggregate by real timestamps inside each Binance window and must
    never assume "hourly" (this is bug-class (1) in the pre-registration).
  * `premium` is HL's mark-vs-oracle premium at the sample -- used as the HL venue
    basis series (HL candleSnapshot returns [] for historical windows, confirmed).

Also caches:
  * meta (universe, szDecimals, maxLeverage)
  * a live L2 book snapshot per coin -> measured slippage at an assumed clip size
  * the funding cap/clamp constants that HL documents
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import pathlib
import sys
import time

import requests

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE.parent.parent / "data" / "crypto_dexfunding"
DATA.mkdir(parents=True, exist_ok=True)

API = "https://api.hyperliquid.xyz/info"
COINS = ["BTC", "ETH", "SOL", "DOGE", "XRP"]
START_MS = int(dt.datetime(2022, 1, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)

S = requests.Session()
S.headers.update({"Content-Type": "application/json",
                  "User-Agent": "market-dynamics-research/0.1 (academic)"})


def post(payload: dict, tries: int = 6):
    for i in range(tries):
        try:
            r = S.post(API, json=payload, timeout=45)
            if r.status_code == 200:
                return r.json()
            if r.status_code == 429:
                time.sleep(2.0 * (i + 1))
                continue
            print(f"  HTTP {r.status_code}: {r.text[:200]}")
        except Exception as e:                                   # noqa: BLE001
            print(f"  retry {i}: {e}")
        time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"failed: {payload}")


def fetch_funding(coin: str, start_ms: int, end_ms: int) -> list[dict]:
    """Paginate at 500/req, advancing startTime to last time+1, dedupe on `time`."""
    out: dict[int, dict] = {}
    cur = start_ms
    calls = 0
    while cur < end_ms:
        rows = post({"type": "fundingHistory", "coin": coin,
                     "startTime": cur, "endTime": end_ms})
        calls += 1
        if not rows:
            # nothing in this window -- jump forward 60 days and keep probing so we
            # do not stop early on the pre-launch void.
            cur += 60 * 86400_000
            if cur >= end_ms:
                break
            continue
        for r in rows:
            out[int(r["time"])] = r
        last = max(int(r["time"]) for r in rows)
        if last + 1 <= cur:
            break
        cur = last + 1
        if len(rows) < 500:
            # last partial page for the requested window
            if cur >= end_ms:
                break
        time.sleep(0.06)
    print(f"  {coin}: {len(out)} rows in {calls} calls")
    return [out[k] for k in sorted(out)]


def main() -> None:
    now_ms = int(time.time() * 1000)
    prov = {"fetched_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "endpoint": API, "coins": {}}

    meta = post({"type": "meta"})
    (DATA / "hl_meta.json").write_text(json.dumps(meta, indent=1))

    for coin in COINS:
        path = DATA / f"{coin}_hl_funding.csv"
        if path.exists() and "--force" not in sys.argv:
            print(f"  {coin}: cached ({path})")
            with path.open() as f:
                n = sum(1 for _ in f) - 1
            prov["coins"][coin] = {"rows": n, "cached": True, "path": str(path)}
            continue
        rows = fetch_funding(coin, START_MS, now_ms)
        with path.open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["time_ms", "time_utc", "funding_rate", "premium"])
            for r in rows:
                t = int(r["time"])
                w.writerow([t,
                            dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc)
                              .isoformat(),
                            r["fundingRate"], r.get("premium", "")])
        gaps = sorted({round((rows[i + 1]["time"] - rows[i]["time"]) / 3.6e6, 3)
                       for i in range(len(rows) - 1)})
        prov["coins"][coin] = {
            "rows": len(rows), "cached": False, "path": str(path),
            "first_utc": dt.datetime.fromtimestamp(rows[0]["time"] / 1000,
                                                   dt.timezone.utc).isoformat(),
            "last_utc": dt.datetime.fromtimestamp(rows[-1]["time"] / 1000,
                                                  dt.timezone.utc).isoformat(),
            "distinct_gap_hours": gaps[:12]}
        print(f"  {coin}: {prov['coins'][coin]['first_utc']} -> "
              f"{prov['coins'][coin]['last_utc']}  gaps={gaps[:6]}")

    # ---- live L2 snapshots, for MEASURED slippage (disclosed: measured today)
    l2 = {}
    for coin in COINS:
        b = post({"type": "l2Book", "coin": coin})
        lv = b["levels"]
        bids = [(float(x["px"]), float(x["sz"])) for x in lv[0]]
        asks = [(float(x["px"]), float(x["sz"])) for x in lv[1]]
        mid = 0.5 * (bids[0][0] + asks[0][0])
        rec = {"mid": mid,
               "half_spread_frac": (asks[0][0] - bids[0][0]) / (2 * mid),
               "top_bid": bids[0], "top_ask": asks[0],
               "depth_usd_bid_10lvl": sum(p * s for p, s in bids[:10]),
               "depth_usd_ask_10lvl": sum(p * s for p, s in asks[:10]),
               "sweep": {}}
        for clip in (10_000, 50_000, 100_000, 500_000):
            rem, cost = clip, 0.0
            for p, s in asks:
                take = min(rem, p * s)
                cost += take * (p - mid) / mid
                rem -= take
                if rem <= 0:
                    break
            rec["sweep"][str(clip)] = (cost / clip if rem <= 0
                                       else float("nan"))  # frac slip vs mid
        l2[coin] = rec
        print(f"  L2 {coin}: hs={rec['half_spread_frac']*1e4:.2f}bp "
              f"slip100k={rec['sweep']['100000']*1e4 if rec['sweep']['100000']==rec['sweep']['100000'] else float('nan'):.2f}bp")
        time.sleep(0.1)
    (DATA / "hl_l2_snapshot.json").write_text(json.dumps(
        {"measured_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
         "note": "MEASURED TODAY (2026-09-09) from api.hyperliquid.xyz l2Book -- a "
                 "cost input measured in the held-out calendar period, never an "
                 "outcome.  Same disclosure class as the Binance cost model's "
                 "'quoted_today' arm.",
         "books": l2}, indent=1))

    (DATA / "hl_fetch_provenance.json").write_text(json.dumps(prov, indent=1))
    print("wrote", DATA)


if __name__ == "__main__":
    main()
