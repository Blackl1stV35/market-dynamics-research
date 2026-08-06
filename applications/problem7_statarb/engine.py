"""
Problem 7 applied test — shared engine.

Everything here is DGP-agnostic: it takes a price series and produces the plug-in
Bertram backtest exactly as specified in
`applications/problem7_statarb_test_preregistration.md`.
Used by both `synthetic_validation.py` (synthetic ground truth) and the real-data run.
"""
import numpy as np
from scipy.optimize import brentq
from scipy.special import dawsn

SQ2 = np.sqrt(2.0)


# ---------------------------------------------------------------- oracle side
def D(a):
    """D(a) = sqrt(2) * Dawson(a/sqrt(2))  ==  e^{-a^2/2} * int_0^a e^{u^2/2} du."""
    return SQ2 * dawsn(a / SQ2)


def a_star(c):
    """Unique root of c = 2a - 2D(a)  (Bertram optimum, standardised units)."""
    if c <= 0:
        return 0.0
    f = lambda a: 2 * a - 2 * D(a) - c
    hi = max(2.0, c)
    while f(hi) < 0:
        hi *= 2.0
    return brentq(f, 1e-13, hi, xtol=1e-14, rtol=8.9e-16)


def script_A(c, x):
    """A(c, kappa*Delta) = Q [ 1/4 Psi'^2 phi_s + phi_mu ]; also returns the channel split."""
    a = a_star(c)
    dst = D(a)                      # = a - c/2 exactly at the optimum (attempt1 eq. (1));
    Q = a / dst                     # using D(a) avoids catastrophic cancellation at large c
    psip = a - c / (2 * a * dst)
    phis = 1.0 if x <= 0 else x / np.tanh(x)
    phimu = 1.0 if x <= 0 else (x / 2.0) / np.tanh(x / 2.0)
    s_ch = 0.25 * psip**2 * phis
    return Q * (s_ch + phimu), s_ch / (s_ch + phimu), psip, a, Q


def oracle_rate(kappa, sigma, ctilde):
    """Pi~*(ctilde) = sigma sqrt(kappa/pi) exp(-a*^2/2) per unit time, price units."""
    s = sigma / np.sqrt(2 * kappa)
    a = a_star(ctilde / s)
    return sigma * np.sqrt(kappa / np.pi) * np.exp(-a * a / 2.0)


def long_run_rate(A, m, c, kappa, s):
    """Exact true long-run rate of a frozen band (attempt1 eq. (2)), in PRICE units.

    A, m, c are in STANDARDISED units (half-width, centre offset and round-trip cost,
    all divided by the true stationary sd s).  Evaluated in log space: G(a) = e^{a^2/2}D(a)
    overflows float64 for |a| > 38, which happens for badly mis-centred plug-in bands.
    """
    if 2 * A <= c:
        return 0.0
    al, be = m + A, m - A
    M = max(al * al, be * be) / 2.0
    dg = np.exp(al * al / 2.0 - M) * D(al) - np.exp(be * be / 2.0 - M) * D(be)
    if dg <= 0:
        return 0.0
    log_rate = (np.log(2 * (2 * A - c)) - np.log(np.sqrt(2 * np.pi))
                - M - np.log(dg) + np.log(kappa * s))
    return float(np.exp(log_rate)) if log_rate > -700 else 0.0


# ------------------------------------------------------------- estimation side
def fit_ou(x):
    """Exact-discretisation Gaussian AR(1) MLE (== OLS with intercept), Delta = 1 step.

    Returns (kappa_hat, mu_hat, s_hat, rho_hat). s_hat = sigma_hat/sqrt(2 kappa_hat) is
    the stationary sd -- by Theorem 1 the policy depends on the estimates only through
    (s_hat, mu_hat).
    """
    return _ar1(*_raw_moments(x))


def _raw_moments(x):
    y0, y1 = x[:-1], x[1:]
    n = y0.size
    return n, y0.sum(), y1.sum(), (y0 * y0).sum(), (y1 * y1).sum(), (y0 * y1).sum()


def _ar1(n, s0, s1, q0, q1, sc):
    """Closed-form OLS AR(1) with intercept == exact-discretisation Gaussian MLE."""
    m0, m1 = s0 / n, s1 / n
    v0 = q0 / n - m0 * m0
    v1 = q1 / n - m1 * m1
    cv = sc / n - m0 * m1
    rho = cv / v0 if v0 > 0 else 0.0
    rho_c = min(max(rho, 1e-8), 1 - 1e-8)
    mu = (m1 - rho * m0) / (1 - rho_c)
    vinn2 = max(v1 - rho * rho * v0, 1e-300)
    return (float(-np.log(rho_c)), float(mu),
            float(np.sqrt(vinn2 / (1 - rho_c**2))), float(rho))


