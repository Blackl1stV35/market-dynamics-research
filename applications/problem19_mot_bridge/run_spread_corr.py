"""
C8: the portfolio statistics of section 6, recomputed on the GRID-CORRECTED P&L
series of C7.

Section 6's original numbers are computed on the n = 96 books, and C7 shows that
a large part of the capped structure's tail at that grid is continuum-extension
error rather than economics.  Leaving section 6 uncorrected would overstate this
round's negative finding, which is exactly the failure mode this thread has
spent five rounds guarding against in the other direction.  So the same
statistics are recomputed with C7's refined trials substituted in.

Everything else is unchanged and imported: round 5's `max_drawdown` and `nw_se`,
the same rolling-window aggregation and the same iid permutation null.
"""
import json
import os
import sys

import numpy as np

from p19e_deribit import RES, dump_log, log
from p19i_core import H2D, max_drawdown, nw_se
from p19j_book import loss_stats

CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"
SEED = 20260824
rng = np.random.default_rng(SEED)

with open(os.path.join(RES, f"spread_refine_{CCY}.json")) as f:
    RF = json.load(f)
with open(os.path.join(RES, f"spread_backtest_{CCY}.json")) as f:
    CAD = int(json.load(f)["step"])
PER_YEAR = 365.25 / CAD
OVL = int(np.ceil(H2D / CAD)) - 1
WINDOWS = [1, 2, 4, 8, 9, 13, 26, 52] if CAD == 7 else [1, 2, 3, 4, 5, 7, 13, 26]
KQ = max(1, int(round(91.3 / CAD)))
names = list(RF["corrected"].keys())


def roll_sums(x, k):
    if k == 1:
        return x.copy()
    c = np.concatenate([[0.0], np.cumsum(x)])
    return c[k:] - c[:-k]


PN = {nm: np.array(RF["corrected"][nm]["fix_pnl_bp"], float) * 1e-4
      for nm in names}
n = PN[names[0]].size
log(f"C8  {CCY.upper()} portfolio statistics on the GRID-CORRECTED series")
log(f"    base grid n = {RF['base_n']}, tail trials re-solved at n = {RF['ns'][-1]}")
log(f"    {n} trials, cadence {CAD} d, overlap lag {OVL}")
log("")
log(f"    {'payoff':8} {'refined':>8} {'mean bp':>9} {'loss rate':>10} "
    f"{'p1 bp':>9} {'worst bp':>10}")
for nm in names:
    s = loss_stats(PN[nm])
    log(f"    {nm:8} {RF['corrected'][nm]['n_refined']:8d} {s['mean_bp']:9.1f} "
        f"{100*s['loss_rate']:9.1f}% {s['p1_bp']:9.1f} {s['worst_bp']:10.1f}")

log("")
log("    aggregation, corrected (iid null in brackets)")
log(f"    {'k':>4} " + " ".join(f"{nm:>17}" for nm in names))
AGG = {nm: [] for nm in names}
for k in WINDOWS:
    if k > n // 2:
        continue
    cells = []
    for nm in names:
        rs = roll_sums(PN[nm], k)
        pl = float((rs < 0).mean())
        hit = tot = 0
        for _ in range(4000 // max(1, k)):
            r2 = roll_sums(rng.permutation(PN[nm]), k)
            hit += int((r2 < 0).sum())
            tot += r2.size
        AGG[nm].append(dict(k=k, p_loss=pl, p_loss_iid=hit / tot,
                            worst_bp=1e4 * float(rs.min())))
        cells.append(f"{100*pl:6.2f}% ({100*hit/tot:5.2f}%)")
    log(f"    {k:4d} " + " ".join(f"{c:>17}" for c in cells))

log("")
log(f"    {'payoff':8} {'cum bp':>10} {'maxDD bp':>10} {'DD/mean':>9} "
    f"{'Sharpe iid':>11} {'Sharpe NW':>10} {'Sharpe nonov':>13}")
RISK = {}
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
    RISK[nm] = dict(cum_bp=1e4 * float(cum[-1]), maxdd_bp=1e4 * float(dd),
                    dd_over_mean=float(dd / p.mean()), sharpe_iid=sh_iid,
                    sharpe_nw=sh_nw, sharpe_nonoverlap=sh_nov,
                    maxdd_at=RF["dates"][dd_i])
    log(f"    {nm:8} {1e4*cum[-1]:10.1f} {1e4*dd:10.1f} {dd/p.mean():9.2f} "
        f"{sh_iid:11.2f} {sh_nw:10.2f} {sh_nov:13.2f}")

log("")
log("    circular block bootstrap on the corrected series, 3000 resamples")
BLOCK, NBOOT = 2 * (OVL + 1), 3000
BOOT = {}
log(f"    {'payoff':8} {'quantity':28} {'point':>9} {'p2.5':>9} {'p97.5':>9}")
for nm in names:
    p = PN[nm]
    nb = int(np.ceil(n / BLOCK))
    boot = np.empty((NBOOT, nb * BLOCK), float)
    for b in range(NBOOT):
        st = rng.integers(0, n, size=nb)
        boot[b] = p[((st[:, None] + np.arange(BLOCK)[None, :]) % n).ravel()]
    boot = boot[:, :n]
    BOOT[nm] = {}
    for fn, lab, pt in (
            (lambda x: 100 * float((x < 0).mean()), "single-trial loss rate %",
             100 * float((p < 0).mean())),
            (lambda x: 100 * float((roll_sums(x, KQ) < 0).mean()),
             f"P(loss) over k={KQ} (quarter) %",
             100 * float((roll_sums(p, KQ) < 0).mean())),
            (lambda x: 1e4 * max_drawdown(np.cumsum(x))[0], "max drawdown bp",
             1e4 * max_drawdown(np.cumsum(p))[0])):
        v = np.array([fn(boot[b]) for b in range(NBOOT)], float)
        lo, hi = float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))
        BOOT[nm][lab] = dict(point=float(pt), lo=lo, hi=hi)
        log(f"    {nm:8} {lab:28} {pt:9.2f} {lo:9.2f} {hi:9.2f}")

with open(os.path.join(RES, f"spread_corr_{CCY}.json"), "w") as f:
    json.dump(dict(ccy=CCY, n=n, cadence_d=CAD, names=names, aggregation=AGG,
                   risk=RISK, bootstrap=BOOT), f, indent=1, default=float)
log("")
log(f"    -> results_crypto/spread_corr_{CCY}.json")
dump_log(f"spread_corr_{CCY}_log.txt")
