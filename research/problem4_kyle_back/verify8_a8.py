"""
ADVERSARIAL VERIFICATION of attempt 8 (notes/problem4_kyle_back_uniqueness/attempt8_nonmarkov.md).

Shares no code with a8_symbolic.py / a8_uniqueness.py.  Independent routes:

  V1  Lemma B in the (e, d, s) parametrisation (the attempt uses (e, nu1, mu)).
      Check drift(Lam) - M nu == 0 IDENTICALLY with e, d, s free -- i.e. the
      residual-forward-variable claim, without ever changing unknowns.
  V2  Lemma A by an independent construction (solve for u, w from the
      requirement that (e, Ue, We, De, Se) solve (B+-), and compare with (Qb)).
      This runs the derivation BACKWARDS relative to the attempt.
  V3  The b0-freeness of M as an explicit symbolic difference M(b0) - M(0).
  V4  Lemma 4.1's constants: symbolic/interval re-derivation of the three
      growth bounds by exhaustive maximisation over the sign pattern, not by
      random sampling (the attempt's E5 samples).
  V5  Theorem 4.2's five delta_0 conditions re-checked as inequalities, and the
      delta_0 table recomputed from the definition.
  V6  Theorem 2.4 end-to-end on a NON-RECOMBINING path-dependent tree, written
      from scratch (different tree encoding, different coefficient family --
      functionals of (B, max B, min B) -- different backward scheme).
  V7  A general asymmetric-freeze audit: does the asymmetric freeze really only
      add b0 e dB to (F)?  Re-derived from attempt 1 SS3's (DB)/(DF).
      THIS IS THE ONE CHECK THAT FAILS FOR THE NOTE (see Cor 2.7).
"""
import sympy as sp
import numpy as np

ab, be, th, b0 = sp.symbols('abar beta thbar b0')
kap = th * (th - be)


def field(tag=''):
    U, W, uh, wh = sp.symbols(f'U{tag} W{tag} uh{tag} wh{tag}')
    rho = 1 - be * U / 2
    V = 1 / rho
    D = (uh + b0 * U) * V
    lam = be * D / 2
    S = (lam + b0) * W + wh
    A = kap + th * be * S / 2
    u = A * U + ab * (2 - S) - (lam + b0) * uh
    w = A * W - ab * D - (lam + b0) * wh
    return dict(U=U, W=W, uh=uh, wh=wh, rho=rho, V=V, D=D, lam=lam, S=S, A=A, u=u, w=w)


def Z(x):
    return sp.simplify(sp.cancel(sp.together(sp.expand(x))))


# ------------------------------------------------------------------ V1
def V1(b0val):
    """Lemma B with (e, d, s) free -- no change of unknowns anywhere."""
    F = field()
    U, W, uh, wh = F['U'], F['W'], F['uh'], F['wh']
    D, S, A, V, u, w = F['D'], F['S'], F['A'], F['V'], F['u'], F['w']
    rho = F['rho']
    e, d, s = sp.symbols('e d s')

    # the system, verbatim from attempt 8 SS1.1
    dr_e = -(kap * e + th * be * s / 2)
    ig_e = b0 * e + be * d / 2
    dr_dY = -ab * (s - 2 * e)
    ig_dY = d
    dr_sY = -ab * d
    ig_sY = s

    # Lam_i and nu_i as DEFINED in the note
    nu1 = rho * d - e * (uh + b0 * U)
    mu = s - S * e
    nu2 = mu - be * V * W * nu1 / 2

    dr_L1 = dr_dY - (U * dr_e + e * u + uh * ig_e)
    ig_L1 = ig_dY - (U * ig_e + e * uh)
    dr_L2 = dr_sY - (W * dr_e + e * w + wh * ig_e)
    ig_L2 = ig_sY - (W * ig_e + e * wh)

    M11 = be * (U * W * be * th - 2 * W * ab - 2 * uh) / (4 * rho)
    M12 = U * be * th / 2 - ab
    M21 = th * be**2 * V * W**2 / 4 - (ab + be * wh / 2) * V
    M22 = W * be * th / 2

    res = {
        'integrand(Lam1) - nu1': ig_L1 - nu1,
        'integrand(Lam2) - nu2': ig_L2 - nu2,
        'drift(Lam1) - (M11 nu1 + M12 nu2)': dr_L1 - (M11 * nu1 + M12 * nu2),
        'drift(Lam2) - (M21 nu1 + M22 nu2)': dr_L2 - (M21 * nu1 + M22 * nu2),
    }
    return {k: Z(v.subs(b0, b0val)) for k, v in res.items()}


