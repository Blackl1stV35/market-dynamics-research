"""
G1: what round 2's CURRENT-DATE band costs to actually put on.

Round 2 section 2 reports a model-free band of [+7.534%, +10.869%] of notional on
the 2026-09-25 -> 2026-10-30 BTC forward-start call at the vol-matched strike --
a width of 3.335% -- and its audit item A8 records that no transaction cost of any
kind enters that number.  This script costs the semi-static hedge that the LP's
own dual produces, using Deribit's real published fee schedule (`p19g_costs`).

  G1  the hedge the dual actually produces: strip size, Delta profile, position
  G2  the STATIC leg -- option fees on both phi and psi, both sides of the band,
      with and without the 12.5%-of-premium cap, and the grid-robustness check
  G3  the DYNAMIC leg -- perp tickets and the carry drag over the 35-day leg
  G4  the COST-WIDENED band:  [inf - TC_sub, sup + TC_super]
  G5  the same, against round 2 section 3's measured quoted spread, and against
      the 1-8%-of-notional industry range from the benchmarking check
"""
import json
import os
import sys

import numpy as np

from p19e_deribit import RES, dump_log, load_chain, log, spot_index
from p19e_hedge import leg_hedge
from p19f_shortchain import (BTC_SEL2, SPX_FS, discretise, fit_slices_cached,
                             fs_call, leg_sigma, spread_stats, two_leg_band,
                             volmatched_strike)
from p19g_costs import (FEE_OPT_CAP, FEE_OPT_DELIVERY, FEE_OPT_TAKER,  # noqa
                        FEE_PERP_MAKER, FEE_PERP_TAKER, MKT_REL_SPREAD,
                        MKT_SPREAD_FRAC_SPOT, option_leg_cost, otm_prices,
                        perp_leg_cost, perp_tickets, strip_weights)

CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"
N = int(sys.argv[2]) if len(sys.argv) > 2 else 256

rows, asof, stamp = load_chain(CCY)
S = spot_index(CCY)
slices = fit_slices_cached(rows, BTC_SEL2, S, asof.date(), stamp, CCY, RES)
thetas = [sl["svi"]["theta"] for sl in slices]
F = [S] + [sl["F"] for sl in slices]
T = [sl["T"] for sl in slices]
atm = [sl["svi"]["atm_iv"] for sl in slices]
w1, w2 = atm[0] ** 2 * T[0], atm[1] ** 2 * T[1]
fwd_vol = float(np.sqrt(max(w2 - w1, 1e-12) / (T[1] - T[0])))
kVM, zSPX = volmatched_strike(SPX_FS["k"], T1=T[0], T2=T[1], fwd_vol=fwd_vol)
legdays = slices[1]["dte"] - slices[0]["dte"]

out = dict(ccy=CCY, asof=stamp, spot=S, n=N, k_vm=kVM, legdays=legdays,
           F=F, T=T)

g, ms = discretise(thetas, N)
Rm = (g[None, :] * F[2]) / (g[:, None] * F[1])
fm = np.maximum(Rm - kVM, 0.0)
up = leg_hedge(g, ms[0], g, ms[1], fm, maximise=True)
dn = leg_hedge(g, ms[0], g, ms[1], fm, maximise=False)
b = two_leg_band(thetas, F, fs_call(F, 2, kVM), N, disc=(g, ms))

# ------------------------------------------------------------------ G1
log(f"G1  {CCY.upper()} 2-leg forward-start call, k = {kVM:.4f}, n = {len(g)}, "
    f"leg {slices[0]['expiry']} -> {slices[1]['expiry']} ({legdays} d)")
log(f"    chain pulled {stamp}, spot {S:,.2f}, F1 {F[1]:,.1f}, F2 {F[2]:,.1f}")
log(f"    band  sup {b['sup']:.8f}  inf {b['inf']:.8f}  width {b['width']:.8f} "
    f"({100*b['width']:.3f}% of notional)")
