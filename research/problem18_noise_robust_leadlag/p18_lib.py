"""
Problem 18 -- noise-robust lead-lag delay estimation.

Core simulation + estimator library. Everything here implements, directly, the
toy synchronous-Bachelier construction worked through by hand in
notes/problem18_noise_robust_leadlag/attempt1.md Sections 2-4:

  - HRY's (2013, Bernoulli 19(2)) own "Preliminaries" toy computation (their
    eqs. (8)-(9), Section 3.2) generalized to observed prices contaminated by
    additive iid microstructure noise (Christensen, Kinnebrock & Podolskij
    2010's noise model), with the NAIVE (raw, noise-blind) contrast built
    exactly as HRY define it, and a PRE-AVERAGED, noise-robustified contrast
    built by substituting CKP's own pre-averaged returns (their eq. (6), tent
    kernel g0(x) = min(x, 1-x)) into the same overlap-sum contrast structure,
    following CKP's own "pre-averaged Hayashi-Yoshida" construction (their
    eq. (27), Section 3.6) -- the combination this problem attempts to prove.

Provenance: no code from any other problem in this repo is reused here (this
is a self-contained new construction); the *mathematical* mechanism being
implemented (why the noise term in the pre-averaged cross term vanishes
asymptotically) is CKP's own Theorem 5 mechanism, cited and re-derived by
hand in the note, not copied from any published code.
"""

from __future__ import annotations

import numpy as np
from scipy.signal import correlate as _fft_correlate
from scipy.signal import fftconvolve as _fftconvolve


# ---------------------------------------------------------------------------
# 1. Simulation: two correlated Brownian motions with a planted integer-tick
#    lead-lag delay k0 (on a grid of mesh dt = 1/n), plus additive iid noise.
# ---------------------------------------------------------------------------

def simulate_leadlag(n, k0, sigma1, sigma2, rho, m_search, rng):
    """
    Simulate raw (noiseless) increments dX[i], i=0..n-1, and dY[p],
    p=0..n-1+m_search, such that

        Cov(dX[i], dY[i+k0]) = rho*sigma1*sigma2/n   (the planted signal)
        Cov(dX[i], dY[i+m])  = 0  for all integer m != k0

    exactly reproducing HRY's own eq. (2) representation of the Bachelier
    lead-lag model: X_t = x0 + sigma1*B^1_t,  (tau_theta Y)_t = y0 +
    sigma2*rho*B^1_{t-theta} + sigma2*sqrt(1-rho^2)*W_{t-theta}, discretized
    on a regular grid of mesh dt=1/n with theta = k0/n.

    m_search: the estimator will later search shifts m in [-m_search,
    +m_search] (or [0, m_search] if only non-negative shifts are of
    interest) -- determines how far beyond k0 the dY array must extend.

    Returns dX (length n), dY (length n + m_search), aligned so that
    dY[i + m] is the correct "i-th X-window, shift-m Y" companion for
    m in [0, m_search].
    """
    dt = 1.0 / n
    sqdt = np.sqrt(dt)
    # underlying B^1 increments are indexed by j = -k0 .. (n - 1 + m_search - k0)
    # dX[i] uses j = i               (i = 0..n-1)
    # dY[p] uses j = p - k0          (p = 0..n-1+m_search)
    j_lo, j_hi = -k0, (n - 1 + m_search - k0)
    n_j = j_hi - j_lo + 1
    dB1 = rng.normal(0.0, sqdt, size=n_j)
    dW = rng.normal(0.0, sqdt, size=n_j)

    def j_idx(j):
        return j - j_lo

    dX = sigma1 * dB1[j_idx(0): j_idx(n - 1) + 1]
    p_j = np.arange(0, n + m_search) - k0
    dY = sigma2 * rho * dB1[j_idx(p_j[0]): j_idx(p_j[-1]) + 1] + \
        sigma2 * np.sqrt(max(0.0, 1.0 - rho ** 2)) * dW[j_idx(p_j[0]): j_idx(p_j[-1]) + 1]
    assert dX.shape[0] == n
    assert dY.shape[0] == n + m_search
    return dX, dY


