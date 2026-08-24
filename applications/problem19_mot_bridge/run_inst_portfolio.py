"""
P1-P5: the diversified rolling book.

The institutional principle under test is the first of the two the task names:
a market maker never relies on any single trade's outcome, because many
overlapping, staggered positions let the LAW OF LARGE NUMBERS do the risk
management a single-trade pathwise guarantee was trying to do mathematically.

Round 2-4's structure runs t -> t+30 -> t+60 on a WEEKLY entry cadence, so the
book carries 60/7 = 8.57 units of notional at any instant and 8 or 9 trials are
simultaneously in flight.  This script measures whether that actually helps.

ACCOUNTING, stated before any number.  P&L is recognised at SETTLEMENT (E_i =
t_i + 60 d).  There are NO intra-life marks in this repository -- round 2's A3
records that Deribit publishes no historical option chain at all -- so a
mark-to-market equity curve cannot be built without inventing the marks.  Under
settlement accounting with a weekly cadence, exactly ONE trial settles per week,
so a "losing week" is definitionally a losing trial and diversification cannot
show up at that frequency.  It shows up in the AGGREGATE over a window, which is
what P2 measures, and P4 says what the missing marks cost.

The honest core of the round is P3: these trials are NOT independent.  Adjacent
entries' [t+30, t+60] windows overlap by up to 53 of 60 days, so a naive
sqrt(N) benefit is not available and the real benefit has to be measured.
"""
import json
import os
import sys
from datetime import timedelta

import numpy as np

from p19e_deribit import RES, dump_log, log
from p19i_core import (BOOK_NOTIONAL, CADENCE_D, H2D, autocorr, load_btc,
                       loss_stats, max_drawdown, nw_se)

VARIANT = sys.argv[1] if len(sys.argv) > 1 else "futlock"
BUNDLE = sys.argv[2] if len(sys.argv) > 2 else "fees_funding"
SEED = 20260824
WINDOWS = [1, 2, 4, 8, 9, 13, 26, 52]
PER_YEAR = 365.25 / CADENCE_D            # 52.18 trials per year

book, raw = load_btc(VARIANT, BUNDLE)
pnl = np.array([r["pnl"] for r in book], float)
n = pnl.size
fric = np.array([r["slack_up"] for r in book], float)

log(f"P1  the book, variant {VARIANT}, cost bundle {BUNDLE}")
log(f"    {n} trials, {book[0]['t']} -> {book[-1]['t']}, entry every "
    f"{CADENCE_D} d, each trial live {H2D} d")

# concurrency: how many trials are actually open at each entry date
conc = []
for r in book:
    c = sum(1 for s in book if s["t"] <= r["t"] < s["E"])
    conc.append(c)
conc = np.array(conc, int)
log(f"    positions simultaneously in flight: min {conc.min()}, "
    f"median {int(np.median(conc))}, max {conc.max()}, "
    f"book notional {BOOK_NOTIONAL:.3f} units")

s1 = loss_stats(pnl)
s0 = loss_stats(fric)
log("")
log(f"    {'':28} {'mean bp':>9} {'sd bp':>9} {'loss rate':>10} {'p5 bp':>9} {'worst bp':>10}")
log(f"    {'single trial, FRICTIONLESS':28} {s0['mean_bp']:9.1f} {s0['sd_bp']:9.1f} "
    f"{100*s0['loss_rate']:9.1f}% {s0['p5_bp']:9.1f} {s0['worst_bp']:10.1f}")
log(f"    {'single trial, NET OF COSTS':28} {s1['mean_bp']:9.1f} {s1['sd_bp']:9.1f} "
    f"{100*s1['loss_rate']:9.1f}% {s1['p5_bp']:9.1f} {s1['worst_bp']:10.1f}")

# --------------------------------------------------------------------------
# P2  aggregation -- does the loss rate fall the way independence predicts?
# --------------------------------------------------------------------------
rng = np.random.default_rng(SEED)
NPERM = 4000


def roll_sums(x, k):
    if k == 1:
        return x.copy()
    c = np.concatenate([[0.0], np.cumsum(x)])
    return c[k:] - c[:-k]


log("")
log("P2  AGGREGATION over k consecutive settlements (the book's own P&L over a")
log("    window).  'iid null' reshuffles the SAME 275 trial P&Ls in random order,")
log("    destroying the overlap structure and nothing else, so the gap between")
log("    the two columns is exactly the price of correlation.")
log("")
log(f"    {'k':>4} {'~calendar':>11} {'n windows':>10} {'mean bp':>9} {'sd bp':>9} "
    f"{'P(loss)':>9} {'iid null':>9} {'VIF':>7} {'N_eff':>7} {'worst bp':>10}")

