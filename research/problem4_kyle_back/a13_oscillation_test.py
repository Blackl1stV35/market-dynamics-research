"""
Attempt 13 -- oscillation-vs-size decomposition of the stage-1 boundary weight
(see notes/problem4_kyle_back_uniqueness/attempt13_divisible_energy.md, Sections 3-6).

Theorem M.2 proves: for a CONSTANT boundary weight c <= 0 of ANY size, the stage-1
kernel is trivial at EVERY duration (terminal-matched frozen field + verification).
Theorem M.3 proves rigidity under an explicit smallness of the weight's OSCILLATION.
The structural claim behind both: the entire beyond-tau* difficulty of the
R.1-reduced problem lives in the boundary weight's oscillation, not its size.

This script tests that claim discretely, reusing attempt 9's adversarially-verified
tree machinery (PathTree; the build_M discretisation pattern) with the boundary
weight generalised from U_F(x) = -(2/b)(1/V0(x)-1) to an arbitrary callable W(x):

  N0: harness consistency -- W = U_F reproduces a9_kernel_test's build_M exactly.
  N1: constant weights W = cbar, cbar in {-0.5, -5, -49.5, -500}: sigma_min must
      show the smooth, dip-free control behaviour at every size (M.2's shadow).
  N2: fixed mean cbar = -49.5 (the reference family's mean weight), oscillation
      omega in {0, 1, 4, 16.48}: the L* dip must switch on with omega.
      (omega = 16.48 is the reference family's own half-oscillation; the exact
      U_F profile is run alongside as comparison.)
  N3: fixed oscillation omega = 4, mean cbar in {-5, -49.5, -500}: how much of
      the dip tracks the mean at fixed oscillation? (exploratory measurement).
  N4: arithmetic evaluation of Theorem M.3's closure condition
      2 omega^2 C_e exp(2 mbar^2 t1) < 1  on sample (t1, omega, cbar):
      the reference family's margin, and the largest t1 the condition certifies.
"""
import numpy as np
import time
from a9_kernel_test import PathTree, frozen_field

np.seterr(over='ignore', invalid='ignore', divide='ignore')


# ------------------------------------------------- general-weight tree operator
def leaf_step_w(e_parent, x_up, x_down, b, kappa, dt, Wf):
    """a9_kernel_test.leaf_step with the boundary weight an arbitrary callable."""
    WF_up = Wf(x_up)
    WF_dn = Wf(x_down)
    mu = e_parent * (1.0 - kappa * dt)
    dU = WF_up - WF_dn
    sU = WF_up + WF_dn
    b2 = 0.5 * b
    denom = 1.0 - b2 * sU / 2.0
    dd = dU * mu / (2.0 * np.sqrt(dt) * denom)
    e_up = mu + b2 * dd * np.sqrt(dt)
    e_dn = mu - b2 * dd * np.sqrt(dt)
    return e_up, e_dn, WF_up * e_up, WF_dn * e_dn


def build_M_w(tree, a, b, theta, Wf, batch=64):
    """a9_kernel_test.build_M, byte-for-byte in structure, with frozen_field
    replaced by the callable Wf(x). Wf == U_F reproduces the original (N0)."""
    n = tree.n
    dt, sq = tree.dt, tree.sq
    kappa = theta * (theta - b)
    sizes = [2 ** kk for kk in range(n)]
    offsets = np.cumsum([0] + sizes)
    ntot = offsets[-1]
    dim = 2 * ntot

    def apply(xvec_batch):
        m = xvec_batch.shape[1]
        dY = [None] * n
        sY = [None] * n
        for kk in range(n):
            lo, hi = offsets[kk], offsets[kk + 1]
            dY[kk] = xvec_batch[lo:hi, :]
            sY[kk] = xvec_batch[ntot + lo: ntot + hi, :]
        e = [None] * n
        e[0] = np.zeros((1, m))
        dd = [None] * n
        ss = [None] * n
        for kk in range(n - 1):
            dd[kk] = tree.cond_z(dY[kk + 1])
            ss[kk] = tree.cond_z(sY[kk + 1])
            down = e[kk] * (1.0 - kappa * dt) - 0.5 * theta * b * ss[kk] * dt - 0.5 * b * dd[kk] * sq
            up = e[kk] * (1.0 - kappa * dt) - 0.5 * theta * b * ss[kk] * dt + 0.5 * b * dd[kk] * sq
            nxt = np.empty((2 ** (kk + 1), m))
            nxt[0::2, :], nxt[1::2, :] = down, up
            e[kk + 1] = nxt
        x_leaf = tree.B[n]
        x_down, x_up = tree.up(x_leaf)
        e_up, e_dn, dYn_up, dYn_dn = leaf_step_w(
            e[n - 1], x_up[:, None], x_down[:, None], b, kappa, dt, Wf)
        dd[n - 1] = (dYn_up - dYn_dn) / (2.0 * sq)
        ss[n - 1] = np.zeros_like(dd[n - 1])
        dYn_mean = 0.5 * (dYn_up + dYn_dn)
        res_dY = [None] * n
        res_sY = [None] * n
        for kk in range(n - 1):
            res_dY[kk] = dY[kk] - tree.cond_mean(dY[kk + 1]) - a * (ss[kk] - 2.0 * e[kk]) * dt
            res_sY[kk] = sY[kk] - tree.cond_mean(sY[kk + 1]) - a * dd[kk] * dt
        res_dY[n - 1] = dY[n - 1] - dYn_mean - a * (ss[n - 1] - 2.0 * e[n - 1]) * dt
        res_sY[n - 1] = sY[n - 1] - np.zeros_like(dYn_mean) - a * dd[n - 1] * dt
        out = np.empty((dim, m))
        for kk in range(n):
            lo, hi = offsets[kk], offsets[kk + 1]
            out[lo:hi, :] = res_dY[kk]
            out[ntot + lo: ntot + hi, :] = res_sY[kk]
        return out

    M = np.empty((dim, dim))
    I = np.eye(dim)
    for start in range(0, dim, batch):
        end = min(start + batch, dim)
        M[:, start:end] = apply(I[:, start:end])
    return M, dim


