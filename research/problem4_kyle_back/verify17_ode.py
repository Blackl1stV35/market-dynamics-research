"""Independent re-implementation of attempt17's Theorem S.3 lambda*(t1) ODE,
using scipy.integrate.solve_ivp (different integrator/backend than the
committed hand-rolled RK4), and a from-scratch re-derivation of the mode
system and Fourier coefficients, written without looking at a17_spectral.py's
code line-by-line (re-derived from the note's own displayed equations).

Reference family: a=2, b=4, theta=1, v0=1e-2, eta=0.3, kw=1.4.
"""
import numpy as np
from scipy.integrate import solve_ivp

a, b, th = 2.0, 4.0, 1.0
kap = th * (th - b)          # -3
ak = abs(kap)
v0, eta, kw = 1e-2, 0.3, 1.4
cbar = -(2.0 / b) * (1.0 / (v0 * (1 - eta**2)) - 1.0)
Rinf = 0.5 * b * (abs(cbar) + 2 * a / ak)
r0 = a * b / ak - 1.0

# Fourier coefficients of U_F (Prop H.1): A_m = -(4/(b v0 s)) (-r)^m
s = np.sqrt(1 - eta**2)
r = (1 - s) / eta


def Am_coeff(m):
    return -(4.0 / (b * v0 * s)) * (-r) ** m


def mode_rhs_unhatted(tau, y, m):
    """Direct (unhatted) ODE, re-derived independently from the note's
    Step 4 separation: A' = -1/2 m^2 kw^2 A + m kw phi(tau) B  (in tau,
    backward time from t1), B' = -1/2 m^2 kw^2 B - m kw a V(tau) A,
    C' = -1/2 m^2 kw^2 C + m kw K(tau) B, with phi, V, K the exact frozen
    flow evaluated at elapsed time tau (tau=0 is t1 itself)."""
    A_, B_, C_ = y
    x = np.exp(ak * tau)
    rho = Rinf * x - r0
    V = 1.0 / rho
    phi = a + th * (rho - 1.0)
    K = x
    mk = m * kw
    hk2 = 0.5 * mk ** 2
    dA = -hk2 * A_ + mk * phi * B_
    dB = -hk2 * B_ - mk * a * V * A_
    dC = -hk2 * C_ + mk * K * B_
    return [dA, dB, dC]


def lambda_star_scipy(t1, Mmax=8, rtol=1e-11, atol=1e-13):
    total = 0.0
    for m in range(1, Mmax + 1):
        sol = solve_ivp(mode_rhs_unhatted, (0.0, t1), [1.0, 0.0, 0.0],
                         args=(m,), method='Radau', rtol=rtol, atol=atol,
                         dense_output=False)
        if not sol.success:
            raise RuntimeError(f"integration failed m={m} t1={t1}: {sol.message}")
        C_m = sol.y[2, -1]
        total += Am_coeff(m) * C_m
    return -(th * b / 2.0) * total


if __name__ == "__main__":
    print("Independent scipy(Radau) re-solve of lambda*(t1), reference family")
    print("=" * 78)
    for t1 in (0.5, 1.0, 1.5, 1.5229, 1.57, 2.0, 2.5, 3.0):
        val = lambda_star_scipy(t1)
        print(f"  t1={t1:6.4f}   lambda* = {val: .8f}")

    print()
    print("bisection for first lambda*=1 crossing (independent solve):")
    lo, hi = 1.0, 1.6
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if lambda_star_scipy(mid) < 1.0:
            lo = mid
        else:
            hi = mid
    t1c = 0.5 * (lo + hi)
    print(f"  t1c = {t1c:.6f}  (a17 claims 1.52290)")

    eps = 0.005
    slope = (lambda_star_scipy(t1c + eps) - lambda_star_scipy(t1c - eps)) / (2 * eps)
    print(f"  slope at crossing = {slope:.4f}  (a17 claims 0.8099)")

    print()
    print("envelope-rate check (peaks over t1 in [4,12], independent solve):")
    t1s = np.arange(4.0, 12.01, 0.25)
    vals = np.array([lambda_star_scipy(t1, Mmax=6, rtol=1e-9, atol=1e-11)
                      for t1 in t1s])
    absvals = np.abs(vals)
    ext = [i for i in range(1, len(t1s) - 1)
           if absvals[i] >= absvals[i - 1] and absvals[i] >= absvals[i + 1]]
    if len(ext) >= 2:
        sl = np.polyfit(t1s[ext], np.log(absvals[ext]), 1)[0]
        print(f"  fitted envelope rate = {sl:.4f}   predicted (|kap|-kw^2)/2 = "
              f"{(ak - kw**2)/2:.4f}")

    print()
    print("out-of-window control (kw=2.0, kw^2=4 > 3=|kap|): should decay")
    kw_save = kw
    globals()['kw'] = 2.0
    for t1 in (2.0, 6.0, 12.0):
        val = lambda_star_scipy(t1)
        print(f"  t1={t1:5.2f}  lambda* = {val: .6e}")
    globals()['kw'] = kw_save
