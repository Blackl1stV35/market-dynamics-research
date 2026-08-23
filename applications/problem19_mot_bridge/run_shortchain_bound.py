"""
S1: the CURRENT-DATE model-free band for the 2-leg (single forward-start) BTC
structure, side by side with (a) the SPX 2-leg precedent and (b) round 1's own
4-leg BTC cliquet -- and against what the REAL market charges to trade a vanilla
at the same maturity.

  B0  maturity selection, the leg's own volatility, and the vol-matched strike
  B1  grid convergence of the band (the round-2 warning: never read one grid)
  B2  the band across strikes, in leg-sigma units
  B3  the three-way comparison table: SPX 2-leg / BTC 2-leg / BTC 4-leg
  B4  the real quoted bid-ask at the same maturity -- the practical question
  B5  the one-leg capped/floored cliquet, for continuity with round 1 section 7
"""
import json
import os
import sys
from datetime import date

import numpy as np

from p19b_svi import bs76
from p19e_deribit import RES, dump_log, load_chain, log, spot_index
from p19e_slices import build_slice, fit_slice
from p19f_shortchain import (BTC_CLIQ4, BTC_SEL2, SPX_CLIQ4, SPX_FS,
                             discretise, fit_slices_cached, fs_call,
                             fs_capfloor, leg_sigma, spread_stats,
                             two_leg_band, volmatched_strike)

CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"
NFINAL = int(sys.argv[2]) if len(sys.argv) > 2 else 256

rows, asof, stamp = load_chain(CCY)
S = spot_index(CCY)
today = asof.date()
SEL = BTC_SEL2                     # ETH's Deribit calendar carries the same dates
slices = fit_slices_cached(rows, SEL, S, today, stamp, CCY, RES)
thetas = [sl["svi"]["theta"] for sl in slices]
F = [S] + [sl["F"] for sl in slices]
T = [sl["T"] for sl in slices]
atm = [sl["svi"]["atm_iv"] for sl in slices]

out = dict(ccy=CCY, asof=stamp, spot=S, sel=[str(e) for e in SEL])

# ------------------------------------------------------------------ B0
log(f"B0  {CCY.upper()} 2-leg forward-start structure  (chain pulled {stamp}, spot {S:,.2f})")
log("")
log(f"    {'#':>2} {'expiry':>12} {'dte':>4} {'T(yr)':>8} {'F':>12} {'D':>9} "
    f"{'ATM iv':>8} {'nq':>4} {'parity bp':>10}")
for i, sl in enumerate(slices):
    log(f"    {i+1:2d} {sl['expiry']:>12} {sl['dte']:4d} {sl['T']:8.4f} {sl['F']:12,.1f} "
        f"{sl['D']:9.5f} {100*sl['svi']['atm_iv']:7.2f}% {sl['svi']['n_quotes']:4d} "
        f"{sl['parity_rms_bp']:10.2f}")

# forward vol of the LEG, from the ATM total-variance term structure
w1, w2 = atm[0] ** 2 * T[0], atm[1] ** 2 * T[1]
fwd_vol = float(np.sqrt(max(w2 - w1, 1e-12) / (T[1] - T[0])))
sig = leg_sigma(T[0], T[1], fwd_vol)
sig_spx = leg_sigma(SPX_FS["T1"], SPX_FS["T2"], SPX_FS["fwd_vol"])
kVM, zSPX = volmatched_strike(SPX_FS["k"], T1=T[0], T2=T[1], fwd_vol=fwd_vol)
log("")
log(f"    leg = {SEL[0]} -> {SEL[1]},  {slices[1]['dte']-slices[0]['dte']} days")
log(f"    leg forward vol {100*fwd_vol:.2f}%  ->  leg sigma {100*sig:.2f}% of notional")
log(f"    SPX (round 1 leg 2, 27d->55d): fwd vol {100*SPX_FS['fwd_vol']:.2f}%, "
    f"leg sigma {100*sig_spx:.2f}%   ->  ratio {sig/sig_spx:.3f}x")
log(f"    SPX strike k = {SPX_FS['k']:.4f}  is  z = {zSPX:+.4f} leg sigmas from the money")
log(f"    the VOL-MATCHED {CCY.upper()} strike at the same z is  k_VM = {kVM:.4f}")
out["B0"] = dict(fwd_vol=fwd_vol, leg_sigma=sig, spx_leg_sigma=sig_spx,
                 z_spx=zSPX, k_vm=kVM, T=T, F=F, atm=atm,
                 slices=[{k: v for k, v in sl.items() if k != "quotes"} for sl in slices])

# ------------------------------------------------------------------ B1
log("")
log("B1  grid convergence of the band (vol-matched strike).  Round 2's warning:")
log("    a single grid size looks converged when it is not.  Sweep, always.")
log(f"    {'n':>5} {'sup':>12} {'inf':>12} {'width':>12} {'mid':>12} {'w/mid':>9} "
    f"{'d sup':>10} {'d inf':>10}")
