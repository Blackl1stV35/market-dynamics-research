"""Attempt 15 -- the kappa-round-trip: numerical norms of Phi_fwd, I_char, and
their composition on the non-recombining tree.

Objects (attempt 14, Proposition W.2'):
  I_char : L^2(F_t1) -> H^2 x H^2 , xi |-> (nu1, nu2)   (backward solve of the
           (Lambda_1,Lambda_2) verification system, S9 identities, terminal
           (xi, 0); equivalent to the Riemann (R+,R-) system)
  Phi_fwd: H^2 x H^2 -> L^2(F_t1), (nu1,nu2) |-> e(t1)
           = int_0^t1 K(u) [ (b/2) V(u) nu1 dB_u - (theta b / 2) nu2 du ],
           K(u) = e^{-kappa (t1-u)} = e^{|kappa|(t1-u)}
  T = Phi_fwd o I_char o (Wtilde(B_t1) . )

Experiments:
  N1: operator norms ||I_char||, ||Phi_fwd||, ||Phi_fwd o I_char|| vs t1
      (weighted SVD on the tree, n in {8, 10}); growth-rate fits; the
      interference deficit  r_I + r_F - r_comp.
  N2: alignment diagnostics at t1 = 1.57: overlap between Phi_fwd's top input
      direction and I_char's top output direction; Walsh-degree profile of the
      composition's top singular vector; chaos-1-restricted composed norm.
  N3: validation of Theorem X.2's weighted energy bound on random terminal data.
  N4: certificate arithmetic (Theorem X.3/X.4): closed-form and exact-E rates,
      certified t1 at omega = 0.02 / 0.2, frontier fractions; comparison table
      against M.3 / M.3-tight / W.3.
  N5: sigma_min(I - T) sweep through L* = 1.57 with the true U_F weight
      (cross-check that the W.2' operator form reproduces the rounds-9-13 dip).

All runs foreground; every number printed here is quoted in the note.
"""
import numpy as np
from numpy.linalg import svd

# ---------------------------------------------------------------- coefficients
A_, B_, TH_ = 2.0, 4.0, 1.0                    # a, b, theta  (reference family)
KAP = TH_ * (TH_ - B_)                          # -3
AK = abs(KAP)
V0_, ETA_, KW_ = 1e-2, 0.3, 1.4                 # v0, eta, k of the staged family
CBAR = -(2.0 / B_) * (1.0 / (V0_ * (1 - ETA_**2)) - 1.0)   # -54.445...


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


def UF(x):
    v0x = V0_ * (1 + ETA_ * np.cos(KW_ * x))
    return -(2.0 / B_) * (1.0 / v0x - 1.0)


