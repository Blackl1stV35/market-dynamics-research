"""Attempt 18 -- the Feshbach-Schur reduction of the crossing, and the
fluctuation-channel bound (Theorem F.1) exercised numerically.

Stages (all foreground, all printed):

N1  Measured vs proven fluctuation norms: ||QAQ||, ||QTQ||, ||T_odd|| on the
    tree at n = 6, 8 (spot 10) against the proven constants
    C_F(t1) = (b/2) m+  +  C_Y'(t1)   and   q(t1) = omega * C_F(t1).
N2  Stress test of Theorem F.1's mean-zero bound ||A* X|| <= C_F ||X||:
    adversarial early-concentrated vectors + 200 random mean-zero vectors.
N3  Feshbach consistency on the tree: the scalar fixed point
    lambda = lam*_tree + Psi_tree(lambda) reproduces the leading even
    eigenvalue; sign of G_tree = lam* + Psi(1) - 1 flips exactly where the
    eigenvalue crosses +1.
N4  Continuum calibration: lambda*(t1) (a17 ODE), P11(t1) (a16 ODE), s_W(t1),
    C_F(t1), q(t1), beta_bar, b1_bar, the sufficient-condition ratio
    R_suff = [beta_bar*b1_bar/(1-q)] / (lambda*-1) on the lobe, and the
    connected-moment count J needed to close the crossing by exact
    computation with the proven tail.
N5  The proven small-t1 negativity: G_upper(0.5) < 0, and the validity
    horizon t_q where the proven q(t1) reaches 1.
"""
import sys, os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a17_spectral import build_ops, build_T, sector_matrices, REF, \
    fourier_coeffs_UF, lambda_star

F = REF
A_, B_, TH = F['a'], F['b'], F['th']
K_ = F['ak']                                    # |kappa| = 3
CBAR = F['cbar']
RINF = 0.5 * B_ * (abs(CBAR) + 2 * A_ / K_)
R0 = A_ * B_ / K_ - 1.0
MPLUS = 1.0 / (RINF - R0)
OMEGA = 2 * F['eta'] / (B_ * F['v0'] * (1 - F['eta'] ** 2))   # = 16.4835
CTIL = TH * MPLUS * (abs(R0) + A_ * TH / K_)    # kernel bound
A1_ = A_ * MPLUS                                # sup a V(u) e^{|k|tau}
B1_ = TH * RINF                                 # sup phi(u) e^{-|k|tau}
LAMT = np.sqrt(K_ ** 2 + 2 * (A1_ * B1_) ** 2)  # comparison-system eigenvalue


def C_Y(t1):
    """Proven bound on the fluctuation remainder ||Y1'(t1)|| per unit ||X||."""
    pref = A1_ * B_ * CTIL / (2.0 * np.sqrt(LAMT * (LAMT - K_)))
    return pref * np.exp(0.5 * (LAMT - K_) * t1)


def C_F(t1):
    return 0.5 * B_ * MPLUS + C_Y(t1)


def q_bound(t1):
    return OMEGA * C_F(t1)


# ------------------------------------------------------------------ helpers
def geometry(n):
    m = 2 ** n
    one = np.ones(m)
    P0 = np.ones((m, m)) / m
    Q = np.eye(m) - P0
    return m, one, P0, Q


def prob_norm(v, m):
    return np.sqrt((v @ v) / m)