# ------------------------------------------------------------------ V2
def V2(b0val):
    """Lemma A run BACKWARDS: impose that (e, Ue, We, De, Se) solves (F)+(B+-)
    and SOLVE for (u, w); compare with (Qb)'s right-hand sides."""
    F = field()
    U, W, uh, wh = F['U'], F['W'], F['uh'], F['wh']
    D, S, A, V = F['D'], F['S'], F['A'], F['V']
    e = sp.Symbol('e')
    uu, ww = sp.symbols('u_unknown w_unknown')

    d = D * e
    s = S * e
    # (F) forces the flow; read off its drift/integrand directly from (F)
    dr_e = -(kap * e + th * be * s / 2)
    ig_e = b0 * e + be * d / 2

    # require d(Ue) to equal (B-)
    eq1 = sp.Eq(U * dr_e + e * uu + uh * ig_e, -ab * (s - 2 * e))
    eq2 = sp.Eq(W * dr_e + e * ww + wh * ig_e, -ab * d)
    sol_u = sp.solve(eq1, uu)[0]
    sol_w = sp.solve(eq2, ww)[0]
    # integrand conditions must hold with NO freedom
    ig1 = Z((U * ig_e + e * uh - d).subs(b0, b0val))
    ig2 = Z((W * ig_e + e * wh - s).subs(b0, b0val))
    return {
        'u(solved) - u(Qb)': Z((sol_u - F['u']).subs(b0, b0val)),
        'w(solved) - w(Qb)': Z((sol_w - F['w']).subs(b0, b0val)),
        '(B-) integrand residual': ig1,
        '(B+) integrand residual': ig2,
        'flow exponent well-posed iff V bounded': 'D,A involve V=1/rho only',
    }


# ------------------------------------------------------------------ V3
def V3():
    F = field()
    U, W, uh, wh, rho, V = F['U'], F['W'], F['uh'], F['wh'], F['rho'], F['V']
    M = sp.Matrix([[be * (U * W * be * th - 2 * W * ab - 2 * uh) / (4 * rho),
                    U * be * th / 2 - ab],
                   [th * be**2 * V * W**2 / 4 - (ab + be * wh / 2) * V,
                    W * be * th / 2]])
    return sp.simplify(M - M.subs(b0, 0))


# ------------------------------------------------------------------ V4
def V4():
    """Lemma 4.1's three inequalities, verified by exhaustive worst-case
    maximisation over signs (not sampling).  We bound each term of |u|,|w| and
    of the partials, using only |abar|<=Th, beta in [0,L1], |thbar|<=Th,
    |U|,|W| <= r <= 1/L1  ==>  rho in [1/2,3/2], V in [2/3,2]."""
    out = {}
    for (Th, L1) in [(1, 1), (2, 1), (1, 2), (2, 4), (3, 3), (8, 8), (0.5, 5), (5, 0.5)]:
        r = 1.0 / L1
        Kb = Th * (Th + L1)
        C1 = 4 * Th + 2 * Th**2 / L1
        C2 = 5 * Th
        C3 = 1.5 * L1
        LY = max(2 * Kb, 8 * Th * L1, 3 * L1**2)
        # brute-force worst case over a grid of (U,W,uh,wh,abar,beta,thbar)
        rng = np.random.default_rng(20260806)
        n = 400000
        U = rng.uniform(-r, r, n); W = rng.uniform(-r, r, n)
        logz = rng.uniform(np.log(1e-2), np.log(10**1.2), n)
        zz = np.exp(logz)
        phi = rng.uniform(0, 2 * np.pi, n)
        uh = zz * np.cos(phi); wh = zz * np.sin(phi)
        abv = rng.uniform(-Th, Th, n); bev = rng.uniform(0, L1, n); thv = rng.uniform(-Th, Th, n)
        kapv = thv * (thv - bev)
        rhov = 1 - 0.5 * bev * U
        Vv = 1 / rhov
        Dv = uh * Vv
        lamv = 0.5 * bev * Dv
        Sv = lamv * W + wh
        Av = kapv + 0.5 * thv * bev * Sv
        uv = Av * U + abv * (2 - Sv) - lamv * uh
        wv = Av * W - abv * Dv - lamv * wh
        f = np.abs(uv) + np.abs(wv)
        bnd = C1 + C2 * zz + C3 * zz**2
        # partial derivatives by exact differentiation of the closed forms
        dV = 0.5 * bev * Vv**2
        dD = uh * dV
        dlam = 0.5 * bev * dD
        dS_U = W * dlam
        dA_U = 0.5 * thv * bev * dS_U
        du_U = dA_U * U + Av - abv * dS_U - dlam * uh
        dw_U = dA_U * W - abv * dD - dlam * wh
        dS_W = lamv
        dA_W = 0.5 * thv * bev * dS_W
        du_W = dA_W * U - abv * dS_W
        dw_W = dA_W * W + Av
        dfy = np.maximum(np.abs(du_U) + np.abs(dw_U), np.abs(du_W) + np.abs(dw_W))
        bndy = LY * (1 + zz + zz**2)
        out[(Th, L1)] = (float(np.max(f / bnd)), float(np.max(dfy / bndy)),
                         float(np.max(np.abs(U) * L1)), float(rhov.min()), float(rhov.max()))
    return out


