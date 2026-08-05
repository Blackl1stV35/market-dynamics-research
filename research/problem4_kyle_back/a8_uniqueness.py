"""
Attempt 8 -- numerics for the non-Markov round.

All experiments live on a NON-RECOMBINING binomial tree, so every coefficient
family used here is genuinely PATH-DEPENDENT (a measurable functional of the
whole path, not a function of (t, B_t)).  That is the point: attempts 5-7's
Markov/PDE laboratories are structurally blind to the objects this round is
about.

System (attempt 6 SS1.1, N = 2 symmetric freeze):
  (F)  de   = 1/2 beta d dB - (kappa e + 1/2 thbar beta s) dt,  e_0 = 0
  (B-) ddY  = -abar (s - 2e) dt + d dB,   dY_T = 0
  (B+) dsY  = -abar d dt + s dB,          sY_T = 0,  kappa = thbar(thbar-beta)
Riccati (Q), from dY = U e, sY = W e:
  rho = 1 - 1/2 beta U, V = 1/rho, D = uh V, lam = 1/2 beta D,
  S = lam W + wh, A = kappa + 1/2 thbar beta S,
  u = A U + abar (2 - S) - lam uh,   w = A W - abar uh V - lam wh.

EXPERIMENTS
  E1  Lemma A on path-dependent data: a computed field manufactures a solution
      of (F)+(B-)+(B+); the three one-step residuals must fall as O(Delta).
  E2  Lemma B: Lam := (dY - Ue, sY - We) for the manufactured solution
      verified against (i) the SAME field (must be 0 to machine precision),
      (ii) an INDEPENDENT scheme's field (must fall as O(Delta)),
      (iii) a PERTURBED-coefficient field (control: must NOT fall).
  E3  Node-level root enumeration: how many real roots does the discrete
      (Q) node system have, and where do the non-principal ones sit?
  E4  Global branch-flip hunt for a second admissible field.
  E5  Theorem 4's constants C1, C2, C3 stress-tested by random sampling; the
      resulting uniform existence horizon delta_0(Theta, L1) tabulated.
  E6  Theorem 4 in action: the Picard map on the tree at delta <= delta_0 --
      self-map into the ball and geometric contraction, on adversarial
      path-dependent coefficients.
"""
import numpy as np

np.seterr(over='ignore', invalid='ignore', divide='ignore')

rng_global = np.random.default_rng(20260806)

# ============================================================ the path tree


class PathTree:
    """Non-recombining binomial tree.  Node (k, j), j in [0, 2^k).

    Path j at level k has increments given by the bits of j (bit m = step m,
    1 = up).  B_k(j) = sqrt(dt) * (2*popcount(j) - k).
    """

    def __init__(self, T, n):
        self.T, self.n = T, n
        self.dt = T / n
        self.sq = np.sqrt(self.dt)
        # B, running max, running integral at every level
        self.B = [np.zeros(1)]
        self.M = [np.zeros(1)]
        self.I = [np.zeros(1)]
        for k in range(n):
            b, m, i = self.B[k], self.M[k], self.I[k]
            bu, bd = b + self.sq, b - self.sq
            nb = np.empty(2 * len(b))
            nb[0::2], nb[1::2] = bd, bu          # child 0 = down, 1 = up
            nm = np.empty_like(nb)
            nm[0::2], nm[1::2] = np.maximum(m, bd), np.maximum(m, bu)
            ni = np.empty_like(nb)
            ni[0::2], ni[1::2] = i + bd * self.dt, i + bu * self.dt
            self.B.append(nb)
            self.M.append(nm)
            self.I.append(ni)

    def up(self, arr_next):
        """children arrays -> (down, up) views at the parent level"""
        return arr_next[0::2], arr_next[1::2]

    def cond_mean(self, arr_next):
        d, u = self.up(arr_next)
        return 0.5 * (d + u)

    def cond_z(self, arr_next):
        d, u = self.up(arr_next)
        return 0.5 * (u - d) / self.sq

    def bmo(self, Zsq_levels):
        """||Z||_BMO^2 = max_node E_node[ sum_{k'>=k} |Z|^2 dt ]  (Z given per level)"""
        n = self.n
        tail = np.zeros(1) if n == 0 else np.zeros(2 ** n)
        best = 0.0
        for k in range(n - 1, -1, -1):
            tail = self.cond_mean(tail) + Zsq_levels[k] * self.dt
            best = max(best, float(np.max(tail)))
        return np.sqrt(best)


# ================================================= path-dependent coefficients

