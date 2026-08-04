"""Shared machinery for the OP1 horizon-structure / order-flow test.

Implements, in one place and with consistent conventions:

  * the exact horizon-sign functional A(l) of attempt1 Definition 1, in the
    *discrete-time* form that is used identically for data and for model, so
    predicted and measured flips are apples-to-apples;
  * attempt2's positive kernel N(y) (Lemma 2) and the Theorem-4 band-share
    criterion, used to certify that a predicted theta-sign-change really shows
    up in A;
  * attempt1's fast-layer primitives (F1) flow spectrum, (F2) impact transfer
    function, the local slopes theta_u, theta_T, and the closed-form first-flip
    horizon h1* of eq. (4.1);
  * estimators for those primitives from real 1-minute signed order flow.

CONVENTIONS (fixed once, checked by synthetic tests in test_core.py)
  - Time unit = 1 minute throughout.  Crypto trades 24/7, so calendar minutes
    == trading minutes; there is no session-clock ambiguity.
  - Fourier convention e^{-i w t} (numpy's).  A causal filter y = h*x has
    transfer function H(w) = sum_k h_k e^{-i w k} = E[Y conj(X)] / E[|X|^2].
  - With that convention attempt1's (F2) reads T(w) = G_inf * (1 + (i w tG)^b),
    (i w)^b = w^b (cos(pi b/2) + i sin(pi b/2)) for w > 0, so Im T > 0.
  - A(l) is built from the return autocovariance C_r(h) at lags h = 1..2l-1
    only, so it is exactly invariant to adding white noise to returns
    (attempt1 P1 / attempt2 Cor 3.2) in discrete time too.
"""
from __future__ import annotations

import numpy as np
from scipy import optimize, special

# ---------------------------------------------------------------------------
# 1.  A(l) : the horizon-sign functional
# ---------------------------------------------------------------------------


def acf_from_series(x: np.ndarray, max_lag: int) -> np.ndarray:
    """Sample autocovariance C(0..max_lag) of a 1-D series, via FFT.

    Uses the standard (biased, 1/N) normalisation; the 1/N factor is common to
    every lag so it cannot move a sign change of A.
    """
    x = np.asarray(x, dtype=np.float64)
    x = x - x.mean()
    n = x.size
    nfft = 1 << int(np.ceil(np.log2(2 * n)))
    f = np.fft.rfft(x, nfft)
    ac = np.fft.irfft(f * np.conj(f), nfft)[: max_lag + 1]
    return ac / n


def A_from_acf(acf: np.ndarray, lags: np.ndarray, min_lag: int = 1) -> np.ndarray:
    """A(l) = sum_{h=1}^{2l-1} (l - |h - l|) C_r(h)   [exact identity].

    Derivation: A(l) = Cov(sum_{i<l} r_{t+i}, sum_{j<l} r_{t+l+j})
                     = sum_{i,j} C_r(l + j - i), and the lag h = l + j - i is
    hit with multiplicity l - |h - l| for h in 1..2l-1.

    min_lag > 1 drops the first (min_lag - 1) return lags from the sum.  This
    is the microstructure-immune variant: an i.i.d. pricing error in the LOG
    PRICE (the standard microstructure-noise model) makes returns MA(1), which
    touches only h = 1, where its weight is l - |1 - l| = 1 for every l.  It
    therefore adds the CONSTANT C_eps(1) = -sigma_eps^2 to A(l) at every
    horizon -- it is not killed by attempt1's (P1), whose parenthetical
    ("any i.i.d. pricing-error component") is an overreach: (P1) kills noise
    that is white in RETURNS, and an i.i.d. error in PRICE is not.
    min_lag = 2 removes that contribution exactly, at the cost of the genuine
    C(1), whose weight is 1 out of a total weight of l^2.
    """
    out = np.empty(len(lags), dtype=np.float64)
    for k, ell in enumerate(lags):
        ell = int(ell)
        if 2 * ell <= min_lag:
            out[k] = np.nan
            continue
        h = np.arange(min_lag, 2 * ell)
        w = ell - np.abs(h - ell)
        out[k] = float(np.dot(w, acf[h]))
    return out


