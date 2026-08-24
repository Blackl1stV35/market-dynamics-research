"""
Q1-Q5: round 5's diversified-rolling-book treatment, applied to the CAPPED
structure and to the naked one side by side.

Every statistic is round 5's own -- `loss_stats`, `autocorr`, `nw_se`,
`max_drawdown`, the rolling-window aggregation, the iid permutation null and the
circular block bootstrap are all imported from `p19i_core` or reproduced from
`run_inst_portfolio.py` verbatim.  The ONLY thing that changes is which book is
fed in.

The question is narrow and worth stating so the answer is not over-read: round 5
already established that diversification takes the naked structure's 19.3%
single-trial loss rate to 0% at quarterly aggregation.  So the portfolio result
CANNOT be the news here.  What it can do is say whether the capped structure is
better, worse or the same as a risk object -- and, more usefully, whether its
Sharpe is high enough that the price gap in section 5 is the only thing standing
between it and deployment.
"""
import json
import os
import sys

import numpy as np

from p19e_deribit import RES, dump_log, log
from p19i_core import H2D, autocorr, max_drawdown, nw_se
from p19j_book import load_spread, loss_stats, payoff_names

CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"
TAG = sys.argv[2] if len(sys.argv) > 2 else ""
VARIANT = sys.argv[3] if len(sys.argv) > 3 else "futlock"
BUNDLE = sys.argv[4] if len(sys.argv) > 4 else "fees_funding"
SEED = 20260824
NPERM = 4000
rng = np.random.default_rng(SEED)


def roll_sums(x, k):
    if k == 1:
        return x.copy()
    c = np.concatenate([[0.0], np.cumsum(x)])
    return c[k:] - c[:-k]


names, meta = payoff_names(ccy=CCY, tag=TAG)
# The entry cadence is a property of the walk-forward that was actually run, not
# a constant: BTC is weekly (step 7) and ETH is BIWEEKLY (step 14, round 2's own
# A7d runtime decision).  Reading it from the record file rather than importing
# round 5's BTC constant is what keeps the book notional, the overlap lag and the
# Sharpe annualisation right on both assets.
CAD = int(meta["step"])
PER_YEAR = 365.25 / CAD
OVL = int(np.ceil(H2D / CAD)) - 1
NOTIONAL = H2D / CAD
WINDOWS = ([1, 2, 4, 8, 9, 13, 26, 52] if CAD == 7 else
           [1, 2, 3, 4, 5, 7, 13, 26])
KQ = max(1, int(round(91.3 / CAD)))      # trials in one calendar quarter
KY = max(1, int(round(365.25 / CAD)))    # trials in one calendar year
log(f"Q1  the diversified rolling book, {CCY.upper()}, variant {VARIANT}, "
    f"bundle {BUNDLE}")
log(f"    payoffs {', '.join(names)};  entry every {CAD} d, each trial "
    f"live {H2D} d, book notional {NOTIONAL:.3f} units, overlap lag {OVL}")
log("")

BK = {nm: load_spread(nm, VARIANT, BUNDLE, ccy=CCY, tag=TAG)[0] for nm in names}
PN = {nm: np.array([r["pnl"] for r in BK[nm]], float) for nm in names}
FR = {nm: np.array([r["slack_up"] for r in BK[nm]], float) for nm in names}
n = PN[names[0]].size

log(f"    {'payoff':8} {'':12} {'mean bp':>9} {'sd bp':>9} {'loss rate':>10} "
    f"{'p5 bp':>9} {'worst bp':>10}")
S1 = {}
for nm in names:
    s0, s1 = loss_stats(FR[nm]), loss_stats(PN[nm])
    S1[nm] = dict(frictionless=s0, net=s1)
    log(f"    {nm:8} {'FRICTIONLESS':12} {s0['mean_bp']:9.1f} {s0['sd_bp']:9.1f} "
        f"{100*s0['loss_rate']:9.1f}% {s0['p5_bp']:9.1f} {s0['worst_bp']:10.1f}")
    log(f"    {nm:8} {'NET OF COSTS':12} {s1['mean_bp']:9.1f} {s1['sd_bp']:9.1f} "
        f"{100*s1['loss_rate']:9.1f}% {s1['p5_bp']:9.1f} {s1['worst_bp']:10.1f}")

# ---------------------------------------------------------------------- Q2
log("")
log("Q2  AGGREGATION over k consecutive settlements.  'iid' reshuffles the SAME")
log("    trial P&Ls, destroying the overlap structure and nothing else.")
log(f"    {'k':>4} {'~calendar':>11} " + " ".join(
    f"{nm+' P(loss)':>16}" for nm in names))
LAB = ({1: "1 week", 2: "2 weeks", 4: "1 month", 8: "2 months", 9: "~1 book",
        13: "1 quarter", 26: "6 months", 52: "1 year"} if CAD == 7 else
       {1: "2 weeks", 2: "1 month", 3: "6 weeks", 4: "~1 book", 5: "10 weeks",
        7: "1 quarter", 13: "6 months", 26: "1 year"})
