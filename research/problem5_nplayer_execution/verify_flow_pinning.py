"""
Adversarial numerical verification for notes/problem5_nplayer_execution/attempt1.md
(N-player Obizhaeva-Wang execution game, Campbell-Nutz arXiv:2501.09638v2).

Checks performed (all against Campbell-Nutz's published closed forms, Thm 4.5 / Cor 4.8):

  C1. Mean-flow pinning: my independently derived 3-equation linear system for the
      mean components (u0, kbar, abar) with bbar = 0 reproduces the initial block
      abar = (g_0 - 1) * xbar, with g from CN Theorem 4.5.
  C2. Deviation-flow pinning: terminal deviation blocks b^i = -(x^i - xbar)/(beta*T+1)
      match the jump of CN's f at T, and deviation velocities are constant equal to
      beta*(b^i - bbar).
  C3. Interior first-order condition: along CN's closed-form equilibrium, the
      quantity I_t + Y^i_t is constant on (0,T) for every player i, where
      Y^i_t = lambda * ( int_t^T e^{-beta(s-t)} v^i_s ds + e^{-beta(T-t)} b^i ).
      (This is the constancy FOC my Lemma 2 is built on; it also validates my
      independent rederivation of CN Lemma 4.4.)
  C4. Jump FOCs at the magic block costs hold along the closed-form equilibrium,
      and sum(b^i) = 0.
  C5. Mode II knife-edge: assembling the full linear system
      (flow + quadratic-jump-FOCs) for general (theta0, thetaT), the system is
      solvable iff theta0 = lambda(N-1)/2 (given xbar != 0) and
      thetaT = lambda/2 (given deviations != 0); least-squares residuals shown.
  C6. Proportional (spread-type) block cost knife-edge: the FOC-pinned common
      initial block a = -2*kappa/(lambda*(N-1)) (for selling, xbar>0) equals the
      flow-pinned block abar = (g_0-1)*xbar only at one inventory level
      xbar* = 2*kappa / (lambda*(N-1)*(1-g_0)); verified.

Run:  python verify_flow_pinning.py
"""

import numpy as np

np.set_printoptions(precision=10, suppress=True)

# ---------------------------------------------------------------- parameters
N = 3
lam = 0.4      # lambda (push)
beta = 1.3     # resilience
T = 0.7
x = np.array([2.0, 0.7, -0.5])   # initial inventories
xbar = x.mean()
c = (N + 1) / (N - 1)            # exponent constant in CN's g

# ---------------------------------------------------------------- CN closed forms
D = N * ((beta * T + 1) * (N + 1) + 2) * np.exp(beta * c * T) - (N - 1)

def f_cn(t):
    # on [0,T); f(T)=0 (terminal jump of the deviation component)
    return 1.0 - beta * t / (beta * T + 1)

def g_cn(t):
    num = N * (beta * t + 1) * (N + 1) * np.exp(beta * c * T) \
          + 2 * N * np.exp(beta * c * t) - (N - 1)
    return 1.0 - num / D

def gdot_cn(t):
    num = N * beta * (N + 1) * np.exp(beta * c * T) \
          + 2 * N * beta * c * np.exp(beta * c * t)
    return -num / D

fdot = -beta / (beta * T + 1)          # f' (constant)
g0 = g_cn(0.0)

# equilibrium strategies X^i_t = f_t (x^i - xbar) + g_t xbar  on [0,T)
# initial blocks: a^i = X^i_0 - x^i = (f(0)-1)(x^i-xbar) + (g(0)-1)xbar = (g0-1)xbar
a_cn = (g0 - 1) * xbar * np.ones(N)
# terminal blocks: b^i = -X^i_{T-} = -[f(T-)(x^i-xbar) + g(T-) xbar]
gTm = g_cn(T)                            # should be 0
b_cn = -(f_cn(T) * (x - xbar) + gTm * xbar)

print("== CN closed-form ingredients ==")
print(f"g0 = {g0:.10f}   g(T-) = {gTm:.3e} (should be 0)")
print(f"a^i (common) = {a_cn[0]:.10f}")
print(f"b^i = {b_cn}")
print(f"sum b^i = {b_cn.sum():.3e} (should be 0)   [check C4a]")
print(f"b^i vs -(x^i-xbar)/(beta T+1): "
      f"{np.abs(b_cn + (x - xbar)/(beta*T+1)).max():.3e}  [check C2a]")

