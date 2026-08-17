"""Attempt 16 -- the exact composed rate via the dual forward cascade.

Object (attempts 14/15, Proposition W.2'): the composed operator

  Phi_fwd o I_char : L^2(F_t1) -> L^2(F_t1),
  I_char : xi |-> (nu1, nu2)   (backward solve of the (Lambda_1,Lambda_2)
           verification system, terminal (xi, 0); m12 = -phi, m21 = -a V)
  Phi_fwd: (nu1,nu2) |-> e(t1)
           = int_0^t1 K(u) [ (b/2) V(u) nu1 dB_u - (theta b/2) nu2 du ],
           K(u) = e^{|kappa|(t1-u)}.

Attempt 15 proved  ||Phi o I||^2 <= C (1+intG) e^{intG + 2|k| t1}  (Theorem X.3,
squared rate Gbar + 2|k|) and measured (post verifier-1 bugfix) a composed norm
rate ~2.92-2.98 ~ |k| = 3 on the tree at n = 8-10, raising the conjecture that
the TRUE rate is exactly |k|.  This round:

  THEOREM Y.1 (dual cascade): the adjoint of I_char on a profile pair
  (h1, h2) in H^2 x H^2 is Y1(t1), where
      dY1 = (h1 + aV Y2) dB,   dY2 = (h2 + phi Y1) dB,   Y(0) = 0.
  THEOREM Y.2 (exact mean-channel norm): the functional
  xi |-> E[(Phi o I) xi] has norm (theta b/2) sqrt(P11(t1)) with
      P11' = a^2 V^2 P22,   P22' = K^2 + phi^2 P11,   P(0) = 0     (exact ODEs).
  THEOREMS Y.3/Y.4: the composed operator's true squared-norm rate is EXACTLY
      Xi* = |k| + sqrt(k^2 + (a theta)^2)      ("quadrature law"),
  strictly above 2|k| (the exact-|k| conjecture is FALSE) and strictly below
  X.3's Gbar + 2|k| (X.3 is not sharp).

Experiments:
  E1: exact P-ODE for the reference family; closed-form constant-coefficient
      sandwich bounds; local rate table -> (k + sqrt(k^2+(a th)^2))/2 = 3.3028.
  E2: validation of the dual cascade: (i) Monte-Carlo E[Y1(t1)^2] vs the ODE
      P11; (ii) the pairing E[xi Y1(t1)] = E int K nu2 du on the closed-form
      chaos-2 datum xi = B_t1^2 - t1 (both sides analytic, and MC).
  E3: tree cross-check (corrected a15 build_ops, copied verbatim): full ||C||
      and the discrete mean-channel norm at n = 6..12 vs the continuum
      (theta b/2) sqrt(P11): the tree's shortfall at coarse dt reproduces the
      "measured rate ~ 2.9-3.0" artifact and its resolution trend.
  E4: second family (a,b,theta) = (3,4,2): rate -> (4+sqrt(52))/2 = 5.6056,
      far from the exact-|k| conjecture's 4.0 (decisive discrimination).
  E5: cbar-sweep: the rate is independent of cbar (prefactor only).
  E6: certificate arithmetic: the sharp frontier fraction
      2|k| / (|k| + sqrt(k^2+(a th)^2)) = 0.9083 (reference), < 1 always.

All runs foreground; every number printed here is quoted in the note.
"""
import numpy as np
from numpy.linalg import svd

# ---------------------------------------------------------------- families
REF = dict(a=2.0, b=4.0, th=1.0)                      # reference (attempt 7)
V0_, ETA_, KW_ = 1e-2, 0.3, 1.4
CBAR_REF = -(2.0 / 4.0) * (1.0 / (V0_ * (1 - ETA_**2)) - 1.0)   # -54.445...
FAM2 = dict(a=3.0, b=4.0, th=2.0)                     # discriminating family


def kappa_abs(p):
    return abs(p['th'] * (p['th'] - p['b']))


def coeffs_exact(u, t1, p, cbar):
    """Exact frozen-flow coefficients at time u (tau = t1-u)."""
    a, b, th = p['a'], p['b'], p['th']
    k = kappa_abs(p)
    tau = t1 - u
    ek = np.exp(k * tau)
    absU = ek * abs(cbar) + (2 * a / k) * (ek - 1)
    rho = 1 + 0.5 * b * absU
    V = 1.0 / rho
    phi = a + th * (rho - 1)
    K = ek
    return V, phi, K


