"""Attempt 30 — symbolic checks for the heat linearization of the collapsed scalar law
and the branch reconstruction.

Checks (all residuals must be exactly 0):
  L1  chart identities: chi*d2/dx2(chi*F) = F_yy + chi'*F_y - 2*chi*F  (d_y = chi*d_x),
      and the u-form: u = chi*D turns the scalar law into  u_tau = (beta^2/2) u^2 u_xx.
  L2  the reciprocal/parametric linearization: if U(eta,tau) solves the heat equation
      U_tau = (beta^2/2) U_etaeta, x(eta,tau) satisfies x_eta = U, x_tau = (beta^2/2) U_eta,
      and u(x(eta,tau),tau) := U(eta,tau), then u_tau = (beta^2/2) u^2 u_xx exactly.
  L3  initial data: U0 = (1/2) sech^2(eta), x0 = (1+tanh eta)/2  ==>  u0(x) = 2x(1-x).
  L4  (LOAD-BEARING) branch reconstruction at the w-level: with
        sigma = beta*u, Zh1 = u/x, Zh2 = -u/(1-x), w_i = (Zh_i - A_i)/sigma,
        theta_i = beta*Zh_i, Xbar = x*theta1 + (1-x)*theta2, S = d_x sigma, R = d_x Xbar,
      and u evolving by u_tau = (beta^2/2) u^2 u_xx, both components of attempt 22's
      gradient system (W)
        w_i_tau = (1/2)sigma^2 w_i'' + sigma(S - Xbar) w_i' - (S*Xbar + sigma*R) w_i
                  + theta_i * (-2 + w_i S + sigma w_i')
      hold identically.
  L5  consistency (C): sigma - chi*(theta1 - theta2) = 0 identically.
  L6  series: from the heat representation, U = sum_k 2k(-1)^{k+1} e^{2k^2 b2 tau} xi^k,
      x = sum_k (-1)^{k+1} e^{2k^2 b2 tau} xi^k (xi = e^{2 eta}); invert to get u(x),
      D(x) = u/chi; check (a) d_x D(0) = 2 - 2 e^{4 b2 tau} (Z.1's trace via dictionary),
      (b) the D-series satisfies the x-chart scalar law order by order,
      (c) w1(tau,0) = (1 - e^{4 b2 tau})/beta  (Lemma B.1's trace, q0 = 2 beta),
      (d) zeta1(tau,0) = -2 e^{4 b2 tau}  (Lemma Z.1's trace).
"""
import sympy as sp

x, tau, beta, eta = sp.symbols('x tau beta eta', real=True)
chi = x*(1 - x)
chip = 1 - 2*x  # d chi / dx

ok = True
def report(name, expr):
    """Exact zero test: put over a common denominator and expand the numerator.
    (Much faster than simplify, and equally rigorous for rational expressions.)"""
    global ok
    num, _den = sp.fraction(sp.cancel(sp.together(expr)))
    r = sp.expand(num)
    passed = (r == 0)
    ok = ok and passed
    print(f"{name}: {'PASS (residual 0)' if passed else 'FAIL: ' + str(r)}", flush=True)
    return passed

# ---------------------------------------------------------------- L1: chart identities
F = sp.Function('F')(x)
# d_y = chi d_x acting on functions of x
def dy(expr):
    return chi*sp.diff(expr, x)
lhs = chi*sp.diff(chi*F, x, 2)
rhs = dy(dy(F)) + chip*dy(F) - 2*chi*F
report("L1a chart identity chi*(chi F)_xx == F_yy + chi'*F_y - 2 chi F", sp.expand(lhs - rhs))

D = sp.Function('D')(x, tau)
u_of_D = chi*D
scalar_law_rhs = sp.Rational(1, 2)*beta**2*D**2*chi*sp.diff(chi*D, x, 2)  # x-chart law RHS
# u-form: u_tau = (beta^2/2) u^2 u_xx with u = chi*D, when D_tau = scalar_law_rhs
u_tau = chi*scalar_law_rhs
u_form_rhs = sp.Rational(1, 2)*beta**2*u_of_D**2*sp.diff(u_of_D, x, 2)
report("L1b u-form equivalence", sp.expand(u_tau - u_form_rhs))

