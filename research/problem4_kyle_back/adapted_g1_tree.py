"""
Gap G1 (attempt 4): adapted-coefficient version of the frozen linearized Kyle-Back
two-solution difference system.

Continuous-time system (attempt 2, section 1.1), now with ADAPTED coefficients
alphabar, beta, thetabar (progressively measurable, bounded):

    (F)   de     =  (1/2) beta d dB  -  kappa e dt  -  (1/2) thetabar beta s dt,  e_0 = 0
    (B-)  ddelta = -alphabar (s - 2e) dt + d dB,                                  delta_T = 0
    (B+)  dsigma = -alphabar d dt + s dB,                                         sigma_T = 0
    kappa = thetabar (thetabar - beta)

Exact discrete analogue on a binomial (Cox-Ross-Rubinstein) filtration: n steps,
Delta = T/n, dB_k = sqrt(Delta) * xi_k with xi_k = +-1 equiprobable.  Martingale
representation is exact on this filtration, so the discrete BSDEs are exact BSDEs
for the discrete filtration -- a faithful finite-dimensional laboratory (NOT a
proof for the Brownian filtration; see the note's honesty section).

Node encoding: node j at level k (0 <= j < 2^k) has children 2j (down, xi=-1) and
2j+1 (up, xi=+1).  P(node) = 2^-k.  B_k(j) = sqrt(Delta) * (2*popcount(j) - k).

What this script computes
------------------------
 1. Discrete adjoint weight Gamma (linear BSDE dGamma = -(alphabar - kappa Gamma)dt
    + zeta dB, Gamma_T = 0), its volatility zeta, and h = 1 + beta*Gamma.
    Checks h >= 1 for ADAPTED nonnegative alphabar (Theorem 2.2 of the note).
 2. The d-loop operator T (s == 0 branch): (T d) := martingale integrand of
    E_t[-2 int_0^T alphabar_u e_u du].  Frozen prediction: (I - T) d = h d.
 3. The coercivity constant  c(coefs) := lambda_min( sym(I - T) )  in the H^2 inner
    product.  Frozen theory  =>  c = min h >= 1.  The note's Proposition 5.2 says
    adapted alphabar >= 0 breaks this.
 4. A FIRST, SUBOPTIMAL adapted family (alphabar frozen on the single event
    {B_{T/2} B_{3T/4} < 0}), closed-form ratio 1 - (Theta*T/2) E[Z_1^-] with
    Z_1 = B_{1/2}B_{3/4}, E[Z_1^-] = 0.014583.  SUPERSEDED by the note's Proposition
    5.2, which uses the POINTWISE optimal alphabar_u = Theta*1{e_u D_u < 0} and gives
    the much larger constant c0 = 0.0272 (see c0_constant.py, prop52_tree_check.py).
    Kept as an independent second construction of the same phenomenon.
 5. Full-system injectivity: smallest singular value of Phi(d,s) = (d_read - d,
    s_read - s), frozen vs adapted, plus a random/hill-climb search for coefficients
    driving it to zero.
    WARNING (note section 7.3): this diagnostic is NOT discriminating -- sigma_min is
    already ~3e-3 for FROZEN coefficients, where uniqueness is a theorem.  Its output
    is retained for the record but carries no evidential weight.

Run:  python adapted_g1_tree.py
"""

import numpy as np
from numpy.linalg import svd, eigvalsh
from scipy.stats import norm
from scipy.integrate import quad

# ----------------------------------------------------------------------------- utils


def popcount_array(k):
    """popcount for all node indices 0..2^k-1."""
    j = np.arange(2 ** k, dtype=np.int64)
    return np.array([bin(x).count("1") for x in j], dtype=np.float64)


def brownian_levels(n, dt):
    """B_k(j) for k=0..n."""
    return [np.sqrt(dt) * (2.0 * popcount_array(k) - k) for k in range(n + 1)]


def ancestor_values(vals_level_m, k, m):
    """Broadcast a level-m array to level k>=m (each level-k node inherits ancestor)."""
    return np.repeat(vals_level_m, 2 ** (k - m))