log(f"    dual cost check |primal-dual|  sup {abs(b['sup']-up['cost']):.2e}  "
    f"inf {abs(b['inf']-dn['cost']):.2e}")
log("")
log(f"    {'':28} {'superhedge':>14} {'sub-hedge':>14}")
for lbl, key in (("Delta min", "min"), ("Delta max", "max")):
    log(f"    {lbl:28} {getattr(up['delta'], key)():>14.4f} "
        f"{getattr(dn['delta'], key)():>14.4f}")
for lbl, h in (("Delta at the money (x=1)", None),):
    pass
d_atm_up = float(np.interp(1.0, g, up["delta"]))
d_atm_dn = float(np.interp(1.0, g, dn["delta"]))
log(f"    {'Delta at the money (x=1)':28} {d_atm_up:>14.4f} {d_atm_dn:>14.4f}")
d_mean_up = float(np.dot(ms[0], np.abs(up["delta"])))
d_mean_dn = float(np.dot(ms[0], np.abs(dn["delta"])))
log(f"    {'E_mu1[ |Delta| ]':28} {d_mean_up:>14.4f} {d_mean_dn:>14.4f}")
q95_up = float(np.interp(0.95, np.cumsum(ms[0]), np.abs(up["delta"])))
log(f"    {'|Delta| at the mu1 95th pct':28} {q95_up:>14.4f} "
    f"{float(np.interp(0.95, np.cumsum(ms[0]), np.abs(dn['delta']))):>14.4f}")
out["G1"] = dict(sup=b["sup"], inf=b["inf"], width=b["width"], mid=b["mid"],
                 delta_min=float(up["delta"].min()),
                 delta_max=float(up["delta"].max()),
                 delta_atm=d_atm_up, delta_mean_abs=d_mean_up,
                 delta_min_sub=float(dn["delta"].min()),
                 delta_max_sub=float(dn["delta"].max()),
                 delta_atm_sub=d_atm_dn, delta_mean_abs_sub=d_mean_dn)

# ------------------------------------------------------------------ G2
log("")
log("G2  the STATIC leg -- Deribit option fees on the replicating strips")
log("    fee = 3.0 bps of the UNDERLYING per contract, capped at 12.5% of the")
log("    option's premium; delivery at expiry a further 1.5 bps, same cap.")
log("    Option prices for the cap come from the LP's OWN discrete marginals.")
log("")
log(f"    {'side':>10} {'leg':>5} {'strikes':>8} {'contracts':>10} {'fwd units':>10} "
    f"{'fee bp':>9} {'uncapped bp':>12} {'capped %':>9} {'slip(abs) bp':>13} "
    f"{'slip(rel) bp':>13}")
G2 = {}
for side, h in (("super", up), ("sub", dn)):
    tot_fee = tot_sa = tot_sr = 0.0
    for li, (vals, Fi, mi) in enumerate(((h["phi"], F[1], ms[0]),
                                         (h["psi"], F[2], ms[1])), start=1):
        c = option_leg_cost(g, mi, vals, Fi, S, ref=1.0, fee=FEE_OPT_TAKER,
                            slip_abs=MKT_SPREAD_FRAC_SPOT, slip_rel=MKT_REL_SPREAD)
        tot_fee += c["fee"]
        tot_sa += c["slip_abs"]
        tot_sr += c["slip_rel"]
        log(f"    {side:>10} {'phi' if li==1 else 'psi':>5} {c['n_strikes']:8d} "
            f"{c['contracts']:10.3f} {c['fwd_units']:10.4f} {1e4*c['fee']:9.2f} "
            f"{1e4*c['fee_uncapped']:12.2f} {100*c['frac_capped']:8.1f}% "
            f"{1e4*c['slip_abs']:13.2f} {1e4*c['slip_rel']:13.2f}")
        G2[f"{side}_{'phi' if li==1 else 'psi'}"] = c
    log(f"    {side:>10} {'both':>5} {'':8} {'':10} {'':10} {1e4*tot_fee:9.2f} "
        f"{'':12} {'':9} {1e4*tot_sa:13.2f} {1e4*tot_sr:13.2f}")
    G2[f"{side}_fee_total"] = tot_fee
    G2[f"{side}_slip_abs"] = tot_sa
    G2[f"{side}_slip_rel"] = tot_sr

