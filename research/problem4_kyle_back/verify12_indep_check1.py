"""
Independent verification #1 for attempt 12 (Problem 4 Kyle-Back thread).

Re-derives Proposition H.1 (exact Fourier expansion + pole location) via sympy,
completely independently of a12_hermite_decay.py, and cross-checks the closed
form geometric ratio r = e^{-k delta}.

Also independently computes U_F's Hermite coefficients using
numpy.polynomial.hermite_e Gauss-Hermite quadrature (a THIRD, genuinely
different numerical method from both the mode-sum and the trapezoid-quadrature
methods in a12_hermite_decay.py), and fits the root-exponential rate.
"""
import sympy as sp
import numpy as np
from numpy.polynomial import hermite_e as He
from math import lgamma, log, sqrt, exp, acosh, pi

print("="*78)
print("PART A: symbolic re-derivation of Proposition H.1 (sympy, from scratch)")
print("="*78)

eta, r, s, theta, m, k, x, z = sp.symbols('eta r s theta m k x z', positive=True)

# Step 1: verify 1/(1+eta*cos(theta)) = (1/s)[1 + 2 sum (-r)^m cos(m theta)]
# by verifying the geometric-series algebra directly (finite truncation + limit
# reasoning is what the note does; here we verify the KEY algebraic facts
# symbolically): eta = 2r/(1+r^2), s = sqrt(1-eta^2), and (1-r^2)/(1+r^2) = s.
r_s, eta_s = sp.symbols('r_s eta_s', positive=True)
eta_expr = 2*r_s/(1+r_s**2)
s_expr = sp.sqrt(1 - eta_expr**2)
lhs = sp.simplify((1 - r_s**2)/(1 + r_s**2))
rhs = sp.simplify(s_expr)
diff = sp.simplify(lhs - rhs)
print(f"Check (1-r^2)/(1+r^2) - s  (with eta=2r/(1+r^2)): simplifies to {diff}")
# sympy sqrt may not auto-simplify sign; check numerically for r in (0,1) instead
import random
worst = 0.0
for _ in range(2000):
    rv = random.uniform(1e-6, 1-1e-6)
    etav = 2*rv/(1+rv**2)
    sv = sqrt(1-etav**2)
    lhsv = (1-rv**2)/(1+rv**2)
    worst = max(worst, abs(lhsv - sv))
print(f"Numerical check (1-r^2)/(1+r^2) = s over 2000 random r in (0,1): max err {worst:.3e}")

# Step 2: verify r = (1-s)/eta is the correct root of eta = 2r/(1+r^2) in (0,1)
worst = 0.0
for _ in range(2000):
    etav = random.uniform(1e-6, 1-1e-6)
    sv = sqrt(1-etav**2)
    rv = (1-sv)/etav
    # check eta = 2r/(1+r^2)
    lhsv = 2*rv/(1+rv**2)
    worst = max(worst, abs(lhsv - etav))
    assert 0 < rv < 1
print(f"Numerical check eta = 2r/(1+r^2) with r=(1-s)/eta, s=sqrt(1-eta^2), over 2000 draws: max err {worst:.3e}")

# Step 3: verify the double geometric series identity
# 1/[(1+r e^{i theta})(1+r e^{-i theta})] = sum_{m in Z} (-r)^{|m|} e^{i m theta} / (1-r^2)
# by comparing 1+eta*cos(theta) = (1+r^2+2r cos theta)/(1+r^2) directly, then
# checking the Fourier series of 1/(1+eta cos theta) against numerical FFT with
# an INDEPENDENT eta,k,eval grid not shared with a12's code.
def fourier_closed_form(etav, mmax, thetas):
    sv = sqrt(1 - etav**2)
    rv = (1 - sv) / etav
    out = np.zeros_like(thetas)
    for mm in range(0, mmax+1):
        coef = (1.0/sv) * (1.0 if mm == 0 else 2.0*((-rv)**mm))
        out = out + coef*np.cos(mm*thetas)
    return out

eta_test = 0.37  # different from both F1 (0.3) and F2 (0.5)
th = np.linspace(0, 2*pi, 4001, endpoint=False)
direct = 1.0/(1.0 + eta_test*np.cos(th))
closed = fourier_closed_form(eta_test, 200, th)
print(f"eta={eta_test}: max|1/(1+eta cos th) - closed_form(200 terms)| = "
      f"{np.max(np.abs(direct-closed)):.3e}  (independent eta, independent grid)")

print()
print("Pole location check: cos(k z) = -1/eta at z = (2j+1)pi/k + i*delta, "
      "delta = arccosh(1/eta)/k")
