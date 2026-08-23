"""
S6: THE CORE NEW DELIVERABLE -- a real historical backtest of the theory's own
structural predictions against 5.4 years of real Deribit DVOL and real BTC/ETH
index outcomes.

T0  panel construction and its sanity
T1  the conditional-mean identity (C'):  E^Q[R | F_W] = Y_W.  Regression
    R = alpha + beta Y + eps.  Q predicts (alpha, beta) = (0, 1); the measured
    gap is the P/Q wedge (the variance risk premium), not a refutation.
T2  the RIGHT side of the Lemma 4.2 sandwich, nu <=_cx law(R): is it vacuous on
    5.4 years of real outcomes, as round 3 found it to be at an SPX snapshot?
T3  the LEFT side, law(m(X_W)) <=_cx nu -- the side that carries the information.
    Two conditionings: on the DVOL level itself (reduces to |beta| <= 1) and on
    the theory's actual state variable X_W (trailing spot move).
T4  the peacock (convex-order) assumption, tested on REALISED returns across
    horizons -- the theory's own core structural hypothesis, on P rather than Q.
T5  walk-forward: every one of the above, per calendar year.
"""
import json
import os
from collections import defaultdict

import numpy as np

from p19e_backtest import (DATA, TAU, build_panel, cx_compare, nw_ols, nw_se)
from p19e_deribit import RES, dump_log, log

H = 30
OUT = {}

