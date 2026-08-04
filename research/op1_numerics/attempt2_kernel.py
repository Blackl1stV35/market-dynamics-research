# Shared machinery for notes/problem1_horizon_structure/attempt2_masking_lemma.md
#
# Central object: the POSITIVE log-frequency kernel N of the horizon-sign functional
#
#     A(l) = Cov(p_{t+l}-p_t, p_{t+2l}-p_{t+l})
#          = -l * int_0^inf S'(w) N(ln(w l)) dw                      (Theorem 1)
#          =  l * int_R  theta(m) sigma(m) N(m + ln l) dm,  m = ln w
#
# with sigma(m) = S(e^m), theta = -dlnS/dlnw, and
#
#     N(y) = (2/pi) * int_{X}^{2X} (1 - cos x)/x^2 dx,   X = e^y,
#          = (2/pi) [ (1-cos X)/X - (1-cos 2X)/(2X) + Si(2X) - Si(X) ]  > 0.
#
# N is a strictly positive, exponentially localized window in LOG frequency:
# pi*N(y)*exp(|y|) -> 1 as y -> +-inf, and int N = ln 2.
#
# Everything else in attempt2 is built on this file.

import numpy as np
from scipy.special import sici
from math import gamma as Gamma, cos, pi, log, exp


# ---------------------------------------------------------------- kernel N
def N_kernel(y):
    """N(y) = (2/pi) int_{e^y}^{2 e^y} (1-cos x) x^{-2} dx, exact closed form."""
    y = np.asarray(y, dtype=float)
    X = np.exp(y)
    out = np.empty_like(X)

    # small-X series (avoids catastrophic cancellation):
    # (1-cosX)/X - (1-cos2X)/(2X) + Si(2X)-Si(X)
    #   = X/2 - X^3*(1/24 - ... ) ... use series to O(X^7)
    small = X < 1e-3
    if np.any(small):
        Xs = X[small]
        # (1-cos X)/X = X/2 - X^3/24 + X^5/720
        # (1-cos2X)/(2X) = X - 2X^3/3 + 2X^5/15
        # Si(2X)-Si(X) = X - 7X^3/18*... -> use series Si(z)=z - z^3/18 + z^5/600
        f1 = Xs / 2 - Xs**3 / 24 + Xs**5 / 720
        f2 = Xs - 2 * Xs**3 / 3 + 2 * Xs**5 / 15
        f3 = (2 * Xs - (2 * Xs) ** 3 / 18 + (2 * Xs) ** 5 / 600) - (
            Xs - Xs**3 / 18 + Xs**5 / 600
        )
        out[small] = (2 / pi) * (f1 - f2 + f3)
    big = ~small
    if np.any(big):
        Xb = X[big]
        si2, _ = sici(2 * Xb)
        si1, _ = sici(Xb)
        out[big] = (2 / pi) * (
            (1 - np.cos(Xb)) / Xb - (1 - np.cos(2 * Xb)) / (2 * Xb) + si2 - si1
        )
    return out


def nu(y):
    """nu(y) = pi N(y) e^{|y|}  (-> 1 at both ends)."""
    y = np.asarray(y, dtype=float)
    return pi * N_kernel(y) * np.exp(np.abs(y))


# ------------------------------------------------- exact power-law constant
def C_s(s):
    if abs(s - 1.0) < 1e-12:
        return pi / 2.0
    return -Gamma(-s) * cos(pi * s / 2.0)


def A_powerlaw_closed(theta, ell=1.0, c=1.0):
    """Lemma 1 of attempt1: A(l) = (c/pi)(2^{1+th}-2) C_{1+th} l^{1+th}."""
    return (c / pi) * (2.0 ** (1.0 + theta) - 2.0) * C_s(1.0 + theta) * ell ** (
        1.0 + theta
    )


# --------------------------------------------- generic A(l) via Theorem 1
class LogGrid:
    """Uniform grid in m = ln(omega); Simpson weights."""

    def __init__(self, mlo=-46.0, mhi=46.0, n=2 ** 17 + 1):
        self.m = np.linspace(mlo, mhi, n)
        self.h = self.m[1] - self.m[0]
        w = np.ones(n)
        w[1:-1:2] = 4.0
        w[2:-1:2] = 2.0
        self.w = w * self.h / 3.0

    def integrate(self, f):
        return float(np.dot(self.w, f))


