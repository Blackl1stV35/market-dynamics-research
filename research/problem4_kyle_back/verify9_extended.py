"""
Attempt 9 -- adversarial verification, extended numerics.

Pushes attempt9_conjugate_point.md's own self-flagged uncertainties (Section 7)
further than the attempt itself did, using ONLY a9_kernel_test.py's own
(independently hand/symbolically re-derived, see verify9_a9.py) build_M /
PathTree / sweep machinery -- no new discretisation, but three genuinely new
checks the note explicitly named as its own natural next steps and did not
have time for:

  1. n = 12 (dim = 8190) at L* = 1.57, main and control -- the note's own
     dense-SVD budget stopped at n = 11 ("> 2 minutes... impractical").
     scipy.linalg.svd(..., lapack_driver='gesdd') turns out to be fast enough
     that this is reachable directly (no LinearOperator/iterative method
     needed): a single dense build+SVD at n=12 takes on the order of
     4-5 minutes here, which is exactly what "impractical for a full sweep"
     but "feasible for one or two extra points" looks like.

  2. Extraction and inspection of the actual near-kernel vector (the right
     singular vector for sigma_min) at n=10, L*=1.57, for both main and
     control -- something the note explicitly says it did NOT do ("no
     candidate kernel vector was extracted or inspected"). Reports the
     vector's energy distribution across tree levels and a participation-
     ratio diffuseness measure, and compares MAIN against CONTROL (whose
     near-kernel vector is PROVABLY not a genuine kernel element, by
     attempt 2's Theorem A) as the baseline for "what generic
     ill-conditioning noise looks like".

  3. Parameter robustness within the SAME (a,b,theta,k)=(2,4,1,1.4) family:
     eta in {0.15, 0.45} and v0=1e-3 (holding the rest fixed), each with its
     own shifted L* (the note's own asymptotic formula
     L*_asymp = ln(1/eta)/(lambda_m - lambda_1), lambda_m=|kappa|=3,
     lambda_1 = 0.5*k^2+0.5*|kappa| = 2.48), sweeping n=6,8,10 across the
     (empirically located, via the ratio itself, not the confounded raw
     sigma_min) dip.

Honest caveat carried over from the note itself and from this round's own
verification note: this is still ONE coefficient family (attempt 7's own),
with an admittedly modest total resolution range even after n=12 (dim up to
8190, a 65-fold increase in dimension from n=6's dim=126) -- this
strengthens, but does not turn into a proof, the note's own "leans toward
case (ii)" reading. See attempt9_verification.md for the full discussion.
"""
import sys
import os
import time
import numpy as np
import scipy.linalg as sla

sys.path.insert(0, os.path.dirname(__file__))
import a9_kernel_test as K  # noqa: E402

A, B, THETA, KWN = 2.0, 4.0, 1.0, 1.4
V0, ETA, TAU2 = 1e-2, 0.30, 1.5
LSTAR = 1.570


# ============================================================ (1) push to n=12
def push_to_n12():
    print('=' * 78)
    print('(1) n=12 (dim=8190) at L*=1.57, main and control, via scipy gesdd.')
    print('=' * 78)
    results = {}
    for eta, label in [(ETA, 'main'), (0.0, 'control')]:
        t0 = time.time()
        tree = K.PathTree(LSTAR, 12)
        M, dim = K.build_M(tree, A, B, THETA, V0, eta, KWN)
        t_build = time.time() - t0
        t0 = time.time()
        sv = sla.svd(M, compute_uv=False, lapack_driver='gesdd')
        t_svd = time.time() - t0
        smin = sv[-1]
        print(f'  {label:8s} (eta={eta}): dim={dim} sigma_min={smin:.6e} '
              f'build={t_build:.1f}s svd={t_svd:.1f}s')
        results[label] = smin
        del M
    ratio = results['main'] / results['control']
    print(f'  ratio(L*, n=12) = {ratio:.5f}  '
          f'(note\'s n=11 value was 0.159; n=10 was 0.158)')
    return ratio


# ================================================ (2) near-kernel vector shape
def analyze_vector(eta, label, n=10, L=LSTAR):
    tree = K.PathTree(L, n)
    M, dim = K.build_M(tree, A, B, THETA, V0, eta, KWN)
    U, sv, Vt = sla.svd(M, full_matrices=False, lapack_driver='gesdd')
    smin = sv[-1]
    vmin = Vt[-1, :]

    sizes = [2 ** kk for kk in range(n)]
    offsets = np.cumsum([0] + sizes)
    ntot = offsets[-1]
    total_E = np.sum(vmin ** 2)

    level_energy = []
    for kk in range(n):
        lo, hi = offsets[kk], offsets[kk + 1]
        eD = np.sum(vmin[lo:hi] ** 2)
        eS = np.sum(vmin[ntot + lo: ntot + hi] ** 2)
        level_energy.append(eD + eS)
    top_level = int(np.argmax(level_energy))

    max_component_frac = np.max(vmin ** 2) / total_E
    p = vmin ** 2 / total_E
    participation_ratio = 1.0 / np.sum(p ** 2)  # ~dim => diffuse; O(1) => concentrated

    print(f'  {label:8s} (eta={eta}): sigma_min={smin:.4e}  '
          f'participation_ratio={participation_ratio:.1f}/{dim}  '
          f'top_level={top_level} ({100*level_energy[top_level]/total_E:.1f}% of energy)  '
          f'max_single_component={100*max_component_frac:.4f}%')
    return dict(smin=smin, pr=participation_ratio, dim=dim,
                top_level=top_level, max_component_frac=max_component_frac)


