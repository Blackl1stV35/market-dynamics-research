"""
S8b / H6: the 13 continuum superhedge violations found in H2 -- what causes them,
and do they converge away?

H2 evaluates the LP's dual hedge on the REALISED pair (X_W, X_E), which is a
point of the CONTINUUM, by linearly interpolating phi, psi and the dynamic
position Delta between grid nodes.  Domination is guaranteed by the LP only AT
THE NODES.  Two things can break between them:

  (i)  the payoff's CONCAVE region.  min(cap, .) is concave, and a linear
       interpolant of a node-dominating function can dip below a concave payoff
       between nodes (in convex regions it cannot);
  (ii) the DYNAMIC leg.  Delta is genuinely a step function of the state; a
       linear interpolant of it multiplied by the lever (X_E - X_W), which is
       O(0.3) here, converts a small interpolation error into a large one.

H6 separates them by re-evaluating the same hedges three ways, and refines the
grid to see whether the effect is a discretisation artefact (it should scale
down with h) or a genuine failure.
"""
import json
import os
from datetime import date

import numpy as np

from p19b_svi import durrleman_g
from p19e_backtest import load_dvol, load_index
from p19e_deribit import RES, dump_log, load_chain, log, spot_index


def _LOG_APPEND(r):
    from p19e_deribit import _LOG
    _LOG.append(r)
from p19e_hedge import (calibrate_to_dvol, leg_hedge, marginals_for,
                        scale_theta)
from p19e_slices import build_slice, fit_slice

CCY, CAP, H1D, H2D = "btc", 0.1417, 30, 60
STEP = 42                      # 6-weekly subsample, ~46 dates, so 4 grid sizes fit

rows, asof, stamp = load_chain(CCY)
S0 = spot_index(CCY)
TH0 = tuple(fit_slice(build_slice(rows, date(2026, 9, 25), S0, asof.date()))["svi"]["theta"])
dv = load_dvol(CCY)
ix = load_index(CCY)
ds = sorted(ix)
pos = {d: i for i, d in enumerate(ds)}
dates = [d for d in sorted(dv) if d in pos][::STEP]


def evaluate(g, phi, psi, dlt, u, v, mode):
    """mode: 'interp' (H2's), 'delta_step' (Delta snapped to its node), 'snap' (all)."""
    if mode == "snap":
        i = int(np.argmin(np.abs(g - u)))
        j = int(np.argmin(np.abs(g - v)))
        return float(phi[i] + psi[j] + dlt[i] * (g[j] - g[i]))
    p = np.interp(u, g, phi)
    q = np.interp(v, g, psi)
    d = dlt[int(np.clip(np.searchsorted(g, u) - 1, 0, len(g) - 1))] if mode == "delta_step" \
        else np.interp(u, g, dlt)
    return float(p + q + d * (v - u))


_LOGROWS = []
OUT = {}
log("H6  continuum evaluation of the LP dual hedge: three extensions, four grids")
log(f"    {len(dates)} dates (6-weekly), cap {100*CAP:.2f}%")
log("")
log(f"    {'n':>5} {'mode':>12} {'n dates':>8} {'viol':>6} {'min slack':>11} "
    f"{'mean slack':>11} {'node slack':>11}")
for NG in (48, 96, 192, 288):
    recs = {m: [] for m in ("interp", "delta_step", "snap")}
    nodemin = 0.0
    used = 0
    for d in dates:
        i = pos[d]
        if i == 0 or i + H2D - 1 >= len(ds):
            continue
        S_t, S_W, S_E = ix[ds[i - 1]][0], ix[ds[i + H1D - 1]][0], ix[ds[i + H2D - 1]][0]
        nh = max(ix[ds[i]][2], 1)
        cd = ix[ds[i]][1] / nh * 24.0
        F_W, F_E = S_t * np.exp(cd * H1D), S_t * np.exp(cd * H2D)
        c = calibrate_to_dvol(TH0, dv[d] / 100.0)
        if c is None:
            continue
        thW, thE = scale_theta(TH0, c), scale_theta(TH0, 2.0 * c)
        kk = np.linspace(-4, 4, 801)
        if durrleman_g(kk, thW).min() < 0 or durrleman_g(kk, thE).min() < 0:
            continue
        g, (qW, qE) = marginals_for([thW, thE], NG)
        R = (g[None, :] * F_E) / (g[:, None] * F_W) - 1.0
        f = np.minimum(CAP, np.maximum(-CAP, R))
        up = leg_hedge(g, qW, g, qE, f, maximise=True)
        if up is None:
            continue
        used += 1
        nodemin = min(nodemin, up["node_min_slack"])
        XW, XE = S_W / F_W, S_E / F_E
        xi = float(min(CAP, max(-CAP, S_E / S_W - 1.0)))
        for m in recs:
            recs[m].append(evaluate(g, up["phi"], up["psi"], up["delta"],
                                    XW, XE, m) - xi)
    for m in ("interp", "delta_step", "snap"):
        a = np.array(recs[m])
        print(f"    {NG:5d} {m:>12} {used:8d} {int((a < -1e-12).sum()):6d} "
              f"{a.min():+11.6f} {a.mean():+11.6f} {nodemin:+11.2e}", flush=True)
        _LOGROWS.append(f"    {NG:5d} {m:>12} {used:8d} {int((a < -1e-12).sum()):6d} "
                        f"{a.min():+11.6f} {a.mean():+11.6f} {nodemin:+11.2e}")
        OUT.setdefault(str(NG), {})[m] = dict(n=used, n_viol=int((a < -1e-12).sum()),
                                              min=float(a.min()), mean=float(a.mean()),
                                              node_min=float(nodemin))

for _r in _LOGROWS:
    _LOG_APPEND(_r)
log("")
log("    Reading: if 'interp' violations shrink with n while 'snap' never violates,")
log("    the effect is a continuum-extension artefact of the discrete dual, not a")
log("    failure of the superhedging theorem -- which is stated for the discrete")
log("    state space the LP actually solves.")
with open(os.path.join(RES, "crypto_hedge_grid.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=float)
dump_log("crypto_hedge_grid_log.txt")
