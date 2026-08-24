"""
L0-L2: round 3's full cost-adjusted walk-forward, RE-RUN once per candidate
forward construction.

Everything about the physics is round 2's and everything about the costs is
round 3's, both imported unchanged.  The ONLY thing that varies across the
variants run here is how `F_W` and `F_E` are built -- which then moves, in this
order:

    F_W, F_E  ->  the LP's payoff matrix  Rm = (g_j/g_i) (F_E/F_W)
              ->  the model-free band  [inf, sup]  and the dual hedge
              ->  the points X_W = S_W/F_W, X_E = S_E/F_E the hedge is valued at
              ->  the option strips' strikes, premiums and fees
              ->  the carry credit the funding line is netted against.

The realised payoff `xi = max(S_E/S_W - k_t, 0)` is a ratio of REAL index levels
and contains no forward at all, so it is IDENTICAL across variants by
construction -- which is what makes the comparison clean.

  L0  harness equivalence: variant `r2` must reproduce round 3's committed
      per-date records to floating-point noise, on every costed field
  L1  the per-date records, all variants, one pass so the marginals are built
      once and every variant sees byte-identical inputs
  L2  written raw; every table lives in `run_fwd_report.py`
"""
import json
import os
import sys
import time
from datetime import date

import numpy as np

from p19e_backtest import load_dvol, load_index
from p19e_deribit import RES, dump_log, load_chain, log, spot_index
from p19e_hedge import calibrate_to_dvol, hedge_value_at, leg_hedge
from p19f_shortchain import (SPX_FS, cached_marginals, fit_slices_cached,
                             leg_sigma)
from p19g_costs import (FEE_OPT_TAKER, MKT_REL_SPREAD, MKT_SPREAD_FRAC_SPOT,
                        option_delivery_cost, option_leg_cost)
from p19h_forward import daily_carry
from p19h_futcurve import (BAR_LAG_DAYS, forwards_from_futures, load_futures,
                           load_perp_closes)
from p19h_variants import (MKT_PERP_REL_SPREAD, forwards, futures_programme,
                           leg_rates, perp_programme)

NGRID = int(sys.argv[1]) if len(sys.argv) > 1 else 96
STEP = int(sys.argv[2]) if len(sys.argv) > 2 else 7
VARIANTS = (sys.argv[3].split(",") if len(sys.argv) > 3 else
            ["r2", "last", "trail7", "trail30", "trail60", "fut", "futlock"])
# Optional contiguous chunking, so the 275-date run fits inside a bounded wall
# clock on this 7.3 GB laptop rather than living in a background process that
# can be killed silently (it was, once, and left a zero-byte log).  Chunks are
# written as `fwd_backtest_btc_part<i>.json` and merged by `run_fwd_merge.py`.
PART = int(sys.argv[4]) if len(sys.argv) > 4 else 0
NPARTS = int(sys.argv[5]) if len(sys.argv) > 5 else 1
# An optional output tag, so a SUBSET of variants can be re-run without
# clobbering a completed sweep; `run_fwd_vmerge.py` folds the tagged file's
# variant columns back into the main record set, date by date.
OUTTAG = sys.argv[6] if len(sys.argv) > 6 else ""
# Currency (round-4-final-cleanup): originally hard-coded to "btc".  ETH
# inherited round 2's one-day-look-ahead forward (never re-solved with this
# script); argv[7] extends the identical sweep to it, reading
# `data_crypto/eth_dated_futures_daily.json` / `eth_perp_daily.json` instead
# of the btc files.  Default preserves every pre-existing invocation verbatim.
CCY = sys.argv[7] if len(sys.argv) > 7 else "btc"
SHAPE_EXP = date(2026, 9, 25)
H1D, H2D = 30, 60
Z = (SPX_FS["k"] - 1.0) / leg_sigma(SPX_FS["T1"], SPX_FS["T2"], SPX_FS["fwd_vol"])

rows, asof, stamp = load_chain(CCY)
S0 = spot_index(CCY)
TH0 = tuple(fit_slices_cached(rows, [SHAPE_EXP], S0, asof.date(), stamp,
                              CCY, RES)[0]["svi"]["theta"])
