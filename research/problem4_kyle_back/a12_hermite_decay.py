"""Attempt 12 -- the sharp Hermite-decay law for U_F, the spectral threshold,
and the pole-absorption obstruction.

CONTEXT.  Attempt 11's verifier #2 (attempt11_verification2.md par.7) observed,
as an explicitly PARTIAL observation, that the staged family's boundary weight
U_F(x) = -(2/b)(1/V0(x) - 1), V0(x) = v0(1 + eta cos kx), is real-analytic and
periodic, and claimed this gives "geometric" decay of its Hermite coefficients.
Attempt 12 makes this precise and CORRECTS the rate: the decay is
ROOT-EXPONENTIAL, not geometric,

    |a_n| ~ n^{-1/4} exp(-gamma sqrt(n)),
    gamma = arccosh(1/eta) / (k sqrt(t1)),

where a_n are the coefficients of U_F(B_t1) w.r.t. normalized probabilists'
Hermite polynomials in B_t1/sqrt(t1) (B_t1 ~ N(0, t1)), and gamma is the
height of V0's complex zeros (= U_F's poles) over the real axis, in the
standardized variable.  Geometric decay is impossible for ANY function with a
finite-distance complex singularity (it would force entirety).

This script is the numerical side of attempt12's note:

  E1  closed-form Fourier coefficients of U_F vs FFT                (exactness)
  E2  Hermite coefficients: exact mode-sum vs Gauss-Hermite quadrature
      (two genuinely independent methods; also parity check a_odd = 0)
  E3  rate adjudication: fit log|a_n| + (1/4)log n against sqrt(n) (the
      corrected law) and against n (verifier 2's geometric claim), two
      parameter families; slopes vs the theoretical gamma
  E4  the threshold mechanism: (i) non-divisible F -> g*F decays at exactly
      the gamma-law; (ii) the pole-absorption pair F = V0(B),
      gF = -(2/b)(1 - V0(B)): BOTH sides superexponential, F != 0 -- the
      explicit witness that no decay-rate condition alone can force F = 0
  E5  the diagonal Mehler identity and the strip growth bound
      |h_n(x+iy)| <= C(y) n^{1/4} e^{x^2/4} e^{|y| sqrt(n)}  (Lemma H.3)
  E6  Krawtchouk bridge: Walsh-degree spectrum of U_F(B_leaf) on the depth-N
      tree follows the same gamma-law (ties the continuum rate to the
      a9/a10/a11 tree machinery)
  E7  the V0-divisible spectral signature: relative non-deterministic Hermite
      mass of V0(B) (what a pole-absorbing kernel trace must carry) vs the
      measured near-kernel direction's committed value from attempt 10

All expectations are w.r.t. B_t1 ~ N(0, t1); "Hermite coefficient n" always
means the coefficient of He_n(B_t1/sqrt(t1))/sqrt(n!).
"""
import numpy as np
from math import lgamma, log, sqrt, exp, cosh, acosh, pi
from fractions import Fraction
import math


# ----------------------------------------------------------------------------
# families
# ----------------------------------------------------------------------------
class Family:
    def __init__(self, name, b, v0, eta, k, t1):
        self.name, self.b, self.v0, self.eta, self.k, self.t1 = \
            name, b, v0, eta, k, t1
        self.s = sqrt(1.0 - eta * eta)
        self.r = (1.0 - self.s) / eta                  # Fourier ratio
        self.delta = acosh(1.0 / eta) / k              # pole height, x-variable
        self.gamma = self.delta / sqrt(t1)             # pole height, standardized
        self.xi1 = k * sqrt(t1)                        # frequency of mode 1

    def V0(self, x):
        return self.v0 * (1.0 + self.eta * np.cos(self.k * x))

    def UF(self, x):
        return -(2.0 / self.b) * (1.0 / self.V0(x) - 1.0)

    def A(self, m):
        """Closed-form cosine-Fourier coefficients of U_F:
        U_F(x) = A_0 + sum_{m>=1} A_m cos(m k x)."""
        if m == 0:
            return -(2.0 / self.b) * (1.0 / (self.v0 * self.s) - 1.0)
        return -(4.0 / (self.b * self.v0 * self.s)) * ((-self.r) ** m)


# reference staged family (attempt 7 Lemma 5.1 / Thm 5.2; T = 3.2 > tau* = 3.07,
# so t1 = T - tau2 = 1.7) and a second family to test the law tracks gamma
FAM1 = Family("F1 (reference, a=2,b=4,th=1)", b=4.0, v0=1e-2, eta=0.3, k=1.4, t1=1.7)
FAM2 = Family("F2 (eta=0.5, k=1.0, t1=1.0)",  b=4.0, v0=1e-2, eta=0.5, k=1.0, t1=1.0)


