"""
Attempt 6, Gap G1'' -- the second-sector gain  S = s/e  of the FULL two-sector
adapted Kyle-Back linearisation.

Attempt 5 (Cor 5.2) reduced full-system rigidity to an excess-mass bound on
(S - 2)^+.  Its numerics used coefficients drawn iid at every tree node, i.e.
SPATIAL WHITE NOISE, and found |S| <~ 0.5 with an adversarial max of 0.72 at
resolved Delta.  This script tests the hypothesis (attempt 6 SS3) that the
white-noise laboratory is looking at the wrong scale: the small-tau expansion

        S = -(1/2) d^2/dx^2 (alphabar^2) * tau^2 + O(tau^3)

says S is driven by the SPATIAL CURVATURE of alphabar^2, which spatial white
noise destroys under the heat semigroup.  The resonant scale is the diffusive
one, ell ~ sqrt(T), and the single-Fourier-mode prediction (attempt 6 SS3.3) is

        max_x S ~ 0.412 * Theta^2 * T   at  k^2 T / 2 ~ 1.5 .

Coefficients here are therefore SMOOTH functions of B_t on a tunable spatial
scale.  Everything else (the discrete Riccati recursion) is the scheme of
attempt 5's riccati_rho_markov.py, re-derived and re-implemented here.

Equations (attempt 5 SS1.2), rho = 1 - beta U/2, V = 1/rho, lam = beta uhat V/2,
S = lam W + what, A = kappa + thetabar beta S / 2, kappa = thetabar(thetabar-beta):

  dU = [A U + abar (2 - S) - lam uhat] dt + uhat dB,  U_T = 0
  dW = [A W - abar uhat V - lam what] dt + what dB,   W_T = 0

Run:  python g1pp_smooth_S.py [experiment]
"""
import numpy as np
import math, sys

# ---------------------------------------------------------------------------
# core recursion (recombining CRR tree; Markov coefficients -> exact for that
# filtration).  Node (k, j): B = (2j - k) sqrt(dt), j = 0..k.
# ---------------------------------------------------------------------------


def solve_full(abar, beta, thet, T, n, iters=400, tol=1e-13, track=False):
    """abar/beta/thet: callables (k, Barray) -> array of length k+1.

    Returns dict with min/max of rho, S, U, W and (optionally) the full
    layer-by-layer records.  `None` on scheme failure."""
    dt = T / n
    sq = math.sqrt(dt)
    U = np.zeros(n + 1)
    W = np.zeros(n + 1)
    res = dict(rmin=np.inf, rmax=-np.inf, Smin=np.inf, Smax=-np.inf,
               Umin=np.inf, Umax=-np.inf, Wabs=0.0, Smax_k=-1, rmin_k=-1,
               Umax_k=-1, err=None)
    recS, recR = [], []
    for k in range(n - 1, -1, -1):
        j = np.arange(k + 1)
        B = (2 * j - k) * sq
        Ubar = 0.5 * (U[1:] + U[:-1])
        Wbar = 0.5 * (W[1:] + W[:-1])
        uh = (U[1:] - U[:-1]) / (2.0 * sq)
        wh = (W[1:] - W[:-1]) / (2.0 * sq)
        a = abar(k, B)
        b = beta(k, B)
        th = thet(k, B)
        kap = th * (th - b)
        u_cur = Ubar.copy()
        w_cur = Wbar.copy()
        ok = True
        for _ in range(iters):
            rho = 1.0 - 0.5 * b * u_cur
            if np.any(rho <= 1e-9):
                ok = False
                res['err'] = "rho collapse (iterate) layer %d" % k
                break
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
                ok = False
                res['err'] = "complex root layer %d" % k
                break
            small = np.abs(a2) < 1e-14
            u_new = np.where(small, -c2 / np.where(np.abs(b2) < 1e-300, 1.0, b2),
                             2.0 * c2 / (-b2 + np.sqrt(np.maximum(disc, 0.0))))
            rho_n = 1.0 - 0.5 * b * u_new
            if np.any(rho_n <= 1e-9):
                ok = False
                res['err'] = "rho collapse (new) layer %d" % k
                break
            Vn = 1.0 / rho_n
            lamn = 0.5 * b * uh * Vn
            den = 1.0 + (kap + 0.5 * th * b * (lamn * w_cur + wh)) * dt
            if np.any(np.abs(den) < 1e-12):
                ok = False
                res['err'] = "degenerate W denominator layer %d" % k
                break
            w_new = (Wbar + (a * uh * Vn + lamn * wh) * dt) / den
            err = max(np.max(np.abs(u_new - u_cur)), np.max(np.abs(w_new - w_cur)))
            u_cur, w_cur = u_new, w_new
            if err < tol:
                break
        if not ok:
            return None, res
        U, W = u_cur, w_cur
        rho = 1.0 - 0.5 * b * U
        lam = 0.5 * b * uh / rho
        S = lam * W + wh
        if rho.min() < res['rmin']:
            res['rmin'] = rho.min(); res['rmin_k'] = k
        res['rmax'] = max(res['rmax'], rho.max())
        if S.max() > res['Smax']:
            res['Smax'] = S.max(); res['Smax_k'] = k
        res['Smin'] = min(res['Smin'], S.min())
        if U.max() > res['Umax']:
            res['Umax'] = U.max(); res['Umax_k'] = k
        res['Umin'] = min(res['Umin'], U.min())
        res['Wabs'] = max(res['Wabs'], np.max(np.abs(W)))
        if track:
            recS.append((k, S.max(), S.min()))
            recR.append((k, rho.min(), U.max()))
    if track:
        res['recS'] = recS
        res['recR'] = recR
    res['U0'] = U[0]
    res['W0'] = W[0]
    return res, res