p2 = []
for k in WINDOWS:
    if k > n // 2:
        continue
    rs = roll_sums(pnl, k)
    pl = float((rs < 0).mean())
    # iid null: same marginal distribution, order destroyed
    hit = 0
    tot = 0
    for _ in range(NPERM // max(1, k)):
        sh = rng.permutation(pnl)
        r2 = roll_sums(sh, k)
        hit += int((r2 < 0).sum())
        tot += r2.size
    pl_iid = hit / tot
    vif = float(rs.var(ddof=1) / (k * pnl.var(ddof=1)))
    neff = k / vif
    row = dict(k=k, days=k * CADENCE_D, n_windows=int(rs.size),
               mean_bp=1e4 * float(rs.mean()), sd_bp=1e4 * float(rs.std(ddof=1)),
               p_loss=pl, p_loss_iid=pl_iid, vif=vif, n_eff=float(neff),
               worst_bp=1e4 * float(rs.min()))
    p2.append(row)
    lab = {1: "1 week", 2: "2 weeks", 4: "1 month", 8: "2 months",
           9: "~1 book", 13: "1 quarter", 26: "6 months", 52: "1 year"}.get(k, "")
    log(f"    {k:4d} {lab:>11} {rs.size:10d} {1e4*rs.mean():9.1f} "
        f"{1e4*rs.std(ddof=1):9.1f} {100*pl:8.1f}% {100*pl_iid:8.1f}% "
        f"{vif:7.2f} {neff:7.2f} {1e4*rs.min():10.1f}")

# --------------------------------------------------------------------------
# P3  the correlation structure, measured rather than assumed
# --------------------------------------------------------------------------
MAXLAG = 20
ac = autocorr(pnl, MAXLAG)
ac_f = autocorr(fric, MAXLAG)
OVL = int(np.ceil(H2D / CADENCE_D)) - 1          # last lag whose windows overlap
log("")
log("P3  the realised correlation structure of the trial P&L series")
log(f"    trials at lag <= {OVL} have OVERLAPPING [t+30, t+60] windows "
    f"(60 d life, {CADENCE_D} d cadence); lag {OVL+1} and beyond do not.")
log("")
log(f"    {'lag':>4} {'overlap d':>10} {'rho net':>9} {'rho frictionless':>18}")
for L in range(0, MAXLAG + 1):
    ov = max(0, H2D - L * CADENCE_D)
    log(f"    {L:4d} {ov:10d} {ac[L]:9.3f} {ac_f[L]:18.3f}")

sum_ov = float(sum(ac[1:OVL + 1]))
sum_no = float(sum(ac[OVL + 1:]))
log("")
log(f"    sum of rho over OVERLAPPING lags 1..{OVL}     = {sum_ov:+.3f}")
log(f"    sum of rho over NON-overlapping lags {OVL+1}..{MAXLAG} = {sum_no:+.3f}")
log(f"    implied variance inflation 1 + 2*sum(1..{OVL})   = {1+2*sum_ov:.3f}")

# --------------------------------------------------------------------------
# P4  book-level risk statistics
# --------------------------------------------------------------------------
cum = np.cumsum(pnl)
dd, dd_i = max_drawdown(cum)
lrv17 = nw_se(pnl, 17) ** 2 * n            # long-run variance of the mean * n
lrv9 = nw_se(pnl, OVL) ** 2 * n
sh_iid = float(pnl.mean() / pnl.std(ddof=1) * np.sqrt(PER_YEAR))
sh_nw17 = float(pnl.mean() / np.sqrt(lrv17) * np.sqrt(PER_YEAR))
sh_nw9 = float(pnl.mean() / np.sqrt(lrv9) * np.sqrt(PER_YEAR))

years = sorted({r["t"].year for r in book})
ysum = {y: float(sum(r["pnl"] for r in book if r["t"].year == y)) for y in years}
ycnt = {y: sum(1 for r in book if r["t"].year == y) for y in years}

log("")
log("P4  book-level risk statistics")
log(f"    cumulative P&L over {n} trials         = {1e4*cum[-1]:10.1f} bp of notional")
log(f"    mean per trial                         = {1e4*pnl.mean():10.1f} bp")
log(f"    max drawdown of the settled-P&L curve  = {1e4*dd:10.1f} bp  "
    f"(at trial {dd_i}, {book[dd_i]['t']})")
log(f"    ... as a multiple of mean trial P&L    = {dd/pnl.mean():10.2f} x")
log(f"    ... as a fraction of book notional     = {100*dd/BOOK_NOTIONAL:10.2f} % of "
    f"{BOOK_NOTIONAL:.2f} units in flight")
log("")
log(f"    annualised Sharpe, iid assumption      = {sh_iid:10.2f}   (NOT usable -- see P3)")
log(f"    annualised Sharpe, NW lag {OVL:2d} (overlap) = {sh_nw9:10.2f}")
log(f"    annualised Sharpe, NW lag 17 (round 2's) = {sh_nw17:8.2f}")
log(f"    variance inflation from overlap        = {lrv9/pnl.var(ddof=1):10.2f} x "
    f"(lag {OVL}), {lrv17/pnl.var(ddof=1):.2f} x (lag 17)")
log("")
log(f"    {'year':>6} {'trials':>7} {'sum bp':>10} {'per trial':>10}")
for y in years:
    log(f"    {y:6d} {ycnt[y]:7d} {1e4*ysum[y]:10.1f} {1e4*ysum[y]/ycnt[y]:10.1f}")
log(f"    calendar years positive: {sum(1 for y in years if ysum[y] > 0)}/{len(years)}")

# --------------------------------------------------------------------------
# P5  the same on every variant x bundle, so nothing rests on one choice
# --------------------------------------------------------------------------
log("")
log("P5  robustness of the aggregation result across round 4's own variants")
log(f"    {'variant':10} {'bundle':15} {'k=1':>8} {'k=4':>8} {'k=13':>8} "
    f"{'k=52':>8} {'k=4 iid':>9} {'k=13 iid':>9}")
p5 = []
for var in ["r2", "last", "trail30", "fut", "futlock"]:
    for bd in ["fees_only", "fees_funding", "harshest"]:
        bk, _ = load_btc(var, bd)
        p = np.array([r["pnl"] for r in bk], float)
        row = dict(variant=var, bundle=bd)
        for k in [1, 4, 13, 52]:
            rs = roll_sums(p, k)
            row[f"p_loss_k{k}"] = float((rs < 0).mean())
        for k in [4, 13]:
            hit = tot = 0
            for _ in range(600):
                r2 = roll_sums(rng.permutation(p), k)
                hit += int((r2 < 0).sum())
                tot += r2.size
            row[f"p_loss_iid_k{k}"] = hit / tot
        p5.append(row)
        log(f"    {var:10} {bd:15} {100*row['p_loss_k1']:7.1f}% "
            f"{100*row['p_loss_k4']:7.1f}% {100*row['p_loss_k13']:7.1f}% "
            f"{100*row['p_loss_k52']:7.1f}% {100*row['p_loss_iid_k4']:8.1f}% "
            f"{100*row['p_loss_iid_k13']:8.1f}%")

# --------------------------------------------------------------------------
# P6  how much of P2 and P4 is 5.3 years of one asset?  block bootstrap
# --------------------------------------------------------------------------
# crypto round 1's A6 records that 60-day windows sampled weekly carry only
# ~33 independent observations across the 275 dates.  A circular block
# bootstrap with a block long enough to contain a whole overlap span is the
# honest way to put an interval on every number above.  A zero count is given
# a rule-of-three upper bound on the EFFECTIVE sample, not the nominal one.
BLOCK = 2 * (OVL + 1)                     # 18 trials = 126 d, > 2 lives
NBOOT = 3000
nb = int(np.ceil(n / BLOCK))
boot = np.empty((NBOOT, nb * BLOCK), float)
for b in range(NBOOT):
    st = rng.integers(0, n, size=nb)
    idx = (st[:, None] + np.arange(BLOCK)[None, :]) % n
    boot[b] = pnl[idx.ravel()]
boot = boot[:, :n]

log("")
log(f"P6  circular block bootstrap, block = {BLOCK} trials ({BLOCK*CADENCE_D} d, "
    f"> 2 position lives), {NBOOT} resamples")
log("    this is the interval every number in P2 and P4 should be read inside.")
log("")
log(f"    {'quantity':34} {'point':>10} {'boot p2.5':>10} {'boot p97.5':>11}")
p6 = {}


def bstat(fn, label, pt, fmt="{:10.2f}"):
    v = np.array([fn(boot[b]) for b in range(NBOOT)], float)
    lo, hi = float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))
    p6[label] = dict(point=float(pt), lo=lo, hi=hi)
    log(f"    {label:34} " + fmt.format(pt) + " " + fmt.format(lo) + " "
        + fmt.format(hi))


