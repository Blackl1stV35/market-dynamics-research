"""Float utilities: F_N(rho) by the closed form of claim C3 (validated against grid maxima in p29_02), rho_c(N) by first-crossing + bisection,
mean-field payoff arrays, Bernstein via scipy binomial pmf (stable for large N)."""
import numpy as np
from scipy.stats import binom


def bernv(pi, q):
    pi = np.asarray(pi, float)
    n = len(pi) - 1
    m = np.arange(n + 1)
    return np.array([float(np.dot(pi, binom.pmf(m, n, qq))) for qq in np.atleast_1d(q)])


def abD(piH, piL, rho):
    BH1, BH0 = bernv(piH, [rho, 1 - rho])
    BL1, BL0 = bernv(piL, [rho, 1 - rho])
    return BH0 - BL0, BH1 - BH0, BL1 - BL0   # D0, a, b


def F_of(piH, piL, rho, return_parts=False):
    D0, a, b = abD(piH, piL, rho)
    t = 2 * rho - 1
    end = max(D0, D0 + rho * a - (1 - rho) * b)
    F = end
    zstar = None
    if a > 0 and b > 0:
        sa, sb = np.sqrt(a), np.sqrt(b)
        if rho * sa >= (1 - rho) * sb and rho * sb >= (1 - rho) * sa:
            F = max(end, D0 + (rho * sa - (1 - rho) * sb)**2 / t)
            zstar = sa / (sa + sb)
    if return_parts:
        return F, D0, a, b, zstar
    return F


def rho_c_first(piH, piL, lo=0.5 + 1e-4, hi=1 - 1e-7, ngrid=600):
    """inf{rho : F(rho) > 0} (first crossing found on a grid, then bisection). Returns nan if none."""
    grid = np.linspace(lo, hi, ngrid)
    prev = None
    for g in grid:
        if F_of(piH, piL, g) > 0:
            if prev is None:
                return float("nan")
            l, h = prev, g
            for _ in range(80):
                mid = 0.5 * (l + h)
                if F_of(piH, piL, mid) > 0:
                    h = mid
                else:
                    l = mid
            return 0.5 * (l + h)
        prev = g
    return float("nan")


def mf_array(phi, N):
    n = N - 1
    return np.array([phi(m / n) for m in range(n + 1)], float)


def mf_pair(phiH, phiL, N):
    return mf_array(phiH, N), mf_array(phiL, N)
