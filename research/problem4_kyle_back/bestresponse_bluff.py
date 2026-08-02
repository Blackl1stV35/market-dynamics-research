"""
Best-response insufficiency demo (attempt 3, Gap G2, Proposition 1).

Claim demonstrated: "no bluffing" is NOT a property of the insider's best response
against an arbitrary admissible-range price process -- only (possibly) of the
equilibrium fixed point. Take the high type's decoupled problem given a price
path functional P_t = v1 - q(B_t) with q: R -> [0, a] (so v1 - P = q >= 0 always,
the correct range for the high type: the market never OVERprices him). His value
solves the standalone HJB (tau = time-to-go)

    u_tau = 1/2 u_yy + H(q(y) + u_y),   u(0,.) = 0,

and his optimal rate is theta = dH(Zhat), Zhat = q(y) + u_y. No-bluffing for the
high type would be Zhat >= 0. We take a smoothed-step q (large mispricing/rents
for y < 0, none for y > 0) and show min over {q >= 0.05} of Zhat goes strictly
negative: the agent SELLS (theta < 0) at points of strictly positive mispricing
in order to steer the state into the high-rent region. Hence any proof of
no-bluffing propagation must use the filter-consistency fixed point (which is
exactly what makes rents respond to the agent's own trading), not just the range
and adaptedness of P.

H(z) = sqrt(1+z^2)-1 (QZ Example 4.6), a = 2, q(y) = a/(1+exp(y/w)), w = 0.1.
"""
import numpy as np

a, w = 2.0, 0.1
def dH(z):  return z / np.sqrt(1.0 + z * z)
def Hfun(z): return np.sqrt(1.0 + z * z) - 1.0

L = 4.0
hgrid = 0.005
y = np.arange(-L, L + hgrid / 2, hgrid)
q = a / (1.0 + np.exp(y / w))

dt = 1.0e-5
tau_max = 2.0
nsteps = int(round(tau_max / dt))
checks = {int(round(t / dt)): t for t in
          [0.1, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0]}

u = np.zeros_like(y)

def step(u):
    uy = np.empty_like(u)
    uy[1:-1] = (u[2:] - u[:-2]) / (2 * hgrid)
    uy[0] = (u[1] - u[0]) / hgrid
    uy[-1] = (u[-1] - u[-2]) / hgrid
    uyy = np.zeros_like(u)
    uyy[1:-1] = (u[2:] - 2 * u[1:-1] + u[:-2]) / hgrid**2
    return u + dt * (0.5 * uyy + Hfun(q + uy)), uy

print(f"{'tau':>5} {'min Zhat (q>=0.05)':>20} {'at y':>8} {'q there':>9} "
      f"{'min Zhat (q>=0.5)':>19}")
for n in range(1, nsteps + 1):
    u, uy = step(u)
    if n in checks:
        tau = checks[n]
        zhat = q + uy
        sel = q >= 0.05
        k = np.argmin(np.where(sel, zhat, np.inf))
        sel2 = q >= 0.5
        m2 = np.min(np.where(sel2, zhat, np.inf))
        print(f"{tau:5.2f} {zhat[k]:20.5f} {y[k]:8.3f} {q[k]:9.4f} {m2:19.5f}",
              flush=True)

print("\nInterpretation: negative entries = the best response 'bluffs' (sells at "
      "strictly positive mispricing) against this non-equilibrium price process.")