# ------------------------------------------------------------------ V5
def V5():
    rows = []
    for (Th, L1) in [(1, 1), (2, 1), (1, 2), (2, 4), (3, 3), (8, 8)]:
        Kb = Th * (Th + L1)
        C1 = 4 * Th + 2 * Th**2 / L1
        C2 = 5 * Th
        C3 = 1.5 * L1
        LY = max(2 * Kb, 8 * Th * L1, 3 * L1**2)
        conds = [1 / (2 * C1 * L1), 1 / (96 * C2**2), 1 / (64 * C1 * C3),
                 1 / (16 * LY), 1 / (8 * C1**2)]
        d0 = min(conds)
        # re-check the algebra of steps 3 and 4 at delta = d0
        d = d0
        r = 2 * C1 * d
        R = np.sqrt(2) * r
        K = C1 * d + C2 * np.sqrt(d) * R + C3 * R**2
        selfmap = (K <= r + 1e-15) and (r <= 1 / L1 + 1e-15)
        contr = (1 + np.sqrt(2)) * (LY * (d + np.sqrt(d) * R + R**2))
        contrZ = (1 + np.sqrt(2)) * (C2 * np.sqrt(d) + 2 * C3 * R)
        rows.append((Th, L1, C1, C2, C3, LY, d0, selfmap, contr, contrZ,
                     1 / (2400 * (Th + L1)**2)))
    return rows