# grid robustness of the fee: the sum is a Riemann sum of int |phi''| min(...)
log("")
log("    grid robustness of the static fee (superhedge, phi + psi):")
log(f"    {'n':>5} {'contracts':>11} {'fee bp':>9} {'uncapped bp':>12}")
rob = []
for n2 in (48, 96, 192, N):
    g2, ms2 = discretise(thetas, n2)
    Rm2 = (g2[None, :] * F[2]) / (g2[:, None] * F[1])
    h2 = leg_hedge(g2, ms2[0], g2, ms2[1], np.maximum(Rm2 - kVM, 0.0), maximise=True)
    if h2 is None:
        continue
    cs = [option_leg_cost(g2, ms2[0], h2["phi"], F[1], S),
          option_leg_cost(g2, ms2[1], h2["psi"], F[2], S)]
    fee2 = sum(c["fee"] for c in cs)
    unc2 = sum(c["fee_uncapped"] for c in cs)
    ctr = sum(c["contracts"] for c in cs)
    log(f"    {len(g2):5d} {ctr:11.3f} {1e4*fee2:9.2f} {1e4*unc2:12.2f}")
    rob.append(dict(n=len(g2), contracts=ctr, fee=fee2, fee_uncapped=unc2))
G2["grid_robustness"] = rob
out["G2"] = G2

# ------------------------------------------------------------------ G3
log("")
log("G3  the DYNAMIC leg -- perpetual tickets and the carry drag")
log("    The semi-static hedge trades the dynamic leg TWICE per trial: open at")
log("    T1, close at T2.  There is no continuous rebalancing.  So the trading")
log("    cost is two tickets; the HOLDING cost is 35 days of funding.")
carry_leg = float(np.log(F[2] / F[1]) / max(T[1] - T[0], 1e-12))     # cont. ann.
carry_daily = carry_leg / 365.25
log(f"    parity-implied carry over the leg: {100*carry_leg:+.3f}% annualised "
    f"({1e4*carry_daily:+.3f} bp/day, {1e4*(np.exp(carry_daily*legdays)-1):+.1f} bp "
    f"over {legdays} d)")
log("")
log(f"    {'position (units of fwd)':>26} {'notional':>10} {'2 tickets taker bp':>19} "
    f"{'maker bp':>10} {'carry drag bp':>15}")
G3 = {}
for lbl, u in (("Delta at the money", d_atm_up),
               ("E_mu1[|Delta|]", d_mean_up),
               ("|Delta| 95th pct of mu1", q95_up),
               ("Delta max over the grid", float(up["delta"].max()))):
    nt = abs(u) * S / F[2]
    tk = 2 * FEE_PERP_TAKER * nt
    mk = 2 * FEE_PERP_MAKER * nt
    drag = u * (S / F[2]) * (np.exp(carry_daily * legdays) - 1.0)
    log(f"    {lbl:>26} {nt:10.3f} {1e4*tk:19.2f} {1e4*mk:10.2f} {1e4*drag:15.2f}")
    G3[lbl] = dict(units=u, notional=nt, ticket_taker=tk, ticket_maker=mk,
                   carry_drag=drag)
