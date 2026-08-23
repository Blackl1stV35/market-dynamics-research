"""
Problem 19 applied bridge, crypto round, step 5: the semi-static HEDGE, and the
historical-marginal approximation the hedge backtest needs.

=== WHAT IS REAL AND WHAT IS APPROXIMATED (do not blur this) ==================
REAL, from Deribit's public history, at every backtest date t:
  * DVOL_t -- Deribit's published 30-day implied-vol index, the exact BTC
    analogue of VIX, and by construction the market's own 30-day LOG-CONTRACT
    volatility;
  * S_t and the whole realised index path S_{t+1..t+60};
  * the perpetual carry, hence the forwards F_{t,t+30}, F_{t,t+60}.

APPROXIMATED, because Deribit publishes no free historical option chain:
  * the SHAPE of the historical smile.  Each historical slice is the REAL
    2026-08-23 33-day BTC SVI fit, SELF-SIMILARLY rescaled (see `scale_theta`)
    until its own log-contract volatility equals the REAL DVOL_t.  So the level
    is real at every date and the standardised smile shape is frozen at one date.
    H5 measures how much that freezing matters by redoing everything with the
    shape taken from two other real slices of the same chain.
  * the TERM STRUCTURE.  The 60-day slice is the 30-day one with total variance
    doubled (flat forward vol).  This is checked against the real chain, where
    BTC's 33d and 68d ATM vols differ by 0.49 vol points (S2), i.e. the flat
    assumption is worth about 1% of the level for BTC -- small, but stated.

CONSEQUENCE, stated plainly: the hedge's COST is model-dependent through the
frozen shape; the hedge's PAYOFF on the realised path is not.  So the pathwise
domination test (H1) is a real historical test, and the level of the bound (H3)
inherits the approximation.  H2 reports the sensitivity of the cost to the
frozen shape directly.
"""

import numpy as np
from scipy.optimize import brentq

from p19b_chain import two_marginal_mot
from p19b_marginals import (KGRID, exact_mean_fix, project_barycentric,
                            quantiles_from_pk, tail_cond_mean)
from p19b_svi import durrleman_g, svi_density_k

TAU = 30.0 / 365.0


def scale_theta(theta, c):
    """
    SELF-SIMILAR scaling of an SVI slice: total variance x c with the smile
    stretched in log-moneyness like sqrt(c),

        w~(k) = c * w(k / sqrt(c))   <=>   (a,b,rho,m,s) -> (c a, sqrt(c) b, rho,
                                                             sqrt(c) m, sqrt(c) s).

    This is the map induced by scaling TIME in a self-similar model, so it keeps
    the standardised smile shape fixed while moving the level.

    Why not the naive (a,b) -> (c a, c b), which also multiplies w by c exactly:
    it is NOT butterfly-arbitrage-free.  Measured on the real 2026-08-23 33-day
    BTC fit, the naive scaling's Durrleman g first goes negative at c ~ 3.0
    (g_min = -0.011 at c = 3.2, -0.18 at c = 6.4) and by c = 10 the "density" has
    total mass 0.736.  The self-similar scaling keeps g_min in [0.051, 0.087]
    over c in [0.1, 25], i.e. across the ENTIRE realised DVOL range.  This is a
    small reusable warning for anyone rescaling a raw-SVI slice.
    """
    a, b, rho, m, s = theta
    r = np.sqrt(c)
    return (c * a, r * b, rho, r * m, r * s)


def log_moment(theta):
    """E[ln x] under the SVI slice's own risk-neutral density (x = S_T / F)."""
    pk = svi_density_k(KGRID, theta)
    Z = np.trapezoid(pk, KGRID)
    return float(np.trapezoid(KGRID * pk, KGRID) / Z)


def logcontract_vol(theta, tau=TAU):
    """The slice's own log-contract volatility:  V with -(1/2) V^2 tau = E[ln x]."""
    return float(np.sqrt(max(-2.0 * log_moment(theta) / tau, 1e-12)))


_CTAB = {}