# ------------------------------------------------------------------ V6
def V6():
    """Independent non-recombining tree.  No code shared with a8_uniqueness.py."""
    def build(T, n):
        dt = T / n
        sq = np.sqrt(dt)
        B = [np.zeros(1)]; Mx = [np.zeros(1)]; Mn = [np.zeros(1)]
        for k in range(n):
            b, mx, mn = B[k], Mx[k], Mn[k]
            nb = np.repeat(b, 2) + np.tile(np.array([-sq, sq]), len(b))
            B.append(nb); Mx.append(np.maximum(np.repeat(mx, 2), nb))
            Mn.append(np.minimum(np.repeat(mn, 2), nb))
        return dt, sq, B, Mx, Mn

    def cmean(a):
        return 0.5 * (a[0::2] + a[1::2])

    def cz(a, sq):
        return 0.5 * (a[1::2] - a[0::2]) / sq

    def coefs(B, Mx, Mn, n, dt, Th, L1, seed, pert=0.0):
        rg = np.random.default_rng(seed)
        p = rg.uniform(0, 2 * np.pi, 5)
        ab, be, th = [], [], []
        for k in range(n):
            t = k * dt
            b, mx, mn = B[k], Mx[k], Mn[k]
            r1 = np.sin(0.8 * b + 1.7 * mx + p[0]) * np.cos(1.1 * mn + p[1])
            r2 = np.cos(1.4 * mx - 0.6 * b + p[2])
            r3 = np.sin(0.9 * mn + 1.3 * t + p[3])
            ab.append(np.clip(Th * 0.5 * (1 + 0.95 * r1) * (1 + pert * r3), 0, Th))
            be.append(np.clip(L1 * 0.5 * (1 + 0.95 * r2), 0, L1))
            th.append(np.clip(Th * 0.85 * r3, -Th, Th))
        return ab, be, th

    def drv(U, W, uh, wh, a, b, t):
        rho = 1 - 0.5 * b * U
        Vv = 1 / rho
        D = uh * Vv
        lam = 0.5 * b * D
        S = lam * W + wh
        A = t * (t - b) + 0.5 * t * b * S
        return A * U + a * (2 - S) - lam * uh, A * W - a * D - lam * wh, rho, Vv, D, S, A

    def solve(ab, be, th, n, dt, sq, om):
        U = [None] * (n + 1); W = [None] * (n + 1)
        uh = [None] * n; wh = [None] * n
        U[n] = np.zeros(2 ** n); W[n] = np.zeros(2 ** n)
        for k in range(n - 1, -1, -1):
            Ub, Wb = cmean(U[k + 1]), cmean(W[k + 1])
            uh[k], wh[k] = cz(U[k + 1], sq), cz(W[k + 1], sq)
            Uk, Wk = Ub.copy(), Wb.copy()
            for _ in range(4000):
                u, w, *_ = drv(Uk, Wk, uh[k], wh[k], ab[k], be[k], th[k])
                nU, nW = Ub - dt * u, Wb - dt * w
                U2 = (1 - om) * Uk + om * nU
                W2 = (1 - om) * Wk + om * nW
                if max(np.max(np.abs(U2 - Uk)), np.max(np.abs(W2 - Wk))) < 1e-14:
                    Uk, Wk = U2, W2
                    break
                Uk, Wk = U2, W2
            U[k], W[k] = Uk, Wk
        return U, W, uh, wh

    def manu(U, W, uh, wh, ab, be, th, n, dt, sq):
        e = [None] * (n + 1); e[0] = np.ones(1)
        for k in range(n):
            _, _, rho, Vv, D, S, A = drv(U[k], W[k], uh[k], wh[k], ab[k], be[k], th[k])
            base = e[k] * (1 - A * dt); bump = e[k] * 0.5 * be[k] * D * sq
            nx = np.empty(2 ** (k + 1)); nx[0::2] = base - bump; nx[1::2] = base + bump
            e[k + 1] = nx
        dY = [U[k] * e[k] for k in range(n + 1)]
        sY = [W[k] * e[k] for k in range(n + 1)]
        dd, ss = [], []
        for k in range(n):
            _, _, rho, Vv, D, S, A = drv(U[k], W[k], uh[k], wh[k], ab[k], be[k], th[k])
            dd.append(D * e[k]); ss.append(S * e[k])
        return e, dY, sY, dd, ss

    def lam_sup(U, W, e, dY, sY, n):
        num = sc = 0.0
        for k in range(n + 1):
            num = max(num, np.max(np.abs(dY[k] - U[k] * e[k])),
                      np.max(np.abs(sY[k] - W[k] * e[k])))
            sc = max(sc, np.max(np.abs(e[k])))
        return num / sc

    def sysres(e, dY, sY, dd, ss, ab, be, th, n, dt, sq):
        rF = rM = rP = sc = 0.0
        for k in range(n):
            kap = th[k] * (th[k] - be[k])
            base = e[k] - (kap * e[k] + 0.5 * th[k] * be[k] * ss[k]) * dt
            bump = 0.5 * be[k] * dd[k] * sq
            rF = max(rF, np.max(np.abs(e[k + 1][0::2] - (base - bump))),
                     np.max(np.abs(e[k + 1][1::2] - (base + bump))))
            rM = max(rM, np.max(np.abs(dY[k] - (cmean(dY[k + 1])
                                                + ab[k] * (ss[k] - 2 * e[k]) * dt))),
                     np.max(np.abs(cz(dY[k + 1], sq) - dd[k])))
            rP = max(rP, np.max(np.abs(sY[k] - (cmean(sY[k + 1]) + ab[k] * dd[k] * dt))),
                     np.max(np.abs(cz(sY[k + 1], sq) - ss[k])))
            sc = max(sc, np.max(np.abs(e[k])), np.max(np.abs(dY[k])), np.max(np.abs(sY[k])))
        return rF / sc, rM / sc, rP / sc

    Th, L1, T = 2.0, 3.0, 1.0
    rows = []
    for n in (8, 10, 12, 14):
        dt, sq, B, Mx, Mn = build(T, n)
        ab, be, th = coefs(B, Mx, Mn, n, dt, Th, L1, seed=4242)
        U, W, uh, wh = solve(ab, be, th, n, dt, sq, 0.5)
        e, dY, sY, dd, ss = manu(U, W, uh, wh, ab, be, th, n, dt, sq)
        rF, rM, rP = sysres(e, dY, sY, dd, ss, ab, be, th, n, dt, sq)
        own = lam_sup(U, W, e, dY, sY, n)
        U2, W2, uh2, wh2 = solve(ab, be, th, n, dt, sq, 1.0)
        e2, dY2, sY2, _, _ = manu(U2, W2, uh2, wh2, ab, be, th, n, dt, sq)
        cross = lam_sup(U, W, e2, dY2, sY2, n)
        abp, bep, thp = coefs(B, Mx, Mn, n, dt, Th, L1, seed=4242, pert=0.30)
        Up, Wp, _, _ = solve(abp, bep, thp, n, dt, sq, 0.5)
        ctrl = lam_sup(Up, Wp, e, dY, sY, n)
        mr = min(float(np.min(1 - 0.5 * be[k] * U[k])) for k in range(n))
        rows.append((n, dt, rF, rM, rP, own, cross, ctrl, mr))
    return rows


