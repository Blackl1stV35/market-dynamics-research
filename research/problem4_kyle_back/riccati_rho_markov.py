"""
Attempt 5, Gap G1' -- RECOMBINING (Markov) binomial lab for the Riccati weight
rho = 1 - beta*U/2.

Coefficients (alphabar, beta, thetabar) are arbitrary adapted functions of the node
(k, j) of a CRR walk, j = number of up-moves.  Because they are Markov, the solution
(U, W) of the Riccati BSDE is Markov too, so the recombining recursion is exact for
that filtration -- and n can be pushed to thousands (Delta -> 0, T large), which the
path-dependent tree of riccati_rho_g1prime.py cannot.

Same equations as riccati_rho_g1prime.py.  Run: python riccati_rho_markov.py
"""
import numpy as np
import math, sys

# ---------------------------------------------------------------------------
# d-loop Riccati  (S == 0):  u = kappa U + 2 abar - lam uhat,  lam = beta uhat/(2 rho)
# ---------------------------------------------------------------------------

def dloop(abar, beta, thet, T, n):
    """abar/beta/thet: callables (k, jarr) -> array, or (n+1)-lists of arrays of length k+1."""
    dt = T / n
    sq = math.sqrt(dt)
    U = np.zeros(n + 1)          # layer n
    Umin = np.inf; Umax = -np.inf
    rmin = np.inf; rmax = -np.inf
    for k in range(n - 1, -1, -1):
        Ubar = 0.5 * (U[1:] + U[:-1])
        uh = (U[1:] - U[:-1]) / (2.0 * sq)
        a = abar(k); b = beta(k); th = thet(k)
        kap = th * (th - b)
        P = Ubar - 2.0 * a * dt
        q = 0.5 * b * uh ** 2 * dt
        a2 = 0.5 * b * (1.0 + kap * dt)
        b2 = -((1.0 + kap * dt) + 0.5 * b * P)
        c2 = P + q
        disc = b2 ** 2 - 4.0 * a2 * c2
        if np.any(disc < 0):
            return None, "complex root at layer %d (Delta=%.3g)" % (k, dt), None
        small = np.abs(a2) < 1e-14
        Un = np.where(small, -c2 / np.where(np.abs(b2) < 1e-300, 1.0, b2),
                      2.0 * c2 / (-b2 + np.sqrt(np.maximum(disc, 0.0))))
        U = Un
        rho = 1.0 - 0.5 * b * U
        Umin = min(Umin, U.min()); Umax = max(Umax, U.max())
        rmin = min(rmin, rho.min()); rmax = max(rmax, rho.max())
    return (rmin, rmax, Umin, Umax), None, U


# ---------------------------------------------------------------------------
# full two-sector Riccati
# ---------------------------------------------------------------------------

def full(abar, beta, thet, T, n, iters=300, tol=1e-12):
    dt = T / n
    sq = math.sqrt(dt)
    U = np.zeros(n + 1); W = np.zeros(n + 1)
    rmin = np.inf; rmax = -np.inf; Smax = -np.inf; Smin = np.inf; Wabs = 0.0
    for k in range(n - 1, -1, -1):
        Ubar = 0.5 * (U[1:] + U[:-1]); Wbar = 0.5 * (W[1:] + W[:-1])
        uh = (U[1:] - U[:-1]) / (2.0 * sq); wh = (W[1:] - W[:-1]) / (2.0 * sq)
        a = abar(k); b = beta(k); th = thet(k)
        kap = th * (th - b)
        u_cur = Ubar.copy(); w_cur = Wbar.copy()
        ok = True
        for _ in range(iters):
            rho = 1.0 - 0.5 * b * u_cur
            if np.any(rho <= 1e-9):
                ok = False; break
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
                ok = False; break
            small = np.abs(a2) < 1e-14
            u_new = np.where(small, -c2 / np.where(np.abs(b2) < 1e-300, 1.0, b2),
                             2.0 * c2 / (-b2 + np.sqrt(np.maximum(disc, 0.0))))
            rho_n = 1.0 - 0.5 * b * u_new
            if np.any(rho_n <= 1e-9):
                ok = False; break
            Vn = 1.0 / rho_n
            lamn = 0.5 * b * uh * Vn
            den = 1.0 + (kap + 0.5 * th * b * (lamn * w_cur + wh)) * dt
            w_new = (Wbar + (a * uh * Vn + lamn * wh) * dt) / den
            err = max(np.max(np.abs(u_new - u_cur)), np.max(np.abs(w_new - w_cur)))
            u_cur, w_cur = u_new, w_new
            if err < tol:
                break
        if not ok:
            return None, "rho collapse / complex root at layer %d (Delta=%.3g)" % (k, dt)
        U = u_cur; W = w_cur
        rho = 1.0 - 0.5 * b * U
        lam = 0.5 * b * uh / rho
        S = lam * W + wh
        rmin = min(rmin, rho.min()); rmax = max(rmax, rho.max())
        Smax = max(Smax, S.max()); Smin = min(Smin, S.min())
        Wabs = max(Wabs, np.max(np.abs(W)))
    return (rmin, rmax, Smin, Smax, Wabs), None


