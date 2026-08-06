"""
OP1 core library: exact closed forms for the *asymmetric* Bertram double-threshold problem
on a standardised OU spread, plus the plug-in map.

Standardisation (Holy-Cerny 2022 eqs (8)-(9)):
    dX_s = kappa (mu - X_s) ds + sigma dW_s
    Y_t  = (X_s - mu)/s,  s := sigma/sqrt(2 kappa)  (stationary sd),  t = kappa s
    =>   dY = -Y dt + sqrt(2) dB,   stationary N(0,1)
    standardised round-trip cost  c = c_tilde / s.

Policy: enter short at level alpha, cover-and-reverse at beta < alpha, mirror.
Deterministic profit per FULL cycle (alpha -> beta -> alpha):  pi = 2[(alpha-beta) - c].

KEY IDENTITY (Lemma 1 of notes/problem7_statistical_arbitrage/attempt1.md):

    E[T](alpha,beta) = sqrt(2 pi) * ( G(alpha) - G(beta) ),   G(a) := Int_0^a exp(u^2/2) du

for EVERY alpha > beta (not just beta = -alpha).  Hence the long-run rate is

    Phi(alpha,beta;c) = 2[(alpha-beta) - c] / ( sqrt(2 pi) [G(alpha) - G(beta)] ).

In half-width / centre coordinates A = (alpha-beta)/2, m = (alpha+beta)/2:

    Phi(A,m;c) = 2(2A - c) / ( sqrt(2 pi) [G(m+A) - G(m-A)] ).

Oracle: m=0, A = a*(c) = unique root of  c = 2a - 2 D(a),  D(a) := G(a) exp(-a^2/2)
        Pi*(c) = sqrt(2/pi) exp(-a*(c)^2/2),   D* = a* - c/2.

Original units:  Pi_tilde = kappa * s * Phi   (profit per unit calendar time, price units).
"""
import numpy as np
from scipy.optimize import brentq
from scipy.special import dawsn
from scipy.integrate import quad

SQRT2 = np.sqrt(2.0)
SQRT2PI = np.sqrt(2.0 * np.pi)


# --------------------------------------------------------------------------------------
# G, D and the oracle
# --------------------------------------------------------------------------------------

def G(a):
    """G(a) = Int_0^a exp(u^2/2) du = sqrt(2) exp(a^2/2) F(a/sqrt2),  F = Dawson."""
    a = np.asarray(a, dtype=float)
    return SQRT2 * np.exp(a * a / 2.0) * dawsn(a / SQRT2)


def D(a):
    """D(a) = G(a) exp(-a^2/2) = sqrt(2) F(a/sqrt2).   (D(a) -> 1/a as a -> inf.)"""
    a = np.asarray(a, dtype=float)
    return SQRT2 * dawsn(a / SQRT2)


def cost_of_threshold(a):
    """Inverse optimal-threshold map: c = 2a - 2 D(a).  Strictly increasing, c(0)=0."""
    return 2.0 * a - 2.0 * D(a)


def margin_star(c, tol=1e-15, itmax=200):
    """d*(c) := a*(c) - c/2 = D(a*(c)) > 0, the MARGIN of the optimal half-width over half
    the round-trip cost.  Computed by the fixed point d = D(c/2 + d), which is stable for
    every c (no catastrophic cancellation, unlike a* - c/2)."""
    c = float(c)
    if c <= 0.0:
        return 0.0
    d = float(D(c / 2.0)) if c > 0 else 0.0
    if d == 0.0:
        d = 2.0 / c
    for _ in range(itmax):
        dn = float(D(c / 2.0 + d))
        if abs(dn - d) <= tol * max(dn, 1e-300):
            return dn
        d = dn
    return d


def a_star(c, hi=None):
    """a*(c): unique root of c = 2a - 2D(a).  (c/2 < a*(c) < c/2 + 2/c for c >= 2.)"""
    c = float(c)
    if c <= 0.0:
        return 0.0
    if c >= 2.0:                                # margin fixed point: stable at any size
        return c / 2.0 + margin_star(c)
    if hi is None:
        hi = 3.0                                # a*(2) = 1.714 < 3, and a* is increasing
    return brentq(lambda a: cost_of_threshold(a) - c, 1e-300, hi, xtol=1e-300,
                  rtol=8.9e-16, maxiter=300)


_GRID_LOGC = None
_GRID_LOGA = None
_GRID_LOGD = None


def _build_grid(n=4001, lo=-20.0, hi=25.0):
    """Tabulate log a*(c) and log d*(c) on a log-c grid, for fast vectorised evaluation."""
    global _GRID_LOGC, _GRID_LOGA, _GRID_LOGD
    lc = np.linspace(lo, hi, n)
    cs = np.exp(lc)
    a = np.array([a_star(c) for c in cs])
    d = np.array([margin_star(c) for c in cs])
    _GRID_LOGC, _GRID_LOGA, _GRID_LOGD = lc, np.log(a), np.log(np.maximum(d, 1e-300))


