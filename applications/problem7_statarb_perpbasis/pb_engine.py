"""Perp-basis engine: the plug-in Bertram policy with a 1-bar execution lag,
an exact traded-P&L accounting, and funding/borrow carry kept in a SEPARATE bucket.

Oracle-side maths (a*, A(c), the exact long-run rate) is imported unchanged from
`applications/problem7_statarb/engine.py`, which was frozen and cross-checked
against `attempt1.md`'s published constants in the first applied test.

Three P&L streams are produced for every run and never mixed:
  price_pnl     Sum_j pos_j * u_j        u = EXACT coin-matched book return per unit
                                          of current notional (see `book_return`)
  model_pnl     Sum_j pos_j * dx_j       dx = increment of the MODELLED log-basis
  carry_pnl     funding received/paid  (+ spot-borrow interest when short spot)
Costs are charged separately (`cost`), so any of the three can be reported net.
Primary theorem read-out = price_pnl - cost.  The theorem models neither funding
nor borrow: they are per-unit-TIME cashflows outside the Bertram objective.
"""
from __future__ import annotations

import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "problem7_statarb"))
from engine import (D, a_star, band, fit_moment, fit_ou, fit_window,          # noqa: F401,E402
                    fit_window_moment, long_run_rate, oracle_rate,
                    prefix_moments, script_A)


# ------------------------------------------------- fast vectorised oracle side
_A_GRID = np.concatenate([np.logspace(-8, np.log10(80.0), 400001)])
_C_GRID = 2 * _A_GRID - 2 * D(_A_GRID)          # strictly increasing in a


def a_star_vec(c):
    """Vectorised a*(c) by monotone interpolation of c = 2a - 2D(a).

    Checked against `engine.a_star` (brentq) in `selfcheck.py`; used only inside
    the null/Monte-Carlo loops, where a per-band brentq call is prohibitive.
    """
    return np.interp(np.asarray(c, float), _C_GRID, _A_GRID)


def long_run_rate_vec(A, m, c, kappa, s):
    """Vectorised attempt1 eq. (2): exact true long-run rate of a frozen band,
    in price units.  Evaluated in log space (G overflows float64 for |a| > 38)."""
    A = np.asarray(A, float); m = np.asarray(m, float)
    al, be = m + A, m - A
    M = np.maximum(al * al, be * be) / 2.0
    dg = np.exp(al * al / 2.0 - M) * D(al) - np.exp(be * be / 2.0 - M) * D(be)
    ok = (2 * A > c) & (dg > 0)
    lg = np.where(ok, np.log(np.abs(2 * (2 * A - c)) + 1e-300)
                  - np.log(np.sqrt(2 * np.pi)) - M
                  - np.log(np.abs(dg) + 1e-300) + np.log(kappa * s), -np.inf)
    return np.where(lg > -700, np.exp(np.minimum(lg, 700)), 0.0)


def band_vec(s_hat, mu_hat, ctilde):
    s_hat = np.maximum(np.asarray(s_hat, float), 1e-15)
    H = s_hat * a_star_vec(ctilde / s_hat)
    return np.asarray(mu_hat, float) - H, np.asarray(mu_hat, float) + H, H


def book_return(F: np.ndarray, S: np.ndarray) -> np.ndarray:
    """u_j = exact P&L of a coin-matched LONG-BASIS book (long 1 coin perp, short 1
    coin spot) over bar j -> j+1, expressed as a fraction of the spot notional at j.

        value change in USDT = Q (dF - dS);  notional = Q S_j
        =>  u_j = (F_{j+1} - F_j)/S_j - (S_{j+1} - S_j)/S_j

    No rebalancing is required (a coin-matched book is exactly delta neutral) and no
    approximation is made.  The MODELLED increment is dx_j = x_{j+1} - x_j with
    x = ln F - ln S; u and dx differ only by the log-vs-simple convexity of the two
    legs, which is measured rather than assumed (pre-registration §5, gate G4).
    """
    return (F[1:] - F[:-1]) / S[:-1] - (S[1:] - S[:-1]) / S[:-1]


def positions(x: np.ndarray, lower, upper, lag: int = 1):
    """Held positions under the frozen band with an execution lag of `lag` bars.

    sig_j  = -1 if x_j >= upper (basis rich -> SHORT basis: short perp, long spot)
             +1 if x_j <= lower (basis cheap -> LONG basis: long perp, short spot)
    state_j = running position implied by signals up to j (0 until the first signal)
    The trade implied by sig_j is executed `lag` bars later, so the position that
    earns the bar-j return u_j is state_{j-lag}.  Returns `held` of shape (m, n-1):
    held[:, j] multiplies u_j.
    """
    lower = np.atleast_1d(np.asarray(lower, float))[:, None]
    upper = np.atleast_1d(np.asarray(upper, float))[:, None]
    m, n = lower.size, x.size
    row = np.broadcast_to(x, (m, n))
    sig = np.where(row >= upper, -1, np.where(row <= lower, 1, 0)).astype(np.int8)
    nz = sig != 0
    idx = np.maximum.accumulate(np.where(nz, np.arange(n)[None, :], 0), axis=1)
    state = np.where(np.cumsum(nz, axis=1) > 0,
                     np.take_along_axis(sig, idx, axis=1), 0).astype(np.int8)
    held = np.zeros((m, n - 1), np.int8)
    if lag <= n - 1:
        held[:, lag:] = state[:, : n - 1 - lag]
    return state, held