def h2_weights(n, dt):
    """H^2 node weights w[k][j] = dt * 2^-k, k=0..n-1 (integrand levels)."""
    return [np.full(2 ** k, dt * 2.0 ** (-k)) for k in range(n)]


def flatten(levels):
    return np.concatenate(levels)


def unflatten(vec, n):
    out, p = [], 0
    for k in range(n):
        m = 2 ** k
        out.append(vec[p:p + m])
        p += m
    return out


# ------------------------------------------------------------------- core recursions


def forward_e(d, s, coefs, n, dt):
    """Solve (F) forward.  Returns e[k] for k=0..n (e[0]=0)."""
    ab, be, th = coefs["alphabar"], coefs["beta"], coefs["thetabar"]
    e = [np.zeros(1)]
    for k in range(n):
        kap = th[k] * (th[k] - be[k])
        drift = e[k] * (1.0 - kap * dt) - 0.5 * th[k] * be[k] * s[k] * dt
        vol = 0.5 * be[k] * d[k] * np.sqrt(dt)
        nxt = np.empty(2 ** (k + 1))
        nxt[0::2] = drift - vol          # down child (xi=-1)
        nxt[1::2] = drift + vol          # up child   (xi=+1)
        e.append(nxt)
    return e


def backward_bsde(driver_levels, n, dt):
    """
    Solve  dY = -f dt + Z dB,  Y_T = 0, where f is given per level (f[k] on level k).
    Discrete:  Y[k] = E_k[Y[k+1]] + f[k]*dt ;  Z[k] = (Y^up - Y^down)/(2 sqrt(dt)).
    Returns Z[k], k=0..n-1  (and Y[0]).
    """
    Y = np.zeros(2 ** n)
    Z = [None] * n
    for k in range(n - 1, -1, -1):
        up, dn = Y[1::2], Y[0::2]
        Z[k] = (up - dn) / (2.0 * np.sqrt(dt))
        Y = 0.5 * (up + dn) + driver_levels[k] * dt
    return Z, Y[0]


def loop_operator_apply(d, coefs, n, dt):
    """(T d) with s == 0: integrand of E_t[-2 int alphabar e du]."""
    zeros = [np.zeros(2 ** k) for k in range(n)]
    e = forward_e(d, zeros, coefs, n, dt)
    drv = [-2.0 * coefs["alphabar"][k] * e[k] for k in range(n)]
    Z, _ = backward_bsde(drv, n, dt)
    return Z


def full_system_apply(d, s, coefs, n, dt):
    """
    Return (d_read, s_read) from the two backward equations given (d,s).

    SIGN FIX (adversarial verification, 2026-08-04).  `backward_bsde` solves
    dY = -f dt + Z dB with `driver_levels` = f, i.e. Y_t = E_t[int_t^T f du].  Hence

        (B-)  d delta_Y = -alphabar (s - 2e) dt + d dB   =>  f = +alphabar (s - 2e)
        (B+)  d sigma_Y = -alphabar d dt      + s dB     =>  f = +alphabar d

    Both drivers were previously passed NEGATED.  Because the forward equation (F)
    contains no alphabar, the negation is equivalent to replacing alphabar -> -alphabar
    throughout, i.e. the routine solved the PERVERSE-sign system -- attempt 2's
    Theorem B / section 4.4 regime, where non-uniqueness is expected rather than
    forbidden.  That, and not any discretisation resonance, is the entire source of
    the "frozen validation failure" reported in attempt4_gap_g1.md section 7.3:
    with the correct signs the frozen determinant homotopy shows ZERO sign changes for
    every family tested at Delta <= 1, and frozen sigma_min(Phi) is ~0.5 rather than
    ~3e-3.  The stale outputs in robust_out.txt / det_out.txt predate this fix; the
    section 7.1/7.2 numbers are unaffected (they route through loop_operator_apply and
    gamma_weight, both of which were already correct -- loop_operator_apply passing
    -2*alphabar*e = +alphabar*(0 - 2e) is exactly the s == 0 case of the fixed form).
    """
    ab = coefs["alphabar"]
    e = forward_e(d, s, coefs, n, dt)
    drv_minus = [ab[k] * (s[k] - 2.0 * e[k]) for k in range(n)]
    drv_plus = [ab[k] * d[k] for k in range(n)]
    Zd, _ = backward_bsde(drv_minus, n, dt)
    Zs, _ = backward_bsde(drv_plus, n, dt)
    return Zd, Zs