# ------------------------------------------------------------------ N1
def N1():
    print("== N1: measured fluctuation norms vs proven bounds")
    print(f"   constants: m+={MPLUS:.7f} (b/2)m+={0.5*B_*MPLUS:.6f} "
          f"ctil={CTIL:.6f} A1={A1_:.6f} B1={B1_:.4f} lam~={LAMT:.4f} "
          f"omega={OMEGA:.4f}")
    print(f"{'n':>3} {'t1':>5} {'||QAQ||':>9} {'C_F bound':>10} "
          f"{'||QTQ||':>9} {'||T_odd||':>9} {'q bound':>9}")
    for n in (6, 8):
        for t1 in (1.0, 1.57, 2.0, 2.6):
            m, one, P0, Q = geometry(n)
            _, _, C, _ = build_ops(n, t1, F)
            T, _ = build_T(n, t1, F)
            qaq = np.linalg.svd(Q @ C @ Q, compute_uv=False)[0]
            qtq = np.linalg.svd(Q @ T @ Q, compute_uv=False)[0]
            Te, To, idx, comm = sector_matrices(T, n)
            tod = np.linalg.svd(To, compute_uv=False)[0]
            print(f"{n:3d} {t1:5.2f} {qaq:9.5f} {C_F(t1):10.5f} "
                  f"{qtq:9.4f} {tod:9.4f} {q_bound(t1):9.4f}")
    # one n=10 spot check
    n, t1 = 10, 1.57
    m, one, P0, Q = geometry(n)
    _, _, C, _ = build_ops(n, t1, F)
    T, _ = build_T(n, t1, F)
    qaq = np.linalg.svd(Q @ C @ Q, compute_uv=False)[0]
    qtq = np.linalg.svd(Q @ T @ Q, compute_uv=False)[0]
    print(f"{n:3d} {t1:5.2f} {qaq:9.5f} {C_F(t1):10.5f} {qtq:9.4f} "
          f"{'':>9} {q_bound(t1):9.4f}   (n=10 spot)")


# ------------------------------------------------------------------ N2
def N2():
    print("== N2: F.1 stress test -- sup ||A* X||/||X|| over mean-zero X")
    rng = np.random.default_rng(1)
    for n in (6, 8):
        for t1 in (1.57, 2.0):
            m, one, P0, Q = geometry(n)
            _, _, C, _ = build_ops(n, t1, F)
            At = C.T                      # prob-adjoint = transpose (uniform)
            worst, wtag = 0.0, ""
            # adversarial: all early-two-bit Walsh vectors, plus deg-2/4 early
            leaf = np.arange(m)
            cands = []
            for bits in ((0, 1), (0, 1, 2, 3), (0, 2), (1, 3)):
                v = np.ones(m)
                for j in bits:
                    v = v * (2.0 * ((leaf >> (n - 1 - j)) & 1) - 1.0)
                cands.append(("early-walsh" + str(bits), v))
            for i in range(200):
                v = rng.standard_normal(m)
                cands.append((f"rnd{i}", v))
            for tag, v in cands:
                v = Q @ v
                nv = prob_norm(v, m)
                if nv < 1e-12:
                    continue
                r = prob_norm(At @ v, m) / nv
                if r > worst:
                    worst, wtag = r, tag
            print(f"   n={n} t1={t1}: max ||A* X||/||X|| = {worst:.5f} "
                  f"(at {wtag});  proven C_F = {C_F(t1):.5f}")


# ------------------------------------------------------------------ N3
def N3():
    print("== N3: Feshbach consistency on the tree")
    for n in (6, 8):
        print(f"{'t1':>5} {'lam*_tree':>10} {'Psi(1)':>9} {'G_tree':>9} "
              f"{'lead_even':>10} {'fixed-pt':>10}  (n={n})")
        for t1 in (1.0, 1.2, 1.3, 1.57, 2.0, 2.3, 2.5):
            m, one, P0, Q = geometry(n)
            T, _ = build_T(n, t1, F)
            lam = (one @ (T @ one)) / m
            QT1 = Q @ (T @ one)
            g = T.T @ one
            Qg = Q @ g
            QTQ = Q @ T @ Q
            # Psi(lambda) with prob geometry: <Qg,(lam-QTQ)^-1 QT1>_prob
            def Psi(lm):
                v = np.linalg.solve(lm * np.eye(m) - QTQ, QT1)
                return (Qg @ v) / m
            G = lam + Psi(1.0) - 1.0
            Te, To, idx, comm = sector_matrices(T, n)
            lead = np.max(np.real(np.linalg.eigvals(Te)))
            # solve the scalar fixed point by damped iteration from lam
            lm = max(lam, 0.6)
            ok = True
            for _ in range(200):
                try:
                    new = lam + Psi(lm)
                except np.linalg.LinAlgError:
                    ok = False
                    break
                if abs(new - lm) < 1e-12:
                    lm = new
                    break
                lm = 0.5 * lm + 0.5 * new
            fp = lm if ok else np.nan
            print(f"{t1:5.2f} {lam:10.5f} {Psi(1.0):9.5f} {G:9.5f} "
                  f"{lead:10.5f} {fp:10.5f}")