# ---------------------------------------------------------------------------
# coefficient builders
# ---------------------------------------------------------------------------

def cst(v):
    return lambda k: v


def rnd_markov(n, lo, hi, rng):
    tab = [rng.uniform(lo, hi, k + 1) for k in range(n + 1)]
    return lambda k: tab[k]


def prop52_alpha(Th, L1, T, n, theta):
    """abar_t = Th * 1{e_t D_t < 0} for Prop 5.2's family, expressed on the recombining
    tree. e_t = (L1/2) B_{t ^ thetaT}, D_t = B_t, so for t <= thetaT the indicator is 0
    (e D = (L1/2)B^2 >= 0) and for t > thetaT it is 1{sign(B_{thetaT}) sign(B_t) < 0},
    which is NOT a function of B_t alone.  Handled exactly below by carrying the sign of
    B_{thetaT} as a second (3-valued) state; see prop52_run."""
    raise NotImplementedError


def prop52_run(Th, L1, T, n, theta):
    """d-loop Riccati for Prop 5.2's family, with the 3-valued extra state
    s = sign(B_{thetaT}) in {-1, 0, +1} after the switch.  Returns (min rho, max rho)."""
    dt = T / n; sq = math.sqrt(dt)
    ks = int(round(theta * n))
    if ks % 2 == 0:
        ks += 1          # keep ks ODD so that B_{ks} != 0 a.s. on the tree; the s = 0
                         # branch is a pure lattice artifact (P(B_t = 0) = 0 in continuum)
    if ks < 1 or ks >= n:
        return None
    # --- phase 2: t in [t_ks, T].  beta = 0 => rho == 1, and U solves the LINEAR BSDE
    #     dU = 2 abar dt + uhat dB  (kappa = 0), abar = Th*1{s*B_t<0}.
    #     Three independent recursions, one per s.
    Uend = {}
    for s in (-1, 0, 1):
        U = np.zeros(n + 1)
        for k in range(n - 1, ks - 1, -1):
            Ubar = 0.5 * (U[1:] + U[:-1])
            j = np.arange(k + 1)
            B = (2 * j - k) * sq
            ind = (s * B < 0).astype(float) if s != 0 else np.zeros(k + 1)
            U = Ubar - 2.0 * Th * ind * dt
        Uend[s] = U            # array of length ks+1 indexed by j at layer ks
    # --- phase 1: t in [0, t_ks).  abar = 0, beta = L1, kappa = 0
    #     terminal value at layer ks: U_{ks}(j) = Uend[sign(B_{ks}(j))](j)
    j = np.arange(ks + 1)
    Bks = (2 * j - ks) * sq
    sgn = np.sign(Bks).astype(int)
    U = np.array([Uend[int(sgn[i])][i] for i in range(ks + 1)])
    rho = 1.0 - 0.5 * L1 * U
    rmin = rho.min(); rmax = rho.max()
    for k in range(ks - 1, -1, -1):
        Ubar = 0.5 * (U[1:] + U[:-1])
        uh = (U[1:] - U[:-1]) / (2.0 * sq)
        P = Ubar
        q = 0.5 * L1 * uh ** 2 * dt
        a2 = 0.5 * L1
        b2 = -(1.0 + 0.5 * L1 * P)
        c2 = P + q
        disc = b2 ** 2 - 4.0 * a2 * c2
        if np.any(disc < 0):
            return None
        U = 2.0 * c2 / (-b2 + np.sqrt(np.maximum(disc, 0.0)))
        rho = 1.0 - 0.5 * L1 * U
        rmin = min(rmin, rho.min()); rmax = max(rmax, rho.max())
    return rmin, rmax, U[0]