# ---------------------------------------------------------------- C1 mean-flow system
# My independent derivation (attempt1.md, Lemma 3):
#   u := I - N*Ybar,  u_t = u0 * exp(beta*c*t),   I + Ybar = kbar (const)
#   I_t = (N*kbar + u0*exp(beta*c*t)) / (N+1)
#   Xbar' = beta*(2 I - kbar) / (lambda*(N-1))
# boundary: I_0 = lambda*N*abar ;  Ybar_T = lambda*bbar = 0 ;  Xbar_{T-} = -bbar = 0
#   (iii') kbar = u0 * exp(beta*c*T)
#   (i')   N*kbar + u0 = (N+1)*lambda*N*abar
#   (ii')  xbar + abar + beta*[(N-1)*kbar*T + 2*u0*(exp(beta*c*T)-1)/(beta*c)] /
#                            (lambda*(N-1)*(N+1)) = 0
E = np.exp(beta * c * T)
# unknowns: (u0, kbar, abar)
A_sys = np.array([
    [E, -1.0, 0.0],                                        # (iii')
    [1.0, N, -(N + 1) * lam * N],                          # (i')
    [2 * beta * (E - 1) / (beta * c) / (lam * (N - 1) * (N + 1)),
     beta * (N - 1) * T / (lam * (N - 1) * (N + 1)),
     1.0],                                                 # (ii')
])
rhs = np.array([0.0, 0.0, -xbar])
u0_, kbar_, abar_ = np.linalg.solve(A_sys, rhs)
print("\n== C1: mean-flow pinning ==")
print(f"abar (my linear system)   = {abar_:.10f}")
print(f"abar = (g0-1)*xbar  (CN)  = {(g0-1)*xbar:.10f}")
print(f"difference                = {abs(abar_ - (g0-1)*xbar):.3e}")

# ---------------------------------------------------------------- C2 deviation velocity
tt = np.linspace(0.01, T - 0.01, 7)
dev_vel = fdot * (x[:, None] - xbar)          # \dot X^{i,dev}
target = beta * (b_cn - b_cn.mean())[:, None] * np.ones_like(tt)
print("\n== C2b: deviation velocity == max |f'(x^i-xbar) - beta*(b^i-bbar)| =",
      f"{np.abs(dev_vel - target).max():.3e}")

# ---------------------------------------------------------------- C3 interior constancy
# I_t = lambda [ e^{-beta t} * sum_j a^j + int_0^t e^{-beta(t-s)} sum_j v^j_s ds ]
# v^j_s = f'(s)(x^j-xbar) + g'(s) xbar ; sum_j v^j = N g'(s) xbar (deviations sum to 0)
from scipy.integrate import quad

def I_t(t):
    integrand = lambda s: np.exp(-beta * (t - s)) * N * gdot_cn(s) * xbar
    val, _ = quad(integrand, 0.0, t, limit=200)
    return lam * (np.exp(-beta * t) * a_cn.sum() + val)

def Y_i_t(t, i):
    vi = lambda s: fdot * (x[i] - xbar) + gdot_cn(s) * xbar
    integrand = lambda s: np.exp(-beta * (s - t)) * vi(s)
    val, _ = quad(integrand, t, T, limit=200)
    return lam * (val + np.exp(-beta * (T - t)) * b_cn[i])

print("\n== C3: interior constancy of I_t + Y^i_t ==")
for i in range(N):
    vals = np.array([I_t(t) + Y_i_t(t, i) for t in tt])
    print(f"player {i}: I+Y over t in (0,T): spread = {vals.max()-vals.min():.3e}"
          f"   (mean {vals.mean():+.8f})")

# also cross-check I_t against CN Corollary 4.8 closed form
def I_cn(t):
    num = lam * N * (N + 1) * (np.exp(beta * c * t) + N * np.exp(beta * c * T))
    den = N * ((beta * T + 1) * (N + 1) + 2) * np.exp(beta * c * T) - (N - 1)
    return -num / den * xbar

diffs = [abs(I_t(t) - I_cn(t)) for t in tt]
print(f"I_t (constructed) vs CN Cor 4.8 closed form: max diff = {max(diffs):.3e}")

# ---------------------------------------------------------------- C4 jump FOCs
th0_magic = lam * (N - 1) / 2
thT_magic = lam / 2
lhs0 = th0_magic * a_cn
rhs0 = (lam / 2) * (a_cn.sum() - a_cn)
lhsT = thT_magic * b_cn
rhsT = -(lam / 2) * (b_cn.sum() - b_cn)
print("\n== C4: jump FOCs at magic costs ==")
print(f"initial: max |theta0 a^i - (lam/2) sum_{{j!=i}} a^j| = "
      f"{np.abs(lhs0 - rhs0).max():.3e}")
