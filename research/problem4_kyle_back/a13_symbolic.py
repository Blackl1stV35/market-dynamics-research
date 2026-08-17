"""
Attempt 13 -- symbolic machine checks S7-S10 for the energy-method attack on the
boundary-divisible branch (see notes/problem4_kyle_back_uniqueness/attempt13_divisible_energy.md).

Stage-1 system on [0, t1], deterministic constants (a, b, theta), kappa = theta*(theta-b):

  (F)   de      = (b/2) d dB - (kappa e + (theta b/2) s) dt
  (B-)  ddelta  = -a (s - 2e) dt + d dB
  (B+)  dsigma  = -a d dt + s dB

R.1 feedback boundary at t1:  delta(t1) = U_F(B_t1) e(t1),  sigma(t1) = 0.

S7  : the Peng-Wu pairing drift identity (Theorem M.1's display).
S8  : the V0-heat-weighted change of variables e = v(t,B_t)*ehat (v space-time
      harmonic, dv = v_x dB) and the weighted pairing drift (Proposition M.4).
S9  : the terminal-matched frozen-field verification objects (Lemma M.2a):
      Lambda_1 = delta - U(t) e, Lambda_2 = sigma, nu_1 = rho d, nu_2 = s,
      with U' = kappa U + 2a; all four drift/integrand identities, the
      specialised M-matrix [[0, (b theta/2)U - a], [-aV, 0]], and the
      hyperbolicity sign  m12*m21 = a V (a - (b theta/2) U) >= 0 for U <= 0.
S10 : the frozen-field closed form and its sign (U(tau) <= 0 whenever the
      terminal value c <= 0, either sign of kappa).
"""
import sympy as sp

ok = True


def check(name, expr):
    global ok
    e = sp.simplify(sp.expand(expr))
    passed = (e == 0)
    ok = ok and passed
    print(f'  {name:<58} residual = {e}  {"PASS" if passed else "FAIL"}')


# ---------------------------------------------------------------- symbols
a, b, th, kap = sp.symbols('a b theta kappa', real=True)
e, dlt, sig, d, s = sp.symbols('e delta sigma d s', real=True)  # jet variables
U, V, rho = sp.symbols('U V rho', real=True)
v, vx = sp.symbols('v v_x', real=True, positive=False)

# drifts and martingale integrands of the three state variables
mu_e = -(kap * e + sp.Rational(1, 2) * th * b * s)
in_e = sp.Rational(1, 2) * b * d
mu_d = -a * (s - 2 * e)
in_d = d
mu_s = -a * d
in_s = s

print('S7: pairing drift identity  d(e*delta)  (Theorem M.1)')
drift_pair = e * mu_d + dlt * mu_e + in_e * in_d
claimed = (2 * a * e**2 + sp.Rational(1, 2) * b * d**2 - a * e * s
           - kap * e * dlt - sp.Rational(1, 2) * th * b * s * dlt)
check('drift(e*delta) - [2a e^2 + b/2 d^2 - a e s - k e d - tb/2 s d]',
      drift_pair - claimed)

print()
print('S8: V0-heat-weighted variables (Proposition M.4);  e = v*ehat, dv = v_x dB')
eh = e / v
zh = (sp.Rational(1, 2) * b * d - eh * vx) / v          # martingale integrand of ehat
muh = -kap * eh - th * b * s / (2 * v) - (vx / v) * zh  # drift of ehat
# (i) integrand of v*ehat reproduces (b/2) d
check('v*zhat + ehat*v_x - (b/2) d', v * zh + eh * vx - in_e)
# (ii) drift of v*ehat reproduces -(kappa e + (theta b /2) s)
#      drift(v*ehat) = v*muh + <v, ehat> rate = v*muh + vx*zh
check('v*muhat + v_x*zhat - drift(e)', v * muh + vx * zh - mu_e)
# (iii) weighted pairing drift: drift(ehat*delta) computed two ways.
#   way 1: Ito product of the semimartingales ehat and delta directly
way1 = eh * mu_d + dlt * muh + zh * in_d
#   way 2: Ito product of 1/v and Z := e*delta, using d(1/v) = -(vx/v^2)dB + (vx^2/v^3)dt
Z_drift = drift_pair
Z_int = e * in_d + dlt * in_e
way2 = Z_drift / v + (e * dlt) * vx**2 / v**3 - (vx / v**2) * Z_int
check('drift(ehat*delta): direct vs 1/v-product route', way1 - way2)
#   (iv) the displayed (star-hat) form of the weighted pairing drift
disp = (-a * eh * s + 2 * a * v * eh**2 - kap * eh * dlt
        - th * b * s * dlt / (2 * v) - (vx / v) * zh * dlt
        + zh * d)
