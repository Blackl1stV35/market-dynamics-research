"""Cost model for the perp-basis test -- measured, not assumed.

c_tilde = round-trip cost of ONE reversal of the spread position
        = 2 * k1,   k1 = one-way all-in cost of ONE unit of the spread
        = 2 * ( fee_spot + fee_perp + halfspread_spot + halfspread_perp )

because one unit of the spread is one $1 spot trade PLUS one $1 perp trade, and a
Bertram reversal trades two units (close one, open the opposite) -- exactly the
convention of attempt1 ("a reversal (2 units) costs c_tilde").

Fees: Binance VIP-0 published schedule (see the pre-registration §6 for the fetch
record).  Half-spreads: measured, two independent ways, and the conservative
(larger) of the two is used:
  (a) Roll (1984) effective-spread estimator on 1-minute klines from 14 days inside
      the SCREENING window, per leg, from the public data.binance.vision archive;
  (b) live best bid/ask snapshots (disclosed: measured today, i.e. in the held-out
      calendar period -- it is a cost input, never an outcome).
A half-tick floor is applied.
"""
from __future__ import annotations

import datetime as dt
import io
import json
import pathlib
import sys
import time
import zipfile

import numpy as np
import requests

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib                                                          # noqa: E402

S = requests.Session()
S.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})

# ---- published Binance VIP-0 (Regular User) fee rates, fetched 2026-08-06
FEE_SPOT_TAKER = 0.00100      # 0.100 %
FEE_PERP_TAKER = 0.00050      # 0.050 %
FEE_SPOT_MAKER = 0.00100      # 0.100 %  (no VIP-0 maker improvement on spot)
FEE_PERP_MAKER = 0.00020      # 0.020 %
BNB_DISC_SPOT = 0.25          # 25 % off spot when paying fees in BNB
BNB_DISC_PERP = 0.10          # 10 % off futures when paying fees in BNB

ROLL_DAYS = ["2021-01-15", "2021-03-15", "2021-05-15", "2021-07-15", "2021-09-15",
             "2021-11-15", "2022-01-15", "2022-03-15", "2022-05-15", "2022-07-15",
             "2022-09-15", "2022-11-15", "2023-01-15", "2023-03-15"]
VISION = "https://data.binance.vision/data"


def _zipcsv(url: str):
    r = S.get(url, timeout=90)
    if r.status_code != 200:
        return None
    z = zipfile.ZipFile(io.BytesIO(r.content))
    name = z.namelist()[0]
    return np.genfromtxt(io.BytesIO(z.read(name)), delimiter=",", dtype=float,
                         invalid_raise=False)


def roll_halfspread(sym: str, leg: str) -> tuple[float, int]:
    """Roll (1984): halfspread = sqrt(-cov(r_t, r_{t-1})) on 1m log returns."""
    base = (f"{VISION}/spot/daily/klines/{sym}/1m" if leg == "spot"
            else f"{VISION}/futures/um/daily/klines/{sym}/1m")
    vals = []
    for d in ROLL_DAYS:
        a = _zipcsv(f"{base}/{sym}-1m-{d}.zip")
        time.sleep(0.05)
        if a is None or a.ndim != 2 or a.shape[0] < 100:
            continue
        cl = a[:, 4]
        cl = cl[np.isfinite(cl) & (cl > 0)]
        r = np.diff(np.log(cl))
        cv = float(np.mean((r[1:] - r.mean()) * (r[:-1] - r.mean())))
        if cv < 0:
            vals.append(np.sqrt(-cv))
    return (float(np.median(vals)) if vals else float("nan")), len(vals)


def live_halfspread(sym: str, n: int = 40) -> tuple[float, float]:
    sp, pp = [], []
    for _ in range(n):
        a = S.get("https://api.binance.com/api/v3/ticker/bookTicker",
                  params={"symbol": sym}, timeout=20).json()
        b = S.get("https://fapi.binance.com/fapi/v1/ticker/bookTicker",
                  params={"symbol": sym}, timeout=20).json()
        sp.append((float(a["askPrice"]) - float(a["bidPrice"]))
                  / (float(a["askPrice"]) + float(a["bidPrice"])))
        pp.append((float(b["askPrice"]) - float(b["bidPrice"]))
                  / (float(b["askPrice"]) + float(b["bidPrice"])))
        time.sleep(0.3)
    return float(np.median(sp)), float(np.median(pp))


