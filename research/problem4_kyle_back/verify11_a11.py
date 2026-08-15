"""Independent verification (verifier #2, attempt 11) of the claim:
'the minimal LEFT singular vector of attempt 9's reduced stage-1 operator M
is essentially pure Walsh degree 1, and is identical between the main family
(eta=0.30) and the control (eta=0.0)'.

This uses attempt 9's own PathTree/build_M (already independently reproduced
bit-for-bit in this verification pass) but a DELIBERATELY DIFFERENT route to
the Walsh degree profile than a10_chaos_walsh.py's in-place FWHT:
  - builds the explicit n x n... well 2^k x 2^k Walsh-Hadamard matrix via
    Kronecker products of [[1,1],[1,-1]], normalised, and does a plain
    matrix-vector multiply (O(2^{2k}) instead of the O(k 2^k) fast transform) --
    slower, but a structurally different computation that cannot share a bug
    with the recursive butterfly implementation.
  - uses scipy.linalg.svd (LAPACK gesdd, same as numpy under the hood, but
    invoked independently) rather than numpy.linalg.svd.
"""
import numpy as np
from scipy.linalg import svd
from a9_kernel_test import PathTree, build_M


def walsh_matrix(k):
    H = np.array([[1.0]])
    W2 = np.array([[1.0, 1.0], [1.0, -1.0]])
    for _ in range(k):
        H = np.kron(H, W2)
    return H / np.sqrt(2 ** k)


def popcount_arr(k):
    return np.array([bin(i).count('1') for i in range(2 ** k)])


def degree_profile_independent(vec, n):
    sizes = [2 ** kk for kk in range(n)]
    offsets = np.cumsum([0] + sizes)
    ntot = offsets[-1]
    energy = np.zeros(n)
    for kk in range(n):
        lo, hi = offsets[kk], offsets[kk + 1]
        Hk = walsh_matrix(kk)
        pc = popcount_arr(kk)
        for block in (vec[lo:hi], vec[ntot + lo: ntot + hi]):
            w = Hk @ block
            for deg in range(kk + 1):
                energy[deg] += np.sum(w[pc == deg] ** 2)
    tot = energy.sum()
    return energy / tot if tot > 0 else energy


def main():
    Lstar = 1.570
    for L in (1.0, Lstar):
        for n in (8, 10):
            for eta, tag in ((0.30, 'main'), (0.0, 'ctrl')):
                tree = PathTree(L, n)
                M, dim = build_M(tree, 2.0, 4.0, 1.0, 1e-2, eta, 1.4)
                # independent SVD call (scipy, not numpy)
                Umat, sv, Vt = svd(M, lapack_driver='gesdd')
                smin = sv[-1]
                lvec = Umat[:, -1]
                prof = degree_profile_independent(lvec, n)
                mean_deg = float(np.sum(np.arange(n) * prof))
                mass_le3 = prof[:4].sum()
                print(f'L={L:<6.3f} n={n:<3} {tag} dim={dim:<5} sigma_min={smin:.6e} '
                      f'mean_deg={mean_deg:.4f} mass(deg<=3)={mass_le3:.6f} '
                      f'deg0={prof[0]:.3e} deg1={prof[1]:.6f} deg2={prof[2] if n>2 else 0:.3e}')
        print()


if __name__ == '__main__':
    main()
