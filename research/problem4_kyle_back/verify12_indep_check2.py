"""
Independent verification #2: arbitrary-precision (mpmath) computation of
U_F's Hermite coefficients, via direct numerical integration of
    a_n = E[F(B_t1) He_n(B_t1/sqrt(t1))] / sqrt(n!)
using mpmath.quad at high precision (dps=50), with He_n computed via mpmath's
own stable three-term recursion (no overflow since mpmath is arbitrary
precision). This is a THIRD independent method (mode-sum: closed-form
Fourier + generating function; trapezoid: bounded phi_n recursion + uniform
grid; this: adaptive quadrature + arbitrary precision, no shared code with
either).
"""
import mpmath as mp
mp.mp.dps = 50

def make_UF(b, v0, eta, k):
    def UF(x):
        V0 = v0*(1 + eta*mp.cos(k*x))
        return -(mp.mpf(2)/b)*(1/V0 - 1)
    return UF

def hermite_e_probabilists(n, x):
    # stable recursion He_{n+1} = x He_n - n He_{n-1}, He_0=1, He_1=x
    if n == 0:
        return mp.mpf(1)
    Hm1, H0 = mp.mpf(1), x
    if n == 1:
        return H0
    for j in range(1, n):
        Hm1, H0 = H0, x*H0 - j*Hm1
    return H0

def a_n_mpmath(F, n, t1):
    def integrand(x):
        return F(mp.sqrt(t1)*x) * hermite_e_probabilists(n, x) * mp.e**(-x*x/2)
    # gaussian density normalization 1/sqrt(2 pi); integrate over ample range
    val = mp.quad(integrand, [-12, 0, 12])
    val = val / mp.sqrt(2*mp.pi)
    val = val / mp.sqrt(mp.factorial(n))
    return val

b, v0, eta, k, t1 = mp.mpf(4), mp.mpf('0.01'), mp.mpf('0.3'), mp.mpf('1.4'), mp.mpf('1.7')
UF = make_UF(b, v0, eta, k)

gamma_theory = float(mp.acosh(1/eta)/(k*mp.sqrt(t1)))
print(f"gamma_theory = {gamma_theory:.6f}")

import math
print("\nn : a_n (mpmath, dps=50) : log|a_n|+0.25log(n) : compare to note's mode-sum")

# note's own closed-form mode-sum (reproduced independently here, but this
# is the SAME formula as in the note -- included only as a labeled cross-
# reference, not as the independent check itself)
def mode_sum(n, b_, v0_, eta_, k_, t1_):
    b_,v0_,eta_,k_,t1_ = float(b_),float(v0_),float(eta_),float(k_),float(t1_)
    s = math.sqrt(1-eta_**2)
    r = (1-s)/eta_
    xi1 = k_*math.sqrt(t1_)
    if n % 2 == 1:
        return 0.0
    mmax = int(3.0*math.sqrt(max(n,1))/xi1) + 80
    tot = 0.0
    for mm in range(1, mmax+1):
        xi = mm*xi1
        Am = -(4.0/(b_*v0_*s))*((-r)**mm)
        term = Am * math.exp(-0.5*xi*xi) * xi**n / math.sqrt(math.exp(math.lgamma(n+1)))
        tot += term
    return tot

ns = [0, 2, 8, 20, 40, 60, 80]
results = []
for n in ns:
    v = a_n_mpmath(UF, n, t1)
    ms = mode_sum(n, b, v0, eta, k, t1)
    vf = float(v)
    reldiff = abs(vf-ms)/max(abs(ms),1e-300) if n>0 else abs(vf-ms)/abs(ms)
    results.append((n, vf))
    print(f"{n:3d} : {vf: .10e}   mode-sum: {ms: .10e}   reldiff: {reldiff:.2e}")

# Now fit the rate over a moderate range using mpmath (slower but let's get
# enough points for a fit, n=20..140 even, step 10 to keep runtime reasonable)
print("\nFitting root-exponential rate from mpmath-computed coefficients (independent quadrature):")
ns_fit = list(range(20, 141, 10))
vals = []
for n in ns_fit:
    v = a_n_mpmath(UF, n, t1)
    vals.append(float(mp.log(abs(v))))
    print(f"  n={n}: log|a_n| = {vals[-1]:.6f}")

import numpy as np
ns_arr = np.array(ns_fit, dtype=float)
y = np.array(vals) + 0.25*np.log(ns_arr)
u = np.sqrt(ns_arr)
A = np.vstack([u, np.ones_like(u)]).T
coef, *_ = np.linalg.lstsq(A, y, rcond=None)
print(f"\nIndependent (mpmath, dps=50, adaptive quad) fit: slope = {coef[0]:+.5f} "
      f"vs -gamma = {-gamma_theory:+.5f} (dev {100*abs(coef[0]+gamma_theory)/gamma_theory:.2f}%)")