def smin_w(a, b, theta, Wf, L, n):
    tree = PathTree(L, n)
    M, dim = build_M_w(tree, a, b, theta, Wf)
    return np.linalg.svd(M, compute_uv=False)[-1], dim


# ---------------------------------------------------------------------- driver
def main():
    a, b, theta = 2.0, 4.0, 1.0
    kwn = 1.4
    v0, eta = 1e-2, 0.30
    kappa = theta * (theta - b)

    def UF_exact(x):
        return frozen_field(x, v0, eta, kwn, b)[0]

    # exact mean/half-oscillation of the reference U_F
    A_ = 1.0 / (v0 * (1.0 - eta))
    B_ = 1.0 / (v0 * (1.0 + eta))
    cbar_ref = -(2.0 / b) * (0.5 * (A_ + B_) - 1.0)
    omega_ref = (1.0 / b) * (A_ - B_)
    print(f'reference family: cbar = {cbar_ref:.4f}, omega = {omega_ref:.4f}')

    print()
    print('N0: harness consistency (Wf = exact U_F vs a9_kernel_test.build_M)')
    from a9_kernel_test import build_M as build_M_a9
    for (n, L) in [(6, 1.0), (8, 1.57)]:
        tree = PathTree(L, n)
        M1, _ = build_M_a9(tree, a, b, theta, v0, eta, kwn)
        M2, _ = build_M_w(tree, a, b, theta, UF_exact)
        print(f'  n={n} L={L}: max|M_a9 - M_w| = {np.max(np.abs(M1 - M2)):.3e}')

    print()
    print('N1: CONSTANT weights (omega = 0), sigma_min across L, n  (Theorem M.2 shadow)')
    Ls = [0.5, 1.0, 1.57, 2.0, 3.0]
    for cbar in [-0.5, -5.0, -49.5, -500.0]:
        for n in (6, 8):
            row = []
            for L in Ls:
                sm, _ = smin_w(a, b, theta, (lambda x, c=cbar: c * np.ones_like(np.asarray(x, dtype=float))), L, n)
                row.append(sm)
            print(f'  cbar={cbar:>7.1f} n={n}: ' + '  '.join(f'{s:.3e}' for s in row))
    print(f'  (L grid: {Ls})')

    print()
    print('N2: fixed mean cbar = -49.5, oscillation sweep (the dip switches on with omega)')
    Ls2 = [1.0, 1.3, 1.45, 1.57, 1.75, 2.0]
    for om in [0.0, 1.0, 4.0, omega_ref]:
        for n in (6, 8):
            row = []
            for L in Ls2:
                Wf = (lambda x, c=-49.5, o=om: c + o * np.cos(kwn * np.asarray(x, dtype=float)))
                sm, _ = smin_w(a, b, theta, Wf, L, n)
                row.append(sm)
            print(f'  omega={om:>7.3f} n={n}: ' + '  '.join(f'{s:.3e}' for s in row))
    for n in (6, 8):
        row = []
        for L in Ls2:
            sm, _ = smin_w(a, b, theta, UF_exact, L, n)
            row.append(sm)
        print(f'  exact U_F   n={n}: ' + '  '.join(f'{s:.3e}' for s in row))
    print(f'  (L grid: {Ls2})')

    print()
    print('N3: fixed oscillation omega = 4, mean sweep (how much tracks the mean?)')
    for cbar in [-5.0, -49.5, -500.0]:
        for n in (6, 8):
            row = []
            for L in Ls2:
                Wf = (lambda x, c=cbar: c + 4.0 * np.cos(kwn * np.asarray(x, dtype=float)))
                sm, _ = smin_w(a, b, theta, Wf, L, n)
                row.append(sm)
            print(f'  cbar={cbar:>7.1f} n={n}: ' + '  '.join(f'{s:.3e}' for s in row))
    print(f'  (L grid: {Ls2})')

    print()
    print('N4a: PLAIN Groenwall closure condition  2 omega^2 C_e exp(2 mbar^2 t1) < 1')
    print('     mbar = a + (b theta/2)|U|max,  |U|max = e^{|k|t1}|cbar| + (2a/|k|)(e^{|k|t1}-1)')
    print('     -- double-exponential in t1 and MEAN-dependent (kept for the comparison).')

    def m3_plain(t1, omega, cbar):
        K = np.exp(abs(kappa) * t1)
        Umax = K * abs(cbar) + (2 * a / abs(kappa)) * (K - 1.0)
        mbar = a + 0.5 * b * theta * Umax
        Ce = 0.5 * b**2 * K**2 * max(1.0, theta**2 * t1)
        return (np.log10(2.0) + 2 * np.log10(max(omega, 1e-300)) + np.log10(Ce)
                + 2 * mbar**2 * t1 / np.log(10.0))

    print()
    print('N4b: WEIGHTED closure condition (Theorem M.3):')
    print('     (4/3) omega^2 C_e exp(2(4G + c_w) t1) < 1,')
    print('     G   = a*max(a,theta)           [= sup |m12 m21|, uniform in t1 AND cbar]')
    print('     c_w = 2|kappa| + ab + b*theta  [weight-drift bound]')
    print('     C_e = (1/2) b^2 e^{2|kappa| t1} max(1, theta^2 t1)')

    G = a * max(a, theta)
    c_w = 2 * abs(kappa) + a * b + b * theta
    Xi = 2 * (4 * G + c_w) + 2 * abs(kappa)

    def m3_weighted(t1, omega):
        Ce = 0.5 * b**2 * np.exp(2 * abs(kappa) * t1) * max(1.0, theta**2 * t1)
        return (np.log10(4.0 / 3.0) + 2 * np.log10(max(omega, 1e-300)) + np.log10(Ce)
                + 2 * (4 * G + c_w) * t1 / np.log(10.0))

    print(f'     numbers: G = {G:.1f}, c_w = {c_w:.1f}, total exponential rate '
          f'Xi = 2(4G+c_w)+2|kappa| = {Xi:.1f} per unit t1')
    print(f'     frontier fraction 2|kappa|/Xi = {2*abs(kappa)/Xi:.3f}  '
          f'(how far toward a blow-up horizon the certificate can reach, see note Sec. 5)')
    print()
    for (t1, om, tag) in [
            (1.57, omega_ref, 'reference family at its own L*'),
            (1.57, 1e-6, 'omega -> 1e-6 at the same t1'),
            (0.05, 0.02, 'small-t1 example'),
            (0.10, 0.02, 'small-t1 example 2')]:
        lp = m3_plain(t1, om, cbar_ref)
        lw = m3_weighted(t1, om)
        print(f'  t1={t1:>5.2f} omega={om:>10.3e}: log10 LHS plain = {lp:>13.1f}, '
              f'weighted = {lw:>8.2f} -> {"HOLDS" if lw < 0 else "fails"}   ({tag})')
    print()
    print('  largest certified t1 (weighted condition; cbar-INDEPENDENT by construction):')
    for om in [0.02, 0.2, 1.0, omega_ref]:
        lo, hi = 1e-8, 5.0
        if m3_weighted(lo, om) >= 0:
            print(f'  omega={om:>8.3f}: condition fails even as t1 -> 0 (omega too large)')
            continue
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if m3_weighted(mid, om) < 0:
                lo = mid
            else:
                hi = mid
        print(f'  omega={om:>8.3f}: largest certified t1 ~ {lo:.4f}'
              f'   (delta_0(Theta=2,L1=4) = 1.04e-4; reference L* = 1.57)')


if __name__ == '__main__':
    t0 = time.time()
    main()
    print(f'\n[done] total {time.time() - t0:.1f}s')