# ------------------------------------------------------------- tree operators
def build_ops(n, t1, cbar=CBAR):
    """Dense weighted matrices:
       AI_w : leaf(2^n) -> nu-space(2*(2^n-1))   [weighted so ||.||_2 = op norm]
       AF_w : nu-space -> leaf
       Also returns unweighted composition C (leaf->leaf; uniform leaf weights
       cancel), leaf Brownian values x_leaf, and level bookkeeping."""
    dt = t1 / n
    sdt = np.sqrt(dt)
    m = 2 ** n
    I = np.eye(m)

    # backward solve: Lambda arrays start at leaves (level n)
    L1 = I.copy()                    # Lambda_1(t1) = xi (basis)
    L2 = np.zeros((m, m))
    nus = []                         # per level k = n-1 .. 0: (nu1, nu2) arrays (2^k, m)
    for k in range(n - 1, -1, -1):
        c = coeffs(k * dt, t1, cbar)
        nu1 = (L1[1::2] - L1[0::2]) / (2 * sdt)
        nu2 = (L2[1::2] - L2[0::2]) / (2 * sdt)
        M1 = 0.5 * (L1[0::2] + L1[1::2])
        M2 = 0.5 * (L2[0::2] + L2[1::2])
        L1 = M1 - dt * c['m12'] * nu2
        L2 = M2 - dt * c['m21'] * nu1
        nus.append((k, nu1, nu2))
    nus.reverse()                    # levels 0..n-1

    # stack nu-space with weights sqrt(dt * 2^-k) so ||stack||_2^2 = H^2-norm^2
    blocks = []
    for (k, nu1, nu2) in nus:
        wgt = np.sqrt(dt * 2.0 ** (-k))
        blocks.append(wgt * nu1)
        blocks.append(wgt * nu2)
    AI_w_unnorm = np.vstack(blocks)              # nu-dim x m, input unweighted
    # input weight: ||xi||^2 = 2^-n |x|^2 -> multiply by 2^{n/2}
    AI_w = AI_w_unnorm * (2.0 ** (n / 2))

    # forward map as a dense matrix on the stacked *unweighted* nu-space:
    # e-level arrays; build by propagating the identity on each block.
    # Simpler: forward-propagate the full nu collection produced by any input;
    # to get the matrix, apply forward map to the nus of the basis (already
    # have them: composition), and separately assemble AF on the stacked basis.
    # Assemble AF column-block-wise: contribution of nu_i(k) node j.
    nu_dims = [(k, 2 ** k) for (k, _, _) in nus]
    total = sum(2 * d for (_, d) in nu_dims)
    AF = np.zeros((m, total))
    # forward recursion structure: e_{k+1}(child) = e_k(par)
    #   + K(t_k) [ (b/2) V(t_k) nu1(par) (+/- sdt) - (theta b/2) nu2(par) dt ]
    # so the contribution of a level-k parent node j to leaf L is:
    #   nu1: K (b/2) V * (sign of step k+1 on the path) * sdt   if path passes j
    #   nu2: -K (theta b/2) dt                                   if path passes j
    # leaf index bits: leaf index in {0..2^n-1}, path node at level k = leaf >> (n-k)
    leaf_idx = np.arange(m)
    col = 0
    for (k, d) in nu_dims:
        c = coeffs(k * dt, t1, cbar)
        anc = leaf_idx >> (n - k)                  # ancestor node at level k
        step = (leaf_idx >> (n - k - 1)) & 1       # step k->k+1: 0 down, 1 up
        sgn = 2.0 * step - 1.0
        g1 = c['K'] * 0.5 * B_ * c['V'] * sdt
        g2 = -c['K'] * 0.5 * TH_ * B_ * dt
        # nu1 block: column j gets entries g1*sgn at leaves with anc == j
        M1cols = np.zeros((m, d))
        M1cols[leaf_idx, anc] = g1 * sgn
        AF[:, col:col + d] = M1cols
        col += d
        M2cols = np.zeros((m, d))
        M2cols[leaf_idx, anc] = g2
        AF[:, col:col + d] = M2cols
        col += d
    # weighted AF: input nu-space weighted (divide columns by sqrt(dt 2^-k)),
    # output leaf weighted (multiply rows by 2^{-n/2})
    colw = np.concatenate([np.full(2 * d, np.sqrt(dt * 2.0 ** (-k)))
                           for (k, d) in nu_dims])
    # careful: block order is nu1 then nu2 per level, each of size d
    colw = []
    for (k, d) in nu_dims:
        colw += [np.sqrt(dt * 2.0 ** (-k))] * (2 * d)
    colw = np.array(colw)
    AF_w = (AF / colw[None, :]) * (2.0 ** (-n / 2))

    # composition on leaves (uniform leaf weights cancel):
    # VERIFIER FIX (attempt15_verification1.md Sec. 3): the previous line here
    # was `C = AF @ AI_w_unnorm`, with the comment "both unweighted; correct
    # since AF acts on unweighted nu values and AI_w_unnorm produces them" --
    # that comment is false: AI_w_unnorm's blocks are `wgt * nu` (WEIGHTED,
    # wgt = sqrt(dt * 2**-k)), not raw nu, while AF's coefficients are
    # calibrated for RAW nu input. So `AF @ AI_w_unnorm` silently introduced an
    # extra factor of wgt(level) at every level's contribution -- confirmed by
    # an independent from-scratch forward simulation of e(t1) for random xi,
    # which matched AF @ (RAW nu stack) to 1e-17 but disagreed with the old
    # `AF @ AI_w_unnorm` by O(1) (tens of percent of the signal). The correct
    # composition, using the two already-separately-verified-correct properly
    # normalized operators, is simply AF_w @ AI_w (the internal 2**{+-n/2}
    # normalization factors cancel exactly, matching the old comment's stated
    # *intent*, just not its old implementation):
    C = AF_w @ AI_w                 # leaf -> leaf, both unweighted (verified)
    x_leaf = sdt * np.cumsum(2 * ((leaf_idx[:, None] >> (n - 1 - np.arange(n))) & 1) - 1, axis=1)[:, -1]
    return AI_w, AF_w, C, x_leaf


