"""Fetch the perpetual-vs-spot basis panel (Binance, public keyless endpoints).

Reuses the pagination lessons of `applications/crypto_regime/fetch_data.py` and
`round3_fetch.py` (crypto-regime-dichotomy branch), in particular the funding-rate
endpoint's silent "most recent records" behaviour for an out-of-range startTime.

Universe rule, FIXED BEFORE THIS SCRIPT RAN (see the pre-registration §2):
    Binance USDT-margined PERPETUAL futures with
      * contractType == PERPETUAL, quoteAsset == USDT, status == TRADING
      * onboardDate <= 2020-12-31
      * a Binance SPOT <BASE>USDT pair with status == TRADING whose own first
        1d kline is <= 2020-12-31
      * base asset not a stablecoin / index / leveraged token
    ranked by perp quote volume summed over the SCREENING window only
    (2021-01-01 .. screening end); top 5 taken.  No PnL, no basis statistic and no
    stationarity statistic enters the ranking.

Series fetched per symbol, 1h bars, [2021-01-01, 2026-08-01) UTC:
    <SYM>_perp_1h.csv   fapi/v1/klines   (USDT-M perpetual)
    <SYM>_spot_1h.csv   api/v3/klines    (spot)
    <SYM>_funding.csv   fapi/v1/fundingRate (full history; cadence NOT assumed)
    <SYM>_fundinginfo.json  fapi/v1/fundingInfo entry, if the symbol has one

Output -> data/crypto_perpbasis/
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import pathlib
import time

import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "crypto_perpbasis"
OUT.mkdir(parents=True, exist_ok=True)

FAPI = "https://fapi.binance.com"
API = "https://api.binance.com"

START = dt.datetime(2021, 1, 1, tzinfo=dt.timezone.utc)
END = dt.datetime(2026, 8, 1, tzinfo=dt.timezone.utc)
START_MS = int(START.timestamp() * 1000)
END_MS = int(END.timestamp() * 1000)
ONBOARD_CUTOFF = dt.date(2020, 12, 31)
SCREEN_FRAC = 0.40
SCREEN_END_MS = START_MS + int(SCREEN_FRAC * (END_MS - START_MS))

# stablecoins / index products / leveraged tokens -- excluded by the universe rule
EXCLUDE_BASE = {"BUSD", "USDC", "TUSD", "FDUSD", "DAI", "USDP", "DEFI", "BTCDOM",
                "BLUEBIRD", "1000SHIB", "1000XEC", "1000BTTC", "1000LUNC"}

S = requests.Session()
S.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})


def _get(url, params, tries=5):
    for i in range(tries):
        r = S.get(url, params=params, timeout=45)
        if r.status_code == 200:
            return r.json()
        if r.status_code in (418, 429, 500, 502, 503, 504):
            time.sleep(2.0 * (i + 1))
            continue
        raise RuntimeError(f"{url} {r.status_code} {r.text[:200]}")
    raise RuntimeError(f"{url} failed after {tries} tries")


def klines(base_url: str, path: str, symbol: str, interval: str,
           start_ms: int, end_ms: int, limit: int = 1500) -> list[list]:
    out, cur = [], start_ms
    while cur < end_ms:
        batch = _get(f"{base_url}{path}",
                     {"symbol": symbol, "interval": interval,
                      "startTime": cur, "endTime": end_ms, "limit": limit})
        if not batch:
            break
        out.extend(batch)
        cur = batch[-1][6] + 1          # closeTime + 1ms
        if len(batch) < min(limit, 1000):   # spot caps at 1000 even if limit>1000
            break
        time.sleep(0.12)
    ded = {k[0]: k for k in out if start_ms <= k[0] < end_ms}
    return [ded[k] for k in sorted(ded)]


def funding(symbol: str, start_ms: int, end_ms: int) -> list[dict]:
    """Forward pagination with explicit windows (out-of-range startTime silently
    returns the MOST RECENT records -- documented in crypto_regime/fetch_data.py)."""
    out, cur = [], start_ms
    window = 180 * 86400_000
    while cur < end_ms:
        batch = _get(f"{FAPI}/fapi/v1/fundingRate",
                     {"symbol": symbol, "startTime": cur,
                      "endTime": min(cur + window, end_ms), "limit": 1000})
        if batch:
            out.extend(batch)
            cur = batch[-1]["fundingTime"] + 1
        else:
            cur += window
        time.sleep(0.12)
    ded = {r["fundingTime"]: r for r in out}
    return [ded[k] for k in sorted(ded)]


def universe() -> list[dict]:
    fx = _get(f"{FAPI}/fapi/v1/exchangeInfo", {})
    sx = _get(f"{API}/api/v3/exchangeInfo", {})
    spot = {s["symbol"]: s for s in sx["symbols"] if s["status"] == "TRADING"}
    cands = []
    for s in fx["symbols"]:
        if s.get("contractType") != "PERPETUAL" or s.get("quoteAsset") != "USDT":
            continue
        if s.get("status") != "TRADING":
            continue
        ob = s.get("onboardDate")
        if not ob:
            continue
        d = dt.datetime.fromtimestamp(ob / 1000, dt.timezone.utc).date()
        if d > ONBOARD_CUTOFF:
            continue
        base = s["baseAsset"]
        if base in EXCLUDE_BASE or s["symbol"] in EXCLUDE_BASE:
            continue
        if s["symbol"] not in spot:
            continue
        cands.append({"symbol": s["symbol"], "base": base,
                      "perp_onboard": d.isoformat()})
    return sorted(cands, key=lambda x: x["symbol"])


def screen_volume(sym: str) -> tuple[float, str]:
    """Perp quote volume over the screening window; also spot first-bar date."""
    kl = klines(FAPI, "/fapi/v1/klines", sym, "1d", START_MS, SCREEN_END_MS)
    vol = sum(float(k[7]) for k in kl)
    sp = klines(API, "/api/v3/klines", sym, "1d", 0, START_MS, limit=1000)
    first = (dt.datetime.fromtimestamp(sp[0][0] / 1000, dt.timezone.utc)
             .date().isoformat()) if sp else "9999-12-31"
    return vol, first


def write_klines(path: pathlib.Path, kl: list[list]) -> None:
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["open_time_ms", "open", "high", "low", "close", "volume",
                    "close_time_ms", "quote_volume", "n_trades"])
        for k in kl:
            w.writerow([k[0], k[1], k[2], k[3], k[4], k[5], k[6], k[7], k[8]])
    print(f"  wrote {path.name}: {len(kl)} bars")


def main():
    uni = universe()
    print(f"universe rule names {len(uni)} candidate symbols")
    scored = []
    for u in uni:
        try:
            vol, spot_first = screen_volume(u["symbol"])
        except Exception as e:                                   # noqa: BLE001
            print(f"  {u['symbol']}: skipped ({e})")
            continue
        ok = spot_first <= ONBOARD_CUTOFF.isoformat()
        scored.append({**u, "screen_quote_volume": vol,
                       "spot_first_bar": spot_first, "spot_ok": ok})
        print(f"  {u['symbol']:14s} vol={vol:.4g} spot_first={spot_first} ok={ok}")
    scored.sort(key=lambda x: -x["screen_quote_volume"])
    chosen = [x for x in scored if x["spot_ok"]][:5]
    print("\nCHOSEN:", [c["symbol"] for c in chosen])

    manifest = {"rule": __doc__.split("Universe rule")[1].split("Series fetched")[0],
                "start_utc": START.isoformat(), "end_utc": END.isoformat(),
                "screen_end_ms": SCREEN_END_MS,
                "screen_end_utc": dt.datetime.fromtimestamp(
                    SCREEN_END_MS / 1000, dt.timezone.utc).isoformat(),
                "fetched_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                "ranking": scored, "chosen": chosen, "series": []}

    try:
        finfo = {d["symbol"]: d for d in _get(f"{FAPI}/fapi/v1/fundingInfo", {})}
    except Exception as e:                                       # noqa: BLE001
        print(f"fundingInfo unavailable: {e}")
        finfo = {}

    for c in chosen:
        sym = c["symbol"]
        print(sym)
        pk = klines(FAPI, "/fapi/v1/klines", sym, "1h", START_MS, END_MS)
        sk = klines(API, "/api/v3/klines", sym, "1h", START_MS, END_MS, limit=1000)
        write_klines(OUT / f"{sym}_perp_1h.csv", pk)
        write_klines(OUT / f"{sym}_spot_1h.csv", sk)
        fr = funding(sym, START_MS - 86400_000, END_MS)
        with (OUT / f"{sym}_funding.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["funding_time_ms", "funding_time_utc", "funding_rate"])
            for row in fr:
                ts = dt.datetime.fromtimestamp(row["fundingTime"] / 1000,
                                               dt.timezone.utc)
                w.writerow([row["fundingTime"], ts.isoformat(), row["fundingRate"]])
        print(f"  wrote {sym}_funding.csv: {len(fr)} rows")
        with (OUT / f"{sym}_fundinginfo.json").open("w") as f:
            json.dump(finfo.get(sym, {}), f, indent=1)
        manifest["series"].append(
            {"symbol": sym, "n_perp_1h": len(pk), "n_spot_1h": len(sk),
             "n_funding": len(fr),
             "perp_first_ms": pk[0][0] if pk else None,
             "spot_first_ms": sk[0][0] if sk else None,
             "funding_first_utc": (dt.datetime.fromtimestamp(
                 fr[0]["fundingTime"] / 1000, dt.timezone.utc).isoformat()
                 if fr else None),
             "funding_info": finfo.get(sym, {})})

    with (OUT / "manifest.json").open("w") as f:
        json.dump(manifest, f, indent=1)
    print("\nmanifest written")


if __name__ == "__main__":
    main()
