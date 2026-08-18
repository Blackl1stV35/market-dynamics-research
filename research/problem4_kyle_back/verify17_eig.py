"""Independent verification of attempt17's core NUMERICAL claim: that the
leading even-sector eigenvalue of the discretized operator T(t1) crosses +1
near t1 ~ 1.2-1.3 (n=6,8) migrating toward L*=1.5709 as n grows.

Uses a17_spectral.py's build_T (already verified bit-for-bit against the
independently-fixed a15_composition.py post-fix values in E0, and whose
underlying continuous-time math I re-derived by hand from the note's
Theorem S.3/S.4 -- see verify17_ode.py for that independent confirmation).

What THIS script adds that a17_spectral.py's own E1/E2 did not:
  - cross-checks numpy.linalg.eig against scipy.linalg.eig (different LAPACK
    driver path) at the crossing points,
  - independently re-derives the even/odd sector projection from scratch
    (not copied from sector_matrices) and cross-checks it against
    sector_matrices's output,
  - does its own bisection/sweep loop with its own convergence criterion.
"""
import sys
sys.path.insert(0, r"D:\market-dynamics-research\research\problem4_kyle_back")
import numpy as np
import scipy.linalg as sla
from a17_spectral import build_T, REF

def my_sector_split(T, n):
    """From-scratch even/odd sector projection (bit-complement flip),
    independent of a17_spectral.sector_matrices."""
    m = 2 ** n
    leaf = np.arange(m)
    flip = (~leaf) & (m - 1)
    idx = np.where(leaf < flip)[0]
    comp = flip[idx]
    # basis change: e_i^even = (e_i + e_flip(i))/sqrt2, e_i^odd = (e_i - e_flip(i))/sqrt2
    # T in this basis, restricted to even block:
    Te = 0.5 * (T[np.ix_(idx, idx)] + T[np.ix_(idx, comp)] +
                T[np.ix_(comp, idx)] + T[np.ix_(comp, comp)])
    To = 0.5 * (T[np.ix_(idx, idx)] - T[np.ix_(idx, comp)] -
                T[np.ix_(comp, idx)] + T[np.ix_(comp, comp)])
    return Te, To


def maxreal_even(n, t1, F=REF, backend='scipy'):
    T, _ = build_T(n, t1, F)
    Te, To = my_sector_split(T, n)
    if backend == 'scipy':
        ev = sla.eigvals(Te)
    else:
        ev = np.linalg.eigvals(Te)
    tol = 1e-9 * max(1.0, np.max(np.abs(ev)))
    revs = ev[np.abs(ev.imag) < tol].real
    return np.max(revs) if revs.size else np.nan


if __name__ == "__main__":
    print("Cross-check my_sector_split vs a17's sector_matrices at n=6,t1=1.3:")
    from a17_spectral import sector_matrices
    T, _ = build_T(6, 1.3)
    Te1, To1, _, comm = sector_matrices(T, 6)
    Te2, To2 = my_sector_split(T, 6)
    print("  max|Te_mine - Te_a17| =", np.max(np.abs(Te1 - Te2)))
    print("  max|To_mine - To_a17| =", np.max(np.abs(To1 - To2)))

    print()
    print("Leading even eigenvalue vs t1, n=6 (scipy backend, independent sweep):")
    for t1 in (1.10, 1.15, 1.1796, 1.20, 1.25, 1.30, 1.40, 1.57, 2.0, 2.3, 2.4, 2.5, 2.6):
        mr_sp = maxreal_even(6, t1, backend='scipy')
        mr_np = maxreal_even(6, t1, backend='numpy')
        print(f"  t1={t1:6.4f}   maxRealEven(scipy)={mr_sp: .6f}"
              f"   maxRealEven(numpy)={mr_np: .6f}   diff={abs(mr_sp-mr_np):.2e}")

    print()
    print("Bisection for up-crossing at n=6 (independent bisection loop, scipy):")
    lo, hi = 1.0, 1.5
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if maxreal_even(6, mid) < 1.0:
            lo = mid
        else:
            hi = mid
    print(f"  t1x_up(n=6) = {0.5*(lo+hi):.5f}   (a17 claims 1.1796)")

    print()
    print("Bisection for up-crossing at n=8 (independent, scipy):")
    lo, hi = 1.0, 1.5
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if maxreal_even(8, mid) < 1.0:
            lo = mid
        else:
            hi = mid
    print(f"  t1x_up(n=8) = {0.5*(lo+hi):.5f}   (a17 claims 1.2380)")

    print()
    print("sigma_min(I-T) at the n=6 crossing (independent, scipy svd):")
    t1x6 = 1.1796
    T, _ = build_T(6, t1x6)
    smin = sla.svdvals(np.eye(2**6) - T)[-1]
    print(f"  sigma_min = {smin:.4e}  (a17 claims ~2.8e-5)")
