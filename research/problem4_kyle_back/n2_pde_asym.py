"""
N=2 Kyle-Back Markov field, ASYMMETRIC values: exact no-bluffing check (attempt 3).

v1 = 2, v2 = -1 (a = 3), H(z) = sqrt(1+z^2)-1. Same solver as n2_pde.py.
P(x) = 2x - (1-x) = 3x - 1;  A1 = 3(1-x) >= 0 >= A2 = -3x.

Perturbative prediction (attempt 3 sec. 3): for N = 2 the indifference sets
{A_i = 0} are the simplex VERTICES, where every diffusion coefficient vanishes
linearly; Z^i carries a factor sigma ~ x(1-x), so Zhat1/(1-x) and -Zhat2/x stay
bounded away from 0 at small tau and -- if the sign structure propagates -- for
all tau. This run checks exact no-bluffing (min Zhat1 >= 0 >= max Zhat2) and the
scaled margins on an asymmetric model (round-1 checklist item: signs should
persist, tau* moves), out to tau = 8.

Also checks the attempt-3 boundary identities: w1(tau, x=1) = 0 (one-sided FD
value should be O(h)-small relative to interior scale), w2(tau, x=0) = 0, and
w1(tau,0) = (a/q0)(1 - exp(q0^2 tau)) with q0 = dH(a) (closed-form boundary ODE).
"""
import numpy as np

v1, v2 = 2.0, -1.0
a = v1 - v2

def dH(z):  return z / np.sqrt(1.0 + z * z)
def d2H(z): return (1.0 + z * z) ** (-1.5)
def Hfun(z): return np.sqrt(1.0 + z * z) - 1.0

M = 201
x = np.linspace(0.0, 1.0, M)
dx = x[1] - x[0]
xf = x * (1.0 - x)
A1 = v1 - (v1 * x + v2 * (1 - x))     # 3(1-x)
A2 = v2 - (v1 * x + v2 * (1 - x))     # -3x

T_out = [0.5, 1.0, 2.0, 3.0, 4.0, 6.0, 8.0]
dtau = 2.0e-5
nsteps = int(round(T_out[-1] / dtau))
out_steps = {int(round(t / dtau)): t for t in T_out}

u1 = np.zeros(M); u2 = np.zeros(M)

def grad(u):
    wv = np.empty_like(u)
    wv[1:-1] = (u[2:] - u[:-2]) / (2 * dx)
    wv[0] = (u[1] - u[0]) / dx
    wv[-1] = (u[-1] - u[-2]) / dx
    return wv

def lap(u):
    l = np.zeros_like(u)
    l[1:-1] = (u[2:] - 2 * u[1:-1] + u[:-2]) / dx**2
    return l

def solve_sigma(w1, w2, sig0):
    s = sig0.copy()
    for _ in range(80):
        z1 = A1 + w1 * s; z2 = A2 + w2 * s
        G = s - xf * (dH(z1) - dH(z2))
        Gp = 1.0 - xf * (d2H(z1) * w1 - d2H(z2) * w2)
        Gp = np.where(np.abs(Gp) < 1e-10, 1e-10, Gp)
        s_new = s - G / Gp
        if np.max(np.abs(s_new - s)) < 1e-13:
            return s_new
        s = s_new
    return s

sigma = np.zeros(M)
q0 = dH(a)
print(f"{'tau':>5} {'minZh1':>10} {'maxZh2':>10} {'minZh1/(1-x)':>13} "
      f"{'maxZh2/x':>10} {'maxw1':>9} {'minw2':>9} {'w1(1)FD':>9} "
      f"{'w1(0)':>9} {'w1(0)pred':>10}")
for n in range(1, nsteps + 1):
    w1 = grad(u1); w2 = grad(u2)
    sigma = solve_sigma(w1, w2, sigma)
    z1 = A1 + w1 * sigma; z2 = A2 + w2 * sigma
    Xbar = x * dH(z1) + (1 - x) * dH(z2)
    drift = -sigma * Xbar
    u1 = u1 + dtau * (0.5 * sigma**2 * lap(u1) + drift * w1 + Hfun(z1))
    u2 = u2 + dtau * (0.5 * sigma**2 * lap(u2) + drift * w2 + Hfun(z2))
    if n in out_steps:
        tau = out_steps[n]
        w1c = grad(u1); w2c = grad(u2)
        sg = solve_sigma(w1c, w2c, sigma)
        zz1 = A1 + w1c * sg; zz2 = A2 + w2c * sg
        m1 = np.min(zz1); m2 = np.max(zz2)
        r1 = np.min((zz1 / (1 - x + 1e-300))[:-1])
        r2 = np.max((zz2 / (x + 1e-300))[1:])
        pred = (a / q0) * (1 - np.exp(q0**2 * tau))
        print(f"{tau:5.2f} {m1:10.2e} {m2:10.2e} {r1:13.4f} {r2:10.4f} "
              f"{np.max(w1c):9.4f} {np.min(w2c):9.4f} {w1c[-1]:9.4f} "
              f"{w1c[0]:9.3f} {pred:10.3f}", flush=True)

print("\nu1(T,0) =", u1[0], " expected tau*H(a) =", T_out[-1] * Hfun(a))
print("u2(T,1) =", u2[-1], " expected tau*H(-a) =", T_out[-1] * Hfun(-a))