# ------------------------------------------------- E1: exact P-ODE + sandwich
def P11_exact(t1, p, cbar, nsteps=60000):
    """RK4 for P11' = a^2 V^2 P22, P22' = K^2 + phi^2 P11, P(0)=0 (exact)."""
    a = p['a']
    h = t1 / nsteps

    def f(u, P):
        V, phi, K = coeffs_exact(u, t1, p, cbar)
        return np.array([(a * V) ** 2 * P[1], K ** 2 + phi ** 2 * P[0]])

    P = np.zeros(2)
    u = 0.0
    for _ in range(nsteps):
        k1 = f(u, P)
        k2 = f(u + h / 2, P + h / 2 * k1)
        k3 = f(u + h / 2, P + h / 2 * k2)
        k4 = f(u + h, P + h * k3)
        P = P + (h / 6) * (k1 + 2 * k2 + 2 * k3 + k4)
        u += h
    return P[0]


def P11_const(t1, A, B, k):
    """Closed form for constant A = a^2V^2 e^{2k tau}, B = phi^2 e^{-2k tau}:
    P11(t1) = (A/(2 lam)) [ (e^{(lam+k)t1}-1)/(lam+k) - (1-e^{-(lam-k)t1})/(lam-k) ]."""
    lam = np.sqrt(k * k + A * B)
    return (A / (2 * lam)) * ((np.expm1((lam + k) * t1)) / (lam + k)
                              - (-np.expm1(-(lam - k) * t1)) / (lam - k))


def sandwich_consts(p, cbar):
    """A-,A+,B-,B+ for the constant-coefficient sandwich (|cbar| large)."""
    a, b, th = p['a'], p['b'], p['th']
    k = kappa_abs(p)
    Rinf = 0.5 * b * (abs(cbar) + 2 * a / k)
    r0 = a * b / k - 1.0                          # >0 for both families here
    Am, Ap = (a / Rinf) ** 2, (a / (Rinf - r0)) ** 2
    Bm = (th * Rinf - abs(a - th - th * r0)) ** 2
    Bp = (th * Rinf + abs(a - th)) ** 2
    return Am, Ap, Bm, Bp, Rinf, r0


print("=" * 78)
print("E1: exact mean-channel norm  (theta b/2) sqrt(P11(t1))  -- reference family")
p, cbar = REF, CBAR_REF
k = kappa_abs(p)
Ginf = p['a'] * p['th']
lam_inf = np.sqrt(k * k + Ginf ** 2)
print(f"    a={p['a']} b={p['b']} th={p['th']} |k|={k}  cbar={cbar:.4f}")
print(f"    G_inf = a*theta = {Ginf}   lam_inf = sqrt(k^2+G_inf^2) = {lam_inf:.6f}")
print(f"    predicted norm rate (k+lam_inf)/2 = {(k + lam_inf) / 2:.6f}")
print(f"    exact-|k| conjecture would be {k:.1f}; X.3 ceiling (Gbar/2+k) = "
      f"{p['a'] * max(p['a'], p['th']) / 2 + k:.1f}")
print("=" * 78)
Am, Ap, Bm, Bp, Rinf, r0 = sandwich_consts(p, cbar)
lam_m = np.sqrt(k * k + Am * Bm)
lam_p = np.sqrt(k * k + Ap * Bp)
print(f"    sandwich: A- = {Am:.6e}  A+ = {Ap:.6e}  B- = {Bm:.4f}  B+ = {Bp:.4f}")
print(f"    lam- = {lam_m:.6f}  lam+ = {lam_p:.6f}  "
      f"rate window [{(k + lam_m) / 2:.4f}, {(k + lam_p) / 2:.4f}]")
pref = 0.5 * p['th'] * p['b']
t_grid = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0]
vals = {}
print(f"    {'t1':>5} {'lower(A-,B-)':>14} {'exact ODE':>14} {'upper(A+,B+)':>14}"
      f" {'norm=pref*sqrt':>15} {'local rate':>11}")
for t1 in t_grid:
    lo = P11_const(t1, Am, Bm, k)
    ex = P11_exact(t1, p, cbar)
    hi = P11_const(t1, Ap, Bp, k)
    ok = "OK " if (lo <= ex * (1 + 1e-9) and ex <= hi * (1 + 1e-9)) else "VIOLATION"
    vals[t1] = pref * np.sqrt(ex)
    # local rate by symmetric difference
    d = 0.05
    r_loc = (np.log(P11_exact(t1 + d, p, cbar, 30000))
             - np.log(P11_exact(t1 - d, p, cbar, 30000))) / (4 * d)
    print(f"    {t1:5.2f} {lo:14.6e} {ex:14.6e} {hi:14.6e} {vals[t1]:15.6e}"
          f" {r_loc:11.6f}  {ok}")
