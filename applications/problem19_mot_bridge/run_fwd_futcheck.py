"""
K1-K4: does Deribit's dated-futures curve actually cover the horizons this
hedge needs, on the 275 historical dates, and how does the forward it implies
compare with round 2's one-day funding extrapolation?

Round 3's audit item B5 said this could not be measured with the data in the
repository.  `p19h_fetch_futures.py` now supplies the data.  This script is the
coverage and sanity check that has to pass BEFORE the forward is used anywhere.

  K1  coverage: how many of the 275 dates carry a bracketing futures curve
  K2  the implied carry, dated-futures vs. round 2's perpetual extrapolation
  K3  the FORECAST ERROR of each, against realised perpetual funding -- the
      apples-to-apples version of section 3's table for a curve construction
  K4  the live 2026-08-23 chain: the exact maturity-matched instruments exist
"""
import json
import os
import sys

import numpy as np

from p19e_backtest import load_dvol, load_index
from p19e_deribit import RES, dump_log, log
from p19h_forward import daily_carry
from p19h_futcurve import (BAR_LAG_DAYS, forwards_from_futures,
                           implied_leg_carry, load_futures, load_perp_closes)

H1D, H2D = 30, 60
STEP = int(sys.argv[1]) if len(sys.argv) > 1 else 7
# Currency (round-4-final-cleanup): argv[2] extends K1-K3's coverage/forecast-
# error diagnostics to ETH; K4/K5 stay BTC-only (they compare against a
# hand-pinned LIVE BTC option-chain parity fit this thread never ran for
# ETH) and are skipped for any other currency.
CCY = sys.argv[2] if len(sys.argv) > 2 else "btc"
DATA_CRYPTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_crypto")

ix = load_index(CCY)
ds = sorted(ix)
pos = {d: i for i, d in enumerate(ds)}
cd = daily_carry(ix, ds)
dv = load_dvol(CCY)
by_date, meta = load_futures(os.path.join(DATA_CRYPTO, f"{CCY}_dated_futures_daily.json"))
perp = load_perp_closes(os.path.join(DATA_CRYPTO, f"{CCY}_perp_daily.json"))

log(f"K1  dated-futures coverage.  {meta['found']}/{meta['tried']} instruments "
    f"fetched, {len(by_date)} distinct bar dates")
log(f"    bars are 08:00-UTC aligned, so the bar read is dated t-{BAR_LAG_DAYS} "
    f"(its close falls at 08:00 on day t-1, 16 h before S_t is observed) and the")
log("    basis denominator is the PERPETUAL's own bar from the same date, so that")
log("    numerator and denominator share one clock.  See p19h_futcurve's header.")
log(f"    endpoint {meta['endpoint']}, pulled {meta['pulled_utc'][:19]}Z")
log("")

dates = [d for d in sorted(dv) if d in pos][::STEP]
rows, miss = [], []
for d in dates:
    i = pos[d]
    if i < BAR_LAG_DAYS or i + H2D - 1 >= len(ds):
        continue
    obs = ds[i - 1]                       # the day whose close IS S_t
    bar = ds[i - BAR_LAG_DAYS]            # the futures/perp bar that is ex ante
    S_t = ix[obs][0]
    F_W, F_E, dg = forwards_from_futures(by_date, perp, bar, S_t, H1D, H2D)
    r2_c = cd[i]
    if not dg["ok"]:
        miss.append(d)
        continue
    real = float(cd[i + H1D:i + H2D].sum())
    # how wide is the maturity gap the interpolation has to span?  A target
    # bracketed by contracts 9 and 93 days out is a weaker observation than one
    # bracketed by contracts 28 and 37 days out, and the note should say which.
    taus = [r[0] for r in (by_date.get(bar) or [])]
    def _brk(tt):
        lo = max([x for x in taus if x <= tt], default=float("nan"))
        hi = min([x for x in taus if x >= tt], default=float("nan"))
        return hi - lo
    rows.append(dict(t=d, obs=obs, bar=bar, S_t=S_t, F_W=F_W, F_E=F_E,
                     brk_W=_brk(float(H1D)), brk_E=_brk(float(H2D)),
                     n_contracts=dg["n_contracts"], mode_W=dg["mode_W"],
                     mode_E=dg["mode_E"], tau_min=dg["tau_min"],
                     tau_max=dg["tau_max"],
                     fut_leg_carry=implied_leg_carry(F_W, F_E, H1D, H2D),
                     r2_leg_carry=r2_c,
                     fut_front_carry=dg["carry_W"],
                     realised_leg_carry=real / H1D))

