"""Attempt 10 -- sanity checks on the Walsh diagnostic itself.

C1: degree_profile of a random Gaussian vector must spread across degrees
    (binomially, roughly), NOT concentrate at degree 0.  This validates the
    fwht/popcount bookkeeping.
C2: direct, transform-free check that the minimal singular vector is
    level-wise (near-)constant: report, per level and component, the ratio
    of within-level variance to within-level mean-square, aggregated; and
    the exact residual mass 1 - mass(degree 0) with more digits.
C3: the SECOND-smallest singular vector's profile, as a contrast object.
"""
import numpy as np
from a9_kernel_test import PathTree, build_M
from a10_chaos_walsh import fwht, popcounts, degree_profile

rng = np.random.default_rng(0)


def detailed(vec, n):
    sizes = [2 ** kk for kk in range(n)]
    offsets = np.cumsum([0] + sizes)
    ntot = offsets[-1]
    var_mass = 0.0
    tot_mass = 0.0
    for kk in range(n):
        lo, hi = offsets[kk], offsets[kk + 1]
        for block in (vec[lo:hi], vec[ntot + lo:ntot + hi]):
            m = block.mean()
            var_mass += np.sum((block - m) ** 2)
            tot_mass += np.sum(block ** 2)
    return var_mass / tot_mass


def main():
    n, L = 10, 1.570
    print('C1: random-vector profile (should be spread, binomial-ish):')
    v = rng.standard_normal(2 * (2 ** n - 1))
    prof = degree_profile(v, n)
    print('   ', ' '.join(f'{p:.3f}' for p in prof))

    for eta, tag in ((0.30, 'main'), (0.0, 'ctrl')):
        tree = PathTree(L, n)
        M, dim = build_M(tree, 2.0, 4.0, 1.0, 1e-2, eta, 1.4)
        U, sv, Vt = np.linalg.svd(M)
        v1, v2 = Vt[-1, :], Vt[-2, :]
        p1 = degree_profile(v1, n)
        p2 = degree_profile(v2, n)
        print(f'C2 ({tag}): sigma_min={sv[-1]:.3e}  sigma_2nd={sv[-2]:.3e}')
        print(f'   min vec: 1 - mass(deg0) = {1.0 - p1[0]:.3e}   '
              f'within-level variance fraction = {detailed(v1, n):.3e}')
        print(f'C3 ({tag}): 2nd vec: 1 - mass(deg0) = {1.0 - p2[0]:.3e}   '
              f'profile: {" ".join(f"{p:.3f}" for p in p2)}')


if __name__ == '__main__':
    main()
