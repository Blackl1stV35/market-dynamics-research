"""
Attempt 22 -- machine guards and corroboration for the (REG) => (SGN) round.

S1  sympy: Lemma W.0 -- the differentiated w-system is the exact x-derivative of
    the equilibrium PDE (pure chain rule, no use of the consistency identity),
    and Lemma B.1's boundary collapse (substituting sigma=0, X=0/1 with
    dH(0)=0 collapses (W) to the stated boundary ODEs).
S2  numeric: Lemma T.1 (threshold lemma) Monte-Carlo on both benchmark models --
    3x10^4 draws per model with belief-monotonicity violations up to m0 = 1.9/Theta (near
    the 2/Theta threshold, more stringent than the theorem's 1/Theta); ALL
    roots of the consistency equation located by sign-scan + bisection; the
    lemma says none is negative.  Plus the above-threshold witness (violation
    10 on the reference model: a genuinely negative root exists), showing the
    threshold hypothesis does real work.
S3  numeric: Proposition R.1 (interior nondegeneracy) Monte-Carlo -- under
    exact signs, the consistency root satisfies
    sigma >= 2*beta0*chi/(1 + 2*beta0*K*chi).
S4  sympy: Proposition R.2 -- the logit-chart transformation identities
    (chi = dx/dy, 1-2x = -tanh(y/2), and the transformed second-order term).
S5  numeric: branch corroboration on Q(1,3) (attempt 21's committed solver
    imported unmodified): boundary identities w2(tau,0) ~ 0, w1(tau,1) ~ 0 at
    the one-sided-FD artifact scale (attempt 3 SS6.1's mechanism), and the
    x=0 boundary ODE w1(tau,0) = (2/q)(1-e^{q^2 tau}), q = dH(2) = 2, at small
    tau where the layer is grid-resolvable.

Run:  python a22_sgn_check.py            (all stages)
      python a22_sgn_check.py S1 S2 ...  (subset)
"""
import sys

import numpy as np


