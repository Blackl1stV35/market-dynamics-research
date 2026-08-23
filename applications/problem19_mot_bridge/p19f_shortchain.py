"""
Problem 19 applied bridge, crypto round 2: the SHORT-CHAIN (2-leg, single
forward-start) structure, and the machinery to compare its model-free band with
what the market actually charges to trade.

Round 1 (`deribit_btc_bridge_and_backtest.md`) priced a FOUR-leg BTC cliquet and
found a band 20.5% of its own vacuous ceiling -- correct, and far too wide to
trade.  Round 1's SPX predecessor (`spx_first_test.md` section 8.3) had already
noticed the lever: the SAME four marginals price a ONE-period forward-start call
to a band 32% of its own midpoint against 292% for the four-period cliquet.
Model-free width accumulates per chain leg, so the shortest possible chain is
where the theory has its best shot at a usable number.  This module builds that
structure on BTC and ETH.

WHAT IS NEW HERE vs. round 1, stated plainly so the increment is not overstated:
  * Round 1's section 3.3 K4 already priced a forward-start call on BTC -- but on
    LEG 3 (68d -> 124d) at strikes 0.95/1.00/1.05, i.e. neither the SPX leg nor
    the SPX strike.  It is not a like-for-like comparison with the SPX 32%.
  * Round 1's section 7 hedge backtest already ran a ONE-leg capped/floored
    cliquet historically.  So the "2-leg historical backtest" is not new in the
    abstract; what is new is (a) the forward-start CALL, which is the structure
    the SPX 32% number refers to, (b) the like-for-like leg and vol-matched
    strike, (c) the comparison of the band against REAL quoted bid-ask, which is
    the question this round exists to answer, and (d) ETH.

Everything mathematical is imported from rounds 1-4, not re-implemented:
`p19b_svi` (Black-76, SVI, Durrleman, analytic Breeden-Litzenberger),
`p19b_marginals` (grid, barycentric projection, exact mean repair),
`p19b_chain` (the chain-decomposed LP; the brute-force path-space LP is NEVER
used -- round 2 found it silently wrong at reachable grid sizes),
`p19e_slices` (Deribit slice building + SVI fit), `p19e_hedge` (the self-similar
SVI rescaling and the dual-to-semi-static-hedge extraction).
"""

from datetime import date

import numpy as np

from p19b_chain import chain_bound, two_marginal_mot
from p19b_marginals import (build_common_grid, exact_mean_fix,
                            project_barycentric)

# ---------------------------------------------------------------- maturities
# The like-for-like BTC analogue of SPX's leg 2 (2026-09-18, 27d -> 2026-10-16,
# 55d), which is the leg the SPX 32% headline was computed on.
BTC_SEL2 = [date(2026, 9, 25), date(2026, 10, 30)]      # 33d -> 68d
ETH_SEL2 = [date(2026, 9, 25), date(2026, 10, 30)]      # same calendar

# SPX round 1 section 8.3, the number this round is measured against.
SPX_FS = dict(k=0.98, sup=0.0357630, inf=0.0258356, width=0.0099273,
              mid=0.5 * (0.0357630 + 0.0258356),
              T1=0.0739, T2=0.1506, fwd_vol=0.1391)
SPX_CLIQ4 = dict(sup=0.06681533, inf=-0.01245703, width=0.07927237,
                 mid=0.5 * (0.06681533 - 0.01245703))
BTC_CLIQ4 = dict(sup=0.12022, inf=-0.11193, width=0.23215, cap=0.1417)


def leg_sigma(T1, T2, fwd_vol):
    """Standard deviation of the leg's own log return, in the leg's own units."""
    return float(fwd_vol * np.sqrt(max(T2 - T1, 1e-12)))


def volmatched_strike(k_spx, spx=SPX_FS, T1=None, T2=None, fwd_vol=None):
    """
    Map the SPX forward-start strike onto BTC by matching the strike's distance
    from the money in units of the LEG's own standard deviation.

        (k - 1) / sigma_leg   held fixed.

    This is the same normalisation round 1 used for the cliquet cap (its
    `capVM = 5% x vol ratio`), applied to a strike instead of a cap.  Reporting
    the raw SPX strike as well is essential -- at BTC's volatility k = 0.98 is
    only -0.16 leg standard deviations, i.e. very deep in the money, where a
    forward-start call is nearly a static forward and the band is trivially
    tight for the wrong reason.
    """
    z = (spx["k"] - 1.0) / leg_sigma(spx["T1"], spx["T2"], spx["fwd_vol"])
    return float(1.0 + z * leg_sigma(T1, T2, fwd_vol)), float(z)