def a_star_vec(c):
    """Fast vectorised a*(c) by log-log interpolation (accuracy ~1e-9 relative; use a_star
    for anything load-bearing).  Returns (a_star, margin d = a_star - c/2)."""
    if _GRID_LOGC is None:
        _build_grid()
    c = np.asarray(c, dtype=float)
    lc = np.log(np.clip(c, np.exp(_GRID_LOGC[0]), np.exp(_GRID_LOGC[-1])))
    a = np.exp(np.interp(lc, _GRID_LOGC, _GRID_LOGA))
    d = np.exp(np.interp(lc, _GRID_LOGC, _GRID_LOGD))
    return np.maximum(a, c / 2.0 + d), d


def Pi_star(c):
    """Oracle standardised rate Pi*(c) = sqrt(2/pi) exp(-a*(c)^2/2)."""
    a = a_star(c)
    return np.sqrt(2.0 / np.pi) * np.exp(-a * a / 2.0)


# --------------------------------------------------------------------------------------
# Realised rate for an arbitrary (alpha, beta) policy under the TRUE dynamics
# --------------------------------------------------------------------------------------

def expected_cycle_time(alpha, beta):
    """Lemma 1 closed form: E[T] = sqrt(2 pi) (G(alpha) - G(beta))."""
    return SQRT2PI * (G(alpha) - G(beta))


def Phi_ab(alpha, beta, c):
    """Long-run standardised profit rate of the (alpha,beta) policy under the true OU."""
    return 2.0 * ((alpha - beta) - c) / expected_cycle_time(alpha, beta)


def Phi(A, m, c):
    """Same, in half-width/centre coordinates.  Returns 0.0 where float64 underflows
    (the true value is then strictly positive but astronomically small -- see log_Phi_mp)."""
    with np.errstate(over="ignore", invalid="ignore"):
        v = Phi_ab(m + A, m - A, c)
    return 0.0 if not np.isfinite(v) else float(v)


# --------------------------------------------------------------------------------------
# The plug-in map
# --------------------------------------------------------------------------------------

def plugin_A_m(s_hat, mu_hat, s_true, mu_true, c_tilde):
    """Half-width A and centre m of the plug-in Bertram policy, expressed in TRUE
    standardised units.

    rho := s_hat / s_true          (only functional of (kappa_hat, sigma_hat) that matters)
    c_hat = c_tilde / s_hat = c / rho
    A = rho * a*(c/rho) =: Psi(rho),   m = (mu_hat - mu_true)/s_true
    """
    c = c_tilde / s_true
    rho = s_hat / s_true
    A = rho * a_star(c / rho)
    m = (mu_hat - mu_true) / s_true
    return A, m, c, rho


def Psi(rho, c):
    """Psi(rho) = rho a*(c/rho): realised half-width in true units. Psi(1)=a*(c)."""
    return rho * a_star(c / rho)


# --------------------------------------------------------------------------------------
# Second-order coefficients (Theorem 2)
# --------------------------------------------------------------------------------------

def Qcurv(c):
    """Q(c) = a*/D* = 2a*/(2a*-c).  Hessian of Phi in (A,m) at the optimum = -Q Pi* I_2."""
    a = a_star(c)
    if c == 0.0:
        return 1.0
    return 2.0 * a / (2.0 * a - c)


def Psi_prime(c):
    """Psi'(1) = a* - c a*'(c) = a* - c/(a*(2a*-c)).  (= d/ds [s a*(c_tilde/s)] at s=1.)"""
    a = a_star(c)
    if c == 0.0:
        return 0.0
    return a - c / (a * (2.0 * a - c))


def phi_s(x):
    """Sampling-frequency factor for Var(log s_hat):  x coth x, x = kappa*Delta.  phi_s(0)=1."""
    x = np.asarray(x, dtype=float)
    return np.where(x < 1e-8, 1.0 + x * x / 3.0, x / np.tanh(np.where(x < 1e-8, 1.0, x)))


def phi_mu(x):
    """Sampling-frequency factor for Var(mu_hat): (x/2) coth(x/2).  phi_mu(0)=1."""
    return phi_s(np.asarray(x, dtype=float) / 2.0)


def A_rel(c, kappa_Delta=0.0):
    """Relative first-order shortfall constant:  R = Pi*(1 - A_rel/(kappa T) + o(1/T))."""
    return Qcurv(c) * (0.25 * Psi_prime(c) ** 2 * phi_s(kappa_Delta) + phi_mu(kappa_Delta))


