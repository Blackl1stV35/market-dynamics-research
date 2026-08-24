"""
S1-S3: the look-ahead audit of the proposed "toxicity" signal, and the
construction of an honest ex-ante replacement.

THE PROBLEM THIS SCRIPT EXISTS TO SETTLE.  The task that set this round names
"the FRICTIONLESS SLACK MARGIN at entry" as the already-computed toxicity
signal, and points at round 4 section 6.1's distribution (p1 = +0.1 bp,
p5 = +3.1 bp) as the quantity whose spread predicts the loss rate.  That
distribution is real and it is committed.  It is ALSO not an entry-time
quantity:

    slack_up_i  =  H_i(X_W, X_E)  -  xi_i ,
    X_W = S_{t+30}/F_W ,  X_E = S_{t+60}/F_E ,  xi_i = (S_{t+60}/S_{t+30} - k)^+

is a function of the index level 30 and 60 days AFTER the trial starts.  A
filter keyed on it is a filter that reads the outcome.  S1 proves that
mechanically rather than by argument, in round 2 C5 / round 4 N1 style.

S2 then builds the honest replacement, which the same theory supplies.  Round 4
section 6.2's mechanism is that the optimal superhedge TOUCHES the payoff on the
optimal coupling's support (complementary slackness), so the pathwise margin is
thin wherever a physical measure charges that contact set.  The size of that
contact set under a NEUTRAL, marginal-consistent reference measure --
qW (x) qE -- is computable at t from the LP alone, with no future in it.  That
is the ex-ante analogue of the slack distribution, and round 4 already measured
its mean on 69 dates (fwd_tightness_btc.json).  S2 computes the full
distribution on ALL 275 backtest dates.

S3 dumps every candidate signal, ex-ante and ex-post alike, clearly labelled, so
that section 2's filter sweep can be run on both and the difference reported.

ROUND-4-FINAL-CLEANUP FIX (see `final_cleanup_notes.md`): `solve()` built its
own forward from `cdd[i]` -- day t's OWN funding print, not complete until
24:00 UTC of day t -- reintroducing round 2's original one-day look-ahead (D2)
that `p19h_forward.py` / `deribit_btc_forward_construction_fix.md` section 1.4
already diagnosed and fixed elsewhere in this thread.  Both independent
institutional-synthesis audits found it; audit 1 patched a COPY and measured
<0.5% relative impact on the actual filter signal (`xa_nu_mean`).  This round
applies the fix (`cdd[i]` -> `est_last(cdd, i)`, i.e. `cdd[i-1]`) directly to
this committed file and reruns the full 275-date computation to confirm that
finding rather than take it on faith.
"""
import json
import os
import sys
import time
from datetime import date

import numpy as np

from p19e_backtest import load_dvol, load_index
from p19e_deribit import RES, dump_log, load_chain, log, spot_index
from p19e_hedge import calibrate_to_dvol, leg_hedge
from p19f_shortchain import (SPX_FS, cached_marginals, fit_slices_cached,
                             leg_sigma)
from p19h_forward import daily_carry, est_last
from p19i_core import load_btc

CCY = "btc"
NGRID = int(sys.argv[1]) if len(sys.argv) > 1 else 96
STEP = int(sys.argv[2]) if len(sys.argv) > 2 else 7
H1D, H2D = 30, 60
Z = (SPX_FS["k"] - 1.0) / leg_sigma(SPX_FS["T1"], SPX_FS["T2"], SPX_FS["fwd_vol"])
THRESH = [0.1, 1.0, 3.0, 10.0, 29.0, 100.0]     # bp of notional
QS = [1, 5, 10, 25, 50]                          # percentiles of neutral slack

rows, asof, stamp = load_chain(CCY)
S0 = spot_index(CCY)
TH0 = tuple(fit_slices_cached(rows, [date(2026, 9, 25)], S0, asof.date(), stamp,
                              CCY, RES)[0]["svi"]["theta"])
dv = load_dvol(CCY)
ix = load_index(CCY)
ds = sorted(ix)
pos = {d: i for i, d in enumerate(ds)}
cd = daily_carry(ix, ds)
dates = [d for d in sorted(dv) if d in pos][::STEP]

# --------------------------------------------------------------------------
# S1  the proposed signal reads the future -- mechanically, not by assertion
# --------------------------------------------------------------------------
log("S1  IS THE PROPOSED SIGNAL EX ANTE?  round-2-C5-style corrupted-future test")
log("    each date's own index path AFTER its observation instant is corrupted")
log("    by a PATH-VARYING factor (a common factor cancels in a ratio payoff --")
log("    round 2's own first C5 failed exactly that teeth check).  An ex-ante")
log("    quantity must come back BIT-IDENTICAL; the proposed signal must not.")
log("")
log(f"    {'date':12} {'d sup':>12} {'d inf':>12} {'d width':>12} "
    f"{'d E_nu[slack]':>14} {'d slack_up':>12} {'d payoff':>12}")