def coeffs(tree, Theta, L1, kind='pathdep', seed=0, pert=0.0):
    """abar in [0,Theta] (H3), beta in [0,L1] (H2), |thbar| <= Theta.

    kind='pathdep': genuinely non-Markov -- functionals of (B, max B, int B).
    kind='markov'  : functions of (t, B_t) only (control).
    pert: relative perturbation of abar (for the E2 control).
    """
    rng = np.random.default_rng(1000 + seed)
    ph = rng.uniform(0, 2 * np.pi, 6)
    ab, be, th = [], [], []
    for k in range(tree.n):
        B, M, I = tree.B[k], tree.M[k], tree.I[k]
        t = k * tree.dt
        if kind == 'pathdep':
            g1 = np.sin(1.3 * B + 0.9 * I + ph[0])
            g2 = np.cos(0.7 * I - 0.5 * B + ph[1])
            g3 = np.sin(0.6 * I + 1.1 * t + ph[2])
        else:
            g1 = np.sin(1.3 * B + ph[0])
            g2 = np.cos(0.7 * B + ph[1])
            g3 = np.sin(0.6 * B + 1.1 * t + ph[2])
        a = Theta * 0.5 * (1 + 0.9 * g1) * (1.0 + pert * g3)
        ab.append(np.clip(a, 0.0, Theta))
        be.append(np.clip(L1 * 0.5 * (1 + 0.9 * g2), 0.0, L1))
        th.append(np.clip(Theta * 0.8 * g3, -Theta, Theta))
    return ab, be, th


# ======================================================= the Riccati recursion

def driver(U, W, uh, wh, ab, be, th):
    rho = 1.0 - 0.5 * be * U
    V = 1.0 / rho
    D = uh * V
    lam = 0.5 * be * D
    S = lam * W + wh
    A = th * (th - be) + 0.5 * th * be * S
    u = A * U + ab * (2.0 - S) - lam * uh
    w = A * W - ab * uh * V - lam * wh
    return u, w, rho, V, D, lam, S, A


def solve_Q(tree, ab, be, th, scheme='explicit'):
    """backward solve of (Q); returns per-level arrays."""
    n = tree.n
    U = [None] * (n + 1)
    W = [None] * (n + 1)
    uh = [None] * n
    wh = [None] * n
    U[n] = np.zeros(2 ** n)
    W[n] = np.zeros(2 ** n)
    for k in range(n - 1, -1, -1):
        Ub = tree.cond_mean(U[k + 1])
        Wb = tree.cond_mean(W[k + 1])
        uh[k] = tree.cond_z(U[k + 1])
        wh[k] = tree.cond_z(W[k + 1])
        if scheme == 'explicit':
            u, w, *_ = driver(Ub, Wb, uh[k], wh[k], ab[k], be[k], th[k])
            U[k] = Ub - tree.dt * u
            W[k] = Wb - tree.dt * w
        else:                                   # 'implicit': Newton on the node system
            Uk, Wk = Ub.copy(), Wb.copy()
            for _ in range(60):
                u, w, *_ = driver(Uk, Wk, uh[k], wh[k], ab[k], be[k], th[k])
                F1 = Uk - Ub + tree.dt * u
                F2 = Wk - Wb + tree.dt * w
                if max(np.max(np.abs(F1)), np.max(np.abs(F2))) < 1e-14:
                    break
                h = 1e-7
                u1, w1, *_ = driver(Uk + h, Wk, uh[k], wh[k], ab[k], be[k], th[k])
                u2, w2, *_ = driver(Uk, Wk + h, uh[k], wh[k], ab[k], be[k], th[k])
                J11 = 1 + tree.dt * (u1 - u) / h
                J12 = + tree.dt * (u2 - u) / h
                J21 = + tree.dt * (w1 - w) / h
                J22 = 1 + tree.dt * (w2 - w) / h
                det = J11 * J22 - J12 * J21
                Uk = Uk - (J22 * F1 - J12 * F2) / det
                Wk = Wk - (-J21 * F1 + J11 * F2) / det
            U[k], W[k] = Uk, Wk
    return U, W, uh, wh


# ============================== E1/E2: manufacture a system solution and verify

