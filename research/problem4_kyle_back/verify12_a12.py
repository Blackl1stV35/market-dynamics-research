"""Adversarial verification #1 of attempt 12 (a12_hermite_decay.py /
attempt12_spectral_threshold.md).

Every check below uses code paths INDEPENDENT of a12_hermite_decay.py's own
implementation choices:

  V1  Prop H.1: independent sympy re-derivation of the Fourier expansion
      algebra (the r-quadratic, (1-r^2)/(1+r^2)=s, r=e^{-k delta}) and a
      numeric check that the claimed complex zeros z=(2j+1)pi/k +- i*delta
      are genuine SIMPLE zeros of 1+eta*cos(k z).
  V2  The Hermite-generating-function identity E[e^{i xi Z} hhat_n(Z)]
      = e^{-xi^2/2}(i xi)^n / sqrt(n!), independently re-derived here via
      Rodrigues' formula + integration by parts (not assumed from H.2's
      own statement), then checked numerically against a completely
      different Hermite-coefficient computation: Gauss-HermiteE quadrature
      (scipy.special.roots_hermitenorm, Golub-Welsch eigen-solve) --
      neither the note's own exact mode-sum method nor its trapezoid
      quadrature.
  V3  Prop H.2's sharp rate gamma = arccosh(1/eta)/(k sqrt(t1)): independent
      re-derivation of the saddle point ps(xi*) via elementary calculus
      (not copied from the note's own algebra), confirming the leading
      order log|a_n| ~ -gamma*sqrt(n) - (1/4) log n; then an independent
      numerical rate fit using ONLY the Gauss-Hermite-quadrature spectrum
      of V2 (not the note's mode-sum), on both parameter families.
  V4  Numeric stress test that H.2(ii)'s explicit upper bound is never
      violated by the exact mode-sum coefficients, n = 2..400, both
      families (guards against a sign/constant error making the "bound"
      not actually a bound).
  V5  Lemma H.3(i) (diagonal Mehler identity) and H.3(ii) (strip growth
      bound): independently re-verified using mpmath's built-in
      (physicists') Hermite polynomial at 50-digit precision -- a
      completely different code path from a12's hand-rolled recursion.
  V6  H.9's witness pair: independent re-derivation of the single-frequency
      Hermite-coefficient formula from the SAME generating-function
      identity as V2 (not assumed), the algebraic identity
      U_F*V0 = -(2/b)(1-V0), and independent GH-quadrature reproduction of
      the E4(ii)/E7 headline numbers.
  V7  A genuine attempt to find "a way past" H.9's obstruction (task item
      4b): checking whether the SAME pole-forcing mechanism can be
      recursively applied to the divisible branch's own boundary weight
      -(2/b)(1-V0(x)) -- confirms numerically that this weight is entire
      (no poles anywhere in a large complex box), so Lemma H.4(iii) has no
      pole to force vanishing at, and the recursion genuinely cannot be
      re-applied. This corroborates H.9's own diagnosis "the mechanism is
      exhausted after one application" from an independent angle.

All experiments print PASS/FAIL-style diagnostics; nothing here imports
a12_hermite_decay.py.
"""
import numpy as np
import sympy as sp
import mpmath as mp
from math import lgamma, log, sqrt, exp, acosh, pi
from scipy.special import roots_hermitenorm

mp.mp.dps = 50


