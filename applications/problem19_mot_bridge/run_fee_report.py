"""
G7: the reporting pass over `run_fee_backtest.py`'s raw per-date records.

Kept separate from the backtest so that the 25-minute LP loop is run ONCE and
every table below can be re-cut without re-solving anything -- and so that a
mistake in the arithmetic of a table cannot silently re-run the physics.

  H1  the hedge's traded footprint (tickets, strip size, REALISED Delta)
  H2  the itemised cost
  H3  the measure-free check redone: sup vs. payoff PLUS costs
  H4  the superhedge's realised slack net of costs
  H5  the cost-widened band, historically
  H6  sensitivities: maker vs taker, VIP tiers, and the funding regime
"""
import json
import os
import sys

import numpy as np

from p19e_backtest import nw_se
from p19e_deribit import RES, dump_log, log

CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"
SIDE = "sup"
with open(os.path.join(RES, f"fee_backtest_{CCY}.json")) as f:
    D = json.load(f)
R = D["records"]
n = len(R)
A = lambda k: np.array([r[k] for r in R], float)
LAG = 2 * 60 // D["step"]

# round 2's published figures for this payoff, for the equivalence check
REF = dict(btc=dict(n=275, sup=0.128501, inf=0.088731, payoff=0.118822,
                    slack=0.017535, width=0.039770),
           eth=dict(n=138, sup=0.157562, inf=0.108675, payoff=0.152684,
                    slack=float("nan"), width=0.048887))[CCY]

sup, inf, xi = A("sup"), A("inf"), A("payoff")
slack = A("slack_up")

log(f"H1  {CCY.upper()} -- what the hedge actually trades, over {n} dates "
    f"{R[0]['t']} .. {R[-1]['t']}  (n = {D['ngrid']}, step {D['step']} d)")
log("")
log("    harness equivalence with round 2 (the UNCOSTED numbers must match):")
log(f"    {'':26} {'this round':>13} {'round 2':>13} {'|diff|':>10}")
for lbl, v, k in (("dates", float(n), "n"), ("mean sup", sup.mean(), "sup"),
                  ("mean inf", inf.mean(), "inf"),
                  ("mean realised payoff", xi.mean(), "payoff"),
                  ("mean superhedge slack", slack.mean(), "slack"),
                  ("mean band width", (sup - inf).mean(), "width")):
    log(f"    {lbl:26} {v:13.6f} {REF[k]:13.6f} {abs(v-REF[k]):10.2e}")

log("")
log("    the TRADE SCHEDULE.  The semi-static hedge is not a rebalanced delta")
log("    hedge: the dynamic position is opened once at W and closed once at E.")
log(f"    {'per trial':38} {'count':>8}")
log(f"    {'option strips entered (phi at t, psi at t)':38} {2:>8}")
log(f"    {'option strips delivered (at W, at E)':38} {2:>8}")
log(f"    {'perpetual tickets (t, W, E)':38} {3:>8}")
log(f"    {'DYNAMIC-LEG REBALANCES between W and E':38} {0:>8}")

log("")
log("    the strip, and the REALISED dynamic position "
    "(round 2 section 6 C1 only ever reported the grid maximum, +72):")
log(f"    {'':34} {'mean':>10} {'sd':>10} {'p50':>10} {'p95':>10} {'max':>10}")
for lbl, v in (("strikes in the two strips", A(f"{SIDE}_strikes")),
               ("contracts / unit notional", A(f"{SIDE}_contracts")),
               ("fraction of strip fee-capped", A(f"{SIDE}_frac_capped")),
               ("REALISED Delta at X_W", A(f"{SIDE}_delta")),
               ("grid max of Delta (unrealised)", A(f"{SIDE}_delta_max")),
               ("net perp position t->W (x fwd)", A(f"{SIDE}_q1")),
               ("net perp position W->E (x fwd)", A(f"{SIDE}_q2")),
               ("perp notional traded, total", A(f"{SIDE}_perp_traded"))):
    log(f"    {lbl:34} {v.mean():10.4f} {v.std(ddof=1):10.4f} "
        f"{np.median(v):10.4f} {np.percentile(v,95):10.4f} {v.max():10.4f}")

# ------------------------------------------------------------------ H2
items = [("option entry fees (capped)", f"{SIDE}_fee_opt"),
         ("option delivery fees", f"{SIDE}_fee_deliv"),
         ("perpetual tickets (netted)", f"{SIDE}_fee_perp"),
         ("FEES, subtotal", f"{SIDE}_fees"),
         ("funding paid, GROSS", f"{SIDE}_fund_gross"),
         ("  ... of which the dynamic leg", f"{SIDE}_fund_gross_dyn"),
         ("carry already credited by round 2", f"{SIDE}_carry_credit"),
         ("funding, NET (forecast error)", f"{SIDE}_fund_net"),
         ("TOTAL incremental cost", f"{SIDE}_tc"),
         ("TOTAL cash cost (gross funding)", f"{SIDE}_tc_cash")]
