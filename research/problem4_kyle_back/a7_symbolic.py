"""
Attempt 7 -- SYMBOLIC verification of the (n1,n2) change of variables (Theorem 2.1).

Claim.  Let beta = b > 0 and thetabar = th be constant (in x and tau), abar = abar(x) >= 0,
kappa = th(th-b).  If (n1, n2) solve

    n^i_tau = 1/2 n^i_xx + eps_i abar n^i_x - c n^i + b abar V,  eps_1=+1, eps_2=-1,
    V := 1 - (n1+n2)/2,    c := (kappa + b abar) V + (th - abar)(n2_x - n1_x)/2,

then, wherever V > 0,

    U := -2(1-V)/(b V),    W := (n2-n1)/(b V)

solve attempt 6's Markov Riccati system

    U_tau = 1/2 U_xx + lam U_x + abar S - A U - 2 abar
    W_tau = 1/2 W_xx + lam W_x + abar V U_x - A W
    rho = 1/V = 1 - b U/2,  lam = b U_x V/2,  S = lam W + W_x,  A = kappa + th b S/2,

and conversely.  Verified here as an identity in the jet variables
(n1, n2, n1_x, n2_x, n1_xx, n2_xx) by sympy -- no numerics.
"""
import sympy as sp

t, x = sp.symbols('tau x')
b, th = sp.symbols('beta thetabar', positive=True)
kap = th * (th - b)
ab = sp.Function('abar')(x)

n1 = sp.Function('n1')(t, x)
n2 = sp.Function('n2')(t, x)

V = 1 - (n1 + n2) / 2
c = (kap + b * ab) * V + (th - ab) * (sp.diff(n2, x) - sp.diff(n1, x)) / 2

# the n-system
rhs1 = sp.Rational(1, 2) * sp.diff(n1, x, 2) + ab * sp.diff(n1, x) - c * n1 + b * ab * V
rhs2 = sp.Rational(1, 2) * sp.diff(n2, x, 2) - ab * sp.diff(n2, x) - c * n2 + b * ab * V

U = -2 * (1 - V) / (b * V)
W = (n2 - n1) / (b * V)


def sub_time(expr):
    """replace every n^i_tau by the PDE right-hand side"""
    return expr.subs({sp.Derivative(n1, t): rhs1, sp.Derivative(n2, t): rhs2}).doit()


rho = 1 / V
lam = b * sp.diff(U, x) * V / 2
S = lam * W + sp.diff(W, x)
A = kap + th * b * S / 2

resU = sub_time(sp.diff(U, t)) - (sp.Rational(1, 2) * sp.diff(U, x, 2) + lam * sp.diff(U, x)
                                  + ab * S - A * U - 2 * ab)
resW = sub_time(sp.diff(W, t)) - (sp.Rational(1, 2) * sp.diff(W, x, 2) + lam * sp.diff(W, x)
                                  + ab * V * sp.diff(U, x) - A * W)

print("residual of the U-equation :", sp.simplify(sp.together(sp.expand(resU))))
print("residual of the W-equation :", sp.simplify(sp.together(sp.expand(resW))))

# also check the dictionary entries used throughout attempt 7
m = W / rho
print("check  rho = 1 - b U / 2      :", sp.simplify(rho - (1 - b * U / 2)))
print("check  S   = m_x / V          :", sp.simplify(S - sp.diff(m, x) / V))
print("check  b*m = n2 - n1          :", sp.simplify(b * m - (n2 - n1)))
print("check  lam = +V_x/V = -(log rho)_x:", sp.simplify(lam - sp.diff(V, x) / V))