dv = load_dvol(CCY)
ix = load_index(CCY)
ds = sorted(ix)
pos = {d: i for i, d in enumerate(ds)}
cd = daily_carry(ix, ds)
DATA_CRYPTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_crypto")
by_date, fmeta = load_futures(os.path.join(DATA_CRYPTO, f"{CCY}_dated_futures_daily.json"))
perp = load_perp_closes(os.path.join(DATA_CRYPTO, f"{CCY}_perp_daily.json"))
dates = [d for d in sorted(dv) if d in pos]

log(f"L0  {CCY.upper()} forward-construction sweep, n = {NGRID}, step {STEP} d, "
    f"leg [t+{H1D}d, t+{H2D}d]")
log(f"    variants: {', '.join(VARIANTS)}")
log(f"    costs: round 3's `p19g_costs` imported UNCHANGED (options "
    f"{1e4*FEE_OPT_TAKER:.1f} bp capped at 12.5% of premium, delivery 1.5 bp "
    f"same cap, perps 3.5 bp taker, funding from the real interest_1h archive)")
log(f"    dated futures: {fmeta['found']} instruments, {len(by_date)} observation "
    f"dates, pulled {fmeta['pulled_utc'][:19]}Z")
log("")

recs = []
t_start = time.time()
todo = dates[::STEP]
if NPARTS > 1:
    lo_p = PART * len(todo) // NPARTS
    hi_p = (PART + 1) * len(todo) // NPARTS
    todo = todo[lo_p:hi_p]
    log(f"    PART {PART+1}/{NPARTS}: candidate dates {lo_p}..{hi_p-1} "
        f"({todo[0]} .. {todo[-1]})")