def prop52_certificate(Th, L1, T, n, theta):
    """<(I-T)d,d>/||d||^2 for d == 1, on the same exact discrete filtration.
    <Td,d> = -2 int_0^T E[abar_u e_u D_u] du with D = B, e = (L1/2)B_{u ^ thetaT}.
    All expectations are exact binomial sums."""
    dt = T / n; sq = math.sqrt(dt)
    ks = int(round(theta * n))
    if ks % 2 == 0:
        ks += 1
    from math import comb
    tot = 0.0
    # u <= t_ks : abar = 0  -> no contribution
    # u > t_ks  : abar = Th 1{B_ks B_u < 0}, e_u = (L1/2) B_ks, D_u = B_u
    #   E[abar e D] = Th (L1/2) E[ B_ks B_u 1{B_ks B_u<0} ] = -Th (L1/2) E[(B_ks B_u)^-]
    for k in range(ks, n):
        # joint law of (B_ks, B_u) with u = k*dt : B_u = B_ks + (B_u - B_ks)
        m = k - ks
        acc = 0.0
        for i in range(ks + 1):
            p1 = comb(ks, i) * 2.0 ** (-ks)
            b1 = (2 * i - ks) * sq
            for l in range(m + 1):
                p2 = comb(m, l) * 2.0 ** (-m)
                b2v = b1 + (2 * l - m) * sq
                pr = b1 * b2v
                if pr < 0:
                    acc += p1 * p2 * pr
        tot += -2.0 * Th * 0.5 * L1 * acc * dt   # acc = E[B_ks B_u 1{<0}] (negative)
    Td_ip = tot                                  # <Td, d>
    return 1.0 - Td_ip / T


def Jfun(m):
    R = math.sqrt(m)
    return (2.0 / math.pi) * (R ** 3 / 3.0 + (R ** 2 / 2.0) * math.atan(1.0 / R)
                              + (R - math.atan(R)) / 2.0) - R ** 2 / 2.0


C0 = max((th ** 2 * Jfun((1 - th) / th), th) for th in np.linspace(1e-4, 1 - 1e-4, 200000))


# ---------------------------------------------------------------------------
def E1():
    print("=" * 84)
    print("M1  d-loop, Markov-adapted random coefficients, FINE Delta and LONG horizons")
    print("=" * 84)
    rng = np.random.default_rng(101)
    for (Th, L1, T, n, nd) in [(1, 1, 3, 300, 40), (1, 1, 12, 600, 30), (1, 1, 40, 800, 20),
                               (1, 1, 100, 1000, 12), (2, 2, 40, 1200, 10), (1, 5, 40, 1600, 8),
                               (3, 3, 60, 2000, 5)]:
        rmin = np.inf; rmax = -np.inf; fails = 0
        for _ in range(nd):
            a = rnd_markov(n, 0.0, Th, rng); b = rnd_markov(n, 0.0, L1, rng)
            t = rnd_markov(n, -Th, Th, rng)
            out, err, _ = dloop(a, b, t, T, n)
            if err:
                fails += 1; continue
            rmin = min(rmin, out[0]); rmax = max(rmax, out[1])
        print("  Th=%d L1=%d T=%3d n=%4d (Delta=%.4f) draws=%2d : min rho = %.12f  max rho = %9.3f  fails=%d"
              % (Th, L1, T, n, T / n, nd, rmin, rmax, fails))
    print()


def E2():
    print("=" * 84)
    print("M2  Delta-refinement of the sub-1 readings seen on the coarse path-dependent tree")
    print("=" * 84)
    rng = np.random.default_rng(5)
    Th, L1, T = 2, 2, 6
    for n in [10, 20, 40, 80, 160, 320, 640, 1280]:
        rmin = np.inf; fails = 0
        r2 = np.random.default_rng(5)
        for _ in range(20):
            a = rnd_markov(n, 0.0, Th, r2); b = rnd_markov(n, 0.0, L1, r2)
            t = rnd_markov(n, -Th, Th, r2)
            out, err, _ = dloop(a, b, t, T, n)
            if err:
                fails += 1; continue
            rmin = min(rmin, out[0])
        print("  n=%5d Delta=%.4f : min rho = %.12f   fails=%d" % (n, T / n, rmin, fails))
    print()