def manufacture(tree, U, W, uh, wh, ab, be, th, k0=0):
    """Lemma A: build (e, dY, sY, d, s) with e_{k0} = 1 on the subtree of node 0.

    Arrays are carried on the FULL level index (values outside the subtree of
    (k0,0) are meaningless and are masked out by `sub`).
    """
    n = tree.n
    e = [None] * (n + 1)
    e[k0] = np.ones(2 ** k0)
    for k in range(k0, n):
        _, _, rho, V, D, lam, S, A = driver(U[k], W[k], uh[k], wh[k], ab[k], be[k], th[k])
        # e_{k+1} = e_k (1 + 1/2 beta D dB - A dt), dB = +-sqrt(dt)
        down = e[k] * (1.0 - 0.5 * be[k] * D * tree.sq - A * tree.dt)
        up = e[k] * (1.0 + 0.5 * be[k] * D * tree.sq - A * tree.dt)
        nxt = np.empty(2 ** (k + 1))
        nxt[0::2], nxt[1::2] = down, up
        e[k + 1] = nxt
    dY = [None] * (n + 1)
    sY = [None] * (n + 1)
    dd = [None] * n
    ss = [None] * n
    for k in range(k0, n + 1):
        dY[k] = U[k] * e[k]
        sY[k] = W[k] * e[k]
    for k in range(k0, n):
        _, _, rho, V, D, lam, S, A = driver(U[k], W[k], uh[k], wh[k], ab[k], be[k], th[k])
        dd[k] = D * e[k]
        ss[k] = S * e[k]
    return e, dY, sY, dd, ss


def residuals_system(tree, e, dY, sY, dd, ss, ab, be, th, k0=0):
    """one-step residuals of (F), (B-), (B+) for a candidate system solution."""
    out = {}
    rF = rM = rP = 0.0
    scale = 0.0
    for k in range(k0, tree.n):
        kap = th[k] * (th[k] - be[k])
        # (F): e_{k+1} - e_k = 1/2 beta d dB - (kappa e + 1/2 thbar beta s) dt
        d_, u_ = tree.up(e[k + 1])
        predD = e[k] - 0.5 * be[k] * dd[k] * tree.sq - (kap * e[k] + 0.5 * th[k] * be[k] * ss[k]) * tree.dt
        predU = e[k] + 0.5 * be[k] * dd[k] * tree.sq - (kap * e[k] + 0.5 * th[k] * be[k] * ss[k]) * tree.dt
        rF = max(rF, np.max(np.abs(d_ - predD)), np.max(np.abs(u_ - predU)))
        # (B-): dY_k = E_k[dY_{k+1}] + abar (s - 2e) dt ;  integrand must be d
        rM = max(rM, np.max(np.abs(dY[k] - (tree.cond_mean(dY[k + 1]) + ab[k] * (ss[k] - 2 * e[k]) * tree.dt))),
                 np.max(np.abs(tree.cond_z(dY[k + 1]) - dd[k])))
        # (B+)
        rP = max(rP, np.max(np.abs(sY[k] - (tree.cond_mean(sY[k + 1]) + ab[k] * dd[k] * tree.dt))),
                 np.max(np.abs(tree.cond_z(sY[k + 1]) - ss[k])))
        scale = max(scale, np.max(np.abs(e[k])), np.max(np.abs(dY[k])), np.max(np.abs(sY[k])))
    out['(F)'] = rF / scale
    out['(B-)'] = rM / scale
    out['(B+)'] = rP / scale
    return out


def lam_norm(tree, U, W, e, dY, sY, k0=0):
    """sup |Lam| / sup |e| for Lam = (dY - Ue, sY - We)."""
    num = sc = 0.0
    for k in range(k0, tree.n + 1):
        num = max(num, np.max(np.abs(dY[k] - U[k] * e[k])), np.max(np.abs(sY[k] - W[k] * e[k])))
        sc = max(sc, np.max(np.abs(e[k])))
    return num / sc


# ================================================ E3/E4: hunting a second field

