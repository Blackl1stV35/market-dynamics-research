"""
S7: is the apparent violation of the LEFT-hand sandwich in T3 real, or is it
estimation noise?  This is the decisive question for the whole backtest, because
T3 is the only side of Lemma 4.2 that carries information (round 3 section 4.2),
and its point estimates come out on the violating side for BTC.

T6  a circular-BLOCK-BOOTSTRAP null.  Resample R in blocks of 2 horizons (60
    days) so the overlap-induced dependence survives, while the link between R
    and the conditioning variable is destroyed.  Under this null the true
    conditional-mean function is CONSTANT, so law(m) is a point mass, which is
    <=_cx anything -- i.e. the null is "the left constraint holds with maximal
    slack".  Any statistic at least as extreme as the observed one under this
    null is therefore not evidence of a violation.

T7  the POWER question, stated as a number: how big would a REAL state-dependence
    have to be, or how many independent windows would be needed, for this test to
    detect a violation of the left constraint at 5% ?
"""
import json
import os

import numpy as np

from p19e_backtest import build_panel, cx_compare, nw_ols
from p19e_deribit import RES, dump_log, log

H = 30
BLOCK = 2 * H
NBOOT = 4000
rng = np.random.default_rng(20260823)
OUT = {}


def block_resample(x, block, rng):
    n = len(x)
    nb = int(np.ceil(n / block))
    starts = rng.integers(0, n, size=nb)
    idx = (starts[:, None] + np.arange(block)[None, :]).reshape(-1) % n
    return x[idx[:n]]