log("")
log("    the NETTED perpetual programme -- phi's long linear part, psi's short one")
log("    and the dynamic leg all live in ONE Deribit perpetual position, so only")
log("    the net change is ever traded.  Positions in BTC per unit of notional:")
NETT = {}
for side, h, dref in (("super", up, d_atm_up), ("sub", dn, d_atm_dn)):
    _, _, _, s1 = strip_weights(g, h["phi"], 1.0)
    _, _, _, s2 = strip_weights(g, h["psi"], 1.0)
    q1 = s1 / F[1] + s2 / F[2]                 # held t -> T1
    q2 = s2 / F[2] + dref / F[2]               # held T1 -> T2
    tk, dq, sz = perp_tickets([q1, q2], [S, S, S])
    gross_naive = (2 * FEE_PERP_TAKER
                   * (abs(s1) * S / F[1] + abs(s2) * S / F[2] + abs(dref) * S / F[2]))
    log(f"    {side:>6}  phi_lin {s1:+.4f}  psi_lin {s2:+.4f}  Delta(atm) {dref:+.4f}"
        f"  ->  q1*F2 {q1*F[2]:+.4f}, q2*F2 {q2*F[2]:+.4f}")
    log(f"    {'':6}  traded sizes (x notional) {np.round(dq*F[2], 4).tolist()}  "
        f"-> tickets {1e4*tk:.2f} bp   (un-netted, per leg: {1e4*gross_naive:.2f} bp)")
    NETT[side] = dict(s1=s1, s2=s2, q1=q1, q2=q2, tickets=tk,
                      tickets_unnetted=gross_naive)
log("")
log("    NOTE the carry drag is NOT an incremental cost against round 2's own")
log("    arithmetic: round 2 normalises by the forwards, so the dynamic term is a")
log("    fair zero-cost forward trade whose P&L is ALREADY net of exactly this")
log("    carry.  It is reported here because it is real cash that moves and had")
log("    never been quantified.  The incremental cost is the carry-FORECAST")
log("    error, which only history can measure -- see run_fee_backtest.py.")
G3["netted"] = NETT
G3["carry_leg_ann"] = carry_leg
G3["carry_daily"] = carry_daily
out["G3"] = G3

# static-leg forward positions also carry, and those DO trade at t
log("")
log(f"    the static legs' own linear (forward) parts, held from t to expiry:")
log(f"    {'':10} {'units':>10} {'days':>6} {'2 tickets taker bp':>19} {'carry drag bp':>15}")
fwd_ticket = 0.0
for side, h in (("super", up),):
    for nm, vals, Fi, Ti in (("phi", h["phi"], F[1], T[0]), ("psi", h["psi"], F[2], T[1])):
        _, _, _, sref = strip_weights(g, vals, 1.0)
        nt = abs(sref) * S / Fi
        tk = 2 * FEE_PERP_TAKER * nt
        dd = Ti * 365.25
        drag = sref * (S / Fi) * (np.exp(carry_daily * dd) - 1.0)
        fwd_ticket += tk
        log(f"    {nm:>10} {sref:10.4f} {dd:6.0f} {1e4*tk:19.2f} {1e4*drag:15.2f}")
out["G3"]["static_fwd_tickets"] = fwd_ticket

# ------------------------------------------------------------------ G4
log("")
log("G4  the COST-WIDENED band.  A superhedge that costs TC to implement is only")
log("    executable at sup + TC; a sub-hedge only at inf - TC.  So the honest")
log("    tradeable band is [inf - TC_sub, sup + TC_super] and it is WIDER than")
log("    the frictionless one -- costs never tighten a model-free band.")
log("")
G4 = {}
for tag, use_slip, slipkey in (("fees only", False, None),
                               ("fees + slippage (relative half-spread)", True, "slip_rel"),
                               ("fees + slippage (absolute half-spread)", True, "slip_abs")):
    tcs, tcb = [], []
    for side, h, dref in (("super", up, d_atm_up), ("sub", dn, d_atm_dn)):
        tc = G2[f"{side}_fee_total"] + NETT[side]["tickets"]
        if use_slip:
            tc += G2[f"{side}_{slipkey}"]
        (tcs if side == "super" else tcb).append(tc)
    ts, tb = tcs[0], tcb[0]
    lo, hi = b["inf"] - tb, b["sup"] + ts
    log(f"    {tag:42}  TC_super {1e4*ts:7.1f} bp   TC_sub {1e4*tb:7.1f} bp")
    log(f"    {'':42}  band [{100*lo:+.3f}%, {100*hi:+.3f}%]  width {100*(hi-lo):.3f}% "
        f"(vs {100*b['width']:.3f}% frictionless, +{100*(hi-lo-b['width']):.3f} pp, "
        f"x{(hi-lo)/b['width']:.3f})")
    G4[tag] = dict(tc_super=ts, tc_sub=tb, lo=lo, hi=hi, width=hi - lo,
                   ratio=(hi - lo) / b["width"])