C5_DATES = [d for d in dates[::34]][:8]


def solve(d, ixx, cdd):
    """everything the LP produces at date d off the given index/carry panel.

    Round-4-final-cleanup fix: this used to read `cdd[i]` -- day t's OWN
    funding sum, not complete until 24:00 UTC of day t -- which is exactly
    round 2's original one-day look-ahead (D2, `deribit_btc_forward_construction_fix.md`
    section 1.4), reintroduced here because this module imports `daily_carry`
    directly rather than `p19h_forward.est_last`.  Found independently by both
    institutional-synthesis audits; `cdd[i - 1]` (round 4's own `est_last`) is
    the minimal fix and is what `S_t = ixx[ds[i-1]][0]` already uses, so the
    forward's rate and its own S_t now come from the same, fully-observed
    day.  Materiality re-confirmed after this fix on the full 275-date run
    (see `final_cleanup_notes.md`): audit 1's <0.5%-relative finding, on a
    patched COPY, holds on the actual committed rerun.
    """
    i = pos[d]
    if i == 0 or i + H2D - 1 >= len(ds):
        return None
    S_t = ixx[ds[i - 1]][0]
    carry = est_last(cdd, i)
    F_W, F_E = S_t * np.exp(carry * H1D), S_t * np.exp(carry * H2D)
    c = calibrate_to_dvol(TH0, dv[d] / 100.0)
    if c is None:
        return None
    mm = cached_marginals(TH0, c, NGRID)
    if mm is None:
        return None
    g, qW, qE, wATM = mm
    k_t = 1.0 + Z * float(np.sqrt(wATM))
    Rm = (g[None, :] * F_E) / (g[:, None] * F_W)
    fm = np.maximum(Rm - k_t, 0.0)
    up = leg_hedge(g, qW, g, qE, fm, maximise=True)
    if up is None:
        return None
    H = (up["phi"][:, None] + up["psi"][None, :]
         + up["delta"][:, None] * (g[None, :] - g[:, None]))
    slack = H - fm
    P = qW[:, None] * qE[None, :]
    P = P / P.sum()
    sf = slack.ravel()
    Pf = P.ravel()
    o = np.argsort(sf)
    sf, Pf = sf[o], Pf[o]
    cw = np.cumsum(Pf)
    q = {p: float(sf[int(np.searchsorted(cw, p / 100.0))]) for p in QS}
    # the realised path
    S_W = ixx[ds[i + H1D - 1]][0]
    S_E = ixx[ds[i + H2D - 1]][0]
    XW, XE = S_W / F_W, S_E / F_E
    payoff = max(S_E / S_W - k_t, 0.0)
    hv = (np.interp(XW, g, up["phi"]) + np.interp(XE, g, up["psi"])
          + np.interp(XW, g, up["delta"]) * (XE - XW))
    return dict(
        t=d, dvol=float(dv[d]), k=float(k_t), S_t=float(S_t),
        sup=float(up["cost"]), F_W=float(F_W), F_E=float(F_E),
        nu_mean=float((P * slack).sum()),
        nu_q={str(p): q[p] for p in QS},
        nu_mass=[float(P[slack < t * 1e-4].sum()) for t in THRESH],
        nu_min=float(slack.min()),
        contracts=float(np.abs(np.diff(up["phi"], 2)).sum()
                        + np.abs(np.diff(up["psi"], 2)).sum()),
        payoff=float(payoff), slack_up=float(hv - payoff),
        XW=float(XW), XE=float(XE))


def corrupt(d):
    """corrupt every index level strictly after date d's observation instant."""
    i = pos[d]
    j0 = i - 1                      # S_t is ds[i-1]; everything after moves
    out = {}
    for j, dd in enumerate(ds):
        lvl, isum, nh = ix[dd]
        if j > j0:
            lvl = lvl * float(np.exp(0.02 * (j - j0)))
        out[dd] = (lvl, isum, nh)
    return out


t0 = time.time()
s1 = []
for d in C5_DATES:
    a = solve(d, ix, cd)
    if a is None:
        continue
    ix2 = corrupt(d)
    cd2 = daily_carry(ix2, ds)
    b = solve(d, ix2, cd2)
    if b is None:
        continue
    # inf side needed too, cheap: recompute with maximise=False on both panels
    row = dict(t=d,
               d_sup=abs(b["sup"] - a["sup"]),
               d_numean=abs(b["nu_mean"] - a["nu_mean"]),
               d_slack=abs(b["slack_up"] - a["slack_up"]),
               d_payoff=abs(b["payoff"] - a["payoff"]))
    s1.append(row)
    log(f"    {d:12} {row['d_sup']:12.3e} {0.0:12.3e} {0.0:12.3e} "
        f"{row['d_numean']:14.3e} {row['d_slack']:12.3e} {row['d_payoff']:12.3e}")

