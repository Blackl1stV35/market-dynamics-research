"""
Attempt 5, Gap G1' : the quadratic (Riccati) decoupling weight rho = 1 - (1/2)*beta*U.

Binomial (CRR) filtration laboratory, PATH-DEPENDENT (full binary tree, 2^k nodes at
layer k), so coefficients are genuinely adapted and martingale representation is exact.

The sign conventions are those of attempt 4 section 1.1 / section 6:

   (F)  de     = 1/2 beta d dB - (kappa e + 1/2 thetabar beta s) dt,   e_0 = 0
   (B-) ddelta_Y = -alphabar (s - 2 e) dt + d dB,                      delta_Y(T)=0
   (B+) dsigma_Y = -alphabar d dt + s dB,                              sigma_Y(T)=0
   kappa = thetabar (thetabar - beta)

Decoupling delta_Y = U e, sigma_Y = W e, dU = u dt + uhat dB, dW = w dt + what dB:

   rho = 1 - beta U / 2,  V = 1/rho,  lam = beta uhat /(2 rho),  S = lam W + what
   A   = kappa + thetabar beta S / 2
   u   = A U + alphabar (2 - S) - lam uhat
   w   = A W - alphabar uhat V  - lam what

d-loop  (s == 0 branch, i.e. attempt 4 Definition 5.1's operator T):  set S == 0, W == 0,
   u = kappa U + 2 alphabar - lam uhat,    lam = beta uhat/(2 rho).

Discretisation:  U_k = E_k[U_{k+1}] - u_k Delta,  uhat_k = (U^+ - U^-)/(2 sqrt Delta).

Run:  python riccati_rho_g1prime.py
"""
import numpy as np
import itertools, math, sys

rng_global = np.random.default_rng(20260805)

# ----------------------------------------------------------------------------------
# tree bookkeeping: layer k has 2^k nodes; node j at layer k has children 2j (up), 2j+1 (down)
# ----------------------------------------------------------------------------------

def tree_zeros(n):
    return [np.zeros(1 << k) for k in range(n + 1)]


def parent_mean(arr_next):
    """E_k[X_{k+1}] for X given on layer k+1."""
    return 0.5 * (arr_next[0::2] + arr_next[1::2])


def parent_vol(arr_next, dt):
    """martingale integrand hat X_k = (X^+ - X^-)/(2 sqrt dt)."""
    return (arr_next[0::2] - arr_next[1::2]) / (2.0 * math.sqrt(dt))


# ----------------------------------------------------------------------------------
# 1. d-loop Riccati recursion
# ----------------------------------------------------------------------------------

def solve_dloop_riccati(alphabar, beta, thetabar, T):
    """alphabar/beta/thetabar : list of arrays, layer k has 2^k entries (layer n unused).
    Returns U (list of arrays) and rho."""
    n = len(alphabar) - 1
    dt = T / n
    U = tree_zeros(n)
    for k in range(n - 1, -1, -1):
        Ubar = parent_mean(U[k + 1])
        uh = parent_vol(U[k + 1], dt)
        a = alphabar[k]; b = beta[k]; th = thetabar[k]
        kap = th * (th - b)
        P = Ubar - 2.0 * a * dt
        q = 0.5 * b * uh ** 2 * dt
        a2 = 0.5 * b * (1.0 + kap * dt)
        b2 = -((1.0 + kap * dt) + 0.5 * b * P)
        c2 = P + q
        disc = b2 ** 2 - 4.0 * a2 * c2
        if np.any(disc < 0):
            return None, None, "complex root (no real Riccati solution) "
        root = np.where(np.abs(a2) < 1e-14,
                        np.where(np.abs(b2) < 1e-300, 0.0, -c2 / np.where(np.abs(b2) < 1e-300, 1.0, b2)),
                        2.0 * c2 / (-b2 + np.sqrt(np.maximum(disc, 0.0))))
        U[k] = root
    rho = [1.0 - 0.5 * beta[k] * U[k] for k in range(n)] + [np.ones(1 << n)]
    return U, rho, None


def frozen_h(alphabar, beta, thetabar, T, n):
    """deterministic-coefficient benchmark h = 1 + beta*Gamma, Gamma_u = int_u^T abar e^{-int kappa}."""
    dt = T / n
    Gam = np.zeros(n + 1)
    for k in range(n - 1, -1, -1):
        kap = thetabar[k] * (thetabar[k] - beta[k])
        # dGamma = -(abar - kappa Gamma) dt  -> Gamma_k = Gamma_{k+1} + (abar - kappa Gamma_k) dt
        Gam[k] = (Gam[k + 1] + alphabar[k] * dt) / (1.0 + kap * dt)
    return 1.0 + np.array(beta[:n]) * Gam[:n], Gam