# ----------------------------------------------------------------------
# S1: Lemma W.0 + Lemma B.1 boundary collapse (sympy)
# ----------------------------------------------------------------------
def stage_S1():
    import sympy as sp

    print("=" * 70)
    print("S1: Lemma W.0 (differentiated PDE) and Lemma B.1 (boundary collapse)")
    print("=" * 70)

    x = sp.symbols('x', real=True)
    u1 = sp.Function('u1')(x)
    u2 = sp.Function('u2')(x)
    sig = sp.Function('sigma')(x)
    dH = sp.Function('dH')     # theta = dH(Zhat)
    Hf = sp.Function('H')      # running cost, H' = dH

    A1 = 2*(1 - x)
    A2 = -2*x
    w1 = sp.diff(u1, x)
    w2 = sp.diff(u2, x)
    Z1 = A1 + w1*sig
    Z2 = A2 + w2*sig
    th1 = dH(Z1)
    th2 = dH(Z2)
    Xbar = x*th1 + (1 - x)*th2

    # equilibrium PDE right side for u1 (fixed tau slice; tau-derivative not
    # needed for the pure chain-rule identity).  The H-term's x-derivative is
    # the textbook chain rule d/dx H(Z1) = dH(Z1)*dZ1/dx (H in C^2, H' = dH);
    # everything else is differentiated by sympy.
    _ = Hf  # (H itself never needs to be expanded)
    RHS1_rest = sp.Rational(1, 2)*sig**2*sp.diff(u1, x, 2) - sig*Xbar*w1
    dRHS1 = sp.diff(RHS1_rest, x) + dH(Z1)*sp.diff(Z1, x)

    S = sp.diff(sig, x)
    R = sp.diff(Xbar, x)
    claimed = (sp.Rational(1, 2)*sig**2*sp.diff(w1, x, 2)
               + sig*(S - Xbar)*sp.diff(w1, x)
               - (S*Xbar + sig*R)*w1
               + th1*(-2 + w1*S + sig*sp.diff(w1, x)))
    res = sp.simplify(dRHS1 - claimed)
    print("S1(a) Lemma W.0 residual (d/dx RHS - claimed w-equation):", res)
    assert res == 0

    # Boundary collapse.  Work with the claimed equation as a jet expression in
    # independent symbols, then substitute the boundary values of Lemma B.1(i).
    W1, W1p, W1pp, SG, Ssym, Rsym, XB, TH1 = sp.symbols(
        'W1 W1p W1pp SG Ssym Rsym XB TH1', real=True)
    Wexpr = (sp.Rational(1, 2)*SG**2*W1pp + SG*(Ssym - XB)*W1p
             - (Ssym*XB + SG*Rsym)*W1 + TH1*(-2 + W1*Ssym + SG*W1p))
    # x = 1: sigma = 0, Xbar = 0, theta1 = dH(0) = 0  ->  d tau w1 = 0
    at_x1 = Wexpr.subs({SG: 0, XB: 0, TH1: 0})
    print("S1(b) boundary x=1 collapse (expect 0):", sp.simplify(at_x1))
    assert sp.simplify(at_x1) == 0
    # x = 0: sigma = 0, Xbar = 0, theta1 = q, S = q  ->  q*(-2 + q*w1)
    q = sp.symbols('q', nonnegative=True)
    at_x0 = Wexpr.subs({SG: 0, XB: 0, TH1: q, Ssym: q})
    target = q*(-2 + q*W1)
    print("S1(c) boundary x=0 collapse minus q*(-2+q*w1) (expect 0):",
          sp.simplify(at_x0 - target))
    assert sp.simplify(at_x0 - target) == 0
    # ODE solution check: w(tau) = (2/q)(1 - exp(q^2 tau)) solves
    # w' = q^2 w - 2q, w(0) = 0
    tau = sp.symbols('tau', nonnegative=True)
    wsol = (2/q)*(1 - sp.exp(q**2*tau))
    ode_res = sp.simplify(sp.diff(wsol, tau) - (q**2*wsol - 2*q))
    print("S1(d) x=0 boundary ODE solution residual (expect 0):", ode_res)
    assert ode_res == 0
    print("S1: PASS")


# ----------------------------------------------------------------------
# consistency-equation root finding (shared by S2, S3)
# ----------------------------------------------------------------------
def make_dH(model):
    if model == 'ref':
        return (lambda z: z/np.sqrt(1.0 + z*z)), 1.0        # dH, Theta
    if model == 'quad':
        return (lambda z: np.clip(z, -3.0, 3.0)), 3.0        # Q(1,3)
    raise ValueError(model)


def all_roots(dH, Theta, x, W1, W2, ngrid=4001):
    """All roots of  g(s) = s - chi*[dH(A1+W1 s) - dH(A2+W2 s)]  on the a
    priori interval |s| <= Theta/2 (any root satisfies this bound)."""
    chi = x*(1.0 - x)
    A1 = 2.0*(1.0 - x)
    A2 = -2.0*x

    def g(s):
        return s - chi*(dH(A1 + W1*s) - dH(A2 + W2*s))

    lo, hi = -Theta/2 - 0.05, Theta/2 + 0.05
    ss = np.linspace(lo, hi, ngrid)
    gs = g(ss)
    roots = []
    for i in range(ngrid - 1):
        a, b = ss[i], ss[i + 1]
        ga, gb = gs[i], gs[i + 1]
        if ga == 0.0:
            roots.append(a)
        elif ga*gb < 0:
            for _ in range(60):
                m = 0.5*(a + b)
                gm = g(np.array([m]))[0]
                if ga*gm <= 0:
                    b, gb = m, gm
                else:
                    a, ga = m, gm
            roots.append(0.5*(a + b))
    if gs[-1] == 0.0:
        roots.append(ss[-1])
    return roots