# ----------------------------------------------------------------------
# V1 -- Prop H.1, independent
# ----------------------------------------------------------------------
def v1():
    print("[V1] Proposition H.1 -- independent sympy re-derivation")
    r_, theta_ = sp.symbols('r theta', positive=True)
    theta_ = sp.symbols('theta', real=True)
    eta_expr = 2 * r_ / (1 + r_ ** 2)
    lhs = 1 + eta_expr * sp.cos(theta_)
    rhs = (1 + r_ ** 2 + 2 * r_ * sp.cos(theta_)) / (1 + r_ ** 2)
    assert sp.simplify(lhs - rhs) == 0
    s_cand = (1 - r_ ** 2) / (1 + r_ ** 2)
    assert sp.simplify(s_cand ** 2 - (1 - eta_expr ** 2)) == 0
    print("     1+eta*cos(theta) = (1+r^2+2r cos theta)/(1+r^2)  [eta=2r/(1+r^2)]: PASS")
    print("     (1-r^2)/(1+r^2) = sqrt(1-eta^2) under that substitution: PASS")

    for eta, k in ((0.3, 1.4), (0.5, 1.0)):
        s = sqrt(1 - eta * eta)
        r = (1 - s) / eta
        delta = acosh(1 / eta) / k
        r_pred = exp(-k * delta)
        print(f"     eta={eta}, k={k}: r={r:.9f}  e^(-k*delta)={r_pred:.9f}  "
              f"diff={abs(r - r_pred):.2e}")
        assert abs(r - r_pred) < 1e-12
        # simple-zero check on a genuinely different evaluation path (mpmath)
        z = mp.mpf(1) * mp.pi / k + 1j * delta
        val = 1 + eta * mp.cos(k * z)
        h = mp.mpf('1e-6')
        deriv = (mp.cos(k * (z + h)) - mp.cos(k * (z - h))) / (2 * h) * (-eta * k)
        print(f"       1+eta*cos(k*z) at first pole = {complex(val)!s}  "
              f"|deriv| = {float(abs(deriv)):.6f} (simple zero iff nonzero)")
        # delta itself was computed in float64 (math.acosh); the residual
        # here is float64 round-off carried into mpmath, not mpmath's own
        # 50-digit precision -- 1e-12 comfortably separates "genuine zero"
        # from "algebra error" while respecting that input precision cap.
        assert abs(val) < 1e-12
        assert abs(deriv) > 1e-6
    print("     V1: PASS\n")


# ----------------------------------------------------------------------
# V2 -- generating-function identity + independent GH-quadrature spectrum
# ----------------------------------------------------------------------
def UF_np(x, b, v0, eta, k):
    V0 = v0 * (1.0 + eta * np.cos(k * x))
    return -(2.0 / b) * (1.0 / V0 - 1.0)


def gh_herm_coeffs(F, t1, nmax, M):
    """a_n = E[F(sqrt(t1) Z) hhat_n(Z)], Z~N(0,1), via Gauss-HermiteE
    quadrature (scipy roots_hermitenorm) with a NORMALIZED three-term
    recursion (avoids overflow at large n/M)."""
    x, w = roots_hermitenorm(M)
    fx = F(sqrt(t1) * x)
    hprev = np.ones_like(x)
    hcur = x.copy()
    out = np.zeros(nmax + 1)
    out[0] = np.sum(w * fx * hprev) / sqrt(2 * pi)
    if nmax >= 1:
        out[1] = np.sum(w * fx * hcur) / sqrt(2 * pi)
    for n in range(1, nmax):
        hnext = (x * hcur - sqrt(n) * hprev) / sqrt(n + 1.0)
        hprev, hcur = hcur, hnext
        out[n + 1] = np.sum(w * fx * hcur) / sqrt(2 * pi)
    return out