# --------------------------------------------------------------------------------------
# Log-domain evaluation (needed only for absurdly bad estimates, where Phi underflows
# float64 but is still strictly positive -- Theorem 4).
# --------------------------------------------------------------------------------------

def log_Phi_mp(A, m, c, dps=60):
    """log Phi(A,m;c) in arbitrary precision (mpmath).  Strictly finite whenever 2A > c."""
    import mpmath as mp
    with mp.workdps(dps):
        A, m, c = mp.mpf(float(A)), mp.mpf(float(m)), mp.mpf(float(c))
        num = 2 * (2 * A - c)
        if num <= 0:
            return None
        Gp = mp.sqrt(mp.pi / 2) * mp.erfi((m + A) / mp.sqrt(2))
        Gm = mp.sqrt(mp.pi / 2) * mp.erfi((m - A) / mp.sqrt(2))
        return float(mp.log(num) - mp.log(mp.sqrt(2 * mp.pi)) - mp.log(Gp - Gm))


# --------------------------------------------------------------------------------------
# Semi-analytic R:  Gauss-Hermite quadrature over the asymptotic law of (log rho, m)
#   log rho ~ N(b_logs/(kappa T), phi_s(kD)/(2 kappa T)),  m ~ N(0, 2 phi_mu(kD)/(kappa T)),
#   independent.  This is NOT the 1/T expansion -- it is exact in the estimator's Gaussian
#   limit and therefore usable at any kappa*T.
# --------------------------------------------------------------------------------------

def R_over_oracle_gauss(c, kappaT, kappa_Delta=0.0, b_logs=0.0, nodes=64):
    """E[Phi(Psi(rho),m;c)] / Pi*(c) under the Gaussian limit law of the estimates."""
    xh, wh = np.polynomial.hermite_e.hermegauss(nodes)      # weight exp(-x^2/2), sum w = sqrt(2pi)
    wh = wh / np.sqrt(2.0 * np.pi)
    v = phi_s(kappa_Delta) / (2.0 * kappaT)
    w = 2.0 * phi_mu(kappa_Delta) / kappaT
    lr = b_logs / kappaT + np.sqrt(v) * xh
    ms = np.sqrt(w) * xh
    tot = 0.0
    for i, l in enumerate(lr):
        rho = np.exp(l)
        A = rho * a_star(c / rho)
        for j, m in enumerate(ms):
            tot += wh[i] * wh[j] * Phi(A, m, c)
    return tot / Pi_star(c)


def break_even_kappaT(c, delta, kappa_Delta=0.0, b_logs=0.0, lo=1.0, hi=1e7):
    """Smallest kappa*T with R >= (1-delta) Pi*, using the Gaussian-limit R (exact-in-limit)."""
    f = lambda kT: R_over_oracle_gauss(c, kT, kappa_Delta, b_logs) - (1.0 - delta)
    if f(hi) < 0:
        return np.inf
    if f(lo) > 0:
        return lo
    return brentq(f, lo, hi, xtol=1e-8, rtol=1e-10)


# --------------------------------------------------------------------------------------
# Brute-force references (for verification only)
# --------------------------------------------------------------------------------------

def expected_cycle_time_quad(alpha, beta):
    """E[T] by explicit two-sided first-passage quadrature, WITHOUT using Lemma 1.

    For dY = -Y dt + sqrt2 dB, scale density s'(y)=exp(y^2/2), speed density exp(-y^2/2).
      E_alpha[T_beta] = Int_beta^alpha e^{u^2/2} Int_u^inf e^{-v^2/2} dv du
      E_beta[T_alpha] = Int_beta^alpha e^{u^2/2} Int_{-inf}^{u} e^{-v^2/2} dv du
    """
    up = quad(lambda u: np.exp(u * u / 2.0) * quad(lambda v: np.exp(-v * v / 2.0), u, np.inf)[0],
              beta, alpha, limit=200)[0]
    dn = quad(lambda u: np.exp(u * u / 2.0) * quad(lambda v: np.exp(-v * v / 2.0), -np.inf, u)[0],
              beta, alpha, limit=200)[0]
    return up + dn


def bertram_series(alpha, beta, kmax=800, rtol=1e-15):
    """Bertram (2010) Thm 1 series for the expected cycle time (log-space summation)."""
    from scipy.special import gammaln
    total = 0.0
    for k in range(1, kmax + 1):
        p = 2 * k - 1
        term = np.exp(gammaln(k - 0.5) - gammaln(p + 1)) * ((SQRT2 * alpha) ** p - (SQRT2 * beta) ** p)
        total += term
        if k > 20 and abs(term) < rtol * abs(total):
            break
    return total