def gamma_weight(coefs, n, dt):
    """
    Discrete adjoint: Gamma_k = (E_k[Gamma_{k+1}] + alphabar_k dt) / (1 + kappa_k dt),
    Gamma_T = 0;  zeta_k = (Gamma^up - Gamma^down)/(2 sqrt(dt)).
    """
    ab, be, th = coefs["alphabar"], coefs["beta"], coefs["thetabar"]
    G = np.zeros(2 ** n)
    Gam, Zet = [None] * n, [None] * n
    for k in range(n - 1, -1, -1):
        up, dn = G[1::2], G[0::2]
        Zet[k] = (up - dn) / (2.0 * np.sqrt(dt))
        kap = th[k] * (th[k] - be[k])
        Gam[k] = (0.5 * (up + dn) + ab[k] * dt) / (1.0 + kap * dt)
        G = Gam[k]
    return Gam, Zet


# ------------------------------------------------------------------ matrix assembly


def operator_matrix(apply_fn, n, dt, blocks=1):
    """
    Matrix of a linear operator on H^2 (or H^2 x H^2) in an H^2-ORTHONORMAL basis.
    apply_fn: takes list-of-levels (or tuple of two) -> same shape.
    """
    w = h2_weights(n, dt)
    wflat = flatten(w)
    N = wflat.size
    sq = np.sqrt(wflat)
    dim = blocks * N
    M = np.zeros((dim, dim))
    for c in range(dim):
        ehat = np.zeros(dim)
        ehat[c] = 1.0
        # orthonormal coords -> process values:  x = ehat / sqrt(w)
        if blocks == 1:
            x = unflatten(ehat / sq, n)
            y = apply_fn(x)
            yv = flatten(y)
        else:
            xa = unflatten(ehat[:N] / sq, n)
            xb = unflatten(ehat[N:] / sq, n)
            ya, yb = apply_fn(xa, xb)
            yv = np.concatenate([flatten(ya), flatten(yb)])
        M[:, c] = yv * np.concatenate([sq] * blocks)
    return M


# ------------------------------------------------------------------- coefficient sets


def frozen_coefs(n, dt, ab_f, be_f, th_f):
    """Deterministic (frozen) coefficients from functions of time."""
    t = np.arange(n) * dt
    return {
        "alphabar": [np.full(2 ** k, ab_f(t[k])) for k in range(n)],
        "beta": [np.full(2 ** k, be_f(t[k])) for k in range(n)],
        "thetabar": [np.full(2 ** k, th_f(t[k])) for k in range(n)],
    }


def prop52_coefs(n, dt, T, Theta):
    """
    Proposition 5.2's explicit adapted family:
      beta = 2 on [0,T/2), 0 after ;  thetabar = 0 (so kappa = 0) ;
      alphabar = Theta on [3T/4, T] on the event {B_{T/2} B_{3T/4} < 0}, else 0.
    alphabar >= 0 everywhere: the NO-BLUFFING sign holds.
    """
    assert n % 4 == 0
    kh, k3 = n // 2, 3 * n // 4
    Bl = brownian_levels(n, dt)
    ab, be, th = [], [], []
    for k in range(n):
        t = k * dt
        be.append(np.full(2 ** k, 2.0 if t < T / 2 - 1e-12 else 0.0))
        th.append(np.zeros(2 ** k))
        if k >= k3:
            bh = ancestor_values(Bl[kh], k, kh)
            b3 = ancestor_values(Bl[k3], k, k3)
            ab.append(np.where(bh * b3 < 0, Theta, 0.0))
        else:
            ab.append(np.zeros(2 ** k))
    return {"alphabar": ab, "beta": be, "thetabar": th}


