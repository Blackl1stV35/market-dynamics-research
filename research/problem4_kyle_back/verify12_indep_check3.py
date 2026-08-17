"""
Independent verification #3: check the actual INEQUALITY of Proposition H.2(ii)
(not just the rate) holds numerically -- i.e. that the claimed explicit upper
bound is really an upper bound, for many (n, family) combinations, using
exact high-precision arithmetic (mpmath) for the coefficient itself and
plain float for the claimed bound.

Also independently verify the lattice-sum inequality
    sum_{m>=1} exp(-(m*xi1 - xi_star)^2/2) <= 1 + sqrt(2 pi)/xi1
used in the note's proof of H.2(ii), for a wide range of (xi1, xi_star).
"""
import mpmath as mp
import numpy as np
from math import lgamma, log, sqrt, exp, pi, acosh

mp.mp.dps = 40

def make_UF(b, v0, eta, k):
    def UF(x):
        V0 = v0*(1 + eta*mp.cos(k*x))
        return -(mp.mpf(2)/b)*(1/V0 - 1)
    return UF

def hermite_e_probabilists(n, x):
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
    val = mp.quad(integrand, [-14, -6, 0, 6, 14])
    val = val / mp.sqrt(2*mp.pi)
    val = val / mp.sqrt(mp.factorial(n))
    return val

print("="*78)
print("PART 1: check H.2(ii)'s explicit upper bound holds (not just the rate)")
print("="*78)

families = [
    dict(b=4.0, v0=1e-2, eta=0.3, k=1.4, t1=1.7, name="F1"),
    dict(b=4.0, v0=1e-2, eta=0.5, k=1.0, t1=1.0, name="F2"),
    dict(b=2.0, v0=5e-3, eta=0.6, k=0.8, t1=2.5, name="F3 (fresh params)"),
]

for fam in families:
    b,v0,eta,k,t1 = fam['b'],fam['v0'],fam['eta'],fam['k'],fam['t1']
    s = sqrt(1-eta**2); r=(1-s)/eta
    delta = acosh(1.0/eta)/k
    gamma = delta/sqrt(t1)
    xi1 = k*sqrt(t1)
    C = (4.0/(b*v0*s))*(1+sqrt(2*pi)/xi1)*exp(gamma*gamma/2)
    UF = make_UF(mp.mpf(b), mp.mpf(v0), mp.mpf(eta), mp.mpf(k))
    print(f"\n{fam['name']}: gamma={gamma:.5f}, xi1={xi1:.5f}, bound-const C={C:.4f}")
    violated = 0
    for n in [2,4,8,16,30,50,80,120,180]:
        an = a_n_mpmath(UF, n, mp.mpf(t1))
        an_f = float(an)
        bound = C * (2*pi*n)**(-0.25) * exp(-gamma*sqrt(n))
        ok = abs(an_f) <= bound
        if not ok:
            violated += 1
        print(f"  n={n:4d}: |a_n|={abs(an_f):.6e}   bound={bound:.6e}   "
              f"ratio |a_n|/bound = {abs(an_f)/bound:.4f}   {'OK' if ok else '*** VIOLATED ***'}")
    print(f"  violations: {violated}/9")

print()
print("="*78)
print("PART 2: independently check the lattice-sum inequality used in the proof")
print("  sum_{m>=1} exp(-(m*xi1 - xi_star)^2/2) <= 1 + sqrt(2 pi)/xi1")
print("="*78)
rng = np.random.default_rng(12345)
worst_ratio = 0.0
worst_params = None
for _ in range(20000):
    xi1 = rng.uniform(0.05, 5.0)
    xi_star = rng.uniform(0.0, 200.0)
    # sum over enough m to capture all significant mass
    mmax = int(xi_star/xi1) + 200
    ms = np.arange(1, mmax+1)
    xis = ms*xi1
    terms = np.exp(-0.5*(xis-xi_star)**2)
    total = terms.sum()
    bound = 1 + sqrt(2*pi)/xi1
    ratio = total/bound
    if ratio > worst_ratio:
        worst_ratio = ratio
        worst_params = (xi1, xi_star, total, bound)
print(f"Over 20000 random (xi1 in [0.05,5], xi_star in [0,200]) draws:")
print(f"  worst ratio (sum/bound) = {worst_ratio:.6f}  at params {worst_params}")
print(f"  (should be <= 1 everywhere if the lemma's bound is correct)")

# also specifically test small xi1 (large lattice sum regime) and the exact
# families' own xi1 values
for fam in families:
    xi1 = fam['k']*sqrt(fam['t1'])
    worst = 0.0
    for xi_star in np.linspace(0, 300, 3000):
        mmax = int(xi_star/xi1) + 200
        ms = np.arange(1, mmax+1)
        xis = ms*xi1
        terms = np.exp(-0.5*(xis-xi_star)**2)
        total = terms.sum()
        bound = 1 + sqrt(2*pi)/xi1
        worst = max(worst, total/bound)
    print(f"  {fam['name']}: xi1={xi1:.4f}, worst sum/bound over xi_star in [0,300]: {worst:.6f}")
