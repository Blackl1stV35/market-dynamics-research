"""
S4: the practical-usability table -- the question this round exists to answer.

Reads the machine output of S1 (`shortchain_bound_<ccy>.json`) and, if present,
S2 (`shortchain_backtest_<ccy>.json`), and lays the model-free band beside what
the market actually charges, in THREE dimensionally-clean ways.  No new
computation, no new modelling assumption: every number here is a ratio of two
numbers already computed from real quotes.

  P1  absolute:  band width, in % of notional, vs. the quoted vanilla bid-ask at
      the same maturity, also in % of notional (spot).  Comparable because both
      are fractions of the same underlying.
  P2  relative:  band width / the structure's own midpoint, vs. the market's own
      quoted relative spread (ask-bid)/mid.  This is the cleanest comparison --
      it asks "to trade this, the market charges X% of the premium; the theory
      says the price is unknown to within Y% of the premium".
  P3  historical: the same ratios using the backtest's mean band width, so the
      answer is not a statement about one afternoon.

The honest caveat that governs all three, stated up front: a vanilla's bid-ask
is NOT what a desk would charge for a forward-start call.  Exotics quote wider.
So P1/P2 are LOWER bounds on the spread the structure would face, which makes
them the CONSERVATIVE direction for the theory -- if the band loses against a
vanilla spread it loses by less than it would against a real exotic quote, and
if it wins against a vanilla spread it wins outright.
"""
import json
import os
import sys

import numpy as np

from p19e_deribit import RES, dump_log, log

CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"

with open(os.path.join(RES, f"shortchain_bound_{CCY}.json")) as f:
    B = json.load(f)
BT = None
p = os.path.join(RES, f"shortchain_backtest_{CCY}.json")
if os.path.exists(p):
    with open(p) as f:
        BT = json.load(f)

b4 = B["B4"]
kv = B["B3"]["btc_fs_vm"]
kr = B["B3"]["btc_fs_raw"]
spx = B["B3"]["spx_fs"]
cl4 = B["B3"]["btc_cliq4"]
cf = B["B5"]
atm = b4["atm_quote"]

log(f"P1  {CCY.upper()} -- absolute: band width vs. quoted bid-ask, both as % of spot")
log(f"    {'':52} {'% of spot':>11}")
log(f"    {'model-free band, 2-leg fwd-start call (vol-matched)':52} "
    f"{100*kv['width']:10.4f}%")
log(f"    {'model-free band, 1-leg capped/floored +-14.17%':52} "
    f"{100*cf['width']:10.4f}%")
log(f"    {'model-free band, 4-leg cliquet (round 1)':52} "
    f"{100*cl4['width']:10.4f}%")
log(f"    {'REAL median quoted vanilla spread, same maturity':52} "
    f"{100*b4['median_spread_frac_spot']:10.4f}%")
log(f"    {'REAL ATM quoted vanilla spread, same maturity':52} "
    f"{100*atm['spread_frac_spot']:10.4f}%")
log(f"    {'REAL tightest quoted spread in the kappa window':52} "
    f"{100*b4['min_spread_frac_spot']:10.4f}%")
log("")
log(f"    band / median quoted spread :  2-leg fwd-start "
    f"{kv['width']/b4['median_spread_frac_spot']:8.1f}x")
log(f"    {'':32} 1-leg cap/floor "
    f"{cf['width']/b4['median_spread_frac_spot']:7.1f}x")
log(f"    {'':32} 4-leg cliquet   "
    f"{cl4['width']/b4['median_spread_frac_spot']:7.1f}x")

log("")
log(f"P2  {CCY.upper()} -- relative: band / own midpoint vs. the market's own relative spread")
log(f"    {'':52} {'ratio':>11}")
log(f"    {'model-free band / midpoint, 2-leg (vol-matched)':52} "
    f"{kv['width_over_mid']:10.3f}")
log(f"    {'model-free band / midpoint, 2-leg at SPX raw k=0.98':52} "
    f"{kr['width_over_mid']:10.3f}")
