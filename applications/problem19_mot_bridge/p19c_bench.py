"""
Round 2 helpers: the naive Black-Scholes benchmark and the payoff variants, both
generalised from round 1's four-maturity versions to an arbitrary calendar.

The benchmark is exactly round 1's (run_bound.py E4): Black-Scholes with
piecewise-constant forward volatility calibrated so that each selected maturity's
own ATM implied total variance is matched exactly, priced by antithetic Monte
Carlo.  Because the legs are independent lognormals under this model it is
simultaneously the "independence across maturities" benchmark.
"""

import numpy as np

from p19c_slices import leg_vols


def bs_cliquet(slices, F, caps, floors, npaths=4_000_000, seed=20260822):
    """
    caps, floors : per-leg arrays (allows the vol-matched variant as well as a
                   flat +-5%).
    Returns (value, standard error, diagnostics).
    """
    lv = leg_vols(slices)
    fwd_var = lv["fwd_var"]
    if np.any(fwd_var <= 0):
        raise ValueError("non-monotone ATM total variance -> negative forward variance")
    fwd_vol = np.sqrt(fwd_var)
    rng = np.random.default_rng(seed)
    half = npaths // 2
    Z = rng.standard_normal((half, len(slices)))
    Z = np.concatenate([Z, -Z], axis=0)
    Fa = np.asarray(F)
    ratio = Fa[1:] / Fa[:-1]
    R = ratio[None, :] * np.exp(-0.5 * fwd_var[None, :] + fwd_vol[None, :] * Z) - 1.0
    pay = np.minimum(np.asarray(caps)[None, :],
                     np.maximum(np.asarray(floors)[None, :], R)).sum(axis=1)
    return (float(pay.mean()), float(pay.std(ddof=1) / np.sqrt(npaths)),
            dict(fwd_var=[float(v) for v in fwd_var],
                 fwd_vol_ann=[float(v) for v in lv["fwd_vol_ann"]],
                 sigma_leg=[float(v) for v in lv["sigma_leg"]],
                 npaths=npaths, seed=seed))


def cliquet_leg_vec(F, caps, floors):
    """
    p19b_chain.cliquet_leg with PER-LEG cap/floor arrays, so the vol-matched
    variant (cap_i = c * sigma_i) can be priced with the same machinery.
    """
    caps = np.asarray(caps, dtype=float)
    floors = np.asarray(floors, dtype=float)

    def f(i, xa, xb):
        R = (xb[None, :] * F[i]) / (xa[:, None] * F[i - 1]) - 1.0
        return np.minimum(caps[i - 1], np.maximum(floors[i - 1], R))
    return f