def E3():
    print("=" * 84)
    print("M3  Prop 5.2 family: certificate  vs  min rho, INCLUDING the optimal theta*=0.0861")
    print("    (attempt 4 could not resolve theta* on its coarse tree)")
    print("=" * 84)
    c0, th0 = C0
    print("    c0 = %.10f at theta* = %.6f ;  T_c = 1/(Th L1 c0) = %.4f at Th=L1=1" % (c0, th0, 1 / c0))
    for (Th, L1, T, theta, n) in [(1, 1, 3, 0.25, 200), (1, 1, 12, 0.25, 200),
                                  (1, 1, 40, 0.25, 200), (1, 1, 40, th0, 232),
                                  (1, 1, 60, th0, 232), (1, 1, 100, th0, 232),
                                  (2, 2, 40, th0, 232)]:
        cert = prop52_certificate(Th, L1, T, n, theta)
        closed = 1.0 - Th * L1 * T * theta ** 2 * Jfun((1 - theta) / theta)
        out = prop52_run(Th, L1, T, n, theta)
        if out is None:
            print("  Th=%d L1=%d T=%3d theta=%.4f n=%d : RICCATI FAILED" % (Th, L1, T, theta, n))
            continue
        print("  Th=%d L1=%d T=%3d theta=%.4f n=%3d : cert(tree) = %9.4f  cert(closed) = %9.4f"
              "   min rho = %.12f  max rho = %8.4f" % (Th, L1, T, theta, n, cert, closed, out[0], out[1]))
    print()


def E4():
    print("=" * 84)
    print("M4  FULL two-sector system: min rho and range of S = s/e (rho>=1 iff abar(2-S) mass >=0)")
    print("=" * 84)
    rng = np.random.default_rng(77)
    # frozen validation
    n = 200; T = 3
    out, err = full(cst(0.7), cst(0.9), cst(-0.4), T, n)
    print("  frozen check (abar,beta,thetabar)=(0.7,0.9,-0.4): min rho=%.9f max rho=%.6f  "
          "S in [%.2e, %.2e]  max|W|=%.2e" % (out[0], out[1], out[2], out[3], out[4]))
    for (Th, L1, T, n, nd) in [(1, 1, 3, 200, 20), (1, 1, 12, 300, 15), (1, 1, 40, 400, 10),
                               (2, 2, 12, 400, 10), (1, 5, 12, 500, 8)]:
        rmin = np.inf; smax = -np.inf; smin = np.inf; fails = 0
        for _ in range(nd):
            a = rnd_markov(n, 0.0, Th, rng); b = rnd_markov(n, 0.0, L1, rng)
            t = rnd_markov(n, -Th, Th, rng)
            o, err = full(a, b, t, T, n)
            if err:
                fails += 1; continue
            rmin = min(rmin, o[0]); smin = min(smin, o[2]); smax = max(smax, o[3])
        print("  Th=%d L1=%d T=%2d n=%3d draws=%2d : min rho = %.12f   S in [%.4f, %.4f]  fails=%d"
              % (Th, L1, T, n, nd, rmin, smin, smax, fails))
    print()


def E5():
    print("=" * 84)
    print("M5  FULL system, adversarial: maximise max S (need S>2 somewhere to threaten rho>=1)")
    print("=" * 84)
    rng = np.random.default_rng(23)
    for (Th, L1, T, n) in [(1, 1, 6, 40), (1, 1, 20, 60), (2, 2, 20, 60), (1, 5, 20, 60)]:
        a_t = [rng.uniform(0, Th, k + 1) for k in range(n + 1)]
        b_t = [rng.uniform(0, L1, k + 1) for k in range(n + 1)]
        t_t = [rng.uniform(-Th, Th, k + 1) for k in range(n + 1)]
        A = lambda k: a_t[k]; B = lambda k: b_t[k]; Th_ = lambda k: t_t[k]

        def obj():
            o, err = full(A, B, Th_, T, n)
            if err:
                return -np.inf, np.inf
            return o[3], o[0]
        best, brho = obj()
        step = 0.7
        for it in range(3000):
            k = rng.integers(0, n); j = rng.integers(0, k + 1)
            which = rng.integers(0, 3)
            tab, lo, hi = [(a_t, 0.0, Th), (b_t, 0.0, L1), (t_t, -Th, Th)][which]
            old = tab[k][j]
            tab[k][j] = np.clip(old + rng.normal(0, step) * (hi - lo), lo, hi)
            cand, crho = obj()
            if cand > best:
                best, brho = cand, crho
            else:
                tab[k][j] = old
            if it % 900 == 899:
                step *= 0.5
        print("  Th=%d L1=%d T=%2d n=%d : max S found = %.6f   (min rho there = %.9f)"
              % (Th, L1, T, n, best, brho))
    print()


if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else "all"
    if w in ("all", "1"): E1()
    if w in ("all", "2"): E2()
    if w in ("all", "3"): E3()
    if w in ("all", "4"): E4()
    if w in ("all", "5"): E5()