log("")
log(f"H2  the itemised cost of the SUPERHEDGE, in basis points of notional")
log(f"    {'':38} {'mean bp':>10} {'sd bp':>10} {'p50 bp':>10} {'p95 bp':>10} "
    f"{'% of total':>11}")
tot = A(f"{SIDE}_tc").mean()
for lbl, k in items:
    v = A(k)
    pct = f"{100*v.mean()/tot:10.1f}%" if "TOTAL" not in lbl else ""
    log(f"    {lbl:38} {1e4*v.mean():10.2f} {1e4*v.std(ddof=1):10.2f} "
        f"{1e4*np.median(v):10.2f} {1e4*np.percentile(v,95):10.2f} {pct:>11}")
log("")
log(f"    {'option fees WITHOUT the 12.5% cap':38} "
    f"{1e4*A(f'{SIDE}_fee_opt_unc').mean():10.2f}  "
    f"(the cap saves {1e4*(A(f'{SIDE}_fee_opt_unc')-A(f'{SIDE}_fee_opt')).mean():.2f} bp, "
    f"{100*(1-A(f'{SIDE}_fee_opt').mean()/A(f'{SIDE}_fee_opt_unc').mean()):.0f}%)")
log(f"    {'perp tickets WITHOUT netting':38} "
    f"{1e4*A(f'{SIDE}_fee_perp_unnetted').mean():10.2f}")
log("")
log("    NOT a fee -- execution slippage on the option strips, reported")
log("    separately because the brief is fees and funding.  Bracketed by round 2")
log("    section 3.2's two MEASURED spread conventions on the real chain.")
for lbl, k in (("half-spread, relative (1.27% of premium)", f"{SIDE}_slip_rel"),
               ("half-spread, absolute (5 bp of spot)", f"{SIDE}_slip_abs")):
    v = A(k)
    log(f"    {lbl:38} {1e4*v.mean():10.2f} {1e4*v.std(ddof=1):10.2f} "
        f"{1e4*np.median(v):10.2f} {1e4*np.percentile(v,95):10.2f}")

# ------------------------------------------------------------------ H3
log("")
log("H3  the measure-free check, redone.  READ THE FRAMING FIRST.")
log("    E^P[xi] <= sup is a statement about a DISTRIBUTION.  Transaction costs")
log("    do not change the law of xi, so the THEOREM is untouched and round 2's")
log("    0.60 sigma stands as a test of it.  What costs change is the TRADING")
log("    reading: a seller who charges the model-free upper bound must deliver")
log("    xi AND pay TC, so the question becomes  E^P[xi] + E[TC] <= sup.")
log("")
margin = sup.mean() - xi.mean()
log(f"    mean model-free upper bound      = {sup.mean():+.6f}")
log(f"    mean realised payoff             = {xi.mean():+.6f}")
log(f"    margin  (sup - payoff)           = {margin:+.6f}  "
    f"= {1e4*margin:.1f} bp of notional = {100*margin/sup.mean():.1f}% of sup")
log("")
log(f"    {'cost bundle':46} {'mean cost':>10} {'payoff+cost':>12} {'sigma below sup':>16} "
    f"{'inside?':>8}")
H3 = {}
bundles = [("(round 2: none -- the theorem's own test)", np.zeros(n)),
           ("fees only", A(f"{SIDE}_fees")),
           ("fees + net funding (forecast error)", A(f"{SIDE}_tc")),
           ("fees + net funding + relative slippage",
            A(f"{SIDE}_tc") + A(f"{SIDE}_slip_rel")),
           ("fees + net funding + absolute slippage",
            A(f"{SIDE}_tc") + A(f"{SIDE}_slip_abs")),
           ("fees + GROSS funding (cash out the door)", A(f"{SIDE}_tc_cash"))]
for lbl, cst in bundles:
    tot_v = xi + cst
    se = nw_se(tot_v, LAG)
    sg = (sup.mean() - tot_v.mean()) / se
    log(f"    {lbl:46} {1e4*cst.mean():9.1f}bp {tot_v.mean():12.6f} {sg:16.2f} "
        f"{'YES' if tot_v.mean() <= sup.mean() else 'NO':>8}")
    H3[lbl] = dict(cost=float(cst.mean()), total=float(tot_v.mean()),
                   se=float(se), sigma=float(sg),
                   inside=bool(tot_v.mean() <= sup.mean()))