ts = np.array([4.0, 5.0, 6.0])
ys = np.log([vals[t] for t in ts])
slope = np.polyfit(ts, ys, 1)[0]
print(f"    fitted norm rate over t1 in [4,6]: {slope:.6f}"
      f"   (predicted (k+lam_inf)/2 = {(k + lam_inf) / 2:.6f})")
print(f"    values at t1=1,2,3: {vals[1.0]:.4f}, {vals[2.0]:.4f}, {vals[3.0]:.4f}"
      "   (compare a15's corrected tree ||comp|| = 0.1309, 2.819, 55.40 at n=11)")

# --------------------------------------------- E2: MC + closed-form validation
print()
print("=" * 78)
print("E2: dual-cascade validation (t1 = 1.5, reference family)")
print("=" * 78)
t1 = 1.5
rng = np.random.default_rng(20260818)
npaths, nsteps = 200000, 7500
h = t1 / nsteps
Y1 = np.zeros(npaths)
Y2 = np.zeros(npaths)
B = np.zeros(npaths)
intK = 0.0                       # int_0^u K ds  (for the chaos-2 closed form)
EBY2_check = 0.0
for i in range(nsteps):
    u = i * h
    V, phi, K = coeffs_exact(u, t1, p, cbar)
    dW = rng.standard_normal(npaths) * np.sqrt(h)
    dY1 = (p['a'] * V) * Y2 * dW          # increments from the SAME-time values
    dY2 = (K + phi * Y1) * dW             # (sequential in-place update would add
    Y1 = Y1 + dY1                         #  a spurious a*V*phi*Y2*dW^2 ~ G h Y2
    Y2 = Y2 + dY2                         #  Ito-correction drift -- a real bug
    B = B + dW                            #  caught by this check's first run)
P11_ode = P11_exact(t1, p, cbar)
mc = np.mean(Y1 ** 2)
se = np.std(Y1 ** 2) / np.sqrt(npaths)
print(f"    E[Y1(t1)^2]: MC = {mc:.5f} +/- {se:.5f}   ODE P11 = {P11_ode:.5f}"
      f"   rel.diff = {abs(mc - P11_ode) / P11_ode:.3%}")
# chaos-2 pairing check: xi = B^2 - t1;  E[xi Y1] = int_0^t1 2aV(u) (int_0^u K) du
#                                        = ell(xi) = int_0^t1 K(u) 2a int_u^t1 V ds du
uu = np.linspace(0, t1, 20001)
Vv = np.array([coeffs_exact(u, t1, p, cbar)[0] for u in uu])
Kk = np.array([coeffs_exact(u, t1, p, cbar)[2] for u in uu])
cumK = np.concatenate([[0], np.cumsum(0.5 * (Kk[1:] + Kk[:-1]) * np.diff(uu))])
closed1 = np.trapezoid(2 * p['a'] * Vv * cumK, uu)          # E[xi Y1] route
tailV = np.trapezoid(Vv, uu) - np.concatenate(
    [[0], np.cumsum(0.5 * (Vv[1:] + Vv[:-1]) * np.diff(uu))])
closed2 = np.trapezoid(Kk * 2 * p['a'] * tailV, uu)          # ell(xi) route
xi = B ** 2 - t1
mc_pair = np.mean(xi * Y1)
se_pair = np.std(xi * Y1) / np.sqrt(npaths)
print(f"    chaos-2 pairing: closed form (E[xi Y1] route) = {closed1:.6f}")
print(f"                     closed form (ell(xi) route)  = {closed2:.6f}"
      f"   (equal by Fubini: rel.diff {abs(closed1 - closed2) / closed1:.2e})")
print(f"                     MC E[xi Y1] = {mc_pair:.5f} +/- {se_pair:.5f}"
      f"   rel.diff vs closed = {abs(mc_pair - closed1) / closed1:.3%}")

# --------------------------------- E3: tree cross-check (corrected a15 machinery)
print()
print("=" * 78)
print("E3: tree vs continuum -- the discretization shortfall that produced the")
print("    'measured rate ~ 2.9-3.0' reading  (reference family)")
print("=" * 78)
A_, B_, TH_ = REF['a'], REF['b'], REF['th']
KAP = TH_ * (TH_ - B_)
AK = abs(KAP)
CBAR = CBAR_REF