conv, prev = [], None
DISC = {}
# n = 384 was attempted and abandoned after ~15 minutes without completing --
# recorded in the audit, exactly as round 1 recorded its own abandoned n = 400.
# `fast` re-runs only the headline grid; the published sweep is the full one.
SWEEP = (NFINAL,) if "fast" in sys.argv else (32, 64, 128, 192, 256, 320)
for n in SWEEP:
    DISC[n] = discretise(thetas, n)
    b = two_leg_band(thetas, F, fs_call(F, 2, kVM), n, disc=DISC[n])
    ds = "" if prev is None else f"{b['sup']-prev['sup']:+10.2e}"
    di = "" if prev is None else f"{b['inf']-prev['inf']:+10.2e}"
    log(f"    {b['n']:5d} {b['sup']:12.8f} {b['inf']:12.8f} {b['width']:12.8f} "
        f"{b['mid']:12.8f} {b['width_over_mid']:8.3f}x {ds:>10} {di:>10}")
    conv.append({k: b[k] for k in ("n", "sup", "inf", "width", "mid", "width_over_mid")})
    prev = b
out["B1"] = conv

# ------------------------------------------------------------------ B2
log("")
log(f"B2  the band across strikes, n = {NFINAL}.  `z` = (k-1)/sigma_leg, so the SPX")
log("    comparison point is z = {:+.3f} whatever the underlying's volatility.".format(zSPX))
log(f"    {'k':>8} {'z':>7} {'sup':>12} {'inf':>12} {'width':>12} {'mid':>12} "
    f"{'w/mid':>9} {'BS':>11} {'w/BS':>8}")
# NOTE: the strikes are NOT rounded.  An earlier version rounded them to 6 dp and
# then looked the vol-matched row up by exact equality against the unrounded kVM,
# which silently found nothing; the lookup below is by nearest value instead, and
# the rounding is gone, so the two cannot drift apart again.
strikes = sorted([1.0 + z * sig for z in (-2.0, -1.0, zSPX, -0.5, 0.0, 0.5, 1.0)]
                 + [SPX_FS["k"], 1.00])
b2 = []
DF = DISC.get(NFINAL) or discretise(thetas, NFINAL)
for k in strikes:
    b = two_leg_band(thetas, F, fs_call(F, 2, k), NFINAL, disc=DF)
    bs = bs76(F[2] / F[1], k, fwd_vol ** 2 * (T[1] - T[0]), 1.0, "C")
    z = (k - 1.0) / sig
    tag = ""
    if abs(k - kVM) < 1e-12:
        tag = "  <- vol-matched (SPX-comparable)"
    elif abs(k - SPX_FS["k"]) < 1e-12:
        tag = "  <- SPX's own raw strike"
    log(f"    {k:8.4f} {z:+7.3f} {b['sup']:12.8f} {b['inf']:12.8f} {b['width']:12.8f} "
        f"{b['mid']:12.8f} {b['width_over_mid']:8.3f}x {bs:11.8f} "
        f"{b['width']/bs:7.2f}x{tag}")
    b2.append(dict(k=k, z=z, sup=b["sup"], inf=b["inf"], width=b["width"],
                   mid=b["mid"], width_over_mid=b["width_over_mid"], bs=bs,
                   width_over_bs=b["width"] / bs))
out["B2"] = b2
kv = min(b2, key=lambda r: abs(r["k"] - kVM))
kr = min(b2, key=lambda r: abs(r["k"] - SPX_FS["k"]))
assert abs(kv["k"] - kVM) < 1e-12 and abs(kr["k"] - SPX_FS["k"]) < 1e-12

# ------------------------------------------------------------------ B3
log("")
log("B3  the three-way comparison -- is the 2-leg structure meaningfully tighter?")
log(f"    {'structure':>44} {'width':>10} {'mid':>10} {'width/mid':>11}")
log(f"    {'SPX 2-leg fwd-start call k=0.98 (round 1 8.3)':>44} "
    f"{SPX_FS['width']:10.6f} {SPX_FS['mid']:10.6f} {SPX_FS['width']/SPX_FS['mid']:10.3f}x")
log(f"    {CCY.upper()+' 2-leg fwd-start call, VOL-MATCHED':>44} "
    f"{kv['width']:10.6f} {kv['mid']:10.6f} {kv['width_over_mid']:10.3f}x")
log(f"    {CCY.upper()+' 2-leg fwd-start call, k=0.98 raw':>44} "
    f"{kr['width']:10.6f} {kr['mid']:10.6f} {kr['width_over_mid']:10.3f}x")
log(f"    {'SPX 4-leg cliquet +-5% (round 1 5.3)':>44} "
    f"{SPX_CLIQ4['width']:10.6f} {SPX_CLIQ4['mid']:10.6f} "
    f"{SPX_CLIQ4['width']/SPX_CLIQ4['mid']:10.3f}x")