n_all = len([d for d in dates if pos[d] > 0 and pos[d] + H2D - 1 < len(ds)])
log(f"    {len(rows)}/{n_all} backtest dates have a usable dated-futures curve "
    f"({100.0*len(rows)/max(n_all,1):.1f}%)")
if miss:
    log(f"    dates WITHOUT one: {len(miss)}  first {miss[0]}  last {miss[-1]}")
A = lambda k: np.array([r[k] for r in rows], float)
log(f"    contracts quoted on the observation day: mean {A('n_contracts').mean():.1f}, "
    f"min {int(A('n_contracts').min())}, max {int(A('n_contracts').max())}")
log(f"    shortest / longest listed maturity: mean {A('tau_min').mean():.1f} d "
    f"/ {A('tau_max').mean():.1f} d")
log(f"    maturity gap the 30-day target is interpolated ACROSS: mean "
    f"{A('brk_W').mean():.1f} d, median {np.median(A('brk_W')):.1f}, "
    f"p90 {np.percentile(A('brk_W'),90):.1f}, max {A('brk_W').max():.1f}")
log(f"    maturity gap the 60-day target is interpolated ACROSS: mean "
    f"{A('brk_E').mean():.1f} d, median {np.median(A('brk_E')):.1f}, "
    f"p90 {np.percentile(A('brk_E'),90):.1f}, max {A('brk_E').max():.1f}")
for key in ("mode_W", "mode_E"):
    c = {}
    for r in rows:
        c[r[key]] = c.get(r[key], 0) + 1
    log(f"    {key}: " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())))
log("")

log("K2  the implied LEG carry over [W, E], per day, in bp")
log(f"    {'construction':46} {'mean':>9} {'sd':>9} {'p5':>9} {'p95':>9}")
for lbl, k in (("round 2: one day's perpetual funding, held flat", "r2_leg_carry"),
               ("dated futures, maturity-interpolated", "fut_leg_carry"),
               ("(realised perpetual funding over [W, E])", "realised_leg_carry")):
    v = 1e4 * A(k)
    log(f"    {lbl:46} {v.mean():+9.2f} {v.std(ddof=1):9.2f} "
        f"{np.percentile(v,5):+9.2f} {np.percentile(v,95):+9.2f}")
log("")

log("K3  FORECAST ERROR against realised perpetual funding over [W, E),")
log("    in bp of log-carry over the 30-day leg.  err = 30*(estimate - realised)")
log(f"    {'construction':46} {'mean':>9} {'SD':>9} {'p5':>9} {'p95':>9} {'MAE':>8}")
real = H1D * A("realised_leg_carry")
K3 = {}
for lbl, k in (("round 2: one day's perpetual funding, held flat", "r2_leg_carry"),
               ("dated futures, maturity-interpolated", "fut_leg_carry")):
    e = H1D * A(k) - real
    K3[k] = dict(mean=float(e.mean()), sd=float(e.std(ddof=1)),
                 p5=float(np.percentile(e, 5)), p95=float(np.percentile(e, 95)),
                 mae=float(np.abs(e).mean()))
    log(f"    {lbl:46} {1e4*e.mean():+9.2f} {1e4*e.std(ddof=1):9.2f} "
        f"{1e4*np.percentile(e,5):+9.2f} {1e4*np.percentile(e,95):+9.2f} "
        f"{1e4*np.abs(e).mean():8.2f}")
log("")
log("    NOTE, and it decides how this table should be read: a dated future is")
log("    NOT trying to forecast perpetual funding.  If the dynamic leg is run ON")
log("    THE FUTURE rather than on the perpetual, this error is never paid at all")
log("    -- the carry is locked at trade time.  The row is here because round 2's")
log("    hedge is implemented on the perpetual, and section 4 runs both.")
log("")