def coeffs(t, t1, cbar=CBAR):
    tau = t1 - t
    absU = np.exp(AK * tau) * abs(cbar) + (2 * A_ / AK) * (np.exp(AK * tau) - 1)
    rho = 1 + 0.5 * B_ * absU
    V = 1 / rho
    phi = A_ + TH_ * (rho - 1)
    w = phi * rho / A_
    G = A_ * phi * V
    K = np.exp(AK * tau)
    m12 = -phi
    m21 = -A_ * V
    return dict(rho=rho, V=V, phi=phi, w=w, G=G, K=K, m12=m12, m21=m21)


def build_ops(n, t1, cbar=CBAR):
    """Byte-identical copy of a15_composition.build_ops (post verifier-1 fix),
    minus the unused x_leaf second use; see a15_composition.py for the full
    provenance comments.  C = AF_w @ AI_w is the corrected composition."""
    dt = t1 / n
    sdt = np.sqrt(dt)
    m = 2 ** n
    I = np.eye(m)
    L1 = I.copy()
    L2 = np.zeros((m, m))
    nus = []
    for kk in range(n - 1, -1, -1):
        c = coeffs(kk * dt, t1, cbar)
        nu1 = (L1[1::2] - L1[0::2]) / (2 * sdt)
        nu2 = (L2[1::2] - L2[0::2]) / (2 * sdt)
        M1 = 0.5 * (L1[0::2] + L1[1::2])
        M2 = 0.5 * (L2[0::2] + L2[1::2])
        L1 = M1 - dt * c['m12'] * nu2
        L2 = M2 - dt * c['m21'] * nu1
        nus.append((kk, nu1, nu2))
    nus.reverse()
    blocks = []
    for (kk, nu1, nu2) in nus:
        wgt = np.sqrt(dt * 2.0 ** (-kk))
        blocks.append(wgt * nu1)
        blocks.append(wgt * nu2)
    AI_w_unnorm = np.vstack(blocks)
    AI_w = AI_w_unnorm * (2.0 ** (n / 2))
    nu_dims = [(kk, 2 ** kk) for (kk, _, _) in nus]
    total = sum(2 * d for (_, d) in nu_dims)
    AF = np.zeros((m, total))
    leaf_idx = np.arange(m)
    col = 0
    for (kk, d) in nu_dims:
        c = coeffs(kk * dt, t1, cbar)
        anc = leaf_idx >> (n - kk)
        step = (leaf_idx >> (n - kk - 1)) & 1
        sgn = 2.0 * step - 1.0
        g1 = c['K'] * 0.5 * B_ * c['V'] * sdt
        g2 = -c['K'] * 0.5 * TH_ * B_ * dt
        M1cols = np.zeros((m, d))
        M1cols[leaf_idx, anc] = g1 * sgn
        AF[:, col:col + d] = M1cols
        col += d
        M2cols = np.zeros((m, d))
        M2cols[leaf_idx, anc] = g2
        AF[:, col:col + d] = M2cols
        col += d
    colw = []
    for (kk, d) in nu_dims:
        colw += [np.sqrt(dt * 2.0 ** (-kk))] * (2 * d)
    colw = np.array(colw)
    AF_w = (AF / colw[None, :]) * (2.0 ** (-n / 2))
    C = AF_w @ AI_w
    return C


def comp_norm_power(C, iters=300, tol=1e-12, seed=0):
    """Largest singular value of C by power iteration on C^T C."""
    rng = np.random.default_rng(seed)
    v = rng.standard_normal(C.shape[1])
    v /= np.linalg.norm(v)
    s_old = 0.0
    for _ in range(iters):
        w = C.T @ (C @ v)
        s = np.linalg.norm(w) ** 0.5
        v = w / np.linalg.norm(w)
        if abs(s - s_old) < tol * max(s, 1.0):
            break
        s_old = s
    return s


print(f"    {'n':>3} {'t1':>5} {'||C|| (full)':>13} {'mean-chan (disc)':>17}"
      f" {'mean-chan (cont)':>17} {'disc/cont':>10}")
rows_e3 = {}
for t1 in (1.0, 2.0, 3.0):
    cont = vals[t1]
    for n in (6, 8, 10, 11, 12):
        if n == 12 and t1 == 1.0:
            continue                        # cheapest to skip; pattern clear
        C = build_ops(n, t1)
        m = 2 ** n
        if n <= 11:
            sC = svd(C, compute_uv=False)[0]
        else:
            sC = comp_norm_power(C)
        v = (np.ones(m) / m) @ C            # E[.] of the output, per unit leaf value
        ell_disc = np.linalg.norm(v) * np.sqrt(m)
        rows_e3[(n, t1)] = (sC, ell_disc)
        print(f"    {n:3d} {t1:5.2f} {sC:13.5e} {ell_disc:17.5e} {cont:17.5e}"
              f" {ell_disc / cont:10.4f}")
        del C
