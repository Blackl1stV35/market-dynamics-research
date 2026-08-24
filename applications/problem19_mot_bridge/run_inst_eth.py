"""
E1-E5: the ETH extension and the joint BTC+ETH book.

Rounds 3 and 4 costed BTC only.  Round 2 ran a full 138-date BIWEEKLY ETH
walk-forward and published its frictionless numbers (its section 5.4), but no
ETH trial has ever carried a cost.  E0 fixes that by running round 3's own
`run_fee_backtest.py` on `eth` -- the script already takes a currency argument
and already carries round 2's published ETH reference values for its own
equivalence check -- so ETH's costed P&L comes out of the SAME cost model, not
a transplanted BTC toll.

Two honest qualifiers, both stated before any number:

  * ETH inherits round 2's ONE-DAY-LOOK-AHEAD forward (round 4 section 1.4).
    `run_fee_backtest.py` hard-codes that construction and round 4's seven
    variants were built only for BTC.  Round 4 measured the peek as worth
    26 bp of funding-forecast dispersion IN THE FLATTERING DIRECTION, so ETH's
    numbers here should be read as mildly optimistic, exactly as round 3's
    published BTC numbers were.  The BTC comparison row in E2 is therefore
    round 3's `r2` variant, not round 4's `futlock`, so like is compared with
    like.
  * ETH's cadence is BIWEEKLY (round 2's A7d, a runtime decision), so its book
    carries 60/14 = 4.3 positions in flight against BTC's 8.6.  That is a
    genuinely different book, and E3 uses it rather than hiding it.
"""
import json
import os
import sys
from collections import defaultdict
from datetime import date, timedelta

import numpy as np

from p19e_deribit import RES, dump_log, log
from p19i_core import (autocorr, load_btc, loss_stats, max_drawdown, nw_se)

BUNDLE = sys.argv[1] if len(sys.argv) > 1 else "fees_funding"
FIELDS = {"fees_only": ("sup_fees",),
          "fees_funding": ("sup_fees", "sup_fund_net"),
          "harshest": ("sup_fees", "sup_fund_net", "sup_slip_abs"),
          "frictionless": ()}[BUNDLE]
H2D = 60
SEED = 20260824
rng = np.random.default_rng(SEED)


def _d(s):
    y, m, dd = (int(x) for x in s.split("-"))
    return date(y, m, dd)


def load_fee(ccy):
    with open(os.path.join(RES, f"fee_backtest_{ccy}.json")) as f:
        d = json.load(f)
    out = []
    for r in d["records"]:
        t = _d(r["t"])
        out.append(dict(t=t, E=t + timedelta(days=H2D), dvol=float(r["dvol"]),
                        sup=float(r["sup"]), inf=float(r["inf"]),
                        payoff=float(r["payoff"]),
                        slack_up=float(r["slack_up"]),
                        cost=float(sum(r[f] for f in FIELDS)),
                        fees=float(r["sup_fees"]),
                        fund_net=float(r["sup_fund_net"]),
                        pnl=float(r["slack_up"]) - float(sum(r[f] for f in FIELDS))))
    out.sort(key=lambda r: r["t"])
    return out, d


def roll_sums(x, k):
    if k == 1:
        return np.asarray(x, float).copy()
    c = np.concatenate([[0.0], np.cumsum(x)])
    return c[k:] - c[:-k]


