"""
M1-M6: every table in the note, as pure post-processing of
`fwd_backtest_btc.json`.  Kept separate from the physics for round 3's own
reason: a mistake in a table must not be able to silently re-run the backtest.

  M1  the forward each variant produces, and its own carry-forecast error
  M2  the itemised cost per variant
  M3  the measure-free check (round 3's HARD version: cost-load the PAYOFF)
  M4  the SUPERHEDGE SLACK NET OF COSTS -- the headline: how many of the 275
      trials lose money?
  M5  decomposition: how much of the violation count is fees and how much is
      funding, per variant
  M6  the cost-widened band
"""
import json
import os
import sys

import numpy as np

from p19e_backtest import nw_se
from p19e_deribit import RES, dump_log, log

# Currency (round-4-final-cleanup): argv[1] extends the identical reporting
# to ETH's `fwd_backtest_eth.json`; default preserves the original BTC-only
# invocation.
CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"
LAG = 17                       # round 2's own Newey-West lag for 275 dates

with open(os.path.join(RES, f"fwd_backtest_{CCY}.json")) as f:
    B = json.load(f)
R = B["records"]
VS = B["variants"]
n = len(R)

LBL = {
    "r2": "round 2's own (1 day, held flat)",
    "last": "day t-1 only (look-ahead removed)",
    "trail7": "trailing 7-day mean funding",
    "trail30": "trailing 30-day mean funding",
    "trail60": "trailing 60-day mean funding",
    "fut": "dated-futures curve, perp implementation",
    "futlock": "dated-futures curve, FUTURES implementation",
}


def A(v, k):
    return np.array([r["v"][v][k] for r in R], float)


payoff = np.array([r["payoff"] for r in R], float)

log(f"M0  {n} dates, {R[0]['t']} .. {R[-1]['t']}, n = {B['ngrid']}, "
    f"step {B['step']} d")
log(f"    variants: {', '.join(VS)}")
log("")
if B.get("equivalence"):
    worst = max(B["equivalence"].values())
    log(f"    harness equivalence vs round 3's own committed records: "
        f"worst |diff| over {len(B['equivalence'])} fields = {worst:.3e}")

# A NaN in any cost column would silently UNDERCOUNT the violation table
# (`net < 0` is False for NaN), so it is checked explicitly, loudly, first.
bad = {}
for v in VS:
    for k in ("sup_fund_net", "sup_fees", "sup_tc", "inf_tc", "slack_up"):
        c = int((~np.isfinite(A(v, k))).sum())
        if c:
            bad[f"{v}.{k}"] = c
log(f"    non-finite cost/slack entries across every variant and column: "
    f"{'NONE' if not bad else bad}")
if bad:
    raise SystemExit("non-finite entries present -- fix before reporting")
log("")

log("M1  the forward, and the carry-forecast error it leaves behind")
log(f"    {'variant':46} {'leg carry bp/d':>15} {'sd':>8} {'fund_net bp':>13} "
    f"{'sd':>8} {'p5':>9}")
M1 = {}
for v in VS:
    lc = 1e4 * A(v, "rate_leg")
    fn = 1e4 * A(v, "sup_fund_net")
    M1[v] = dict(leg_carry_mean=float(lc.mean()), leg_carry_sd=float(lc.std(ddof=1)),
                 fund_net_mean=float(fn.mean()), fund_net_sd=float(fn.std(ddof=1)),
                 fund_net_p5=float(np.percentile(fn, 5)))
    log(f"    {LBL[v]:46} {lc.mean():+15.3f} {lc.std(ddof=1):8.3f} "
        f"{fn.mean():+13.2f} {fn.std(ddof=1):8.2f} {np.percentile(fn,5):+9.2f}")
log("")
log("    `fund_net` is the carry-FORECAST ERROR (realised funding minus the carry")
log("    the forward already credited), in bp of notional, on the superhedge's own")
log("    netted position -- round 3's section 5.2 line, recomputed per variant.")
log("    For `futlock` it is not a funding error at all: the two static legs cancel")
log("    EXACTLY and the only residual is the error in forecasting, at t, the")
log("    forward basis the market would quote at W.")
log("")

log("M2  the itemised cost of the superhedge, bp of notional")
log(f"    {'variant':46} {'opt':>7} {'deliv':>7} {'fwd':>7} {'FEES':>8} "
    f"{'fund_net':>9} {'TOTAL':>8} {'median':>8}")