def EZ_minus_closed_form():
    """
    E[Z^-] for Z = B_{1/2} B_{3/4} (T=1).  Conditioning on X=B_{1/2}~N(0,1/2):
    Z|X=x ~ N(x^2, x^2/4), so E[Z 1_{Z<0}] = E_X[ x^2 Phi(-2|x|) - (|x|/2) phi(2|x|) ].
    """
    def integrand(x):
        return (x * x * norm.cdf(-2 * abs(x)) - 0.5 * abs(x) * norm.pdf(2 * abs(x))) \
               * norm.pdf(x, scale=np.sqrt(0.5)) / np.sqrt(0.5) * np.sqrt(0.5)
    # cleaner: density of N(0,1/2) is phi(x/sigma)/sigma with sigma=sqrt(1/2)
    sig = np.sqrt(0.5)

    def f(x):
        g = x * x * norm.cdf(-2 * abs(x)) - 0.5 * abs(x) * norm.pdf(2 * abs(x))
        return g * norm.pdf(x / sig) / sig

    val, _ = quad(f, -12, 12, limit=400)
    return -val  # E[Z^-] = -E[Z 1_{Z<0}]


# ------------------------------------------------------------------------- diagnostics


def h2_inner(x, y, n, dt):
    w = h2_weights(n, dt)
    return float(sum(np.dot(w[k] * x[k], y[k]) for k in range(n)))


def coercivity_constant(coefs, n, dt):
    """lambda_min of the symmetric part of (I - T) in the H^2-orthonormal basis."""
    M = operator_matrix(lambda d: loop_operator_apply(d, coefs, n, dt), n, dt, blocks=1)
    A = np.eye(M.shape[0]) - M
    return float(np.min(eigvalsh(0.5 * (A + A.T)))), A


def full_sigma_min(coefs, n, dt):
    def app(d, s):
        Zd, Zs = full_system_apply(d, s, coefs, n, dt)
        return [Zd[k] - d[k] for k in range(n)], [Zs[k] - s[k] for k in range(n)]
    M = operator_matrix(app, n, dt, blocks=2)
    return float(svd(M, compute_uv=False)[-1]), M


# ------------------------------------------------------------------------------ main