Q2 = {nm: [] for nm in names}
for k in WINDOWS:
    if k > n // 2:
        continue
    cells = []
    for nm in names:
        rs = roll_sums(PN[nm], k)
        pl = float((rs < 0).mean())
        hit = tot = 0
        for _ in range(NPERM // max(1, k)):
            r2 = roll_sums(rng.permutation(PN[nm]), k)
            hit += int((r2 < 0).sum())
            tot += r2.size
        pl_iid = hit / tot
        vif = float(rs.var(ddof=1) / (k * PN[nm].var(ddof=1)))
        Q2[nm].append(dict(k=k, n_windows=int(rs.size),
                           mean_bp=1e4 * float(rs.mean()),
                           sd_bp=1e4 * float(rs.std(ddof=1)), p_loss=pl,
                           p_loss_iid=pl_iid, vif=vif,
                           worst_bp=1e4 * float(rs.min())))
        cells.append(f"{100*pl:6.1f}% ({100*pl_iid:4.1f}%)")
    log(f"    {k:4d} {LAB.get(k, ''):>11} " + " ".join(f"{c:>16}" for c in cells))
log("    (the number in brackets is the iid null for the same k)")

# ---------------------------------------------------------------------- Q3
log("")
log("Q3  book-level risk statistics")
log(f"    {'payoff':8} {'cum bp':>10} {'maxDD bp':>10} {'DD/mean':>9} "
    f"{'Sharpe iid':>11} {'Sharpe NW':>10} {'Sharpe nonov':>13} {'yrs +':>7}")
Q3 = {}
for nm in names:
    p = PN[nm]
    cum = np.cumsum(p)
    dd, dd_i = max_drawdown(cum)
    lrv = nw_se(p, OVL) ** 2 * n
    sh_iid = float(p.mean() / p.std(ddof=1) * np.sqrt(PER_YEAR))
    sh_nw = float(p.mean() / np.sqrt(lrv) * np.sqrt(PER_YEAR))
    nblk = n // (OVL + 1)
    nov = roll_sums(p, OVL + 1)[::OVL + 1][:nblk]
    sh_nov = float(nov.mean() / nov.std(ddof=1) * np.sqrt(PER_YEAR / (OVL + 1)))
    years = sorted({r["t"].year for r in BK[nm]})
    ysum = {y: float(sum(r["pnl"] for r in BK[nm] if r["t"].year == y))
            for y in years}
    npos = sum(1 for y in years if ysum[y] > 0)
    Q3[nm] = dict(cum_bp=1e4 * float(cum[-1]), maxdd_bp=1e4 * float(dd),
                  dd_over_mean=float(dd / p.mean()), sharpe_iid=sh_iid,
                  sharpe_nw=sh_nw, sharpe_nonoverlap=sh_nov,
                  maxdd_at=BK[nm][dd_i]["t"].isoformat(),
                  vif=float(lrv / p.var(ddof=1)),
                  years_positive=npos, years=len(years),
                  yearly={str(y): 1e4 * ysum[y] for y in years},
                  cum_pnl_bp=[1e4 * float(x) for x in cum],
                  trial_dates=[r["t"].isoformat() for r in BK[nm]],
                  trial_pnl_bp=[1e4 * float(x) for x in p])
    log(f"    {nm:8} {1e4*cum[-1]:10.1f} {1e4*dd:10.1f} {dd/p.mean():9.2f} "
        f"{sh_iid:11.2f} {sh_nw:10.2f} {sh_nov:13.2f} {npos:4d}/{len(years):<2d}")

# ---------------------------------------------------------------------- Q4
log("")
log("Q4  circular block bootstrap, block = 2 position lives, 3000 resamples")
BLOCK = 2 * (OVL + 1)
NBOOT = 3000
Q4 = {}
log(f"    {'payoff':8} {'quantity':30} {'point':>9} {'p2.5':>9} {'p97.5':>9}")
for nm in names:
    p = PN[nm]
    nb = int(np.ceil(n / BLOCK))
    boot = np.empty((NBOOT, nb * BLOCK), float)
    for b in range(NBOOT):
        st = rng.integers(0, n, size=nb)
        idx = (st[:, None] + np.arange(BLOCK)[None, :]) % n
        boot[b] = p[idx.ravel()]
    boot = boot[:, :n]
    Q4[nm] = {}

    def bs(fn, label, pt):
        v = np.array([fn(boot[b]) for b in range(NBOOT)], float)
        lo, hi = float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))
        Q4[nm][label] = dict(point=float(pt), lo=lo, hi=hi)
        log(f"    {nm:8} {label:30} {pt:9.2f} {lo:9.2f} {hi:9.2f}")

    bs(lambda x: 100 * float((x < 0).mean()), "single-trial loss rate %",
       100 * float((p < 0).mean()))
    for k in (KQ, KY):
        bs(lambda x, k=k: 100 * float((roll_sums(x, k) < 0).mean()),
           f"P(loss) over k={k} ({'quarter' if k == KQ else 'year'}) %",
           100 * float((roll_sums(p, k) < 0).mean()))
    bs(lambda x: 1e4 * float(x.mean()), "mean trial P&L bp", 1e4 * p.mean())
    bs(lambda x: float(x.mean() / x.std(ddof=1) * np.sqrt(PER_YEAR)),
       "annualised Sharpe (iid)",
       float(p.mean() / p.std(ddof=1) * np.sqrt(PER_YEAR)))
    bs(lambda x: 1e4 * max_drawdown(np.cumsum(x))[0], "max drawdown bp",
       1e4 * max_drawdown(np.cumsum(p))[0])

out = dict(ccy=CCY, variant=VARIANT, bundle=BUNDLE, n=n, names=names,
           cadence_d=CAD, life_d=H2D, overlap_lag=OVL,
           book_notional=NOTIONAL, single_trial=S1, aggregation=Q2,
           risk=Q3, bootstrap=Q4, bootstrap_block=BLOCK)
p = os.path.join(RES, f"spread_portfolio_{CCY}_{VARIANT}_{BUNDLE}.json")
with open(p, "w") as f:
    json.dump(out, f, indent=1, default=float)
log("")
log(f"    -> results_crypto/{os.path.basename(p)}")
dump_log(f"spread_portfolio_{CCY}_{VARIANT}_{BUNDLE}_log.txt")