def prefix_moments(x):
    """Prefix sums giving every trailing-window AR(1) fit in O(1)."""
    z = np.zeros(1)
    return dict(S1=np.concatenate([z, np.cumsum(x)]),
                S2=np.concatenate([z, np.cumsum(x * x)]),
                SC=np.concatenate([z, np.cumsum(x[:-1] * x[1:]), [0.0]]))


def fit_window(P, a, b):
    """Exact OLS AR(1) on x[a:b] using prefix sums (identical to fit_ou(x[a:b]))."""
    n = b - 1 - a
    S1, S2, SC = P["S1"], P["S2"], P["SC"]
    return _ar1(n, S1[b - 1] - S1[a], S1[b] - S1[a + 1],
                S2[b - 1] - S2[a], S2[b] - S2[a + 1], SC[b - 1] - SC[a])


def fit_window_moment(P, a, b):
    """PRIMARY estimator: mu_hat = window mean, s_hat = window sd (ddof=1).

    Identical to fit_moment(x[a:b]) for (mu_hat, s_hat); kappa_hat is the lag-1
    autocorrelation estimate, reported only (Theorem 1: the policy never uses it).
    """
    n = b - a
    S1, S2, SC = P["S1"], P["S2"], P["SC"]
    m = (S1[b] - S1[a]) / n
    var = max((S2[b] - S2[a]) / n - m * m, 0.0) * n / (n - 1)
    k, _, _, rho = _ar1(n - 1, S1[b - 1] - S1[a], S1[b] - S1[a + 1],
                        S2[b - 1] - S2[a], S2[b] - S2[a + 1], SC[b - 1] - SC[a])
    return k, float(m), float(np.sqrt(var)), rho



def fit_moment(x):
    """Sample-moment variant: mu_hat = sample mean, s_hat = sample sd (robustness arm)."""
    y0, y1 = x[:-1], x[1:]
    z0, z1 = y0 - y0.mean(), y1 - y1.mean()
    rho = float(np.dot(z0, z1) / np.dot(z0, z0))
    rho_c = min(max(rho, 1e-8), 1 - 1e-8)
    return float(-np.log(rho_c)), float(x.mean()), float(x.std(ddof=1)), rho


def band(s_hat, mu_hat, ctilde):
    """Plug-in Bertram band in price units. Self-protection: upper-lower = 2H > ctilde."""
    s_hat = max(s_hat, 1e-12)
    a = a_star(ctilde / s_hat)
    H = s_hat * a
    return mu_hat - H, mu_hat + H, H


# ------------------------------------------------------------------- backtest
def backtest(p, lower, upper, ctilde, tradable=None):
    """Frozen double-threshold reversal policy, executed at the observed prices.

    Position rule: pos_t = -1 if p_t >= upper, +1 if p_t <= lower, else pos_{t-1};
    pos_{-1} = 0. Cost k = ctilde/2 per unit traded, so a reversal (2 units) costs
    ctilde exactly -- the theorem's per-half-cycle cost. The open position is
    FORCE-LIQUIDATED at the last price, paying k (without this the test of
    "realised rate > 0" is vacuous: every COMPLETED half-cycle is deterministically
    profitable because both fills lie outside the band).

    `tradable`: optional bool mask; where False no position change may occur (used to
    freeze positions across contract handovers).
    Returns (pnl, n_units_traded, n_reversals, frac_time_in_market).
    """
    n = p.size
    k = ctilde / 2.0
    sig = np.where(p >= upper, -1, np.where(p <= lower, 1, 0)).astype(np.int8)
    if tradable is not None:
        sig = np.where(tradable, sig, 0).astype(np.int8)
    nz = sig != 0
    idx = np.maximum.accumulate(np.where(nz, np.arange(n), 0))
    pos = np.where(np.cumsum(nz) > 0, sig[idx], 0).astype(np.int8)
    dpos = np.diff(np.concatenate([[0], pos]))
    gross = float(np.sum(pos[:-1] * np.diff(p)))
    units = float(np.sum(np.abs(dpos)) + abs(pos[-1]))   # + forced liquidation
    pnl = gross - k * units
    return pnl, units, int(np.sum(np.abs(dpos) == 2)), float(np.mean(pos != 0))