# ----------------------------------------------------------------------------------
# 2. full two-sector Riccati recursion  (U, W)
# ----------------------------------------------------------------------------------

def solve_full_riccati(alphabar, beta, thetabar, T, iters=200, tol=1e-13):
    n = len(alphabar) - 1
    dt = T / n
    U = tree_zeros(n); W = tree_zeros(n)
    Sfield = [np.zeros(1 << k) for k in range(n)]
    for k in range(n - 1, -1, -1):
        Ubar = parent_mean(U[k + 1]); Wbar = parent_mean(W[k + 1])
        uh = parent_vol(U[k + 1], dt); wh = parent_vol(W[k + 1], dt)
        a = alphabar[k]; b = beta[k]; th = thetabar[k]
        kap = th * (th - b)
        u_cur = Ubar.copy(); w_cur = Wbar.copy()
        ok = True
        for _ in range(iters):
            rho = 1.0 - 0.5 * b * u_cur
            if np.any(rho <= 1e-9):
                ok = False
                break
            V = 1.0 / rho
            lam = 0.5 * b * uh * V
            S = lam * w_cur + wh
            A = kap + 0.5 * th * b * S
            # solve the U-quadratic exactly given S (treat S as frozen this sweep)
            P = Ubar - a * (2.0 - S) * dt
            qq = 0.5 * b * uh ** 2 * dt
            a2 = 0.5 * b * (1.0 + A * dt)
            b2 = -((1.0 + A * dt) + 0.5 * b * P)
            c2 = P + qq
            disc = b2 ** 2 - 4.0 * a2 * c2
            if np.any(disc < 0):
                ok = False
                break
            u_new = np.where(np.abs(a2) < 1e-14,
                             -c2 / np.where(np.abs(b2) < 1e-300, 1.0, b2),
                             2.0 * c2 / (-b2 + np.sqrt(np.maximum(disc, 0.0))))
            rho_n = 1.0 - 0.5 * b * u_new
            if np.any(rho_n <= 1e-9):
                ok = False
                break
            Vn = 1.0 / rho_n
            lamn = 0.5 * b * uh * Vn
            w_new = (Wbar + (a * uh * Vn + lamn * wh) * dt) / (1.0 + (kap + 0.5 * th * b * (lamn * w_cur + wh)) * dt)
            err = max(np.max(np.abs(u_new - u_cur)), np.max(np.abs(w_new - w_cur)))
            u_cur, w_cur = u_new, w_new
            if err < tol:
                break
        if not ok:
            return None, None, None, "rho collapsed / no real root at layer %d" % k
        U[k] = u_cur; W[k] = w_cur
        rho = 1.0 - 0.5 * b * u_cur
        lam = 0.5 * b * uh / rho
        Sfield[k] = lam * w_cur + wh
    rho = [1.0 - 0.5 * beta[k] * U[k] for k in range(n)] + [np.ones(1 << n)]
    return U, W, (rho, Sfield), None


# ----------------------------------------------------------------------------------
# 3. loop operator  T  and the coercivity certificate  <(I-T)d, d>/||d||^2
# ----------------------------------------------------------------------------------

def forward_e(d, beta, thetabar, T):
    """de = 1/2 beta d dB - kappa e dt, e_0 = 0.  Returns e on every layer."""
    n = len(d)
    dt = T / n
    sq = math.sqrt(dt)
    e = tree_zeros(n)
    for k in range(n):
        kap = thetabar[k] * (thetabar[k] - beta[k])
        base = e[k] * (1.0 - kap * dt)
        inc = 0.5 * beta[k] * d[k] * sq
        nxt = np.empty(1 << (k + 1))
        nxt[0::2] = base + inc
        nxt[1::2] = base - inc
        e[k + 1] = nxt
    return e


def loop_operator(d, alphabar, beta, thetabar, T):
    """Td = martingale integrand of M_t = E_t[-2 int_0^T abar e du]."""
    n = len(d)
    dt = T / n
    e = forward_e(d, beta, thetabar, T)
    R = [None] * (n + 1)
    R[n] = np.zeros(1 << n)
    Td = [None] * n
    for k in range(n - 1, -1, -1):
        Td[k] = parent_vol(R[k + 1], dt)
        R[k] = parent_mean(R[k + 1]) - 2.0 * alphabar[k] * e[k] * dt
    return Td, e


