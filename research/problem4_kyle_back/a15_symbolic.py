"""Attempt 15 -- symbolic + grid checks for the kappa-round-trip composition bound.

S17: the channel-weight identities behind Theorem X.3:
     (a) V^2 * w = G / a^2   (so K^2 V^2 e^{int g} = K^2 G e^{int G} / (a^2 w(t1)))
     (b) phi / rho = G / a   (the invariant identity, cross-check of a13 S9 / a14 S16)
     (c) w * nu2^2 <= (I+^2 + I-^2)/2 and nu1^2 <= (I+^2 + I-^2)/2 (exact algebra)
S18: the forward/backward cancellation bounds (grid, exact closed-form frozen flow):
     (a) K(u) * V(u) <= max(1, |kappa|/(a b))            uniformly in u, t1, cbar<=0
     (b) K(u)^2 / w(u) <= a * max(1,|kappa|/(ab)) * (1/a + |kappa|/(theta a b))
                                                          uniformly in u, t1, cbar<=0
S19: the weighted-energy discount identity  Psi' = g Psi  for Psi = exp(-int_u^t1 g),
     and the exact-integration identity  int_0^t1 g e^{int_u^t1 g} du = E_g - 1
     (symbolic in a toy parametrization + numeric on the reference trajectory).

All checks print PASS/FAIL; exit code 1 on any FAIL.
"""
import numpy as np
import sympy as sp

FAILURES = []


def check(name, ok):
    print(("PASS  " if ok else "FAIL  ") + name)
    if not ok:
        FAILURES.append(name)


# ----------------------------------------------------------------------
# S17: channel-weight identities (pure algebra, sympy)
# ----------------------------------------------------------------------
a, b, th, rho = sp.symbols('a b theta rho', positive=True)
V = 1 / rho
phi = a + th * (rho - 1)
w = phi * rho / a
G = a * phi * V          # = m12*m21 = (-phi)*(-a V)

check("S17a: V^2 * w == G/a^2",
      sp.simplify(V**2 * w - G / a**2) == 0)
check("S17b: phi/rho == G/a",
      sp.simplify(phi / rho - G / a) == 0)

Ip, Im, mu = sp.symbols('I_p I_m mu', real=True, positive=False), None, None
Ip, Im = sp.symbols('I_p I_m', real=True)
mu = sp.symbols('mu', positive=True)
nu1 = (Ip + Im) / 2
nu2 = (Ip - Im) / (2 * mu)
# w = mu^2
expr_a = (Ip**2 + Im**2) / 2 - nu1**2
expr_b = (Ip**2 + Im**2) / 2 - mu**2 * nu2**2
check("S17c: (I+^2+I-^2)/2 - nu1^2 >= 0 (equals (Ip-Im)^2/4)",
      sp.simplify(expr_a - (Ip - Im)**2 / 4) == 0)
check("S17d: (I+^2+I-^2)/2 - w*nu2^2 >= 0 (equals (Ip+Im)^2/4)",
      sp.simplify(expr_b - (Ip + Im)**2 / 4) == 0)

# ----------------------------------------------------------------------
# closed-form frozen flow (exact; used by all grid checks)
# ----------------------------------------------------------------------
def flow(t, t1, aa, bb, tt, cbar):
    """U^{cbar}(t) etc. for kappa = theta(theta-b) < 0 (blow-up class)."""
    kap = tt * (tt - bb)
    ak = abs(kap)
    tau = t1 - t
    absU = np.exp(ak * tau) * abs(cbar) + (2 * aa / ak) * (np.exp(ak * tau) - 1)
    rho_ = 1 + 0.5 * bb * absU
    V_ = 1 / rho_
    phi_ = aa + tt * (rho_ - 1)
    w_ = phi_ * rho_ / aa
    G_ = aa * phi_ * V_
    K_ = np.exp(ak * tau)          # e^{-kappa (t1-u)} with kappa<0
    return dict(absU=absU, rho=rho_, V=V_, phi=phi_, w=w_, G=G_, K=K_, ak=ak)