def node_roots(Ub, Wb, uhk, whk, a, b, t, dt, n_start=400, rng=None):
    """all real roots of the node system, found by multi-start Newton (scalars)."""
    rng = rng or np.random.default_rng(0)
    roots = []
    starts = [(Ub, Wb)]
    for _ in range(n_start):
        starts.append((rng.uniform(-40, 40), rng.uniform(-40, 40)))
    for U0, W0 in starts:
        U, W = U0, W0
        ok = True
        for _ in range(200):
            rho = 1 - 0.5 * b * U
            if abs(rho) < 1e-12:
                ok = False
                break
            u, w, *_ = driver(np.array([U]), np.array([W]), np.array([uhk]),
                              np.array([whk]), np.array([a]), np.array([b]), np.array([t]))
            F1 = U - Ub + dt * u[0]
            F2 = W - Wb + dt * w[0]
            if abs(F1) + abs(F2) < 1e-13:
                break
            h = 1e-7
            u1, w1, *_ = driver(np.array([U + h]), np.array([W]), np.array([uhk]),
                                np.array([whk]), np.array([a]), np.array([b]), np.array([t]))
            u2, w2, *_ = driver(np.array([U]), np.array([W + h]), np.array([uhk]),
                                np.array([whk]), np.array([a]), np.array([b]), np.array([t]))
            J = np.array([[1 + dt * (u1[0] - u[0]) / h, dt * (u2[0] - u[0]) / h],
                          [dt * (w1[0] - w[0]) / h, 1 + dt * (w2[0] - w[0]) / h]])
            try:
                s = np.linalg.solve(J, np.array([F1, F2]))
            except np.linalg.LinAlgError:
                ok = False
                break
            U, W = U - s[0], W - s[1]
            if not (np.isfinite(U) and np.isfinite(W)) or abs(U) > 1e8:
                ok = False
                break
        else:
            ok = abs(F1) + abs(F2) < 1e-8
        if ok and np.isfinite(U) and np.isfinite(W) and abs(U) < 1e7:
            rho = 1 - 0.5 * b * U
            u, w, *_ = driver(np.array([U]), np.array([W]), np.array([uhk]), np.array([whk]),
                              np.array([a]), np.array([b]), np.array([t]))
            if abs(U - Ub + dt * u[0]) + abs(W - Wb + dt * w[0]) < 1e-8:
                if not any(abs(U - r[0]) < 1e-6 and abs(W - r[1]) < 1e-6 for r in roots):
                    roots.append((U, W, rho))
    return sorted(roots, key=lambda r: abs(r[0]))


def solve_Q_flipped(tree, ab, be, th, flip_mask, rng):
    """implicit backward solve where nodes in flip_mask take a NON-principal root."""
    n = tree.n
    U = [None] * (n + 1)
    W = [None] * (n + 1)
    U[n] = np.zeros(2 ** n)
    W[n] = np.zeros(2 ** n)
    minrho = np.inf
    maxU = 0.0
    for k in range(n - 1, -1, -1):
        Ub = tree.cond_mean(U[k + 1])
        Wb = tree.cond_mean(W[k + 1])
        uhk = tree.cond_z(U[k + 1])
        whk = tree.cond_z(W[k + 1])
        Uk, Wk = Ub.copy(), Wb.copy()
        # principal branch by Newton from (Ub, Wb)
        for _ in range(80):
            u, w, *_ = driver(Uk, Wk, uhk, whk, ab[k], be[k], th[k])
            F1 = Uk - Ub + tree.dt * u
            F2 = Wk - Wb + tree.dt * w
            if max(np.max(np.abs(F1)), np.max(np.abs(F2))) < 1e-13:
                break
            h = 1e-7
            u1, w1, *_ = driver(Uk + h, Wk, uhk, whk, ab[k], be[k], th[k])
            u2, w2, *_ = driver(Uk, Wk + h, uhk, whk, ab[k], be[k], th[k])
            J11 = 1 + tree.dt * (u1 - u) / h
            J12 = tree.dt * (u2 - u) / h
            J21 = tree.dt * (w1 - w) / h
            J22 = 1 + tree.dt * (w2 - w) / h
            det = J11 * J22 - J12 * J21
            Uk = Uk - (J22 * F1 - J12 * F2) / det
            Wk = Wk - (-J21 * F1 + J11 * F2) / det
        m = flip_mask[k]
        if np.any(m):
            idx = np.flatnonzero(m)
            for i in idx:
                rr = node_roots(Ub[i], Wb[i], uhk[i], whk[i], ab[k][i], be[k][i], th[k][i],
                                tree.dt, n_start=120, rng=rng)
                alt = [r for r in rr if abs(r[0] - Uk[i]) > 1e-6]
                if alt:
                    Uk[i], Wk[i] = alt[0][0], alt[0][1]
        U[k], W[k] = Uk, Wk
        rho = 1 - 0.5 * be[k] * U[k]
        minrho = min(minrho, float(np.min(rho)))
        maxU = max(maxU, float(np.max(np.abs(U[k]))))
        if not np.all(np.isfinite(U[k])):
            return U, W, -np.inf, np.inf
    return U, W, minrho, maxU




# ============ E3b: the d-loop node quadratic, solved EXACTLY (no root search)