log(f"    {'SPX 2-leg precedent (round 1 8.3)':52} "
    f"{spx['width']/spx['mid']:10.3f}")
log(f"    {'REAL median quoted relative spread (ask-bid)/mid':52} "
    f"{b4['median_rel_spread']:10.3f}")
log(f"    {'REAL ATM quoted relative spread':52} "
    f"{atm['rel_spread']:10.3f}")
log("")
log(f"    THE HEADLINE RATIO -- how many market spreads wide is the model-free price?")
log(f"      2-leg fwd-start call, vol-matched :"
    f" {kv['width_over_mid']/b4['median_rel_spread']:8.1f}x the market's own relative spread")
log(f"      1-leg capped/floored              :"
    f" {(cf['width']/abs(0.5*(cf['sup']+cf['inf'])))/b4['median_rel_spread']:8.1f}x")
log(f"      4-leg cliquet (round 1)           :"
    f" {(cl4['width']/abs(0.5*(cl4['sup']+cl4['inf'])))/b4['median_rel_spread']:8.1f}x")

out = dict(ccy=CCY,
           P1=dict(band_2leg=kv["width"], band_cf=cf["width"], band_4leg=cl4["width"],
                   median_spread=b4["median_spread_frac_spot"],
                   atm_spread=atm["spread_frac_spot"],
                   ratio_2leg=kv["width"] / b4["median_spread_frac_spot"],
                   ratio_cf=cf["width"] / b4["median_spread_frac_spot"],
                   ratio_4leg=cl4["width"] / b4["median_spread_frac_spot"]),
           P2=dict(wom_2leg=kv["width_over_mid"], wom_spx=spx["width"] / spx["mid"],
                   median_rel_spread=b4["median_rel_spread"],
                   headline_2leg=kv["width_over_mid"] / b4["median_rel_spread"]))

if BT is not None:
    fs, cfb = BT["fs"], BT["cf"]
    log("")
    log(f"P3  {CCY.upper()} -- historical: the same question over {fs['n']} weekly dates, "
        f"{fs['first']} .. {fs['last']}")
    log(f"    {'':52} {'mean':>11} {'min':>11} {'max':>11}")
    log(f"    {'band width, 2-leg fwd-start call (% of spot)':52} "
        f"{100*fs['mean_width']:10.4f}% {100*fs['min_width']:10.4f}% "
        f"{100*fs['max_width']:10.4f}%")
    log(f"    {'band / own midpoint, 2-leg':52} "
        f"{fs['mean_wom']:11.3f} {fs['min_wom']:11.3f} {fs['max_wom']:11.3f}")
    log(f"    {'band width, 1-leg capped/floored (% of spot)':52} "
        f"{100*cfb['mean_width']:10.4f}% {100*cfb['min_width']:10.4f}% "
        f"{100*cfb['max_width']:10.4f}%")
    log("")
    log(f"    historical mean band / TODAY's median quoted spread: "
        f"{fs['mean_width']/b4['median_spread_frac_spot']:.1f}x  (2-leg), "
        f"{cfb['mean_width']/b4['median_spread_frac_spot']:.1f}x  (1-leg cap/floor)")
    log(f"    historical mean band/midpoint / TODAY's median relative spread: "
        f"{fs['mean_wom']/b4['median_rel_spread']:.1f}x")
    log("    (the spread benchmark is TODAY's -- Deribit publishes no free historical")
    log("     option chain, so there is no historical bid-ask to compare against.  This")
    log("     is a real limitation and is stated rather than papered over.)")
    out["P3"] = dict(mean_width=fs["mean_width"], mean_wom=fs["mean_wom"],
                     ratio_vs_today_spread=fs["mean_width"] / b4["median_spread_frac_spot"],
                     ratio_vs_today_relspread=fs["mean_wom"] / b4["median_rel_spread"])

with open(os.path.join(RES, f"shortchain_practical_{CCY}.json"), "w") as f:
    json.dump(out, f, indent=1, default=float)
dump_log(f"shortchain_practical_{CCY}_log.txt")
