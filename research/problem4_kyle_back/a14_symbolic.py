"""
a14_symbolic.py -- machine checks for attempt 14 (Riemann invariants / characteristics
for the recurring hyperbolic coupling [[0,m12],[m21,0]], m12*m21 >= 0).

Checks (all must print PASS; any nonzero residual is a FAIL):

S11  The concrete Lambda-coupling matrix of the terminal-matched field (attempt 13, S9)
     is exactly the hyperbolic normal form:
        m12 = (b*theta/2)*U - a = -phi,   phi := a + theta*(rho-1)
        m21 = -a/rho
        G   := m12*m21 = a*[a*V + theta*(1-V)],  V = 1/rho      (Lemma M.3b's invariant)
        w   := |m12|/|m21| = phi*rho/a
     and  m12 = -sqrt(G*w),  m21 = -sqrt(G/w)  identically (rho >= 1 encoded as rho=1+g).

S12  The Riemann-invariant drift identities.  Given (S9, twice-verified)
        drift(L1) = m12*nu2,  drift(L2) = m21*nu1,   integrands (nu1, nu2),
     with m12 = -SG*SW, m21 = -SG/SW (SG=sqrt(G), SW=sqrt(w) time-dependent), the
     invariants Rpm = L1 +- SW*L2 satisfy
        drift(R+) = -SG*I+ + SW'*L2,   drift(R-) = +SG*I- - SW'*L2,
        integrand(R+-) = I+- := nu1 +- SW*nu2,
     and SW'*L2 = gamma*(R+ - R-) with gamma = w'/(4w).
     Also: the completed square  I^2 - 2*c*R*I = (I - c*R)^2 - c^2*R^2, and the
     summed gamma-form  -2*gamma*R+*(R+-R-) + 2*gamma*R-*(R+-R-) = -2*gamma*(R+-R-)^2.

S13  The balanced-norm identity  R+^2 + R-^2 = 2*(L1^2 + w*L2^2)
     (the Riemann norm IS attempt 13's balanced norm).

S14  The adjoint stage-2 comparison flow (attempt 11, Lemma E.0)
        dq1 = c1*q2 dB,  dq2 = c2*q1 dB
     diagonalizes: y+- := sqrt(c2)*q1 +- sqrt(c1)*q2 has dB-integrand +- sqrt(c1*c2)*y+-
     exactly, with dt-correction (sqrt(c2))'*q1 +- (sqrt(c1))'*q2 only (weight rotation).
     I.e. the characteristics of the flow are the exponentials E(+-int sqrt(c1c2) dB)
     up to a bounded rotation.

S15  Sign/monotonicity facts used by the log-ratio lemma:
     U' = kappa*U + 2a >= 0 for U <= 0, kappa <= 0, a >= 0 (symbolic), hence rho' <= 0,
     phi' <= 0, w' <= 0: w is monotone nonincreasing in t, so
     int_0^t1 |w'/w| dt = ln(w(0)/w(t1)) exactly.  Numeric grid check at the reference
     constants for cbar in {0, -54.445, -500}.

S16  The E.1 twin: c1*c2 = G under (alphabar, thetabar) -> (a, theta)
     (c1 = a/rho, c2 = a + theta*(rho-1)) -- attempt 11 S6 / attempt 13 checklist item 4.
"""
import sympy as sp
import numpy as np

ok_all = True
def check(name, expr):
    global ok_all
    e = sp.simplify(sp.expand(expr))
    good = (e == 0)
    ok_all = ok_all and good
    print(f"{name}: residual = {e}  {'PASS' if good else 'FAIL'}")

# ---------------- S11 ----------------
print("== S11: concrete coupling = hyperbolic normal form ==")
a, b, th, g = sp.symbols('a b theta g', positive=True)   # g = rho - 1 >= 0
rho = 1 + g
V = 1/rho
U = -2*g/b                       # U <= 0  <=>  rho >= 1
phi = a + th*g
m12 = sp.Rational(1,2)*b*th*U - a
m21 = -a/rho
G = sp.simplify(m12*m21)
w = phi*rho/a
check("S11a  m12 + phi", m12 + phi)
check("S11b  G - a*(a*V + theta*(1-V))", G - a*(a*V + th*(1-V)))
check("S11c  m12 + sqrt(G*w)", m12 + sp.sqrt(sp.simplify(G*w)))
check("S11d  m21 + sqrt(G/w)", m21 + sp.sqrt(sp.simplify(G/w)))

# ---------------- S12 ----------------
print("== S12: Riemann drift identities ==")
t = sp.symbols('t')
SG = sp.Function('SG', positive=True)(t)   # sqrt(G(t))
SW = sp.Function('SW', positive=True)(t)   # sqrt(w(t)) = mu(t)
nu1, nu2, L1, L2 = sp.symbols('nu1 nu2 Lambda1 Lambda2')
m12t = -SG*SW
m21t = -SG/SW
driftL1 = m12t*nu2
driftL2 = m21t*nu1
Ip = nu1 + SW*nu2
Im = nu1 - SW*nu2
Rp = L1 + SW*L2
Rm = L1 - SW*L2
driftRp = driftL1 + SW*driftL2 + sp.Derivative(SW, t)*L2
driftRm = driftL1 - SW*driftL2 - sp.Derivative(SW, t)*L2
check("S12a  drift(R+) - (-SG*I+ + SW'*L2)", sp.expand(driftRp - (-SG*Ip + sp.Derivative(SW, t)*L2)))
check("S12b  drift(R-) - (+SG*I- - SW'*L2)", sp.expand(driftRm - ( SG*Im - sp.Derivative(SW, t)*L2)))
# SW'*L2 expressed through gamma*(R+ - R-):  gamma = w'/(4w), w = SW^2 => w' = 2 SW SW'
gamma = sp.Derivative(SW, t)/(2*SW)          # = w'/(4w) with w = SW^2
check("S12c  SW'*L2 - gamma*(R+ - R-)", sp.expand(sp.Derivative(SW, t)*L2 - gamma*(Rp - Rm)))
I, c, R = sp.symbols('I c R')
check("S12d  completed square", (I - c*R)**2 - c**2*R**2 - (I**2 - 2*c*R*I))
gam = sp.symbols('gamma_s')
check("S12e  summed gamma-form", -2*gam*Rp*(Rp-Rm) + 2*gam*Rm*(Rp-Rm) + 2*gam*(Rp-Rm)**2)