def sec(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def main():
    rng = np.random.default_rng(20260804)

    # ---------------------------------------------------------------- 1. h >= 1 check
    sec("1. Adapted adjoint weight: Gamma >= 0 and h = 1 + beta*Gamma >= 1")
    n, T = 10, 1.0
    dt = T / n
    Theta, L1 = 1.0, 1.0
    worst_h, worst_G = np.inf, np.inf
    for trial in range(300):
        coefs = {
            "alphabar": [rng.uniform(0, Theta, 2 ** k) for k in range(n)],   # >= 0
            "beta": [rng.uniform(0, L1, 2 ** k) for k in range(n)],          # >= 0
            "thetabar": [rng.uniform(-Theta, Theta, 2 ** k) for k in range(n)],
        }
        Gam, Zet = gamma_weight(coefs, n, dt)
        for k in range(n):
            worst_G = min(worst_G, float(Gam[k].min()))
            worst_h = min(worst_h, float((1.0 + coefs["beta"][k] * Gam[k]).min()))
    print(f"  300 random ADAPTED draws (alphabar>=0, beta>=0, thetabar free sign), n={n}")
    print(f"  min over all draws/nodes of Gamma = {worst_G:.6f}   (theory: >= 0)")
    print(f"  min over all draws/nodes of h     = {worst_h:.6f}   (theory: >= 1)")

    # -------------------------------------------------- 2. frozen: (I-T)d = h d check
    sec("2. Frozen coefficients: is (I - T) multiplication by h?  (validation)")
    n, T = 8, 1.0
    dt = T / n
    cf = frozen_coefs(n, dt, lambda t: 0.7 + 0.3 * np.sin(3 * t),
                      lambda t: 0.5 + 0.4 * np.cos(2 * t),
                      lambda t: -0.6 + 1.1 * t)
    Gam, Zet = gamma_weight(cf, n, dt)
    hvals = [float((1.0 + cf["beta"][k] * Gam[k])[0]) for k in range(n)]
    zmax = max(float(np.abs(Zet[k]).max()) for k in range(n))
    print(f"  max |zeta| over the tree (frozen)  = {zmax:.3e}   (theory: 0)")
    d = [rng.normal(size=2 ** k) for k in range(n)]
    Td = loop_operator_apply(d, cf, n, dt)
    rel = []
    for k in range(n):
        pred = hvals[k] * d[k]
        got = d[k] - Td[k]
        rel.append(float(np.max(np.abs(got - pred)) / max(1e-12, np.max(np.abs(pred)))))
    print(f"  max relative deviation of (I-T)d from h*d   = {max(rel):.3e}")
    print(f"  h profile (level 0..n-1): {['%.4f' % v for v in hvals]}")
    c_fr, _ = coercivity_constant(cf, n, dt)
    print(f"  coercivity constant lambda_min(sym(I-T))    = {c_fr:.6f}   (min h = {min(hvals):.6f})")

    # ------------------------------------- 3. Proposition 5.2: coercivity failure
    sec("3. Proposition 5.2: adapted alphabar >= 0 destroys the coercivity certificate")
    EZ = EZ_minus_closed_form()
    print(f"  E[Z_1^-] with Z_1 = B_(1/2) B_(3/4)  (quadrature) = {EZ:.6f}")
    print(f"  closed form ratio  <(I-T)d,d>/||d||^2 = 1 - (Theta*T/2) E[Z_1^-]")
    print(f"  -> becomes NEGATIVE for T > 2/(Theta E[Z_1^-]) = {2.0/(1.0*EZ):.3f}  (Theta=1)")
    print()
    print("   tree evaluation at d == 1  (Theta=1, beta=2 on [0,T/2), thetabar=0):")
    print("     T      n    tree ratio    closed form   rel.err")
    for (TT, nn) in [(1.0, 12), (4.0, 12), (10.0, 12), (20.0, 12), (25.0, 12),
                     (20.0, 16), (25.0, 16)]:
        ddt = TT / nn
        cp = prop52_coefs(nn, ddt, TT, 1.0)
        dd = [np.ones(2 ** k) for k in range(nn)]
        Td = loop_operator_apply(dd, cp, nn, ddt)
        num = h2_inner([dd[k] - Td[k] for k in range(nn)], dd, nn, ddt)
        den = h2_inner(dd, dd, nn, ddt)
        ratio = num / den
        closed = 1.0 - (1.0 * TT / 2.0) * EZ
        print(f"   {TT:5.1f}  {nn:3d}   {ratio:11.6f}   {closed:11.6f}   "
              f"{abs(ratio-closed)/max(1e-12,abs(closed)):.3f}")

    # ------------------------------------------- 4. how low can the certificate go?
    sec("4. Search: minimise lambda_min(sym(I-T)) over ADAPTED coefficients in range")
    n, T = 7, 3.0
    dt = T / n
    Theta, L1 = 1.0, 1.0

    def rand_coefs(rng, sparse=False):
        ab, be, th = [], [], []
        for k in range(n):
            m = 2 ** k
            a = rng.uniform(0, Theta, m)
            if sparse:
                a = a * (rng.random(m) < 0.5)
            ab.append(a)
            be.append(rng.uniform(0, L1, m))
            th.append(rng.uniform(-Theta, Theta, m))
        return {"alphabar": ab, "beta": be, "thetabar": th}

    def clip(c):
        for k in range(n):
            c["alphabar"][k] = np.clip(c["alphabar"][k], 0.0, Theta)
            c["beta"][k] = np.clip(c["beta"][k], 0.0, L1)
            c["thetabar"][k] = np.clip(c["thetabar"][k], -Theta, Theta)
        return c

    # baseline: worst FROZEN coefficients in range (theory: >= 1)
    best_fr = np.inf
    for _ in range(60):
        t = np.arange(n) * dt
        cf2 = {
            "alphabar": [np.full(2 ** k, rng.uniform(0, Theta)) for k in range(n)],
            "beta": [np.full(2 ** k, rng.uniform(0, L1)) for k in range(n)],
            "thetabar": [np.full(2 ** k, rng.uniform(-Theta, Theta)) for k in range(n)],
        }
        c, _ = coercivity_constant(cf2, n, dt)
        best_fr = min(best_fr, c)
    print(f"  n={n}, T={T}, Theta=L1={Theta}")
    print(f"  best (lowest) coercivity constant over 60 random FROZEN draws = {best_fr:.6f}  (theory >= 1)")

    best = np.inf
    best_c = None
    for start in range(8):
        c = clip(rand_coefs(rng, sparse=(start % 2 == 1)))
        val, _ = coercivity_constant(c, n, dt)
        step = 0.6
        for it in range(220):
            cand = {kk: [v.copy() for v in c[kk]] for kk in c}
            key = ["alphabar", "beta", "thetabar"][it % 3]
            for k in range(n):
                cand[key][k] += rng.normal(0, step, 2 ** k)
            cand = clip(cand)
            v2, _ = coercivity_constant(cand, n, dt)
            if v2 < val:
                val, c = v2, cand
            else:
                step *= 0.985
        if val < best:
            best, best_c = val, c
        print(f"   restart {start}: lambda_min(sym(I-T)) -> {val:.6f}")
    print(f"  BEST adapted coercivity constant = {best:.6f}")

    # --------------------------------------------- 5. full-system injectivity search
    sec("5. Full system (both sectors): smallest singular value of Phi(d,s)")
    n, T = 6, 3.0
    dt = T / n
    for label, c in [("frozen (alphabar=.8, beta=.9, thetabar=.5)",
                      frozen_coefs(n, dt, lambda t: 0.8, lambda t: 0.9, lambda t: 0.5)),
                     ("frozen (alphabar=1, beta=1, thetabar=-1)",
                      frozen_coefs(n, dt, lambda t: 1.0, lambda t: 1.0, lambda t: -1.0))]:
        sm, _ = full_sigma_min(c, n, dt)
        print(f"  {label:44s} sigma_min = {sm:.6f}")

    def rc(rng):
        return {
            "alphabar": [rng.uniform(0, 1.0, 2 ** k) for k in range(n)],
            "beta": [rng.uniform(0, 1.0, 2 ** k) for k in range(n)],
            "thetabar": [rng.uniform(-1.0, 1.0, 2 ** k) for k in range(n)],
        }

    def clip6(c):
        for k in range(n):
            c["alphabar"][k] = np.clip(c["alphabar"][k], 0.0, 1.0)
            c["beta"][k] = np.clip(c["beta"][k], 0.0, 1.0)
            c["thetabar"][k] = np.clip(c["thetabar"][k], -1.0, 1.0)
        return c

    best_sm, best_sc = np.inf, None
    for start in range(6):
        c = rc(rng)
        val, _ = full_sigma_min(c, n, dt)
        step = 0.6
        for it in range(300):
            cand = {kk: [v.copy() for v in c[kk]] for kk in c}
            key = ["alphabar", "beta", "thetabar"][it % 3]
            for k in range(n):
                cand[key][k] += rng.normal(0, step, 2 ** k)
            cand = clip6(cand)
            v2, _ = full_sigma_min(cand, n, dt)
            if v2 < val:
                val, c = v2, cand
            else:
                step *= 0.99
        print(f"   restart {start}: sigma_min -> {val:.6f}")
        if val < best_sm:
            best_sm, best_sc = val, c
    print(f"  BEST adapted sigma_min (n={n}, T={T}, Theta=L1=1) = {best_sm:.6f}")

    if best_sc is not None:
        Gam, Zet = gamma_weight(best_sc, n, dt)
        hmin = min(float((1 + best_sc["beta"][k] * Gam[k]).min()) for k in range(n))
        zmx = max(float(np.abs(Zet[k]).max()) for k in range(n))
        print(f"  at the minimiser: min h = {hmin:.4f} (still >= 1), max |zeta| = {zmx:.4f}")


if __name__ == "__main__":
    main()