def certificate(d, alphabar, beta, thetabar, T):
    n = len(d); dt = T / n
    Td, e = loop_operator(d, alphabar, beta, thetabar, T)
    num = 0.0; den = 0.0
    for k in range(n):
        p = 2.0 ** (-k)
        num += np.sum((d[k] - Td[k]) * d[k]) * p * dt
        den += np.sum(d[k] ** 2) * p * dt
    return num / den, e


def loop_matrix(alphabar, beta, thetabar, T):
    """dense matrix of (I - T) in the natural basis (node indicators), for sigma_min."""
    n = len(alphabar) - 1
    dim = sum(1 << k for k in range(n))
    cols = []
    idx = []
    for k in range(n):
        for j in range(1 << k):
            idx.append((k, j))
    for (k0, j0) in idx:
        d = [np.zeros(1 << k) for k in range(n)]
        d[k0][j0] = 1.0
        Td, _ = loop_operator(d, alphabar, beta, thetabar, T)
        col = np.concatenate([d[k] - Td[k] for k in range(n)])
        cols.append(col)
    return np.array(cols).T


# ----------------------------------------------------------------------------------
# helpers to build coefficient fields
# ----------------------------------------------------------------------------------

def const_field(val, n):
    return [np.full(1 << k, val) for k in range(n + 1)]


def det_field(vals, n):
    return [np.full(1 << k, vals[k]) for k in range(n + 1)]


def random_adapted(n, lo, hi, rng):
    return [rng.uniform(lo, hi, 1 << k) for k in range(n + 1)]


def brownian_tree(n, T):
    """B_t on the tree."""
    dt = T / n; sq = math.sqrt(dt)
    B = tree_zeros(n)
    for k in range(n):
        nxt = np.empty(1 << (k + 1))
        nxt[0::2] = B[k] + sq
        nxt[1::2] = B[k] - sq
        B[k + 1] = nxt
    return B


# ----------------------------------------------------------------------------------
# EXPERIMENTS
# ----------------------------------------------------------------------------------

def exp1_frozen_validation():
    print("=" * 78)
    print("EXP 1  frozen validation:  rho  ==  h = 1 + beta*Gamma   (d-loop Riccati)")
    print("=" * 78)
    for (Th, L1, T, n) in [(1, 1, 3, 10), (1, 1, 12, 10), (2, 2, 3, 10), (1, 1, 3, 14)]:
        avals = [0.7] * (n + 1); bvals = [0.9] * (n + 1); tvals = [-0.4] * (n + 1)
        A = det_field(avals, n); Bf = det_field(bvals, n); Tf = det_field(tvals, n)
        U, rho, err = solve_dloop_riccati(A, Bf, Tf, T)
        h, Gam = frozen_h(avals, bvals, tvals, T, n)
        dev = max(abs(rho[k][0] - h[k]) for k in range(n))
        uh_max = max(np.max(np.abs(parent_vol(U[k + 1], T / n))) for k in range(n))
        print("  Th=%d L1=%d T=%2d n=%2d :  max|rho - h| = %.3e   max|uhat| = %.2e   "
              "min rho = %.6f  max rho = %.4f" %
              (Th, L1, T, n, dev, uh_max, min(r.min() for r in rho), max(r.max() for r in rho)))
    print()


def exp2_random_adapted():
    print("=" * 78)
    print("EXP 2  d-loop, RANDOM ADAPTED coefficients (per-node):  is  rho >= 1 ?")
    print("      hypothesis (H3) alphabar >= 0 in force;  beta in [0,L1];  thetabar in [-Th,Th]")
    print("=" * 78)
    rng = np.random.default_rng(11)
    for (Th, L1, T, n, ndraw) in [(1, 1, 3, 10, 300), (1, 1, 12, 10, 300), (1, 1, 40, 10, 200),
                                  (2, 2, 6, 10, 200), (1, 5, 8, 10, 200), (1, 1, 60, 12, 100)]:
        worst = np.inf; worst_hi = -np.inf; fails = 0
        for _ in range(ndraw):
            A = random_adapted(n, 0.0, Th, rng)
            Bf = random_adapted(n, 0.0, L1, rng)
            Tf = random_adapted(n, -Th, Th, rng)
            U, rho, err = solve_dloop_riccati(A, Bf, Tf, T)
            if err:
                fails += 1
                continue
            worst = min(worst, min(r.min() for r in rho))
            worst_hi = max(worst_hi, max(r.max() for r in rho))
        print("  Th=%d L1=%d T=%2d n=%2d  draws=%3d :  min rho over all draws/nodes = %.9f   "
              "max rho = %8.3f   [e^{CT} bound = %.3e]  failures=%d" %
              (Th, L1, T, n, ndraw, worst, worst_hi, math.exp(Th * (Th + 2 * L1) * T), fails))
    print()


