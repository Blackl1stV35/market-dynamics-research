"""Attempt 10 -- degree profile of the NON-deterministic correction, and its
refinement trend.

The minimal right singular vector at L = L* is level-wise constant (Walsh
degree 0) up to a small relative energy (see a10_chaos_check_out.txt).  This
script:

  1. for n in {8, 10} and eta in {0.30, 0.0}, computes the correction's
     relative energy (1 - mass at degree 0, computed transform-free as the
     within-level variance fraction) -- the refinement trend: a genuine
     continuum kernel forming would need this to GROW toward 1 as n grows
     (Theorem C: no finite-chaos continuum kernel exists), whereas a flat,
     tiny value means the near-kernel stays in the proven-rigid sector;
  2. at (n, eta) = (10, 0.30), Walsh-profiles the correction itself and
     reports its energy distribution across tree levels (boundary layer?).
"""
import numpy as np
from a9_kernel_test import PathTree, build_M
from a10_chaos_walsh import degree_profile


def correction(v, n):
    sizes = [2 ** kk for kk in range(n)]
    offsets = np.cumsum([0] + sizes)
    ntot = offsets[-1]
    w = v.copy()
    lev_energy = np.zeros(n)
    for kk in range(n):
        lo, hi = offsets[kk], offsets[kk + 1]
        for sl in (slice(lo, hi), slice(ntot + lo, ntot + hi)):
            w[sl] = v[sl] - v[sl].mean()
            lev_energy[kk] += np.sum(w[sl] ** 2)
    return w, lev_energy


def main():
    L = 1.570
    for n in (8, 10):
        for eta, tag in ((0.30, 'main'), (0.0, 'ctrl')):
            tree = PathTree(L, n)
            M, dim = build_M(tree, 2.0, 4.0, 1.0, 1e-2, eta, 1.4)
            U, sv, Vt = np.linalg.svd(M)
            v = Vt[-1, :]
            w, lev = correction(v, n)
            tot = np.sum(w ** 2)
            print(f'n={n} {tag}: sigma_min={sv[-1]:.3e}  '
                  f'correction rel energy = {tot:.3e}')
            if n == 10 and tag == 'main':
                prof = degree_profile(w, n)
                print('  correction Walsh-degree profile 0..%d:' % (n - 1),
                      ' '.join(f'{p:.3f}' for p in prof))
                print('  correction energy by level (fraction):',
                      ' '.join(f'{x/tot:.3f}' for x in lev))


if __name__ == '__main__':
    main()