def top_singular(Mat):
    U, s, Vt = svd(Mat, full_matrices=False)
    return s[0], U[:, 0], Vt[0]


# ------------------------------------------------------------------------- N1
print("=" * 78)
print("N1: operator norms vs t1  (reference constants a=2,b=4,theta=1,|k|=3,")
print(f"    cbar = {CBAR:.4f})")
print("=" * 78)
t1_grid = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
results = {}
for n in (8, 10):
    rows = []
    for t1 in t1_grid:
        AI_w, AF_w, C, _ = build_ops(n, t1)
        sI = svd(AI_w, compute_uv=False)[0]
        sF = svd(AF_w, compute_uv=False)[0]
        sC = svd(C, compute_uv=False)[0]
        rows.append((t1, sI, sF, sC))
        print(f"  n={n} t1={t1:4.2f}  ||I_char||={sI:12.5e}  ||Phi_fwd||={sF:12.5e}"
              f"  ||comp||={sC:12.5e}  prod/comp={sI*sF/sC:9.3e}")
    results[n] = rows

print()
print("growth-rate fits (log-slope over t1 in [1.5, 3.0]):")
for n in (8, 10):
    rows = results[n]
    ts = np.array([r[0] for r in rows])
    sel = ts >= 1.49
    for name, idx in (("r_I  (||I_char||)", 1), ("r_F  (||Phi_fwd||)", 2),
                      ("r_comp (||comp||)", 3)):
        y = np.log([r[idx] for r in rows])
        sl = np.polyfit(ts[sel], np.array(y)[sel], 1)[0]
        print(f"  n={n}  {name}: {sl:7.4f}")
    yI = np.log([r[1] for r in rows]); yF = np.log([r[2] for r in rows])
    yC = np.log([r[3] for r in rows])
    rI = np.polyfit(ts[sel], np.array(yI)[sel], 1)[0]
    rF = np.polyfit(ts[sel], np.array(yF)[sel], 1)[0]
    rC = np.polyfit(ts[sel], np.array(yC)[sel], 1)[0]
    print(f"  n={n}  deficit r_I + r_F - r_comp = {rI + rF - rC:7.4f}")
print()
print("theory rates: X.3 bound r_comp <= (intG/t1 + 2|k|)/2 ~= (2.00+6)/2 = 4.00")
print("  product-of-certified-norms (W.3a x M.3c): (2.00 + 12)/2 = 7.00")
print("  pure-tilt lower bound (xi = char. martingale, gamma=0 model): ~1.00")

# ------------------------------------------------------------------------- N2
print()
print("=" * 78)
print("N2: alignment diagnostics at t1 = 1.57 (n = 10)")
print("=" * 78)
n, t1 = 10, 1.57
AI_w, AF_w, C, x_leaf = build_ops(n, t1)
sI, uI_out, vI_in = top_singular(AI_w)     # uI_out: top output dir (nu-space, weighted)
sF, uF_out, vF_in = top_singular(AF_w)     # vF_in: top input dir (nu-space, weighted)
sC, uC_out, vC_in = top_singular(C)
overlap = abs(np.dot(uI_out, vF_in))
print(f"  ||I_char|| = {sI:.5e}  ||Phi_fwd|| = {sF:.5e}  ||comp|| = {sC:.5e}")
print(f"  product/comp = {sI * sF / sC:.4e}")
print(f"  |<top-output(I_char), top-input(Phi_fwd)>| = {overlap:.4e}")

# Walsh-degree profile of the composition's top input singular vector
def fwht(a):
    a = a.copy()
    h = 1
    while h < len(a):
        for i in range(0, len(a), h * 2):
            x = a[i:i + h].copy(); y = a[i + h:i + 2 * h].copy()
            a[i:i + h] = x + y; a[i + h:i + 2 * h] = x - y
        h *= 2
    return a / np.sqrt(len(a))