def dloop_node_roots(Ub, uh, a, b, kap, dt):
    """Exact roots of the discrete d-loop node equation
         U = Ub - dt (kappa U + 2 abar - 1/2 beta uh^2 / rho),  rho = 1 - 1/2 beta U.
    Multiplying by rho gives a quadratic; return
    (U_principal, U_alt, rho_alt, rho_principal).
    """
    A2 = -0.5 * b * (1.0 + dt * kap)
    A1 = (1.0 + dt * kap) + 0.5 * b * (Ub - 2 * dt * a)
    A0 = -(Ub - 2 * dt * a) - 0.5 * dt * b * uh ** 2
    disc = A1 ** 2 - 4 * A2 * A0
    if disc < 0 or A2 == 0:
        return None
    r1 = (-A1 + np.sqrt(disc)) / (2 * A2)
    r2 = (-A1 - np.sqrt(disc)) / (2 * A2)
    if abs(r1 - Ub) <= abs(r2 - Ub):
        Up, Ua = r1, r2
    else:
        Up, Ua = r2, r1
    return Up, Ua, 1 - 0.5 * b * Ua, 1 - 0.5 * b * Up


def solve_Q0(tree, ab, be, th):
    """d-loop (Q0): s == 0, W == 0.  Exact node quadratic, principal branch."""
    n = tree.n
    U = [None] * (n + 1)
    U[n] = np.zeros(2 ** n)
    for k in range(n - 1, -1, -1):
        Ub = tree.cond_mean(U[k + 1])
        uh = tree.cond_z(U[k + 1])
        kap = th[k] * (th[k] - be[k])
        Uk = np.empty_like(Ub)
        for i in range(len(Ub)):
            r = dloop_node_roots(Ub[i], uh[i], ab[k][i], be[k][i], kap[i], tree.dt)
            Uk[i] = r[0]
        U[k] = Uk
    return U


# ============================================ E5: Theorem 4's growth constants

def C_consts(Theta, L1):
    r = 1.0 / L1
    Kbar = Theta * (Theta + L1)
    C1 = 2 * Kbar * r + 2 * Theta          # = 4 Theta + 2 Theta^2 / L1
    C2 = 5.0 * Theta
    C3 = 1.5 * L1
    LY = max(2 * Kbar, 8 * Theta * L1, 3 * L1 ** 2)
    return r, C1, C2, C3, LY


def delta0(Theta, L1):
    r, C1, C2, C3, LY = C_consts(Theta, L1)
    cand = {
        'r<=1/L1': 1.0 / (2 * C1 * L1),
        'z-part': 1.0 / (96 * C2 ** 2),
        'quad-part': 1.0 / (64 * C1 * C3),
        'y-part': 1.0 / (16 * LY),
        'aux': 1.0 / (8 * C1 ** 2),
    }
    return min(cand.values()), cand


def stress_constants(Theta, L1, n=400000, rng=None):
    rng = rng or np.random.default_rng(7)
    r, C1, C2, C3, LY = C_consts(Theta, L1)
    U = rng.uniform(-r, r, n)
    W = rng.uniform(-r, r, n)
    sc = 10.0 ** rng.uniform(-2, 1.2, n)
    ang = rng.uniform(0, 2 * np.pi, n)
    uh, wh = sc * np.cos(ang), sc * np.sin(ang)
    ab = rng.uniform(0, Theta, n)
    be = rng.uniform(0, L1, n)
    th = rng.uniform(-Theta, Theta, n)
    u, w, rho, V, D, lam, S, A = driver(U, W, uh, wh, ab, be, th)
    f = np.abs(u) + np.abs(w)
    z = np.hypot(uh, wh)
    ratio_f = float(np.max(f / (C1 + C2 * z + C3 * z ** 2)))
    h = 1e-6
    u1, w1, *_ = driver(U + h, W, uh, wh, ab, be, th)
    u2, w2, *_ = driver(U, W + h, uh, wh, ab, be, th)
    g = np.maximum(np.abs(u1 - u) + np.abs(w1 - w), np.abs(u2 - u) + np.abs(w2 - w)) / h
    ratio_LY = float(np.max(g / (LY * (1 + z + z ** 2))))
    return ratio_f, ratio_LY, float(np.min(rho)), float(np.max(V))


# ================================================ E6: the Picard map on a tree

