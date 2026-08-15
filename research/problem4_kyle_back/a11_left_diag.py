"""Attempt 11 -- diagnostic: full Walsh-degree and level profile of the minimal
LEFT singular vector of the reduced stage-1 operator (main family and control),
plus the second-smallest left vector, to understand N2's finding that the left
near-null direction carries no Walsh-degree-0 mass.

Also: the probability-weighted (2^{-k} per level) re-scaling check -- the tree
operator M is assembled w.r.t. the unweighted (counting) inner product, so the
probabilistic adjoint is D M^T D^{-1} with D the per-level weight; per-level
diagonal scaling cannot move Walsh mass BETWEEN degrees within a level, but it
CAN move mass between LEVELS, so the level distribution is reported for both
scalings.

Output: a11_left_diag_out.txt (tee'd by the runner).
"""
import numpy as np
from a9_kernel_test import PathTree, build_M
from a10_chaos_walsh import fwht, popcounts


def profiles(vec, n):
    """Per-degree energy (aggregated) and per-level energy for a stacked
    {(dY_k, sY_k)}_{k=0..n-1} vector."""
    sizes = [2 ** kk for kk in range(n)]
    offsets = np.cumsum([0] + sizes)
    ntot = offsets[-1]
    deg = np.zeros(n)
    lev = np.zeros(n)
    lev_d = np.zeros(n)   # dY-component share per level
    for kk in range(n):
        lo, hi = offsets[kk], offsets[kk + 1]
        pc = popcounts(kk)
        for ci, block in enumerate((vec[lo:hi], vec[ntot + lo: ntot + hi])):
            w = fwht(block)
            for dd in range(kk + 1):
                deg[dd] += np.sum(w[pc == dd] ** 2)
            lev[kk] += np.sum(block ** 2)
            if ci == 0:
                lev_d[kk] += np.sum(block ** 2)
    tot = deg.sum()
    return deg / tot, lev / tot, lev_d / tot


def report(tag, vec, n):
    dg, lv, lvd = profiles(vec, n)
    print(f'  {tag}:')
    print('    degree profile :', ' '.join(f'{p:.4f}' for p in dg))
    print('    level profile  :', ' '.join(f'{p:.4f}' for p in lv))
    print('    dY share/level :', ' '.join(f'{p:.4f}' for p in lvd))
    mean_deg = float(np.sum(np.arange(n) * dg))
    print(f'    mean degree = {mean_deg:.3f}; mass(deg<=2) = {dg[:3].sum():.4f}')


def main():
    Lstar = 1.570
    for eta, fam in ((0.30, 'main'), (0.0, 'ctrl')):
        for n in (8, 10):
            tree = PathTree(Lstar, n)
            M, dim = build_M(tree, 2.0, 4.0, 1.0, 1e-2, eta, 1.4)
            Umat, sv, Vt = np.linalg.svd(M)
            print(f'== {fam}, n={n}, L=L*={Lstar}, dim={dim}, '
                  f'sigma_min={sv[-1]:.3e}, sigma_2nd={sv[-2]:.3e}')
            report('left  min vector (unweighted)', Umat[:, -1], n)
            report('left  2nd-min vector         ', Umat[:, -2], n)
            report('right min vector (reference) ', Vt[-1, :], n)
            # probability-weighted rescaling: w_k = 2^{-k/2} per level
            sizes = [2 ** kk for kk in range(n)]
            offsets = np.cumsum([0] + sizes)
            ntot = offsets[-1]
            wv = Umat[:, -1].copy()
            for kk in range(n):
                lo, hi = offsets[kk], offsets[kk + 1]
                s = 2.0 ** (-kk / 2.0)
                wv[lo:hi] *= s
                wv[ntot + lo: ntot + hi] *= s
            wv /= np.linalg.norm(wv)
            report('left  min vector (prob-weighted)', wv, n)
            print()


if __name__ == '__main__':
    main()
