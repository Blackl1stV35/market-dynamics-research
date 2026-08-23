"""
Problem 19 applied bridge, ROUND 3: the VIX side -- market-implied marginals of
VIX_W itself, and the forward-variance object they encode.

WHY VIX AND NOT MORE SPX (round 2's own recommendation)
-------------------------------------------------------
Round 2 refuted the calendar-density hypothesis and closed with: "more expiries
on the same underlying are worth nothing ... look at a different KIND of
information (VIX/variance constraints, conditional-variance bounds)".  This
module extracts that different kind.

WHAT A VIX QUOTE ACTUALLY CONSTRAINS (stated exactly, because everything below
rests on it)
-------------------------------------------------------------------------------
CBOE's VIX at a date W is, BY DEFINITION, a strike-discretised replication of
the 30-day log contract on SPX:

    (VIX_W/100)^2 * tau  =  -2 * E^Q[ ln( S_{W+30d} / F_{W, W+30d} ) | F_W ],
    tau = 30/365,                                                        (VIX)

where F_{W,W+30d} is the SPX forward at W for W+30d.  Two things about (VIX)
matter and are easy to get wrong:

  * It is a LOG-CONTRACT identity, not a "realised variance" identity.  It holds
    for ANY semimartingale S -- jumps included -- because the right-hand side is
    literally what CBOE's strip of OTM SPX options prices.  The familiar reading
    "VIX^2 tau = E_W[ integral of sigma^2 ]" is the same statement PLUS an
    assumption that S is continuous.  We use the log-contract form throughout, so
    no continuity assumption enters this round anywhere.
  * It is a CONDITIONAL statement at the future date W.  An SPX marginal at W
    fixes the law of S_W; an SPX marginal at W+30d fixes the law of S_{W+30d};
    NEITHER says anything about the conditional law of S_{W+30d} given F_W, which
    is exactly what (VIX) reads.  This is the precise sense in which VIX carries
    information no amount of SPX calendar density can supply -- and it is why
    joint SPX/VIX calibration (Guyon's "puzzle") is a genuinely open problem
    rather than a change of variables.

In forward-normalised coordinates X_t := S_t / F(t) (the units rounds 1-2 use
throughout), F_{W,E} = X_W F_E for E = W+30d under deterministic rates/dividends,
so (VIX) becomes the clean linear-in-the-kernel constraint

    E[ ln X_E - ln X_W | F_W ]  =  -(1/2) * (VIX_W/100)^2 * tau  =:  -V_W/2 .  (C)

V_W is dimensionless (30-day variance in decimals).  Its law is what this module
extracts, from real VIX option quotes, by the SAME Breeden-Litzenberger route
rounds 1-2 used for SPX.

WHAT IS EXTRACTED
-----------------
D1  per-expiry VIX forward/discount from put-call parity on live VIX quotes
    (identical code path to p19b_parity, already 2x audited)
D2  SVI-in-log-moneyness fit of the VIX smile + analytic Breeden-Litzenberger
    -> the risk-neutral density of VIX_W.  Same objective, same Durrleman
    g >= GEPS butterfly constraint, same spread-normalised price metric as
    p19b_svi; the only changes are (i) the Durrleman window moved to VIX's own
    quoted log-moneyness range (VIX is quoted far to the UPSIDE, SPX far to the
    downside) and (ii) the multistart seed grid extended to positive rho, since
    the VIX smile skews the opposite way to SPX's.
D3  method B, the SVI-free replication: the discrete measure on the LP grid that
    reprices the same quotes subject to q >= 0, sum q = 1, sum q v = F_vix.
    Identical in spirit and in code to p19b_marginals.density_B.
D4  the transform to V = (VIX/100)^2 * tau and its moments.
"""

import json
import os
from datetime import date

import numpy as np
from scipy.optimize import least_squares, lsq_linear

import p19b_svi as S
from p19b_inspect import RES, load_chain, parse_options
from p19b_parity import build_pairs, mid, parity_fit
from p19b_svi import bs76, build_slice, durrleman_g, svi_density_k, svi_w