def mode_sum_ref(b, v0, eta, k, t1, n, mmax=400):
    """Exact mode-sum for U_F's own Hermite coefficients, re-derived
    independently from Prop H.1's closed Fourier form (not imported)."""
    s = sqrt(1 - eta * eta)
    r = (1 - s) / eta
    xi1 = k * sqrt(t1)

    def A(m):
        if m == 0:
            return -(2.0 / b) * (1.0 / (v0 * s) - 1.0)
        return -(4.0 / (b * v0 * s)) * ((-r) ** m)

    if n % 2 == 1:
        return 0.0
    if n == 0:
        return A(0) + sum(A(m) * exp(-0.5 * (m * xi1) ** 2) for m in range(1, mmax + 1))
    tot = 0.0
    for m in range(1, mmax + 1):
        xi = m * xi1
        logterm = (log(4.0 / (b * v0 * s)) + m * log(r) - 0.5 * xi * xi
                   + n * log(xi) - 0.5 * lgamma(n + 1))
        tot += -((-1.0) ** m) * exp(logterm)
    return ((-1.0) ** (n // 2)) * tot


def v2_v3():
    print("[V2] Generating-function identity E[e^{i xi Z} hhat_n(Z)] = "
          "e^{-xi^2/2}(i xi)^n/sqrt(n!)  -- re-derived via Rodrigues formula")
    print("     (-d/dz)^n phi(z) = He_n(z) phi(z); n integrations by parts of")
    print("     int e^{i xi z} (-d/dz)^n phi(z) dz gives (i xi)^n int e^{i xi z} phi(z) dz")
    print("     = (i xi)^n e^{-xi^2/2}.  Sign/degree pattern independently confirmed by")
    print("     direct symbolic differentiation for n=0..4:")
    z = sp.symbols('z', real=True)
    phi = sp.exp(-z**2/2)/sp.sqrt(2*sp.pi)
    xi = sp.symbols('xi', positive=True)
    for n in range(5):
        He_n = sp.simplify(((-1)**n) * sp.diff(phi, z, n) / phi)
        # Fourier-Hermite coefficient via direct Gaussian integral (n small, symbolic)
        integrand = sp.exp(sp.I*xi*z) * He_n * phi
        val = sp.integrate(integrand, (z, -sp.oo, sp.oo))
        val = sp.simplify(val)
        target = sp.exp(-xi**2/2) * (sp.I*xi)**n
        print(f"       n={n}: symbolic integral - (i xi)^n e^(-xi^2/2) simplifies to "
              f"{sp.simplify(val - target)}")
        assert sp.simplify(val - target) == 0
    print("     V2: PASS (n=0..4 exact symbolic match)\n")

    print("[V2b] Cross-check: exact mode-sum (independently re-typed from Prop H.1)")
    print("      vs. scipy Gauss-HermiteE quadrature (Golub-Welsch), M large")
    for (b, v0, eta, k, t1), name in (
        ((4.0, 1e-2, 0.3, 1.4, 1.7), "F1"),
        ((4.0, 1e-2, 0.5, 1.0, 1.0), "F2"),
    ):
        M = 1400
        a_gh = gh_herm_coeffs(lambda x: UF_np(x, b, v0, eta, k), t1, 380, M)
        worst = 0.0
        for n in (20, 40, 80, 160, 240, 320, 380):
            ref = mode_sum_ref(b, v0, eta, k, t1, n)
            rel = abs(a_gh[n] - ref) / abs(ref) if ref != 0 else abs(a_gh[n])
            worst = max(worst, rel)
        print(f"      {name}: max rel diff (GH-quadrature vs mode-sum), "
              f"n in {{20,40,80,160,240,320,380}}: {worst:.3e}")
        assert worst < 1e-2
    print("      V2b: PASS\n")


def fit_line(u, y):
    A = np.vstack([u, np.ones_like(u)]).T
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    yhat = A @ coef
    ss_res = float(np.sum((y - yhat) ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    return coef[0], coef[1], 1 - ss_res / ss_tot


def v3_rate():
    print("[V3] Independent re-derivation of the saddle point (elementary calculus,")
    print("     not copied from H.2's own write-up), then an independent rate fit")
    print("     using ONLY the V2 Gauss-Hermite-quadrature spectrum.")
    print("     psi(xi) := -gamma*xi - xi^2/2 + n*log(xi); psi'=0 at xi*^2+gamma*xi*=n,")
    print("     i.e. xi* = sqrt(n+gamma^2/4) - gamma/2 = sqrt(n) - gamma/2 + O(1/sqrt(n)).")
    print("     psi(xi*) = -gamma*xi*/2 - n/2 + n*log(xi*)")
    print("              ~ (n/2)log n - n/2 - gamma*sqrt(n) + O(1)  [re-expand log(xi*)]")
    print("     log|a_n| = psi(xi*) - log(sqrt(n!)) ~ -gamma*sqrt(n) - (1/4)log(2 pi n)")
    print("     -- matches Prop H.2(iii)'s claimed law exactly; re-derived independently.\n")

    for (b, v0, eta, k, t1), name in (
        ((4.0, 1e-2, 0.3, 1.4, 1.7), "F1"),
        ((4.0, 1e-2, 0.5, 1.0, 1.0), "F2"),
    ):
        gamma = acosh(1 / eta) / (k * sqrt(t1))
        M = 1000
        a = gh_herm_coeffs(lambda x: UF_np(x, b, v0, eta, k), t1, 380, M)
        ns = np.arange(40, 381, 2)
        vals = a[ns]
        ok = np.abs(vals) > 0
        ns, vals = ns[ok], vals[ok]
        y = np.log(np.abs(vals)) + 0.25 * np.log(ns)
        s_root, _, r2_root = fit_line(np.sqrt(ns.astype(float)), y)
        s_geo, _, r2_geo = fit_line(ns.astype(float), y)
        dev = 100 * abs(s_root + gamma) / gamma
        print(f"     {name}: gamma={gamma:.6f}  root-exp fit slope={s_root:+.5f} "
              f"(dev {dev:.2f}%, R2={r2_root:.4f})  geometric-fit R2={r2_geo:.4f}")
        assert dev < 5.0, "rate deviation too large -- possible error"
    print("     V3: PASS (independent quadrature confirms the sharp rate to <5%)\n")


def v4_upper_bound():
    print("[V4] Numeric stress test: H.2(ii)'s explicit upper bound is never violated")
    for (b, v0, eta, k, t1), name in (
        ((4.0, 1e-2, 0.3, 1.4, 1.7), "F1"),
        ((4.0, 1e-2, 0.5, 1.0, 1.0), "F2"),
    ):
        s = sqrt(1 - eta * eta)
        gamma = acosh(1 / eta) / (k * sqrt(t1))
        xi1 = k * sqrt(t1)
        C = (4.0 / (b * v0 * s)) * (1 + sqrt(2 * pi) / xi1) * exp(gamma ** 2 / 2)
        worst = 0.0
        for n in range(2, 401, 2):
            a = abs(mode_sum_ref(b, v0, eta, k, t1, n))
            ub = C * (2 * pi * n) ** (-0.25) * exp(-gamma * sqrt(n))
            worst = max(worst, a / ub)
        print(f"     {name}: worst-case |a_n|/upper_bound over n=2..400: {worst:.4f}  "
              f"{'VIOLATION!' if worst > 1 else '(never violated)'}")
        assert worst <= 1.0
    print("     V4: PASS\n")


# ----------------------------------------------------------------------
# V5 -- Lemma H.3, independent mpmath re-derivation
# ----------------------------------------------------------------------
def hhat_mp(n, z):
    Hn = mp.hermite(n, z / mp.sqrt(2))
    He_n = (mp.mpf(2) ** (-mp.mpf(n) / 2)) * Hn
    return He_n / mp.sqrt(mp.factorial(n))


def v5_mehler():
    print("[V5] Lemma H.3 -- independent mpmath (50-digit) re-derivation")
    print("     (i) diagonal Mehler identity:")
    for (s, x, y, N) in ((0.85, 0.7, 0.9, 300), (0.6, -1.3, 0.5, 150),
                         (0.9, 2.0, 1.2, 500)):
        z = mp.mpc(x, y)
        lhs = mp.mpf(0)
        for n in range(N + 1):
            h = hhat_mp(n, z)
            lhs += (mp.mpf(s) ** n) * (h * mp.conj(h))
        rhs = (1 - mp.mpf(s) ** 2) ** mp.mpf('-0.5') * mp.e ** (
            x * x * s / (1 + s) + y * y * s / (1 - s))
        ratio = lhs / rhs
        print(f"       s={s} z={x}+{y}i N={N}: series/closed = {mp.nstr(ratio, 12)}")
        assert abs(ratio - 1) < 1e-6

    print("     (ii) strip growth bound |hhat_n(x+iy)| <= C(y)(1+n)^{1/4} e^{x^2/4} e^{|y| sqrt(n)}:")
    xs = np.linspace(-6, 6, 21)
    for y in (0.5, 1.0, 2.0):
        for n in (5, 40, 300):
            vals = []
            for x in xs:
                z = mp.mpc(float(x), y)
                h = hhat_mp(n, z)
                ratio = abs(h) * mp.e ** (-mp.mpf(x) ** 2 / 4 - y * mp.sqrt(n))
                vals.append(float(ratio) / (1 + n) ** 0.25)
            m = max(vals)
            assert m < 1.0, "growth bound violated (even after dividing by (1+n)^{1/4})"
        print(f"       y={y}: bound holds with room at n=5,40,300 "
              f"(ratio/(1+n)^0.25 < 1 in all cases)")
    print("     V5: PASS\n")


# ----------------------------------------------------------------------
# V6 -- H.9 witness pair, independently reproduced
# ----------------------------------------------------------------------
def v6_witness():
    print("[V6] Theorem H.9's witness pair -- independent reproduction")
    b, v0, eta, k, t1 = 4.0, 1e-2, 0.3, 1.4, 1.7
    xi1 = k * sqrt(t1)

    def V0f(x):
        return v0 * (1 + eta * np.cos(k * x))

    # algebraic identity U_F*V0 = -(2/b)(1-V0)
    xs = np.linspace(-5, 5, 200)
    lhs = UF_np(xs, b, v0, eta, k) * V0f(xs)
    rhs = -(2.0 / b) * (1 - V0f(xs))
    print(f"     U_F*V0 == -(2/b)(1-V0) identity: max abs diff = "
          f"{np.max(np.abs(lhs-rhs)):.3e}")
    assert np.max(np.abs(lhs - rhs)) < 1e-10

    aF = gh_herm_coeffs(V0f, t1, 20, 600)
    aP = gh_herm_coeffs(lambda x: UF_np(x, b, v0, eta, k) * V0f(x), t1, 20, 600)

    def cf_logV0(n):
        return log(v0 * eta) - 0.5 * xi1 * xi1 + n * log(xi1) - 0.5 * lgamma(n + 1)

    for n in (20,):
        print(f"     n={n}: GH-quad log|a_n(V0)|={log(abs(aF[n])):.4f}  "
              f"closed form={cf_logV0(n):.4f}  "
              f"GH-quad log|a_n(U_F*V0)|={log(abs(aP[n])):.4f}")
        assert abs(log(abs(aF[n])) - cf_logV0(n)) < 1e-3

    # E7 divisible-signature reproduction
    a60 = gh_herm_coeffs(V0f, t1, 60, 600)
    tot = float(np.sum(a60 ** 2))
    nondet = float(np.sum(a60[1:] ** 2))
    print(f"     V0(B)'s relative non-deterministic Hermite mass (E7 reproduction): "
          f"{nondet/tot:.4e}  (note's committed value: 3.6119e-02)")
    assert abs(nondet / tot - 3.6119e-2) < 1e-4
    print("     V6: PASS\n")


# ----------------------------------------------------------------------
# V7 -- adversarial attempt to find "a way past" H.9's obstruction
# ----------------------------------------------------------------------
def v7_try_to_break_h9():
    print("[V7] Adversarial attempt: can the SAME pole-forcing mechanism be")
    print("     recursively applied to the divisible branch's own residual weight")
    print("     g'(x) := -(2/b)(1-V0(x))  to force X~tilde = 0 too?")
    print("     Mechanism needs g' to have POLES inside some strip S_lambda.")
    print("     g' = -(2/b) + (2/b)V0(x) is manifestly entire in x (V0 is entire,")
    print("     a bounded trig polynomial) -- checked numerically on a large complex box:")
    b, v0, eta, k = 4.0, 1e-2, 0.3, 1.4

    def gprime(z):
        V0 = v0 * (1 + eta * mp.cos(k * z))
        return -(2.0 / b) * (1 - V0)

    max_abs = mp.mpf(0)
    finite_everywhere = True
    for xr in np.linspace(-20, 20, 9):
        for yr in np.linspace(-50, 50, 11):  # far beyond gamma ~ 1.03
            z = mp.mpc(float(xr), float(yr))
            val = gprime(z)
            if not mp.isfinite(val):
                finite_everywhere = False
            max_abs = max(max_abs, abs(val))
    print(f"     sampled |g'(z)| over Re in [-20,20], Im in [-50,50] (far past gamma): "
          f"finite everywhere = {finite_everywhere}, max sampled |g'| = {mp.nstr(max_abs, 6)}")
    print(f"     (finite at every sampled point -- no pole -- though |g'| GROWS like")
    print(f"      e^{{k|Im(z)|}} off the real axis, since cos is entire; on the real line")
    print(f"      itself g' is bounded by (2/b)(1+eta) = {(2.0/b)*(1+eta):.4f}. Growth, not a")
    print(f"      pole: entire functions can be locally unbounded in the complex plane")
    print(f"      while having NO poles at all -- that is exactly the point: g' has no")
    print(f"      pole anywhere in C for Lemma H.4(iii) to force a zero at.)")
    assert finite_everywhere
    print("     CONCLUSION: Lemma H.4(iii)'s pole-forcing step has no pole to consume on")
    print("     the divisible branch's own residual weight -- confirms, via an independent")
    print("     route, that the multiplicative mechanism cannot be iterated to close branch")
    print("     (b). This corroborates H.9's own stated reason (\"the singular structure")
    print("     that powers the mechanism is consumed in one application\") rather than")
    print("     refuting it: no way past this specific obstruction was found.")
    print("     V7: no closure found (as the note itself predicts) -- PASS (obstruction confirmed genuine)\n")


if __name__ == "__main__":
    import time
    t0 = time.time()
    v1()
    v2_v3()
    v3_rate()
    v4_upper_bound()
    v5_mehler()
    v6_witness()
    v7_try_to_break_h9()
    print(f"[done] all independent checks PASSED. total {time.time()-t0:.1f}s")
