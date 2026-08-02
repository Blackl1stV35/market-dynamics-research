"""
N=2 Kyle-Back Markov field with an ASYMMETRIC Hamiltonian: exact no-bluffing check.

Rationale (attempt 3): with H even, the N=2 system has the mirror symmetry
u2(tau,x) = u1(tau,1-x) for ANY values v1 > v2 (only the spread a enters the
FBSDE), so all prior N=2 sign checks (symmetric v, v=(2,-1)) actually tested
mirror-symmetric models. The perturbative analysis says the N=2 exact-sign
protection is the VERTEX DEGENERACY (A_i and sigma vanish together at x in
{0,1}), not the mirror symmetry -- and the N>=3 violation coefficient c(x)
contains a -1/4 H'''(0) sigP^3 term, so an even H also hides that channel. This
run breaks evenness at the crucial order: dH_eps(z) := dH0(z)*(1 + eps*tanh(z)),
eps = 0.3 (checked convex: dH_eps nondecreasing), H'''(0) = 2*eps != 0.

Prediction: exact no-bluffing STILL holds at N=2 (min Zhat1 = 0 attained only at
the boundary; scaled margin min Zhat1/(1-x) > 0), because both interior
indifference sets are empty. Values v = +/-1 (a = 2).
"""
import numpy as np

eps = 0.3

def dH0(z):  return z / np.sqrt(1.0 + z * z)
def d2H0(z): return (1.0 + z * z) ** (-1.5)

def dH(z):   return dH0(z) * (1.0 + eps * np.tanh(z))
def d2H(z):  return d2H0(z) * (1.0 + eps * np.tanh(z)) + dH0(z) * eps / np.cosh(z) ** 2

# H(z) = int_0^z dH: build once on a fine grid, interpolate (H only enters the
# driver; accuracy 1e-8 with Simpson on dz=1e-3 over |z|<=60)
zg = np.linspace(-60, 60, 120001)
dHg = dH(zg)
Hg = np.concatenate([[0.0], np.cumsum((dHg[1:] + dHg[:-1]) / 2 * (zg[1] - zg[0]))])
Hg -= Hg[np.argmin(np.abs(zg))]
def Hfun(z): return np.interp(z, zg, Hg)

# convexity check
print("convexity check: min d2H over |z|<=60 =", d2H(zg).min(), "(want > 0)")

v1, v2 = 1.0, -1.0
a = v1 - v2
M = 201
x = np.linspace(0.0, 1.0, M)
dx = x[1] - x[0]
xf = x * (1 - x)
A1 = a * (1 - x); A2 = -a * x

T_out = [0.5, 1.0, 2.0, 3.0, 4.0, 6.0]
dtau = 2.0e-5
nsteps = int(round(T_out[-1] / dtau))
out_steps = {int(round(t / dtau)): t for t in T_out}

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
    for _ in range(80):
        z1 = A1 + w1 * s; z2 = A2 + w2 * s
        G = s - xf * (dH(z1) - dH(z2))
        Gp = 1 - xf * (d2H(z1) * w1 - d2H(z2) * w2)
        Gp = np.where(np.abs(Gp) < 1e-10, 1e-10, Gp)
        s_new = s - G / Gp
        if np.max(np.abs(s_new - s)) < 1e-13:
            return s_new
        s = s_new
    return s

print(f"{'tau':>5} {'minZh1':>10} {'maxZh2':>10} {'minZh1/(1-x)':>13} "
      f"{'maxZh2/x':>10} {'maxw1':>9} {'minw2':>9} {'sym_break':>10}")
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
        r1 = np.min((zz1 / (1 - x + 1e-300))[:-1])
        r2 = np.max((zz2 / (x + 1e-300))[1:])
        sym = np.max(np.abs(u2 - u1[::-1]))   # mirror symmetry should now FAIL
        print(f"{tau:5.2f} {np.min(zz1):10.2e} {np.max(zz2):10.2e} {r1:13.4f} "
              f"{r2:10.4f} {np.max(w1c):9.4f} {np.min(w2c):9.4f} {sym:10.3e}",
              flush=True)

print("\nu1(T,0) =", u1[0], " expected tau*H(a) =", T_out[-1] * Hfun(a))
print("u2(T,1) =", u2[-1], " expected tau*H(-a) =", T_out[-1] * Hfun(-a),
      "  [now != u1(T,0): evenness broken]")