ASOF = date(2026, 8, 22)
TAU = 30.0 / 365.0                    # the "30 days" in CBOE's own VIX formula
VIX_CACHE = os.path.join(RES, "vix_svi_cache.json")

# VIX-specific quote filters.  VIX options tick in 0.05 (below 3.00) / 0.10, so a
# 0.50 minimum mid -- p19b_svi's SPX setting -- would delete most of the surface.
VIX_FIT_MIN_MID = 0.075
VIX_FIT_MAX_RELSPREAD = 0.90
VIX_PEN_K = (-1.2, 2.6)               # VIX is quoted to k ~ +2.1, SPX to k ~ -1.9

_VIX_RAW = None


def vix_options():
    global _VIX_RAW
    if _VIX_RAW is None:
        _VIX_RAW = parse_options(load_chain("vix_cboe_raw.json"))
    return _VIX_RAW


# --------------------------------------------------------------- D2: the fit
def fit_svi_vix(k, w_mkt, F, K, D, cp, price_mid, price_spread, T):
    """
    p19b_svi.fit_svi with two VIX-appropriate changes and nothing else:
      * the Durrleman penalty window is VIX_PEN_K rather than SPX's (-3.0, 1.2);
      * the multistart seed grid covers positive rho (VIX skews up, SPX down).
    Objective, bounds, penalty weight, and the g >= GEPS margin are identical.
    """
    tick = 0.025
    denom = np.maximum(0.5 * price_spread, tick)
    kg = np.linspace(VIX_PEN_K[0], VIX_PEN_K[1], 601)

    def resid(theta):
        pp = tuple(theta)
        wm = svi_w(k, pp)
        if np.any(wm <= 0):
            return np.full(len(k) + len(kg), 1e3)
        model = np.array([bs76(F, Ki, wi, D, ci) for Ki, wi, ci in zip(K, wm, cp)])
        r = (model - price_mid) / denom
        g = durrleman_g(kg, pp)
        pen = S.PEN_W * np.minimum(g - S.GEPS, 0.0)
        return np.concatenate([r, pen])

    best, best_cost = None, np.inf
    a0 = float(np.median(w_mkt))
    for b0 in (0.05, 0.2, 0.6):
        for rho0 in (-0.3, 0.0, 0.3, 0.7):
            for m0 in (-0.2, 0.0, 0.2):
                for s0 in (0.05, 0.2, 0.6):
                    th0 = np.array([max(a0 - b0 * s0, 1e-6), b0, rho0, m0, s0])
                    try:
                        r = least_squares(
                            resid, th0, method="trf",
                            bounds=([-5.0, 1e-8, -0.999, -3.0, 1e-4],
                                    [5.0, min(4.0 / T, 50.0), 0.999, 3.0, 5.0]),
                            xtol=1e-14, ftol=1e-14, gtol=1e-14, max_nfev=4000)
                    except Exception:
                        continue
                    if r.cost < best_cost:
                        best_cost, best = r.cost, r
    return best


def fit_slice_vix(sl):
    allq = sl["quotes"]
    q = [r for r in allq
         if r["mid"] >= VIX_FIT_MIN_MID
         and (r["ask"] - r["bid"]) / r["mid"] <= VIX_FIT_MAX_RELSPREAD]
    sl["n_quotes_raw"] = len(allq)
    sl["n_quotes_fit"] = len(q)
    k = np.array([r["k"] for r in q])
    w = np.array([r["w"] for r in q])
    K = np.array([r["K"] for r in q])
    cp = [r["cp"] for r in q]
    pm = np.array([r["mid"] for r in q])
    sp = np.array([r["spread"] for r in q])
    res = fit_svi_vix(k, w, sl["F"], K, sl["D"], cp, pm, sp, sl["T"])
    theta = res.x
    model = np.array([bs76(sl["F"], Ki, svi_w(ki, theta), sl["D"], ci)
                      for Ki, ki, ci in zip(K, k, cp)])
    inside = np.array([r["bid"] <= mi <= r["ask"] for mi, r in zip(model, q)])
    kg = np.linspace(VIX_PEN_K[0], VIX_PEN_K[1], 12001)
    g = durrleman_g(kg, theta)
    sl["svi"] = dict(theta=[float(t) for t in theta], n_quotes=len(q),
                     n_quotes_raw=len(allq),
                     price_rmse=float(np.sqrt(np.mean((model - pm) ** 2))),
                     price_rmse_in_halfspreads=float(np.sqrt(np.mean(
                         ((model - pm) / np.maximum(0.5 * sp, 0.025)) ** 2))),
                     frac_model_inside_spread=float(inside.mean()),
                     iv_rmse=float(np.sqrt(np.mean(
                         (np.sqrt(svi_w(k, theta) / sl["T"]) - np.sqrt(w / sl["T"])) ** 2))),
                     durrleman_min=float(g.min()),
                     durrleman_min_k=float(kg[int(np.argmin(g))]),
                     butterfly_free=bool(g.min() >= 0.0),
                     k_lo=float(k.min()), k_hi=float(k.max()))
    return sl