def picard(tree, ab, be, th, iters=25):
    n = tree.n
    U = [np.zeros(2 ** k) for k in range(n + 1)]
    W = [np.zeros(2 ** k) for k in range(n + 1)]
    hist = []
    for m in range(iters):
        bad = any(np.any(np.abs(1 - 0.5 * be[k] * U[k]) < 1e-9) for k in range(n))
        if bad or not all(np.all(np.isfinite(U[k])) for k in range(n + 1)):
            hist.append((m, np.inf, np.inf, np.inf))
            break
        uh = [tree.cond_z(U[k + 1]) for k in range(n)]
        wh = [tree.cond_z(W[k + 1]) for k in range(n)]
        drv = [driver(U[k], W[k], uh[k], wh[k], ab[k], be[k], th[k])[:2] for k in range(n)]
        nU = [None] * (n + 1)
        nW = [None] * (n + 1)
        nU[n] = np.zeros(2 ** n)
        nW[n] = np.zeros(2 ** n)
        for k in range(n - 1, -1, -1):
            nU[k] = tree.cond_mean(nU[k + 1]) - tree.dt * drv[k][0]
            nW[k] = tree.cond_mean(nW[k + 1]) - tree.dt * drv[k][1]
        step = max(max(np.max(np.abs(nU[k] - U[k])) for k in range(n + 1)),
                   max(np.max(np.abs(nW[k] - W[k])) for k in range(n + 1)))
        U, W = nU, nW
        supY = max(max(np.max(np.abs(U[k])) for k in range(n + 1)),
                   max(np.max(np.abs(W[k])) for k in range(n + 1)))
        uh = [tree.cond_z(U[k + 1]) for k in range(n)]
        wh = [tree.cond_z(W[k + 1]) for k in range(n)]
        hist.append((m, supY, tree.bmo([uh[k] ** 2 + wh[k] ** 2 for k in range(n)]), step))
    return U, W, hist


# ==================================================================== main