# ---------------------------------------------------------------- payoffs
def fs_call(F, i_leg, k):
    """(S_{T_i}/S_{T_{i-1}} - k)^+ on leg `i_leg`, zero elsewhere.

    Identical to `p19b_chain.forward_start_leg`; re-exported with a name that
    matches this note's section numbering.  Note F is the list
    [S_0, F(T_1), ..., F(T_N)] so that the ratio is in TRADED units, not in
    forward-normalised ones -- the payoff a desk would actually write.
    """
    def f(i, xa, xb):
        if i != i_leg:
            return np.zeros((len(xa), len(xb)))
        R = (xb[None, :] * F[i]) / (xa[:, None] * F[i - 1])
        return np.maximum(R - k, 0.0)
    return f


def fs_capfloor(F, i_leg, cap, floor=None):
    """min(cap, max(floor, S_{T_i}/S_{T_{i-1}} - 1)) on leg `i_leg` only.

    Round 1 section 7's historical product, isolated to one leg.  Kept so that
    this round's backtest can be tied numerically to round 1's published
    figures on the very same dates.
    """
    if floor is None:
        floor = -cap

    def f(i, xa, xb):
        if i != i_leg:
            return np.zeros((len(xa), len(xb)))
        R = (xb[None, :] * F[i]) / (xa[:, None] * F[i - 1]) - 1.0
        return np.minimum(cap, np.maximum(floor, R))
    return f


def fs_call_spread(F, i_leg, k1, k2):
    """(R - k1)^+ - (R - k2)^+ : the capped call, i.e. the structure a desk
    would actually quote if it wanted bounded risk.  k1 < k2."""
    def f(i, xa, xb):
        if i != i_leg:
            return np.zeros((len(xa), len(xb)))
        R = (xb[None, :] * F[i]) / (xa[:, None] * F[i - 1])
        return np.maximum(R - k1, 0.0) - np.maximum(R - k2, 0.0)
    return f


# ---------------------------------------------------------------- bound
def discretise(thetas, n):
    """Round 1's pooled-quantile common grid + barycentric projection + exact
    mean repair, for a list of SVI slices.  Factored out so a strike sweep at a
    fixed `n` builds it once instead of once per strike."""
    g = build_common_grid(thetas, n)
    ms = []
    for th in thetas:
        q = project_barycentric(th, g)
        q, _ = exact_mean_fix(q, g)
        ms.append(q)
    return g, ms


def two_leg_band(thetas, F, payoff, n, martingale=True, x0=1.0, disc=None):
    """
    The model-free band for a payoff living on leg 2 of a TWO-maturity chain.

    Leg 1 is identically zero, so `skip_zero_legs=True` is used: an
    identically-zero leg contributes 0 under every feasible coupling, and each
    leg's feasibility is guaranteed independently by the convex-order (Strassen)
    check -- solving its LP would only re-verify feasibility.  This is round 1's
    own `chain_bound` flag, not a new shortcut.
    """
    g, ms = discretise(thetas, n) if disc is None else disc
    gs = [g] * len(thetas)
    hi = chain_bound(gs, ms, payoff, maximise=True, martingale=martingale,
                     x0=x0, skip_zero_legs=True)
    lo = chain_bound(gs, ms, payoff, maximise=False, martingale=martingale,
                     x0=x0, skip_zero_legs=True)
    if not hi["ok"] or not lo["ok"]:
        return None
    w = hi["value"] - lo["value"]
    mid = 0.5 * (hi["value"] + lo["value"])
    return dict(sup=hi["value"], inf=lo["value"], width=w, mid=mid,
                width_over_mid=(w / mid if abs(mid) > 1e-12 else float("nan")),
                n=len(g), grid=g, margs=ms)