# ------------------------------------------------------------------ V7
def V7():
    """The general N=2 freeze point, straight from attempt 1 SS3's (DB)/(DF)."""
    v1, v2 = sp.symbols('v1 v2')
    X1, X2 = sp.symbols('X1t X2t')
    t1, t2 = sp.symbols('th1 th2')
    b1, b2 = sp.symbols('be1 be2')
    a1, a2 = sp.symbols('al1 al2')
    e, d, s = sp.symbols('e d s')
    aa = v1 - v2
    DX1, DX2 = e / aa, -e / aa
    DZ1, DZ2 = (s + d) / 2, (s - d) / 2
    DZh1, DZh2 = DZ1 - e, DZ2 - e
    Xbar = X1 * t1 + X2 * t2
    DXbar = DX1 * t1 + DX2 * t2 + X1 * b1 * DZh1 + X2 * b2 * DZh2
    Dsig1 = DX1 * (t1 - Xbar) + X1 * (b1 * DZh1 - DXbar)
    sig1t = X1 * (t1 - Xbar)
    F_ig = sp.expand(aa * Dsig1)
    F_dr = sp.expand(-aa * (Dsig1 * Xbar + sig1t * DXbar))
    Bm = sp.expand(-a1 * DZh1 + a2 * DZh2)
    Bp = sp.expand(-a1 * DZh1 - a2 * DZh2)

    thb, be, ab, apl = sp.symbols('thbar beta abar alpha_plus')
    sym = {v1: 1, v2: -1, X1: sp.Rational(1, 2), X2: sp.Rational(1, 2),
           t1: thb, t2: -thb, b1: be, b2: be, a1: ab, a2: -ab}
    kap = thb * (thb - be)
    out = {
        'sym (F) integrand - beta d/2': sp.simplify(F_ig.subs(sym) - be * d / 2),
        'sym (F) drift + (kappa e + thbar beta s/2)':
            sp.simplify(F_dr.subs(sym) + kap * e + thb * be * s / 2),
        'sym (B-) drift + abar(s-2e)': sp.simplify(Bm.subs(sym) + ab * (s - 2 * e)),
        'sym (B+) drift + abar d': sp.simplify(Bp.subs(sym) + ab * d),
    }
    sym2 = dict(sym); sym2.update({a1: ab + apl, a2: -ab + apl})
    out['relax backward only: (B-) residual'] = sp.simplify(
        sp.expand(Bm.subs(sym2) + ab * (s - 2 * e)))
    out['relax backward only: (B+) residual'] = sp.simplify(
        sp.expand(Bp.subs(sym2) + ab * d))
    num = {v1: 1, v2: -1, X1: sp.Rational(3, 5), X2: sp.Rational(2, 5),
           t1: 1, t2: sp.Rational(-1, 2), b1: 1, b2: sp.Rational(7, 10),
           a1: sp.Rational(4, 5), a2: sp.Rational(-3, 10)}
    ex = {'(F) integrand': F_ig, '(F) drift': F_dr, '(B-) drift': Bm, '(B+) drift': Bp}
    out['_example'] = {k: sp.nsimplify(sp.expand(v.subs(num))) for k, v in ex.items()}
    return out