def calibrate_to_dvol(theta0, V_target, tau=TAU, lo=0.005, hi=30.0):
    """
    Find c with logcontract_vol(scale_theta(theta0, c)) = V_target.

    logcontract_vol is monotone in c on this range (verified below by construction
    of the table: the tabulated values are checked to be strictly increasing), so
    a precomputed 400-point log-spaced table plus monotone interpolation replaces
    a brentq per date.  The residual calibration error is reported by the caller.
    """
    key = id(theta0) if not isinstance(theta0, tuple) else theta0
    tab = _CTAB.get(key)
    if tab is None:
        cs = np.exp(np.linspace(np.log(lo), np.log(hi), 400))
        vs = np.array([logcontract_vol(scale_theta(theta0, c), tau) for c in cs])
        assert np.all(np.diff(vs) > 0), "logcontract_vol not monotone in c"
        tab = (cs, vs)
        _CTAB[key] = tab
    cs, vs = tab
    if not (vs[0] <= V_target <= vs[-1]):
        return None
    return float(np.interp(V_target, vs, cs))


def slice_grid(thetas, n, u_tail=1e-4):
    """Round 1's pooled-quantile common grid, for a pair of scaled slices."""
    pooled = []
    m_each = max(4, int(np.ceil(2.5 * n / len(thetas))))
    for th in thetas:
        q, _, _ = quantiles_from_pk(th, np.linspace(u_tail, 1.0 - u_tail, m_each))
        pooled.append(q)
    pooled = np.sort(np.concatenate(pooled))
    idx = np.unique(np.round(np.linspace(0, len(pooled) - 1, n)).astype(int))
    g = pooled[idx]
    wide = thetas[int(np.argmax([-log_moment(th) for th in thetas]))]
    g[0] = tail_cond_mean(wide, u_tail, "lo")
    g[-1] = tail_cond_mean(wide, 1.0 - u_tail, "hi")
    g = np.unique(np.round(g, 10))
    g[int(np.argmin(np.abs(g - 1.0)))] = 1.0
    return np.unique(g)


def marginals_for(thetas, n):
    g = slice_grid(thetas, n)
    out = []
    for th in thetas:
        q = project_barycentric(th, g)
        q, _ = exact_mean_fix(q, g)
        out.append(q)
    return g, out


def leg_hedge(xa, qa, xb, qb, fmat, maximise=True):
    """
    Solve the two-marginal MOT LP and return the SEMI-STATIC HEDGE read off its
    dual, with the domination inequality verified from scratch (not read off the
    objective).

    Dual of   min c'pi  s.t. row pi = qa, col pi = qb, drift pi = 0, pi >= 0
    with c = -f (maximise) has multipliers y = (phi, psi, delta) satisfying
        phi_i + psi_j + delta_i (x_j - x_i)  <=  c_ij = -f_ij ,
    so (-phi, -psi, -delta) is a superhedge of f with cost -y'b = the LP value.
    """
    r = two_marginal_mot(xa, qa, xb, qb, fmat, maximise=maximise, martingale=True)
    if not r["ok"]:
        return None
    na, nb = len(xa), len(xb)
    y = np.asarray(r["duals"], float)
    sgn = -1.0 if maximise else 1.0
    phi = sgn * y[:na]
    psi = sgn * y[na:na + nb]
    dlt = sgn * y[na + nb:]
    H = phi[:, None] + psi[None, :] + dlt[:, None] * (xb[None, :] - xa[:, None])
    slack = H - fmat if maximise else fmat - H
    cost = float(phi @ qa + psi @ qb)
    return dict(value=r["value"], phi=phi, psi=psi, delta=dlt, cost=cost,
                node_min_slack=float(slack.min()),
                cost_minus_value=float(cost - r["value"]))


def hedge_value_at(xa, phi, psi, dlt, xb, u, v):
    """
    Evaluate the semi-static hedge on a REALISED pair (u, v) = (X_W, X_E) by
    linear interpolation of the static legs and of the dynamic position.
    Values outside the grid are clipped to the endpoint -- flagged, and the
    fraction of dates where clipping happens is reported.
    """
    uu = np.clip(u, xa[0], xa[-1])
    vv = np.clip(v, xb[0], xb[-1])
    p = np.interp(uu, xa, phi)
    q = np.interp(vv, xb, psi)
    d = np.interp(uu, xa, dlt)
    return float(p + q + d * (vv - uu)), bool(u < xa[0] or u > xa[-1] or
                                              v < xb[0] or v > xb[-1])