for ccy in ("btc", "eth"):
    rows = build_panel(ccy, H)
    Y = np.array([r["Y"] for r in rows])
    Rp = np.array([r["R_post"] for r in rows])
    Ra = np.array([r["R_ante"] for r in rows])
    Rz = np.array([r["R_zero"] for r in rows])
    dv = np.array([r["dvol"] for r in rows])
    log("")
    log(f"################ {ccy.upper()} ################")
    log(f"T0  panel: {len(rows)} overlapping {H}-day windows, "
        f"W from {rows[0]['W']} to {rows[-1]['W']} (outcome to {rows[-1]['E']})")
    log(f"    DVOL: mean {dv.mean():.2f}, sd {dv.std(ddof=1):.2f}, "
        f"range [{dv.min():.2f}, {dv.max():.2f}]")
    log(f"    Y = -(1/2)(DVOL/100)^2 tau : mean {Y.mean():+.5f}, sd {Y.std(ddof=1):.5f}, "
        f"range [{Y.min():+.5f}, {Y.max():+.5f}]")
    log(f"    carry over the window (ex post): mean {np.mean([r['carry_post'] for r in rows]):+.5f}"
        f"   (ex ante) {np.mean([r['carry_ante'] for r in rows]):+.5f}")
    log(f"    R (fwd-normalised realised log return): mean {Rp.mean():+.5f}, "
        f"sd {Rp.std(ddof=1):.5f}")

    # ---------------------------------------------------------------- T1
    log("")
    log("T1  the identity (C'):  E^Q[R | F_W] = Y.   Under Q: alpha = 0, beta = 1.")
    log("    (a) the unconditional wedge  E[R] - E[Y]  -- the variance risk premium")
    t1 = {}
    for tag, R in (("ex-post carry", Rp), ("ex-ante carry", Ra), ("zero carry", Rz)):
        d = R - Y
        se = nw_se(d, 2 * H)
        # non-overlapping check
        no = d[::H]
        log(f"        {tag:>14}:  mean {d.mean():+.5f}  (NW se {se:.5f}, t = {d.mean()/se:+.2f})"
            f"   non-overlap n={len(no)}: {no.mean():+.5f} (t = {no.mean()/(no.std(ddof=1)/np.sqrt(len(no))):+.2f})"
            f"   P(R > Y) = {100*np.mean(R > Y):.1f}%")
        t1[tag] = dict(mean=float(d.mean()), nw_se=se, t=float(d.mean() / se),
                       hit=float(np.mean(R > Y)), n_nonoverlap=len(no),
                       nonoverlap_mean=float(no.mean()))
    log("    (b) the regression R = alpha + beta Y + eps  (NW lag 60)")
    X = np.column_stack([np.ones_like(Y), Y])
    for tag, R in (("ex-post carry", Rp), ("ex-ante carry", Ra), ("zero carry", Rz)):
        b, s = nw_ols(R, X, 2 * H)
        r2 = 1.0 - np.var(R - X @ b) / np.var(R)
        log(f"        {tag:>14}:  alpha {b[0]:+.5f} ({s[0]:.5f})   beta {b[1]:+.4f} ({s[1]:.4f})"
            f"   t(beta=1) = {(b[1]-1)/s[1]:+.2f}   R2 = {r2:.4f}")
        t1[tag].update(alpha=float(b[0]), alpha_se=float(s[0]),
                       beta=float(b[1]), beta_se=float(s[1]),
                       t_beta_eq_1=float((b[1] - 1) / s[1]), r2=float(r2))

    # ---------------------------------------------------------------- T2
    log("")
    log("T2  RIGHT side of the sandwich:  nu <=_cx law(R).")
    log("    Round 3 found this side EXACTLY VACUOUS at an SPX snapshot.  Here it is")
    log("    tested against 5.4 years of realised outcomes.")
    c = cx_compare(Y, Rp, match_means=True)
    log(f"    mean-matched:  holds = {c['holds']},  violations {c['n_viol']}/{c['n_grid']},"
        f"  worst {c['worst']:+.3e}")
    log(f"    sd(Y) = {c['sd_small']:.5f}   sd(R) = {c['sd_big']:.5f}   "
        f"ratio {c['sd_big']/c['sd_small']:.1f}x")
    log(f"    max slack in the constraint (sup_a E[(R-a)^+] - E[(Y-a)^+]) = {c['max_gap']:.5f}")
    craw = cx_compare(Y, Rp, match_means=False)
    log(f"    without mean matching: holds = {craw['holds']} (means differ by the VRP: "
        f"{craw['mean_big']-craw['mean_small']:+.5f})")
    OUT.setdefault(ccy, {})["T2"] = dict(matched=c, raw=craw)

    # ---------------------------------------------------------------- T3
    log("")
    log("T3  LEFT side of the sandwich:  law(m(.)) <=_cx nu -- the informative side.")
    log("    (a) conditioning on the DVOL level itself.  With a linear conditional")
    log("        mean this is exactly |beta| <= 1 (equal means enforced).")
    for tag, R in (("ex-post carry", Rp), ("ex-ante carry", Ra)):
        b, s = nw_ols(R, X, 2 * H)
        m = X @ b
        c3 = cx_compare(m, Y, match_means=True)      # law(m) <=_cx nu = law(Y)
        log(f"        {tag:>14}: beta {b[1]:+.4f}  -> sd(m) {np.std(m, ddof=1):.5f} vs "
            f"sd(Y) {Y.std(ddof=1):.5f};  law(m) <=_cx law(Y): {c3['holds']}"
            f"  (violations {c3['n_viol']}/{c3['n_grid']}, worst {c3['worst']:+.2e})")
        OUT.setdefault(ccy, {}).setdefault("T3a", {})[tag] = dict(
            beta=float(b[1]), sd_m=float(np.std(m, ddof=1)),
            sd_Y=float(Y.std(ddof=1)), cx=c3)
    log("    (b) conditioning on the theory's own state variable X_W: the trailing")
    log("        30-day spot move, bucketed into deciles; m_i = mean R in bucket i.")
    S_W = np.array([r["S_W"] for r in rows])
    trail = np.full(len(rows), np.nan)
    trail[H:] = np.log(S_W[H:] / S_W[:-H])
    ok = ~np.isnan(trail)
    q = np.quantile(trail[ok], np.linspace(0, 1, 11))
    bidx = np.clip(np.searchsorted(q, trail[ok], side="right") - 1, 0, 9)
    m_b = np.array([Rp[ok][bidx == i].mean() for i in range(10)])
    w_b = np.array([(bidx == i).mean() for i in range(10)])
    log(f"        decile conditional means m_i: " + " ".join(f"{v:+.4f}" for v in m_b))
    log(f"        sd across deciles (mass-weighted) = "
        f"{np.sqrt(np.sum(w_b*(m_b-np.sum(w_b*m_b))**2)):.5f}   vs sd(Y) = {Y.std(ddof=1):.5f}")
    mrep = np.repeat(m_b, np.round(w_b * 10000).astype(int))
    c3b = cx_compare(mrep, Y, match_means=True)
    log(f"        law(m(X_W)) <=_cx nu : {c3b['holds']}  "
        f"(violations {c3b['n_viol']}/{c3b['n_grid']}, worst {c3b['worst']:+.2e})")
    OUT.setdefault(ccy, {})["T3b"] = dict(m_deciles=[float(v) for v in m_b],
                                          weights=[float(v) for v in w_b], cx=c3b)

    # ---------------------------------------------------------------- T4
    log("")
    log("T4  the PEACOCK assumption on REALISED returns: are the physical laws of")
    log("    forward-normalised h-day returns increasing in convex order in h?")
    from p19e_backtest import build_panel as bp
    hs = (7, 14, 30, 60, 90, 180)
    lawh = {}
    for h in hs:
        rr = bp(ccy, h)
        lawh[h] = np.array([x["R_post"] for x in rr])
    log(f"        {'h1->h2':>10} {'n1':>6} {'n2':>6} {'sd1':>8} {'sd2':>8} {'viol':>9} {'worst':>11}")
    t4 = []
    for h1, h2 in zip(hs[:-1], hs[1:]):
        c = cx_compare(lawh[h1], lawh[h2], match_means=True)
        log(f"        {f'{h1}->{h2}':>10} {len(lawh[h1]):6d} {len(lawh[h2]):6d} "
            f"{c['sd_small']:8.5f} {c['sd_big']:8.5f} "
            f"{c['n_viol']:4d}/{c['n_grid']:<4d} {c['worst']:+11.3e}")
        t4.append(dict(h1=h1, h2=h2, **{k: v for k, v in c.items()}))
    OUT.setdefault(ccy, {})["T4"] = t4

    # ---------------------------------------------------------------- T5
    log("")
    log("T5  walk-forward, per calendar year of the window start date W")
    log(f"        {'year':>6} {'n':>5} {'mean DVOL':>10} {'E[R]-E[Y]':>11} {'t':>6} "
        f"{'P(R>Y)':>8} {'beta':>8} {'sd(R)/sd(Y)':>12} {'T2 holds':>9}")
    yrs = defaultdict(list)
    for i, r in enumerate(rows):
        yrs[r["W"][:4]].append(i)
    t5 = []
    for y in sorted(yrs):
        idx = np.array(yrs[y])
        if len(idx) < 60:
            continue
        d = Rp[idx] - Y[idx]
        se = nw_se(d, 2 * H)
        Xi = np.column_stack([np.ones(len(idx)), Y[idx]])
        b, s = nw_ols(Rp[idx], Xi, 2 * H)
        c = cx_compare(Y[idx], Rp[idx], match_means=True)
        log(f"        {y:>6} {len(idx):5d} {dv[idx].mean():10.2f} {d.mean():+11.5f} "
            f"{d.mean()/se:+6.2f} {100*np.mean(Rp[idx] > Y[idx]):7.1f}% {b[1]:+8.3f} "
            f"{c['sd_big']/c['sd_small']:12.1f} {str(c['holds']):>9}")
        t5.append(dict(year=y, n=len(idx), dvol=float(dv[idx].mean()),
                       wedge=float(d.mean()), t=float(d.mean() / se),
                       hit=float(np.mean(Rp[idx] > Y[idx])), beta=float(b[1]),
                       sd_ratio=float(c["sd_big"] / c["sd_small"]),
                       T2_holds=bool(c["holds"])))
    OUT[ccy]["T5"] = t5
    OUT[ccy]["T1"] = t1
    OUT[ccy]["T0"] = dict(n=len(rows), first=rows[0]["W"], last=rows[-1]["W"],
                          dvol_mean=float(dv.mean()), dvol_sd=float(dv.std(ddof=1)),
                          dvol_min=float(dv.min()), dvol_max=float(dv.max()),
                          Y_mean=float(Y.mean()), Y_sd=float(Y.std(ddof=1)),
                          R_mean=float(Rp.mean()), R_sd=float(Rp.std(ddof=1)))

with open(os.path.join(RES, "crypto_dvol_backtest.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=float)
dump_log("crypto_dvol_backtest_log.txt")
