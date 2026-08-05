"""
Fast, self-contained computation of the constant c0 of attempt 4, Proposition 5.2 /
Corollary 5.3, by two independent routes:

  Route A (quadrature):  G(rho) = E[(Z1^2 + rho Z1 Z2)^-]
                                = E_z[ rho|z| phi(|z|/rho) - z^2 Phi(-|z|/rho) ],
                         J(m)   = int_0^m G(sqrt(w)) dw = int_0^sqrt(m) 2 rho G(rho) drho,
                         c0     = max_{theta in (0,1)} theta^2 J((1-theta)/theta).

  Route B (Monte Carlo, no analytic conditioning at all):
                         c0 = max_theta (1/T) * int_{theta T}^{T} E[(B_{theta T} B_u)^-] du
                         evaluated at T = 1 by simulating Brownian paths directly.

The coercivity constant of the adapted family is then  1 - Theta*L1*T*c0, and the
resonance horizon is T_c = 1/(Theta L1 c0).
"""

import numpy as np
from scipy.stats import norm


_Z = np.linspace(0.0, 9.0, 3001)          # |z| grid (integrand is even in z)
_DENS = 2.0 * norm.pdf(_Z)                # density of |Z|


def G(rho):
    """E[(Z1^2 + rho Z1 Z2)^-], fully vectorised over rho."""
    rho = np.atleast_1d(np.asarray(rho, dtype=float))
    out = np.zeros_like(rho)
    pos = rho > 0
    if not np.any(pos):
        return out
    r = rho[pos][:, None]                 # (R,1)
    az = _Z[None, :]                      # (1,Z)
    g = r * az * norm.pdf(az / r) - az * az * norm.cdf(-az / r)
    out[pos] = np.trapz(g * _DENS[None, :], _Z, axis=1)
    return out


def J(m, ngrid=1500):
    """int_0^m G(sqrt(w)) dw = int_0^{sqrt m} 2 rho G(rho) drho."""
    if m <= 0:
        return 0.0
    r = np.linspace(0.0, np.sqrt(m), ngrid)
    return float(np.trapz(2.0 * r * G(r), r))


def route_A(R=13.0, nr=6000, nth=2000):
    """
    One fine rho-grid, cumulative trapezoid for F(r) = int_0^r 2 rho G(rho) drho,
    then J(m) = F(sqrt(m)) and c0 = max_theta theta^2 F(sqrt((1-theta)/theta)).
    """
    r = np.linspace(0.0, R, nr)
    integ = 2.0 * r * G(r)
    F = np.concatenate([[0.0], np.cumsum(0.5 * (integ[1:] + integ[:-1]) * np.diff(r))])
    th = np.linspace(1.0 / (1.0 + R ** 2), 0.999, nth)
    rr = np.sqrt((1 - th) / th)
    vals = th ** 2 * np.interp(rr, r, F)
    i = int(np.argmax(vals))
    return float(vals[i]), float(th[i]), th, vals


def route_B(nsim=600_000, nstep=200, astep=4, seed=3):
    """Direct MC of  max_theta int_{theta}^{1} E[(B_theta B_u)^-] du  on [0,1]."""
    rng = np.random.default_rng(seed)
    dt = 1.0 / nstep
    grid = np.arange(nstep + 1) * dt
    alist = list(range(astep, nstep, astep))
    acc = np.zeros((len(alist), nstep + 1))
    batch = 25_000
    done = 0
    while done < nsim:
        b = min(batch, nsim - done)
        incr = rng.normal(0.0, np.sqrt(dt), size=(b, nstep))
        B = np.concatenate([np.zeros((b, 1)), np.cumsum(incr, axis=1)], axis=1)
        for i, ai in enumerate(alist):
            acc[i] += np.maximum(0.0, -(B[:, ai][:, None] * B)).sum(axis=0)
        done += b
    acc /= nsim
    best, best_th = -1.0, None
    for i, ai in enumerate(alist):
        val = float(np.trapz(acc[i][ai:], grid[ai:]))
        if val > best:
            best, best_th = val, grid[ai]
    return best, best_th


if __name__ == "__main__":
    print("Route A (quadrature)")
    for r in [0.25, 0.5, 1.0, 2.0, 4.0, 8.0]:
        print(f"   G({r:5.2f}) = {G(r)[0]:.6f}   (large-rho asymptote rho/pi = {r/np.pi:.6f})")
    c0, th, _, _ = route_A()
    print(f"\n   c0 = {c0:.6f}   at theta* = {th:.4f}")
    print(f"   coercivity ratio = 1 - Theta*L1*T*c0")
    for (Th, L1) in [(1.0, 1.0), (1.0, 2.0), (2.0, 2.0), (1.0, 5.0)]:
        print(f"     Theta={Th}, L1={L1}:   T_c = 1/(Theta L1 c0) = {1.0/(Th*L1*c0):8.3f}"
              f"    ratio at T=3: {1-Th*L1*3*c0:.4f}")

    print("\nRoute B (direct Monte Carlo, independent of the conditioning algebra)")
    cB, thB = route_B()
    print(f"   c0 (MC) = {cB:.6f}   at theta* = {thB:.4f}")
    print(f"   relative difference vs Route A = {abs(cB-c0)/c0:.4%}")