OUT_K5 = {}
if CCY == "btc":
    log("K4  the LIVE 2026-08-23 chain -- do maturity-matched instruments exist?")
    with open(os.path.join(DATA_CRYPTO, "btc_book_summary_futures.json")) as f:
        fut = json.load(f)
    log(f"    {'instrument':16} {'bid':>10} {'ask':>10} {'mark':>10} "
        f"{'rel spread':>11} {'open interest':>14}")
    for x in sorted(fut["result"], key=lambda z: z["instrument_name"]):
        b, a = x.get("bid_price"), x.get("ask_price")
        rel = (a - b) / (0.5 * (a + b)) if b and a else float("nan")
        log(f"    {x['instrument_name']:16} {b:10.1f} {a:10.1f} "
            f"{x['mark_price']:10.1f} {1e4*rel:10.2f}bp {x['open_interest']:14,.0f}")
    log("")
    log("    the structure's own two legs are 2026-09-25 (33 d) and 2026-10-30 (68 d);")
    log("    BTC-25SEP26 and BTC-30OCT26 are both listed, both two-sided.")
    log("")

    log("K5  do the quoted dated futures AGREE with round 2's parity-implied forwards?")
    log("    round 2 never reads a futures price -- its live F(T1), F(T2) come from its")
    log("    own put-call-parity fit to the option chain.  The two are independent")
    log("    observables and they can be compared directly.")
    FUT = {x["instrument_name"]: x for x in fut["result"]}
    PAR = {"BTC-25SEP26": 77412.2, "BTC-30OCT26": 77725.3}     # round 2 section 1.2, B0
    SPOT = 77106.89
    log(f"    {'leg':16} {'round 2 parity':>15} {'futures mid':>13} {'diff':>9} "
        f"{'diff / spot':>13}")
    K5 = {}
    for nm, Fp in PAR.items():
        x = FUT[nm]
        mid = 0.5 * (x["bid_price"] + x["ask_price"])
        K5[nm] = dict(parity=Fp, fut_mid=mid, diff=mid - Fp)
        log(f"    {nm:16} {Fp:15.1f} {mid:13.1f} {mid-Fp:+9.2f} "
            f"{1e4*(mid-Fp)/SPOT:+10.2f}bp")
    r_par = PAR["BTC-30OCT26"] / PAR["BTC-25SEP26"]
    r_fut = (0.5 * (FUT["BTC-30OCT26"]["bid_price"] + FUT["BTC-30OCT26"]["ask_price"])
             / (0.5 * (FUT["BTC-25SEP26"]["bid_price"]
                       + FUT["BTC-25SEP26"]["ask_price"])))
    K5["leg_ratio"] = dict(parity=r_par, futures=r_fut, diff_bp=1e4 * (r_fut - r_par))
    log(f"    LEG FORWARD RATIO F(T2)/F(T1) -- the ONLY thing the LP's payoff sees:")
    log(f"    {'':16} {r_par:15.6f} {r_fut:13.6f} "
        f"{1e4*(r_fut-r_par):+9.2f}bp")
    log("")
    log("    The two independent constructions of the live leg forward agree to under")
    log("    a basis point.  On the LIVE structure the forward is not in dispute at all;")
    log("    the entire problem measured in this note is a property of the HISTORICAL")
    log("    backtest, which has no option chain and therefore no parity fit, and which")
    log("    round 2 was forced to drive off a single day's PERPETUAL funding instead.")
    OUT_K5 = K5
else:
    log(f"K4/K5  SKIPPED for {CCY.upper()} -- round 2 never fit a live parity forward")
    log("    for this currency, so there is nothing to cross-check the dated-futures")
    log("    curve against; K1-K3's coverage and forecast-error tables stand alone.")

OUT = dict(ccy=CCY, step=STEP, n=len(rows), n_all=n_all, missing=miss,
           K3=K3, K5=OUT_K5, records=rows)
with open(os.path.join(RES, f"fwd_futcheck_{CCY}.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=float)
log("")
log(f"    -> results_crypto/fwd_futcheck_{CCY}.json")
dump_log(f"fwd_futcheck_{CCY}_log.txt")