# ----------------------------------------------------------------------------
# E1 -- Fourier closed form vs FFT
# ----------------------------------------------------------------------------
def e1(fam, M=1 << 14, mmax=40):
    x = np.arange(M) * (2.0 * pi / fam.k) / M
    f = fam.UF(x)
    c = np.fft.rfft(f) / M
    A_fft = np.empty(mmax + 1)
    A_fft[0] = c[0].real
    A_fft[1:] = 2.0 * c[1:mmax + 1].real
    A_cf = np.array([fam.A(m) for m in range(mmax + 1)])
    # FFT noise floor ~ eps * max|f|; compare relatively only above it
    floor = 1e-12 * np.max(np.abs(f))
    big = np.abs(A_cf) > floor
    rel = np.max(np.abs(A_fft[big] - A_cf[big]) / np.abs(A_cf[big]))
    absn = np.max(np.abs(A_fft - A_cf)) / np.abs(A_cf[0])
    print(f"[E1] {fam.name}: closed-form vs FFT Fourier coeffs: max rel err "
          f"above noise floor (m<={np.max(np.nonzero(big))}): {rel:.3e}; "
          f"max |diff|/|A_0| over m<={mmax}: {absn:.3e}")
    print(f"     r = {fam.r:.6f}  (predicted e^-k*delta = "
          f"{exp(-fam.k * fam.delta):.6f}),  delta = {fam.delta:.6f},  "
          f"gamma = {fam.gamma:.6f}")