print("    reading: the DISCRETE mean channel (exactly solvable in the continuum)")
print("    falls short of its continuum value by the same growing factor that")
print("    depressed a15's measured composed rate; at fixed t1 it climbs toward")
print("    the continuum value as n grows.  Discrete-rate fits over t1 in {2,3}:")
for n in (8, 10, 11, 12):
    r_full = np.log(rows_e3[(n, 3.0)][0] / rows_e3[(n, 2.0)][0])
    r_mean = np.log(rows_e3[(n, 3.0)][1] / rows_e3[(n, 2.0)][1])
    print(f"      n={n:2d}: discrete full-norm rate {r_full:.4f}   "
          f"discrete mean-channel rate {r_mean:.4f}")
r_cont = np.log(vals[3.0] / vals[2.0])
print(f"      continuum mean-channel rate over the same window: {r_cont:.4f}"
      f"   (asymptotic {(k + lam_inf) / 2:.4f})")

# ------------------------------------------------------- E4: second family
print()
print("=" * 78)
print("E4: discriminating family (a,b,th) = (3,4,2), cbar = -50")
print("=" * 78)
p2, cbar2 = FAM2, -50.0
k2 = kappa_abs(p2)
G2 = p2['a'] * p2['th']
lam2 = np.sqrt(k2 * k2 + G2 ** 2)
pref2 = 0.5 * p2['th'] * p2['b']
print(f"    |k| = {k2}  G_inf = {G2}  predicted rate (k+lam)/2 = {(k2 + lam2) / 2:.6f}")
print(f"    exact-|k| conjecture would be {k2:.1f}; X.3 ceiling "
      f"{p2['a'] * max(p2['a'], p2['th']) / 2 + k2:.1f}")
vals2 = {}
for t1 in (2.0, 3.0, 4.0, 5.0, 6.0):
    ex = P11_exact(t1, p2, cbar2)
    vals2[t1] = pref2 * np.sqrt(ex)
    print(f"    t1={t1:4.1f}  norm = {vals2[t1]:.6e}")
ts = np.array([4.0, 5.0, 6.0])
ys = np.log([vals2[t] for t in ts])
print(f"    fitted rate over t1 in [4,6]: {np.polyfit(ts, ys, 1)[0]:.6f}"
      f"   (predicted {(k2 + lam2) / 2:.6f}; conjecture {k2:.1f} is excluded)")

# ------------------------------------------------------- E5: cbar-sweep
print()
print("=" * 78)
print("E5: cbar-independence of the rate (reference family)")
print("=" * 78)
for cb in (-5.0, CBAR_REF, -500.0):
    v4 = P11_exact(4.0, p, cb)
    v6 = P11_exact(6.0, p, cb)
    r = 0.5 * np.log(v6 / v4) / 2.0
    print(f"    cbar = {cb:9.3f}:  norm rate over [4,6] = {r:.6f}"
          f"   (predicted {(k + lam_inf) / 2:.6f})")

# ------------------------------------------------------- E6: certificate math
print()
print("=" * 78)
print("E6: certificate frontier calibration")
print("=" * 78)
Xi_star = k + lam_inf
print(f"    reference family: Xi* = |k| + sqrt(k^2+(a th)^2) = {Xi_star:.6f}")
print(f"    frontier fractions 2|k|/Xi:")
print(f"      M.3 (a13)            : {2 * k / 74:.4f}")
print(f"      M.3-tight            : {2 * k / 40:.4f}")
print(f"      W.3 (a14)            : {2 * k / 16:.4f}  (exact-numeric 0.4283)")
print(f"      X.3 (a15)            : {2 * k / 10:.4f}  (exact-numeric 0.7500)")
print(f"      sharp (this round)   : {2 * k / Xi_star:.4f}")
print(f"      exact-|k| conjecture would have given 1.0000 -- REFUTED")
print(f"    small-G expansion: Xi* = 2|k| + G^2/(2|k|) - G^4/(8|k|^3) + ... = "
      f"{2 * k + Ginf**2 / (2 * k) - Ginf**4 / (8 * k**3):.4f} vs exact {Xi_star:.4f}")
print(f"    family 2: sharp frontier 2|k|/Xi* = {2 * k2 / (k2 + lam2):.4f}")
print(f"    universal: 2|k|/(|k|+sqrt(k^2+(a th)^2)) < 1 for every admissible")
print(f"    family (a theta > 0): the norm-certificate program is short of the")
print(f"    blow-up horizon by the exact factor above.")
print()
print("done.")