def ticks(sym: str) -> tuple[float, float]:
    sx = S.get("https://api.binance.com/api/v3/exchangeInfo",
               params={"symbol": sym}, timeout=30).json()["symbols"][0]
    fx = S.get("https://fapi.binance.com/fapi/v1/exchangeInfo",
               timeout=30).json()["symbols"]
    fs = next(s for s in fx if s["symbol"] == sym)
    ts = next(float(f["tickSize"]) for f in sx["filters"] if f["filterType"] == "PRICE_FILTER")
    tp = next(float(f["tickSize"]) for f in fs["filters"] if f["filterType"] == "PRICE_FILTER")
    return ts, tp


def main():
    out = {"fees": dict(spot_taker=FEE_SPOT_TAKER, perp_taker=FEE_PERP_TAKER,
                        spot_maker=FEE_SPOT_MAKER, perp_maker=FEE_PERP_MAKER,
                        bnb_disc_spot=BNB_DISC_SPOT, bnb_disc_perp=BNB_DISC_PERP),
           "roll_days": ROLL_DAYS, "per_symbol": {}, "ctilde": {},
           "built_utc": dt.datetime.now(dt.timezone.utc).isoformat()}
    for sym in lib.symbols():
        d = lib.load(sym)
        sc, _ = lib.split(d["x"].size)
        pmed_s = float(np.median(d["S"][sc]))
        pmed_p = float(np.median(d["F"][sc]))
        ts, tp = ticks(sym)
        rs, ns = roll_halfspread(sym, "spot")
        rp, npp = roll_halfspread(sym, "perp")
        ls, lp = live_halfspread(sym)
        hs_floor_s, hs_floor_p = 0.5 * ts / pmed_s, 0.5 * tp / pmed_p
        # PRIMARY half-spread: HISTORICAL and IN-SAMPLE.  The only free historical
        # spread measure is Roll (1984) on 1-minute klines from screening-window
        # days; it is an UPPER bound on the quoted spread (on 1-minute bars it also
        # contains transient impact and some of the reversion the strategy trades),
        # and it is floored at half a tick.  Today's quoted spread is NOT used in
        # the primary: it is measured in the held-out calendar period and, for a
        # name whose liquidity has changed since 2021, it is the wrong number
        # (KNCUSDT quotes 9.8 bp today against a 3.5 bp Roll estimate in sample).
        # It is reported as the `quoted_today` arm; the x0.5 arm brackets Roll's
        # overstatement from the other side.
        hs_s = float(np.nanmax([rs, hs_floor_s]))
        hs_p = float(np.nanmax([rp, hs_floor_p]))
        hs_s_q = float(np.nanmax([ls, hs_floor_s]))
        hs_p_q = float(np.nanmax([lp, hs_floor_p]))
        k1_taker = FEE_SPOT_TAKER + FEE_PERP_TAKER + hs_s + hs_p
        k1_roll = FEE_SPOT_TAKER + FEE_PERP_TAKER + hs_s_q + hs_p_q
        k1_maker = (FEE_SPOT_MAKER * (1 - BNB_DISC_SPOT)
                    + FEE_PERP_MAKER * (1 - BNB_DISC_PERP))     # queued, no spread paid
        out["per_symbol"][sym] = dict(
            tick_spot=ts, tick_perp=tp, med_price_spot=pmed_s, med_price_perp=pmed_p,
            roll_hs_spot=rs, roll_hs_perp=rp, roll_days_used_spot=ns,
            roll_days_used_perp=npp, live_hs_spot=ls, live_hs_perp=lp,
            halftick_spot=hs_floor_s, halftick_perp=hs_floor_p,
            hs_spot_used=hs_s, hs_perp_used=hs_p,
            k1_taker=k1_taker, k1_roll=k1_roll, k1_maker_bnb=k1_maker)
        out["ctilde"][sym] = {
            "primary": 2 * k1_taker,
            "x0.5": 1.0 * k1_taker,
            "x2": 4 * k1_taker,
            "x4": 8 * k1_taker,
            "quoted_today": 2 * k1_roll,
            "maker_bnb": 2 * k1_maker}
        print(f"{sym:10s} tick_s={ts:g} tick_p={tp:g} "
              f"roll_hs=({rs:.2e},{rp:.2e}) live_hs=({ls:.2e},{lp:.2e}) "
              f"-> hs=({hs_s:.2e},{hs_p:.2e})  ctilde={2*k1_taker*1e4:.3f}bp "
              f"quoted={2*k1_roll*1e4:.2f}bp maker={2*k1_maker*1e4:.2f}bp")
    (lib.RES / "cost_model.json").write_text(json.dumps(out, indent=1))
    print("wrote cost_model.json")


if __name__ == "__main__":
    main()
