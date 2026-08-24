"""
N1-N5: THE DECISIVE COMPARISON -- the call spread's model-free band against what
a real market actually charges to trade a real call spread.

Round 2's headline "33x" compared the model-free band of a forward-start CALL
against the quoted bid-ask of a single listed VANILLA.  It said in its own
section 3.1 that this is a lower bound, because a desk quotes an exotic wider
than a listed option.  It is also, for THIS round's structure, the wrong family:
the structure now traded is a call SPREAD, and a call spread is a two-leg
instrument whose real market is wider than a vanilla's -- both because legging it
crosses two spreads, and because the exchange's own listed strategy book quotes
it as its own instrument.

So the benchmark has to be rebuilt, and it is rebuilt in THREE forms, all from
real quotes pulled at the same instant, and all reported side by side rather
than the most flattering one being chosen:

  (a) ONE VANILLA  -- round 2's own benchmark, carried forward unchanged purely
      so this round's number is comparable to its number.  It is the wrong
      benchmark for a spread and is labelled as such.
  (b) LEGGED       -- the sum of the two vanilla legs' quoted spreads at the
      structure's OWN strikes.  This is what it costs to put on a call spread
      by crossing both legs, which is what a desk without access to the combo
      book actually pays.
  (c) LISTED COMBO -- Deribit's own listed vertical call spread
      `BTC-CS-<expiry>-<K1>_<K2>`, which has a real order book and a real quoted
      bid-ask of its own.  This is the tightest honest benchmark that exists and
      it is the one the verdict is written against.

N3 measures the one thing that could make (c) unfair in the theory's favour: the
listed combo's cap width in units of its own leg standard deviation, i.e. which
`m` it actually is.  A listed 78k/88k spread is a ~1-sigma cap, not a 4-sigma
one, so the like-for-like row is m ~ 1, not m = 4, and both are reported.
"""
import json
import os
import re
import sys
from datetime import date, datetime, timezone

import numpy as np

from p19e_deribit import DATA, RES, dump_log, log, parse_name
from p19e_slices import build_slice
from p19f_shortchain import (BTC_SEL2, ETH_SEL2, SPX_FS, discretise,
                             fit_slices_cached, leg_sigma, spread_stats,
                             volmatched_strike)

CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"
MS = [float(x) for x in (sys.argv[2].split(",") if len(sys.argv) > 2
                         else ["inf", "4", "3", "2", "1.5", "1"])]

COMBO = re.compile(r"^([A-Z]+)-([A-Z]+)-(.+)$")


def load_r6(ccy):
    with open(os.path.join(DATA, f"{ccy}_book_summary_options_r6.json")) as f:
        raw = json.load(f)
    rows = []
    for r in raw["result"]:
        p = parse_name(r["instrument_name"])
        if p is None:
            continue
        rows.append(dict(name=r["instrument_name"], expiry=p["expiry"],
                         K=p["K"], cp=p["cp"], bid=r.get("bid_price"),
                         ask=r.get("ask_price"), mark=r.get("mark_price"),
                         mid=r.get("mid_price"), mark_iv=r.get("mark_iv"),
                         fut=r.get("underlying_price"),
                         spot=r.get("estimated_delivery_price"),
                         oi=r.get("open_interest") or 0.0,
                         vol=r.get("volume") or 0.0))
    asof = datetime.fromisoformat(raw["pulled_utc"]).astimezone(timezone.utc)
    return rows, asof, raw["pulled_utc"]


def load_combos(ccy):
    with open(os.path.join(DATA, f"{ccy}_book_summary_option_combos.json")) as f:
        raw = json.load(f)
    return raw["result"], raw["pulled_utc"]


MONTHS = dict(JAN=1, FEB=2, MAR=3, APR=4, MAY=5, JUN=6,
              JUL=7, AUG=8, SEP=9, OCT=10, NOV=11, DEC=12)


def parse_vertical(name):
    """BTC-CS-25SEP26-78000_88000 -> (kind, expiry, K1, K2).  None if not a
    single-expiry two-strike vertical (CS = call spread, PS = put spread)."""
    m = re.match(r"^([A-Z]+)-(CS|PS)-(\d{1,2})([A-Z]{3})(\d{2})-"
                 r"(\d+(?:\.\d+)?)_(\d+(?:\.\d+)?)$", name)
    if not m:
        return None
    ccy, kind, dd, mon, yy, k1, k2 = m.groups()
    return dict(ccy=ccy, kind=kind,
                expiry=date(2000 + int(yy), MONTHS[mon], int(dd)),
                K1=float(k1), K2=float(k2))


rows_r6, asof6, stamp6 = load_r6(CCY)
combos, cstamp = load_combos(CCY)
with open(os.path.join(DATA, f"{CCY}_index_r6.json")) as f:
    S6 = float(json.load(f)["result"]["index_price"])

log(f"N1  {CCY.upper()} -- the real listed OPTION-COMBO book, "
    f"pulled {cstamp[:19]}Z, spot index {S6:,.2f}")
log(f"    {len(combos)} listed option combos; the verticals (CS = call spread, "
    f"PS = put spread) are the ones with a real two-leg market")
log("")

# quotes of the same-instant vanilla chain, keyed by (expiry, K, cp)
q = {(r["expiry"], r["K"], r["cp"]): r for r in rows_r6}
fut_of = {}
for r in rows_r6:
    if r["fut"]:
        fut_of.setdefault(r["expiry"], r["fut"])

log(f"    {'instrument':34} {'bid':>9} {'ask':>9} {'mid':>9} "
    f"{'spr/spot':>9} {'spr/mid':>9} {'legged spr/spot':>16} {'combo/legged':>13}")
