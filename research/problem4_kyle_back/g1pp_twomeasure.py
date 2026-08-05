"""
Attempt 6, Gap G1'' -- NUMERICAL TEST of the two-measure (per-type) representation.

Claim (attempt 6 Thm 2.3).  Let (U, W, uhat, what) be an admissible solution of the
FULL two-sector Riccati system (Q), rho = 1 - beta U / 2 > 0, D := uhat/rho,
S := lam W + what, A := kappa + thetabar beta S / 2.  Let e solve the homogeneous
linear SDE  de = e (beta D /2 dB - A dt),  e_t = x, and Phi_{t,r} := e_r / e_t > 0.
Let Q_1, Q_2 be the measures with the EXOGENOUS bounded Girsanov kernels +abar, -abar.
Then

    G^i_t := E^{Q_i}_t [ int_t^T abar_r Phi_{t,r} dr ]   ( >= 0 )
    U_t = -(G^1_t + G^2_t)  <= 0        (hence rho >= 1)
    W_t =  G^2_t - G^1_t                (hence |W| <= |U|)

The two representations are computed by COMPLETELY DIFFERENT recursions: U, W by the
nonlinear Riccati backward sweep (attempt 5's scheme), G^1, G^2 by two LINEAR backward
sweeps under the tilted transition probabilities p^pm = (1 pm eps_i abar sqrt(dt))/2
carrying the one-step flow factor Phi^pm = 1 + beta D (pm sqrt dt)/2 - A dt.

Run:  python g1pp_twomeasure.py [experiment]
"""
import numpy as np
import math, sys

# ---------------------------------------------------------------------------


def solve_full_store(abar, beta, thet, T, n, iters=400, tol=1e-13):
    """Full Riccati sweep, storing per-layer (a, b, th, U, W, D, A) for the replay."""
    dt = T / n
    sq = math.sqrt(dt)
    U = np.zeros(n + 1)
    W = np.zeros(n + 1)
    store = [None] * n
    for k in range(n - 1, -1, -1):
        j = np.arange(k + 1)
        B = (2 * j - k) * sq
        Ubar = 0.5 * (U[1:] + U[:-1])
        Wbar = 0.5 * (W[1:] + W[:-1])
        uh = (U[1:] - U[:-1]) / (2.0 * sq)
        wh = (W[1:] - W[:-1]) / (2.0 * sq)
        a = abar(k, B); b = beta(k, B); th = thet(k, B)
        kap = th * (th - b)
        u_cur = Ubar.copy(); w_cur = Wbar.copy()
        for _ in range(iters):
            rho = 1.0 - 0.5 * b * u_cur
            if np.any(rho <= 1e-9):
                return None
            V = 1.0 / rho
            lam = 0.5 * b * uh * V
            S = lam * w_cur + wh
            A = kap + 0.5 * th * b * S
            P = Ubar - a * (2.0 - S) * dt
            qq = 0.5 * b * uh ** 2 * dt
            a2 = 0.5 * b * (1.0 + A * dt)
            b2 = -((1.0 + A * dt) + 0.5 * b * P)
            c2 = P + qq
            disc = b2 ** 2 - 4.0 * a2 * c2
            if np.any(disc < 0):
                return None
            small = np.abs(a2) < 1e-14
            u_new = np.where(small, -c2 / np.where(np.abs(b2) < 1e-300, 1.0, b2),
                             2.0 * c2 / (-b2 + np.sqrt(np.maximum(disc, 0.0))))
            rho_n = 1.0 - 0.5 * b * u_new
            if np.any(rho_n <= 1e-9):
                return None
            Vn = 1.0 / rho_n
            lamn = 0.5 * b * uh * Vn
            den = 1.0 + (kap + 0.5 * th * b * (lamn * w_cur + wh)) * dt
            w_new = (Wbar + (a * uh * Vn + lamn * wh) * dt) / den
            err = max(np.max(np.abs(u_new - u_cur)), np.max(np.abs(w_new - w_cur)))
            u_cur, w_cur = u_new, w_new
            if err < tol:
                break
        U, W = u_cur, w_cur
        rho = 1.0 - 0.5 * b * U
        D = uh / rho
        lam = 0.5 * b * D
        S = lam * W + wh
        A = kap + 0.5 * th * b * S
        store[k] = dict(a=a, b=b, th=th, U=U.copy(), W=W.copy(), D=D, A=A, S=S,
                        rho=rho, wh=wh, uh=uh)
    return store