# ---------------------------------------------------------------- market spreads
def spread_stats(sl, kappa_lo=0.85, kappa_hi=1.15):
    """
    What the REAL market charges to trade a vanilla at this maturity, in the
    same units the model-free band is quoted in (fractions of the underlying's
    notional), so the two can be laid side by side without a units fudge.

    `sl` is a fitted slice from `p19e_slices.build_slice`; its `quotes` carry
    USD bid/ask/mid already converted under round 1's empirically-settled
    convention A (`price_USD = price_BTC x spot`).

    Returned, for OTM quotes with kappa = K/F in the window:
      spread_frac_spot   (ask - bid) / spot          <- comparable to band width
      halfspread_frac    0.5 (ask - bid) / spot
      rel_spread         (ask - bid) / mid           <- the usual quote-quality stat
    """
    S = sl["spot"]
    rows = []
    for q in sl["quotes"]:
        kap = q["K"] / sl["F"]
        if not (kappa_lo <= kap <= kappa_hi):
            continue
        rows.append(dict(K=q["K"], kappa=kap, cp=q["cp"], mid=q["mid"],
                         bid=q["bid"], ask=q["ask"], spread=q["spread"],
                         spread_frac_spot=q["spread"] / S,
                         halfspread_frac_spot=0.5 * q["spread"] / S,
                         rel_spread=q["spread"] / q["mid"],
                         mid_frac_spot=q["mid"] / S))
    if not rows:
        return None
    a = lambda key: np.array([r[key] for r in rows])
    atm_i = int(np.argmin(np.abs(a("kappa") - 1.0)))
    return dict(n=len(rows), rows=rows,
                median_spread_frac_spot=float(np.median(a("spread_frac_spot"))),
                mean_spread_frac_spot=float(np.mean(a("spread_frac_spot"))),
                median_rel_spread=float(np.median(a("rel_spread"))),
                atm=rows[atm_i],
                min_spread_frac_spot=float(a("spread_frac_spot").min()),
                max_spread_frac_spot=float(a("spread_frac_spot").max()))


# ---------------------------------------------------------------- walk-forward
# Round 1's `run_crypto_hedge.py` per-date loop, factored out so that the main
# backtest driver and the grid-refinement check run BYTE-IDENTICAL code rather
# than two copies that could drift.  Nothing here is new mathematics; the only
# change from round 1 is that the payoff is supplied by the caller and that the
# strike is computed ex ante from DVOL_t.
from p19b_svi import durrleman_g, svi_w                    # noqa: E402
from p19e_hedge import (calibrate_to_dvol, hedge_value_at,  # noqa: E402
                        leg_hedge, marginals_for, scale_theta)

_MCACHE = {}


def cached_marginals(shape_theta, c, n):
    """Grid + marginals depend only on (shape, c, n); cache on c rounded to 1e-4.

    Round 1's justification, unchanged: d(log-contract vol)/dc is ~0.25 vol
    points per 1e-2 of c near c = 1, so a 1e-4 bucket is worth < 0.003 vol points
    of calibration error -- four orders of magnitude inside the DVOL variation
    being tracked.  `wATM` (the scaled slice's own ATM total variance) is
    returned as well; it is the ex-ante leg variance the strike rule needs.
    """
    key = (shape_theta, round(c, 4), n)
    v = _MCACHE.get(key)
    if v is None:
        thW = scale_theta(shape_theta, c)
        thE = scale_theta(shape_theta, 2.0 * c)
        kk = np.linspace(-4, 4, 801)
        if durrleman_g(kk, thW).min() < 0 or durrleman_g(kk, thE).min() < 0:
            v = None
        else:
            g, (qW, qE) = marginals_for([thW, thE], n)
            v = (g, qW, qE, float(svi_w(0.0, thW)))
        _MCACHE[key] = v
    return v