def add_noise(dX, dY, omega_x, omega_y, rng):
    """
    Add additive iid microstructure noise to the LEVEL (not the increment)
    of each series, then return the resulting NOISY increments, exactly
    matching CKP's own noise model (their Section 2.1: observed log-price
    = efficient log-price + iid noise). Levels are reconstructed by
    cumulative-summing the raw increments; noise eps_i is then added at
    each level and the noisy increment recomputed as a first difference of
    the noisy level -- so noisy increments inherit the MA(1)-type structure
    d(eps)_i = eps_i - eps_{i-1} that both HRY's own toy analysis and CKP's
    Theorem 5 mechanism are built around.
    """
    levelX = np.concatenate([[0.0], np.cumsum(dX)])          # length n+1
    levelY = np.concatenate([[0.0], np.cumsum(dY)])          # length n+m_search+1
    epsX = rng.normal(0.0, omega_x, size=levelX.shape[0])
    epsY = rng.normal(0.0, omega_y, size=levelY.shape[0])
    noisyX = levelX + epsX
    noisyY = levelY + epsY
    dXt = np.diff(noisyX)   # length n
    dYt = np.diff(noisyY)   # length n+m_search
    return dXt, dYt


# ---------------------------------------------------------------------------
# 2. The naive (noise-blind) HRY contrast, and the pre-averaged robustified
#    contrast, both built as a single vectorized cross-correlation.
# ---------------------------------------------------------------------------

def hry_contrast_raw(dX, dY, m_max, m_min=0):
    """
    HRY's own contrast Un(m) = sum_i dX[i] * dY[i+m], for integer shifts m
    in [m_min, m_max], on the SYNCHRONOUS regular-grid special case (their
    Section 3.2 "Preliminaries", eq. just above (8)) -- i.e. the raw,
    noise-blind estimator, applied verbatim to whatever increments are
    passed in (raw or noisy). Computed as a single FFT cross-correlation
    (exactly equivalent to the explicit sum -- see p18_selftest.py -- just
    O(n log n) instead of O(n * (m_max-m_min)) so the large-n rate-matching
    sweep is tractable).
    """
    n = dX.shape[0]
    full = _fft_correlate(dY, dX, mode='valid', method='fft')  # length len(dY)-n+1, index m=0..
    return full[m_min:m_max + 1]


def tent_kernel(kn):
    """CKP's own g0(x) = min(x, 1-x) tent kernel, evaluated at x=r/kn for
    r=1..kn-1 (g0(0)=g0(1)=0 by construction, not included)."""
    r = np.arange(1, kn)
    x = r / kn
    return np.minimum(x, 1.0 - x)


def preaverage(d, kn, g):
    """
    Pre-averaged returns from raw increments d (length L), CKP's own eq.
    (6): dbar_i = sum_{r=1}^{kn-1} g(r/kn) * d[i+r-1], for i = 0..L-kn+1
    (each pre-averaged return is a g-weighted sum of kn-1 consecutive raw
    increments). Implemented as a single 1-D convolution (fast, vectorized).
    """
    # dbar[i] = sum_{r=1}^{kn-1} g[r-1] * d[i + r - 1]
    return _fftconvolve(d, g[::-1], mode='valid')  # length L - (kn-1) + 1 = L-kn+2


def preaveraged_contrast(dXt, dYt, kn, m_max, m_min=0):
    """
    The noise-robustified contrast: same overlap-sum structure as
    hry_contrast_raw, but built from pre-averaged (not raw) increments --
    CKP's own "pre-averaged Hayashi-Yoshida" construction (their eq. (27)),
    substituted into HRY's shift-search in place of the raw contrast.
    """
    g = tent_kernel(kn)
    xbar = preaverage(dXt, kn, g)     # length n - kn + 2
    ybar_full = preaverage(dYt, kn, g)  # length (n+m_range) - kn + 2
    full = _fft_correlate(ybar_full, xbar, mode='valid', method='fft')
    return full[m_min:m_max + 1]


# ---------------------------------------------------------------------------
# 3. End-to-end estimators
# ---------------------------------------------------------------------------

def estimate_delay_raw(dXt, dYt, n, m_max, m_min=0):
    c = hry_contrast_raw(dXt, dYt, m_max, m_min)
    m_hat = m_min + int(np.argmax(np.abs(c)))
    return m_hat, c


def estimate_delay_preaveraged(dXt, dYt, kn, m_max, m_min=0):
    c = preaveraged_contrast(dXt, dYt, kn, m_max, m_min)
    m_hat = m_min + int(np.argmax(np.abs(c)))
    return m_hat, c