def two_measure(store, T, n):
    """Backward LINEAR sweeps for G^1, G^2 under the tilted measures."""
    dt = T / n
    sq = math.sqrt(dt)
    G = {1: np.zeros(n + 1), 2: np.zeros(n + 1)}
    out = [None] * n
    for k in range(n - 1, -1, -1):
        st = store[k]
        a, D, A = st['a'], st['D'], st['A']
        Phi_up = 1.0 + 0.5 * st['b'] * D * sq - A * dt
        Phi_dn = 1.0 - 0.5 * st['b'] * D * sq - A * dt
        newG = {}
        for i, eps in ((1, 1.0), (2, -1.0)):
            pu = 0.5 * (1.0 + eps * a * sq)
            pd = 0.5 * (1.0 - eps * a * sq)
            gu = G[i][1:]      # up children
            gd = G[i][:-1]     # down children
            newG[i] = a * dt + pu * Phi_up * gu + pd * Phi_dn * gd
        G = newG
        out[k] = (-(G[1] + G[2]), G[2] - G[1], G[1], G[2])
    return out


def cst(v):
    return lambda k, B: v * np.ones_like(B)


def cosmode(Th, kk):
    return lambda k, B: Th * 0.5 * (1.0 + np.cos(kk * B))


def rnd_markov(n, lo, hi, rng):
    tab = [rng.uniform(lo, hi, k + 1) for k in range(n + 1)]
    return lambda k, B: tab[k]


def compare(abar, beta, thet, T, n, label):
    st = solve_full_store(abar, beta, thet, T, n)
    if st is None:
        print("  %-46s : SCHEME FAILED" % label)
        return None
    tm = two_measure(st, T, n)
    eU = 0.0; eW = 0.0; Umax = -np.inf; Gmin = np.inf; wu = -np.inf
    for k in range(n):
        Uk, Wk = st[k]['U'], st[k]['W']
        U2, W2, G1, G2 = tm[k]
        eU = max(eU, np.max(np.abs(Uk - U2)))
        eW = max(eW, np.max(np.abs(Wk - W2)))
        Umax = max(Umax, Uk.max())
        Gmin = min(Gmin, G1.min(), G2.min())
        wu = max(wu, np.max(np.abs(Wk) - np.abs(Uk)))
    print("  %-46s : max|U_ric - U_2meas| = %.3e   max|W_ric - W_2meas| = %.3e"
          % (label, eU, eW))
    print("  %-46s   max U = %.3e (<=0?)   min G^i = %.3e (>=0?)   max(|W|-|U|) = %.3e (<=0?)"
          % ("", Umax, Gmin, wu))
    return eU, eW


def E1():
    print("=" * 92)
    print("A6-TM1  two-measure representation vs Riccati sweep -- Delta refinement")
    print("=" * 92)
    Th, L1, T = 1.0, 1.0, 4.0
    kk = math.sqrt(2 * 1.5 / T)
    for n in [100, 200, 400, 800, 1600]:
        compare(cosmode(Th, kk), cst(L1), cst(0.6), T, n,
                "cos-mode Th=1 L1=1 thbar=0.6 T=4 n=%d" % n)
    print()


def E2():
    print("=" * 92)
    print("A6-TM2  same check on random Markov-adapted coefficients, several regimes")
    print("=" * 92)
    rng = np.random.default_rng(2026)
    for (Th, L1, T, n) in [(1, 1, 3, 400), (2, 2, 3, 600), (1, 5, 2, 600), (3, 3, 2, 600)]:
        a = rnd_markov(n, 0.0, Th, rng); b = rnd_markov(n, 0.0, L1, rng)
        t = rnd_markov(n, -Th, Th, rng)
        compare(a, b, t, T, n, "random Markov Th=%d L1=%d T=%d n=%d" % (Th, L1, T, n))
    print()


def E3():
    print("=" * 92)
    print("A6-TM3  frozen control: D == 0, so Phi is deterministic and G^i = int abar e^{-int kappa}")
    print("=" * 92)
    for (a, b, t, T, n) in [(0.7, 0.9, -0.4, 3, 400), (0.5, 1.0, 0.8, 6, 400)]:
        compare(cst(a), cst(b), cst(t), T, n, "frozen (%.1f,%.1f,%.1f) T=%d n=%d" % (a, b, t, T, n))
    print()


if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else "all"
    if w in ("all", "1"): E1()
    if w in ("all", "2"): E2()
    if w in ("all", "3"): E3()