_SLICE_CACHE = {}


def load_vix_slices(selection, verbose=True):
    """selection : [(date, root), ...].  Returns fitted VIX slices, SVI cached."""
    key = tuple((str(e), r) for e, r in selection)
    if key in _SLICE_CACHE:
        return _SLICE_CACHE[key]
    opts = vix_options()
    cache = {}
    if os.path.exists(VIX_CACHE):
        with open(VIX_CACHE) as f:
            cache = json.load(f)
    out, dirty = [], False
    for e, r in selection:
        sl = build_slice(e, r, opts)
        ck = f"{e}|{r}"
        if ck in cache:
            sl["svi"] = cache[ck]
            sl["n_quotes_raw"] = len(sl["quotes"])
            sl["n_quotes_fit"] = cache[ck]["n_quotes"]
        else:
            if verbose:
                print(f"    fitting VIX SVI: {e} {r} ...", flush=True)
            sl = fit_slice_vix(sl)
            cache[ck] = sl["svi"]
            dirty = True
        out.append(sl)
    if dirty:
        with open(VIX_CACHE, "w") as f:
            json.dump(cache, f, indent=1)
    _SLICE_CACHE[key] = out
    return out


# --------------------------------------- D2b: density of VIX_W in ABSOLUTE units
# VIX is NOT forward-normalised anywhere below: it is not a traded martingale in
# W (round 1 s8.4), so the natural coordinate is the index level itself.
KGRID_VIX = np.linspace(-6.0, 4.0, 200001)      # k = log(VIX/F_vix)


def vix_density(theta, F):
    """(v, p_v) on absolute VIX levels, by analytic Breeden-Litzenberger."""
    pk = svi_density_k(KGRID_VIX, theta)
    v = F * np.exp(KGRID_VIX)
    pv = pk / v
    return v, pv, pk


def vix_moments(theta, F):
    pk = svi_density_k(KGRID_VIX, theta)
    x = np.exp(KGRID_VIX)
    mass = np.trapezoid(pk, KGRID_VIX)
    m1 = np.trapezoid(x * pk, KGRID_VIX) * F
    m2 = np.trapezoid(x * x * pk, KGRID_VIX) * F * F
    return dict(mass=float(mass), E_vix=float(m1), E_vix2=float(m2),
                sd_vix=float(np.sqrt(max(m2 - m1 * m1, 0.0))),
                min_density=float((pk / (F * x)).min()),
                E_V=float(m2 * TAU / 1e4))


def vix_quantiles(theta, F, us):
    pk = svi_density_k(KGRID_VIX, theta)
    cdf = np.concatenate([[0.0], np.cumsum(0.5 * (pk[1:] + pk[:-1]) * np.diff(KGRID_VIX))])
    cdf = cdf / cdf[-1]
    return F * np.exp(np.interp(us, cdf, KGRID_VIX))


def project_vix(theta, F, grid):
    """Barycentric projection of the VIX density onto an absolute-level grid."""
    pk = svi_density_k(KGRID_VIX, theta)
    v = F * np.exp(KGRID_VIX)
    wgt = np.concatenate([[0.0], 0.5 * (pk[1:] + pk[:-1]) * np.diff(KGRID_VIX)])
    vc = np.concatenate([[v[0]], 0.5 * (v[1:] + v[:-1])])
    vc = np.clip(vc, grid[0], grid[-1])
    j = np.clip(np.searchsorted(grid, vc) - 1, 0, len(grid) - 2)
    lam = (vc - grid[j]) / (grid[j + 1] - grid[j])
    q = np.zeros(len(grid))
    np.add.at(q, j, wgt * (1.0 - lam))
    np.add.at(q, j + 1, wgt * lam)
    return q / q.sum()