def stage_S2():
    print("=" * 70)
    print("S2: Lemma T.1 Monte-Carlo (threshold m0 = 1.9/Theta) + witness")
    print("=" * 70)
    rng = np.random.default_rng(20260821)
    n_draws = 30_000
    for model in ('ref', 'quad'):
        dH, Theta = make_dH(model)
        m0 = 1.9/Theta          # below the 2/Theta threshold, near-critical
        min_root_seen = np.inf
        n_roots_total = 0
        for _ in range(n_draws):
            x = rng.uniform(0.0, 1.0)
            W1 = rng.uniform(-50.0, m0)   # violation of w1<=0 up to m0
            W2 = rng.uniform(-m0, 50.0)   # violation of w2>=0 up to m0
            roots = all_roots(dH, Theta, x, W1, W2, ngrid=801)
            n_roots_total += len(roots)
            if roots:
                min_root_seen = min(min_root_seen, min(roots))
        print(f"  model={model:4s}  Theta={Theta}  m0={m0:.4f}  draws={n_draws}"
              f"  total roots found={n_roots_total}")
        print(f"    min root over all draws = {min_root_seen:.3e}"
              f"   (Lemma T.1: must be >= 0 up to bisection tol)")
        assert min_root_seen >= -1e-9
    # witness: violation far above threshold -> negative root exists
    dH, Theta = make_dH('ref')
    roots = all_roots(dH, Theta, 0.5, +10.0, -10.0, ngrid=8001)
    neg = [r for r in roots if r < -1e-6]
    print(f"  WITNESS (ref model, x=0.5, W1=+10, W2=-10, violation 10 >> 2):"
          f" roots = {['%.6f' % r for r in roots]}")
    print(f"    negative root exists: {bool(neg)} "
          f"(threshold hypothesis does real work)")
    assert neg, "expected a negative root above threshold"
    print("S2: PASS")


def stage_S3():
    print("=" * 70)
    print("S3: Proposition R.1 Monte-Carlo (interior nondegeneracy)")
    print("=" * 70)
    rng = np.random.default_rng(1234)
    dH, Theta = make_dH('ref')
    K = 5.0
    Z_K = 2.0 + Theta*K/2.0
    beta0 = (1.0 + Z_K**2)**(-1.5)   # min of d2H on [-Z_K, Z_K] (ref model)
    n_draws = 20_000
    worst_margin = np.inf
    for _ in range(n_draws):
        x = rng.uniform(0.0, 1.0)
        W1 = rng.uniform(-K, 0.0)     # exact signs
        W2 = rng.uniform(0.0, K)
        chi = x*(1.0 - x)
        roots = all_roots(dH, Theta, x, W1, W2, ngrid=801)
        lower = 2.0*beta0*chi/(1.0 + 2.0*beta0*K*chi)
        for r in roots:
            worst_margin = min(worst_margin, r - lower)
    print(f"  K={K}, Z_K={Z_K}, beta0={beta0:.6f}, draws={n_draws}")
    print(f"  min over draws/roots of (sigma_root - lower bound) = "
          f"{worst_margin:.3e}   (Prop R.1: must be >= 0 up to tol)")
    assert worst_margin >= -1e-9
    print("S3: PASS")


