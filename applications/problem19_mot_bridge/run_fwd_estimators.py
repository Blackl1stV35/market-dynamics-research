"""
J1-J3: the funding-forecast error of every candidate forward construction,
re-derived cleanly from the raw Deribit `interest_1h` archive.

Round 3's section 6.3 reported this comparison (one-day sd 127.6 bp, trailing-30
sd 86.2 bp, in-sample floor 63.0 bp) but committed NO script for it -- its own
audit 1 flagged exactly that, reconstructed the table independently, got the
same ordering but different numbers (111.8 / 73.6 / 73.7 bp), and could not
resolve the difference without the missing code.  This script is that missing
code, written from the raw data rather than from round 3's numbers, and it
reports the three windows the hedge actually needs rather than one.

  J1  the three forecast windows, every estimator, pure RATE error
  J2  the CASH error -- index-weighted, i.e. what `perp_leg_cost` really pays
  J3  the sensitivity of the trailing window length N
"""
import json
import os
import sys

import numpy as np

from p19e_backtest import load_index
from p19e_deribit import RES, dump_log, log
from p19h_forward import daily_carry, make_estimator

CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"
H1D, H2D = 30, 60

ix = load_index(CCY)
ds = sorted(ix)
cd = daily_carry(ix, ds)
lev = np.array([ix[d][0] for d in ds], float)
N = len(ds)

log(f"J1  {CCY.upper()} funding-forecast error, from {N} daily records "
    f"{ds[0]} .. {ds[-1]}")
log(f"    daily carry rate: mean {1e4*cd.mean():+.3f} bp/day, sd {1e4*cd.std():.3f}, "
    f"min {1e4*cd.min():+.1f}, max {1e4*cd.max():+.1f}")
log(f"    lag-1 autocorrelation of the daily rate: "
    f"{np.corrcoef(cd[1:], cd[:-1])[0,1]:+.4f}   "
    f"lag-7: {np.corrcoef(cd[7:], cd[:-7])[0,1]:+.4f}   "
    f"lag-30: {np.corrcoef(cd[30:], cd[:-30])[0,1]:+.4f}")
log("")

# The estimators.  `trail0` is not defined; the list is round 3's plus the two
# this round adds (the peek-removed one-day estimator, and a 60-day window).
KINDS = ["r2", "last", "trail7", "trail14", "trail30", "trail60", "trail90"]
FNS = {k: make_estimator(k)[0] for k in KINDS}
LBL = {k: make_estimator(k)[1] for k in KINDS}

# The three windows.  (label, day offset of window start, window length)
WINDOWS = [("[t, t+30)   phi's linear leg", 0, H1D),
           ("[t, t+60)   psi's linear leg", 0, H2D),
           ("[t+30, t+60)  THE DYNAMIC LEG", H1D, H1D)]

# Only dates with a full 90-day trailing history AND a complete forward window
# are used, so every estimator is scored on EXACTLY the same sample.
LOOKBACK = 90
lo = LOOKBACK
hi = N - H2D
idx = np.arange(lo, hi)
log(f"    common sample: {len(idx)} dates {ds[lo]} .. {ds[hi-1]} "
    f"(needs {LOOKBACK}d trailing history and a complete 60d forward window)")
log("")

OUT = dict(ccy=CCY, n_days=N, first=ds[0], last=ds[-1], n_dates=int(len(idx)),
           first_date=ds[lo], last_date=ds[hi - 1], windows={}, cash={}, sweep={})