for nn, d in enumerate(todo):
    i = pos[d]
    # BAR_LAG_DAYS of history is needed so the futures bar read is strictly
    # older than the observation instant; a date without it is SKIPPED rather
    # than served a stale-or-future bar.  The archive starts 2021-03-01 and the
    # first backtest date is 2021-03-24, so this never fires in practice.
    if i < BAR_LAG_DAYS or i + H2D - 1 >= len(ds):
        continue
    obs = ds[i - 1]
    S_t = ix[obs][0]
    S_W = ix[ds[i + H1D - 1]][0]
    S_E = ix[ds[i + H2D - 1]][0]
    c = calibrate_to_dvol(TH0, dv[d] / 100.0)
    if c is None:
        continue
    mm = cached_marginals(TH0, c, NGRID)
    if mm is None:
        continue
    g, qW, qE, wATM = mm
    sig_t = float(np.sqrt(wATM))
    k_t = 1.0 + Z * sig_t                    # identical across variants
    xi = max(S_E / S_W - k_t, 0.0)           # identical across variants
    idx = np.array([ix[ds[j]][0] for j in range(i, i + H2D)], float)
    fnd = np.array([ix[ds[j]][1] for j in range(i, i + H2D)], float)
    # the forward the market quotes AT W for delivery at E.  Read from the
    # futures bar dated (W - 2), whose 08:00-UTC close falls on day W-1 --
    # information available when the dynamic leg is actually opened at W, on
    # exactly the same convention as the trial's own observation.
    barW = ds[i + H1D - 1 - (BAR_LAG_DAYS - 1)]
    fW2, _, dgW = forwards_from_futures(by_date, perp, barW, S_W, H1D, H2D)
    bar = ds[i - BAR_LAG_DAYS]
    ctx = dict(cd=cd, i=i, S_t=S_t, obs=obs, bar=bar, perp=perp,
               by_date=by_date, h1=H1D, h2=H2D)

    base = dict(t=d, dvol=dv[d], k=k_t, S_t=S_t, S_W=S_W, S_E=S_E,
                payoff=xi, sig=sig_t)
    per = {}
    solved = {}          # (F_W, F_E) -> the LP solve, shared by fut / futlock
    for v in VARIANTS:
        F_W, F_E, dg = forwards(v, ctx)
        if F_W is None:
            per = None
            break
        rates = leg_rates(S_t, F_W, F_E, H1D, H2D)
        XW, XE = S_W / F_W, S_E / F_E
        skey = (round(F_W, 6), round(F_E, 6))
        if skey in solved:
            up, dn, hv, clipped, lv = solved[skey]
        else:
            Rm = (g[None, :] * F_E) / (g[:, None] * F_W)
            fm = np.maximum(Rm - k_t, 0.0)
            up = leg_hedge(g, qW, g, qE, fm, maximise=True)
            dn = leg_hedge(g, qW, g, qE, fm, maximise=False)
            if up is None or dn is None:
                per = None
                break
            hv, clipped = hedge_value_at(g, up["phi"], up["psi"], up["delta"],
                                         g, XW, XE)
            lv, _ = hedge_value_at(g, dn["phi"], dn["psi"], dn["delta"],
                                   g, XW, XE)
            solved[skey] = (up, dn, hv, clipped, lv)
        rv = dict(F_W=F_W, F_E=F_E, XW=XW, XE=XE, sup=up["value"],
                  inf=dn["value"], hedge_up=hv, slack_up=hv - xi,
                  slack_dn=xi - lv, clipped=clipped,
                  rate_W=rates[0], rate_E=rates[1], rate_leg=rates[2])
        for side, h, F1, F2 in (("sup", up, F_W, F_E), ("inf", dn, F_W, F_E)):
            cphi = option_leg_cost(g, qW, h["phi"], F1, S_t, fee=FEE_OPT_TAKER,
                                   slip_abs=MKT_SPREAD_FRAC_SPOT,
                                   slip_rel=MKT_REL_SPREAD)
            cpsi = option_leg_cost(g, qE, h["psi"], F2, S_t, fee=FEE_OPT_TAKER,
                                   slip_abs=MKT_SPREAD_FRAC_SPOT,
                                   slip_rel=MKT_REL_SPREAD)
            dvw, nw_itm = option_delivery_cost(g, h["phi"], F1, S_W, XW)
            dve, ne_itm = option_delivery_cost(g, h["psi"], F2, S_E, XE)
            s_phi, s_psi = cphi["fwd_units"], cpsi["fwd_units"]
            dlt = float(np.interp(np.clip(XW, g[0], g[-1]), g, h["delta"]))
            if v == "futlock":
                tick, deliv_f, resid, traded, slipf = futures_programme(
                    s_phi, s_psi, dlt, F_W, F_E, S_t, S_W, S_E, fW2, rates,
                    H1D, H2D)
                gross, credit = 0.0, 0.0
                fund_net = resid if resid is not None else float("nan")
                fee_fwd = tick + deliv_f
                slip_fwd = slipf
            else:
                tick, gross, credit, traded = perp_programme(
                    s_phi, s_psi, dlt, F_W, F_E, S_t, S_W, S_E, idx, fnd,
                    rates, H1D, H2D)
                fund_net = gross - credit
                fee_fwd = tick
                slip_fwd = MKT_PERP_REL_SPREAD * 0.5 * traded
            fees = cphi["fee"] + cpsi["fee"] + dvw + dve + fee_fwd
            rv.update({
                f"{side}_fee_opt": cphi["fee"] + cpsi["fee"],
                f"{side}_fee_deliv": dvw + dve,
                f"{side}_fee_fwd": fee_fwd,
                f"{side}_fees": fees,
                f"{side}_fund_gross": gross,
                f"{side}_carry_credit": credit,
                f"{side}_fund_net": fund_net,
                f"{side}_tc": fees + fund_net,
                f"{side}_slip_rel": cphi["slip_rel"] + cpsi["slip_rel"] + slip_fwd,
                f"{side}_slip_abs": cphi["slip_abs"] + cpsi["slip_abs"] + slip_fwd,
                f"{side}_delta": dlt,
                f"{side}_delta_max": float(h["delta"].max()),
                f"{side}_contracts": cphi["contracts"] + cpsi["contracts"],
                f"{side}_perp_traded": traded,
                f"{side}_itm": nw_itm + ne_itm,
            })
        per[v] = rv
    if per is None:
        continue
    base["v"] = per
    recs.append(base)
    if nn % 40 == 0:
        r2 = per.get(VARIANTS[0])
        log(f"    [{nn}/{len(todo)}] {d} dvol={dv[d]:.1f} k={k_t:.4f} "
            f"sup={r2['sup']:.6f} fees={1e4*r2['sup_fees']:.1f}bp "
            f"fund_net={1e4*r2['sup_fund_net']:+.1f}bp "
            f"[{time.time()-t_start:.0f}s]")