def A_via_kernel(S_of_w, ells, grid=None, return_parts=False):
    """A(l) for arbitrary S, via A(l) = l * int theta*sigma*N = -l * int sigma' N."""
    if grid is None:
        grid = LogGrid()
    m = grid.m
    sig = S_of_w(np.exp(m))
    # d sigma / dm by 4th-order central differences (grid is uniform & fine)
    dsig = np.empty_like(sig)
    h = grid.h
    dsig[2:-2] = (
        -sig[4:] + 8 * sig[3:-1] - 8 * sig[1:-3] + sig[:-4]
    ) / (12 * h)
    dsig[:2] = dsig[2]
    dsig[-2:] = dsig[-3]
    out = np.empty(len(ells))
    for i, l in enumerate(ells):
        out[i] = -l * grid.integrate(dsig * N_kernel(m + log(l)))
    if return_parts:
        return out, m, sig, dsig
    return out


def A_direct_quad(S_of_w, ells, S_far=0.0, xmax=4.0e4, npts=6_000_000):
    """Independent check: A(l) = (l/pi) int_0^inf [S(x/l)-S_far] B(x)/x^2 dx.

    Constant offsets contribute exactly 0 (property P1), so subtracting S_far
    only accelerates convergence.  Uses a dense uniform x-grid (kernel B is
    oscillatory) plus a log-refined grid on (0,1).
    """
    xs_lo = np.geomspace(1e-10, 1.0, 200000)
    xs_hi = np.linspace(1.0, xmax, npts)

    def B(x):
        return 2.0 * np.cos(x) * (1.0 - np.cos(x))

    out = np.empty(len(ells))
    for i, l in enumerate(ells):
        f_lo = (S_of_w(xs_lo / l) - S_far) * B(xs_lo) / xs_lo**2
        f_hi = (S_of_w(xs_hi / l) - S_far) * B(xs_hi) / xs_hi**2
        out[i] = (l / pi) * (np.trapz(f_lo, xs_lo) + np.trapz(f_hi, xs_hi))
    return out


# --------------------------------------------------- attempt-1 model class
def make_model(gamma_=0.5, G_inf=1.0, tau_G=50.0, tau_m=5.0,
               kf=0.5, tau_f=125.0, kv=1.0, tau_v=1250.0,
               S_xi=2.0, variant="A", tau_c=None):
    """Identical to research/op1_numerics/verify_attempt1_v2.py::make_model."""
    beta = (1.0 - gamma_) / 2.0
    gt = G_inf * tau_G ** beta

    def T(w):
        iw = 1j * w
        if variant == "A":
            return G_inf + gt * iw ** beta
        return G_inf + gt * ((1.0 / tau_c + iw) ** beta - tau_c ** (-beta))

    def S_u(w):
        return (tau_m ** (-2.0) + w ** 2.0) ** ((gamma_ - 1.0) / 2.0)

    def F(w):
        return (kf / G_inf) / (1.0 + 1j * w * tau_f) - (kv / G_inf) / (
            1.0 + 1j * w * tau_v
        )

    def S_r(w):
        Tw = T(w)
        D = 1.0 - Tw * F(w)
        return (np.abs(Tw) ** 2 * S_u(w) + S_xi) / np.abs(D) ** 2

    return dict(T=T, S_u=S_u, F=F, S_r=S_r, beta=beta, gt=gt)


def theta_of(S_of_w, m):
    """local log-log slope theta(m) = -dlnS/dlnw on a log grid m."""
    s = np.log(S_of_w(np.exp(m)))
    return -np.gradient(s, m)


def sign_changes(x, f, floor=0.0):
    """log-midpoints of sign changes of f(x)."""
    out = []
    fs = np.where(np.abs(f) <= floor, 0.0, np.sign(f))
    last = 0.0
    for i in range(len(fs)):
        if fs[i] == 0:
            continue
        if last != 0 and fs[i] != last:
            out.append(float(np.sqrt(x[i] * x[i - 1])))
        last = fs[i]
    return out
