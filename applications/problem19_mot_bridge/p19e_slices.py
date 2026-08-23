"""
Problem 19 applied bridge, crypto round, step 2: risk-neutral BTC/ETH marginals
by the SAME Breeden-Litzenberger / raw-SVI recipe rounds 1-3 used on SPX.

The mathematics is byte-identical to `p19b_svi.py` -- `svi_w`, `durrleman_g`,
`svi_density_k`, `bs76`, `implied_totvar` are IMPORTED, not re-implemented, so
there is no chance of a divergent second copy.  Only three things change, and
all three are properties of the Deribit market, not of the method:

  1. USD conversion.  Deribit quotes in BTC; `price_USD = price_BTC * spot`
     (established empirically in S1, not assumed).
  2. Tick / price filters.  Deribit's option tick is 0.0001 BTC (~$7.7 at the
     pull's spot), against SPX's 0.05 index points; the min-price and
     max-relative-spread filters are rescaled accordingly.
  3. Durrleman enforcement range.  BTC's quoted strikes reach k = +1.4
     (SPX's reach +0.2), so the no-butterfly penalty must be enforced on a
     correspondingly wider log-moneyness window.
"""

import numpy as np
from scipy.optimize import least_squares

from p19b_svi import bs76, durrleman_g, implied_totvar, svi_w
from p19e_deribit import build_pairs, is_live, parity_fit

PEN_W = 3.0e3
GEPS = 2.0e-3


# Round-2 (short-chain) addition.  `starts` and `max_nfev` were hard-coded; they
# are now parameters whose DEFAULTS reproduce the original behaviour exactly, so
# every number in crypto round 1 is unaffected.  They exist because the 1-5 day
# Deribit slices needed by the calendar-density sweep are badly enough conditioned
# that the 144-start / 4000-nfev grid burns ~10 minutes PER SLICE on this laptop.
_STARTS_FULL = ((0.05, 0.15, 0.4, 1.0), (-0.6, -0.3, 0.0, 0.3),
                (-0.05, 0.0, 0.05), (0.05, 0.15, 0.4))
_STARTS_COARSE = ((0.15, 0.4, 1.0), (-0.3, 0.0), (0.0,), (0.05, 0.15, 0.4))


def fit_svi_crypto(k, w_mkt, F, K, D, cp, price_mid, price_spread, T,
                   tick, pen_k, starts=_STARTS_FULL, max_nfev=4000):
    """Vega-weighted least squares in PRICE space with a Durrleman penalty.

    Same objective as `p19b_svi.fit_svi` (residual = model-market in units of
    quoted half-spreads, plus a one-sided g >= GEPS penalty); only `tick` and
    the penalty k-window are supplied by the caller.
    """
    denom = np.maximum(0.5 * price_spread, tick)
    kg = np.linspace(pen_k[0], pen_k[1], 601)

    def resid(theta):
        pp = tuple(theta)
        wm = svi_w(k, pp)
        if np.any(wm <= 0):
            return np.full(len(k) + len(kg), 1e3)
        model = np.array([bs76(F, Ki, wi, D, ci) for Ki, wi, ci in zip(K, wm, cp)])
        r = (model - price_mid) / denom
        g = durrleman_g(kg, pp)
        return np.concatenate([r, PEN_W * np.minimum(g - GEPS, 0.0)])

    best, best_cost = None, np.inf
    a0 = float(np.median(w_mkt))
    for b0 in starts[0]:
        for rho0 in starts[1]:
            for m0 in starts[2]:
                for s0 in starts[3]:
                    th0 = np.array([max(a0 - b0 * s0, 1e-6), b0, rho0, m0, s0])
                    try:
                        r = least_squares(
                            resid, th0, method="trf",
                            bounds=([-5.0, 1e-8, -0.999, -3.0, 1e-4],
                                    [5.0, min(4.0 / T, 50.0), 0.999, 3.0, 5.0]),
                            xtol=1e-14, ftol=1e-14, gtol=1e-14,
                            max_nfev=max_nfev)
                    except Exception:
                        continue
                    if r.cost < best_cost:
                        best_cost, best = r.cost, r
    return best


