"""
S2: the WALK-FORWARD HISTORICAL BACKTEST of the 2-leg forward-start structure.

Round 1's `run_crypto_hedge.py` harness, reused essentially unchanged -- the same
275 weekly dates, the same real DVOL / real index / real ex-ante carry, the same
self-similar SVI rescaling, the same dual-to-semi-static-hedge extraction.  What
changes is the PAYOFF: a forward-start CALL (the structure the SPX 32% headline
refers to) instead of a capped-and-floored cliquet leg.  The cliquet leg is run
alongside on the identical dates so that this round's numbers tie numerically to
round 1's published section 7 figures.

NO LOOK-AHEAD, itemised (round 1's discipline, restated because the strike is new):
  * `DVOL_t` is the 00:00-UTC OPEN of the day-t candle -- observable at t.
  * `S_t` is the last hourly index print before 00:00 of day t.
  * the carry is the funding rate observed ON day t, annualised -- ex ante.
  * the STRIKE `k_t` is a function of `DVOL_t` alone (through the calibrated
    slice's own ATM total variance), so it too is fixed at t.
  * `S_{t+30}`, `S_{t+60}` enter ONLY through the realised payoff and the
    realised hedge value -- never through the bound or the strike.
  * the FROZEN SMILE SHAPE is the one place information from 2026-08-23 enters a
    2021 date.  This is round 1's main approximation, flagged there and flagged
    again here; S3 re-measures its impact exactly as round 1's H5 did.

  D1  the panel, the strike rule, and the per-date band
  D2  the historical distribution of band widths, and how it moves with DVOL
  D3  the measure-free check: does the realised mean payoff sit inside the mean band?
  D4  hedge domination on the realised path, and the slack
  D5  the same four things for round 1's capped/floored leg, for continuity
"""
import json
import os
import sys
from datetime import date

import numpy as np

from p19b_svi import bs76, durrleman_g, svi_w
from p19e_backtest import load_dvol, load_index, nw_se
from p19e_deribit import RES, dump_log, load_chain, log, spot_index
from p19e_hedge import (calibrate_to_dvol, hedge_value_at, leg_hedge,
                        logcontract_vol, marginals_for, scale_theta)
from p19e_slices import build_slice, fit_slice
from p19f_shortchain import (SPX_FS, fit_slices_cached, leg_sigma,
                             walk_forward)

CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"
NGRID = int(sys.argv[2]) if len(sys.argv) > 2 else 96
SHAPE_EXP = date(2026, 9, 25)
CAP = 0.1417
H1D, H2D = 30, 60
# Weekly for BTC.  ETH is run at STEP = 14 purely on runtime: 60-day windows
# overlap so heavily that 275 weekly dates carry only ~33 independent
# observations, and halving the sample costs essentially no information while
# halving the LP count.  Stated rather than hidden.
STEP = int(sys.argv[3]) if len(sys.argv) > 3 else 7

Z_SPX = (SPX_FS["k"] - 1.0) / leg_sigma(SPX_FS["T1"], SPX_FS["T2"], SPX_FS["fwd_vol"])

rows, asof, stamp = load_chain(CCY)
S0 = spot_index(CCY)
sl0 = fit_slices_cached(rows, [SHAPE_EXP], S0, asof.date(), stamp, CCY, RES)[0]
TH0 = tuple(sl0["svi"]["theta"])

log(f"D1  {CCY.upper()} 2-leg forward-start walk-forward backtest, grid n = {NGRID}")
log(f"    shape source: real {sl0['expiry']} {CCY.upper()} slice, dte {sl0['dte']}, "
    f"log-contract vol {100*logcontract_vol(TH0):.2f}% (ATM {100*sl0['svi']['atm_iv']:.2f}%)")
log(f"    strike rule (EX ANTE):  k_t = 1 + z * sigma_t,  z = {Z_SPX:+.4f} (SPX's own"
    f" moneyness in leg-sigma units),")
log(f"                            sigma_t = sqrt(ATM total variance of the DVOL_t-calibrated 30d slice)")
log(f"    leg = [t+{H1D}d, t+{H2D}d];  the calibrated 60d slice is the 30d one with total variance x2")

dv = load_dvol(CCY)
ix = load_index(CCY)
ds = sorted(ix)
pos = {d: i for i, d in enumerate(ds)}
dates = [d for d in sorted(dv) if d in pos]

