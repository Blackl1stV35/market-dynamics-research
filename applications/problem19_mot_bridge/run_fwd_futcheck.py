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
from p19h_futcurve import forwards_from_futures, implied_leg_carry, load_futures

CCY = "btc"
H1D, H2D = 30, 60
STEP = int(sys.argv[1]) if len(sys.argv) > 1 else 7

ix = load_index(CCY)
ds = sorted(ix)
pos = {d: i for i, d in enumerate(ds)}
cd = daily_carry(ix, ds)
dv = load_dvol(CCY)
by_date, meta = load_futures()

log(f"K1  dated-futures coverage.  {meta['found']}/{meta['tried']} instruments "
    f"fetched, {len(by_date)} distinct observation dates")
log(f"    endpoint {meta['endpoint']}, pulled {meta['pulled_utc'][:19]}Z")
log("")

dates = [d for d in sorted(dv) if d in pos][::STEP]
rows, miss = [], []
for d in dates:
    i = pos[d]
    if i == 0 or i + H2D - 1 >= len(ds):
        continue
    obs = ds[i - 1]                       # the day whose close IS S_t
    S_t = ix[obs][0]
    F_W, F_E, dg = forwards_from_futures(by_date, obs, S_t, H1D, H2D)
    r2_c = cd[i]
    if not dg["ok"]:
        miss.append(d)
        continue
    real = float(cd[i + H1D:i + H2D].sum())
    # how wide is the maturity gap the interpolation has to span?  A target
    # bracketed by contracts 9 and 93 days out is a weaker observation than one
    # bracketed by contracts 28 and 37 days out, and the note should say which.
    taus = [r[0] for r in (by_date.get(obs) or [])]
    def _brk(tt):
        lo = max([x for x in taus if x <= tt], default=float("nan"))
        hi = min([x for x in taus if x >= tt], default=float("nan"))
        return hi - lo
    rows.append(dict(t=d, obs=obs, S_t=S_t, F_W=F_W, F_E=F_E,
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

log("K4  the LIVE 2026-08-23 chain -- do maturity-matched instruments exist?")
with open(os.path.join("data_crypto", "btc_book_summary_futures.json")) as f:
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

OUT = dict(ccy=CCY, step=STEP, n=len(rows), n_all=n_all, missing=miss,
           K3=K3, records=rows)
with open(os.path.join(RES, "fwd_futcheck_btc.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=float)
log("")
log("    -> results_crypto/fwd_futcheck_btc.json")
dump_log("fwd_futcheck_btc_log.txt")