# ---------------------------------------------------------------- L2: the linearization
U = sp.Function('U')(eta, tau)
X = sp.Function('X')(eta, tau)   # x(eta,tau)
b2 = beta**2
heat = {sp.diff(U, tau): sp.Rational(1, 2)*b2*sp.diff(U, eta, 2)}
xsub = {sp.diff(X, eta): U, sp.diff(X, tau): sp.Rational(1, 2)*b2*sp.diff(U, eta)}
# u(x,tau) defined by u(X(eta,tau),tau) = U(eta,tau).  Then:
#   u_x  = U_eta / U
#   u_xx = (U_etaeta/U - U_eta^2/U^2)/U
#   u_tau|_x = U_tau - u_x * X_tau
u_x = sp.diff(U, eta)/U
u_xx = (sp.diff(U, eta, 2)/U - sp.diff(U, eta)**2/U**2)/U
u_tau_at_fixed_x = sp.diff(U, tau) - u_x*sp.Rational(1, 2)*b2*sp.diff(U, eta)
resid = u_tau_at_fixed_x - sp.Rational(1, 2)*b2*U**2*u_xx
resid = resid.subs(heat)
report("L2 parametric solution solves u_tau = (b2/2) u^2 u_xx", sp.expand(resid))

# ---------------------------------------------------------------- L3: initial data
U0 = sp.Rational(1, 2)*sp.sech(eta)**2
x0 = (1 + sp.tanh(eta))/2
u0_target = 2*x0*(1 - x0)
report("L3a x0' = U0", sp.simplify(sp.diff(x0, eta) - U0))
report("L3b u0(x) = 2x(1-x)", sp.simplify(U0 - u0_target))

# ---------------------------------------------------------------- L4: reconstruction (W)
u = sp.Function('u')(x, tau)
sigma = beta*u
Zh1 = u/x
Zh2 = -u/(1 - x)
A1 = 2*(1 - x)
A2 = -2*x
w1 = (Zh1 - A1)/sigma
w2 = (Zh2 - A2)/sigma
th1 = beta*Zh1
th2 = beta*Zh2
Xbar = x*th1 + (1 - x)*th2
S = sp.diff(sigma, x)
Rv = sp.diff(Xbar, x)

# evolution rule for u and its x-derivatives
u_t = sp.Rational(1, 2)*beta**2*u**2*sp.diff(u, x, 2)
def apply_evolution(expr):
    """replace every tau-derivative of u (incl. of x-derivatives) via the PDE"""
    out = expr
    # substitute higher mixed derivatives first
    for j in (3, 2, 1, 0):
        target = sp.diff(sp.diff(u, tau), x, j) if j > 0 else sp.diff(u, tau)
        repl = sp.diff(u_t, x, j) if j > 0 else u_t
        out = out.subs(target, repl)
    return out

def W_residual(w, th):
    lhs = apply_evolution(sp.diff(w, tau))
    rhs = (sp.Rational(1, 2)*sigma**2*sp.diff(w, x, 2)
           + sigma*(S - Xbar)*sp.diff(w, x)
           - (S*Xbar + sigma*Rv)*w
           + th*(-2 + w*S + sigma*sp.diff(w, x)))
    return lhs - rhs

report("L4a (W) residual, component 1", W_residual(w1, th1))
report("L4b (W) residual, component 2", W_residual(w2, th2))

# ---------------------------------------------------------------- L5: consistency (C)
report("L5 (C): sigma == chi*(theta1 - theta2)", sp.simplify(sigma - chi*(th1 - th2)))

# L6 (the boundary series checks) lives in the companion script
# a30_series_check.py, in the fast A = e^{2 b2 tau} polynomial form.

print()
print("ALL CHECKS PASS" if ok else "SOME CHECKS FAILED")