log(f"    {'BTC 4-leg cliquet +-14.17% (crypto round 1)':>44} "        # BTC only:
      # crypto round 1 A11 records that no ETH 4-leg bound was ever computed, so
      # for ETH this row is a BTC reference and is labelled as such.
    f"{BTC_CLIQ4['width']:10.6f} "
    f"{0.5*(BTC_CLIQ4['sup']+BTC_CLIQ4['inf']):10.6f} "
    f"{BTC_CLIQ4['width']/(0.5*(BTC_CLIQ4['sup']+BTC_CLIQ4['inf'])):10.3f}x")
out["B3"] = dict(spx_fs=SPX_FS, btc_fs_vm=kv, btc_fs_raw=kr,
                 spx_cliq4=SPX_CLIQ4, btc_cliq4=BTC_CLIQ4)

# ------------------------------------------------------------------ B4
log("")
log("B4  THE PRACTICAL QUESTION: the band against the REAL quoted bid-ask at the")
log("    same maturity.  Both are fractions of the underlying's notional, so they")
log("    are directly comparable without a units fudge.")
sp = spread_stats(slices[1])
atmq = sp["atm"]
log(f"    real {slices[1]['expiry']} chain, {sp['n']} OTM quotes with kappa in [0.85, 1.15]:")
log(f"      median quoted spread   = {100*sp['median_spread_frac_spot']:.4f}% of spot"
    f"   (half {100*0.5*sp['median_spread_frac_spot']:.4f}%)")
log(f"      median relative spread = {100*sp['median_rel_spread']:.2f}% of premium")
log(f"      nearest-ATM quote  K={atmq['K']:,.0f} ({atmq['cp']}) kappa={atmq['kappa']:.4f}: "
    f"bid {atmq['bid']:,.1f} / ask {atmq['ask']:,.1f}")
log(f"        spread = {100*atmq['spread_frac_spot']:.4f}% of spot, "
    f"premium = {100*atmq['mid_frac_spot']:.4f}% of spot, "
    f"rel = {100*atmq['rel_spread']:.1f}%")
log("")
log(f"    model-free band width (vol-matched fwd-start call) = "
    f"{100*kv['width']:.4f}% of notional")
log(f"      -> {kv['width']/sp['median_spread_frac_spot']:.1f}x the median quoted "
    f"vanilla spread at this maturity")
log(f"      -> {kv['width']/atmq['spread_frac_spot']:.1f}x the ATM quoted spread")
log(f"      -> {kv['width']/(2*atmq['spread_frac_spot']):.1f}x a two-vanilla "
    f"round trip (a crude proxy for what hedging the leg would cost in spread)")
out["B4"] = dict(
    n_quotes=sp["n"],
    median_spread_frac_spot=sp["median_spread_frac_spot"],
    mean_spread_frac_spot=sp["mean_spread_frac_spot"],
    median_rel_spread=sp["median_rel_spread"],
    min_spread_frac_spot=sp["min_spread_frac_spot"],
    max_spread_frac_spot=sp["max_spread_frac_spot"],
    atm_quote=atmq,
    band_width=kv["width"],
    band_over_median_spread=kv["width"] / sp["median_spread_frac_spot"],
    band_over_atm_spread=kv["width"] / atmq["spread_frac_spot"])

# ------------------------------------------------------------------ B5
log("")
log(f"B5  the ONE-LEG capped/floored cliquet (round 1 section 7's historical product),")
log(f"    cap +-{100*BTC_CLIQ4['cap']:.2f}%, same leg, n = {NFINAL}")
bc = two_leg_band(thetas, F, fs_capfloor(F, 2, BTC_CLIQ4["cap"]), NFINAL, disc=DF)
log(f"    sup {bc['sup']:+.8f}  inf {bc['inf']:+.8f}  width {bc['width']:.8f} "
    f"({100*bc['width']:.3f}% of notional)")
log(f"    as a fraction of its own vacuous ceiling 2*cap = {100*2*BTC_CLIQ4['cap']:.2f}%: "
    f"{100*bc['width']/(2*BTC_CLIQ4['cap']):.2f}%")
log(f"    round 1 section 7.4 reported a mean HISTORICAL width of 6.389% for this")
log(f"    product at n = 96 on approximated marginals; this is the CURRENT chain.")
out["B5"] = dict(cap=BTC_CLIQ4["cap"], sup=bc["sup"], inf=bc["inf"],
                 width=bc["width"], frac_ceiling=bc["width"] / (2 * BTC_CLIQ4["cap"]))

with open(os.path.join(RES, f"shortchain_bound_{CCY}.json"), "w") as f:
    json.dump(out, f, indent=1, default=float)
dump_log(f"shortchain_bound_{CCY}_log.txt")