def run(x, u, lower, upper, ctilde, dx=None, f_idx=None, f_rate=None,
        borrow_rate_per_bar=0.0, lag=1):
    """Backtest m frozen bands on one evaluation window.  All outputs shape (m,).

    Terminal position is FORCE-LIQUIDATED at the last bar, paying k (attempt1's
    reason: without it, "realised rate > 0" is an arithmetic identity because every
    completed half-cycle is deterministically profitable).
    """
    k = ctilde / 2.0
    state, held = positions(x, lower, upper, lag)
    m = held.shape[0]
    price = held @ u
    model = held @ dx if dx is not None else np.full(m, np.nan)
    # traded units: change of the HELD position, plus the forced liquidation
    hp = np.concatenate([np.zeros((m, 1), np.int8), held], axis=1).astype(np.int16)
    units = np.abs(np.diff(hp, axis=1)).sum(axis=1).astype(float) + np.abs(held[:, -1])
    rev = (np.abs(np.diff(hp, axis=1)) == 2).sum(axis=1)
    carry = np.zeros(m)
    if f_idx is not None and f_idx.size:
        ok = (f_idx >= 1) & (f_idx <= held.shape[1])
        # long basis (+1) is LONG the perp and pays funding when the rate is positive
        carry -= held[:, f_idx[ok] - 1] @ f_rate[ok]
    if borrow_rate_per_bar:
        # a long-basis position is SHORT spot and must borrow the coin
        carry -= borrow_rate_per_bar * (held == 1).sum(axis=1)
    return dict(price_pnl=price, model_pnl=model, carry_pnl=carry,
                cost=k * units, units=units, reversals=rev.astype(float),
                frac_in_market=(held != 0).mean(axis=1))


def run_grid(x, u, anchors, T_grid, tau, ctilde, dx=None, f_idx=None, f_rate=None,
             borrow_rate_per_bar=0.0, lag=1, fitter="moment",
             variants=("full", "mu", "s")):
    """Paired design: every training span is evaluated on the SAME windows.

    Returns dict variant -> dict of (n_anchors, n_T) arrays of PER-BAR rates.
    """
    T_grid = np.asarray(T_grid, int)
    Tref = int(T_grid.max())
    P = prefix_moments(x)
    fw = fit_window_moment if fitter == "moment" else fit_window
    keys = ("price_pnl", "model_pnl", "carry_pnl", "cost", "units",
            "reversals", "frac_in_market")
    out = {v: {kk: np.full((len(anchors), T_grid.size), np.nan) for kk in keys}
           for v in variants}
    for i, e in enumerate(anchors):
        _, mr, sr, _ = fw(P, e - Tref, e)
        est = [fw(P, e - T, e) for T in T_grid]
        ev = slice(e, e + tau)
        xe, ue = x[ev], u[e:e + tau - 1]
        dxe = None if dx is None else dx[e:e + tau - 1]
        if f_idx is None:
            fi = fr = None
        else:
            msk = (f_idx >= e) & (f_idx < e + tau)
            fi, fr = (f_idx[msk] - e).astype(int), f_rate[msk]
        st_v = np.array([e2[2] for e2 in est])
        mt_v = np.array([e2[1] for e2 in est])
        for v in variants:
            s_use = st_v if v in ("full", "s") else np.full_like(st_v, sr)
            m_use = mt_v if v in ("full", "mu") else np.full_like(mt_v, mr)
            los, his, _ = band_vec(s_use, m_use, ctilde)
            r = run(xe, ue, los, his, ctilde, dxe, fi, fr, borrow_rate_per_bar, lag)
            for kk in keys:
                out[v][kk][i] = r[kk]
    for v in variants:
        for kk in ("price_pnl", "model_pnl", "carry_pnl", "cost"):
            out[v][kk] = out[v][kk] / tau            # per-bar rates
    return out


# ------------------------------------------------------------ curve statistics
FORMS = {"inv_T": lambda T: 1.0 / T,
         "inv_sqrtT": lambda T: 1.0 / np.sqrt(T),
         "inv_T2": lambda T: 1.0 / T**2,
         "log_T": lambda T: -np.log(T)}


def fit_curve(R, T_grid, form="inv_T"):
    f = FORMS[form](np.asarray(T_grid, float))
    X = np.column_stack([np.ones(f.size), f])
    b, *_ = np.linalg.lstsq(X, R, rcond=None)
    res = R - X @ b
    return dict(intercept=float(b[0]), slope=float(b[1]),
                a_hat=float(-b[1] / b[0]) if b[0] != 0 else np.nan,
                sse=float(res @ res))


def ou_path(n, kappa, mu, s, rng, reps=None):
    """Exact-discretisation stationary OU on a unit-spacing grid (vectorised).

    reps=None -> shape (n,); reps=m -> shape (m, n) of independent paths.
    """
    from scipy.signal import lfilter
    rho = np.exp(-kappa)
    m = 1 if reps is None else reps
    e = s * np.sqrt(1 - rho * rho) * rng.standard_normal((m, n))
    e[:, 0] = s * rng.standard_normal(m)
    x = mu + lfilter([1.0], [1.0, -rho], e, axis=1)
    return x[0] if reps is None else x