# ---------------------------------------------------------------------------
# coefficient builders (smooth in x = B_t)
# ---------------------------------------------------------------------------

def cst(v):
    return lambda k, B: v * np.ones_like(B)


def cosmode(Th, kk):
    """abar = Th * (1 + cos(kk x))/2  in [0, Th]; maximal at x = 0."""
    return lambda k, B: Th * 0.5 * (1.0 + np.cos(kk * B))


def gauss_bump(Th, ell):
    return lambda k, B: Th * np.exp(-B ** 2 / (2.0 * ell ** 2))


def flat_top(Th, ell, p=4):
    """super-Gaussian: flat near 0, sharp shoulders -- more curvature mass."""
    return lambda k, B: Th * np.exp(-(B / ell) ** p)


# ---------------------------------------------------------------------------
def E1():
    """Validation 1: frozen (x-independent) coefficients must give S == 0, rho == h."""
    print("=" * 88)
    print("A6-E1  frozen validation: S == 0, W == 0 identically")
    print("=" * 88)
    for (a, b, t, T, n) in [(0.7, 0.9, -0.4, 3, 200), (0.5, 1.0, 0.8, 6, 300)]:
        r, _ = solve_full(cst(a), cst(b), cst(t), T, n)
        print("  (abar,beta,thetabar)=(%.1f,%.1f,%.1f) T=%d n=%d : "
              "S in [%.3e,%.3e]  max|W|=%.3e  rho in [%.9f,%.6f]"
              % (a, b, t, T, n, r['Smin'], r['Smax'], r['Wabs'], r['rmin'], r['rmax']))
    print()


def E2():
    """Validation 2: the small-tau law  S = -(1/2)(abar^2)_xx tau^2 + O(tau^3)
    on the cosine mode, at x = 0 where (abar^2)_xx = -Th^2 kk^2 / 2 ... check:
      abar = Th u, u = (1+cos kx)/2, u(0)=1, u''(0) = -k^2/2
      (abar^2)'' = 2 Th^2 (u'^2 + u u'') -> at 0: 2 Th^2 (0 - k^2/2) = -Th^2 k^2
      so  S ~ (Th^2 k^2 / 2) tau^2 ."""
    print("=" * 88)
    print("A6-E2  small-tau law  S(x=0) ~ (Th^2 kk^2 / 2) tau^2   (leading order)")
    print("=" * 88)
    Th, L1, kk = 1.0, 1.0, 1.0
    pred_coef = Th ** 2 * kk ** 2 / 2.0
    print("    predicted coefficient of tau^2 at x=0 :  %.6f" % pred_coef)
    for T in [0.05, 0.1, 0.2, 0.4]:
        for n in [400, 800]:
            r, _ = solve_full(cosmode(Th, kk), cst(L1), cst(0.0), T, n)
            if r is None:
                print("  T=%.2f n=%d FAILED" % (T, n)); continue
            # S at the root node (k=0, x=0) is not stored; recompute by rerunning
            # with track and reading layer 0.  Simpler: Smax over layer 0 == S(0,0).
            r2, _ = solve_full(cosmode(Th, kk), cst(L1), cst(0.0), T, n, track=True)
            S0 = [s for (kl, s, smin) in r2['recS'] if kl == 0][0]
            print("  T=%.3f n=%4d : S(0,0)=%.8f   S/tau^2 = %.6f   (pred %.6f)"
                  % (T, n, S0, S0 / T ** 2, pred_coef))
    print()


