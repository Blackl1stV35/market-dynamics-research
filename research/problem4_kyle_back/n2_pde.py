"""
N=2 Kyle-Back (Qiao-Zhang FBSDE, Markov case) backward PDE solve.

Model: Example 4.6 of arXiv:2506.12281.
  H(z) = sqrt(1+z^2) - 1   (cost f(theta) = 1 - sqrt(1-theta^2), A = [-1,1])
  dH(z) = z / sqrt(1+z^2)   (bounded by Theta = 1)
  d2H(z) = (1+z^2)^(-3/2)   (Lipschitz const of dH: L1 = 1)
Values v1 = +1, v2 = -1, priors (x, 1-x) with x = P(V = v1 | F_t).

State x in [0,1]. Under reference measure P:
  A1(x) = v1 - vbar(x) = 2(1-x),  A2(x) = -2x,   vbar = 2x - 1
  Fixed point:  sigma = psi(sigma) := x(1-x) [dH(A1 + w1*sigma) - dH(A2 + w2*sigma)]
     where w_i = u_i'(x).
  zhat_i = A_i + w_i*sigma
  Xbar = x*dH(zhat1) + (1-x)*dH(zhat2)
  PDE (backward, tau = T - t forward):
     du_i/dtau = 0.5*sigma^2*u_i'' - sigma*Xbar*u_i' + H(zhat_i),  u_i(0,.) = 0.

Diagnostics per time:
  gain(t)  = max_x |psi'(sigma*)| = max_x x(1-x)*[d2H(zhat1)*|w1| + d2H(zhat2)*|w2|]
             -> the "filter feedback gain"; contraction arguments need gain < 1.
  mono     = max(w1) and min(w2): belief-monotonicity u1' <= 0 <= u2'.
  symmetry error: u2(x) vs u1(1-x).
"""
import numpy as np

def dH(z):
    return z / np.sqrt(1.0 + z * z)

def d2H(z):
    return (1.0 + z * z) ** (-1.5)

def Hfun(z):
    return np.sqrt(1.0 + z * z) - 1.0

M = 201                      # grid points
x = np.linspace(0.0, 1.0, M)
dx = x[1] - x[0]
xf = x * (1.0 - x)           # x(1-x)
A1 = 2.0 * (1.0 - x)
A2 = -2.0 * x

T_out = [0.25, 0.5, 1.0, 2.0, 3.0, 5.0, 7.5, 10.0]
dtau = 4.0e-5
nsteps = int(round(T_out[-1] / dtau))
out_steps = {int(round(t / dtau)): t for t in T_out}

u1 = np.zeros(M)
u2 = np.zeros(M)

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

def solve_sigma(w1, w2, sig0):
    """Vectorized Newton for G(s) = s - xf*[dH(A1+w1 s) - dH(A2+w2 s)] = 0."""
    s = sig0.copy()
    for _ in range(60):
        z1 = A1 + w1 * s
        z2 = A2 + w2 * s
        G = s - xf * (dH(z1) - dH(z2))
        Gp = 1.0 - xf * (d2H(z1) * w1 - d2H(z2) * w2)
        # Gp >= 1 when w1<=0<=w2 (monotone case); guard anyway
        Gp = np.where(np.abs(Gp) < 1e-10, 1e-10, Gp)
        s_new = s - G / Gp
        if np.max(np.abs(s_new - s)) < 1e-13:
            s = s_new
            break
        s = s_new
    return s

sigma = np.zeros(M)
rows = []
print(f"{'tau':>6} {'gain':>8} {'max w1':>10} {'min w2':>10} {'max|u|':>8} "
      f"{'sym_err':>9} {'resid':>9} {'max|sig|':>9}")
for n in range(1, nsteps + 1):
    w1 = grad(u1)
    w2 = grad(u2)
    sigma = solve_sigma(w1, w2, sigma)
    z1 = A1 + w1 * sigma
    z2 = A2 + w2 * sigma
    Xbar = x * dH(z1) + (1.0 - x) * dH(z2)
    drift = -sigma * Xbar
    u1 = u1 + dtau * (0.5 * sigma**2 * lap(u1) + drift * w1 + Hfun(z1))
    u2 = u2 + dtau * (0.5 * sigma**2 * lap(u2) + drift * w2 + Hfun(z2))

    if n in out_steps:
        tau = out_steps[n]
        w1c = grad(u1); w2c = grad(u2)
        sg = solve_sigma(w1c, w2c, sigma)
        zz1 = A1 + w1c * sg; zz2 = A2 + w2c * sg
        gain = np.max(xf * (d2H(zz1) * np.abs(w1c) + d2H(zz2) * np.abs(w2c)))
        # true signed psi' at the root:
        psip = np.max(np.abs(xf * (d2H(zz1) * w1c - d2H(zz2) * w2c)))
        sym = np.max(np.abs(u2 - u1[::-1]))
        resid = np.max(np.abs(sg - xf * (dH(zz1) - dH(zz2))))
        rows.append((tau, gain, psip, np.max(w1c), np.min(w2c),
                     np.max(np.abs(u1)), sym))
        print(f"{tau:6.2f} {gain:8.4f} {np.max(w1c):10.4f} {np.min(w2c):10.4f} "
              f"{np.max(np.abs(u1)):8.4f} {sym:9.2e} {resid:9.2e} "
              f"{np.max(np.abs(sg)):9.4f}", flush=True)

# boundary check: u1(tau,0) should equal tau*H(2) = tau*(sqrt5-1)
tauT = T_out[-1]
print("\nu1(T,0) =", u1[0], " expected", tauT * (np.sqrt(5) - 1))
print("u1(T,1) =", u1[-1], " expected 0.0")
# interior profile snapshot
idx = [0, 20, 50, 100, 150, 180, 200]
print("\nprofile u1:", np.round(u1[idx], 4))
print("profile w1:", np.round(grad(u1)[idx], 4))
print("profile sigma:", np.round(sigma[idx], 4))
np.save(r"D:\Temp\claude\d--xauusd-system\9c564d34-654f-4a6b-bd23-31779955c95a\scratchpad\kyle\u1_final.npy", u1)