bstat(lambda x: 100 * float((x < 0).mean()), "single-trial loss rate %",
      100 * s1["loss_rate"])
for k in [4, 13, 52]:
    bstat(lambda x, k=k: 100 * float((roll_sums(x, k) < 0).mean()),
          f"P(loss) over k={k} settlements %",
          100 * float((roll_sums(pnl, k) < 0).mean()))
bstat(lambda x: 1e4 * float(x.mean()), "mean trial P&L, bp", 1e4 * pnl.mean())
bstat(lambda x: float(x.mean() / x.std(ddof=1) * np.sqrt(PER_YEAR)),
      "annualised Sharpe (iid formula)", sh_iid)
bstat(lambda x: float(x.mean() / np.sqrt(nw_se(x, OVL) ** 2 * x.size)
                      * np.sqrt(PER_YEAR)),
      f"annualised Sharpe (NW lag {OVL})", sh_nw9)
# and the same from strictly NON-OVERLAPPING blocks, which needs no correction
nblk = n // (OVL + 1)
nov = roll_sums(pnl, OVL + 1)[::OVL + 1][:nblk]
sh_nov = float(nov.mean() / nov.std(ddof=1) * np.sqrt(PER_YEAR / (OVL + 1)))
p6["sharpe_nonoverlapping_blocks"] = dict(
    point=sh_nov, n_blocks=int(nblk), block_trials=OVL + 1)