def stage_S4():
    import sympy as sp

    print("=" * 70)
    print("S4: Proposition R.2 logit-chart identities")
    print("=" * 70)
    y = sp.symbols('y', real=True)
    xy = sp.exp(y)/(1 + sp.exp(y))
    chi = xy*(1 - xy)
    r1 = sp.simplify(sp.diff(xy, y) - chi)
    print("S4(a) dx/dy - chi (expect 0):", r1)
    assert r1 == 0
    r2 = sp.simplify(sp.expand(((1 - 2*xy) + sp.tanh(y/2)).rewrite(sp.exp)))
    print("S4(b) (1-2x) + tanh(y/2) (expect 0):", r2)
    assert r2 == 0
    # second-order term: for f(x(y)),
    #   d2f/dx2 = (1/chi^2) f_yy - (chi'/chi^2) f_y  with chi' = dchi/dx = 1-2x
    f = sp.Function('f')(y)          # f as a function of y (= u along the chart)
    # d/dx = (1/chi) d/dy
    df_dx = sp.diff(f, y)/chi
    d2f_dx2 = sp.diff(df_dx, y)/chi
    claimed = (sp.diff(f, y, 2) + sp.tanh(y/2)*sp.diff(f, y))/chi**2
    r3 = sp.simplify(sp.expand((d2f_dx2 - claimed).rewrite(sp.exp)))
    print("S4(c) d2/dx2 - (f_yy + tanh(y/2) f_y)/chi^2 (expect 0):", r3)
    assert r3 == 0
    print("S4: PASS  [so (1/2)sigma^2 d2/dx2 = (1/2)q^2 (d_y^2 + tanh(y/2) d_y)"
          " with q = sigma/chi]")


def stage_S5():
    print("=" * 70)
    print("S5: Q(1,3) branch corroboration of Lemma B.1 (attempt 21 solver)")
    print("=" * 70)
    from a21_quadratic_family import solve_branch

    q = 2.0    # dH(2) for Q(1,3)
    M, dtau = 401, 2.0e-6
    dx = 1.0/(M - 1)
    for tau in (0.1, 0.25, 0.5):
        rows, _, (x, u1, u2, sigma) = solve_branch(
            'quad', M, dtau, [tau], checks=(), verbose=False)
        # one-sided first and second derivatives at the ends
        w1_0 = (u1[1] - u1[0])/dx
        w1_0b = (-3*u1[0] + 4*u1[1] - u1[2])/(2*dx)     # 2nd order
        w2_0 = (u2[1] - u2[0])/dx
        u2pp0 = (u2[0] - 2*u2[1] + u2[2])/dx**2
        w1_1 = (u1[-1] - u1[-2])/dx
        u1pp1 = (u1[-1] - 2*u1[-2] + u1[-3])/dx**2
        ode = (2.0/q)*(1.0 - np.exp(q*q*tau))
        print(f"  tau={tau:5.2f}:")
        print(f"    w1(tau,0) one-sided FD = {w1_0:9.4f}  (2nd-order "
              f"{w1_0b:9.4f})   boundary ODE = {ode:9.4f}   "
              f"ratio(2nd/ODE) = {w1_0b/ode:6.3f}")
        print(f"    w2(tau,0) one-sided FD = {w2_0:9.5f}   artifact scale "
              f"0.5*|u2''(0)|*dx = {0.5*abs(u2pp0)*dx:9.5f}"
              f"   (Lemma B.1: w2(.,0) == 0)")
        print(f"    w1(tau,1) one-sided FD = {w1_1:9.5f}   artifact scale "
              f"0.5*|u1''(1)|*dx = {0.5*abs(u1pp1)*dx:9.5f}"
              f"   (Lemma B.1: w1(.,1) == 0)")
        r = rows[-1]
        print(f"    signs: maxw1={r[2]:.4f} minw2={r[3]:.4f} "
              f"minZh1={r[4]:.4f} maxZh2={r[5]:.4f} rho_min={r[7]:.5f}")
    print("S5 note: the w1(tau,0) comparison degrades as tau grows (q^2 = 4:")
    print("  the boundary layer outruns any fixed grid -- attempt 3 SS6.1's")
    print("  mechanism); the w2(.,0)/w1(.,1) identities should sit at the")
    print("  one-sided-FD artifact scale 0.5*|u''|*dx.")


STAGES = {'S1': stage_S1, 'S2': stage_S2, 'S3': stage_S3, 'S4': stage_S4,
          'S5': stage_S5}


def main():
    args = [a for a in sys.argv[1:] if a in STAGES] or list(STAGES)
    for a in args:
        STAGES[a]()
    print("\nALL REQUESTED STAGES DONE")


if __name__ == '__main__':
    main()
