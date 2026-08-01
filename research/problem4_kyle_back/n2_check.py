"""Robustness checks: (a) refined grid M=401 up to tau=4 -> gain-crossing time;
(b) long horizon M=201 to tau=20 -> growth law of gain; argmax location."""
import numpy as np

def dH(z):    return z / np.sqrt(1.0 + z * z)
def d2H(z):   return (1.0 + z * z) ** (-1.5)
def Hfun(z):  return np.sqrt(1.0 + z * z) - 1.0

def run(M, dtau, T_out, tag):
    x = np.linspace(0.0, 1.0, M); dx = x[1] - x[0]
    xf = x * (1 - x); A1 = 2 * (1 - x); A2 = -2 * x
    u1 = np.zeros(M); u2 = np.zeros(M); sigma = np.zeros(M)
    nsteps = int(round(T_out[-1] / dtau))
    out = {int(round(t / dtau)): t for t in T_out}
    crossing = None; prev = (0.0, 0.0)

    def grad(u):
        w = np.empty_like(u)
        w[1:-1] = (u[2:] - u[:-2]) / (2 * dx)
        w[0] = (u[1] - u[0]) / dx; w[-1] = (u[-1] - u[-2]) / dx
        return w

    def lap(u):
        l = np.zeros_like(u)
        l[1:-1] = (u[2:] - 2 * u[1:-1] + u[:-2]) / dx ** 2
        return l

    def fp(w1, w2, s):
        for _ in range(50):
            z1 = A1 + w1 * s; z2 = A2 + w2 * s
            G = s - xf * (dH(z1) - dH(z2))
            Gp = 1.0 - xf * (d2H(z1) * w1 - d2H(z2) * w2)
            s2 = s - G / Gp
            if np.max(np.abs(s2 - s)) < 1e-13: return s2
            s = s2
        return s

    print(f"--- {tag}: M={M} dtau={dtau} ---")
    print(f"{'tau':>6} {'gain':>8} {'x*':>6} {'maxw1':>9} {'minw2':>9}")
    for n in range(1, nsteps + 1):
        w1 = grad(u1); w2 = grad(u2)
        sigma = fp(w1, w2, sigma)
        z1 = A1 + w1 * sigma; z2 = A2 + w2 * sigma
        Xb = x * dH(z1) + (1 - x) * dH(z2)
        u1 = u1 + dtau * (0.5 * sigma**2 * lap(u1) - sigma * Xb * w1 + Hfun(z1))
        u2 = u2 + dtau * (0.5 * sigma**2 * lap(u2) - sigma * Xb * w2 + Hfun(z2))
        if n % int(round(0.05 / dtau)) == 0 or n in out:
            tau = n * dtau
            w1c = grad(u1); w2c = grad(u2)
            sg = fp(w1c, w2c, sigma)
            g = xf * (d2H(A1 + w1c * sg) * np.abs(w1c) + d2H(A2 + w2c * sg) * np.abs(w2c))
            gm = np.max(g)
            if crossing is None and gm >= 1.0:
                t0, g0 = prev
                crossing = t0 + (tau - t0) * (1 - g0) / (gm - g0)
                print(f"   >>> gain crosses 1 at tau* ~= {crossing:.4f}")
            prev = (tau, gm)
            if n in out:
                print(f"{tau:6.2f} {gm:8.4f} {x[np.argmax(g)]:6.3f} "
                      f"{np.max(w1c):9.4f} {np.min(w2c):9.4f}", flush=True)
    return crossing

c1 = run(401, 1.0e-5, [1.0, 2.0, 3.0, 3.5, 4.0], "refined")
c2 = run(201, 4.0e-5, [5.0, 10.0, 15.0, 20.0], "long-horizon")
print("\ncrossing refined:", c1, " coarse-long:", c2)