log(f"    {'annualised Sharpe, NON-OVERLAP blocks':34} {sh_nov:10.2f} "
    f"(from {nblk} disjoint {(OVL+1)*CADENCE_D}-day blocks)")
bstat(lambda x: 1e4 * max_drawdown(np.cumsum(x))[0], "max drawdown, bp", 1e4 * dd)

n_eff_obs = n / (lrv9 / pnl.var(ddof=1))
log("")
log(f"    effective independent trials  n/VIF = {n_eff_obs:.0f} of {n} nominal")
log(f"    effective independent QUARTERS      = {n_eff_obs/13:.1f}")
log(f"    rule-of-three upper bound on a 0/263 quarterly loss count, using the")
log(f"    EFFECTIVE count: 3/{n_eff_obs/13:.1f} = {300*13/n_eff_obs:.1f}% -- a")
log(f"    zero here is NOT evidence of a zero probability.")

out = dict(
    variant=VARIANT, bundle=BUNDLE, n=n, cadence_d=CADENCE_D, life_d=H2D,
    bootstrap=p6, bootstrap_block=BLOCK, n_eff_obs=float(n_eff_obs),
    book_notional=BOOK_NOTIONAL, overlap_lag=OVL,
    concurrency=dict(min=int(conc.min()), median=float(np.median(conc)),
                     max=int(conc.max())),
    single_trial=s1, single_trial_frictionless=s0,
    aggregation=p2, autocorr_net=ac, autocorr_frictionless=ac_f,
    sum_rho_overlap=sum_ov, sum_rho_beyond=sum_no,
    cum_pnl_bp=[1e4 * float(x) for x in cum],
    trial_dates=[r["t"].isoformat() for r in book],
    trial_pnl_bp=[1e4 * float(x) for x in pnl],
    trial_frictionless_bp=[1e4 * float(x) for x in fric],
    max_drawdown_bp=1e4 * dd, max_drawdown_at=book[dd_i]["t"].isoformat(),
    sharpe_iid=sh_iid, sharpe_nw_overlap=sh_nw9, sharpe_nw17=sh_nw17,
    yearly={str(y): dict(n=ycnt[y], sum_bp=1e4 * ysum[y]) for y in years},
    variant_sweep=p5,
)
with open(os.path.join(RES, f"inst_portfolio_{VARIANT}_{BUNDLE}.json"), "w") as f:
    json.dump(out, f, indent=1, default=float)
log("")
log(f"    -> results_crypto/inst_portfolio_{VARIANT}_{BUNDLE}.json")
dump_log(f"inst_portfolio_{VARIANT}_{BUNDLE}_log.txt")