def E3():
    """The resonance scan: max S over the tree vs the mode number, at fixed T.
    Prediction: max over y = kk^2 T / 2 near 1.5, value ~ 0.412 Th^2 T."""
    print("=" * 88)
    print("A6-E3  resonance scan in the spatial wavenumber kk (cosine mode), theta_bar = 0")
    print("       prediction: peak at y = kk^2 T/2 ~ 1.5, max S ~ 0.412 Th^2 T")
    print("=" * 88)
    L1 = 1.0
    for (Th, T, n) in [(1.0, 4.0, 800), (1.0, 10.0, 1200), (2.0, 4.0, 1200)]:
        print("  Th=%.1f L1=%.1f T=%.1f n=%d  (pred max S = %.4f)" % (Th, L1, T, n, 0.412 * Th ** 2 * T))
        best = (-np.inf, None)
        for y in [0.4, 0.8, 1.2, 1.5, 2.0, 3.0, 5.0]:
            kk = math.sqrt(2.0 * y / T)
            r, _ = solve_full(cosmode(Th, kk), cst(L1), cst(0.0), T, n)
            if r is None:
                print("     y=%.2f kk=%.4f : FAILED (%s)" % (y, kk, _['err'])); continue
            print("     y=%.2f kk=%.4f : max S = %8.4f   min rho = %.6f  max U = %9.4f"
                  % (y, kk, r['Smax'], r['rmin'], r['Umax']))
            if r['Smax'] > best[0]:
                best = (r['Smax'], y)
        print("     -> best max S = %.4f at y = %s ;  S/(Th^2 T) = %.4f"
              % (best[0], best[1], best[0] / (Th ** 2 * T)))
    print()


def E4():
    """Delta-refinement of the best configuration: is S > 2 a continuum fact?"""
    print("=" * 88)
    print("A6-E4  Delta-refinement at the resonant mode (does S > 2 survive?)")
    print("=" * 88)
    Th, L1, T, y = 1.0, 1.0, 10.0, 1.5
    kk = math.sqrt(2.0 * y / T)
    for n in [200, 400, 800, 1600, 3200]:
        r, _ = solve_full(cosmode(Th, kk), cst(L1), cst(0.0), T, n)
        if r is None:
            print("  n=%5d FAILED %s" % (n, _['err'])); continue
        print("  n=%5d Delta=%.5f : max S = %.6f  min rho = %.9f  max U = %.6f  min U = %.4f"
              % (n, T / n, r['Smax'], r['rmin'], r['Umax'], r['Umin']))
    print()


def E5():
    """Does rho drop below 1?  Scan Th, L1, T with the resonant mode."""
    print("=" * 88)
    print("A6-E5  hunting rho < 1 (equivalently U > 0) in the FULL system")
    print("=" * 88)
    for (Th, L1, T, y, n) in [(1.0, 1.0, 10.0, 1.5, 1600),
                              (1.0, 1.0, 20.0, 1.5, 1600),
                              (2.0, 1.0, 10.0, 1.5, 1600),
                              (2.0, 2.0, 10.0, 1.5, 1600),
                              (2.0, 5.0, 6.0, 1.5, 1600),
                              (3.0, 3.0, 6.0, 1.5, 1600),
                              (1.0, 5.0, 20.0, 1.5, 1600)]:
        kk = math.sqrt(2.0 * y / T)
        r, _ = solve_full(cosmode(Th, kk), cst(L1), cst(0.0), T, n)
        if r is None:
            print("  Th=%.1f L1=%.1f T=%.1f : FAILED (%s)" % (Th, L1, T, _['err'])); continue
        print("  Th=%.1f L1=%.1f T=%4.1f n=%d : max S=%8.3f  min rho=%.8f  max U=%9.4f  min U=%9.3f"
              % (Th, L1, T, n, r['Smax'], r['rmin'], r['Umax'], r['Umin']))
    print()


if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else "all"
    if w in ("all", "1"): E1()
    if w in ("all", "2"): E2()
    if w in ("all", "3"): E3()
    if w in ("all", "4"): E4()
    if w in ("all", "5"): E5()