M2 = {}
for v in VS:
    o, dl, fw = 1e4 * A(v, "sup_fee_opt"), 1e4 * A(v, "sup_fee_deliv"), \
        1e4 * A(v, "sup_fee_fwd")
    fe, fn = 1e4 * A(v, "sup_fees"), 1e4 * A(v, "sup_fund_net")
    tc = 1e4 * A(v, "sup_tc")
    M2[v] = dict(opt=float(o.mean()), deliv=float(dl.mean()), fwd=float(fw.mean()),
                 fees=float(fe.mean()), fees_sd=float(fe.std(ddof=1)),
                 fund_net=float(fn.mean()), total=float(tc.mean()),
                 total_median=float(np.median(tc)))
    log(f"    {LBL[v]:46} {o.mean():7.2f} {dl.mean():7.2f} {fw.mean():7.2f} "
        f"{fe.mean():8.2f} {fn.mean():+9.2f} {tc.mean():+8.2f} "
        f"{np.median(tc):+8.2f}")
log("")

log("M3  the measure-free check, round 3's HARD version:  E[xi] + E[TC] <= sup ?")
log("    (cost-loading the PAYOFF side, not the bound side -- round 3 section 5.3")
log("     argues for this because the easier reading re-tests nothing)")
sup0 = A(VS[0], "sup")
log(f"    {'variant':46} {'mean sup':>10} {'E[xi]+E[TC]':>12} {'sigma below':>12} "
    f"{'inside?':>8}")
se = nw_se(payoff, LAG)
log(f"    {'(no costs -- round 2 own test of the theorem)':46} {sup0.mean():10.6f} "
    f"{payoff.mean():12.6f} {(sup0.mean()-payoff.mean())/se:12.2f} "
    f"{'YES' if payoff.mean() <= sup0.mean() else 'NO':>8}")
M3 = {}
for v in VS:
    s = A(v, "sup")
    for blbl, tc in (("fees only", A(v, "sup_fees")),
                     ("fees + net funding", A(v, "sup_tc")),
                     ("fees + net funding + rel slippage",
                      A(v, "sup_tc") + A(v, "sup_slip_rel")),
                     ("fees + net funding + ABS slippage",
                      A(v, "sup_tc") + A(v, "sup_slip_abs"))):
        y = payoff + tc
        sd = nw_se(y, LAG)
        sig = (s.mean() - y.mean()) / sd
        M3.setdefault(v, {})[blbl] = dict(sup=float(s.mean()), y=float(y.mean()),
                                          sigma=float(sig),
                                          inside=bool(y.mean() <= s.mean()))
        log(f"    {LBL[v][:30] + ' | ' + blbl:46} {s.mean():10.6f} {y.mean():12.6f} "
            f"{sig:12.2f} {'YES' if y.mean() <= s.mean() else 'NO':>8}")
log("")

log("M4  THE HEADLINE.  The superhedge's realised slack NET OF COSTS.")
log("    Round 2 frictionless: 3/275 loss-making.  Round 3 with real costs: 64-96/275.")
log(f"    {'variant':46} {'bundle':34} {'mean bp':>9} {'DATES<0':>9} "
    f"{'%':>6} {'p5 bp':>9} {'worst bp':>10}")
M4 = {}
for v in VS:
    sl = A(v, "slack_up")
    for blbl, tc in (("fees only", A(v, "sup_fees")),
                     ("fees + net funding", A(v, "sup_tc")),
                     ("fees + net fund + rel slippage",
                      A(v, "sup_tc") + A(v, "sup_slip_rel")),
                     ("fees + net fund + ABS slippage",
                      A(v, "sup_tc") + A(v, "sup_slip_abs"))):
        net = 1e4 * (sl - tc)
        nneg = int((net < 0).sum())
        M4.setdefault(v, {})[blbl] = dict(mean=float(net.mean()), n_neg=nneg,
                                          frac=float(nneg / n),
                                          p5=float(np.percentile(net, 5)),
                                          worst=float(net.min()))
        log(f"    {LBL[v]:46} {blbl:34} {net.mean():9.1f} {nneg:5d}/{n:<3d} "
            f"{100.0*nneg/n:5.1f}% {np.percentile(net,5):9.1f} {net.min():10.1f}")
    log("")
# the frictionless reference, from this round's own records
sl0 = 1e4 * A(VS[0], "slack_up")
log(f"    {'(frictionless, round 2)':46} {'none':34} {sl0.mean():9.1f} "
    f"{int((sl0<0).sum()):5d}/{n:<3d} {100.0*(sl0<0).sum()/n:5.1f}% "
    f"{np.percentile(sl0,5):9.1f} {sl0.min():10.1f}")
log("")