check('drift(ehat*delta) - displayed (star-hat) form', way1 - disp)

print()
print('S9: terminal-matched frozen-field verification objects (Lemma M.2a)')
# U = U(t) deterministic with U' = kappa U + 2a ; rho = 1 - (b/2) U ; V = 1/rho
Uf = sp.Function('U')
t = sp.symbols('t', real=True)
Ut = Uf(t)
rho_t = 1 - sp.Rational(1, 2) * b * Ut
Lam1_drift = mu_d - (kap * Ut + 2 * a) * e - Ut * mu_e   # drift(delta) - U' e - U drift(e)
m12 = sp.Rational(1, 2) * b * th * Ut - a
check('drift(Lambda_1) - m12 * nu2   (nu2 = s)', Lam1_drift - m12 * s)
Lam1_int = in_d - Ut * in_e
check('integrand(Lambda_1) - rho*d  (= nu1)', Lam1_int - rho_t * d)
# Lambda_2 = sigma: drift -a d = -a V nu1 with d = V nu1  <=> -(aV)*(rho d) = -a d
nu1 = rho_t * d
check('drift(Lambda_2) - m21 * nu1  (m21 = -a/rho)', mu_s - (-a / rho_t) * nu1)
check('integrand(Lambda_2) - nu2', in_s - s)
# specialisation of attempt 8 Lemma 2.2's general M at W = uhat = what = 0
W_, uh_, wh_ = sp.symbols('W uhat what', real=True)
M11g = (b / (4 * rho)) * (U * W_ * b * th - 2 * W_ * a - 2 * uh_)
M12g = sp.Rational(1, 2) * U * b * th - a
M21g = sp.Rational(1, 4) * th * b**2 * (1 / rho) * W_**2 - (a + sp.Rational(1, 2) * b * wh_) * (1 / rho)
M22g = sp.Rational(1, 2) * W_ * b * th
subs0 = {W_: 0, uh_: 0, wh_: 0}
check('M11 general |_(W=uh=wh=0)', M11g.subs(subs0))
check('M12 general |_(W=uh=wh=0) - [(b th/2)U - a]', M12g.subs(subs0) - (sp.Rational(1, 2) * b * th * U - a))
check('M21 general |_(W=uh=wh=0) - [-a/rho]', M21g.subs(subs0) - (-a / rho))
check('M22 general |_(W=uh=wh=0)', M22g.subs(subs0))
# hyperbolicity of the Lambda-coupling: m12*m21 = (a/rho)(a - (b th/2) U)
prod = sp.simplify((sp.Rational(1, 2) * b * th * U - a) * (-a / rho) - (a / rho) * (a - sp.Rational(1, 2) * b * th * U))
check('m12*m21 - (a/rho)*(a - (b th/2) U)', prod)
print('  sign: for a,b,theta >= 0, rho >= 1, U <= 0 every factor of')
print('        (a/rho)*(a - (b theta/2) U) is >= 0  =>  m12*m21 >= 0 (hyperbolic).')

print()
print('S10: frozen-field closed form and sign (Theorem M.2 anchor)')
tau, c = sp.symbols('tau c', real=True)
Ufroz = sp.exp(-kap * tau) * c - (2 * a / kap) * (1 - sp.exp(-kap * tau))
check("dU/dtau + (kappa U + 2a)   [backward ODE from U(0)=c]",
      sp.diff(Ufroz, tau) + kap * Ufroz + 2 * a)
check('U(0) - c', Ufroz.subs(tau, 0) - c)
# sign: numeric grid over c <= 0, both signs of kappa, a >= 0
import numpy as np
UfrozN = sp.lambdify((tau, c, a, kap), Ufroz, 'numpy')
bad = 0
for kv in (-3.0, -0.5, 0.5, 3.0):
    for av in (0.0, 0.7, 2.0):
        for cv in (0.0, -0.5, -54.45, -500.0):
            tt = np.linspace(1e-9, 6.0, 4001)
            vals = UfrozN(tt, cv, av, kv)
            if np.max(vals) > 1e-12:
                bad += 1
print(f'  U(tau) <= 0 on grid over kappa in +-{{0.5,3}}, a in {{0,.7,2}}, c in {{0,-0.5,-54.45,-500}}: '
      f'{"PASS" if bad == 0 else "FAIL"} (violations: {bad})')
ok = ok and (bad == 0)

print()
print('ALL CHECKS PASS' if ok else 'SOME CHECKS FAILED')
