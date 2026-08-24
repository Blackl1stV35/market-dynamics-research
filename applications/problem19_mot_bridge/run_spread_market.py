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

# --------------------------------------------------------------- N4
BPATH = os.path.join(RES, f"spread_bound_{CCY}.json")
if not os.path.exists(BPATH):
    log("")
    log(f"    (run_spread_bound.py has not been run for {CCY}; N4/N5 skipped)")
    with open(os.path.join(RES, f"spread_market_{CCY}.json"), "w") as f:
        json.dump(dict(ccy=CCY, spot=S6, pulled=cstamp, verticals=VERT), f,
                  indent=1, default=float)
    dump_log(f"spread_market_{CCY}_log.txt")
    raise SystemExit(0)

with open(BPATH) as f:
    BD = json.load(f)
NREF = max(r["n"] for r in BD["rows"])
band = {r["m"]: r for r in BD["rows"] if r["n"] == NREF}
k1, sig_leg, FW, FE = BD["k1"], BD["sigma_leg"], BD["F"][1], BD["F"][2]
E1 = SELE = None
SEL = BTC_SEL2 if CCY == "btc" else ETH_SEL2
E2 = SEL[1]

log("")
log("N4  THE LEGGED BENCHMARK, at the structure's OWN strikes, out of the real")
log(f"    {E2} chain (round 2's own T_2 expiry) at the SAME instant as the")
log("    combo quotes.  A forward-start call spread is not listed anywhere; the")
log("    honest legged proxy is the two vanilla calls at k1 x F(T_1) and")
log("    k2 x F(T_1), which is the strike ladder a desk would warehouse.")

chain2 = [r for r in rows_r6 if r["expiry"] == E2 and r["cp"] == "C"
          and r["bid"] is not None and r["ask"] is not None and r["bid"] > 0]
F2_live = fut_of.get(E2, FE)
allK = sorted({r["K"] for r in chain2})
byK = {r["K"]: r for r in chain2}
_w2 = [r for r in rows_r6 if r["expiry"] == E2 and r["bid"] and r["ask"]
       and 0.85 <= r["K"] / F2_live <= 1.15]
med2 = float(np.median([r["ask"] - r["bid"] for r in _w2]))
med2_rel = float(np.median([(r["ask"] - r["bid"]) / (0.5 * (r["ask"] + r["bid"]))
                            for r in _w2]))
log(f"    {E2} chain: {len(chain2)} two-sided call quotes, strikes "
    f"{min(allK):,.0f} .. {max(allK):,.0f}, F = {F2_live:,.1f}")
log(f"    its own median quoted vanilla spread today = {100*med2:.4f}% of spot "
    f"/ {100*med2_rel:.2f}% of premium ({len(_w2)} OTM quotes in "
    f"kappa in [0.85, 1.15])")
log("")
log("    ** A BENCHMARK-DRIFT WARNING, AND IT IS LARGE. ** Round 2 measured the")
log(f"    median spread on this SAME expiry at 0.1000% of spot / 2.53% of premium")
log(f"    on 2026-08-23.  One day later it is {100*med2:.4f}% / {100*med2_rel:.2f}%.")
log("    So a ratio computed against round 2's frozen 0.1000% is NOT comparable")
log("    with one computed against today's book: the denominator moved by")
log(f"    {med2/0.001:.2f}x overnight, which is larger than the entire effect this")
log("    round is trying to measure.  EVERY comparison in N5 that is used to")
log("    draw a conclusion is therefore made at ONE instant, with the naked call")
log("    and the call spread sharing the same denominator.")
log("")


def nearest(K):
    if not allK:
        return None
    return byK[min(allK, key=lambda x: abs(x - K))]


log(f"    {'m':>6} {'K1 target':>11} {'K1 used':>10} {'spr1':>9} "
    f"{'K2 target':>11} {'K2 used':>10} {'spr2':>9} {'legged':>9} {'/vanilla':>9}")
LEG = {}
K1t = k1 * FW
q1 = nearest(K1t)
for m in MS:
    if not np.isfinite(m):
        LEG[m] = dict(legged=q1["ask"] - q1["bid"] if q1 else None,
                      note="naked call: ONE leg only")
        log(f"    {'inf':>6} {K1t:11,.0f} {q1['K']:10,.0f} "
            f"{100*(q1['ask']-q1['bid']):8.4f}% {'-':>11} {'-':>10} {'-':>9} "
            f"{100*(q1['ask']-q1['bid']):8.4f}% "
            f"{(q1['ask']-q1['bid'])/med2:8.2f}x")
        continue
    K2t = (k1 + m * sig_leg) * FW
    q2 = nearest(K2t)
    if q1 is None or q2 is None:
        LEG[m] = dict(legged=None)
        continue
    lg = (q1["ask"] - q1["bid"]) + (q2["ask"] - q2["bid"])
    LEG[m] = dict(K1_target=K1t, K1_used=q1["K"], spr1=q1["ask"] - q1["bid"],
                  K2_target=K2t, K2_used=q2["K"], spr2=q2["ask"] - q2["bid"],
                  legged=lg)
    log(f"    {m:6.1f} {K1t:11,.0f} {q1['K']:10,.0f} "
        f"{100*(q1['ask']-q1['bid']):8.4f}% {K2t:11,.0f} {q2['K']:10,.0f} "
        f"{100*(q2['ask']-q2['bid']):8.4f}% {100*lg:8.4f}% {lg/med2:8.2f}x")