def exp3_adversarial_search():
    print("=" * 78)
    print("EXP 3  d-loop, ADVERSARIAL hill-climb: minimise  min_node rho  over adapted data")
    print("=" * 78)
    rng = np.random.default_rng(7)
    for (Th, L1, T, n) in [(1, 1, 3, 8), (1, 1, 12, 8), (1, 1, 40, 8), (2, 2, 12, 8)]:
        A = random_adapted(n, 0.0, Th, rng)
        Bf = random_adapted(n, 0.0, L1, rng)
        Tf = random_adapted(n, -Th, Th, rng)

        def obj(A, Bf, Tf):
            U, rho, err = solve_dloop_riccati(A, Bf, Tf, T)
            if err:
                return np.inf
            return min(r.min() for r in rho)

        best = obj(A, Bf, Tf)
        step = 0.6
        for it in range(4000):
            k = rng.integers(0, n)
            j = rng.integers(0, 1 << k)
            which = rng.integers(0, 3)
            fld = [A, Bf, Tf][which]
            lo, hi = [(0.0, Th), (0.0, L1), (-Th, Th)][which]
            old = fld[k][j]
            fld[k][j] = np.clip(old + rng.normal(0, step) * (hi - lo), lo, hi)
            cand = obj(A, Bf, Tf)
            if cand < best:
                best = cand
            else:
                fld[k][j] = old
            if it % 1200 == 1199:
                step *= 0.5
        print("  Th=%d L1=%d T=%2d n=%d :  best (smallest) min rho found after 4000 moves = %.9f" %
              (Th, L1, T, n, best))
    print()


def exp4_prop52_family():
    print("=" * 78)
    print("EXP 4  Proposition 5.2's certificate-reversing family:")
    print("       certificate <(I-T)d,d>/||d||^2  vs   min rho   vs  sigma_min(I-T)")
    print("       (thetabar=0, beta = L1 on [0,theta T), d == 1, abar = Th*1{e_t D_t < 0})")
    print("=" * 78)
    c0 = 0.0272009790
    # NOTE: this experiment is superseded for accuracy by riccati_rho_markov.py E3/E7
    # (recombining tree, n up to 232, theta* resolved).  It is kept because it is the only
    # place sigma_min(I-T) is computed on a genuinely PATH-DEPENDENT filtration, so n is
    # capped at 10 (dense 1023x1023 SVD).
    for (Th, L1, T, n, theta) in [(1, 1, 3, 10, 0.25), (1, 2, 3, 10, 0.25), (2, 2, 3, 10, 0.25),
                                  (1, 1, 6, 10, 0.25)]:
        dt = T / n
        kswitch = int(round(theta * n))
        beta = [np.full(1 << k, L1 if k < kswitch else 0.0) for k in range(n + 1)]
        thet = const_field(0.0, n)
        d = [np.ones(1 << k) for k in range(n)]
        e = forward_e(d, beta, thet, T)
        B = brownian_tree(n, T)
        abar = [np.where(e[k] * B[k] < 0, float(Th), 0.0) for k in range(n + 1)]
        cert, _ = certificate(d, abar, beta, thet, T)
        U, rho, err = solve_dloop_riccati(abar, beta, thet, T)
        closed = 1.0 - Th * L1 * T * (theta ** 2) * Jfun((1 - theta) / theta)
        Mtx = loop_matrix(abar, beta, thet, T)
        smin = np.linalg.svd(Mtx, compute_uv=False).min()
        print("  Th=%d L1=%d T=%2d theta=%.4f :  cert(tree) = %8.4f   cert(closed form) = %8.4f"
              "   min rho = %.9f   max rho = %7.3f   sigma_min(I-T) = %.4f" %
              (Th, L1, T, theta, cert, closed, min(r.min() for r in rho), max(r.max() for r in rho), smin))
    print("  [c0 = %.10f, T_c = 1/(Th L1 c0) = %.4f at Th=L1=1]" % (c0, 1.0 / c0))
    print()


def Jfun(m):
    """J(m) = int_0^m G(sqrt w) dw with the closed form of the attempt-4 verifier:
       G(rho) = (rho + arctan(1/rho))/pi - 1/2,
       J(m)   = (2/pi)[R^3/3 + (R^2/2)arctan(1/R) + (R - arctan R)/2] - R^2/2,  R = sqrt(m)."""
    R = math.sqrt(m)
    return (2.0 / math.pi) * (R ** 3 / 3.0 + (R ** 2 / 2.0) * math.atan(1.0 / R)
                              + (R - math.atan(R)) / 2.0) - R ** 2 / 2.0