def walk_forward(dv, ix, ds, pos, dates, shape_theta, z, n, cap,
                 h1=30, h2=60, step=7, tag="", verbose=True, sup_only=False):
    """
    One record per weekly date.  `z` fixes the forward-start strike in units of
    the leg's own ex-ante standard deviation; `cap` is round 1's cliquet leg,
    run alongside on the identical dates.

    BOTH continuum extensions of the dynamic position are evaluated on every
    date -- linear interpolation (round 1's default) and piecewise-constant
    (round 1's H6 control) -- because they share the SAME LP solution, so
    computing them together costs nothing and re-solving would double the work.

    `sup_only` skips the lower bound.  The grid-refinement check (C6) only tests
    SUPERhedge domination, so it does not need the inf LP; the main backtest does.
    """
    recs = []
    todo = dates[::step]
    for nn, d in enumerate(todo):
        i = pos[d]
        if i == 0 or i + h2 - 1 >= len(ds):
            continue
        S_t = ix[ds[i - 1]][0]
        S_W = ix[ds[i + h1 - 1]][0]
        S_E = ix[ds[i + h2 - 1]][0]
        nh = max(ix[ds[i]][2], 1)
        carry_d = ix[ds[i]][1] / nh * 24.0
        F_W = S_t * np.exp(carry_d * h1)
        F_E = S_t * np.exp(carry_d * h2)
        c = calibrate_to_dvol(shape_theta, dv[d] / 100.0)
        if c is None:
            continue
        mm = cached_marginals(shape_theta, c, n)
        if mm is None:
            continue
        g, qW, qE, wATM = mm
        sig_t = float(np.sqrt(wATM))
        k_t = 1.0 + z * sig_t
        if verbose and nn % 40 == 0:
            print(f"    [{tag}] {nn}/{len(todo)} {d} dvol={dv[d]:.1f} c={c:.3f} "
                  f"sig={100*sig_t:.2f}% k={k_t:.4f}", flush=True)
        Rm = (g[None, :] * F_E) / (g[:, None] * F_W)
        XW, XE = S_W / F_W, S_E / F_E
        rec = dict(t=d, dvol=dv[d], c=c, sig=sig_t, k=k_t, S_t=S_t, S_W=S_W,
                   S_E=S_E, F_W=F_W, F_E=F_E, XW=XW, XE=XE)
        ok = True
        for nm, fm, xi in (("fs", np.maximum(Rm - k_t, 0.0),
                            max(S_E / S_W - k_t, 0.0)),
                           ("cf", np.minimum(cap, np.maximum(-cap, Rm - 1.0)),
                            min(cap, max(-cap, S_E / S_W - 1.0)))):
            up = leg_hedge(g, qW, g, qE, fm, maximise=True)
            dn = None if sup_only else leg_hedge(g, qW, g, qE, fm, maximise=False)
            if up is None or (not sup_only and dn is None):
                ok = False
                break
            hv, clipped = hedge_value_at(g, up["phi"], up["psi"],
                                         up["delta"], g, XW, XE)
            hp, _ = _hedge_pwc(g, up, XW, XE)
            rec.update({
                f"{nm}_sup": up["value"],
                f"{nm}_cost_gap": abs(up["cost"] - up["value"]),
                f"{nm}_node_up": up["node_min_slack"],
                f"{nm}_hedge_up": hv, f"{nm}_payoff": float(xi),
                f"{nm}_slack_up": hv - xi,
                f"{nm}_slack_up_pwc": hp - xi,
                f"{nm}_clipped": clipped})
            if dn is not None:
                lv, _ = hedge_value_at(g, dn["phi"], dn["psi"],
                                       dn["delta"], g, XW, XE)
                rec.update({f"{nm}_inf": dn["value"],
                            f"{nm}_node_dn": dn["node_min_slack"],
                            f"{nm}_hedge_dn": lv, f"{nm}_slack_dn": xi - lv})
        if ok:
            recs.append(rec)
    return recs


def _hedge_pwc(xa, h, u, v):
    """Round 1's H6 control: Delta held piecewise-constant between nodes."""
    uu = float(np.clip(u, xa[0], xa[-1]))
    vv = float(np.clip(v, xa[0], xa[-1]))
    p = float(np.interp(uu, xa, h["phi"]))
    q = float(np.interp(vv, xa, h["psi"]))
    j = int(np.clip(np.searchsorted(xa, uu, side="right") - 1, 0, len(xa) - 1))
    d = float(h["delta"][j])
    return p + q + d * (vv - uu), bool(u < xa[0] or u > xa[-1]
                                       or v < xa[0] or v > xa[-1])


# ---------------------------------------------------------------- SVI cache
# `p19e_slices.fit_slice` runs a 144-start multistart least-squares per slice,
# which costs 1-2 minutes.  Nothing about it is date- or run-dependent, so the
# fitted theta is cached on disk keyed by (currency, expiry, PULL TIMESTAMP).
# Including the pull timestamp is what makes the cache safe: refreshing the data
# invalidates every entry automatically.  Only the fit is cached; `build_slice`
# (quotes, parity, D, F, T) is recomputed from the raw file every time.
import json as _json                                        # noqa: E402
import os as _os                                            # noqa: E402


def fit_slices_cached(rows, expiries, spot, asof_date, stamp, ccy, res_dir,
                      tag="full", **fitkw):
    """`tag` enters the cache key so a coarse-multistart fit can never be served
    where a full-multistart one is expected, or vice versa."""
    from p19e_slices import build_slice, fit_slice
    path = _os.path.join(res_dir, "shortchain_svi_cache.json")
    cache = {}
    if _os.path.exists(path):
        try:
            with open(path) as f:
                cache = _json.load(f)
        except Exception:
            cache = {}
    out, dirty = [], False
    for e in expiries:
        sl = build_slice(rows, e, spot, asof_date)
        key = f"{ccy}|{e}|{stamp}|{tag}"
        hit = cache.get(key)
        if hit is not None:
            sl["svi"] = hit
        else:
            sl = fit_slice(sl, **fitkw)
            cache[key] = sl["svi"]
            dirty = True
        out.append(sl)
    if dirty:
        with open(path, "w") as f:
            _json.dump(cache, f, indent=1)
    return out