log("")
log("    A WARNING THIS TABLE CARRIES.  At m = 4 the upper strike lands near")
log(f"    {(k1+4*sig_leg)*FW:,.0f}, far out of the money.  Deep-OTM crypto calls")
log("    are quoted at the exchange's minimum tick, so their ABSOLUTE spread is")
log("    small while their relative spread is enormous.  The legged benchmark is")
log("    therefore FLATTERING to wide caps in absolute terms and punishing in")
log("    relative terms; both columns are reported in N5 for that reason.")

# --------------------------------------------------------------- N5
CSrow = None
for r in VERT:
    if r["kind"] == "CS" and "m_equiv" in r:
        CSrow = r
        break

log("")
log("N5  THE DECISIVE COMPARISON -- the model-free band as a multiple of what a")
log("    real market charges, in three benchmarks, all real quotes, none chosen")
log("    after the fact.")
log("")
log("    All FOUR right-hand columns are same-instant (2026-08-24 book).  The")
log("    `r2 vanilla` column, against round 2's frozen 2026-08-23 quote, is")
log("    printed FIRST and for continuity ONLY -- it is not comparable and is")
log("    not used in any conclusion.")
log("")
log(f"    {'structure':22} {'band':>9} {'w/mid':>7} | {'[r2 van]':>9} | "
    f"{'/vanilla':>9} {'/legged':>9} {'/listed CS':>11} | {'rel/vanilla':>12} "
    f"{'rel/CS':>8}")
med_r2 = BD["vanilla"]["median_spread_frac_spot"]
rel_r2 = BD["vanilla"]["median_rel_spread"]
N5 = {}
for m in MS:
    r = band.get(m)
    if r is None:
        continue
    lg = LEG.get(m, {}).get("legged")
    nm = "naked call" if not np.isfinite(m) else f"call spread m = {m:g}"
    row = dict(m=m, width=r["width"], wom=r["wom"],
               over_vanilla_r2=r["width"] / med_r2,
               over_vanilla_today=r["width"] / med2,
               over_legged=(r["width"] / lg) if lg else None,
               over_listed_cs=(r["width"] / CSrow["spread_frac_spot"]
                               if CSrow else None),
               rel_over_vanilla_today=r["wom"] / med2_rel,
               rel_over_listed_cs=(r["wom"] / CSrow["rel_spread"]
                                   if CSrow else None))
    N5[str(m)] = row
    log(f"    {nm:22} {100*r['width']:8.4f}% {r['wom']:7.3f} | "
        f"{row['over_vanilla_r2']:8.1f}x | {row['over_vanilla_today']:8.1f}x "
        f"{(('%8.1fx' % row['over_legged']) if lg else '     n/a'):>9} "
        f"{(('%10.1fx' % row['over_listed_cs']) if CSrow else '       n/a'):>11} | "
        f"{row['rel_over_vanilla_today']:11.1f}x "
        f"{(('%6.1fx' % row['rel_over_listed_cs']) if CSrow else '    n/a'):>7}")

if CSrow:
    log("")
    log(f"    benchmarks used:  vanilla median (round 2's, 2026-08-23 {E2} chain) "
        f"= {100*med_r2:.4f}% of spot / {100*rel_r2:.2f}% of premium")
    log(f"                      listed call spread {CSrow['name']} "
        f"= {100*CSrow['spread_frac_spot']:.4f}% of spot / "
        f"{100*CSrow['rel_spread']:.2f}% of premium, cap width "
        f"m = {CSrow['m_equiv']:.2f} sigma")
    mm = min((m for m in MS if np.isfinite(m)),
             key=lambda m: abs(m - CSrow["m_equiv"]))
    r = band.get(mm)
    if r:
        log("")
        log(f"    THE MATCHED-CAP ROW.  The listed spread's cap is "
            f"{CSrow['m_equiv']:.2f} sigma wide, so the like-for-like model-free")
        log(f"    row is m = {mm:g}, NOT round 3's headline m = 4:")
        log(f"      band {100*r['width']:.4f}% of notional  = "
            f"{r['width']/CSrow['spread_frac_spot']:.1f}x the listed spread's own "
            f"quoted bid-ask")
        log(f"      w/mid {r['wom']:.3f}                    = "
            f"{r['wom']/CSrow['rel_spread']:.1f}x its own relative spread")

with open(os.path.join(RES, f"spread_market_{CCY}.json"), "w") as f:
    json.dump(dict(ccy=CCY, spot=S6, pulled=cstamp, verticals=VERT,
                   legged=LEG, decisive=N5, n_bound=NREF,
                   listed_cs=CSrow, chain2_median_spread=med2,
                   chain2_median_rel_spread=med2_rel,
                   r2_median_spread=med_r2, r2_median_rel_spread=rel_r2), f,
              indent=1, default=float)
log("")
log(f"    -> results_crypto/spread_market_{CCY}.json")
dump_log(f"spread_market_{CCY}_log.txt")