log("M5  DECOMPOSITION -- what would each variant have to achieve to matter?")
log("    The counterfactual: set the funding line to EXACTLY ZERO (a perfect")
log("    carry forecast, unattainable by any estimator) and re-count.  Whatever")
log("    survives that is not a forward-construction problem at all.")
log(f"    {'variant':46} {'fees only':>12} {'fees+fund':>12} "
    f"{'fees, fund=0':>14}")
M5 = {}
for v in VS:
    sl = A(v, "slack_up")
    a = int(((sl - A(v, "sup_fees")) < 0).sum())
    b = int(((sl - A(v, "sup_tc")) < 0).sum())
    log(f"    {LBL[v]:46} {a:9d}/{n:<3d} {b:9d}/{n:<3d} {a:11d}/{n:<3d}")
    M5[v] = dict(fees_only=a, fees_fund=b)
log("    (the third column is identical to the first BY CONSTRUCTION: with the")
log("     funding line zeroed, the only cost left IS the fee bill.  It is printed")
log("     to make the point unmissable -- a perfect carry forecast still leaves")
log("     the fees-only count untouched.)")
log("")

log("M6  the cost-widened executable band  [inf - TC_sub, sup + TC_super]")
log(f"    {'variant':46} {'frictionless':>13} {'fees only':>11} "
    f"{'fees+funding':>13} {'x frictionless':>15}")
M6 = {}
for v in VS:
    w0 = A(v, "sup") - A(v, "inf")
    w1 = w0 + A(v, "sup_fees") + A(v, "inf_fees")
    w2 = w0 + A(v, "sup_tc") + A(v, "inf_tc")
    M6[v] = dict(w0=float(w0.mean()), w1=float(w1.mean()), w2=float(w2.mean()))
    log(f"    {LBL[v]:46} {100*w0.mean():12.3f}% {100*w1.mean():10.3f}% "
        f"{100*w2.mean():12.3f}% {w2.mean()/w0.mean():15.3f}")
log("")

log("M7  IS THE PROBLEM THE ESTIMATOR AT ALL?  The tolerance curve of the")
log("    FRICTIONLESS slack distribution -- how much flat toll can it absorb?")
log("    This is computed from round 2's own uncosted slack, so no cost model and")
log("    no forward construction enters it.")
sl_f = 1e4 * A(VS[0], "slack_up")
log(f"    {'variant':46} {'mean':>9} {'median':>9} {'p25':>8} {'p10':>8} "
    f"{'p5':>8} {'p1':>8} {'min':>8}")
M7v = {}
for v in VS:
    s = 1e4 * A(v, "slack_up")
    M7v[v] = dict(mean=float(s.mean()), p1=float(np.percentile(s, 1)),
                  p5=float(np.percentile(s, 5)), min=float(s.min()))
    log(f"    {LBL[v]:46} {s.mean():9.1f} {np.median(s):9.1f} "
        f"{np.percentile(s,25):8.1f} {np.percentile(s,10):8.1f} "
        f"{np.percentile(s,5):8.1f} {np.percentile(s,1):8.1f} {s.min():8.1f}")
log("    ^ the FRICTIONLESS slack distribution barely moves across forwards: the")
log("      forward construction is not what puts mass at zero.")
log("")
log(f"    {'flat toll (bp)':>16} {'trials below it':>18} {'%':>8}")
M7 = {}
for toll in (0, 5, 10, 11, 20, 29, 40, 60, 100, 150, 175):
    c = int((sl_f < toll).sum())
    M7[str(toll)] = c
    log(f"    {toll:16d} {c:12d}/{n:<3d} {100.0*c/n:7.1f}%")
log("")
log(f"    {'target loss rate':>18} {'largest toll that achieves it (bp)':>38}")
M7b = {}
for tgt in (0.01, 0.05, 0.10, 0.20):
    q = float(np.percentile(sl_f, 100.0 * tgt))
    M7b[str(tgt)] = q
    log(f"    {100*tgt:17.0f}% {q:38.1f}")
log("")
log("    Read together: the toll a variant would have to reach to restore round 2's")
log("    1.1% loss rate is the 1st percentile of the frictionless slack, and the")
log("    option-fee bill ALONE (which no forward construction changes) is compared")
log("    against it in section 6 of the note.")
log("")

OUT = dict(n=n, variants=VS, M1=M1, M2=M2, M3=M3, M4=M4, M5=M5, M6=M6,
           M7=M7, M7b=M7b, M7v=M7v,
           frictionless=dict(mean_slack_bp=float(sl0.mean()),
                             n_neg=int((sl0 < 0).sum()),
                             p5=float(np.percentile(sl0, 5))))
with open(os.path.join(RES, f"fwd_report_{CCY}.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=float)
log(f"    -> results_crypto/fwd_report_{CCY}.json")
dump_log(f"fwd_report_{CCY}_log.txt")