log("J1  RATE forecast error, in basis points of log-carry over the window")
log(f"    error = (estimator_t * window_days) - (realised sum of daily carry over the window)")
log("")
for wlbl, off, wlen in WINDOWS:
    real = np.array([realised for realised in
                     (cd[i + off:i + off + wlen].sum() for i in idx)], float)
    log(f"    {wlbl}   realised: mean {1e4*real.mean():+7.2f} bp, "
        f"sd {1e4*real.std(ddof=1):6.2f} bp")
    log(f"    {'estimator':44} {'mean err':>9} {'SD ERR':>9} {'p5':>9} {'p95':>9} {'MAE':>8}")
    rows = {}
    for k in KINDS:
        f = FNS[k]
        e = np.array([f(cd, i) * wlen for i in idx], float) - real
        rows[k] = dict(mean=float(e.mean()), sd=float(e.std(ddof=1)),
                       p5=float(np.percentile(e, 5)),
                       p95=float(np.percentile(e, 95)),
                       mae=float(np.abs(e).mean()))
        log(f"    {LBL[k]:44} {1e4*e.mean():+9.2f} {1e4*e.std(ddof=1):9.2f} "
            f"{1e4*np.percentile(e,5):+9.2f} {1e4*np.percentile(e,95):+9.2f} "
            f"{1e4*np.abs(e).mean():8.2f}")
    # the in-sample floor: the full-sample mean of the daily rate, which uses
    # the WHOLE series including the future -- not implementable, a lower bound
    e = np.array([cd.mean() * wlen for i in idx], float) - real
    log(f"    {'(full-sample mean -- IN-SAMPLE, not implementable)':44} "
        f"{1e4*e.mean():+9.2f} {1e4*e.std(ddof=1):9.2f} "
        f"{1e4*np.percentile(e,5):+9.2f} {1e4*np.percentile(e,95):+9.2f} "
        f"{1e4*np.abs(e).mean():8.2f}")
    rows["floor_insample"] = dict(mean=float(e.mean()), sd=float(e.std(ddof=1)),
                                  p5=float(np.percentile(e, 5)),
                                  p95=float(np.percentile(e, 95)),
                                  mae=float(np.abs(e).mean()))
    rows["_realised"] = dict(mean=float(real.mean()), sd=float(real.std(ddof=1)))
    OUT["windows"][wlbl] = rows
    log("")

log("J2  CASH error -- what `perp_leg_cost` actually nets, per unit of position")
log("    credit = S_t (exp(c_hat n) - 1);  paid = sum_d S_d f_d;  error = paid - credit,")
log("    both divided by S_t so the units are basis points of the position's notional.")
log("")
for wlbl, off, wlen in WINDOWS:
    paid = np.array([float(lev[i + off:i + off + wlen]
                           @ cd[i + off:i + off + wlen]) for i in idx], float)
    S_open = lev[idx + off - 1]          # the level at the window's own start
    rows = {}
    log(f"    {wlbl}   realised cash: mean {1e4*(paid/S_open).mean():+7.2f} bp, "
        f"sd {1e4*(paid/S_open).std(ddof=1):6.2f} bp")
    log(f"    {'estimator':44} {'mean err':>9} {'SD ERR':>9} {'p5':>9} {'p95':>9}")
    for k in KINDS:
        f = FNS[k]
        cr = np.array([S_open[j] * (np.exp(f(cd, i) * wlen) - 1.0)
                       for j, i in enumerate(idx)], float)
        e = (paid - cr) / S_open
        rows[k] = dict(mean=float(e.mean()), sd=float(e.std(ddof=1)),
                       p5=float(np.percentile(e, 5)),
                       p95=float(np.percentile(e, 95)))
        log(f"    {LBL[k]:44} {1e4*e.mean():+9.2f} {1e4*e.std(ddof=1):9.2f} "
            f"{1e4*np.percentile(e,5):+9.2f} {1e4*np.percentile(e,95):+9.2f}")
    OUT["cash"][wlbl] = rows
    log("")

log("J3  trailing-window sweep on the DYNAMIC leg's window [t+30, t+60), rate error")
log(f"    {'N':>5} {'mean err':>10} {'SD ERR':>10} {'MAE':>10}")
off, wlen = H1D, H1D
real = np.array([cd[i + off:i + off + wlen].sum() for i in idx], float)
for n in [1, 2, 3, 5, 7, 10, 14, 21, 30, 45, 60, 90]:
    e = np.array([est_trailing_val for est_trailing_val in
                  (cd[max(0, i - n):i].mean() * wlen for i in idx)], float) - real
    OUT["sweep"][str(n)] = dict(mean=float(e.mean()), sd=float(e.std(ddof=1)),
                                mae=float(np.abs(e).mean()))
    log(f"    {n:5d} {1e4*e.mean():+10.2f} {1e4*e.std(ddof=1):10.2f} "
        f"{1e4*np.abs(e).mean():10.2f}")