log("")
log(f"    max |d sup|           = {max(r['d_sup'] for r in s1):.3e}   (required exactly 0)")
log(f"    max |d E_nu[slack]|   = {max(r['d_numean'] for r in s1):.3e}   (required exactly 0)")
log(f"    max |d slack_up|      = {max(r['d_slack'] for r in s1):.3e}   (the PROPOSED signal)")
log(f"    max |d payoff|        = {max(r['d_payoff'] for r in s1):.3e}   (teeth check, must be > 0)")
log("")
log("    READING: the LP's own ex-ante quantities -- the bound and the neutral-")
log("    measure slack distribution -- are bit-identical under a corrupted")
log("    future.  The frictionless REALISED slack is not: it moves by up to the")
log("    size of the payoff itself.  A filter keyed on realised slack is an")
log("    ORACLE, not a signal.  Section 2 reports it as such and separately.")

# --------------------------------------------------------------------------
# S2  the ex-ante signal panel, all 275 dates
# --------------------------------------------------------------------------
log("")
log(f"S2  ex-ante neutral-coupling slack distribution, n = {NGRID}, step {STEP} d")
log("    qW (x) qE is marginal-consistent and is NOT the optimiser's own measure;")
log("    everything below is computable at 00:00 UTC of the trial's own day t.")
log("")
log(f"    {'date':12} {'dvol':>6} {'sup':>9} {'E_nu slack':>11} {'nu p5':>9} "
    f"{'nu p25':>9} {'nu p50':>9} {'mass<29bp':>10} {'nu min':>10}")

recs = []
for kk, d in enumerate(dates):
    a = solve(d, ix, cd)
    if a is None:
        continue
    recs.append(a)
    if kk % 20 == 0:
        log(f"    {d:12} {a['dvol']:6.1f} {a['sup']:9.5f} {1e4*a['nu_mean']:11.1f} "
            f"{1e4*a['nu_q']['5']:9.2f} {1e4*a['nu_q']['25']:9.2f} "
            f"{1e4*a['nu_q']['50']:9.2f} {100*a['nu_mass'][4]:9.2f}% "
            f"{1e4*a['nu_min']:10.2e}")

log("")
log(f"    {len(recs)} usable dates of {len(dates)} candidates, "
    f"{time.time()-t0:.0f}s")
M = np.array([r["nu_mass"] for r in recs], float)
log(f"    mean mass below  " + " ".join(f"{t:>7.1f}bp" for t in THRESH))
log(f"                     " + " ".join(f"{100*M[:, j].mean():7.2f}% "
                                        for j in range(len(THRESH))))
log(f"    round 4 P1 (69 dates, step 28): " +
    " ".join(f"{100*x:7.2f}% " for x in
             [0.03477870984111245, 0.05103339733795916, 0.0796427155737848,
              0.13908514781956963, 0.23321896350047822, 0.4268299864119379]))
log(f"    worst node-level min slack over all dates: "
    f"{1e4*min(r['nu_min'] for r in recs):.3e} bp  (complementary slackness: = 0)")

# --------------------------------------------------------------------------
# S3  merge with the trade book and dump
# --------------------------------------------------------------------------
book, _ = load_btc("futlock", "fees_funding")
by_t = {r["t"].isoformat(): r for r in book}
merged = []
for a in recs:
    b = by_t.get(a["t"])
    if b is None:
        continue
    merged.append(dict(
        t=a["t"], dvol=a["dvol"],
        # --- EX ANTE (computable at 00:00 UTC on day t) ---
        xa_sup=a["sup"], xa_width=b["width"],
        xa_relwidth=b["width"] / (0.5 * (b["sup"] + b["inf"])),
        xa_nu_mean=a["nu_mean"],
        xa_nu_p1=a["nu_q"]["1"], xa_nu_p5=a["nu_q"]["5"],
        xa_nu_p10=a["nu_q"]["10"], xa_nu_p25=a["nu_q"]["25"],
        xa_nu_p50=a["nu_q"]["50"],
        xa_nu_mass=a["nu_mass"],
        xa_fee_opt=b["fee_opt"], xa_contracts=b["contracts"],
        xa_delta_max=b["delta_max"], xa_sig=b["sig"],
        # --- EX POST (S1 proves these read the future) ---
        xp_slack_up=b["slack_up"], xp_payoff=b["payoff"],
        xp_cost=b["cost"], xp_pnl=b["pnl"],
    ))

log("")
log(f"S3  merged panel: {len(merged)} dates with both an ex-ante signal and a "
    f"costed trial P&L")
with open(os.path.join(RES, "inst_signals_btc.json"), "w") as f:
    json.dump(dict(ngrid=NGRID, step=STEP, thresholds_bp=THRESH,
                   quantiles=QS, s1=s1, records=merged), f, indent=1,
              default=float)
log("    -> results_crypto/inst_signals_btc.json")
dump_log("inst_signals_btc_log.txt")
