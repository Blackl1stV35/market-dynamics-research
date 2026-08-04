"""Round 3: fetch the pre-registered out-of-sample perp panel.

Universe rule (round3_preregistration.md §1, FIXED BEFORE THIS SCRIPT RAN):
    every Binance USDT-margined PERPETUAL with onboardDate <= 2020-12-31,
    excluding BTCUSDT, ETHUSDT (rounds 1-2) and DEFIUSDT (basket index).
    SETTLING contracts are KEPT (survivorship-bias avoidance).
    No ranking, no liquidity screen, no selection of any kind.

Series fetched per symbol:
    <SYM>_1d.csv       perp daily klines (fapi/v1/klines, 1d, UTC)
    <SYM>_funding.csv  full 8h funding history (fapi/v1/fundingRate)

Output -> data/crypto/round3_perp/
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import pathlib
import time

import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "crypto" / "round3_perp"
OUT.mkdir(parents=True, exist_ok=True)

S = requests.Session()
S.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})

ONBOARD_CUTOFF = dt.date(2020, 12, 31)
EXCLUDE = {"BTCUSDT", "ETHUSDT", "DEFIUSDT"}
FAPI = "https://fapi.binance.com"


def universe() -> list[dict]:
    r = S.get(f"{FAPI}/fapi/v1/exchangeInfo", timeout=30)
    r.raise_for_status()
    rows = []
    for s in r.json()["symbols"]:
        if s.get("contractType") != "PERPETUAL":
            continue
        if s.get("quoteAsset") != "USDT":
            continue
        ob = s.get("onboardDate")
        if not ob:
            continue
        d = dt.datetime.fromtimestamp(ob / 1000, dt.timezone.utc).date()
        if d > ONBOARD_CUTOFF or s["symbol"] in EXCLUDE:
            continue
        rows.append({"symbol": s["symbol"], "onboard": d.isoformat(),
                     "status": s["status"]})
    rows.sort(key=lambda x: (x["onboard"], x["symbol"]))
    return rows


def perp_klines(symbol: str, start_ms: int) -> list[list]:
    out, cur = [], start_ms
    while True:
        r = S.get(f"{FAPI}/fapi/v1/klines",
                  params={"symbol": symbol, "interval": "1d",
                          "startTime": cur, "limit": 1500}, timeout=30)
        if r.status_code != 200:
            raise RuntimeError(f"klines {symbol} {r.status_code} {r.text[:120]}")
        batch = r.json()
        if not batch:
            break
        out.extend(batch)
        cur = batch[-1][6] + 1
        if len(batch) < 1500:
            break
        time.sleep(0.2)
    ded = {k[0]: k for k in out}
    return [ded[k] for k in sorted(ded)]


def funding(symbol: str, start_ms: int) -> list[dict]:
    """Forward pagination with explicit windows (an out-of-range startTime
    silently returns the MOST RECENT records -- documented in fetch_data.py)."""
    out: list[dict] = []
    cur = start_ms
    now_ms = int(time.time() * 1000)
    window = 180 * 86400_000
    while cur < now_ms:
        r = S.get(f"{FAPI}/fapi/v1/fundingRate",
                  params={"symbol": symbol, "startTime": cur,
                          "endTime": min(cur + window, now_ms),
                          "limit": 1000}, timeout=30)
        if r.status_code != 200:
            raise RuntimeError(f"funding {symbol} {r.status_code} {r.text[:120]}")
        batch = r.json()
        if batch:
            out.extend(batch)
            cur = batch[-1]["fundingTime"] + 1
        else:
            cur += window
        time.sleep(0.2)
    ded = {row["fundingTime"]: row for row in out}
    return [ded[k] for k in sorted(ded)]


def main():
    uni = universe()
    print(f"universe rule names {len(uni)} symbols")
    manifest = {"rule": "USDT PERPETUAL, onboardDate <= 2020-12-31, "
                        "excl BTCUSDT/ETHUSDT/DEFIUSDT, SETTLING kept",
                "fetched_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                "symbols": [], "failed": []}

    for i, u in enumerate(uni, 1):
        sym = u["symbol"]
        ob_ms = int(dt.datetime.fromisoformat(u["onboard"] + "T00:00:00+00:00")
                    .timestamp() * 1000)
        try:
            kl = perp_klines(sym, ob_ms - 86400_000)
            rows = []
            for k in kl:
                d = dt.datetime.fromtimestamp(k[0] / 1000, dt.timezone.utc).date()
                rows.append((d.isoformat(), k[1], k[2], k[3], k[4], k[5]))
            with (OUT / f"{sym}_1d.csv").open("w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["date", "open", "high", "low", "close", "volume"])
                w.writerows(rows)

            fr = funding(sym, ob_ms - 86400_000)
            with (OUT / f"{sym}_funding.csv").open("w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["funding_time_utc", "funding_rate"])
                for row in fr:
                    ts = dt.datetime.fromtimestamp(row["fundingTime"] / 1000,
                                                   dt.timezone.utc)
                    w.writerow([ts.isoformat(), row["fundingRate"]])

            manifest["symbols"].append({**u, "n_bars": len(rows),
                                        "first": rows[0][0], "last": rows[-1][0],
                                        "n_funding": len(fr)})
            print(f"  [{i}/{len(uni)}] {sym:12s} {len(rows):5d} bars "
                  f"{rows[0][0]}..{rows[-1][0]}  {len(fr)} funding", flush=True)
        except Exception as e:  # noqa: BLE001
            manifest["failed"].append({**u, "error": str(e)[:200]})
            print(f"  [{i}/{len(uni)}] {sym:12s} FAILED: {e}", flush=True)

    with (OUT / "manifest.json").open("w") as f:
        json.dump(manifest, f, indent=1)
    print(f"\nfetched {len(manifest['symbols'])}, failed {len(manifest['failed'])}")


if __name__ == "__main__":
    main()