def kernel_vector_shape():
    print()
    print('=' * 78)
    print('(2) Near-kernel (smallest-singular-value) vector shape, n=10, L*=1.57.')
    print('    Control\'s near-kernel vector is PROVABLY not a true kernel')
    print('    element (attempt 2 Theorem A guarantees sigma_min > 0 there at')
    print('    every horizon) -- it is the baseline for "generic ill-')
    print('    conditioning noise". Compare main\'s vector against it.')
    print('=' * 78)
    r_main = analyze_vector(ETA, 'MAIN')
    r_ctrl = analyze_vector(0.0, 'CONTROL')
    print()
    print('  Reading: if main\'s vector is structurally similar to control\'s')
    print('  (similar participation ratio ~ half the dimension, no dominant')
    print('  single component, top-energy level determined by node count not')
    print('  by concentration), that is evidence the near-degeneracy is generic')
    print('  ill-conditioning rather than a localized physical mode.')
    return r_main, r_ctrl


# ============================================== (3) parameter-family robustness
def formula_Lstar_asymp(eta):
    kappa = THETA * (THETA - B)
    lam_m = abs(kappa)
    lam_1 = 0.5 * KWN ** 2 + 0.5 * abs(kappa)
    return np.log(1.0 / eta) / (lam_m - lam_1)


def variation_sweep(v0, eta, label, n_list=(6, 8, 10)):
    print()
    print(f'--- {label} (v0={v0}, eta={eta}) ---')
    Lf = formula_Lstar_asymp(eta)
    print(f'  asymptotic L* estimate = {Lf:.3f}')
    # locate the dip via the RATIO itself (not raw main sigma_min, which is
    # confounded by the shared non-compactness decay also present in control)
    coarse_Ls = sorted(set(np.round(np.linspace(max(0.2, 0.4 * Lf), 1.6 * Lf, 12), 3).tolist()))
    rows_main = K.sweep(A, B, THETA, v0, eta, KWN, coarse_Ls, [6], verbose=False)
    rows_ctrl = K.sweep(A, B, THETA, v0, 0.0, KWN, coarse_Ls, [6], verbose=False)
    main_d = {round(L, 6): smin for (_, L, _, smin, *_ ) in rows_main}
    ctrl_d = {round(L, 6): smin for (_, L, _, smin, *_ ) in rows_ctrl}
    ratios = [(L, main_d[round(L, 6)] / ctrl_d[round(L, 6)]) for L in coarse_Ls]
    Ldip = min(ratios, key=lambda t: t[1])[0]
    print(f'  empirical ratio-dip (n=6): L={Ldip}')

    fine_Ls = sorted(set(np.round(np.linspace(max(0.05, Ldip - 0.3), Ldip + 0.3, 5), 3).tolist()))
    rows_main_f = K.sweep(A, B, THETA, v0, eta, KWN, fine_Ls, list(n_list), verbose=False)
    rows_ctrl_f = K.sweep(A, B, THETA, v0, 0.0, KWN, fine_Ls, list(n_list), verbose=False)
    main_fd = {(n, round(L, 6)): smin for (n, L, _, smin, *_ ) in rows_main_f}
    ctrl_fd = {(n, round(L, 6)): smin for (n, L, _, smin, *_ ) in rows_ctrl_f}

    print('  L      ' + ''.join(f'n={nn:<10}' for nn in n_list))
    for L in fine_Ls:
        Lr = round(L, 6)
        vals = [main_fd[(nn, Lr)] / ctrl_fd[(nn, Lr)] for nn in n_list]
        print(f'  {L:>6.3f} ' + ''.join(f'{v:<12.4f}' for v in vals))
    return fine_Ls, main_fd, ctrl_fd


def parameter_robustness():
    print()
    print('=' * 78)
    print('(3) Parameter robustness within the same (a,b,theta,k)=(2,4,1,1.4)')
    print('    family: does the "jump-then-stabilize" ratio(L,n) SHAPE survive')
    print('    away from the note\'s own (v0=1e-2, eta=0.30) choice?')
    print('=' * 78)
    variation_sweep(1e-2, 0.15, 'V1 eta=0.15')
    variation_sweep(1e-2, 0.45, 'V2 eta=0.45')
    variation_sweep(1e-3, 0.30, 'V3 v0=1e-3')


if __name__ == '__main__':
    t0 = time.time()
    push_to_n12()
    kernel_vector_shape()
    parameter_robustness()
    print()
    print(f'Total elapsed: {time.time() - t0:.1f}s')