def V_from_acf(acf: np.ndarray, lags: np.ndarray) -> np.ndarray:
    """V(l) = Var(p_{t+l} - p_t) = l*C(0) + 2 sum_{h=1}^{l-1} (l-h) C(h)."""
    out = np.empty(len(lags), dtype=np.float64)
    for k, ell in enumerate(lags):
        ell = int(ell)
        h = np.arange(1, ell)
        out[k] = ell * acf[0] + 2.0 * float(np.dot(ell - h, acf[h]))
    return out


def acf_from_spectrum(S: np.ndarray, w: np.ndarray, max_lag: int,
                      block: int = 512) -> np.ndarray:
    """C(h) = (1/pi) int_0^pi S(w) cos(w h) dw, by trapezoid on the given grid.

    `w` must be an increasing grid on (0, pi]; `S` the (one-sided, discrete-time)
    spectral density on it.  Blocked over lags: the naive (max_lag x n_w) dense
    outer product reaches tens of GB for the grids used on real data.
    """
    out = np.empty(max_lag + 1, dtype=np.float64)
    for lo in range(0, max_lag + 1, block):
        h = np.arange(lo, min(lo + block, max_lag + 1))
        out[lo:lo + h.size] = np.trapz(S[None, :] * np.cos(np.outer(h, w)),
                                       w, axis=1) / np.pi
    return out