def exp5_full_system():
    print("=" * 78)
    print("EXP 5  FULL two-sector system: rho and S = s/e.   rho >= 1 iff  E^Q[int abar(2-S)] >= 0")
    print("=" * 78)
    rng = np.random.default_rng(3)
    # 5a frozen validation: W == 0, S == 0, rho == h
    n = 10; T = 3
    avals = [0.7] * (n + 1); bvals = [0.9] * (n + 1); tvals = [-0.4] * (n + 1)
    A = det_field(avals, n); Bf = det_field(bvals, n); Tf = det_field(tvals, n)
    U, W, extra, err = solve_full_riccati(A, Bf, Tf, T)
    rho, Sf = extra
    h, _ = frozen_h(avals, bvals, tvals, T, n)
    print("  5a frozen: max|rho-h| = %.3e   max|W| = %.3e   max|S| = %.3e" %
          (max(abs(rho[k][0] - h[k]) for k in range(n)),
           max(np.max(np.abs(W[k])) for k in range(n)),
           max(np.max(np.abs(Sf[k])) for k in range(n))))
    # 5b random adapted
    for (Th, L1, T, n, ndraw) in [(1, 1, 3, 9, 200), (1, 1, 12, 9, 200), (1, 1, 40, 9, 150),
                                  (2, 2, 6, 9, 150)]:
        worst_rho = np.inf; worst_S = -np.inf; fails = 0
        for _ in range(ndraw):
            A = random_adapted(n, 0.0, Th, rng)
            Bf = random_adapted(n, 0.0, L1, rng)
            Tf = random_adapted(n, -Th, Th, rng)
            out = solve_full_riccati(A, Bf, Tf, T)
            if out[3]:
                fails += 1
                continue
            rho, Sf = out[2]
            worst_rho = min(worst_rho, min(r.min() for r in rho))
            worst_S = max(worst_S, max(s.max() for s in Sf))
        print("  5b Th=%d L1=%d T=%2d n=%d draws=%3d :  min rho = %.9f   max S = %8.4f   fails=%d" %
              (Th, L1, T, n, ndraw, worst_rho, worst_S, fails))
    print()


def exp6_adversarial_full():
    print("=" * 78)
    print("EXP 6  FULL system, adversarial hill-climb: (a) minimise min rho, (b) maximise max S")
    print("=" * 78)
    rng = np.random.default_rng(5)
    for (Th, L1, T, n, mode) in [(1, 1, 3, 7, 'rho'), (1, 1, 12, 7, 'rho'),
                                 (1, 1, 3, 7, 'S'), (1, 1, 12, 7, 'S'), (2, 2, 12, 7, 'S')]:
        A = random_adapted(n, 0.0, Th, rng)
        Bf = random_adapted(n, 0.0, L1, rng)
        Tf = random_adapted(n, -Th, Th, rng)

        def obj(A, Bf, Tf):
            out = solve_full_riccati(A, Bf, Tf, T)
            if out[3]:
                return (np.inf if mode == 'rho' else -np.inf)
            rho, Sf = out[2]
            if mode == 'rho':
                return min(r.min() for r in rho)
            return max(s.max() for s in Sf)

        best = obj(A, Bf, Tf)
        step = 0.6
        for it in range(2500):
            k = rng.integers(0, n); j = rng.integers(0, 1 << k)
            which = rng.integers(0, 3)
            fld = [A, Bf, Tf][which]
            lo, hi = [(0.0, Th), (0.0, L1), (-Th, Th)][which]
            old = fld[k][j]
            fld[k][j] = np.clip(old + rng.normal(0, step) * (hi - lo), lo, hi)
            cand = obj(A, Bf, Tf)
            better = (cand < best) if mode == 'rho' else (cand > best)
            if better:
                best = cand
            else:
                fld[k][j] = old
            if it % 800 == 799:
                step *= 0.5
        tag = "smallest min rho" if mode == 'rho' else "largest max S"
        print("  Th=%d L1=%d T=%2d n=%d :  best %s after 2500 moves = %.9f" % (Th, L1, T, n, tag, best))
    print()


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("all", "1"): exp1_frozen_validation()
    if which in ("all", "2"): exp2_random_adapted()
    if which in ("all", "3"): exp3_adversarial_search()
    if which in ("all", "4"): exp4_prop52_family()
    if which in ("all", "5"): exp5_full_system()
    if which in ("all", "6"): exp6_adversarial_full()