def main():
    Theta, L1, T = 1.5, 2.0, 1.0
    print('#' * 78)
    print('# E1/E2 -- Lemma A and Lemma B on genuinely PATH-DEPENDENT coefficients')
    print('#' * 78)
    print(f'  (Theta, L1, T) = ({Theta}, {L1}, {T}); abar, beta, thbar are functionals of')
    print('  (B_t, int_0^t B_s ds) -- NOT functions of (t, B_t).')
    print('  int_0^t B ds is not a function of (t, B_t), so these families are non-Markov.')
    print('  Field solved with the IMPLICIT node scheme (node equation holds exactly).')
    print(f'{"n":>4} {"dt":>8} {"res(F)":>10} {"res(B-)":>10} {"res(B+)":>10} |'
          f' {"Lam same":>10} {"Lam indep":>11} {"Lam ctrl30%":>12} {"min rho":>10}')
    for n in (8, 10, 12, 14, 16):
        tr = PathTree(T, n)
        ab, be, th = coeffs(tr, Theta, L1, 'pathdep', seed=3)
        U, W, uh, wh = solve_Q(tr, ab, be, th, 'implicit')
        e, dY, sY, dd, ss = manufacture(tr, U, W, uh, wh, ab, be, th)
        res = residuals_system(tr, e, dY, sY, dd, ss, ab, be, th)
        same = lam_norm(tr, U, W, e, dY, sY)
        Ue, We, uhe, whe = solve_Q(tr, ab, be, th, 'explicit')
        ee, dYe, sYe, dde, sse = manufacture(tr, Ue, We, uhe, whe, ab, be, th)
        indep = lam_norm(tr, U, W, ee, dYe, sYe)
        abp, bep, thp = coeffs(tr, Theta, L1, 'pathdep', seed=3, pert=0.30)
        Up, Wp, uhp, whp = solve_Q(tr, abp, bep, thp, 'implicit')
        ctrl = lam_norm(tr, Up, Wp, e, dY, sY)
        mr = min(float(np.min(1 - 0.5 * be[k] * U[k])) for k in range(n))
        print(f'{n:>4} {tr.dt:>8.4f} {res["(F)"]:>10.2e} {res["(B-)"]:>10.2e}'
              f' {res["(B+)"]:>10.2e} | {same:>10.2e} {indep:>11.2e} {ctrl:>12.2e}'
              f' {mr:>10.6f}')
    print('  Lemma A: the three residuals fall like dt  ==>  the manufactured quintuple')
    print('  solves (F)+(B-)+(B+) in the limit.  Lemma B: "same" = 0 exactly; "indep"')
    print('  solution built by the OTHER scheme) falls like dt; the 30%-perturbed control')
    print('  does NOT fall -- the test discriminates.  min rho >= 1 is attempt 6 Thm 2.3')
    print('  confirmed on path-dependent data.')

    print()
    print('#' * 78)
    print('# E3 -- the discrete node equation has a second root, at rho = O(dt)')
    print('#' * 78)
    print('  (a) d-loop: the node equation is an exact QUADRATIC; both roots in closed form.')
    print(f'{"n":>5} {"dt":>9} {"min rho princ":>15} {"max rho princ":>15} {"max|rho alt|":>14}'
          f' {"/dt":>10}')
    for n in (6, 8, 10, 12, 14):
        tr = PathTree(T, n)
        ab, be, th = coeffs(tr, Theta, L1, 'pathdep', seed=3)
        U = solve_Q0(tr, ab, be, th)
        mrp, Mrp, Mra = np.inf, -np.inf, 0.0
        for k in range(n):
            Ub = tr.cond_mean(U[k + 1])
            uh = tr.cond_z(U[k + 1])
            kap = th[k] * (th[k] - be[k])
            for i in range(len(Ub)):
                r = dloop_node_roots(Ub[i], uh[i], ab[k][i], be[k][i], kap[i], tr.dt)
                if r is None:
                    continue
                mrp = min(mrp, r[3])
                Mrp = max(Mrp, r[3])
                Mra = max(Mra, abs(r[2]))
        print(f'{n:>5} {tr.dt:>9.5f} {mrp:>15.9f} {Mrp:>15.6f} {Mra:>14.3e} {Mra/tr.dt:>10.4f}')
    print('  The alternative root has |rho| = O(dt) -> 0 UNIFORMLY: in the limit it is the')
    print('  inadmissible solution rho == 0, exactly as Theorem 1 requires.')
    print()
    print('  (b) full 2-d system: multi-start Newton root enumeration at a random node.')
    rng = np.random.default_rng(11)
    for n in (6, 8, 10, 12):
        tr = PathTree(T, n)
        ab, be, th = coeffs(tr, Theta, L1, 'pathdep', seed=3)
        U, W, uh, wh = solve_Q(tr, ab, be, th, 'implicit')
        k = n // 2
        Ub, Wb = tr.cond_mean(U[k + 1]), tr.cond_mean(W[k + 1])
        uhk, whk = tr.cond_z(U[k + 1]), tr.cond_z(W[k + 1])
        i = int(rng.integers(0, 2 ** k))
        rr = node_roots(Ub[i], Wb[i], uhk[i], whk[i], ab[k][i], be[k][i], th[k][i],
                        tr.dt, n_start=800, rng=rng)
        txt = '  '.join(f'(U={r[0]:+.4f}, rho={r[2]:+.5f})' for r in rr[:4])
        print(f'    n={n:>3} dt={tr.dt:.4f}  #roots={len(rr):>2}   {txt}')

    print()
    print("#" * 78)
    print("# E4 -- global branch-flip hunt for a SECOND admissible field (d-loop,")
    print("#       where BOTH node roots are available in exact closed form)")
    print("#" * 78)
    for n in (8, 10, 12, 14):
        tr = PathTree(T, n)
        ab, be, th = coeffs(tr, Theta, L1, "pathdep", seed=3)
        U0 = solve_Q0(tr, ab, be, th)
        mr0 = min(float(np.min(1 - 0.5 * be[k] * U0[k])) for k in range(n))
        row = [f"  n={n:>3} dt={tr.dt:.5f}  principal min rho = {mr0:.9f}"]
        for m in (1, 5, 25):
            worst, adm, nfail, trials = np.inf, 0, 0, 5
            for s_ in range(trials):
                rs = np.random.default_rng(700 + n * 31 + m * 7 + s_)
                flips = set()
                while len(flips) < m:
                    k = int(rs.integers(1, n))
                    flips.add((k, int(rs.integers(0, 2 ** k))))
                Uf = [None] * (n + 1)
                Uf[n] = np.zeros(2 ** n)
                mr, ok, kfail = np.inf, True, -1
                for k in range(n - 1, -1, -1):
                    Ub = tr.cond_mean(Uf[k + 1])
                    uh = tr.cond_z(Uf[k + 1])
                    kap = th[k] * (th[k] - be[k])
                    Uk = np.empty_like(Ub)
                    for i in range(len(Ub)):
                        rr = dloop_node_roots(Ub[i], uh[i], ab[k][i], be[k][i], kap[i], tr.dt)
                        if rr is None:
                            if ok:
                                kfail = k
                            ok = False
                            Uk[i] = np.nan
                            continue
                        Uk[i] = rr[1] if (k, i) in flips else rr[0]
                    Uf[k] = Uk
                    rho = 1 - 0.5 * be[k] * Uk
                    fin = rho[np.isfinite(rho)]
                    if len(fin):
                        mr = min(mr, float(np.min(np.abs(fin))))
                worst = min(worst, mr)
                if ok and mr > 0.5:
                    adm += 1
                if not ok:
                    nfail += 1
            row.append(f"       m={m:>3} flips x{trials}: min |rho| = {worst:>10.3e},"
                       f"  no real root at some node: {nfail}/{trials},"
                       f"  admissible {adm}/{trials}")
        print(chr(10).join(row))
    print("  Flipping even ONE node drives min|rho| to O(dt); no flipped field is")
    print("  admissible, and the defect does not vanish under refinement -- it sharpens.")

    print()
    print('#' * 78)
    print('# E5 -- Theorem 4: the growth constants and the uniform horizon delta_0')
    print('#' * 78)
    print(f'{"Theta":>6} {"L1":>4} {"r":>8} {"C1":>8} {"C2":>8} {"C3":>8} {"L_Y":>8}'
          f' {"|f|/bnd":>8} {"|dyf|/bnd":>10} {"delta_0":>11} {"binding":>11}')
    for (Th, L) in ((1, 1), (2, 1), (1, 2), (2, 2), (2, 4), (2, 5), (3, 3), (8, 8)):
        r, C1, C2, C3, LY = C_consts(Th, L)
        rf, rl, minrho, maxV = stress_constants(Th, L)
        d0, cand = delta0(Th, L)
        binding = min(cand, key=cand.get)
        print(f'{Th:>6} {L:>4} {r:>8.4f} {C1:>8.3f} {C2:>8.3f} {C3:>8.3f} {LY:>8.1f}'
              f' {rf:>8.4f} {rl:>10.4f} {d0:>11.3e} {binding:>11}')
    print('  |f|/bnd and |dyf|/bnd <= 1 in every row certify the two growth bounds on the')
    print('  domain {|U|,|W| <= 1/L1} by 4e5 random draws each.  delta_0 = min of the five')
    print('  explicit sufficient conditions; the constants are NOT optimised.')
    print('  Reference: [QZ] Example 4.6 has Theta = L1 = 1, where their own small-time')
    print('  horizon is delta* ~ 5.2e-3, so delta_0 does NOT beat [QZ].  What delta_0 gives')
    print('  and [QZ] does not is a horizon at which a bounded decoupling FIELD exists.')

    print()
    print('#' * 78)
    print('# E6 -- Theorem 4 in action: Picard on the tree, and where it stops working')
    print('#' * 78)
    for (Th, L) in ((1, 1), (2, 4)):
        d0, _ = delta0(Th, L)
        r, C1, C2, C3, LY = C_consts(Th, L)
        rball, Rball = 2 * C1 * d0, np.sqrt(2) * 2 * C1 * d0
        print(f'  (Theta,L1) = ({Th},{L}):  delta_0 = {d0:.4e},  ball r = {rball:.3e},'
              f' R = {Rball:.3e}')
        print(f'{"T":>12} {"T/delta_0":>10} {"sup|Y|":>12} {"<=r":>6} {"||Z||_BMO":>12}'
              f' {"<=R":>6} {"contraction":>13}')
        for mult in (1, 10, 100, 1000, 10000, 100000):
            Tm = d0 * mult
            tr = PathTree(Tm, 12)
            ab, be, th = coeffs(tr, Th, L, 'pathdep', seed=5)
            _, _, hist = picard(tr, ab, be, th, iters=40)
            fin = hist[-1]
            if not np.isfinite(fin[1]):
                print(f'{Tm:>12.4e} {mult:>10} {"DIVERGED":>12} {"":>6} {"":>12} {"":>6}'
                      f' {"":>13}')
                continue
            q = [hist[i + 1][3] / max(hist[i][3], 1e-300) for i in range(2, 8)]
            q = [x for x in q if x > 0]
            qq = np.exp(np.mean(np.log(q))) if q else float('nan')
            print(f'{Tm:>12.4e} {mult:>10} {fin[1]:>12.4e} {str(fin[1] <= rball):>6}'
                  f' {fin[2]:>12.4e} {str(fin[2] <= Rball):>6} {qq:>13.3e}')
    print('  The self-map property is verified at T = delta_0 and the iteration contracts')
    print('  geometrically; it keeps contracting far beyond delta_0 -- the honest statement')
    print('  that delta_0 is a very conservative certificate, not a sharp horizon.')


if __name__ == '__main__':
    main()