# ------------------------------------------------------------------ N4
def P11(t1, nst=40000):
    """Exact second-moment ODE of the resonant dual cascade (a16 Theorem Y.2)."""
    du = t1 / nst
    p11 = p22 = 0.0
    for i in range(nst):
        u = i * du
        def rhs(p11_, p22_, uu):
            tau = t1 - uu
            x = np.exp(K_ * tau)
            rho = RINF * x - R0
            V = 1.0 / rho
            phi = A_ + TH * (rho - 1.0)
            Kk = x
            return (A_ ** 2) * V ** 2 * p22_, Kk ** 2 + phi ** 2 * p11_
        k1 = rhs(p11, p22, u)
        k2 = rhs(p11 + 0.5 * du * k1[0], p22 + 0.5 * du * k1[1], u + 0.5 * du)
        k3 = rhs(p11 + 0.5 * du * k2[0], p22 + 0.5 * du * k2[1], u + 0.5 * du)
        k4 = rhs(p11 + du * k3[0], p22 + du * k3[1], u + du)
        p11 += du / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        p22 += du / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
    return p11


def s_W(t1):
    """||(I-E) W~(B_t1)||_L2, exact from the Fourier series (Prop. H.1)."""
    Am = fourier_coeffs_UF(F, 24)[1:]         # A_1.. (skip constant, = cbar)
    kw = F['kw']
    M = len(Am)
    EW = sum(Am[m0] * np.exp(-((m0 + 1) ** 2) * kw ** 2 * t1 / 2)
             for m0 in range(M))
    EW2 = 0.0
    for m0 in range(M):
        for m1 in range(M):
            dm, sm = (m0 - m1) * kw, (m0 + m1 + 2) * kw
            EW2 += Am[m0] * Am[m1] * 0.5 * (
                np.exp(-dm ** 2 * t1 / 2) + np.exp(-sm ** 2 * t1 / 2))
    return np.sqrt(max(EW2 - EW ** 2, 0.0))


def N4():
    print("== N4: continuum calibration of the crossing program")
    ts = [1.0, 1.57, 1.7, 1.8, 1.9, 2.0, 2.05, 2.2, 2.4]
    lams = lambda_star(ts, F)
    print(f"{'t1':>5} {'lam*':>8} {'s_W':>7} {'C_F':>8} {'q':>7} "
          f"{'b1_bar':>8} {'beta_bar':>9} {'|Psi|bnd':>9} {'margin':>8} "
          f"{'ratio':>7} {'J_need':>6}")
    for t1, lam in zip(ts, lams):
        sw = s_W(t1)
        cf = C_F(t1)
        q = q_bound(t1)
        b1b = cf * sw
        beta = OMEGA * 0.5 * TH * B_ * np.sqrt(P11(t1))
        psib = beta * b1b / (1 - q)
        marg = lam - 1.0
        ratio = psib / marg if marg > 0 else np.nan
        if marg > 0:
            # tail_{>=J} = beta * q^{J-2} * b1 /(1-q) < marg/2  -> J
            Jn = 2 + int(np.ceil(np.log(psib / (0.5 * marg)) / np.log(1 / q)))
        else:
            Jn = -1
        print(f"{t1:5.2f} {lam:8.4f} {sw:7.3f} {cf:8.5f} {q:7.4f} "
              f"{b1b:8.4f} {beta:9.3f} {psib:9.3f} {marg:8.4f} "
              f"{ratio:7.1f} {Jn:6d}")