def vix_grid(theta, F, n, u_tail=2e-4):
    """n-point quantile grid on VIX levels, endpoints = conditional tail means."""
    us = np.linspace(u_tail, 1.0 - u_tail, n)
    g = vix_quantiles(theta, F, us)
    pk = svi_density_k(KGRID_VIX, theta)
    cdf = np.concatenate([[0.0], np.cumsum(0.5 * (pk[1:] + pk[:-1]) * np.diff(KGRID_VIX))])
    cdf = cdf / cdf[-1]
    v = F * np.exp(KGRID_VIX)
    for side, u, slot in (("lo", u_tail, 0), ("hi", 1.0 - u_tail, -1)):
        m = cdf <= u if side == "lo" else cdf >= u
        if m.sum() >= 2:
            g[slot] = (np.trapezoid((v * pk)[m], KGRID_VIX[m])
                       / np.trapezoid(pk[m], KGRID_VIX[m]))
    return np.unique(np.round(g, 10))


# ------------------------------------------------------------ D3: method B
def vix_density_B(sl, grid, lam_smooth=3e-3):
    """SVI-free discrete VIX marginal: q >= 0, sum q = 1, sum q v = F_vix."""
    q = [r for r in sl["quotes"]
         if r["mid"] >= VIX_FIT_MIN_MID
         and (r["ask"] - r["bid"]) / r["mid"] <= VIX_FIT_MAX_RELSPREAD]
    F, D = sl["F"], sl["D"]
    rows, rhs, wts = [], [], []
    for r in q:
        K = r["K"]
        payoff = np.maximum(grid - K, 0.0) if r["cp"] == "C" else np.maximum(K - grid, 0.0)
        rows.append(payoff)
        rhs.append(r["mid"] / D)
        wts.append(1.0 / max(0.5 * r["spread"] / D, 0.025 / D))
    A = np.array(rows) * np.array(wts)[:, None]
    b = np.array(rhs) * np.array(wts)
    BIG = 1e6 * max(1.0, np.abs(A).max())
    A = np.vstack([A, BIG * np.ones((1, len(grid))), BIG * grid[None, :] / F])
    b = np.concatenate([b, [BIG], [BIG]])
    h = np.diff(grid)
    Smat = np.zeros((len(grid) - 2, len(grid)))
    for i in range(len(grid) - 2):
        Smat[i, i] = 1.0 / h[i]
        Smat[i, i + 1] = -(1.0 / h[i] + 1.0 / h[i + 1])
        Smat[i, i + 2] = 1.0 / h[i + 1]
    scale = np.abs(A[:-2]).max()
    A = np.vstack([A, lam_smooth * scale * Smat])
    b = np.concatenate([b, np.zeros(len(grid) - 2)])
    res = lsq_linear(A, b, bounds=(0.0, np.inf), max_iter=500, tol=1e-14)
    return res.x / res.x.sum(), res


# ----------------------------------------------------- D4: the V-coordinate
def V_of_vix(v_levels):
    """V = (VIX/100)^2 * tau -- 30-day variance in decimals, the (C) coordinate."""
    return (np.asarray(v_levels, dtype=float) / 100.0) ** 2 * TAU


def vmarg(theta, F, n, method="A", slice_=None):
    """
    Discrete marginal of the forward-variance coordinate V at a VIX date.
    Returns (Vgrid, q).  Grid points are the V-transform of a VIX-level grid, so
    the transform is applied to the ATOMS (V is a strictly monotone function of
    VIX, so this is exact -- no Jensen error is introduced).
    """
    g = vix_grid(theta, F, n)
    q = project_vix(theta, F, g) if method == "A" else vix_density_B(slice_, g)[0]
    return V_of_vix(g), q