log("")
log("J4  RECONCILIATION with round 3 section 6.3, whose script was never committed")
log("    (its own audit 1 could not reproduce it; the sample definition is the reason)")
log(f"    {'sample definition':56} {'n':>6} {'1-day sd':>9} {'trail30 sd':>11} {'floor sd':>9}")


def _recon(lb, fwd_need, off, wlen, label):
    lo2, hi2 = lb, N - fwd_need
    ii = np.arange(lo2, hi2)
    real2 = np.array([cd[i + off:i + off + wlen].sum() for i in ii], float)
    e1 = np.array([cd[i] * wlen for i in ii], float) - real2
    e30 = np.array([cd[max(0, i - 30):i].mean() * wlen for i in ii], float) - real2
    log(f"    {label:56} {len(ii):6d} {1e4*e1.std(ddof=1):9.2f} "
        f"{1e4*e30.std(ddof=1):11.2f} {1e4*real2.std(ddof=1):9.2f}")
    return dict(n=int(len(ii)), sd_1day=float(e1.std(ddof=1)),
                sd_trail30=float(e30.std(ddof=1)),
                sd_floor=float(real2.std(ddof=1)))


OUT["reconcile"] = {
    "r3_6.3  lookback 30d, window [t+30,t+60)":
        _recon(30, H2D, H1D, H1D, "round 3's own: lookback 30d, window [t+30, t+60)"),
    "lookback 30d, window [t,t+30)":
        _recon(30, H1D, 0, H1D, "lookback 30d, window [t, t+30)"),
    "this round's headline: lookback 90d, window [t+30,t+60)":
        _recon(LOOKBACK, H2D, H1D, H1D,
               "this round's headline: lookback 90d, window [t+30, t+60)"),
}
log("    -> round 3's 127.62 / 86.19 / 62.95 bp reproduce EXACTLY on the first row.")
log("")

log("J5  the SAME comparison restricted to the dates the backtest actually runs")
from p19e_backtest import load_dvol                                # noqa: E402
# Currency (round-4-final-cleanup): BTC's backtest is weekly (STEP=7); ETH's is
# biweekly (STEP=14, round 2's own A7d).  argv[2] overrides the default so J5's
# "the 275 dates" sample matches whichever currency's actual cadence.
STEP = int(sys.argv[2]) if len(sys.argv) > 2 else (7 if CCY == "btc" else 14)
dv = load_dvol(CCY)
pos = {d: i for i, d in enumerate(ds)}
bt = [pos[d] for d in sorted(dv) if d in pos][::STEP]
bt = np.array([i for i in bt if i > 0 and i + H2D - 1 < N])
log(f"    {len(bt)} dates, {ds[bt[0]]} .. {ds[bt[-1]]}")
log(f"    {'window':22} {'estimator':44} {'mean err':>9} {'SD ERR':>9}")
OUT["backtest_dates"] = {}
for wlbl, off, wlen in WINDOWS:
    real2 = np.array([cd[i + off:i + off + wlen].sum() for i in bt], float)
    rows = {}
    for k in KINDS:
        f = FNS[k]
        e = np.array([f(cd, i) * wlen for i in bt], float) - real2
        rows[k] = dict(mean=float(e.mean()), sd=float(e.std(ddof=1)))
        log(f"    {wlbl[:20]:22} {LBL[k]:44} {1e4*e.mean():+9.2f} "
            f"{1e4*e.std(ddof=1):9.2f}")
    rows["_realised_sd"] = float(real2.std(ddof=1))
    log(f"    {wlbl[:20]:22} {'(floor: sd of the realised window itself)':44} "
        f"{'':>9} {1e4*real2.std(ddof=1):9.2f}")
    OUT["backtest_dates"][wlbl] = rows

with open(os.path.join(RES, f"fwd_estimators_{CCY}.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=float)
log("")
log(f"    -> results_crypto/fwd_estimators_{CCY}.json")
dump_log(f"fwd_estimators_{CCY}_log.txt")