def run(shape_theta, tag, n=NGRID, step=STEP, verbose=True):
    return walk_forward(dv, ix, ds, pos, dates, shape_theta, Z_SPX, n, CAP,
                        h1=H1D, h2=H2D, step=step, tag=tag, verbose=verbose)


def report(recs, nm, label, out):
    n = len(recs)
    sup = np.array([r[f"{nm}_sup"] for r in recs])
    inf = np.array([r[f"{nm}_inf"] for r in recs])
    xi = np.array([r[f"{nm}_payoff"] for r in recs])
    su = np.array([r[f"{nm}_slack_up"] for r in recs])
    sd_ = np.array([r[f"{nm}_slack_dn"] for r in recs])
    dvl = np.array([r["dvol"] for r in recs])
    w = sup - inf
    mid = 0.5 * (sup + inf)
    wom = np.where(np.abs(mid) > 1e-12, w / np.maximum(np.abs(mid), 1e-12), np.nan)

    log("")
    log(f"D2  [{label}]  historical distribution of the band, {n} weekly dates "
        f"{recs[0]['t']} .. {recs[-1]['t']}")
    log(f"    {'':22} {'mean':>11} {'sd':>11} {'min':>11} {'p25':>11} {'p75':>11} {'max':>11}")
    for key, v in (("band width", w), ("sup", sup), ("inf", inf),
                   ("width / |mid|", wom), ("realised payoff", xi)):
        log(f"    {key:22} {np.mean(v):11.6f} {np.std(v, ddof=1):11.6f} {np.min(v):11.6f} "
            f"{np.percentile(v,25):11.6f} {np.percentile(v,75):11.6f} {np.max(v):11.6f}")
    # width vs DVOL
    q = np.quantile(dvl, [0, .2, .4, .6, .8, 1.0])
    log("")
    log(f"    band width by DVOL quintile (does it tighten in low vol, as expected?)")
    log(f"    {'DVOL range':>18} {'n':>5} {'mean width':>12} {'mean w/|mid|':>13} "
        f"{'mean sup':>11} {'mean inf':>11}")
    quints = []
    for a, b in zip(q[:-1], q[1:]):
        m = (dvl >= a) & (dvl <= b if b == q[-1] else dvl < b)
        if m.sum() == 0:
            continue
        log(f"    {a:7.1f} - {b:6.1f} {int(m.sum()):5d} {w[m].mean():12.6f} "
            f"{np.nanmean(wom[m]):13.3f} {sup[m].mean():11.6f} {inf[m].mean():11.6f}")
        quints.append(dict(lo=float(a), hi=float(b), n=int(m.sum()),
                           mean_width=float(w[m].mean()),
                           mean_wom=float(np.nanmean(wom[m]))))
    A = np.column_stack([np.ones(n), dvl / 100.0])
    beta, *_ = np.linalg.lstsq(A, w, rcond=None)
    r2 = 1.0 - np.sum((w - A @ beta) ** 2) / np.sum((w - w.mean()) ** 2)
    log(f"    OLS  width = {beta[0]:+.6f} {beta[1]:+.6f} * (DVOL/100),  R^2 = {r2:.4f}")
    log(f"    corr(width, DVOL) = {np.corrcoef(w, dvl)[0,1]:+.4f}")

    lag = 2 * H2D // STEP
    log("")
    log(f"D3  [{label}]  the MEASURE-FREE check: E^P[payoff] must lie inside the band")
    se = nw_se(xi, lag)
    log(f"    mean model-free UPPER bound = {sup.mean():+.6f}")
    log(f"    mean REALISED payoff        = {xi.mean():+.6f}   (NW se {se:.6f})")
    log(f"    mean model-free LOWER bound = {inf.mean():+.6f}")
    log(f"    inside the band: {bool(inf.mean() <= xi.mean() <= sup.mean())}   "
        f"-> {(sup.mean()-xi.mean())/se:.2f} sigma below sup, "
        f"{(xi.mean()-inf.mean())/se:.2f} sigma above inf")
    log(f"    date-by-date (NOT a prediction): payoff <= sup on "
        f"{int((xi <= sup + 1e-12).sum())}/{n}, payoff >= inf on "
        f"{int((xi >= inf - 1e-12).sum())}/{n}")

    log("")
    log(f"D4  [{label}]  the hedge on the REALISED path")
    log(f"    LP dual consistency  max|cost - value|         = "
        f"{max(r[f'{nm}_cost_gap'] for r in recs):.2e}")
    log(f"    node-level superhedge domination, worst        = "
        f"{min(r[f'{nm}_node_up'] for r in recs):.2e}")
    log(f"    node-level sub-hedge domination, worst         = "
        f"{min(r[f'{nm}_node_dn'] for r in recs):.2e}")
    log(f"    realised (X_W, X_E) outside the grid on        = "
        f"{sum(r[f'{nm}_clipped'] for r in recs)}/{n} dates")
    log(f"    continuum superhedge slack on the real path: min {su.min():+.6f}, "
        f"mean {su.mean():+.6f}, max {su.max():+.6f}")
    log(f"    continuum violations (slack < 0): {int((su < -1e-12).sum())}/{n}")
    log(f"    sub-hedge violations:             {int((sd_ < -1e-12).sum())}/{n}")
    log(f"    mean slack as a fraction of the mean band width: "
        f"{su.mean()/w.mean():.3f}")

    out[nm] = dict(
        label=label, n=n, first=recs[0]["t"], last=recs[-1]["t"], ngrid=NGRID,
        mean_width=float(w.mean()), sd_width=float(np.std(w, ddof=1)),
        min_width=float(w.min()), max_width=float(w.max()),
        mean_wom=float(np.nanmean(wom)), min_wom=float(np.nanmin(wom)),
        max_wom=float(np.nanmax(wom)),
        mean_sup=float(sup.mean()), mean_inf=float(inf.mean()),
        mean_payoff=float(xi.mean()), payoff_nw_se=float(se),
        inside=bool(inf.mean() <= xi.mean() <= sup.mean()),
        sigma_below_sup=float((sup.mean() - xi.mean()) / se),
        sigma_above_inf=float((xi.mean() - inf.mean()) / se),
        mean_slack_up=float(su.mean()), min_slack_up=float(su.min()),
        n_cont_viol=int((su < -1e-12).sum()),
        worst_node_up=float(min(r[f"{nm}_node_up"] for r in recs)),
        max_cost_gap=float(max(r[f"{nm}_cost_gap"] for r in recs)),
        n_clipped=int(sum(r[f"{nm}_clipped"] for r in recs)),
        dvol_quintiles=quints, ols=[float(beta[0]), float(beta[1])], r2=float(r2),
        corr_width_dvol=float(np.corrcoef(w, dvl)[0, 1]))
    return dict(sup=sup, inf=inf, xi=xi, su=su, w=w, wom=wom, dvol=dvl)


