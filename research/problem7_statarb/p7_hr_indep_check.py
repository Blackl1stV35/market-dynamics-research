"""
Problem 7 / OP1 attempt 2 -- INDEPENDENT re-derivation and spot-check (2026-08-09/10).

Written from scratch during the pick-up session.  It imports NOTHING from the p7_hr_* or
op1_* modules and does not reuse their analytic inputs.  Four things are checked:

  (I1) The five constants g1..g5 by a route that uses NEITHER the analytic Karhunen-Loeve
       eigenvalues lam_k = (k pi)^-2 NOR any Monte Carlo.  The demeaned Brownian motion
       Wt(r) = W(r) - Int_0^1 W is a centred Gaussian process with covariance

           K(r,u) = min(r,u) - r + r^2/2 - u + u^2/2 + 1/3

       (re-derived by hand: Cov(W(r), Int W) = r - r^2/2, Var(Int W) = 1/3).  Discretise
       [0,1] on a grid with quadrature weights w, set M = W^{1/2} K W^{1/2}, eigendecompose
       M = U diag(l) U^T.  Then J = Int Wt^2 ~ sum_j l_j xi_j^2 EXACTLY for the discretised
       functional, and the endpoint values are P = Wt(1) = sum_j p_j xi_j,
       Q = Wt(0) = sum_j q_j xi_j with (p,q) read off the last/first row of
       W^{-1/2} U diag(sqrt l).  Under the exponential tilt e^{-alpha J} the xi_j stay
       independent Gaussian with variances (1+2 alpha l_j)^{-1}, so

           L(alpha)   = prod_j (1 + 2 alpha l_j)^{-1/2}
           A(alpha)   = E_tilt[P^2] = sum_j p_j^2/(1+2 alpha l_j)
           B(alpha)   = E_tilt[Q^2] = sum_j q_j^2/(1+2 alpha l_j)
           C(alpha)   = E_tilt[P Q] = sum_j p_j q_j/(1+2 alpha l_j)

       and every constant is a one-dimensional alpha-integral of an Isserlis polynomial in
       (A,B,C).  The Isserlis reductions are re-derived here for GENERAL (A,B,C) rather than
       assuming A = B (which is the continuum symmetry the preserved work uses), so that
       A = B comes out as a check rather than an input.  Richardson in 1/n handles the
       missing high modes (the discretisation drops modes k > n, whose Laplace-transform
       contribution is O(alpha/n)).

  (I2) Theorem 4  g4/4 + g5 = g2 + g1  symbolically in sympy via the claimed antiderivative
       f(u) = -u^2/4 - 1 + 2 tanh(u/2)/u,  i.e. Psi = (L f)'.

  (I3) The Gamma -> (A, B, C-script) bookkeeping of Theorem 7, including the claim
       Gamma0 + 2 Gamma1 = 2 phi_mu (1-chi^2) + chi^2 (g2 + g1) -- which is NOT what the
       note's section 8 displays.

  (I4) Corollary 8's bracket for B/A and the worked-calibration arithmetic.

Run:  python p7_hr_indep_check.py
"""
import json
import os

import numpy as np
import sympy as sp

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "p7_hr_indep_check_results.json")

CLAIM = {"g1": 10.758257848201532, "g2": 2.0, "g3": 197.12913813296546,
         "g4": 37.535613124804319, "g5": 3.3743545670004526}


# ===========================================================================================
# (I1) the five constants from a discretised covariance -- no KL analytics, no Monte Carlo
# ===========================================================================================

def cov_demeaned_bm(r):
    """K(r,u) for Wt(r) = W(r) - Int_0^1 W, derived by hand in the docstring."""
    R, U = np.meshgrid(r, r, indexing="ij")
    return np.minimum(R, U) - R + R * R / 2 - U + U * U / 2 + 1.0 / 3.0