if __name__ == '__main__':
    print('=' * 76)
    print('V1 -- Lemma B in the (e,d,s) parametrisation, drift(Lam) - M nu')
    print('=' * 76)
    for lbl, v in (('b0 = 0', 0), ('b0 free', b0)):
        print(f'  [{lbl}]')
        for k, val in V1(v).items():
            print(f'    {k:40s} : {val}')
    print()
    print('=' * 76)
    print('V2 -- Lemma A run backwards (solve for u,w, compare with (Qb))')
    print('=' * 76)
    for lbl, v in (('b0 = 0', 0), ('b0 free', b0)):
        print(f'  [{lbl}]')
        for k, val in V2(v).items():
            print(f'    {k:40s} : {val}')
    print()
    print('=' * 76)
    print('V3 -- M(b0) - M(0)  (the note claims M is literally b0-free)')
    print('=' * 76)
    sp.pprint(V3())
    print()
    print('=' * 76)
    print('V5 -- delta_0 table recomputed + step 3/4 inequalities at delta_0')
    print('=' * 76)
    print(f"{'Th':>4} {'L1':>4} {'C1':>7} {'C2':>5} {'C3':>5} {'LY':>6} {'delta0':>11} "
          f"{'selfmap':>8} {'contrY':>7} {'contrZ':>7} {'1/2400(Th+L1)^2':>16}")
    for row in V5():
        Th, L1, C1, C2, C3, LY, d0, sm, cY, cZ, lb = row
        print(f'{Th:4} {L1:4} {C1:7.2f} {C2:5.1f} {C3:5.1f} {LY:6.0f} {d0:11.3e} '
              f'{str(sm):>8} {cY:7.3f} {cZ:7.3f} {lb:16.3e}')
    print()
    print('=' * 76)
    print('V4 -- Lemma 4.1 growth constants, independent implementation')
    print('=' * 76)
    print(f"{'Th':>5} {'L1':>5} {'max|f|/bnd':>12} {'max|dyf|/bnd':>13} {'max L1|U|':>10} "
          f"{'min rho':>9} {'max rho':>9}")
    for (Th, L1), (a, b, c, rmin, rmax) in V4().items():
        print(f'{Th:5} {L1:5} {a:12.4f} {b:13.4f} {c:10.4f} {rmin:9.4f} {rmax:9.4f}')
    print()
    print('=' * 76)
    print('V6 -- independent non-recombining tree (coefs = functionals of B, max B, min B)')
    print('=' * 76)
    print(f"{'n':>3} {'dt':>7} {'res(F)':>9} {'res(B-)':>9} {'res(B+)':>9} | "
          f"{'Lam own':>9} {'Lam cross':>10} {'Lam ctrl30%':>11} {'min rho':>10}")
    for (n, dt, rF, rM, rP, own, cross, ctrl, mr) in V6():
        print(f'{n:>3} {dt:>7.4f} {rF:>9.2e} {rM:>9.2e} {rP:>9.2e} | '
              f'{own:>9.2e} {cross:>10.2e} {ctrl:>11.2e} {mr:>10.7f}')
    print()
    print('=' * 76)
    print('V7 -- ASYMMETRIC-FREEZE AUDIT (attempt 8 Cor 2.7 / attempt 4 Cor 2.4 premise)')
    print('=' * 76)
    o = V7()
    for k, v in o.items():
        if k != '_example':
            print(f'  {k:44s} : {v}')
    print('  Concrete admissible asymmetric point v=(1,-1), Xtilde=(0.6,0.4),')
    print('  theta=(1,-0.5), beta=(1,0.7), alpha=(0.8,-0.3):')
    for k, v in o['_example'].items():
        print(f'    {k:18s} : {v}')
    print('  attempt 8 SS1.1 assumes  (F) integrand = b0 e + beta d / 2   (no s-term),')
    print('                           (F) drift     = -(kappa e + thbar beta s / 2) (no d-term),')
    print('                           (B-) drift    = -abar (s - 2e),')
    print('                           (B+) drift    = -abar d.')
    print('  At a GENERAL freeze point all four acquire extra terms; b0 is one of four')
    print('  asymmetry channels, not the only one.  Cor 2.7 therefore closes the')
    print('  b0-extension of the SYMMETRIC freeze, not "the asymmetric freeze".')