def iid_null(p, k, ndraw=2500):
    hit = tot = 0
    for _ in range(ndraw // max(1, k)):
        r = roll_sums(rng.permutation(p), k)
        hit += int((r < 0).sum())
        tot += r.size
    return hit / tot


eth, ethraw = load_fee("eth")
btc3, _ = load_fee("btc")                      # round 3's r2 variant, like-for-like
btc4, _ = load_btc("futlock", BUNDLE)          # round 4's best-defensible variant

pe = np.array([r["pnl"] for r in eth], float)
p3 = np.array([r["pnl"] for r in btc3], float)
p4 = np.array([r["pnl"] for r in btc4], float)

log(f"E1  the ETH book, cost bundle {BUNDLE}")
log(f"    {len(eth)} trials, {eth[0]['t']} -> {eth[-1]['t']}, biweekly cadence, "
    f"{H2D} d life -> {H2D/14:.2f} positions in flight")
log("")
log(f"    {'':34} {'n':>5} {'mean bp':>9} {'sd bp':>9} {'loss':>7} {'rate':>8} "
    f"{'p5 bp':>9} {'worst bp':>10}")
for lbl, p in (("ETH, frictionless",
                np.array([r["slack_up"] for r in eth], float)),
               (f"ETH, {BUNDLE}", pe),
               ("BTC r2 (round 3), frictionless",
                np.array([r["slack_up"] for r in btc3], float)),
               (f"BTC r2 (round 3), {BUNDLE}", p3),
               (f"BTC futlock (round 4), {BUNDLE}", p4)):
    s = loss_stats(p)
    log(f"    {lbl:34} {s['n']:5d} {s['mean_bp']:9.1f} {s['sd_bp']:9.1f} "
        f"{s['n_loss']:7d} {100*s['loss_rate']:7.1f}% {s['p5_bp']:9.1f} "
        f"{s['worst_bp']:10.1f}")

# --------------------------------------------------------------------------
# E2  does ETH's own book diversify the way BTC's does?
# --------------------------------------------------------------------------
log("")
log("E2  aggregation over k consecutive ETH settlements (k=1 is 14 d, not 7 d)")
log(f"    {'k':>4} {'~days':>7} {'windows':>8} {'mean bp':>9} {'sd bp':>9} "
    f"{'P(loss)':>9} {'iid null':>9} {'VIF':>7} {'worst bp':>10}")
e2 = []
for k in [1, 2, 3, 4, 6, 13, 26]:
    if k > len(pe) // 2:
        continue
    rs = roll_sums(pe, k)
    row = dict(k=k, days=14 * k, n_windows=int(rs.size),
               mean_bp=1e4 * float(rs.mean()), sd_bp=1e4 * float(rs.std(ddof=1)),
               p_loss=float((rs < 0).mean()), p_loss_iid=iid_null(pe, k),
               vif=float(rs.var(ddof=1) / (k * pe.var(ddof=1))),
               worst_bp=1e4 * float(rs.min()))
    e2.append(row)
    log(f"    {k:4d} {14*k:7d} {rs.size:8d} {row['mean_bp']:9.1f} "
        f"{row['sd_bp']:9.1f} {100*row['p_loss']:8.1f}% "
        f"{100*row['p_loss_iid']:8.1f}% {row['vif']:7.2f} {row['worst_bp']:10.1f}")

ac_e = autocorr(pe, 12)
log("")
log(f"    ETH autocorrelation, lags 0..8 (overlap ends at lag "
    f"{int(np.ceil(H2D/14))-1}): " + " ".join(f"{x:+.2f}" for x in ac_e[:9]))

# --------------------------------------------------------------------------
# E3  the cross-asset correlation -- the whole point of a joint book
# --------------------------------------------------------------------------
bt = {r["t"]: r["pnl"] for r in btc3}
bt4 = {r["t"]: r["pnl"] for r in btc4}
common = [r["t"] for r in eth if r["t"] in bt]
xe = np.array([r["pnl"] for r in eth if r["t"] in bt], float)
xb = np.array([bt[t] for t in common], float)
xb4 = np.array([bt4[t] for t in common if t in bt4], float)
rho = float(np.corrcoef(xe, xb)[0, 1])
xe_f = np.array([r["slack_up"] for r in eth if r["t"] in bt], float)
xb_f = np.array([r["slack_up"] for r in btc3 if r["t"] in set(common)], float)
rho_f = float(np.corrcoef(xe_f, xb_f)[0, 1])

log("")
log(f"E3  cross-asset correlation on {len(common)} shared entry dates")
log(f"    corr(ETH P&L, BTC P&L), {BUNDLE:14} = {rho:+.3f}")
log(f"    corr(ETH slack, BTC slack), frictionless = {rho_f:+.3f}")
log(f"    corr(ETH P&L, BTC futlock P&L)          = "
    f"{float(np.corrcoef(xe[:xb4.size], xb4)[0,1]):+.3f}")
log("")
log("    a 50/50 joint book on those dates, half a unit of notional in each:")
log(f"    {'':26} {'n':>5} {'mean bp':>9} {'sd bp':>9} {'loss':>7} {'rate':>8} "
    f"{'worst bp':>10}")
joint = 0.5 * (xe + xb)
for lbl, p in (("BTC leg alone", xb), ("ETH leg alone", xe),
               ("50/50 joint book", joint)):
    s = loss_stats(p)
    log(f"    {lbl:26} {s['n']:5d} {s['mean_bp']:9.1f} {s['sd_bp']:9.1f} "
        f"{s['n_loss']:7d} {100*s['loss_rate']:7.1f}% {s['worst_bp']:10.1f}")
sd_ind = float(np.sqrt(0.25 * (xb.var(ddof=1) + xe.var(ddof=1))))
log(f"    sd if the two legs were INDEPENDENT      = {1e4*sd_ind:9.1f} bp")
log(f"    sd actually realised                     = "
    f"{1e4*joint.std(ddof=1):9.1f} bp   "
    f"({joint.std(ddof=1)/sd_ind:.2f} x the independent figure)")

log("")
log("E4  the joint book aggregated, against each single-asset book")
log(f"    {'book':20} {'k':>3} {'windows':>8} {'P(loss)':>9} {'iid null':>9} "
    f"{'mean bp':>9} {'worst bp':>10}")
e4 = []
for lbl, p in (("BTC alone", xb), ("ETH alone", xe), ("50/50 joint", joint)):
    for k in [1, 2, 3, 6]:
        rs = roll_sums(p, k)
        row = dict(book=lbl, k=k, n_windows=int(rs.size),
                   p_loss=float((rs < 0).mean()), p_loss_iid=iid_null(p, k),
                   mean_bp=1e4 * float(rs.mean()),
                   worst_bp=1e4 * float(rs.min()))
        e4.append(row)
        log(f"    {lbl:20} {k:3d} {rs.size:8d} {100*row['p_loss']:8.1f}% "
            f"{100*row['p_loss_iid']:8.1f}% {row['mean_bp']:9.1f} "
            f"{row['worst_bp']:10.1f}")

# --------------------------------------------------------------------------
# E5  the flat-toll tolerance curve on ETH, round 4 section 6.1's own test
# --------------------------------------------------------------------------
log("")
log("E5  round 4 section 6.1's tolerance curve, on ETH's own frictionless slack")
log("    (how large a flat toll ETH's pathwise margin can absorb)")
fs_e = np.array([r["slack_up"] for r in eth], float)
fs_b = np.array([r["slack_up"] for r in btc3], float)
TOLLS = [0, 5, 10, 20, 29, 40, 60, 100]
log(f"    {'toll bp':>9} " + " ".join(f"{t:>7d}" for t in TOLLS))
e5 = {}
for lbl, p in (("ETH", fs_e), ("BTC", fs_b)):
    cnt = [int((p - t * 1e-4 < 0).sum()) for t in TOLLS]
    e5[lbl] = dict(tolls_bp=TOLLS, n=int(p.size), count=cnt,
                   rate=[c / p.size for c in cnt])
    log(f"    {lbl+' losers':>9} " + " ".join(f"{c:7d}" for c in cnt))
    log(f"    {lbl+' rate':>9} " + " ".join(f"{100*c/p.size:6.1f}%" for c in cnt))
log(f"    ETH p1/p5/p25 of frictionless slack = "
    f"{1e4*np.percentile(fs_e,1):.1f} / {1e4*np.percentile(fs_e,5):.1f} / "
    f"{1e4*np.percentile(fs_e,25):.1f} bp")
log(f"    BTC p1/p5/p25 of frictionless slack = "
    f"{1e4*np.percentile(fs_b,1):.1f} / {1e4*np.percentile(fs_b,5):.1f} / "
    f"{1e4*np.percentile(fs_b,25):.1f} bp")

out = dict(bundle=BUNDLE, n_eth=len(eth), n_btc=len(btc3),
           eth_dates=[r["t"].isoformat() for r in eth],
           eth_pnl_bp=[1e4 * float(x) for x in pe],
           eth_frictionless_bp=[1e4 * float(x) for x in fs_e],
           single_trial=dict(
               eth=loss_stats(pe), eth_frictionless=loss_stats(fs_e),
               btc_r2=loss_stats(p3), btc_r2_frictionless=loss_stats(fs_b),
               btc_futlock=loss_stats(p4)),
           eth_aggregation=e2, eth_autocorr=ac_e,
           cross=dict(n_common=len(common),
                      dates=[t.isoformat() for t in common],
                      rho_pnl=rho, rho_frictionless=rho_f,
                      btc_leg_bp=[1e4 * float(x) for x in xb],
                      eth_leg_bp=[1e4 * float(x) for x in xe],
                      joint_bp=[1e4 * float(x) for x in joint],
                      sd_independent_bp=1e4 * sd_ind,
                      sd_realised_bp=1e4 * float(joint.std(ddof=1)),
                      btc=loss_stats(xb), eth=loss_stats(xe),
                      joint=loss_stats(joint)),
           joint_aggregation=e4, tolerance=e5)
with open(os.path.join(RES, f"inst_eth_{BUNDLE}.json"), "w") as f:
    json.dump(out, f, indent=1, default=float)
log("")
log(f"    -> results_crypto/inst_eth_{BUNDLE}.json")
dump_log(f"inst_eth_{BUNDLE}_log.txt")
