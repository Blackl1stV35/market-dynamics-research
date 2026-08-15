"""Attempt 10 -- Walsh-chaos spectrum of the near-kernel vector.

CONTEXT.  Attempt 10's Theorem C (finite-chaos rigidity beyond tau*) proves:
for the staged blow-up family, every kernel element of K_0 whose (d, s) lie in
a FINITE Wiener chaos is zero -- at every horizon, including beyond tau*.  So
if a genuine continuum kernel exists at all (attempt 8 Thm 5.1 branch (i)), it
must be an infinite-chaos object: its chaos-degree mass cannot stabilise at
low degrees.

DISCRETE PROBE.  On the depth-n non-recombining tree, level-k node values are
functions on {-1,+1}^k; the Walsh characters chi_S(sigma) = prod_{i in S}
sigma_i, |S| = deg, are the discrete chaos grading (Walsh degree m <-> m-th
discrete chaos).  This script:

  1. builds attempt 9's reduced stage-1 operator M (a9_kernel_test.build_M,
     UNCHANGED) at L = L* = 1.570 (and a below-threshold reference L = 1.0),
     for the main family (eta = 0.30) and the control (eta = 0);
  2. extracts the minimal right singular vector (the near-kernel direction);
  3. Walsh-Hadamard transforms each level's block and aggregates squared
     coefficients by Walsh degree;
  4. reports the degree-mass profile, its mean degree, and the cumulative
     mass at degree <= 2, for n = 8 and n = 10.

READING.  If the near-degeneracy at L* were a genuine kernel forming, Theorem
C forces its mass to escape to high Walsh degree as n grows; a profile that
stays low-degree-dominated and control-like as n grows is (limited, discrete)
corroboration of "no kernel" -- the same direction as attempt 9's ratio-
stabilisation finding, probed along an INDEPENDENT axis (chaos degree rather
than singular-value magnitude).

Bit convention: node index i at level k has binary digits (MSB..LSB) = signs
of steps (1..k), because PathTree interleaves children as [0::2]=down,
[1::2]=up (last step = least significant bit).  The fast WHT below uses the
same natural ordering; Walsh degree of mask = popcount(mask).
"""
import numpy as np
from a9_kernel_test import PathTree, build_M


def fwht(v):
    """In-place-style fast Walsh-Hadamard transform (natural ordering),
    normalised so that sum of squared coefficients = sum of squared values
    (orthonormal characters w.r.t. uniform measure)."""
    v = v.astype(float).copy()
    n = v.shape[0]
    h = 1
    while h < n:
        for i in range(0, n, 2 * h):
            a = v[i:i + h].copy()
            b = v[i + h:i + 2 * h].copy()
            v[i:i + h] = a + b
            v[i + h:i + 2 * h] = a - b
        h *= 2
    return v / np.sqrt(n)


def popcounts(k):
    return np.array([bin(i).count('1') for i in range(2 ** k)])


def degree_profile(vec, n):
    """vec: length 2*(2^n - 1) unknown vector = {(dY_k, sY_k)}_{k=0..n-1}.
    Returns energy-by-Walsh-degree (length n array; degree 0..n-1), summed
    over both components and all levels, normalised to total 1."""
    sizes = [2 ** kk for kk in range(n)]
    offsets = np.cumsum([0] + sizes)
    ntot = offsets[-1]
    energy = np.zeros(n)
    for kk in range(n):
        lo, hi = offsets[kk], offsets[kk + 1]
        pc = popcounts(kk)
        for block in (vec[lo:hi], vec[ntot + lo: ntot + hi]):
            w = fwht(block)
            for deg in range(kk + 1):
                energy[deg] += np.sum(w[pc == deg] ** 2)
    tot = energy.sum()
    return energy / tot if tot > 0 else energy


def min_singular_vector(M):
    U, sv, Vt = np.linalg.svd(M)
    return sv[-1], Vt[-1, :]


def run(n, L, eta, a=2.0, b=4.0, theta=1.0, v0=1e-2, kwn=1.4):
    tree = PathTree(L, n)
    M, dim = build_M(tree, a, b, theta, v0, eta, kwn)
    smin, vmin = min_singular_vector(M)
    prof = degree_profile(vmin, n)
    mean_deg = np.sum(np.arange(n) * prof)
    return smin, prof, mean_deg, dim


def main():
    Lstar = 1.570
    print('Walsh-chaos degree profile of the minimal right singular vector')
    print('(family: a=2, b=4, theta=1, k=1.4, v0=1e-2; main eta=0.30, control eta=0)')
    print()
    for L in (1.0, Lstar):
        for n in (8, 10):
            for eta, tag in ((0.30, 'main'), (0.0, 'ctrl')):
                smin, prof, mdeg, dim = run(n, L, eta)
                cum2 = prof[:3].sum()
                profstr = ' '.join(f'{p:.3f}' for p in prof)
                print(f'L={L:<6.3f} n={n:<3} {tag}  dim={dim:<5} '
                      f'sigma_min={smin:.3e}  mean_deg={mdeg:.3f}  '
                      f'mass(deg<=2)={cum2:.3f}')
                print(f'    profile by degree 0..{n-1}: [{profstr}]')
        print()


if __name__ == '__main__':
    main()