def walsh_profile(vec, n):
    coef = fwht(vec)
    deg = np.array([bin(i).count('1') for i in range(len(vec))])
    prof = np.zeros(n + 1)
    for d in range(n + 1):
        prof[d] = np.sum(coef[deg == d] ** 2)
    return prof / prof.sum()

profC_in = walsh_profile(vC_in, n)
profC_out = walsh_profile(uC_out, n)
print("  Walsh-degree profile of comp's top INPUT vector (deg 0..4): "
      + " ".join(f"{p:.3e}" for p in profC_in[:5]))
print("  Walsh-degree profile of comp's top OUTPUT vector (deg 0..4): "
      + " ".join(f"{p:.3e}" for p in profC_out[:5]))

# chaos-1-restricted composed norm: inputs = single-step Walsh functions
m = 2 ** n
chi = np.zeros((m, n))
leaf_idx = np.arange(m)
for i in range(n):
    chi[:, i] = 2.0 * ((leaf_idx >> (n - 1 - i)) & 1) - 1.0
Cchi = C @ chi                       # images of the n degree-1 basis vectors
# leaf L2 norms are uniform-weighted; basis chi_i orthonormal in L2(leaf)*2^{n/2}...
# chi columns have |chi_i|^2 = m -> L2 norm 1. Images' Gram:
Gram = (Cchi.T @ Cchi) / m
s1 = np.sqrt(np.max(np.linalg.eigvalsh(Gram)))
print(f"  composed norm restricted to chaos-1 inputs: {s1:.5e}"
      f"  (full: {sC:.5e}, ratio {s1 / sC:.3f})")

# ------------------------------------------------------------------------- N3
print()
print("=" * 78)
print("N3: Theorem X.2 weighted energy bound on random terminal data")
print("=" * 78)
rng = np.random.default_rng(20260818)
n, t1 = 10, 1.57
dt = t1 / n
u_grid = np.arange(n) * dt
cf = [coeffs(k * dt, t1) for k in range(n)]
# g(u) = G + |w'/w| via dense closed-form gradient
uu = np.linspace(0, t1, 2001)
ff = coeffs(uu, t1)
lw = np.log(ff['w'])
absgrad = np.abs(np.gradient(lw, uu))
g_dense = ff['G'] + absgrad
intG_dense = np.trapezoid(ff['G'], uu)
Psi_at = lambda t: np.exp(-np.trapezoid(g_dense[uu >= t - 1e-12],
                                        uu[uu >= t - 1e-12]))
worst = 0.0
for trial in range(20):
    xi = rng.standard_normal(2 ** n)
    # backward solve for this xi
    sdt = np.sqrt(dt)
    L1 = xi.copy(); L2 = np.zeros_like(xi)
    lhs = 0.0
    per_level = []
    for k in range(n - 1, -1, -1):
        c = cf[k]
        nu1 = (L1[1::2] - L1[0::2]) / (2 * sdt)
        nu2 = (L2[1::2] - L2[0::2]) / (2 * sdt)
        M1 = 0.5 * (L1[0::2] + L1[1::2]); M2 = 0.5 * (L2[0::2] + L2[1::2])
        L1 = M1 - dt * c['m12'] * nu2
        L2 = M2 - dt * c['m21'] * nu1
        mu = np.sqrt(c['w'])
        Ip = nu1 + mu * nu2; Im = nu1 - mu * nu2
        EI2 = np.mean(Ip ** 2 + Im ** 2)       # uniform node weights = E
        per_level.append((k, EI2))
    for (k, EI2) in per_level:
        lhs += dt * Psi_at(k * dt) * EI2
    Exi2 = np.mean(xi ** 2)
    rhs = 4 * (1 + intG_dense) * Exi2
    worst = max(worst, lhs / rhs)
print(f"  20 random xi draws (n=10, t1=1.57): max LHS/RHS = {worst:.4f}  "
      f"(bound requires <= 1)")

# ------------------------------------------------------------------------- N4
print()
print("=" * 78)
print("N4: certificate arithmetic (Theorem X.3/X.4)")
print("=" * 78)
Gbar = A_ * max(A_, TH_)
C_comp = B_ ** 2 * (max(A_, TH_) / A_ + TH_ ** 2 / (2 * AK))
print(f"  C_comp = b^2 (max(a,th)/a + th^2/(2|k|)) = {C_comp:.4f}")
print(f"  closed-form rate Xi_comp = Gbar + 2|k| = {Gbar + 2 * AK:.1f}"
      f"   (W.3: Gbar + 4|k| = {Gbar + 4 * AK:.1f}; M.3: 74; M.3-tight: 40)")