# ----------------------------------------------------------------------
# S18: cancellation bounds on a dense grid
# ----------------------------------------------------------------------
aa, bb, tt = 2.0, 4.0, 1.0          # reference family, kappa = -3
ak = abs(tt * (tt - bb))
C1 = max(1.0, ak / (aa * bb))
C2sq = aa * C1 * (1.0 / aa + ak / (tt * aa * bb))

ok_a, ok_b = True, True
worst_a, worst_b = 0.0, 0.0
for t1 in [0.5, 1.57, 3.0, 6.0]:
    for cbar in [0.0, -0.5, -5.0, -54.445, -500.0]:
        u = np.linspace(0, t1, 4001)
        f = flow(u, t1, aa, bb, tt, cbar)
        kv = f['K'] * f['V']
        k2w = f['K']**2 / f['w']
        worst_a = max(worst_a, kv.max())
        worst_b = max(worst_b, k2w.max())
        if kv.max() > C1 * (1 + 1e-12):
            ok_a = False
        if k2w.max() > C2sq * (1 + 1e-12):
            ok_b = False
check(f"S18a: K*V <= max(1,|k|/(ab)) = {C1:.4f} on grid "
      f"(worst {worst_a:.6f})", ok_a)
check(f"S18b: K^2/w <= {C2sq:.4f} on grid (worst {worst_b:.6f})", ok_b)

# also: the sharper channel-(a) weight K^2 G e^{int G}/(a^2 w(t1)) vs the crude
# sup bound e^{2|k|t1} Gbar e^{int G}/a^2 -- report ratio at reference
t1 = 1.57
cbar = -54.445
u = np.linspace(0, t1, 4001)
f = flow(u, t1, aa, bb, tt, cbar)
intG = np.trapezoid(f['G'], u)
print(f"  [info] reference t1={t1}, cbar={cbar}: int G = {intG:.4f} "
      f"(= {intG/t1:.4f} per unit t1; a*theta = {aa*tt}); "
      f"2|k|t1 = {2*ak*t1:.3f}")

# ----------------------------------------------------------------------
# S19: discount identity and exact integration
# ----------------------------------------------------------------------
s_t, s_u, s_t1 = sp.symbols('t u t_1', positive=True)
g_sym = sp.Function('g', positive=True)
# Psi(u) = exp(-int_u^t1 g) ; check dPsi/du = g(u) Psi(u)
gg = sp.symbols('g0', positive=True)  # constant-g toy: Psi = exp(-g0 (t1-u))
Psi = sp.exp(-gg * (s_t1 - s_u))
check("S19a: dPsi/du == g*Psi (constant-g toy)",
      sp.simplify(sp.diff(Psi, s_u) - gg * Psi) == 0)
lhs = sp.integrate(gg * sp.exp(gg * (s_t1 - s_u)), (s_u, 0, s_t1))
check("S19b: int_0^t1 g e^{int_u^t1 g} du == E_g - 1 (constant-g toy)",
      sp.simplify(lhs - (sp.exp(gg * s_t1) - 1)) == 0)

# numeric version of S19b on the reference trajectory (time-varying g)
w_arr = f['w']
absgrad = np.abs(np.gradient(np.log(w_arr), u))     # |w'/w|
g_arr = f['G'] + absgrad
big = np.exp(np.array([np.trapezoid(g_arr[i:], u[i:]) for i in range(len(u))]))
lhs_num = np.trapezoid(g_arr * big, u)
Eg = big[0]
check(f"S19c: exact integration on reference trajectory "
      f"(lhs {lhs_num:.4f} vs E_g-1 {Eg-1:.4f}, rel err "
      f"{abs(lhs_num-(Eg-1))/(Eg-1):.2e})",
      abs(lhs_num - (Eg - 1)) / (Eg - 1) < 2e-3)

# monotonicity of w (used for int|w'/w| = ln(w0/w1), a14 W.3b -- re-check here)
check("S19d: w nonincreasing on reference trajectory",
      bool(np.all(np.diff(w_arr) <= 1e-12)))

print()
if FAILURES:
    print("FAILURES:", FAILURES)
    raise SystemExit(1)
print("ALL CHECKS PASSED")