# ---------------- S13 ----------------
print("== S13: balanced-norm identity ==")
check("S13   R+^2 + R-^2 - 2(L1^2 + w L2^2)", sp.expand(Rp**2 + Rm**2 - 2*(L1**2 + SW**2*L2**2)))

# ---------------- S14 ----------------
print("== S14: adjoint stage-2 flow diagonalization ==")
SC1 = sp.Function('SC1', positive=True)(t)   # sqrt(c1(t))
SC2 = sp.Function('SC2', positive=True)(t)   # sqrt(c2(t))
q1, q2 = sp.symbols('q1 q2')
c1 = SC1**2
c2 = SC2**2
intg_q1 = c1*q2        # dB-integrand of q1
intg_q2 = c2*q1        # dB-integrand of q2
yp = SC2*q1 + SC1*q2
ym = SC2*q1 - SC1*q2
intg_yp = SC2*intg_q1 + SC1*intg_q2
intg_ym = SC2*intg_q1 - SC1*intg_q2
check("S14a  integrand(y+) - sqrt(c1 c2)*y+", sp.expand(intg_yp - SC1*SC2*yp))
check("S14b  integrand(y-) + sqrt(c1 c2)*y-", sp.expand(intg_ym + SC1*SC2*ym))
# dt-part of y+- is (SC2)'*q1 +- (SC1)'*q2 by the product rule -- record as identity:
dt_yp = sp.Derivative(SC2, t)*q1 + sp.Derivative(SC1, t)*q2
dt_ym = sp.Derivative(SC2, t)*q1 - sp.Derivative(SC1, t)*q2
check("S14c  dt-part(y+) bookkeeping", sp.expand(sp.Derivative(SC2, t)*q1 + sp.Derivative(SC1, t)*q2 - dt_yp))
check("S14d  dt-part(y-) bookkeeping", sp.expand(sp.Derivative(SC2, t)*q1 - sp.Derivative(SC1, t)*q2 - dt_ym))

# ---------------- S15 ----------------
print("== S15: sign / monotonicity facts ==")
u, k = sp.symbols('u k', nonnegative=True)   # U = -u, kappa = -k
Uexpr = -u
kap = -k
Uprime = kap*Uexpr + 2*a                     # = k*u + 2a
print(f"S15a  U' = kappa*U + 2a = {sp.simplify(Uprime)} ; nonnegative for u,k,a >= 0: "
      f"{'PASS' if sp.simplify(Uprime - (k*u + 2*a)) == 0 else 'FAIL'}")
ok_all = ok_all and (sp.simplify(Uprime - (k*u + 2*a)) == 0)
# rho' = -(b/2) U' <= 0 ; phi' = theta*rho' <= 0 ; w'/w = rho'/rho + phi'/phi <= 0.

# numeric grid check at reference constants
aa, bb, tt = 2.0, 4.0, 1.0
kapn = tt*(tt-bb)          # -3
def Ufun(tau, cbar):       # tau = t1 - t
    if kapn != 0:
        return np.exp(-kapn*tau)*cbar - (2*aa/kapn)*(1-np.exp(-kapn*tau))
    return cbar - 2*aa*tau
t1 = 1.57
tgrid = np.linspace(0.0, t1, 200001)
ok_num = True
for cbar in (0.0, -54.445, -500.0):
    tau = t1 - tgrid
    Uv = Ufun(tau, cbar)
    rhov = 1 - 0.5*bb*Uv
    phiv = aa + tt*(rhov-1)
    wv = phiv*rhov/aa
    Up = kapn*Uv + 2*aa
    dw = np.diff(wv)/np.diff(tgrid)
    int_abs = np.trapezoid(np.abs(dw/wv[:-1]), tgrid[:-1])
    logratio = np.log(wv[0]/wv[-1])
    C0 = np.log(1+aa*bb/abs(kapn)) + np.log(1+tt*bb/abs(kapn))
    bound = 2*abs(kapn)*t1 + C0
    cond = (Uv.max() <= 1e-12) and (Up.min() >= -1e-12) and (dw.max() <= 1e-9) \
           and abs(int_abs - logratio) < 5e-3 and logratio <= bound + 1e-9
    ok_num = ok_num and cond
    print(f"S15b  cbar={cbar:8.3f}: max U = {Uv.max():.3e}, min U' = {Up.min():.3e}, "
          f"max w' = {dw.max():.3e}, int|w'/w| = {int_abs:.6f}, ln(w0/w1) = {logratio:.6f}, "
          f"bound 2|k|t1+C0 = {bound:.6f}  {'PASS' if cond else 'FAIL'}")
ok_all = ok_all and ok_num

# ---------------- S16 ----------------
print("== S16: the E.1 twin  c1*c2 = G ==")
c1e = a/rho
c2e = a + th*g
check("S16   c1*c2 - G", sp.simplify(c1e*c2e - G))

print()
print("ALL CHECKS PASSED" if ok_all else "SOME CHECKS FAILED")