print(f"  frontier fractions 2|k|/Xi: comp {2 * AK / (Gbar + 2 * AK):.4f}"
      f"  (W.3 {2 * AK / (Gbar + 4 * AK):.4f}, tight {2 * AK / 40:.4f},"
      f" M.3 {2 * AK / 74:.4f})")


def intG_of(t1):
    uu = np.linspace(0, t1, 4001)
    return np.trapezoid(coeffs(uu, t1)['G'], uu)


def cert_lhs(omega, t1):
    iG = intG_of(t1)
    return omega ** 2 * C_comp * (1 + iG) * np.exp(iG + 2 * AK * t1)


for omega in (0.02, 0.2):
    lo, hi = 1e-6, 5.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if cert_lhs(omega, mid) < 1:
            lo = mid
        else:
            hi = mid
    print(f"  certified t1 at omega={omega}: {lo:.4f}"
          f"   (W.3 exact-Eg: {'0.261' if omega == 0.02 else '0 (ceiling)'} ;"
          f" M.3: {'0.0737' if omega == 0.02 else '0.0115'})")
print(f"  small-t1 omega ceiling: 1/sqrt(C_comp) = {1 / np.sqrt(C_comp):.4f}"
      f"  (W.3: 1/sqrt(8x...) ~ 0.125; M.3: 0.306)")
iG_ref = intG_of(1.57)
lhs_ref = cert_lhs(2 * ETA_ / (B_ * V0_ * (1 - ETA_ ** 2)), 1.57)
print(f"  beyond-tau* reference point (t1=1.57, omega=16.484):"
      f" log10 LHS = {np.log10(lhs_ref):.2f}  (fails, as required)")
exact_rate = iG_ref / 1.57 + 2 * AK
print(f"  exact-numeric rate at reference: intG/t1 + 2|k| = {exact_rate:.3f}"
      f"  -> frontier {2 * AK / exact_rate:.4f}")

# ------------------------------------------------------------------------ N1b
print()
print("=" * 78)
print("N1b: n = 11 spot checks (grid-convergence of the measured rates)")
print("=" * 78)
for t1 in (1.0, 2.0, 3.0):
    AI_w, AF_w, C, _ = build_ops(11, t1)
    sI = svd(AI_w, compute_uv=False)[0]
    sF = svd(AF_w, compute_uv=False)[0]
    sC = svd(C, compute_uv=False)[0]
    print(f"  n=11 t1={t1:4.2f}  ||I_char||={sI:12.5e}  ||Phi_fwd||={sF:12.5e}"
          f"  ||comp||={sC:12.5e}")
ts_ = np.array([1.0, 2.0, 3.0])

# ------------------------------------------------------------------------ N2b
print()
print("=" * 78)
print("N2b: parity of the extremal directions (t1 = 1.57, n = 10)")
print("=" * 78)
n, t1 = 10, 1.57
AI_w, AF_w, C, x_leaf = build_ops(n, t1)
sI, uI_out, vI_in = top_singular(AI_w)
sF, uF_out, vF_in = top_singular(AF_w)


def nu_space_parity(vec, n):
    """Split a stacked nu-space vector into even/odd Walsh-degree mass."""
    even = odd = 0.0
    pos = 0
    for k in range(n):
        d = 2 ** k
        for blk in range(2):                    # nu1 then nu2 blocks
            seg = vec[pos:pos + d]
            pos += d
            if k == 0:
                even += seg[0] ** 2             # single node: degree 0
                continue
            coef = fwht(seg)
            deg = np.array([bin(i).count('1') for i in range(d)])
            even += np.sum(coef[deg % 2 == 0] ** 2)
            odd += np.sum(coef[deg % 2 == 1] ** 2)
    return even, odd