def spectral_data(n):
    """Trapezoid grid on [0,1] including both endpoints; returns (l, p, q)."""
    r = np.linspace(0.0, 1.0, n)
    h = 1.0 / (n - 1)
    w = np.full(n, h)
    w[0] = w[-1] = h / 2
    K = cov_demeaned_bm(r)
    sw = np.sqrt(w)
    M = (sw[:, None] * K) * sw[None, :]
    M = 0.5 * (M + M.T)
    l, U = np.linalg.eigh(M)
    keep = l > 1e-14
    l, U = l[keep], U[:, keep]
    # Wt = W^{-1/2} U diag(sqrt l) xi
    coef = (U / sw[:, None]) * np.sqrt(l)[None, :]
    return l, coef[-1], coef[0]           # p = row at r=1, q = row at r=0


def isserlis(A, B, C):
    """E_tilt of the three polynomials, for GENERAL (A,B,C) = (Var P, Var Q, Cov).
    Lp := P^2 - Q^2 + 1.
      m2  = E[Lp^2]
      m4  = E[P^2 Lp^2]
      m5  = E[(P-Q) P Lp]
    """
    P4 = 3 * A * A
    P2Q2 = A * B + 2 * C * C
    Q4 = 3 * B * B
    m2 = (P4 - 2 * P2Q2 + Q4) + 1.0 + 2.0 * (A - B)
    P6 = 15 * A ** 3
    P4Q2 = 3 * A * A * B + 12 * A * C * C
    P2Q4 = 3 * A * B * B + 12 * B * C * C
    m4 = (P6 - 2 * P4Q2 + P2Q4) + 2.0 * (P4 - P2Q2) + A
    m5 = P4 - P2Q2 - 3 * A * C + 3 * B * C + A - C
    return m2, m4, m5


