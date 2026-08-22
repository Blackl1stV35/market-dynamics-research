"""
Problem 19 applied bridge, ROUND 2: slice building / SVI fitting / discretisation
for an ARBITRARY maturity calendar.

Round 1's `p19b_marginals.load_slices()` hard-codes its four monthly maturities.
Everything it does is calendar-independent apart from that list, so this module
is a direct parameterisation: same `build_slice` / `fit_slice` (p19b_svi), same
analytic Breeden-Litzenberger, same pooled-quantile common grid, same barycentric
projection and exact-mean repair (p19b_marginals).  Nothing about the extraction
is changed for round 2 -- only which expiries it is pointed at -- which is what
makes the two rounds' numbers comparable.

The SVI parameter cache is keyed by "expiry|root" in the SAME file round 1 used
(results/svi_cache.json), so the four monthly slices are picked up bit-for-bit
from round 1 rather than refitted; only genuinely new (mostly weekly) slices are
fitted here.
"""

import json
import os
from datetime import date

import numpy as np

from p19b_inspect import RES, load_chain, parse_options
from p19b_marginals import (build_common_grid, density_B, exact_mean_fix,
                            project_barycentric)
from p19b_svi import build_slice, fit_slice

CACHE = os.path.join(RES, "svi_cache.json")
SPOT = 7674.3701
ASOF = date(2026, 8, 22)

_SPX_RAW = None


def spx_options():
    global _SPX_RAW
    if _SPX_RAW is None:
        _SPX_RAW = parse_options(load_chain("spx_cboe_raw.json"))
    return _SPX_RAW


_SLICE_CACHE = {}


def load_slices_for(selection, verbose=True):
    """
    selection : [(datetime.date, root), ...] in increasing maturity order.
    Returns the fitted slices, reusing / extending results/svi_cache.json.
    """
    key = tuple((str(e), r) for e, r in selection)
    if key in _SLICE_CACHE:
        return _SLICE_CACHE[key]
    spx = spx_options()
    cache = {}
    if os.path.exists(CACHE):
        with open(CACHE) as f:
            cache = json.load(f)
    slices, dirty = [], False
    for e, r in selection:
        sl = build_slice(e, r, spx)
        key = f"{e}|{r}"
        if key in cache:
            sl["svi"] = cache[key]
            sl["n_quotes_raw"] = len(sl["quotes"])
            sl["n_quotes_fit"] = cache[key]["n_quotes"]
        else:
            if verbose:
                print(f"    fitting SVI: {e} {r} ...", flush=True)
            sl = fit_slice(sl)
            cache[key] = sl["svi"]
            dirty = True
        slices.append(sl)
    if dirty:
        with open(CACHE, "w") as f:
            json.dump(cache, f, indent=1)
    _SLICE_CACHE[key] = slices
    return slices


def marginals_for(slices, n, method="A"):
    """Common grid + discrete marginals, exactly round 1's recipe (run_chain.marginals)."""
    thetas = [s["svi"]["theta"] for s in slices]
    grid = build_common_grid(thetas, n)
    qs = []
    for i, th in enumerate(thetas):
        q = project_barycentric(th, grid) if method == "A" else density_B(slices[i], grid)[0]
        q, _ = exact_mean_fix(q, grid)
        qs.append(q)
    return grid, qs


def forwards(slices):
    """[S_0, F(T_1), ..., F(T_N)] -- the array p19b_chain.cliquet_leg expects."""
    return np.array([SPOT] + [s["F"] for s in slices])


def atm_vol(theta, T):
    a, b, rho, m, s = theta
    w = a + b * (rho * (0.0 - m) + np.sqrt(m * m + s * s))
    return float(np.sqrt(max(w, 0.0) / T))


def leg_vols(slices):
    """
    Forward (per-leg) volatilities implied by the ATM total-variance term
    structure, and the per-leg standard deviation sigma_i = sqrt(fwd_var_i).
    Leg 1 runs from today (T_0 = 0).
    """
    Ts = np.array([s["T"] for s in slices])
    w = np.array([atm_vol(s["svi"]["theta"], s["T"]) ** 2 * s["T"] for s in slices])
    fwd_var = np.diff(np.concatenate([[0.0], w]))
    dT = np.diff(np.concatenate([[0.0], Ts]))
    return dict(T=Ts, w_atm=w, fwd_var=fwd_var, dT=dT,
                sigma_leg=np.sqrt(np.maximum(fwd_var, 0.0)),
                fwd_vol_ann=np.sqrt(np.maximum(fwd_var, 0.0) / dT))