eI, oI = nu_space_parity(uI_out, n)
eF, oF = nu_space_parity(vF_in, n)
print(f"  I_char top OUTPUT: even-degree mass {eI:.4e}, odd {oI:.4e}")
print(f"  Phi_fwd top INPUT: even-degree mass {eF:.4e}, odd {oF:.4e}")
print("  (opposite parity sectors -> the exact-zero overlap in N2 is a symmetry")
print("   fact; the quantitative disjointness statement is the prod/comp growth)")
# even-sector-restricted alignment: project I_char's output onto Phi_fwd's
# preferred deterministic nu2-profile (K(u) on each level, degree 0)
pos = 0
det_profile = np.zeros_like(vF_in)
dt = t1 / n
for k in range(n):
    d = 2 ** k
    c = coeffs(k * dt, t1)
    det_profile[pos + d:pos + 2 * d] = -c['K'] / np.sqrt(d)   # nu2 block, det.
    pos += 2 * d
det_profile /= np.linalg.norm(det_profile)
print(f"  |<Phi_fwd top input, deterministic-K nu2 profile>| = "
      f"{abs(np.dot(vF_in, det_profile)):.4f}   (near 1 = drift-channel extremal)")
print(f"  |<I_char top output, deterministic-K nu2 profile>| = "
      f"{abs(np.dot(uI_out, det_profile)):.2e}")

# ------------------------------------------------------------------------ N2c
print()
print("=" * 78)
print("N2c: the twisted-parity lemma (Lemma X.5) -- exact vanishing on the odd")
print("     sector, aV-suppression on the even sector (t1 = 1.57, n = 10)")
print("=" * 78)
n, t1 = 10, 1.57
dt = t1 / n
sdt = np.sqrt(dt)
m = 2 ** n
leaf_idx = np.arange(m)
flip = (~leaf_idx) & (m - 1)          # global sign flip of the driver


def apply_Ichar_levels(xi):
    L1 = xi.copy()
    L2 = np.zeros_like(xi)
    out = []
    for k in range(n - 1, -1, -1):
        c = coeffs(k * dt, t1)
        nu1 = (L1[1::2] - L1[0::2]) / (2 * sdt)
        nu2 = (L2[1::2] - L2[0::2]) / (2 * sdt)
        M1 = 0.5 * (L1[0::2] + L1[1::2])
        M2 = 0.5 * (L2[0::2] + L2[1::2])
        L1 = M1 - dt * c['m12'] * nu2
        L2 = M2 - dt * c['m21'] * nu1
        out.append((k, nu1, nu2))
    return out


def ell_det(xi):
    """<I_char[xi], deterministic-K nu2 profile> -- the drift-channel
    deterministic component (Phi_fwd's exponential direction)."""
    s = 0.0
    for (k, nu1, nu2) in apply_Ichar_levels(xi):
        s += dt * coeffs(k * dt, t1)['K'] * np.mean(nu2)
    return s


rng2 = np.random.default_rng(11)
for trial in range(3):
    f = rng2.standard_normal(m)
    xi_e = f + f[flip]
    xi_o = f - f[flip]
    e_nu2_odd = max(abs(np.mean(nu2))
                    for (_, _, nu2) in apply_Ichar_levels(xi_o))
    e_nu1_even = max(abs(np.mean(nu1))
                     for (_, nu1, _) in apply_Ichar_levels(xi_e))
    print(f"  trial {trial}: ell_det(even xi) = {ell_det(xi_e):10.3e}   "
          f"ell_det(odd xi) = {ell_det(xi_o):10.3e}")
    print(f"           max_k |E[nu2]| (odd xi)  = {e_nu2_odd:10.3e}   "
          f"max_k |E[nu1]| (even xi) = {e_nu1_even:10.3e}   (both exact zeros)")
print(f"  even-sector suppression scale: a*V(t1) = a/rho(t1) = "
      f"{A_ / (1 - 0.5 * B_ * CBAR):.4e}")

# ------------------------------------------------------------------------- N5
print()
print("=" * 78)
print("N5: sigma_min(I - T) sweep with the true U_F weight (dip cross-check)")
print("=" * 78)
for n in (8, 10):
    for t1 in (1.0, 1.3, 1.57, 1.8, 2.0):
        AI_w, AF_w, C, x_leaf = build_ops(n, t1)
        Wt = UF(x_leaf) - CBAR
        T = C * Wt[None, :]
        smin = svd(np.eye(2 ** n) - T, compute_uv=False)[-1]
        print(f"  n={n} t1={t1:4.2f}  sigma_min(I-T) = {smin:.5e}")
print()
print("done.")