out["G4"] = G4

# ------------------------------------------------------------------ G5
log("")
log("G5  against round 2 section 3's MEASURED market, and the industry range")
sp = spread_stats(slices[1])
log(f"    median quoted spread at {slices[1]['expiry']}: "
    f"{100*sp['median_spread_frac_spot']:.4f}% of spot, "
    f"{100*sp['median_rel_spread']:.2f}% of premium ({sp['n']} OTM quotes)")
log("")
log(f"    {'':44} {'width':>9} {'/ spread':>10} {'in 1-8% band?':>15}")
for tag, wv in [("frictionless (round 2 section 2)", b["width"])] + \
               [(k, v["width"]) for k, v in G4.items()]:
    log(f"    {tag:44} {100*wv:8.3f}% {wv/sp['median_spread_frac_spot']:9.1f}x "
        f"{'YES' if 0.01 <= wv <= 0.08 else 'NO':>15}")
out["G5"] = dict(median_spread=sp["median_spread_frac_spot"],
                 median_rel=sp["median_rel_spread"], n_quotes=sp["n"])

# ------------------------------------------------------------------ G6
log("")
log("G6  is round 2's Delta = +72 a real deployment blocker, or a truncation")
log("    problem?  Cap the dual's dynamic position at D and measure (a) the mass")
log("    mu_1 puts where the cap bites, and (b) the resulting worst node-level")
log("    superhedge violation, recomputed from scratch over the whole grid.")
log("")
log(f"    {'cap D':>8} {'P_mu1[Delta > D]':>18} {'worst node slack':>18} "
    f"{'mu1 mass violated':>19} {'ticket saving bp':>18}")
G6 = []
base_tick = NETT["super"]["tickets"]
for D in (float("inf"), 10.0, 5.0, 3.0, 2.0, 1.5):
    dl = np.minimum(up["delta"], D)
    H = up["phi"][:, None] + up["psi"][None, :] + dl[:, None] * (g[None, :] - g[:, None])
    slk = H - fm
    pmass = float(ms[0][(slk < -1e-12).any(axis=1)].sum())
    pcap = float(ms[0][up["delta"] > D].sum()) if np.isfinite(D) else 0.0
    dref2 = float(np.interp(1.0, g, dl))
    q1b = NETT["super"]["s1"] / F[1] + NETT["super"]["s2"] / F[2]
    q2b = NETT["super"]["s2"] / F[2] + dref2 / F[2]
    tkb, _, _ = perp_tickets([q1b, q2b], [S, S, S])
    log(f"    {D:8.1f} {pcap:18.3e} {slk.min():18.3e} {pmass:19.3e} "
        f"{1e4*(base_tick-tkb):18.2f}")
    G6.append(dict(D=D, p_cap=pcap, worst_slack=float(slk.min()),
                   mass_violated=pmass, ticket_saving=base_tick - tkb))
out["G6"] = G6

with open(os.path.join(RES, f"fee_bound_{CCY}.json"), "w") as f:
    json.dump(out, f, indent=1, default=float)
dump_log(f"fee_bound_{CCY}_log.txt")