for etav, kv in [(0.3, 1.4), (0.5, 1.0), (0.71, 2.3)]:
    deltav = acosh(1.0/etav)/kv
    zval = complex(pi/kv, deltav)  # j=0 branch
    val = np.cos(kv*zval)
    print(f"  eta={etav}, k={kv}: delta={deltav:.6f}, cos(k*z) = {val:.10f} "
          f"(should be -1/eta = {-1.0/etav:.10f})")
    rv = (1 - sqrt(1-etav**2))/etav
    print(f"    r = {rv:.8f}, e^(-k*delta) = {exp(-kv*deltav):.8f}, "
          f"match: {abs(rv - exp(-kv*deltav)) < 1e-12}")

print()
print("="*78)
print("PART B: independent Hermite-coefficient computation via Gauss-Hermite "
      "quadrature (numpy.polynomial.hermite_e) -- 3rd, different method")
print("="*78)

def UF(x, b, v0, eta, k):
    V0 = v0*(1 + eta*np.cos(k*x))
    return -(2.0/b)*(1.0/V0 - 1.0)

def hermite_coeffs_gh(F, nmax, t1, deg=400):
    """
    a_n = E[F(B_t1) He_n(B_t1/sqrt(t1))/sqrt(n!)], B_t1 ~ N(0,t1).
    Using probabilists' Gauss-Hermite quadrature nodes/weights for the
    STANDARD normal (numpy.polynomial.hermite_e.hermegauss gives nodes/weights
    for weight exp(-x^2/2) unnormalized -- need /sqrt(2 pi)).
    z = B_t1/sqrt(t1) ~ N(0,1). a_n = E[F(sqrt(t1) z) He_n(z)]/sqrt(n!)
    """
    nodes, weights = He.hermegauss(deg)  # weight function exp(-x^2/2)
    weights = weights / np.sqrt(2*np.pi)  # normalize to N(0,1) density
    Fvals = F(np.sqrt(t1)*nodes)
    out = np.zeros(nmax+1)
    for n in range(nmax+1):
        c = np.zeros(n+1); c[n] = 1.0
        Hen = He.hermeval(nodes, c)
        out[n] = np.sum(weights * Fvals * Hen) / sqrt(exp(lgamma(n+1)))
    return out

# reference family F1 from the note
b, v0, eta, k, t1 = 4.0, 1e-2, 0.3, 1.4, 1.7
gamma_theory = acosh(1.0/eta)/(k*sqrt(t1))
print(f"F1: gamma_theory = {gamma_theory:.6f}")

F = lambda x: UF(x, b, v0, eta, k)
# quadrature degree must be large enough; try a few degrees to check convergence
for deg in (200, 400, 800):
    a = hermite_coeffs_gh(F, 60, t1, deg=deg)
    print(f"  deg={deg}: a_0={a[0]:.6f}, a_20={a[20]:.6e}, a_40={a[40]:.6e}, a_60={a[60]:.6e}")

# Now do a proper rate fit over a wide n-range with high quadrature degree
deg = 1200
nmax = 260
a = hermite_coeffs_gh(F, nmax, t1, deg=deg)
ns = np.arange(40, nmax+1, 2)
av = a[ns]
ok = np.abs(av) > 1e-290
ns2, av2 = ns[ok], av[ok]
y = np.log(np.abs(av2)) + 0.25*np.log(ns2)
u = np.sqrt(ns2.astype(float))
A = np.vstack([u, np.ones_like(u)]).T
coef, res, rank, sv = np.linalg.lstsq(A, y, rcond=None)
print(f"Independent Gauss-Hermite fit (deg={deg}, n in [40,{nmax}]): "
      f"slope = {coef[0]:+.5f} vs -gamma = {-gamma_theory:+.5f}  "
      f"(dev {100*abs(coef[0]+gamma_theory)/gamma_theory:.2f}%)")

print()
print("Compare a_n values (n=20,40,60) vs closed-form mode-sum from the note's own formula")
def mode_sum(n, b, v0, eta, k, t1):
    s = sqrt(1-eta**2)
    r = (1-s)/eta
    xi1 = k*sqrt(t1)
    if n % 2 == 1:
        return 0.0
    mmax = int(3.0*sqrt(max(n,1))/xi1) + 80
    tot = 0.0
    for mm in range(1, mmax+1):
        xi = mm*xi1
        Am = -(4.0/(b*v0*s))*((-r)**mm)
        term = Am * exp(-0.5*xi*xi) * xi**n / sqrt(exp(lgamma(n+1)))
        tot += term
    return tot

for n in (20, 40, 60):
    ms = mode_sum(n, b, v0, eta, k, t1)
    gh = a[n]
    print(f"  n={n}: mode-sum={ms:.8e}, Gauss-Hermite(deg={deg})={gh:.8e}, "
          f"rel diff={abs(ms-gh)/max(abs(ms),1e-300):.3e}")