VERT = []
for c in combos:
    p = parse_vertical(c["instrument_name"])
    if p is None:
        continue
    bid, ask = c.get("bid_price"), c.get("ask_price")
    if bid is None or ask is None:
        continue
    mid = 0.5 * (bid + ask)
    spr = ask - bid
    cp = "C" if p["kind"] == "CS" else "P"
    l1 = q.get((p["expiry"], p["K1"], cp))
    l2 = q.get((p["expiry"], p["K2"], cp))
    legged = None
    if l1 and l2 and None not in (l1["bid"], l1["ask"], l2["bid"], l2["ask"]):
        legged = (l1["ask"] - l1["bid"]) + (l2["ask"] - l2["bid"])
    row = dict(name=c["instrument_name"], kind=p["kind"], expiry=str(p["expiry"]),
               K1=p["K1"], K2=p["K2"], bid=bid, ask=ask, mid=mid, spread=spr,
               spread_frac_spot=spr, rel_spread=spr / abs(mid) if mid else None,
               legged_frac_spot=legged, volume=c.get("volume"))
    VERT.append(row)
    log(f"    {c['instrument_name']:34} {bid:9.4f} {ask:9.4f} {mid:9.4f} "
        f"{100*spr:8.4f}% {100*spr/abs(mid):8.2f}% "
        f"{('%.4f%%' % (100*legged)) if legged else 'n/a':>16} "
        f"{('%.2fx' % (spr/legged)) if legged else 'n/a':>13}")

log("")
log("    NOTE ON UNITS.  Deribit quotes options in BTC with contract size 1 BTC,")
log("    and round 1's convention S1 established `price_USD = price_BTC x spot`.")
log("    So a combo spread of 0.0014 BTC is 0.0014 x spot USD on 1 BTC of")
log("    notional, i.e. exactly 0.14% OF SPOT -- the BTC-denominated quote IS")
log("    the fraction-of-notional number, with no conversion.")

# --------------------------------------------------------------- N2 / N3
CS = [r for r in VERT if r["kind"] == "CS"]
PS = [r for r in VERT if r["kind"] == "PS"]
log("")
log("N2  what a two-leg vertical costs against a single vanilla, on the SAME chain")
sl_ref = None
for r in VERT:
    e = date(*[int(x) for x in r["expiry"].split("-")])
    F = fut_of.get(e)
    if F is None:
        continue
    T = (e - asof6.date()).days / 365.0
    # the two legs' own quoted spreads, and the nearest vanilla's, at this expiry
    cands = [x for x in rows_r6 if x["expiry"] == e and x["bid"] and x["ask"]
             and 0.85 <= x["K"] / F <= 1.15]
    if not cands:
        continue
    med_v = float(np.median([x["ask"] - x["bid"] for x in cands]))
    r["vanilla_median_spread"] = med_v
    r["ratio_vs_vanilla"] = r["spread_frac_spot"] / med_v
    r["days"] = (e - asof6.date()).days
    r["F"] = F

log(f"    {'instrument':34} {'days':>5} {'combo spr':>10} {'median vanilla':>15} "
    f"{'combo/vanilla':>14} {'legged/vanilla':>15}")
for r in VERT:
    if "ratio_vs_vanilla" not in r:
        continue
    lg = (r["legged_frac_spot"] / r["vanilla_median_spread"]
          if r["legged_frac_spot"] else float("nan"))
    log(f"    {r['name']:34} {r['days']:5d} {100*r['spread_frac_spot']:9.4f}% "
        f"{100*r['vanilla_median_spread']:14.4f}% {r['ratio_vs_vanilla']:13.2f}x "
        f"{lg:14.2f}x")

log("")
log("N3  WHICH `m` IS A LISTED CALL SPREAD?  -- the cap width of each listed")
log("    vertical in units of ITS OWN leg standard deviation, so the comparison")
log("    can be made at matched cap width and not only at round 3's m = 4.")
log(f"    {'instrument':34} {'F':>10} {'K1/F':>7} {'K2/F':>7} {'atm iv':>8} "
    f"{'sigma_T':>9} {'(K2-K1)/K1':>11} {'= m sigma':>10}")
for r in VERT:
    if "F" not in r:
        continue
    e = date(*[int(x) for x in r["expiry"].split("-")])
    T = max(r["days"], 1) / 365.0
    cp = "C" if r["kind"] == "CS" else "P"
    ivs = [x["mark_iv"] for x in rows_r6 if x["expiry"] == e and x["mark_iv"]
           and abs(x["K"] / r["F"] - 1.0) < 0.04]
    iv = float(np.median(ivs)) / 100.0 if ivs else float("nan")
    sT = iv * np.sqrt(T)
    m_eq = (r["K2"] - r["K1"]) / r["K1"] / sT
    r["m_equiv"] = float(m_eq)
    r["sigma_T"] = float(sT)
    r["atm_iv"] = float(iv)
    log(f"    {r['name']:34} {r['F']:10.1f} {r['K1']/r['F']:7.4f} "
        f"{r['K2']/r['F']:7.4f} {100*iv:7.1f}% {100*sT:8.2f}% "
        f"{100*(r['K2']-r['K1'])/r['K1']:10.2f}% {m_eq:10.2f}")

with open(os.path.join(RES, f"spread_market_{CCY}.json"), "w") as f:
    json.dump(dict(ccy=CCY, spot=S6, pulled=cstamp, verticals=VERT), f,
              indent=1, default=float)
log("")
log(f"    -> results_crypto/spread_market_{CCY}.json")
dump_log(f"spread_market_{CCY}_log.txt")