def build_slice(rows, expiry, spot, asof_date, min_mid_btc=5e-4,
                max_relspread=0.60):
    """
    One maturity -> {D, F, T, quotes[]} in USD, OTM-only, live two-sided quotes.

    min_mid_btc = 5e-4 BTC (~$39) is the analogue of round 1's FIT_MIN_MID = 0.50
    SPX points: five Deribit ticks, i.e. the level below which a quote is a
    tick-lottery rather than a price.
    """
    pairs = build_pairs(rows, expiry)
    fit = parity_fit(pairs, spot)
    D, F = fit["D"], fit["F"]
    T = (expiry - asof_date).days / 365.25
    out = []
    for K, d in sorted(pairs.items()):
        cp = "P" if K < F else "C"
        if cp not in d:
            continue
        o = d[cp]
        mid_btc = 0.5 * (o["bid"] + o["ask"])
        if mid_btc < min_mid_btc:
            continue
        pm = mid_btc * spot
        sp = (o["ask"] - o["bid"]) * spot
        if sp / pm > max_relspread:
            continue
        w = implied_totvar(pm, F, K, D, cp)
        if w is None or w <= 0:
            continue
        out.append(dict(K=K, cp=cp, mid=pm, bid=o["bid"] * spot,
                        ask=o["ask"] * spot, spread=sp, w=w,
                        iv=float(np.sqrt(w / T)), vendor_iv=o["mark_iv"],
                        k=float(np.log(K / F)), oi=o["oi"], vol=o["vol"]))
    return dict(expiry=str(expiry), dte=(expiry - asof_date).days, T=T,
                D=D, F=F, spot=spot, parity_rms_bp=1e4 * fit["resid_rms"] / spot,
                parity_n=fit["n"], quotes=out)


def fit_slice(sl, tick_btc=1e-4, pad=0.6, starts=_STARTS_FULL, max_nfev=4000):
    q = sl["quotes"]
    k = np.array([r["k"] for r in q])
    w = np.array([r["w"] for r in q])
    K = np.array([r["K"] for r in q])
    cp = [r["cp"] for r in q]
    pm = np.array([r["mid"] for r in q])
    sp = np.array([r["spread"] for r in q])
    tick = tick_btc * sl["spot"]
    pen_k = (min(-3.0, k.min() - pad), max(1.2, k.max() + pad))
    res = fit_svi_crypto(k, w, sl["F"], K, sl["D"], cp, pm, sp, sl["T"],
                         tick, pen_k, starts=starts, max_nfev=max_nfev)
    th = res.x
    model = np.array([bs76(sl["F"], Ki, svi_w(ki, th), sl["D"], ci)
                      for Ki, ki, ci in zip(K, k, cp)])
    inside = np.array([r["bid"] <= mi <= r["ask"] for mi, r in zip(model, q)])
    kg = np.linspace(pen_k[0], pen_k[1], 12001)
    g = durrleman_g(kg, th)
    sl["svi"] = dict(theta=[float(t) for t in th], n_quotes=len(q),
                     pen_k=[float(pen_k[0]), float(pen_k[1])],
                     price_rmse=float(np.sqrt(np.mean((model - pm) ** 2))),
                     price_rmse_in_halfspreads=float(np.sqrt(np.mean(
                         ((model - pm) / np.maximum(0.5 * sp, tick)) ** 2))),
                     frac_model_inside_spread=float(inside.mean()),
                     iv_rmse=float(np.sqrt(np.mean(
                         (np.sqrt(svi_w(k, th) / sl["T"]) - np.sqrt(w / sl["T"])) ** 2))),
                     durrleman_min=float(g.min()),
                     durrleman_min_k=float(kg[int(np.argmin(g))]),
                     butterfly_free=bool(g.min() >= 0.0),
                     atm_iv=float(np.sqrt(svi_w(0.0, th) / sl["T"])),
                     k_lo=float(k.min()), k_hi=float(k.max()))
    return sl
