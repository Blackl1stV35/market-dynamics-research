# Exact second-moment computations INSIDE the JR2016 limit model (no simulation).
# Limit process (JR2016 Thm 3.1, all alpha in (0,1)):
#   X_t = int_0^t s f^{a,l}(t-s) ds + (mu* lam)^{-1/2} int_0^t F^{a,l}(t-s) dB_{X_s}
# Second moments (exact, via Ito isometry + E[dX_s] = F(s) ds):
#   Var(X_{t+h}-X_t) ~= (Fbar/(mu* lam)) * I(h),
#       I(h) = int_0^inf (F(u+h)-F(u))^2 du + int_0^h F(u)^2 du
#   Cov(dX_t, dX_{t+u}) = gamma(u) dt du,
#       gamma(u) = (Fbar/(mu* lam)) int_0^inf f(v) f(v+u) dv
# Mittag-Leffler density via its exact spectral representation (completely monotone):
#   f^{a,l}(t) = (l sin(pi a)/pi) int_0^inf e^{-rt} r^a / (l^2 + 2 l r^a cos(pi a) + r^{2a}) dr
# (inverse Laplace of l/(l+z^a) along the branch cut; verified: f ~ l t^{a-1}/G(a) at 0,
#  F(inf) = 1).
# Predictions tested: I(h) ~ h^{2a+1} as h->0 (with slowly-decaying O(h^a) corrections),
# RV-proxy variogram m2, apparent chord-Hurst, RV autocorrelation.

import numpy as np
from math import gamma as G, sin, cos, pi


class MLDensity:
    """f^{alpha,lam} and F = int f via the spectral representation.
    Computed once on a dense master log-grid, then interpolated (log-log for f)."""

    def __init__(self, alpha, lam, rmin=1e-9, rmax=1e12, nr=6000,
                 umin=1e-9, umax=2e3, nu=4000):
        self.alpha, self.lam = alpha, lam
        r = np.logspace(np.log10(rmin), np.log10(rmax), nr)
        ra = r ** alpha
        w = (lam * sin(pi * alpha) / pi) * ra / (
            lam ** 2 + 2 * lam * ra * cos(pi * alpha) + ra ** 2)
        self.ug = np.logspace(np.log10(umin), np.log10(umax), nu)
        fg = np.empty(nu)
        Fg = np.empty(nu)
        wr = w / r
        for i0 in range(0, nu, 400):  # chunked broadcasting
            uu = self.ug[i0:i0 + 400]
            E = np.exp(-np.minimum(np.outer(uu, r), 700.0))
            fg[i0:i0 + 400] = np.trapz(w * E, r, axis=1)
            Fg[i0:i0 + 400] = np.trapz(wr * (1.0 - E), r, axis=1)
        self._logu, self._logf, self._Fg = np.log(self.ug), np.log(fg), Fg

    def f(self, t):
        t = np.atleast_1d(np.asarray(t, dtype=float))
        return np.exp(np.interp(np.log(np.maximum(t, 1e-12)), self._logu, self._logf))

    def F(self, t):
        t = np.atleast_1d(np.asarray(t, dtype=float))
        return np.interp(np.log(np.maximum(t, 1e-12)), self._logu, self._Fg)


def variogram_I(ml, hs):
    out = {}
    for h in hs:
        ui = np.logspace(-7, 3, 1200)
        dF = ml.F(ui + h) - ml.F(ui)
        piece1 = np.trapz(dF ** 2, ui)
        uh = np.logspace(-7, np.log10(h), 500) if h > 1e-7 else np.array([h])
        piece2 = np.trapz(ml.F(uh) ** 2, uh)
        out[h] = piece1 + piece2
    return out


def gamma_scalar(ml, x, nv=1200):
    vg = np.logspace(-7, 3, nv)
    return np.trapz(ml.f(vg) * ml.f(vg + x), vg)


def rv_predictions(alpha, lam, mu_star, Fbar, D, quantum,
                   ells=(1, 2, 3, 5, 8, 10, 15, 20, 30, 40, 50, 60)):
    ml = MLDensity(alpha, lam)
    pref = Fbar / (mu_star * lam)
    V = pref * variogram_I(ml, [D])[D]

    def C(l):
        lo, hi = (l - 1) * D, (l + 1) * D
        xs = np.linspace(max(lo, 1e-6), hi, 121)
        gs = np.array([gamma_scalar(ml, x, nv=600) for x in xs]) * pref
        wgt = D - np.abs(xs - l * D)
        return np.trapz(gs * wgt, xs)

    sq = quantum * Fbar * D
    m2 = {l: 2.0 * (V + sq - C(l)) / D ** 2 for l in ells}
    Hchord = 0.5 * np.log(m2[40] / m2[1]) / np.log(40.0)
    corr = {l: C(l) / (V + sq) for l in ells}
    return {"V": V, "sq": sq, "m2": m2, "H_chord_1_40": float(Hchord), "corr": corr}


if __name__ == "__main__":
    for alpha in (0.30, 0.45):
        ml = MLDensity(alpha, 1.0)
        print(f"=== alpha={alpha}: sanity ===")
        t_test = 0.01
        print(f"  f({t_test}) = {ml.f(t_test)[0]:.6f}   "
              f"power approx l t^(a-1)/G(a) = {t_test**(alpha-1)/G(alpha):.6f}")
        print(f"  F(1e3) = {ml.F(1000.0)[0]:.6f} (should be ~1)")
        hs = [10 ** e for e in np.arange(-4, 0.5, 0.5)]
        I = variogram_I(ml, hs)
        hs_s = sorted(I)
        print(f"  h, I(h), local slope (pred -> 2a+1 = {2*alpha+1:.2f} as h->0):")
        for i, h in enumerate(hs_s):
            sl = (np.log(I[hs_s[i]] / I[hs_s[i - 1]]) / np.log(hs_s[i] / hs_s[i - 1])
                  if i else float("nan"))
            print(f"    h={h:9.2e}  I={I[h]:11.4e}  slope={sl:6.3f}")

    print("=== RV-proxy predictions, alpha=0.3 (mu*=3, Fbar=0.905, T=1e5, D=0.02) ===")
    r = rv_predictions(0.30, 1.0, 3.0, 0.905, 0.02, 0.0005616)
    print(f"  V(D) = {r['V']:.4e}  sq = {r['sq']:.3e}")
    print("  m2:", {l: round(v, 4) for l, v in r["m2"].items()})
    print(f"  H_chord(1..40) = {r['H_chord_1_40']:.4f}   (naive alpha-1/2 = -0.2)")
    print("  corr:", {l: round(v, 4) for l, v in r["corr"].items()})

    print("=== RV-proxy predictions, alpha=0.45 (mu*=1, Fbar=0.974, T=3e4, D=0.02) ===")
    r2 = rv_predictions(0.45, 1.0, 1.0, 0.974, 0.02, 0.0002441)
    print(f"  V(D) = {r2['V']:.4e}  sq = {r2['sq']:.3e}")
    print("  m2:", {l: round(v, 4) for l, v in r2["m2"].items()})
    print(f"  H_chord(1..40) = {r2['H_chord_1_40']:.4f}   (naive alpha-1/2 = -0.05)")
    print("  corr:", {l: round(v, 4) for l, v in r2["corr"].items()})
