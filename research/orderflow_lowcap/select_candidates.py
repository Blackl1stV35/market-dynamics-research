"""Step 1 of the low-cap order-flow scoping gate: pick candidate Binance USDT-M
perpetual pairs that are (a) an order of magnitude smaller than BTC/ETH, (b) old
enough to have 2+ years of free 1-minute history on data.binance.vision, and
(c) still cheap enough to trade that a 1-5 bp effect is not automatically dead.

All three screens use LIVE public endpoints, keyless:
    GET https://fapi.binance.com/fapi/v1/exchangeInfo    (onboardDate, tickSize)
    GET https://fapi.binance.com/fapi/v1/ticker/24hr     (24h quote volume)
    GET https://fapi.binance.com/fapi/v1/ticker/bookTicker (best bid/ask, all syms)
    HEAD https://data.binance.vision/.../{SYM}-1m-YYYY-MM.zip  (archive presence)

The spread screen takes NSNAP snapshots of the whole-market bookTicker so the
reported spread is an average of real observed top-of-book, not an assumption.

Output: results/candidates.json
"""
from __future__ import annotations

import json
import pathlib
import time

import numpy as np
import requests

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "results"
OUT.mkdir(parents=True, exist_ok=True)

FAPI = "https://fapi.binance.com"
VISION = "https://data.binance.vision/data/futures/um/monthly/klines"

NSNAP = 8          # bookTicker snapshots
SNAP_GAP = 12.0    # seconds between snapshots

# Months the momentum-band test would use (24 months back from 2026-07).
WINDOW = [(y, m) for y in (2024, 2025, 2026) for m in range(1, 13)]
WINDOW = [ym for ym in WINDOW if (2024, 8) <= ym <= (2026, 7)]


def get(path: str, **params):
    r = requests.get(FAPI + path, params=params, timeout=30)
    r.raise_for_status()
    return r.json()


def main() -> None:
    info = get("/fapi/v1/exchangeInfo")
    tick = {}
    onboard = {}
    for s in info["symbols"]:
        if s.get("contractType") != "PERPETUAL" or s.get("quoteAsset") != "USDT":
            continue
        if s.get("status") != "TRADING":
            continue
        ts = None
        for f in s["filters"]:
            if f["filterType"] == "PRICE_FILTER":
                ts = float(f["tickSize"])
        tick[s["symbol"]] = ts
        onboard[s["symbol"]] = int(s.get("onboardDate", 0))

    t24 = {d["symbol"]: d for d in get("/fapi/v1/ticker/24hr")
           if d["symbol"] in tick}

    # ---- observed top-of-book spread, averaged over NSNAP snapshots ---------
    acc: dict[str, list[float]] = {}
    for i in range(NSNAP):
        bt = get("/fapi/v1/ticker/bookTicker")
        for d in bt:
            sym = d["symbol"]
            if sym not in tick:
                continue
            bid, ask = float(d["bidPrice"]), float(d["askPrice"])
            if bid > 0 and ask > bid:
                acc.setdefault(sym, []).append(2e4 * (ask - bid) / (ask + bid))
        if i < NSNAP - 1:
            time.sleep(SNAP_GAP)

    rows = []
    now_ms = time.time() * 1000
    for sym, d in t24.items():
        px = float(d["lastPrice"])
        if px <= 0 or sym not in acc:
            continue
        sp = np.array(acc[sym])
        rows.append(dict(
            symbol=sym,
            quote_vol_24h_usd=float(d["quoteVolume"]),
            last_price=px,
            tick_bp=1e4 * tick[sym] / px if tick[sym] else None,
            spread_bp_mean=float(sp.mean()),
            spread_bp_median=float(np.median(sp)),
            n_snap=int(sp.size),
            years_listed=float((now_ms - onboard[sym]) / (365.25 * 864e5)),
        ))
    rows.sort(key=lambda r: -r["quote_vol_24h_usd"])

    btc = next(r for r in rows if r["symbol"] == "BTCUSDT")
    eth = next(r for r in rows if r["symbol"] == "ETHUSDT")
    ref_vol = min(btc["quote_vol_24h_usd"], eth["quote_vol_24h_usd"])

    # ---- screens -----------------------------------------------------------
    # Perp taker fee is 0.05% per side at VIP0 without BNB discount => 10 bp
    # round trip in fees alone; a round trip also pays one full spread.
    FEE_RT_BP = 10.0
    for r in rows:
        r["vol_ratio_vs_smaller_of_btc_eth"] = r["quote_vol_24h_usd"] / ref_vol
        r["cost_rt_bp"] = FEE_RT_BP + r["spread_bp_mean"]
        r["pass_size"] = r["vol_ratio_vs_smaller_of_btc_eth"] <= 0.1
        r["pass_age"] = r["years_listed"] >= 2.0
        r["pass_cost"] = r["cost_rt_bp"] <= 20.0

    cands = [r for r in rows if r["pass_size"] and r["pass_age"] and r["pass_cost"]]

    # ---- archive availability for the exact months we would use ------------
    def archive_ok(sym: str) -> tuple[bool, int]:
        n = 0
        for y, m in WINDOW:
            u = f"{VISION}/{sym}/1m/{sym}-1m-{y}-{m:02d}.zip"
            try:
                if requests.head(u, timeout=20).status_code == 200:
                    n += 1
            except Exception:
                pass
        return n == len(WINDOW), n

    for r in cands[:40] + [btc, eth]:
        ok, n = archive_ok(r["symbol"])
        r["archive_full"], r["archive_months"] = ok, n

    json.dump(dict(window=[f"{y}-{m:02d}" for y, m in WINDOW],
                   fee_rt_bp=FEE_RT_BP, ref_vol_usd=ref_vol,
                   all_rows=rows, candidates=cands),
              open(OUT / "candidates.json", "w"), indent=1)

    hdr = f"{'symbol':<12}{'24h $vol':>14}{'vs BTC/ETH':>12}{'spr bp':>9}{'tick bp':>9}{'yrs':>6}{'RT bp':>8}{'arch':>6}"
    print(hdr)
    for r in [btc, eth] + cands[:40]:
        print(f"{r['symbol']:<12}{r['quote_vol_24h_usd']:>14,.0f}"
              f"{r['vol_ratio_vs_smaller_of_btc_eth']:>12.4f}"
              f"{r['spread_bp_mean']:>9.2f}"
              f"{(r['tick_bp'] or float('nan')):>9.2f}"
              f"{r['years_listed']:>6.1f}{r['cost_rt_bp']:>8.2f}"
              f"{r.get('archive_months', -1):>6d}")


if __name__ == "__main__":
    main()