OUT = dict(ccy=CCY, ngrid=NGRID, z_spx=Z_SPX, shape_expiry=str(SHAPE_EXP))
recs = run(TH0, "base")
log("")
log(f"    {len(recs)} usable dates out of {len(dates[::STEP])} weekly candidates")
S_fs = report(recs, "fs", "forward-start call", OUT)
S_cf = report(recs, "cf", f"capped/floored leg +-{100*CAP:.2f}% (round 1 section 7)", OUT)

log("")
log("D5  the two structures side by side on the IDENTICAL 275 dates")
log(f"    {'':34} {'mean width':>12} {'mean w/|mid|':>13} {'mean payoff':>12} "
    f"{'sup/|payoff|':>13}")
for tag, Sx in (("forward-start call (2-leg)", S_fs),
                (f"capped/floored leg (round 1)", S_cf)):
    log(f"    {tag:34} {Sx['w'].mean():12.6f} {np.nanmean(Sx['wom']):13.3f} "
        f"{Sx['xi'].mean():12.6f} {Sx['sup'].mean()/abs(Sx['xi'].mean()):12.2f}x")
log(f"    round 1 section 7.4 published, same product, same dates, n=96:")
log(f"    {'capped/floored leg':34} {0.063888:12.6f} {'':13} {0.003644:12.6f} "
    f"{8.31:12.2f}x")

OUT["records"] = recs
with open(os.path.join(RES, f"shortchain_backtest_{CCY}.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=float)
dump_log(f"shortchain_backtest_{CCY}_log.txt")
