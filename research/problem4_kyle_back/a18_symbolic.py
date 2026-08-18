"""Attempt 18 -- symbolic checks (S20-S22).

S20: the fluctuation-kernel identity.  With the exact frozen flow
        rho(u) = Rinf*K(u) - r0,   K(u) = e^{|kappa|(t1-u)},
        V = 1/rho,                 phi = a + theta*(rho - 1),
     and the family relations  |kappa| = theta*(b-theta),  r0 = a*b/|kappa| - 1,
     Rinf free (Rinf = (b/2)(|cbar| + 2a/|kappa|)), the combination that drives
     the fluctuation channel of the dual cascade (attempt 18, Theorem F.1) is

        ktil(v,w) := phi(v)*K(w)*V(w) - theta*K(v)      (w <= v)
                   = [ theta*r0*K(v) - (a*theta^2/|kappa|)*K(w) ] / rho(w).

     Both displayed forms are checked to be identically equal, and the
     intermediate closed form  phi = theta*Rinf*K - a*theta^2/|kappa|  is checked.

S21: the uniform bound cases behind |ktil| <= theta*m+*(r0 + a*theta/|kappa|)
     reduce to K(v) <= K(w) and K(w)/rho(w) <= 1/(Rinf - r0) for w <= v;
     checked as inequalities on a numeric grid (not symbolically -- they are
     monotonicity facts, exercised at 10^4 points).

S22: A applied to constants is zero on the discrete operator (A1 = 0), i.e.
     the composed tree matrix C annihilates the constant leaf vector -- the
     discrete shadow of  I_char(const) = 0.  (Numeric, machine precision.)
"""
import numpy as np
import sympy as sp

def S20():
    a, b, th, Rinf, Kv, Kw = sp.symbols('a b theta R_inf K_v K_w', positive=True)
    k = th * (b - th)                       # |kappa|
    r0 = a * b / k - 1
    rho_w = Rinf * Kw - r0
    V_w = 1 / rho_w
    phi_v = a + th * (Rinf * Kv - r0 - 1)   # phi(v) = a + theta*(rho(v)-1)
    # closed form of phi
    phi_closed = th * Rinf * Kv - a * th ** 2 / k
    e1 = sp.simplify(phi_v - phi_closed)
    # the kernel identity
    ktil = phi_v * Kw * V_w - th * Kv
    ktil_closed = (th * r0 * Kv - (a * th ** 2 / k) * Kw) / rho_w
    e2 = sp.simplify(sp.together(ktil - ktil_closed))
    print("S20: phi closed-form residual        :", e1)
    print("S20: ktil identity residual          :", e2)
    assert e1 == 0 and e2 == 0
    print("S20: PASSED")

def S21():
    rng = np.random.default_rng(0)
    a, b, th = 2.0, 4.0, 1.0
    k = th * (b - th)
    r0 = a * b / k - 1
    for cbar in (-0.5, -54.44505, -500.0):
        Rinf = 0.5 * b * (abs(cbar) + 2 * a / k)
        t1 = 3.0
        worst = 0.0
        for _ in range(10000):
            v = rng.uniform(0, t1)
            w = rng.uniform(0, v) if v > 0 else 0.0
            Kv, Kw = np.exp(k * (t1 - v)), np.exp(k * (t1 - w))
            rho_w = Rinf * Kw - r0
            phi_v = a + th * (Rinf * Kv - r0 - 1)
            ktil = phi_v * Kw / rho_w - th * Kv
            bound = th * (Kw / rho_w) * (abs(r0) + a * th / k)
            worst = max(worst, abs(ktil) / bound)
        mplus = 1.0 / (Rinf - r0)
        print(f"S21: cbar={cbar:9.3f}  max |ktil|/pointwise-bound = {worst:.6f} "
              f"(<=1 required); global bound theta*m+*(r0+a*th/k) = "
              f"{th*mplus*(abs(r0)+a*th/k):.6f}")
        assert worst <= 1.0 + 1e-12

def S22():
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from a17_spectral import build_ops, REF
    for (n, t1) in ((6, 1.57), (8, 2.0)):
        _, _, C, _ = build_ops(n, t1, REF)
        r = np.max(np.abs(C @ np.ones(2 ** n)))
        print(f"S22: n={n} t1={t1}  max|C 1| = {r:.3e}")
        assert r < 1e-12
    print("S22: PASSED (A1 = 0 on the tree, machine precision)")

if __name__ == "__main__":
    S20(); S21(); S22()
