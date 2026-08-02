"""
Grid-refinement check of the attempt-3 boundary identity w1(tau, x=1) = 0
(symmetric reference model, v = +/-1, H = sqrt(1+z^2)-1).

Claim (attempt 3, sec. 6): differentiating the u1-PDE and evaluating at the
degenerate boundary x = 1 gives d/dtau w1(tau,1) = 0 exactly (all terms carry a
factor sigma(tau,1) = 0, Xbar(tau,1) = dH(Zhat1(tau,1)) = dH(0) = 0), hence
w1(tau,1) = 0 for all tau, and u1 is QUADRATICALLY small in (1-x) at the
boundary. A one-sided finite difference then reads w1_FD(1) ~ -u1''(tau,1)*h/2,
i.e. it should HALVE when h halves. This script measures w1_FD(tau=1, x=1) at
M = 101, 201, 401 and reports the ratios (expect ~0.5 per refinement if the
identity holds; ~1.0 if w1(tau,1) != 0).
"""
import numpy as np

def dH(z):  return z / np.sqrt(1.0 + z * z)
def d2H(z): return (1.0 + z * z) ** (-1.5)
def Hfun(z): return np.sqrt(1.0 + z * z) - 1.0

def run(M, tau_end, dtau):
    x = np.linspace(0.0, 1.0, M)
    dx = x[1] - x[0]
    xf = x * (1 - x)
    A1 = 2 * (1 - x); A2 = -2 * x
    u1 = np.zeros(M); u2 = np.zeros(M); sigma = np.zeros(M)

    def grad(u):
        w = np.empty_like(u)
        w[1:-1] = (u[2:] - u[:-2]) / (2 * dx)
        w[0] = (u[1] - u[0]) / dx
        w[-1] = (u[-1] - u[-2]) / dx
        return w

    def lap(u):
        l = np.zeros_like(u)
        l[1:-1] = (u[2:] - 2 * u[1:-1] + u[:-2]) / dx**2
        return l

    def solve_sigma(w1, w2, s):
        for _ in range(60):
            z1 = A1 + w1 * s; z2 = A2 + w2 * s
            G = s - xf * (dH(z1) - dH(z2))
            Gp = 1 - xf * (d2H(z1) * w1 - d2H(z2) * w2)
            Gp = np.where(np.abs(Gp) < 1e-10, 1e-10, Gp)
            s2 = s - G / Gp
            if np.max(np.abs(s2 - s)) < 1e-13:
                return s2
            s = s2
        return s

    n = int(round(tau_end / dtau))
    for _ in range(n):
        w1 = grad(u1); w2 = grad(u2)
        sigma = solve_sigma(w1, w2, sigma)
        z1 = A1 + w1 * sigma; z2 = A2 + w2 * sigma
        Xbar = x * dH(z1) + (1 - x) * dH(z2)
        drift = -sigma * Xbar
        u1 = u1 + dtau * (0.5 * sigma**2 * lap(u1) + drift * w1 + Hfun(z1))
        u2 = u2 + dtau * (0.5 * sigma**2 * lap(u2) + drift * w2 + Hfun(z2))
    w1 = grad(u1)
    # last-cell one-sided derivative and second derivative at boundary
    upp = (u1[-1] - 2 * u1[-2] + u1[-3]) / dx**2
    return dx, w1[-1], upp

print(f"{'M':>5} {'h':>9} {'w1_FD(1)':>12} {'u1xx(1)':>10} {'-u1xx*h/2':>11}")
res = []
for M, dt in [(101, 4e-5), (201, 1e-5), (401, 2.5e-6)]:
    h, wb, upp = run(M, 1.0, dt)
    res.append(wb)
    print(f"{M:5d} {h:9.5f} {wb:12.6f} {upp:10.4f} {-upp * h / 2:11.6f}",
          flush=True)
print("\nratios w1_FD(2h)/w1_FD(h):", [f"{res[i] / res[i+1]:.3f}" for i in range(2)],
      " (expect ~2.0 if w1(tau,1)=0 identically)")