def constants_from_spectrum(l, p, q, u_max=260.0, n_u=200_000):
    """g1..g5 as alpha-integrals, alpha = u^2/2, d alpha = u du."""
    u = (np.arange(n_u) + 0.5) * (u_max / n_u)
    du = u_max / n_u
    alpha = 0.5 * u * u
    dalpha = u * du

    g = {k: 0.0 for k in ("g1", "g2", "g3", "g4", "g5")}
    chunk = max(1, int(4_000_000 // max(len(l), 1)))
    for i0 in range(0, n_u, chunk):
        a = alpha[i0:i0 + chunk][:, None]
        den = 1.0 + 2.0 * a * l[None, :]
        logL = -0.5 * np.log(den).sum(axis=1)
        L = np.exp(logL)
        A = (p ** 2)[None, :] / den
        A = A.sum(axis=1)
        B = ((q ** 2)[None, :] / den).sum(axis=1)
        C = ((p * q)[None, :] / den).sum(axis=1)
        m2, m4, m5 = isserlis(A, B, C)
        da = dalpha[i0:i0 + chunk]
        al = alpha[i0:i0 + chunk]
        g["g1"] += float(np.sum(L * da))
        g["g2"] += float(np.sum(L * A * da))
        g["g3"] += float(np.sum(al * L * m2 * da))
        g["g4"] += float(np.sum(al * L * m4 * da))
        g["g5"] += float(np.sum(L * m5 * da))
    return g


def check_I1():
    out = {"grids": {}}
    for n in (1000, 2000, 4000):
        l, p, q = spectral_data(n)
        g = constants_from_spectrum(l, p, q)
        g["sum_l"] = float(l.sum())                 # must be E[J] = 1/6
        g["sum_p2"] = float((p ** 2).sum())         # must be K(1,1) = 1/3
        g["sum_pq"] = float((p * q).sum())          # must be K(1,0) = -1/6
        g["sum_q2"] = float((q ** 2).sum())         # must be K(0,0) = 1/3
        out["grids"][str(n)] = g
    a, b = out["grids"]["2000"], out["grids"]["4000"]
    rich = {k: 2 * b[k] - a[k] for k in ("g1", "g2", "g3", "g4", "g5")}
    out["richardson_1_over_n"] = rich
    out["rel_err_vs_claim"] = {k: (rich[k] - CLAIM[k]) / CLAIM[k] for k in CLAIM}
    out["identity_g4_4_plus_g5_minus_g2_minus_g1"] = (
        rich["g4"] / 4 + rich["g5"] - rich["g2"] - rich["g1"])
    print("=== (I1) g1..g5 from the discretised covariance (no KL analytics, no MC) ===")
    for n in ("1000", "2000", "4000"):
        gg = out["grids"][n]
        print(f"  n={n:>5}: g1={gg['g1']:.6f} g2={gg['g2']:.8f} g3={gg['g3']:.4f} "
              f"g4={gg['g4']:.5f} g5={gg['g5']:.6f}")
        print(f"          sum l={gg['sum_l']:.9f} (1/6={1/6:.9f})  "
              f"sum p^2={gg['sum_p2']:.9f} sum q^2={gg['sum_q2']:.9f} (1/3={1/3:.9f})  "
              f"sum pq={gg['sum_pq']:.9f} (-1/6={-1/6:.9f})")
    print("  Richardson (2/n - 1/n):")
    for k in ("g1", "g2", "g3", "g4", "g5"):
        print(f"     {k} = {rich[k]:.9f}   claim {CLAIM[k]:.9f}   "
              f"rel err {out['rel_err_vs_claim'][k]:+.3e}")
    print(f"  g4/4 + g5 - g2 - g1 = {out['identity_g4_4_plus_g5_minus_g2_minus_g1']:+.3e} "
          f"(Theorem 4: must be 0)\n")
    return out


# ===========================================================================================
# (I2) Theorem 4 symbolically
# ===========================================================================================

def check_I2():
    u = sp.symbols("u", positive=True)
    L = sp.sqrt(u / sp.sinh(u))
    S1 = sp.coth(u) / u - 1 / u ** 2
    S2 = 1 / (u * sp.sinh(u)) - 1 / u ** 2
    d = S1 ** 2 - S2 ** 2
    Psi = L * (u ** 3 / 8 * (12 * S1 * d + 4 * d + S1) + u * (2 * d - S2 - 1))
    f = -u ** 2 / 4 - 1 + 2 * sp.tanh(u / 2) / u
    resid = sp.simplify(sp.together(sp.expand(Psi - sp.diff(L * f, u))))
    zero = sp.simplify(resid) == 0
    # numeric fallback if simplify is not conclusive
    vals = [float(sp.N(resid.subs(u, v), 30)) for v in (sp.Rational(1, 4), sp.Rational(1, 2),
                                                        1, 2, sp.Rational(7, 2), 6, 12)]
    lim0 = float(sp.N(sp.limit(L * f, u, 0, "+"), 20))
    lim_inf = float(sp.N((L * f).subs(u, 400), 30))
    print("=== (I2) Theorem 4: Psi = (L f)' with f = -u^2/4 - 1 + 2 tanh(u/2)/u ===")
    print(f"  sympy simplify(Psi - (L f)') == 0 : {zero}")
    print(f"  numeric residual at 7 points      : max |.| = {max(abs(v) for v in vals):.3e}")
    print(f"  boundary  (L f)(0+) = {lim0:.3e}   (L f)(400) = {lim_inf:.3e}   "
          f"=> Int Psi = 0\n")
    return {"sympy_zero": bool(zero), "max_abs_residual": max(abs(v) for v in vals),
            "Lf_at_0": lim0, "Lf_at_400": lim_inf}


# ===========================================================================================
# (I3) Gamma bookkeeping / the section-8 discrepancy
# ===========================================================================================

def phi_mu(x):
    return 1.0 if x < 1e-9 else (x / 2.0) / np.tanh(x / 2.0)


def phi_s(x):
    return 1.0 if x < 1e-9 else x / np.tanh(x)


def check_I3(g):
    print("=== (I3) Gamma0 + 2 Gamma1: the note's section-8 display vs the derivation ===")
    rows = []
    for chi in (0.0, 0.5, 0.8, 0.95):
        for kD in (0.0, 1.0, 2.0):
            pm = phi_mu(kD)
            Gam0 = (1 - chi ** 2) * pm * g["g2"] + chi ** 2 / 4 * g["g4"]
            Gam1 = chi ** 2 / 2 * g["g5"]
            derived = Gam0 + 2 * Gam1
            thm4 = 2 * pm * (1 - chi ** 2) + chi ** 2 * (g["g2"] + g["g1"])
            note_s8 = 2 * pm * (1 - chi ** 2) + g["g1"] * chi ** 2
            rows.append({"chi": chi, "kappa_Delta": kD, "derived": derived,
                         "thm4_form": thm4, "note_section8_display": note_s8,
                         "note_error_rel": note_s8 / derived - 1})
            print(f"  chi={chi:4} kD={kD:3}: Gamma0+2Gamma1 = {derived:9.5f}   "
                  f"Thm4 form {thm4:9.5f} (diff {derived-thm4:+.2e})   "
                  f"note S8 display {note_s8:9.5f}  -> {note_s8/derived-1:+7.2%} ERROR")
    print()
    return rows


# ===========================================================================================
# (I4) Corollary 8 bracket + calibration arithmetic  (a*, Psi', Q re-derived from scratch)
# ===========================================================================================

def a_star(c):
    """root of c = 2a - 2 D(a), D(a) = sqrt2 * dawson(a/sqrt2)."""
    from scipy.special import dawsn
    from scipy.optimize import brentq
    f = lambda a: 2 * a - 2 * np.sqrt(2) * dawsn(a / np.sqrt(2)) - c
    lo, hi = 1e-9, 1.0
    while f(hi) < 0:
        hi *= 2
    return brentq(f, lo, hi, xtol=1e-15, rtol=1e-15)


def check_I4(g):
    from scipy.optimize import minimize_scalar
    def Psip(c):
        a = a_star(c)
        return a - c / (a * (2 * a - c))
    def Q(c):
        a = a_star(c)
        return 2 * a / (2 * a - c)
    r = minimize_scalar(lambda lc: -Psip(np.exp(lc)), bounds=(-8, 5), method="bounded",
                        options={"xatol": 1e-12})
    c_sup, sup = float(np.exp(r.x)), float(-r.fun)
    ratio_min = 2.0 / (1.0 + sup ** 2 / 4)
    print("=== (I4) Corollary 8 and the calibrations ===")
    print(f"  sup_c Psi'(c) = {sup:.6f} at c = {c_sup:.4f}   (attempt 1: 0.941569 at 3.0385)")
    print(f"  B/A = 2/(1 + Psi'^2/4) in [{ratio_min:.4f}, 2]   (note: [1.6372, 2])")
    cal = []
    for hl, sig_d, c_bp in ((5, 0.01, 5), (5, 0.01, 20), (5, 0.01, 50),
                            (21, 0.01, 20), (1, 0.01, 20)):
        kap = np.log(2) / hl
        s = sig_d / np.sqrt(2 * kap)
        c = (c_bp * 1e-4) / s
        A = Q(c) * (0.25 * Psip(c) ** 2 + 1.0)
        B = Q(c) * (g["g2"] + 0.0)               # chi = 0, continuous record => 2 Q
        Cd = Q(c) * g["g1"] / 2.0
        d = 0.10
        T1 = A / d / kap
        T2 = (A + B) / d / kap
        T3 = (A + B + Cd) / d / kap              # fixed point with kappa tau = Theta
        cal.append({"half_life_d": hl, "c_bp": c_bp, "c": c, "A": A, "B": B, "C": Cd,
                    "T_attempt1": T1, "T_static": T2, "T_full": T3})
        print(f"  hl={hl:>2}d c={c_bp:>2}bp -> c={c:.4f}  A={A:.4f} B={B:.4f} C={Cd:.3f}  "
              f"T*={T1:6.1f} / {T2:6.1f} / {T3:7.1f} days")
    print()
    return {"sup_Psip": sup, "c_at_sup": c_sup, "B_over_A_min": ratio_min, "calibrations": cal}


def main():
    res = {}
    i1 = check_I1()
    res["I1_constants"] = i1
    g = i1["richardson_1_over_n"]
    res["I2_theorem4"] = check_I2()
    res["I3_gamma_bookkeeping"] = check_I3(CLAIM)
    res["I4_corollaries"] = check_I4(CLAIM)
    with open(OUT, "w") as f:
        json.dump(res, f, indent=1, default=float)
    print(f"written: {OUT}")


if __name__ == "__main__":
    main()