# ----------------------------------------------------------------------------
# Hermite coefficients, method 1: exact mode-sum (log-domain, signed)
# ----------------------------------------------------------------------------
def herm_coeff_modesum(fam, n, mmax=None):
    """a_n of U_F(B_t1); exact formula
       a_n = (-1)^{n/2} sum_{m>=1} A_m e^{-xi_m^2/2} xi_m^n / sqrt(n!),  n even
       a_0 = A_0 + sum A_m e^{-xi_m^2/2};   a_n = 0, n odd."""
    if n % 2 == 1:
        return 0.0
    if mmax is None:
        mmax = int(3.0 * sqrt(max(n, 1)) / fam.xi1) + 60
    if n == 0:
        return fam.A(0) + math.fsum(
            fam.A(m) * exp(-0.5 * (m * fam.xi1) ** 2) for m in range(1, mmax + 1))
    logs, signs = [], []
    lg = 0.5 * lgamma(n + 1)
    base = log(4.0 / (fam.b * fam.v0 * fam.s))
    for m in range(1, mmax + 1):
        xi = m * fam.xi1
        logs.append(base + m * log(fam.r) - 0.5 * xi * xi + n * log(xi) - lg)
        signs.append(-((-1.0) ** m))       # A_m sign = -(-1)^m * |A_m|
    logs = np.array(logs); signs = np.array(signs)
    L = logs.max()
    ssum = float(np.sum(signs * np.exp(logs - L)))
    val = ((-1.0) ** (n // 2)) * ssum * exp(L)
    return val


# ----------------------------------------------------------------------------
# Hermite coefficients, method 2: trapezoid quadrature on the weighted
# integrand (spectrally accurate for entire/strip-analytic decaying
# integrands: error ~ e^{-2 pi (strip)/h}); works for ARBITRARY F:
#     a_n(F) = E[F(B) hhat_n(B/sqrt(t1))]
#            = (2 pi)^{-1/2} int F(sqrt(t1) x) phi_n(x) e^{-x^2/4} dx,
# with phi_n(x) := hhat_n(x) e^{-x^2/4} Cramer-bounded (|phi_n| <= 1.087):
# no overflow anywhere.  Genuinely independent of the mode-sum method.
# ----------------------------------------------------------------------------
def herm_coeffs_trap(fam, F, nmax, L=32.0, h=0.01):
    x = np.arange(-L, L + h / 2, h)
    fv = F(np.sqrt(fam.t1) * x)
    e4th = np.exp(-0.25 * x * x)
    phi_prev = e4th.copy()                 # phi_0
    phi_cur = x * e4th                     # phi_1
    out = np.empty(nmax + 1)
    out[0] = np.sum(fv * phi_prev * e4th) * h / sqrt(2.0 * pi)
    if nmax >= 1:
        out[1] = np.sum(fv * phi_cur * e4th) * h / sqrt(2.0 * pi)
    for n in range(1, nmax):
        phi_next = (x * phi_cur - sqrt(n) * phi_prev) / sqrt(n + 1.0)
        phi_prev, phi_cur = phi_cur, phi_next
        out[n + 1] = np.sum(fv * phi_cur * e4th) * h / sqrt(2.0 * pi)
    return out


def e2(fam, nchk=(0, 2, 8, 20, 60, 120, 200, 240)):
    aq = herm_coeffs_trap(fam, fam.UF, max(nchk))
    worst = 0.0
    for n in nchk:
        ams = herm_coeff_modesum(fam, n)
        rel = abs(aq[n] - ams) / max(abs(ams), 1e-300)
        worst = max(worst, rel)
    odd = np.max(np.abs(aq[1:min(len(aq), 201):2]))
    print(f"[E2] {fam.name}: mode-sum vs quadrature, max rel diff over "
          f"n in {nchk}: {worst:.3e}; max |a_odd| (n<=199): {odd:.3e} "
          f"(parity: exact 0)")


# ----------------------------------------------------------------------------
# E3 -- rate adjudication
# ----------------------------------------------------------------------------
def fit_line(u, y):
    A = np.vstack([u, np.ones_like(u)]).T
    coef, res, _, _ = np.linalg.lstsq(A, y, rcond=None)
    yhat = A @ coef
    ss_res = float(np.sum((y - yhat) ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    return coef[0], coef[1], 1.0 - ss_res / ss_tot


def e3(fam, nmin=40, nmax=400):
    ns = np.arange(nmin, nmax + 1, 2)
    av = np.array([herm_coeff_modesum(fam, int(n)) for n in ns])
    ok = np.abs(av) > 0
    ns, av = ns[ok], av[ok]
    y = np.log(np.abs(av)) + 0.25 * np.log(ns)
    s_root, _, r2_root = fit_line(np.sqrt(ns.astype(float)), y)
    s_geo, _, r2_geo = fit_line(ns.astype(float), y)
    # curvature diagnostic for the geometric fit: mean residual, ends vs middle
    A = np.vstack([ns.astype(float), np.ones_like(ns, dtype=float)]).T
    coef, _, _, _ = np.linalg.lstsq(A, y, rcond=None)
    resid = y - A @ coef
    third = len(ns) // 3
    curv = np.mean(resid[:third]) + np.mean(resid[-third:]) - 2 * np.mean(resid[third:2 * third])
    print(f"[E3] {fam.name}: n in [{nmin},{nmax}] even")
    print(f"     root-exponential fit: slope = {s_root:+.5f} vs -gamma = "
          f"{-fam.gamma:+.5f}  (dev {100 * abs(s_root + fam.gamma) / fam.gamma:.2f}%),"
          f"  R^2 = {r2_root:.6f}")
    print(f"     geometric fit       : slope = {s_geo:+.6f},  R^2 = {r2_geo:.6f},"
          f"  end-vs-middle curvature = {curv:+.3f} (0 for a true line)")
    # windowed apparent-geometric-slope discriminator: if the truth is
    # y = -gamma sqrt(n), the apparent d y/d n in a window centered nbar is
    # -gamma/(2 sqrt(nbar)): early/late slope ratio = sqrt(nbar_late/nbar_early).
    # If the truth were geometric, the ratio would be 1.
    wE = (ns >= nmin) & (ns <= nmin + 120)
    wL = (ns >= nmax - 120) & (ns <= nmax)
    sE, _, _ = fit_line(ns[wE].astype(float), y[wE])
    sL, _, _ = fit_line(ns[wL].astype(float), y[wL])
    nbE, nbL = float(np.mean(ns[wE])), float(np.mean(ns[wL]))
    print(f"     windowed geometric slopes: early {sE:+.5f} (nbar={nbE:.0f}), "
          f"late {sL:+.5f} (nbar={nbL:.0f}); ratio early/late = {sE / sL:.3f} "
          f"vs sqrt(nbar_L/nbar_E) = {sqrt(nbL / nbE):.3f} (root-exp predicts"
          f" these match; geometric predicts 1.000)")


# ----------------------------------------------------------------------------
# E4 -- threshold mechanism and the pole-absorption pair
# ----------------------------------------------------------------------------
def tail_slope(fam, F, nmin=60, nmax=240):
    a = herm_coeffs_trap(fam, F, nmax)
    ns = np.arange(nmin, nmax + 1, 2)
    vals = a[ns]
    ok = np.abs(vals) > 1e-290
    ns, vals = ns[ok], vals[ok]
    y = np.log(np.abs(vals)) + 0.25 * np.log(ns)
    s, _, r2 = fit_line(np.sqrt(ns.astype(float)), y)
    return s, r2, a


def e4(fam):
    # (i) non-divisible F: F = cos(c B) with c = 0.4k -- F's zeros are real,
    #     so F does not vanish at U_F's (complex) poles: gF keeps the poles.
    c = 0.4 * fam.k
    F_nd = lambda x: np.cos(c * x)
    gF_nd = lambda x: fam.UF(x) * np.cos(c * x)
    s_nd, r2_nd, _ = tail_slope(fam, gF_nd)
    print(f"[E4] {fam.name}:")
    print(f"     (i) g*cos(0.4 k x) [poles NOT absorbed]: fitted sqrt-slope "
          f"{s_nd:+.5f} vs -gamma = {-fam.gamma:+.5f} "
          f"(dev {100 * abs(s_nd + fam.gamma) / fam.gamma:.2f}%), R^2 = {r2_nd:.5f}")
    # (ii) the pole-absorption pair: F = V0(B), gF = -(2/b)(1 - V0(B)).
    #      Both single-frequency: superexponential decay.  Verify quadrature
    #      of the literal product g*F against the closed form of -(2/b)(1-V0),
    #      then report both spectra at benchmark n.
    aF = herm_coeffs_trap(fam, fam.V0, 120)
    aP = herm_coeffs_trap(fam, lambda x: fam.UF(x) * fam.V0(x), 120)
    xi = fam.xi1
    # closed form for -(2/b)(1-V0(B)): const + (2 v0 eta / b) cos(k B)
    def cf_gV0(n):
        if n == 0:
            return -(2.0 / fam.b) * (1.0 - fam.v0) \
                + (2.0 * fam.v0 * fam.eta / fam.b) * exp(-0.5 * xi * xi)
        if n % 2 == 1:
            return 0.0
        return (2.0 * fam.v0 * fam.eta / fam.b) * ((-1.0) ** (n // 2)) \
            * exp(-0.5 * xi * xi) * xi ** n / exp(0.5 * lgamma(n + 1))
    worst = max(abs(aP[n] - cf_gV0(n)) / max(abs(cf_gV0(n)), 1e-300)
                for n in (0, 2, 6, 12, 20))
    print(f"     (ii) pole-absorption pair: quad(g*V0) vs closed form "
          f"-(2/b)(1-V0): max rel diff (n<=20): {worst:.3e}")
    gl = lambda n: -fam.gamma * sqrt(n) - 0.25 * log(n)   # gamma-law log-mag
    xi = fam.xi1

    def cf_logV0(n):     # closed-form log|a_n| of V0(B), single mode
        return log(fam.v0 * fam.eta) - 0.5 * xi * xi + n * log(xi) \
            - 0.5 * lgamma(n + 1)
    for n in (20, 60, 100):
        meas = (f"meas {np.log(np.abs(aF[n])):8.2f}/{np.log(np.abs(aP[n])):8.2f}"
                if n <= 20 else "meas at quad noise floor (~ -45)")
        print(f"          n={n:3d}: closed-form log|a_n(V0)| = "
              f"{cf_logV0(n):9.2f}  [{meas}],  gamma-law ~{gl(n):7.2f} "
              f"(+ n-indep const)")
    print(f"          -> BOTH sides of the pair decay superexponentially, far"
          f" below the gamma-law:")
    print(f"             the witness pair (F, gF) = (V0(B), -(2/b)(1-V0(B))),"
          f" F != 0.")


# ----------------------------------------------------------------------------
# E5 -- diagonal Mehler identity and the strip growth bound (Lemma H.3)
# ----------------------------------------------------------------------------
def hhat_complex(z, nmax):
    """Normalized probabilists' Hermite polynomials at complex z, n=0..nmax."""
    out = np.empty(nmax + 1, dtype=complex)
    out[0] = 1.0
    if nmax >= 1:
        out[1] = z
    for n in range(1, nmax):
        out[n + 1] = (z * out[n] - sqrt(n) * out[n - 1]) / sqrt(n + 1.0)
    return out


def mehler_diag_closed(s, x, y):
    return (1.0 - s * s) ** (-0.5) * exp(x * x * s / (1.0 + s)
                                         + y * y * s / (1.0 - s))


def e5():
    print("[E5] diagonal Mehler identity  sum_n s^n |hhat_n(z)|^2 "
          "= (1-s^2)^{-1/2} e^{x^2 s/(1+s) + y^2 s/(1-s)}")
    for (s, x, y, N) in ((0.85, 0.7, 0.9, 4000), (0.6, -1.3, 0.5, 1500),
                         (0.9, 2.0, 1.2, 12000)):
        h = hhat_complex(x + 1j * y, N)
        lhs = float(np.sum((s ** np.arange(N + 1)) * np.abs(h) ** 2))
        rhs = mehler_diag_closed(s, x, y)
        print(f"     s={s}, z={x}+{y}i: series/closed = {lhs / rhs:.10f}")
    # the strip bound with the SHARP exponent |y| sqrt(n): check
    # sup over samples of |hhat_n(x+iy)| e^{-x^2/4 - |y| sqrt(n)} stays
    # subexponential in n (report the max over a grid, several n)
    print("     growth bound: max over x-grid of "
          "|hhat_n(x+iy)| e^{-x^2/4-|y|sqrt(n)}  (should grow at most "
          "polynomially in n):")
    xs = np.linspace(-8.0, 8.0, 33)
    for y in (0.5, 1.0):
        row = []
        for n in (10, 40, 160, 640):
            m = max(abs(hhat_complex(x + 1j * y, n)[n])
                    * exp(-0.25 * x * x - y * sqrt(n)) for x in xs)
            row.append(f"n={n}: {m:8.3f}")
        print(f"       y={y}: " + ",  ".join(row))


# ----------------------------------------------------------------------------
# E6 -- Krawtchouk bridge: Walsh-degree spectrum of U_F(B_leaf) on the tree
# ----------------------------------------------------------------------------
def e6(fam, N=64, dmax=20):
    dt = fam.t1 / N
    Bvals = np.array([sqrt(dt) * (N - 2 * w) for w in range(N + 1)])
    fvals = fam.UF(Bvals)
    # exact rational Krawtchouk-weighted coefficients:
    # fhat_d = sum_w [2^-N C(N,w) K_d(w)/C(N,d)] f_w,  mass_d = C(N,d) fhat_d^2
    print(f"[E6] {fam.name}: Walsh-degree spectrum of U_F(B_leaf), depth N={N}")
    us, ys = [], []
    for d in range(0, dmax + 1, 2):
        fhat = 0.0
        CNd = math.comb(N, d)
        for w in range(N + 1):
            K = sum((-1) ** j * math.comb(w, j) * math.comb(N - w, d - j)
                    for j in range(max(0, d - (N - w)), min(d, w) + 1))
            coef = Fraction(math.comb(N, w) * K, (1 << N) * CNd)
            fhat += float(coef) * fvals[w]
        mass = CNd * fhat * fhat
        if d >= 4 and mass > 0:
            us.append(sqrt(d)); ys.append(0.5 * log(mass) + 0.25 * log(d))
        if d in (0, 2, 6, 12, 16, 20):
            print(f"     d={d:2d}: mass = {mass:.4e}")
    sl, _, r2 = fit_line(np.array(us), np.array(ys))
    print(f"     fitted sqrt-slope of sqrt(mass_d) over d in [4,{dmax}]: "
          f"{sl:+.4f} vs -gamma = {-fam.gamma:+.4f} "
          f"(dev {100 * abs(sl + fam.gamma) / fam.gamma:.1f}%), R^2 = {r2:.4f}"
          f"  [finite-N Krawtchouk-vs-Hermite deviation grows with d/N]")


# ----------------------------------------------------------------------------
# E7 -- the V0-divisible spectral signature
# ----------------------------------------------------------------------------
def e7(fam):
    a = herm_coeffs_trap(fam, fam.V0, 60)
    tot = float(np.sum(a ** 2))
    nondet = float(np.sum(a[1:] ** 2))
    print(f"[E7] {fam.name}: V0(B)'s relative non-deterministic Hermite mass "
          f"= {nondet / tot:.4e}")
    print(f"     (a V0-divisible boundary trace with slowly-varying analytic "
          f"factor carries ~this fraction outside degree 0;")
    print(f"      attempt 10's committed measurement of the near-kernel "
          f"direction: 1 - mass(deg 0) = 3.5e-06 at n=10 -- four orders "
          f"of magnitude below the divisible signature.)")


# ----------------------------------------------------------------------------
if __name__ == "__main__":
    import time
    t0 = time.time()
    for fam in (FAM1, FAM2):
        e1(fam)
    for fam in (FAM1, FAM2):
        e2(fam)
    for fam in (FAM1, FAM2):
        e3(fam)
    for fam in (FAM1, FAM2):
        e4(fam)
    e5()
    for fam in (FAM1, FAM2):
        e6(fam)
    e7(FAM1)
    print(f"[done] total {time.time() - t0:.1f}s")