print(f"terminal: max |thetaT b^i + (lam/2) sum_{{j!=i}} b^j| = "
      f"{np.abs(lhsT - rhsT).max():.3e}")

# ---------------------------------------------------------------- C5 Mode II knife-edge
# Full linear system for the mean part with general theta0 (thetaT enters the
# deviation part).  Mean part unknowns (u0, kbar, abar, bbar):
#   (iii'') kbar - u0*E = (N+1)*lam*bbar        [Ybar_T = lam*bbar]
#   (i'')   N*kbar + u0 = (N+1)*lam*N*abar
#   (ii'')  xbar + abar + Int = -bbar
#   (F0)    theta0*abar = (lam/2)*(N-1)*abar    -> (theta0 - lam(N-1)/2) abar = 0
#   (FT)    thetaT*bbar = -(lam/2)*(N-1)*bbar   -> (thetaT + lam(N-1)/2) bbar = 0
# For theta0 != magic: abar = 0 forced; system becomes overdetermined unless xbar=0.
def mean_system_residual(theta0, thetaT, xbar_val):
    # unknowns z = (u0, kbar, abar, bbar)
    A = np.array([
        [-E, 1.0, 0.0, -(N + 1) * lam],
        [1.0, N, -(N + 1) * lam * N, 0.0],
        [2 * beta * (E - 1) / (beta * c) / (lam * (N - 1) * (N + 1)),
         beta * (N - 1) * T / (lam * (N - 1) * (N + 1)), 1.0, 1.0],
        [0.0, 0.0, theta0 - lam * (N - 1) / 2, 0.0],
        [0.0, 0.0, 0.0, thetaT + lam * (N - 1) / 2],
    ])
    b = np.array([0.0, 0.0, -xbar_val, 0.0, 0.0])
    z, res, rank, _ = np.linalg.lstsq(A, b, rcond=None)
    r = A @ z - b
    return np.linalg.norm(r)

print("\n== C5: Mode II knife-edge (mean part), xbar =", f"{xbar:.4f} ==")
for th0 in [0.0, 0.5 * th0_magic, th0_magic, 2 * th0_magic]:
    r = mean_system_residual(th0, thT_magic, xbar)
    tag = "magic" if abs(th0 - th0_magic) < 1e-12 else "off  "
    print(f" theta0 = {th0:8.5f} ({tag}): lstsq residual = {r:.3e}"
          f"  -> {'solvable' if r < 1e-9 else 'INCONSISTENT'}")
r0 = mean_system_residual(0.5 * th0_magic, thT_magic, 0.0)
print(f" theta0 off-magic with xbar = 0: residual = {r0:.3e} -> solvable (trivial)")

# Deviation part with general thetaT: FOC (thetaT - lam/2) * (b^i - bbar) = 0
# vs flow-pinned b^i - bbar = -(x^i-xbar)/(beta T+1) != 0 for nonsymmetric x.
print("\n   deviation part: flow requires b^i-bbar =",
      -(x - xbar) / (beta * T + 1))
for thT in [0.0, thT_magic, 2 * thT_magic]:
    ok = abs(thT - thT_magic) < 1e-12 or np.allclose(x, xbar)
    print(f" thetaT = {thT:8.5f}: FOC (thetaT-lam/2)(b^i-bbar)=0 "
          f"{'holds (magic or symmetric x)' if ok else 'FAILS for nonsymmetric x'}")

# ---------------------------------------------------------------- C6 proportional cost
kappa = 0.05
a_foc = -2 * kappa / (lam * (N - 1))          # selling case, xbar > 0
xbar_star = 2 * kappa / (lam * (N - 1) * (1 - g0))
a_flow_at_star = (g0 - 1) * xbar_star
print("\n== C6: proportional block cost kappa|Delta| at t=0, kappa =", kappa, "==")
print(f"FOC-pinned common block  a_FOC  = {a_foc:.10f}")
print(f"knife-edge inventory     xbar*  = {xbar_star:.10f}")
print(f"flow-pinned block at xbar*      = {a_flow_at_star:.10f}")
print(f"difference                      = {abs(a_foc - a_flow_at_star):.3e}")
print(f"at any other xbar (e.g. 2*xbar*): flow gives {(g0-1)*2*xbar_star:.6f}"
      f" != {a_foc:.6f} -> no equilibrium")