def N5():
    print("== N5: proven small-t1 negativity and the validity horizon")
    for t1 in (0.4, 0.5, 0.6, 0.8):
        lam = lambda_star([t1], F)[0]
        beta = OMEGA * 0.5 * TH * B_ * np.sqrt(P11(t1))
        b1b = C_F(t1) * s_W(t1)
        q = q_bound(t1)
        up = lam + beta * b1b / (1 - q) - 1.0
        print(f"   t1={t1}: lam*={lam:.4f}  G_upper={up:+.4f} "
              f"({'PROVEN G<0' if up < 0 else 'not conclusive'})")
    # validity horizon
    lo, hi = 1.0, 20.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if q_bound(mid) < 1.0:
            lo = mid
        else:
            hi = mid
    print(f"   proven q(t1) < 1 for all t1 <= t_q = {lo:.3f}")


def N6():
    """Rank-one norm formula (Corollary F.2): ||A|| - ||E A|| <= C_F on the
    SAME discretization (both sides tree-discrete, so the comparison is
    bias-free), plus ||EA|| = ||A* 1|| = mean-channel norm."""
    print("== N6: rank-one norm formula ||A|| in [||y||, ||y|| + C_F]")
    for n in (6, 8):
        for t1 in (1.57, 2.0, 2.6):
            m, one, P0, Q = geometry(n)
            _, _, C, _ = build_ops(n, t1, F)
            nC = np.linalg.svd(C, compute_uv=False)[0]
            ny = prob_norm(C.T @ one, m)          # ||A*1|| = ||EA||
            print(f"   n={n} t1={t1}: ||A||={nC:9.4f}  ||y||={ny:9.4f}  "
                  f"diff={nC-ny:.5f}  (proven <= C_F={C_F(t1):.5f})")


def N7():
    """Connected moments c_j = <1,(TQ)^{j-1}T1> (the Neumann terms of Psi(1)),
    their partial sums, and the within-degree-2 pairing looseness of c_2."""
    from a17_spectral import fwht
    print("== N7: connected moments and the degree-2 cancellation")
    for n in (6, 8, 10):
        for t1 in (1.57, 2.0):
            m, one, P0, Q = geometry(n)
            T, _ = build_T(n, t1, F)
            TQ = T @ Q
            v = T @ one
            cs = [(one @ v) / m]
            for j in range(2, 9):
                v = TQ @ v
                cs.append((one @ v) / m)
            s234 = cs[1] + cs[2] + cs[3]
            print(f"   n={n:2d} t1={t1}: c2..c8 = "
                  + " ".join(f"{c:+.5f}" for c in cs[1:])
                  + f"   c2+c3+c4 = {s234:+.5f}")
            if n == 6:
                # degree-resolved c2 = <Qg, QT1> and its degreewise C-S bound
                QT1 = Q @ (T @ one)
                Qg = Q @ (T.T @ one)
                w1, w2 = fwht(QT1.copy()), fwht(Qg.copy())
                deg = np.array([bin(i).count("1") for i in range(m)])
                sel = deg == 2
                pair2 = np.sum(w1[sel] * w2[sel]) / m / m
                cs2 = np.sqrt(np.sum(w1[sel] ** 2) / m / m
                              * np.sum(w2[sel] ** 2) / m / m)
                print(f"        deg-2 pairing = {pair2:+.3e}  vs deg-2 C-S bound "
                      f"{cs2:.3e}  (looseness {cs2/abs(pair2):.0f}x)")


if __name__ == "__main__":
    N1(); N2(); N3(); N4(); N5(); N6(); N7()