log("")
log(f"    {len(recs)} usable dates, {recs[0]['t']} .. {recs[-1]['t']}, "
    f"{time.time()-t_start:.0f}s")

if NPARTS > 1:
    p = os.path.join(RES, f"fwd_backtest_{CCY}_part{PART}.json")
    with open(p, "w") as f:
        json.dump(dict(ccy=CCY, ngrid=NGRID, step=STEP, variants=VARIANTS,
                       part=PART, nparts=NPARTS, n=len(recs), records=recs),
                  f, default=float)
    log("")
    log(f"    part {PART+1}/{NPARTS} -> {os.path.basename(p)}  "
        f"({len(recs)} dates; merge with run_fwd_merge.py)")
    dump_log(f"fwd_backtest_{CCY}_part{PART}_log.txt")
    sys.exit(0)

# ---------------------------------------------------------------- L0
log("")
log("L0  HARNESS EQUIVALENCE -- variant `r2` must reproduce round 3's committed")
log("    per-date records, which were produced by a DIFFERENT script")
log("    (`run_fee_backtest.py`), on every field this round recomputes.")
ref_path = os.path.join(RES, f"fee_backtest_{CCY}.json")
if "r2" in VARIANTS and os.path.exists(ref_path):
    with open(ref_path) as f:
        ref = {r["t"]: r for r in json.load(f)["records"]}
    pairs = [(r, ref[r["t"]]) for r in recs if r["t"] in ref]
    log(f"    {len(pairs)} dates matched against round 3's own records")
    log(f"    {'field':26} {'max |diff|':>14} {'this round mean':>18} {'round 3 mean':>15}")
    FIELDS = [("sup", "sup"), ("inf", "inf"), ("payoff", "payoff"),
              ("slack_up", "slack_up"), ("sup_fee_opt", "sup_fee_opt"),
              ("sup_fee_deliv", "sup_fee_deliv"),
              ("sup_fund_gross", "sup_fund_gross"),
              ("sup_carry_credit", "sup_carry_credit"),
              ("sup_fund_net", "sup_fund_net"), ("sup_delta", "sup_delta")]
    eq = {}
    for mine, theirs in FIELDS:
        a = np.array([(p[0]["v"]["r2"][mine] if mine in p[0]["v"]["r2"]
                       else p[0][mine]) for p in pairs], float)
        b = np.array([p[1][theirs] for p in pairs], float)
        eq[mine] = float(np.abs(a - b).max())
        log(f"    {mine:26} {np.abs(a-b).max():14.3e} {a.mean():18.9f} "
            f"{b.mean():15.9f}")
    # the ticket fee is NOT expected to match: round 3 charges the third
    # (closing) perp ticket at E, and so does `perp_programme` -- but round 3's
    # `perp_tickets` is called with the SAME three-change vector, so it should.
    a = np.array([p[0]["v"]["r2"]["sup_fee_fwd"] for p in pairs], float)
    b = np.array([p[1]["sup_fee_perp"] for p in pairs], float)
    eq["sup_fee_perp"] = float(np.abs(a - b).max())
    log(f"    {'sup_fee_perp':26} {np.abs(a-b).max():14.3e} {a.mean():18.9f} "
        f"{b.mean():15.9f}")
else:
    eq = {}
    log("    round 3's records not found -- equivalence check SKIPPED")

OUT = dict(ccy=CCY, ngrid=NGRID, step=STEP, variants=VARIANTS, n=len(recs),
           equivalence=eq, records=recs)
suf = f"_{OUTTAG}" if OUTTAG else ""
with open(os.path.join(RES, f"fwd_backtest_{CCY}{suf}.json"), "w") as f:
    json.dump(OUT, f, default=float)
log("")
log(f"    raw records -> results_crypto/fwd_backtest_{CCY}{suf}.json "
    f"({'fold in with run_fwd_vmerge.py' if OUTTAG else 'reporting is in run_fwd_report.py'})")
dump_log(f"fwd_backtest_{CCY}{suf}_log.txt")