# ------------------------------------------------------------------ H4
log("")
log("H4  the superhedge's realised slack, net of costs.  This is the P&L test:")
log("    a hedger who sells at the model-free upper bound and runs the theory's")
log("    own hedge banks  slack - TC  on each path.  Round 2 measured the slack")
log("    at +1.75% of notional per 30-day leg and stopped there.")
log("")
log(f"    {'cost bundle':46} {'mean net slack':>15} {'dates < 0':>11} {'p5':>10}")
H4 = {}
for lbl, cst in bundles:
    ns = slack - cst
    log(f"    {lbl:46} {1e4*ns.mean():14.1f}bp {int((ns<0).sum()):>7}/{n:<3} "
        f"{1e4*np.percentile(ns,5):9.1f}bp")
    H4[lbl] = dict(mean=float(ns.mean()), n_neg=int((ns < 0).sum()),
                   p5=float(np.percentile(ns, 5)))

# ------------------------------------------------------------------ H5
log("")
log("H5  the cost-widened band, historically.  [inf - TC_sub, sup + TC_super].")
w = sup - inf
tcs, tcb = A("sup_tc"), A("inf_tc")
log(f"    mean frictionless width          {100*w.mean():8.3f}% of notional")
log(f"    mean TC_super                    {1e4*tcs.mean():8.1f} bp")
log(f"    mean TC_sub                      {1e4*tcb.mean():8.1f} bp")
log(f"    mean cost-widened width          {100*(w+tcs+tcb).mean():8.3f}% "
    f"(x{(w+tcs+tcb).mean()/w.mean():.3f})")

# ------------------------------------------------------------------ H6
log("")
log("H6  sensitivities")
fund_day = np.array([r["carry_d"] for r in R], float)
log(f"    ex-ante daily carry over the sample: mean {1e4*fund_day.mean():+.3f} bp/day "
    f"({100*365.25*fund_day.mean():+.2f}% ann.), positive on "
    f"{int((fund_day>0).sum())}/{n} dates")
gd = A(f"{SIDE}_fund_gross")
log(f"    gross funding paid: mean {1e4*gd.mean():+.1f} bp, "
    f"paid (>0) on {int((gd>0).sum())}/{n} dates, "
    f"min {1e4*gd.min():+.1f} / max {1e4*gd.max():+.1f} bp")
fn = A(f"{SIDE}_fund_net")
log(f"    NET funding (forecast error): mean {1e4*fn.mean():+.1f} bp, "
    f"sd {1e4*fn.std(ddof=1):.1f} bp, p5 {1e4*np.percentile(fn,5):+.1f} / "
    f"p95 {1e4*np.percentile(fn,95):+.1f} bp")
log("")
log("    fee-tier sensitivity (option fee scales with the tier; the 12.5% cap")
log("    scales with it too, so the capped part does not move proportionally --")
log("    this is a LOWER bound on the saving and is marked as such).")
log(f"    {'tier':>10} {'opt bp':>9} {'perp bp':>9} {'total fees bp':>15}")
for tier, om, pm in (("Standard", 1.00, 1.00), ("VIP2", 2.0 / 3.0, 2.5 / 3.5),
                     ("VIP4", 0.50, 1.85 / 3.5), ("VIP6", 1.0 / 3.0, 1.7 / 3.5)):
    fo = om * A(f"{SIDE}_fee_opt").mean()
    fd = om * A(f"{SIDE}_fee_deliv").mean()
    fp = pm * A(f"{SIDE}_fee_perp").mean()
    log(f"    {tier:>10} {1e4*(fo+fd):9.2f} {1e4*fp:9.2f} {1e4*(fo+fd+fp):15.2f}")
log("")
log("    maker vs taker on the perpetual legs (options are 3 bp either way):")
log(f"    {'taker 3.5 bp':>18} {1e4*A(f'{SIDE}_fee_perp').mean():9.2f} bp")
log(f"    {'maker 1.5 bp':>18} {1e4*A(f'{SIDE}_fee_perp').mean()*1.5/3.5:9.2f} bp")

OUT = dict(ccy=CCY, n=n, H3=H3, H4=H4,
           mean_sup=float(sup.mean()), mean_inf=float(inf.mean()),
           mean_payoff=float(xi.mean()), mean_slack=float(slack.mean()),
           margin=float(margin),
           items={k: float(A(k).mean()) for _, k in items},
           slip_rel=float(A(f"{SIDE}_slip_rel").mean()),
           slip_abs=float(A(f"{SIDE}_slip_abs").mean()),
           mean_width=float(w.mean()), mean_tc_super=float(tcs.mean()),
           mean_tc_sub=float(tcb.mean()),
           delta_realised=dict(mean=float(A(f"{SIDE}_delta").mean()),
                               p95=float(np.percentile(A(f"{SIDE}_delta"), 95)),
                               max=float(A(f"{SIDE}_delta").max())))
with open(os.path.join(RES, f"fee_report_{CCY}.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=float)
dump_log(f"fee_report_{CCY}_log.txt")