for ccy in ("btc", "eth"):
    rows = build_panel(ccy, H)
    Y = np.array([r["Y"] for r in rows])
    R = np.array([r["R_post"] for r in rows])
    S_W = np.array([r["S_W"] for r in rows])
    n = len(rows)
    log("")
    log(f"################ {ccy.upper()} ################   n = {n} overlapping windows,"
        f"  n/H = {n/H:.1f} non-overlapping")

    # ---------------------------------------------------- T6a: beta
    X = np.column_stack([np.ones(n), Y])
    b_obs, s_obs = nw_ols(R, X, BLOCK)
    beta_obs = b_obs[1]
    bs = np.empty(NBOOT)
    for i in range(NBOOT):
        Rb = block_resample(R, BLOCK, rng)
        bb = np.linalg.lstsq(X, Rb, rcond=None)[0]
        bs[i] = bb[1]
    log("")
    log("T6a  conditioning on the DVOL level.  Statistic: the OLS slope beta.")
    log(f"     observed beta = {beta_obs:+.4f}  (NW se {s_obs[1]:.4f})")
    log(f"     block-bootstrap null (constant conditional mean): beta has sd "
        f"{bs.std(ddof=1):.4f}, 5-95% [{np.percentile(bs,5):+.3f}, {np.percentile(bs,95):+.3f}]")
    p_hi = float(np.mean(np.abs(bs) >= abs(beta_obs)))
    log(f"     P( |beta_null| >= |beta_obs| ) = {100*p_hi:.1f}%   -> "
        f"{'NOT distinguishable from noise' if p_hi > 0.05 else 'significant'}")
    log(f"     P( |beta_null| > 1 ) = {100*np.mean(np.abs(bs) > 1):.1f}%  -- i.e. under a")
    log(f"     CONSTANT true conditional mean the left constraint LOOKS violated this")
    log(f"     often, purely from sampling noise.")
    t6a = dict(beta_obs=float(beta_obs), nw_se=float(s_obs[1]),
               null_sd=float(bs.std(ddof=1)),
               null_p5=float(np.percentile(bs, 5)), null_p95=float(np.percentile(bs, 95)),
               p_abs_ge_obs=p_hi, p_null_gt_1=float(np.mean(np.abs(bs) > 1)))

    # ---------------------------------------------------- T6b: decile dispersion
    trail = np.full(n, np.nan)
    trail[H:] = np.log(S_W[H:] / S_W[:-H])
    ok = ~np.isnan(trail)
    tr = trail[ok]
    Rk = R[ok]
    q = np.quantile(tr, np.linspace(0, 1, 11))
    bidx = np.clip(np.searchsorted(q, tr, side="right") - 1, 0, 9)

    def disp(vals):
        m = np.array([vals[bidx == i].mean() for i in range(10)])
        w = np.array([(bidx == i).mean() for i in range(10)])
        mu = np.sum(w * m)
        return float(np.sqrt(np.sum(w * (m - mu) ** 2))), m, w

    d_obs, m_obs, w_obs = disp(Rk)
    ds = np.empty(NBOOT)
    for i in range(NBOOT):
        ds[i] = disp(block_resample(Rk, BLOCK, rng))[0]
    p_d = float(np.mean(ds >= d_obs))
    sdY = float(Y.std(ddof=1))
    log("")
    log("T6b  conditioning on X_W (trailing 30d spot move), decile conditional means.")
    log(f"     observed cross-decile sd of m = {d_obs:.5f}   (sd(nu) = {sdY:.5f}, "
        f"ratio {d_obs/sdY:.2f}x)")
    log(f"     block-bootstrap null: median {np.median(ds):.5f}, 95th pct "
        f"{np.percentile(ds,95):.5f}")
    log(f"     P( sd_null >= sd_obs ) = {100*p_d:.1f}%   -> "
        f"{'NOT distinguishable from noise' if p_d > 0.05 else 'significant'}")
    log(f"     P( sd_null > sd(nu) ) = {100*np.mean(ds > sdY):.1f}%  -- the rate at which a")
    log(f"     CONSTANT conditional mean spuriously breaches the left constraint.")
    t6b = dict(disp_obs=d_obs, sd_nu=sdY, ratio=d_obs / sdY,
               null_median=float(np.median(ds)), null_p95=float(np.percentile(ds, 95)),
               p_ge_obs=p_d, p_null_gt_sdnu=float(np.mean(ds > sdY)))

    # ---------------------------------------------------- T7: power
    log("")
    log("T7  POWER.  Suppose the TRUE conditional mean really is state-dependent with")
    log("    cross-state sd = c * sd(nu).  With this sample size, how often would the")
    log("    decile test declare a violation, and how often would it under c = 0?")
    sig = Rk.std(ddof=1)
    neff = len(Rk) / H
    log(f"     residual sd {sig:.4f}, effective independent windows {neff:.0f}, "
        f"so a decile mean has se ~ {sig/np.sqrt(neff/10):.4f} = {sig/np.sqrt(neff/10)/sdY:.1f}x sd(nu)")
    thr = float(np.percentile(ds, 95))
    log(f"     naive threshold sd(nu) = {sdY:.5f};  bootstrap-CALIBRATED 5% threshold "
        f"= {thr:.5f} ({thr/sdY:.1f}x sd(nu))")
    log(f"     {'c':>5} {'naive test':>12} {'calibrated test':>17}")
    pw = []
    NSIM = 3000
    for c in (0.0, 0.5, 1.0, 2.0, 4.0, 8.0):
        hn = hc = 0
        true_m = c * sdY * np.linspace(-1.5, 1.5, 10) / np.std(np.linspace(-1.5, 1.5, 10))
        for _ in range(NSIM):
            d = disp(block_resample(Rk, BLOCK, rng) + true_m[bidx])[0]
            hn += d > sdY
            hc += d > thr
        pw.append(dict(c=c, power_naive=hn / NSIM, power_calibrated=hc / NSIM))
        log(f"     {c:5.1f} {100*hn/NSIM:11.1f}% {100*hc/NSIM:16.1f}%")
    log("     (c = 0 is the FALSE-POSITIVE rate; the naive reading is the one T3b used.)")
    need = 10.0 * (sig / sdY) ** 2
    log(f"     To bring a decile mean's standard error down to sd(nu) itself would take")
    log(f"     n_eff = 10 * (sd(R)/sd(nu))^2 = {need:,.0f} INDEPENDENT {H}-day windows"
        f" = {need*H/365:,.0f} years of history (have {neff*H/365:.1f}).")

    OUT[ccy] = dict(T6a=t6a, T6b=t6b, T7=pw, n=n, n_eff=float(neff),
                    calibrated_threshold=thr, years_needed=float(need * H / 365),
                    years_have=float(neff * H / 365))

with open(os.path.join(RES, "crypto_dvol_power.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=float)
dump_log("crypto_dvol_power_log.txt")