def acf_from_uniform_spectrum(S: np.ndarray, nperseg: int, max_lag: int,
                              nyquist: float = 0.0) -> np.ndarray:
    """Exact, O(M log M) version of acf_from_spectrum for a UNIFORM grid.

    `S` is the one-sided spectrum on w_k = 2 pi k / nperseg for k = 1 .. M/2-1
    (exactly what welch_spectra returns after its slice).  With trapezoid
    weights the discretisation of C(h) = (1/pi) int_0^pi S cos(w h) dw is
    identical to irfft of the full one-sided array, so this is not an
    approximation of the blocked routine above -- it is the same sum.

    The DC bin is set to 0: Welch demeans every segment, and a nonzero DC
    component would add a pure c*l^2 drift term to A(l), which is exactly what
    demeaning the returns is there to remove.
    """
    full = np.zeros(nperseg // 2 + 1, dtype=np.float64)
    full[1:1 + S.size] = S
    full[-1] = nyquist
    return np.fft.irfft(full, nperseg)[: max_lag + 1]


def first_sign_change(lags: np.ndarray, vals: np.ndarray) -> tuple[float, int, int] | None:
    """First l at which `vals` changes sign, log-interpolated. Returns
    (l_cross, sign_before, sign_after) or None."""
    s = np.sign(vals)
    nz = np.flatnonzero(s != 0)
    if nz.size == 0:
        return None
    s = s[nz]
    ll = np.asarray(lags, dtype=float)[nz]
    idx = np.flatnonzero(s[:-1] != s[1:])
    if idx.size == 0:
        return None
    i = idx[0]
    v0, v1 = vals[nz][i], vals[nz][i + 1]
    t = abs(v0) / (abs(v0) + abs(v1))
    lcr = float(np.exp(np.log(ll[i]) + t * (np.log(ll[i + 1]) - np.log(ll[i]))))
    return lcr, int(s[i]), int(s[i + 1])


def all_sign_changes(lags: np.ndarray, vals: np.ndarray) -> list[tuple[float, int, int]]:
    out = []
    vals = np.asarray(vals, dtype=float)
    fin = np.isfinite(vals)
    lags, vals = np.asarray(lags, float)[fin], vals[fin]
    s = np.sign(vals)
    nz = np.flatnonzero(s != 0)
    s, ll, vv = s[nz], np.asarray(lags, float)[nz], np.asarray(vals, float)[nz]
    for i in np.flatnonzero(s[:-1] != s[1:]):
        t = abs(vv[i]) / (abs(vv[i]) + abs(vv[i + 1]))
        lcr = float(np.exp(np.log(ll[i]) + t * (np.log(ll[i + 1]) - np.log(ll[i]))))
        out.append((lcr, int(s[i]), int(s[i + 1])))
    return out


# ---------------------------------------------------------------------------
# 2.  attempt2's positive kernel  N(y)  (Lemma 2) and Theorem 4
# ---------------------------------------------------------------------------


def kernel_N(y: np.ndarray) -> np.ndarray:
    """N(y) = (2/pi) int_{X}^{2X} (1-cos x) x^{-2} dx,  X = e^y.   [attempt2 Lemma 2]

    Exact antiderivative -(1-cos x)/x + Si(x); small/large-X series used where
    the closed form loses precision.
    """
    y = np.asarray(y, dtype=np.float64)
    X = np.exp(y)
    out = np.empty_like(X)

    small = X < 1e-4
    if small.any():
        Xs = X[small]
        out[small] = (2.0 / np.pi) * (Xs / 2.0 - 7.0 * Xs**3 / 72.0)

    large = X > 1e6
    if large.any():
        Xl = X[large]
        out[large] = (2.0 / np.pi) * (1.0 / (2 * Xl)
                                      + np.sin(Xl) / Xl**2
                                      - np.sin(2 * Xl) / (4 * Xl**2))

    mid = ~(small | large)
    if mid.any():
        Xm = X[mid]
        si2, _ = special.sici(2 * Xm)
        si1, _ = special.sici(Xm)
        out[mid] = (2.0 / np.pi) * ((1 - np.cos(Xm)) / Xm
                                    - (1 - np.cos(2 * Xm)) / (2 * Xm)
                                    + si2 - si1)
    return out


def A_positive_kernel(ell: float, w: np.ndarray, S: np.ndarray) -> float:
    """A(l) = -l * int_0^inf S'(w) N(ln w l) dw   [attempt2 Theorem 1, eq (2.2)].

    Continuous-time form; used as an independent cross-check of A_from_acf and
    as the engine of the Theorem-4 diagnostics.  `w` is a log-spaced grid.
    """
    lnw = np.log(w)
    dS = np.gradient(S, w)
    return float(-ell * np.trapz(dS * kernel_N(lnw + np.log(ell)), w))


def band_share(ell: float, w: np.ndarray, S: np.ndarray,
               w_lo: float, w_hi: float) -> float:
    """R_in/R_out of attempt2 Theorem 4 for the band J = [w_lo, w_hi].

    Ratio > 1  =>  sign A(l) = sign(theta) on J, unconditionally.
    """
    dS = np.abs(np.gradient(S, w))
    ker = kernel_N(np.log(w) + np.log(ell))
    inb = (w >= w_lo) & (w <= w_hi)
    r_in = np.trapz(np.where(inb, dS * ker, 0.0), w)
    r_out = np.trapz(np.where(inb, 0.0, dS * ker), w)
    return float(r_in / r_out) if r_out > 0 else np.inf


# ---------------------------------------------------------------------------
# 3.  attempt1 fast layer: primitives, slopes, and the closed-form h1*
# ---------------------------------------------------------------------------


def S_flow_matern(w: np.ndarray, c_u: float, gamma: float, tau_m: float) -> np.ndarray:
    """(F1)  S_u(w) = c_u (tau_m^-2 + w^2)^{(gamma-1)/2}."""
    return c_u * (tau_m ** -2 + w ** 2) ** ((gamma - 1.0) / 2.0)


def T_impact(w: np.ndarray, G_inf: float, tau_G: float, beta: float) -> np.ndarray:
    """(F2)  T(w) = G_inf (1 + (i w tau_G)^beta),  (i w)^b = w^b e^{i pi b/2}."""
    return G_inf * (1.0 + (w * tau_G) ** beta * np.exp(1j * np.pi * beta / 2.0))


def theta_u(w: np.ndarray, gamma: float, tau_m: float) -> np.ndarray:
    """-dlnS_u/dlnw = (1-gamma) w^2/(tau_m^-2 + w^2)   [attempt1 sec 4.2]."""
    return (1.0 - gamma) * w ** 2 / (tau_m ** -2 + w ** 2)


def theta_T(w: np.ndarray, tau_G: float, beta: float) -> np.ndarray:
    """-dln|T|^2/dlnw = -2b (c_b z + z^2)/(1 + 2 c_b z + z^2), z = (w tau_G)^b."""
    cb = np.cos(np.pi * beta / 2.0)
    z = (w * tau_G) ** beta
    return -2.0 * beta * (cb * z + z ** 2) / (1.0 + 2.0 * cb * z + z ** 2)


def h1_star_closed(gamma: float, tau_m: float, tau_G: float,
                   beta: float | None = None) -> float:
    """attempt1 eq. (4.1): h1* = tau_m sqrt((1-mu)/mu), mu = f((tau_G/tau_m)^beta).

    NOTE (4.1) is derived using the (F3) balance 2*beta = 1-gamma; pass beta
    explicitly only for a sensitivity check.
    """
    if beta is None:
        beta = (1.0 - gamma) / 2.0
    cb = np.cos(np.pi * beta / 2.0)
    z1 = (tau_G / tau_m) ** beta
    mu = (cb * z1 + z1 ** 2) / (1.0 + 2.0 * cb * z1 + z1 ** 2)
    return float(tau_m * np.sqrt((1.0 - mu) / mu))


def h1_star_exact_root(gamma: float, tau_m: float, tau_G: float,
                       beta: float) -> float | None:
    """Numerical root of theta(w) = theta_u + theta_T = 0 (the theory's actual
    first-flip prediction; (4.1) is its closed-form approximation)."""
    def th(lw):
        w = np.exp(lw)
        return theta_u(np.array([w]), gamma, tau_m)[0] + theta_T(np.array([w]), tau_G, beta)[0]

    grid = np.log(np.logspace(-7, np.log10(np.pi), 4000))
    v = np.array([th(x) for x in grid])
    sgn = np.sign(v)
    idx = np.flatnonzero(sgn[:-1] * sgn[1:] < 0)
    if idx.size == 0:
        return None
    # first flip in HORIZON order = highest frequency root
    i = idx[-1]
    lw = optimize.brentq(th, grid[i], grid[i + 1])
    return float(1.0 / np.exp(lw))


# ---------------------------------------------------------------------------
# 4.  Spectral estimation from data (Welch, with cross-spectra)
# ---------------------------------------------------------------------------


def welch_spectra(r: np.ndarray, q: np.ndarray, nperseg: int,
                  noverlap: int | None = None) -> dict:
    """One-sided Welch auto/cross spectra of (r, q), Hann window, mean-removed.

    Returns w (rad/min, excluding 0 and Nyquist), S_rr, S_qq, S_rq (complex),
    coherence, and the transfer-function estimate T = S_rq / S_qq.
    Normalisation is the standard S = |X|^2 / (fs * sum(win^2)) with fs = 1, so
    S is a spectral density per rad/min up to the usual 2*pi convention factor;
    all quantities used downstream are either ratios or sign structures, both
    normalisation-invariant.
    """
    if noverlap is None:
        noverlap = nperseg // 2
    step = nperseg - noverlap
    n = min(r.size, q.size)
    starts = np.arange(0, n - nperseg + 1, step)
    win = np.hanning(nperseg + 1)[:-1]
    scale = 1.0 / (win ** 2).sum()
    nf = nperseg // 2 + 1
    acc_rr = np.zeros(nf)
    acc_qq = np.zeros(nf)
    acc_rq = np.zeros(nf, dtype=complex)
    m = 0
    for s in starts:
        rs = r[s:s + nperseg]
        qs = q[s:s + nperseg]
        if not (np.isfinite(rs).all() and np.isfinite(qs).all()):
            continue
        R = np.fft.rfft((rs - rs.mean()) * win)
        Q = np.fft.rfft((qs - qs.mean()) * win)
        acc_rr += (R * np.conj(R)).real
        acc_qq += (Q * np.conj(Q)).real
        acc_rq += R * np.conj(Q)
        m += 1
    acc_rr *= 2 * scale / m
    acc_qq *= 2 * scale / m
    acc_rq *= 2 * scale / m
    w = 2 * np.pi * np.arange(nf) / nperseg
    sl = slice(1, nf - 1)
    S_rr, S_qq, S_rq, w = acc_rr[sl], acc_qq[sl], acc_rq[sl], w[sl]
    coh = np.abs(S_rq) ** 2 / (S_rr * S_qq)
    return dict(w=w, S_rr=S_rr, S_qq=S_qq, S_rq=S_rq, coh=coh,
                T=S_rq / S_qq, nseg=m)


def logbin(w: np.ndarray, *arrays, nbins: int = 80) -> tuple:
    """Average arrays over `nbins` equal-width bins in ln w (complex-safe)."""
    lw = np.log(w)
    edges = np.linspace(lw[0], lw[-1], nbins + 1)
    idx = np.clip(np.digitize(lw, edges) - 1, 0, nbins - 1)
    cnt = np.bincount(idx, minlength=nbins)
    keep = cnt > 0
    wb = np.exp(np.bincount(idx, weights=lw, minlength=nbins)[keep] / cnt[keep])
    outs = [wb]
    for a in arrays:
        if np.iscomplexobj(a):
            re = np.bincount(idx, weights=a.real, minlength=nbins)[keep] / cnt[keep]
            im = np.bincount(idx, weights=a.imag, minlength=nbins)[keep] / cnt[keep]
            outs.append(re + 1j * im)
        else:
            outs.append(np.bincount(idx, weights=a, minlength=nbins)[keep] / cnt[keep])
    outs.append(cnt[keep])
    return tuple(outs)


# ---------------------------------------------------------------------------
# 5.  Fits of the two primitives
# ---------------------------------------------------------------------------


def fit_flow_matern(w: np.ndarray, S: np.ndarray, w_max: float,
                    with_floor: bool = False) -> dict:
    """Fit (F1) to the binned flow spectrum by least squares in log S.

    with_floor adds a white (uncorrelated-order) component S -> S_matern + s0,
    which real 1-minute flow certainly has; both variants are reported.
    """
    m = w <= w_max
    ww, SS = w[m], S[m]
    lS = np.log(SS)

    if not with_floor:
        def resid(p):
            lc, g, ltm = p
            return np.log(S_flow_matern(ww, np.exp(lc), g, np.exp(ltm))) - lS
        p0 = [np.log(SS[0]), 0.5, np.log(60.0)]
        bounds = ([-50, 0.001, np.log(1.5)], [50, 0.999, np.log(3e5)])
    else:
        def resid(p):
            lc, g, ltm, ls0 = p
            return np.log(S_flow_matern(ww, np.exp(lc), g, np.exp(ltm))
                          + np.exp(ls0)) - lS
        p0 = [np.log(SS[0]), 0.5, np.log(60.0), np.log(SS[-1])]
        bounds = ([-50, 0.001, np.log(1.5), -80], [50, 0.999, np.log(3e5), 50])

    res = optimize.least_squares(resid, p0, bounds=bounds, max_nfev=20000)
    p = res.x
    out = dict(c_u=float(np.exp(p[0])), gamma=float(p[1]), tau_m=float(np.exp(p[2])),
               rms_log=float(np.sqrt(np.mean(res.fun ** 2))), success=bool(res.success))
    if with_floor:
        out["s0"] = float(np.exp(p[3]))
    return out


def fit_transfer(w: np.ndarray, T: np.ndarray, w_max: float,
                 weights: np.ndarray | None = None) -> dict:
    """Fit (F2) T(w) = G_inf (1 + (i w tau_G)^beta) by complex least squares.

    Fitted on Re and Im jointly, scaled by |T| so that low- and high-frequency
    bins carry comparable weight.
    """
    m = w <= w_max
    ww, TT = w[m], T[m]
    sc = np.abs(TT)
    wt = np.ones_like(ww) if weights is None else weights[m]

    def resid(p):
        lG, ltG, b = p
        mod = T_impact(ww, np.exp(lG), np.exp(ltG), b)
        return np.concatenate([(mod.real - TT.real) / sc * wt,
                               (mod.imag - TT.imag) / sc * wt])

    best = None
    for tg0 in (5.0, 30.0, 200.0, 2000.0):
        for b0 in (0.15, 0.25, 0.4):
            p0 = [np.log(max(abs(TT[0]), 1e-12)), np.log(tg0), b0]
            try:
                res = optimize.least_squares(
                    resid, p0, bounds=([-80, np.log(1e-2), 0.01],
                                       [80, np.log(1e6), 0.95]), max_nfev=20000)
            except Exception:
                continue
            if best is None or res.cost < best.cost:
                best = res
    p = best.x
    return dict(G_inf=float(np.exp(p[0])), tau_G=float(np.exp(p[1])),
                beta=float(p[2]),
                rms=float(np.sqrt(np.mean(best.fun ** 2))), success=bool(best.success))


def fit_flow_acf(acf: np.ndarray, lag_max: int, with_floor: bool = False,
                 nlag_pts: int = 200) -> dict:
    """Independent time-domain route to (gamma, tau_m):
    C(t)/C(0) = a t^{-gamma} exp(-t/tau_m) [+ c], fitted in log space.

    Sampled on LOG-SPACED lags, not on every integer lag: with lag_max ~ 10^4
    a uniform fit is dominated by the 10^4 large lags and is blind to the
    power-law region, and it is also dominated by the residual 1440-min diurnal
    ripple.  `with_floor` adds a constant c, which is what an ACF that levels
    off at large lag (rather than cutting off exponentially) actually needs; a
    fit without it is forced to push tau_m to the top of its range.
    """
    t_all = np.arange(1, lag_max + 1, dtype=float)
    c_all = acf[1:lag_max + 1] / acf[0]
    idx = np.unique(np.round(np.logspace(0, np.log10(lag_max), nlag_pts)
                             ).astype(int)) - 1
    t, c = t_all[idx], c_all[idx]
    ok = c > 0
    t, c = t[ok], c[ok]
    lc = np.log(c)

    if not with_floor:
        def resid(p):
            la, g, ltm = p
            return (la - g * np.log(t) - t / np.exp(ltm)) - lc
        p0 = [np.log(c[0]), 0.5, np.log(200.0)]
        bounds = ([-50, 0.001, np.log(1.5)], [50, 0.999, np.log(3e5)])
    else:
        def resid(p):
            la, g, ltm, lcf = p
            return np.log(np.exp(la) * t ** (-g) * np.exp(-t / np.exp(ltm))
                          + np.exp(lcf)) - lc
        p0 = [np.log(c[0]), 0.5, np.log(200.0), np.log(max(c[-1], 1e-8))]
        bounds = ([-50, 0.001, np.log(1.5), -50],
                  [50, 0.999, np.log(3e5), 50])

    res = optimize.least_squares(resid, p0, bounds=bounds, max_nfev=40000)
    out = dict(a=float(np.exp(res.x[0])), gamma=float(res.x[1]),
               tau_m=float(np.exp(res.x[2])),
               rms_log=float(np.sqrt(np.mean(res.fun ** 2))), n=int(t.size),
               lag_max=int(lag_max))
    if with_floor:
        out["floor"] = float(np.exp(res.x[3]))
    return out