def backtest_multi(p, lower, upper, ctilde, tradable=None, handover=None):
    """Vectorised `backtest` over m bands sharing one evaluation window. Returns pnl (m,).

    `handover` (bool mask, PRIMARY contract-roll rule): on those days the c1/c2 labels
    refer to a new contract pair, so the observed jump is not a position holder's PnL --
    `Delta p` is zeroed there, and a roll cost `k` is charged for any open position. The
    band logic still applies at the new level (it is a real tradeable price).
    """
    lower = np.asarray(lower, float)[:, None]
    upper = np.asarray(upper, float)[:, None]
    m, n = lower.size, p.size
    k = ctilde / 2.0
    row = np.broadcast_to(p, (m, n))
    sig = np.where(row >= upper, -1, np.where(row <= lower, 1, 0)).astype(np.int8)
    if tradable is not None:
        sig = np.where(tradable[None, :], sig, 0).astype(np.int8)
    nz = sig != 0
    idx = np.maximum.accumulate(np.where(nz, np.arange(n)[None, :], 0), axis=1)
    pos = np.where(np.cumsum(nz, axis=1) > 0,
                   np.take_along_axis(sig, idx, axis=1), 0).astype(np.int8)
    dp = np.diff(p).astype(float)
    if handover is not None:
        dp = np.where(handover[1:], 0.0, dp)
    gross = (pos[:, :-1] * dp[None, :]).sum(axis=1)
    dpos = np.diff(np.concatenate([np.zeros((m, 1), np.int8), pos], axis=1), axis=1)
    units = np.abs(dpos).sum(axis=1).astype(float) + np.abs(pos[:, -1])
    if handover is not None:
        units = units + np.abs(pos[:, :-1][:, handover[1:]]).sum(axis=1)
    return gross - k * units


def run_grid(x, anchors, T_grid, tau, ctilde, fitter=fit_ou, tradable=None,
             handover=None, variants=("full", "mu", "s")):
    """Paired design: EVERY training span is evaluated on the SAME evaluation windows.

    anchors: indices e where evaluation starts. Training for span T is x[e-T:e];
    evaluation is x[e:e+tau]. T_ref := max(T_grid) supplies the 'reference' estimate
    used by the channel-decomposition variants.
    Returns dict variant -> array (len(anchors), len(T_grid)) of realised rates PnL/tau.
    """
    T_grid = np.asarray(T_grid, int)
    Tref = int(T_grid.max())
    fw = {fit_ou: fit_window, fit_moment: fit_window_moment}.get(fitter)
    P = prefix_moments(x) if fw else None
    out = {v: np.full((len(anchors), len(T_grid)), np.nan) for v in variants}
    for i, e in enumerate(anchors):
        kr, mr, sr, _ = fw(P, e - Tref, e) if fw else fitter(x[e - Tref:e])
        ev = x[e:e + tau]
        tr = None if tradable is None else tradable[e:e + tau]
        hv = None if handover is None else handover[e:e + tau]
        est = [fw(P, e - T, e) if fw else fitter(x[e - T:e]) for T in T_grid]
        for v in variants:
            los, his = [], []
            for (kt, mt, st, _) in est:
                s_use, m_use = (st, mt) if v == "full" else ((sr, mt) if v == "mu" else (st, mr))
                lo, hi, _ = band(s_use, m_use, ctilde)
                los.append(lo); his.append(hi)
            out[v][i] = backtest_multi(ev, los, his, ctilde, tr, hv) / tau
    return out


# ------------------------------------------------------------ curve statistics
FORMS = {"inv_T": lambda T: 1.0 / T,
         "inv_sqrtT": lambda T: 1.0 / np.sqrt(T),
         "inv_T2": lambda T: 1.0 / T**2,
         "log_T": lambda T: -np.log(T)}


def fit_curve(Rbar, T_grid, form="inv_T"):
    """OLS of Rbar on (1, f(T)). For f = 1/T:  intercept = P, slope = -P*a, so a = -b1/b0."""
    f = FORMS[form](np.asarray(T_grid, float))
    X = np.column_stack([np.ones(f.size), f])
    b, *_ = np.linalg.lstsq(X, Rbar, rcond=None)
    resid = Rbar - X @ b
    return dict(intercept=float(b[0]), slope=float(b[1]),
                a_hat=float(-b[1] / b[0]) if b[0] != 0 else np.nan,
                sse=float(np.dot(resid, resid)))


def block_bootstrap_idx(n, block, reps, rng):
    """Circular moving-block bootstrap indices over the anchor axis."""
    nb = int(np.ceil(n / block))
    starts = rng.integers(0, n, size=(reps, nb))
    off = np.arange(block)
    return (starts[:, :, None] + off[None, None, :]).reshape(reps, -1)[:, :n] % n
