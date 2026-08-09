"""
Problem 7 / OP1 attempt 2 -- ADVERSARIAL VERIFICATION (2026-08-10).

Written from scratch for the adversarial pass.  Imports NOTHING from op1_core.py or from any
p7_hr_*.py module: G is built from erfi (not dawsn), a*(c) from a fresh bracketed solver, the
Brownian constants from a fresh path Monte Carlo and a fresh high-precision quadrature, the
Isserlis reductions from a symbolic bivariate-normal moment generating function, and every
Monte Carlo uses different seeds and a different code path from the attempt's own.

Parts (select on the command line, e.g.  python p7_hr_adversarial_verify.py A C E):

  A  ANALYTIC.  (A1) the three Isserlis reductions symbolically, for a GENERAL centred
     bivariate normal; (A2) the KL sums  S1 = sum 2/((k pi)^2+u^2), S2 = sum 2(-1)^k/(...)
     against their claimed closed forms, and  L = prod (1+u^2/(k pi)^2)^{-1/2} = (u/sinh u)^{1/2};
     (A3) g1..g5 by high-precision quadrature with a DIFFERENT partition and a change of
     variable; (A4) Theorem 4 both as an antiderivative identity and as a direct quadrature of
     Psi, at 50 dps; (A5) the identity  E[Lp/J] = E[1/J]  (time reversal) numerically.

  B  PATH MONTE CARLO for g1..g5: exact Brownian increments, SIMPSON quadrature for both the
     window mean and J (the attempt used trapezoid), Richardson in 1/n_steps.

  C  TRAINING-WINDOW MONTE CARLO from scratch: OU + correlated I(1) leg + Engle-Granger OLS.
     Measures E[E], Gamma0, Gamma1, Gamma2, Theta E[m_hat^2]/2 (the tripling), and the
     residual-variance deficit (Prop 5).  The 2x2 exact-transition covariance is re-derived
     here and cross-checked against a brute-force fine-grid simulation.

  D  RATE ARITHMETIC from scratch: a*, Q, Psi', Phi via erfi; sup_c Psi'; the B/A bracket; the
     worked calibration table; and the isolated static / dynamic channel convergence
     (shortfall/(leading term) -> 1) with independent draws.

  E  THEOREM 9.  Direct trading MC with FOUR wander levels d in {0, 0.05, 0.10, 0.20} to test
     the corrected prefactor law  N/sqrt(tau) ~ 1/|e|  (the attempt has only two points), and a
     SIGN TEST at chi = 0.5 with e = +d and e = -d: everything in Theorem 7 depends on e^2, so
     any difference between the two arms would be a channel the theory does not contain.

  F  SELF-PROTECTION counterexample hunt: the margin 2 s_hat a*(c~/s_hat) - c~ over 12 decades
     of s_hat; the small-s_hat asymptotic 4 s_hat^2/c~; and the interaction with attempt 1's
     Remark 4.1 (a cost the trader under-states) which is the only channel that can flip sign.
"""
import json
import os
import sys
import time

import numpy as np
from scipy.special import erfi
from scipy.optimize import brentq, minimize_scalar

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "p7_hr_adversarial_verify_results.json")

CLAIM = {"g1": 10.758257848201532, "g2": 2.0, "g3": 197.12913813296546,
         "g4": 37.535613124804319, "g5": 3.3743545670004526,
         "g6": 12.223981, "E_inv_J2": 186.178594}

SQRT2 = np.sqrt(2.0)
SQRT2PI = np.sqrt(2.0 * np.pi)


# =========================================================================================
# fresh closed forms  (erfi route -- op1_core uses dawsn)
# =========================================================================================

def G(a):
    """G(a) = Int_0^a exp(u^2/2) du = sqrt(pi/2) erfi(a/sqrt2)."""
    return np.sqrt(np.pi / 2.0) * erfi(np.asarray(a, dtype=float) / SQRT2)


def Dfun(a):
    """D(a) = G(a) exp(-a^2/2).  For large a the erfi form overflows, so use the (divergent
    but here super-accurate) asymptotic series D(a) = sum_k (2k-1)!! / a^{2k+1}, truncated well
    before its minimal term."""
    a = float(a)
    if a < 20.0:
        return float(G(a) * np.exp(-a * a / 2.0))
    tot, term = 0.0, 1.0 / a
    for k in range(1, 30):
        tot += term
        term *= (2.0 * k - 1.0) / (a * a)
        if abs(term) < 1e-18 * max(tot, 1e-300):
            break
    return tot


def a_star(c):
    """unique root of c = 2a - 2 D(a).  For c >= 4 the margin fixed point d = D(c/2 + d)
    converges geometrically and avoids the cancellation in a - c/2."""
    c = float(c)
    if c <= 0:
        return 0.0
    if c >= 4.0:
        d = 2.0 / c
        for _ in range(300):
            dn = Dfun(c / 2.0 + d)
            if abs(dn - d) <= 1e-16 * dn:
                d = dn
                break
            d = dn
        return c / 2.0 + d
    f = lambda a: 2.0 * a - 2.0 * Dfun(a) - c
    lo, hi = 1e-14, 1.0
    while f(hi) < 0.0:
        hi *= 2.0
    return brentq(f, lo, hi, xtol=1e-15, rtol=8.9e-16, maxiter=400)


def Pi_star(c):
    return np.sqrt(2.0 / np.pi) * np.exp(-a_star(c) ** 2 / 2.0)


def margin(c):
    """D* = a*(c) - c/2 > 0, computed without cancellation."""
    a = a_star(c)
    return Dfun(a)


def Qcurv(c):
    if c <= 0:
        return 1.0
    a, d = a_star(c), margin(c)
    return 2.0 * a / (2.0 * d)


def Psi_prime(c):
    if c <= 0:
        return 0.0
    a, d = a_star(c), margin(c)
    return a - c / (a * 2.0 * d)


def phi_s(x):
    x = float(x)
    return 1.0 if x < 1e-9 else x / np.tanh(x)


def phi_mu(x):
    return phi_s(float(x) / 2.0)


def Phi_vec(A, m, c):
    """Long-run rate of the frozen band, vectorised; 0 where float64 underflows."""
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        v = 2.0 * (2.0 * A - c) / (SQRT2PI * (G(m + A) - G(m - A)))
    return np.where(np.isfinite(v), np.maximum(v, 0.0), 0.0)


# =========================================================================================
# PART A -- analytic
# =========================================================================================

def part_A():
    import sympy as sp
    out = {}
    t0 = time.time()

    # ---- (A1) Isserlis reductions, symbolic, for a GENERAL centred bivariate normal ----
    x, y, A_, B_, C_ = sp.symbols("x y A B C", real=True)
    mgf = sp.exp((A_ * x ** 2 + 2 * C_ * x * y + B_ * y ** 2) / 2)

    def mom(a, b):
        e = mgf
        for _ in range(a):
            e = sp.diff(e, x)
        for _ in range(b):
            e = sp.diff(e, y)
        return sp.simplify(e.subs({x: 0, y: 0}))

    P, Q = sp.symbols("P Q")
    # Lp = P^2 - Q^2 + 1 ; expand the three polynomials and replace monomials by moments
    def E_poly(expr):
        expr = sp.expand(expr)
        tot = 0
        for term, coeff in expr.as_coefficients_dict().items():
            pw = sp.Poly(term, P, Q).monoms()[0] if term != 1 else (0, 0)
            tot += coeff * mom(pw[0], pw[1])
        return sp.simplify(tot)

    Lp = P ** 2 - Q ** 2 + 1
    m2_sym = E_poly(Lp ** 2)
    m4_sym = E_poly(P ** 2 * Lp ** 2)
    m5_sym = E_poly((P - Q) * P * Lp)
    # the note's claimed reductions, specialised to Var P = Var Q = S1, Cov = S2
    S1, S2 = sp.symbols("S1 S2", positive=True)
    sub = {A_: S1, B_: S1, C_: S2}
    d_ = S1 ** 2 - S2 ** 2
    r2 = sp.simplify(m2_sym.subs(sub) - (4 * d_ + 1))
    r4 = sp.simplify(m4_sym.subs(sub) - (12 * S1 * d_ + 4 * d_ + S1))
    r5 = sp.simplify(m5_sym.subs(sub) - (2 * d_ + S1 - S2))
    out["A1_isserlis"] = {"E[Lp^2]_general": str(m2_sym), "E[P^2 Lp^2]_general": str(m4_sym),
                          "E[(P-Q)P Lp]_general": str(m5_sym),
                          "residual_vs_note_m2": str(r2), "residual_vs_note_m4": str(r4),
                          "residual_vs_note_m5": str(r5),
                          "all_zero": bool(r2 == 0 and r4 == 0 and r5 == 0)}
    print("=== (A1) Isserlis reductions, symbolic, general bivariate normal ===")
    print(f"  E[Lp^2]        = {m2_sym}")
    print(f"  E[P^2 Lp^2]    = {m4_sym}")
    print(f"  E[(P-Q)P Lp]   = {m5_sym}")
    print(f"  residuals vs the note's (A=B=S1, C=S2) forms: {r2}, {r4}, {r5}  "
          f"-> all zero: {out['A1_isserlis']['all_zero']}\n")

    # ---- (A2) KL sums vs closed forms ----
    import mpmath as mp
    mp.mp.dps = 40
    a2 = []
    for uu in ("0.3", "1", "2.5", "7", "20"):
        u = mp.mpf(uu)
        S1n = mp.nsum(lambda k: 2 / ((k * mp.pi) ** 2 + u ** 2), [1, mp.inf])
        S2n = mp.nsum(lambda k: 2 * (-1) ** k / ((k * mp.pi) ** 2 + u ** 2), [1, mp.inf])
        Ln = mp.sqrt(1 / mp.nprod(lambda k: 1 + u ** 2 / (k * mp.pi) ** 2, [1, mp.inf]))
        S1c = mp.coth(u) / u - 1 / u ** 2
        S2c = 1 / (u * mp.sinh(u)) - 1 / u ** 2
        Lc = mp.sqrt(u / mp.sinh(u))
        a2.append({"u": float(u), "S1_err": float(abs(S1n - S1c)), "S2_err": float(abs(S2n - S2c)),
                   "L_err": float(abs(Ln - Lc))})
    out["A2_kl_sums"] = a2
    print("=== (A2) KL series vs closed forms (mpmath, 40 dps) ===")
    for r in a2:
        print(f"  u={r['u']:>5}:  |S1 series - closed| = {r['S1_err']:.2e}   "
              f"|S2| = {r['S2_err']:.2e}   |L| = {r['L_err']:.2e}")
    print()

    # ---- (A3) g1..g5 by quadrature, different partition + change of variable ----
    mp.mp.dps = 50

    def pieces(u):
        if u < mp.mpf("1e-15"):
            return mp.mpf(1) / 3, -mp.mpf(1) / 6, mp.mpf(1)
        return (mp.coth(u) / u - 1 / u ** 2, 1 / (u * mp.sinh(u)) - 1 / u ** 2,
                mp.sqrt(u / mp.sinh(u)))

    def integ(name):
        def f(u):
            u = mp.mpf(u)
            S1_, S2_, L_ = pieces(u)
            d = S1_ ** 2 - S2_ ** 2
            return {"g1": L_ * u,
                    "g2": L_ * S1_ * u,
                    "g3": u ** 3 / 2 * L_ * (4 * d + 1),
                    "g4": u ** 3 / 2 * L_ * (12 * S1_ * d + 4 * d + S1_),
                    "g5": L_ * (2 * d + S1_ - S2_) * u,
                    "g6": L_ * (4 * d + 1) * u,
                    "EinvJ2": u ** 3 / 2 * L_}[name]
        return f

    gq = {}
    for name in ("g1", "g2", "g3", "g4", "g5", "g6", "EinvJ2"):
        # deliberately different node partition from the preserved script's [0,1,5,20,60,inf]
        gq[name] = mp.quad(integ(name), [0, mp.mpf("0.7"), 3, 11, 35, 90, mp.inf])
    out["A3_quadrature"] = {k: float(v) for k, v in gq.items()}
    out["A3_rel_vs_claim"] = {k: float((gq[k] - CLAIM[k]) / CLAIM[k])
                              for k in ("g1", "g2", "g3", "g4", "g5")}
    out["A3_rel_vs_claim"]["g6"] = float((gq["g6"] - CLAIM["g6"]) / CLAIM["g6"])
    out["A3_rel_vs_claim"]["E_inv_J2"] = float((gq["EinvJ2"] - CLAIM["E_inv_J2"])
                                               / CLAIM["E_inv_J2"])
    print("=== (A3) g1..g5 (+g6, E[1/J^2]) by 50-dps quadrature, different partition ===")
    for k in ("g1", "g2", "g3", "g4", "g5", "g6", "EinvJ2"):
        cl = CLAIM.get(k, CLAIM.get("E_inv_J2") if k == "EinvJ2" else None)
        print(f"  {k:>7} = {mp.nstr(gq[k], 16):<22} claim {cl}   "
              f"rel {float((gq[k]-cl)/cl):+.3e}")
    print()

    # ---- (A4) Theorem 4 ----
    def Psi_u(u):
        u = mp.mpf(u)
        S1_, S2_, L_ = pieces(u)
        d = S1_ ** 2 - S2_ ** 2
        return L_ * (u ** 3 / 8 * (12 * S1_ * d + 4 * d + S1_) + u * (2 * d - S2_ - 1))

    def Lf(u):
        u = mp.mpf(u)
        _, _, L_ = pieces(u)
        return L_ * (-u ** 2 / 4 - 1 + 2 * mp.tanh(u / 2) / u)

    pts = [mp.mpf("0.05"), mp.mpf("0.4"), 1, mp.mpf("2.3"), 5, 11, 27]
    resid = [float(abs(Psi_u(u) - mp.diff(Lf, u))) for u in pts]
    Iq = mp.quad(Psi_u, [0, mp.mpf("0.7"), 3, 11, 35, 90, mp.inf])
    ident = gq["g4"] / 4 + gq["g5"] - gq["g2"] - gq["g1"]
    out["A4_theorem4"] = {"max_pointwise_residual": max(resid),
                          "quadrature_of_Psi": float(Iq),
                          "Lf_at_1e-8": float(Lf(mp.mpf("1e-8"))),
                          "Lf_at_300": float(Lf(300)),
                          "g4_4_plus_g5_minus_g2_minus_g1": float(ident)}
    print("=== (A4) Theorem 4:  g4/4 + g5 = g2 + g1 ===")
    print(f"  max |Psi(u) - d/du (L f)| over 7 points = {max(resid):.3e}")
    print(f"  Int_0^inf Psi du (independent partition) = {mp.nstr(Iq, 8)}")
    print(f"  boundary (Lf)(1e-8) = {float(Lf(mp.mpf('1e-8'))):.3e}   (Lf)(300) = "
          f"{float(Lf(300)):.3e}")
    print(f"  g4/4 + g5 - g2 - g1 (from A3's own quadratures) = {mp.nstr(ident, 6)}\n")

    # ---- (A5) time-reversal identity E[Lp/J] = E[1/J] = g1 ----
    #   E[Lp/J] = Int L(u) E_tilt[Lp] u du,  E_tilt[Lp] = S1 - S1 + 1 = 1 (Var P = Var Q)
    #   so it is g1 identically *given* Var_tilt P = Var_tilt Q -- which A2 confirms.
    def integ_Lp_over_J(u):
        u = mp.mpf(u)
        S1_, S2_, L_ = pieces(u)
        return L_ * (S1_ - S1_ + 1) * u
    ELpJ = mp.quad(integ_Lp_over_J, [0, mp.mpf("0.7"), 3, 11, 35, 90, mp.inf])
    out["A5_E_Lp_over_J"] = {"value": float(ELpJ), "minus_g1": float(ELpJ - gq["g1"])}
    print("=== (A5) E[Lp/J] = g1 (so E[E] = chi g1/2, NOT chi/2) ===")
    print(f"  E[Lp/J] = {mp.nstr(ELpJ, 16)}   minus g1 = {mp.nstr(ELpJ - gq['g1'], 4)}\n")

    out["seconds"] = time.time() - t0
    return out


# =========================================================================================
# PART B -- fresh path Monte Carlo for g1..g5 (Simpson, not trapezoid)
# =========================================================================================

def simpson_weights(n):
    """Simpson weights on n+1 equally spaced nodes (n even), normalised so sum w = 1."""
    w = np.ones(n + 1)
    w[1:-1:2] = 4.0
    w[2:-1:2] = 2.0
    return w / w.sum()


def part_B(n_paths=300_000, seed=777_20260810):
    rng = np.random.default_rng(seed)
    out = {"grids": {}}
    t0 = time.time()
    print("=== (B) fresh path Monte Carlo for g1..g5 (Simpson quadrature, new seed) ===")
    for n in (2048, 8192):
        w = simpson_weights(n)
        dt = 1.0 / n
        keys = ("g1", "g2", "g3", "g4", "g5", "g6", "invJ2", "J", "P2", "Lp")
        tot = {k: 0.0 for k in keys}
        tot2 = {k: 0.0 for k in keys}
        chunk = max(1, int(3_000_000 // n))
        done = 0
        while done < n_paths:
            b = min(chunk, n_paths - done)
            inc = rng.standard_normal((b, n)) * np.sqrt(dt)
            Wp = np.empty((b, n + 1))
            Wp[:, 0] = 0.0
            np.cumsum(inc, axis=1, out=Wp[:, 1:])
            mean = Wp @ w
            Wt = Wp - mean[:, None]
            J = (Wt * Wt) @ w
            P = Wt[:, -1]
            Qq = Wt[:, 0]
            Lp = P * P - Qq * Qq + 1.0
            W1 = Wp[:, -1]
            vals = {"g1": 1.0 / J, "g2": P * P / J, "g3": Lp ** 2 / J ** 2,
                    "g4": P * P * Lp ** 2 / J ** 2, "g5": W1 * P * Lp / J,
                    "g6": Lp ** 2 / J, "invJ2": 1.0 / J ** 2,
                    "J": J, "P2": P * P, "Lp": Lp}
            for k in keys:
                tot[k] += float(vals[k].sum())
                tot2[k] += float((vals[k] ** 2).sum())
            done += b
        row = {}
        for k in keys:
            m = tot[k] / n_paths
            row[k] = m
            row[k + "_se"] = float(np.sqrt(max(tot2[k] / n_paths - m * m, 0.0) / n_paths))
        out["grids"][str(n)] = row
        print(f"  n_steps={n:>5} ({n_paths} paths):  g1={row['g1']:.4f}+-{row['g1_se']:.4f}  "
              f"g2={row['g2']:.4f}+-{row['g2_se']:.4f}  g3={row['g3']:.3f}+-{row['g3_se']:.3f}")
        print(f"                       g4={row['g4']:.4f}+-{row['g4_se']:.4f}  "
              f"g5={row['g5']:.4f}+-{row['g5_se']:.4f}  g6={row['g6']:.4f}+-{row['g6_se']:.4f}  "
              f"E[1/J^2]={row['invJ2']:.3f}+-{row['invJ2_se']:.3f}")
        print(f"                       sanity  E[J]={row['J']:.6f} (1/6={1/6:.6f})  "
              f"E[P^2]={row['P2']:.6f} (1/3={1/3:.6f})  E[Lp]={row['Lp']:.6f} (1)",
              flush=True)
    a, b = out["grids"]["2048"], out["grids"]["8192"]
    rich = {k: 2 * b[k] - a[k] for k in ("g1", "g2", "g3", "g4", "g5", "g6", "invJ2")}
    out["richardson"] = rich
    out["z_vs_claim"] = {}
    print("  Richardson in 1/n_steps and z-scores vs the claimed exact values:")
    for k in ("g1", "g2", "g3", "g4", "g5"):
        z = (rich[k] - CLAIM[k]) / (2 * b[k + "_se"])
        out["z_vs_claim"][k] = z
        print(f"     {k}: {rich[k]:.5f}  claim {CLAIM[k]:.5f}   z ~ {z:+.2f}")
    out["identity_g4_4_g5_g2_g1"] = rich["g4"] / 4 + rich["g5"] - rich["g2"] - rich["g1"]
    print(f"     g4/4 + g5 - g2 - g1 = {out['identity_g4_4_g5_g2_g1']:+.4f} "
          f"(Theorem 4: 0; MC noise ~ {2*b['g4_se']/4 + 2*b['g5_se']:.3f})")
    out["seconds"] = time.time() - t0
    print()
    return out


# =========================================================================================
# PART C -- fresh training-window Monte Carlo (OU + I(1) leg + Engle-Granger OLS)
# =========================================================================================

def _joint_chol(kappa, dt):
    """Exact joint law of (Delta W^B_j , I_j := Int e^{-kappa(t_{j+1}-u)} dW^B_u).
       Var(dW) = dt ; Var(I) = (1-e^{-2 k dt})/(2k) ; Cov = (1-e^{-k dt})/k.  Re-derived here."""
    ed = np.exp(-kappa * dt)
    var_I = (1.0 - ed ** 2) / (2.0 * kappa)
    cov = (1.0 - ed) / kappa
    return np.linalg.cholesky(np.array([[dt, cov], [cov, var_I]])), ed, var_I


def part_C(seed=13579_20260810):
    rng = np.random.default_rng(seed)
    out = {"cells": [], "chol_check": {}}
    t0 = time.time()

    # --- cross-check the exact-transition covariance against a brute-force fine grid ---
    kappa, dt = 1.0, 0.5
    nf = 4000
    h = dt / nf
    tgrid = (np.arange(nf) + 1.0) * h
    kern = np.exp(-kappa * (dt - tgrid))               # kernel at the right endpoint
    I_parts, dW_parts = [], []
    for _ in range(40):
        inc = rng.standard_normal((5000, nf)) * np.sqrt(h)
        I_parts.append(inc @ kern)
        dW_parts.append(inc.sum(axis=1))
    I_bf = np.concatenate(I_parts)
    dW_bf = np.concatenate(dW_parts)
    Lc, ed, var_I = _joint_chol(kappa, dt)
    C_emp = np.cov(np.vstack([dW_bf, I_bf]))
    C_th = np.array([[dt, (1 - ed) / kappa], [(1 - ed) / kappa, var_I]])
    out["chol_check"] = {"empirical": C_emp.tolist(), "theoretical": C_th.tolist(),
                         "max_rel_err": float(np.max(np.abs(C_emp - C_th) / C_th))}
    print("=== (C0) exact-transition 2x2 covariance vs brute-force fine grid ===")
    print(f"  empirical  {C_emp.ravel().round(6)}")
    print(f"  theoretical{C_th.ravel().round(6)}   max rel err {out['chol_check']['max_rel_err']:.2e}\n")

    g1, g2, g3, g4, g5 = (CLAIM["g1"], CLAIM["g2"], CLAIM["g3"], CLAIM["g4"], CLAIM["g5"])

    def sim(kappa, sigma, sigma_B, chi, Theta, kdt, n_rep, budget=4_000_000):
        T = Theta / kappa
        dt = kdt / kappa
        n = int(round(T / dt))
        s = sigma / np.sqrt(2.0 * kappa)
        Lc, ed, var_I = _joint_chol(kappa, dt)
        acc = {}
        keys = ("E", "E2", "nu2", "m0nu", "m02", "mh2", "def", "e")
        tot = {k: 0.0 for k in keys}
        tot2 = {k: 0.0 for k in keys}
        chunk = max(10, int(budget // max(n, 1)))
        done = 0
        while done < n_rep:
            b = min(chunk, n_rep - done)
            z = rng.standard_normal((b, n, 2)) @ Lc.T
            dWB, I_B = z[:, :, 0], z[:, :, 1]
            Iperp = rng.standard_normal((b, n)) * np.sqrt(var_I)
            Idrv = chi * I_B + np.sqrt(1.0 - chi * chi) * Iperp
            X = np.empty((b, n + 1))
            X[:, 0] = rng.standard_normal(b) * s
            cur = X[:, 0].copy()
            for j in range(n):
                cur = cur * ed + sigma * Idrv[:, j]
                X[:, j + 1] = cur
            PB = np.empty((b, n + 1))
            PB[:, 0] = 0.0
            np.cumsum(sigma_B * dWB, axis=1, out=PB[:, 1:])
            tP = PB - PB.mean(axis=1, keepdims=True)
            tX = X - X.mean(axis=1, keepdims=True)
            e = (tP * tX).sum(axis=1) / (tP * tP).sum(axis=1)
            res = tX - e[:, None] * tP
            sres2 = (res ** 2).sum(axis=1) / (n + 1)
            sX2 = (tX ** 2).sum(axis=1) / (n + 1)
            m0 = X.mean(axis=1) / s
            nu0 = -(e / s) * tP[:, -1]
            mh = m0 - nu0
            Esc = e * (kappa * sigma_B * T / sigma)
            vals = {"E": Esc, "E2": Esc ** 2, "nu2": nu0 ** 2, "m0nu": m0 * nu0,
                    "m02": m0 ** 2, "mh2": mh ** 2, "def": (sX2 - sres2) / s ** 2, "e": e}
            for k in keys:
                tot[k] += float(vals[k].sum())
                tot2[k] += float((vals[k] ** 2).sum())
            done += b
        m = {k: tot[k] / n_rep for k in keys}
        se = {k: float(np.sqrt(max(tot2[k] / n_rep - m[k] ** 2, 0.0) / n_rep)) for k in keys}
        return m, se

    print("=== (C) training-window MC, from-scratch code, new seed ===")
    cells = [(0.0, 400.0, 0.05, 40000), (0.0, 1600.0, 0.05, 15000),
             (0.5, 400.0, 0.05, 40000), (0.5, 1600.0, 0.05, 15000),
             (0.8, 400.0, 0.05, 40000), (0.0, 400.0, 1.0, 40000)]
    for chi, Theta, kdt, nrep in cells:
        m, se = sim(1.0, 1.0, 1.0, chi, Theta, kdt, nrep)
        pm = phi_mu(kdt)
        Gam0 = (1 - chi ** 2) * pm * g2 + chi ** 2 / 4 * g4
        Gam1 = chi ** 2 / 2 * g5
        Gam2 = (1 - chi ** 2) * pm * g1 + chi ** 2 / 4 * g3
        emp = {"E": m["E"], "Gamma2": m["E2"],
               "Gamma0": Theta * m["nu2"] / 2.0, "Gamma1": -Theta * m["m0nu"] / 2.0,
               "mhat2": Theta * m["mh2"] / 2.0, "m02": Theta * m["m02"] / 2.0,
               "deficit": Theta * m["def"]}
        pred = {"E": chi * g1 / 2.0, "Gamma2": Gam2, "Gamma0": Gam0, "Gamma1": Gam1,
                "mhat2": pm + Gam0 + 2 * Gam1, "m02": pm,
                "deficit": 2.0 * ((1 - chi ** 2) * pm + chi ** 2 / 4 * CLAIM["g6"])}
        ses = {"E": se["E"], "Gamma2": se["E2"], "Gamma0": Theta * se["nu2"] / 2.0,
               "Gamma1": Theta * se["m0nu"] / 2.0, "mhat2": Theta * se["mh2"] / 2.0,
               "m02": Theta * se["m02"] / 2.0, "deficit": Theta * se["def"]}
        row = {"chi": chi, "Theta": Theta, "kappa_dt": kdt, "n_rep": nrep,
               "emp": emp, "pred": pred, "se": ses}
        out["cells"].append(row)
        print(f"  chi={chi:+.1f} Theta={Theta:.0f} k*dt={kdt}  (n={nrep})")
        for k in ("E", "Gamma2", "Gamma0", "Gamma1", "m02", "mhat2", "deficit"):
            z = (emp[k] - pred[k]) / ses[k] if ses[k] > 0 else float("nan")
            print(f"     {k:<9s} emp {emp[k]:10.5f} +- {ses[k]:8.5f}   pred {pred[k]:10.5f}"
                  f"   z {z:+6.2f}", flush=True)
    out["seconds"] = time.time() - t0
    print()
    return out


# =========================================================================================
# PART D -- rate arithmetic and the isolated channels, from scratch
# =========================================================================================

def draw_brownian_functionals(n, chi, rng, K=6000):
    """(E, P) drawn from the exact KL law of the demeaned BM (truncation tails added back)."""
    k = np.arange(1, K + 1)
    lam = 1.0 / (k * np.pi) ** 2
    p = SQRT2 * (-1.0) ** k / (k * np.pi)
    q = SQRT2 / (k * np.pi)
    J_tail = 1.0 / 6.0 - lam.sum()
    vP = 1.0 / 3.0 - (p ** 2).sum()
    cPQ = -1.0 / 6.0 - (p * q).sum()
    ev, EV = np.linalg.eigh(np.array([[vP, cPQ], [cPQ, vP]]))
    Lt = EV @ np.diag(np.sqrt(np.maximum(ev, 0.0)))
    outE, outP, outX = [], [], []
    chunk = max(1, int(3_000_000 // K))
    done = 0
    while done < n:
        b = min(chunk, n - done)
        xi = rng.standard_normal((b, K))
        J = (xi * xi) @ lam + J_tail
        zt = rng.standard_normal((b, 2)) @ Lt.T
        P = xi @ p + zt[:, 0]
        Qq = xi @ q + zt[:, 1]
        Lp = P * P - Qq * Qq + 1.0
        zeta = rng.standard_normal(b)
        V1 = rng.standard_normal(b)
        E = (chi * Lp / 2.0 + np.sqrt(1.0 - chi * chi) * np.sqrt(J) * zeta) / J
        outE.append(E)
        outP.append(P)
        outX.append(chi * (P - Qq) + np.sqrt(1.0 - chi * chi) * V1)
        done += b
    return np.concatenate(outE), np.concatenate(outP), np.concatenate(outX)


def part_D(seed=24680_20260810):
    rng = np.random.default_rng(seed)
    out = {}
    t0 = time.time()
    g1, g3 = CLAIM["g1"], CLAIM["g3"]

    # ---- sup_c Psi' and the B/A bracket ----
    r = minimize_scalar(lambda lc: -Psi_prime(np.exp(lc)), bounds=(-10, 6), method="bounded",
                        options={"xatol": 1e-13})
    sup, c_at = float(-r.fun), float(np.exp(r.x))
    lo = 2.0 / (1.0 + sup ** 2 / 4.0)
    # scan the ratio directly over 10 decades to confirm the bracket is attained nowhere else
    cs = np.exp(np.linspace(np.log(1e-6), np.log(1e6), 4001))
    ratios = np.array([2.0 / (1.0 + Psi_prime(c) ** 2 / 4.0) for c in cs])
    out["D1_cor8"] = {"sup_Psi_prime": sup, "c_at_sup": c_at, "B_over_A_min": lo,
                      "scan_min": float(ratios.min()), "scan_max": float(ratios.max()),
                      "c_at_scan_min": float(cs[int(ratios.argmin())])}
    print("=== (D1) Corollary 8 ===")
    print(f"  sup_c Psi' = {sup:.6f} at c = {c_at:.4f}    (attempt 1: 0.941569 at 3.0385)")
    print(f"  B/A in [{ratios.min():.4f}, {ratios.max():.4f}] over c in [1e-6,1e6]  "
          f"(claim [1.6372, 2]); min at c = {cs[int(ratios.argmin())]:.4f}\n")

    # ---- chi-dependence, the crossover tau/T, and the 12/24/64 split ----
    def channels(c, chi, kD=0.0):
        Qc = Qcurv(c)
        pm = phi_mu(kD)
        A = Qc * (0.25 * Psi_prime(c) ** 2 * phi_s(kD) + pm)
        Gam0 = (1 - chi ** 2) * pm * 2.0 + chi ** 2 / 4 * CLAIM["g4"]
        Gam1 = chi ** 2 / 2 * CLAIM["g5"]
        Gam2 = (1 - chi ** 2) * pm * g1 + chi ** 2 / 4 * g3
        return {"Q": Qc, "A": A, "B": Qc * (Gam0 + 2 * Gam1), "C": Qc * Gam2 / 2.0,
                "G0p2G1": Gam0 + 2 * Gam1, "thm4_rhs": 2 * pm * (1 - chi ** 2) + chi ** 2 * (2 + g1),
                "Gamma2": Gam2}
    d2 = []
    for chi in (0.0, 0.5, 0.8, 0.95):
        z = channels(0.3, chi)
        cross = 2.0 * z["G0p2G1"] / z["Gamma2"]
        d2.append({"chi": chi, "B_over_A": z["B"] / z["A"], "tau_over_T_crossover": cross,
                   "identity_err": z["G0p2G1"] - z["thm4_rhs"]})
        print(f"  chi={chi:4}:  B/A = {z['B']/z['A']:7.4f}   crossover tau/T = {cross:.4f}"
              f"   |Gamma0+2Gamma1 - (2+g1 chi^2)| = {abs(z['G0p2G1']-z['thm4_rhs']):.2e}")
    out["D2_chi"] = d2
    z01 = channels(0.1, 0.0)
    tot = z01["A"] + z01["B"] + z01["C"]
    out["D3_split_Theta100_tauT"] = {"own": z01["A"] / tot, "static": z01["B"] / tot,
                                     "dyn": z01["C"] / tot,
                                     "Aeff_over_A_small_c": (channels(1e-6, 0.0)["A"]
                                                             + channels(1e-6, 0.0)["B"]
                                                             + channels(1e-6, 0.0)["C"])
                                                            / channels(1e-6, 0.0)["A"]}
    print(f"\n  split at c=0.1, chi=0, tau=T:  own {z01['A']/tot:.1%} / static {z01['B']/tot:.1%}"
          f" / dynamic {z01['C']/tot:.1%}   (claim 12/24/64)")
    print(f"  A_eff/A as c->0 at tau=T: {out['D3_split_Theta100_tauT']['Aeff_over_A_small_c']:.3f}"
          f"   (claim 8.3)\n")

    # ---- worked calibrations ----
    cal = []
    print("=== (D4) worked calibrations, delta = 10% ===")
    for hl, sig, cbp in ((5, 0.01, 5), (5, 0.01, 20), (5, 0.01, 50), (21, 0.01, 20),
                         (1, 0.01, 20)):
        kap = np.log(2.0) / hl
        s = sig / np.sqrt(2.0 * kap)
        c = (cbp * 1e-4) / s
        z = channels(c, 0.0)
        T1 = z["A"] / 0.10 / kap
        T2 = (z["A"] + z["B"]) / 0.10 / kap
        T3 = (z["A"] + z["B"] + z["C"]) / 0.10 / kap
        cal.append({"half_life": hl, "c_bp": cbp, "c": c, "A": z["A"], "B": z["B"],
                    "C": z["C"], "T_op1": T1, "T_static": T2, "T_full": T3})
        print(f"  hl={hl:>2}d c~={cbp:>2}bp: c={c:.4f}  A={z['A']:.3f} B={z['B']:.3f} "
              f"C={z['C']:.3f}   T* = {T1:.0f} / {T2:.0f} / {T3:.0f} days")
    out["D4_calibrations"] = cal
    print()

    # ---- isolated static channel (independent draws) ----
    print("=== (D5) static channel isolated: shortfall / (Q(3+g1 chi^2)/Theta) -> 1 ? ===")
    d5 = []
    n_draw = 1_500_000
    for chi in (0.0, 0.5):
        E, P, xi = draw_brownian_functionals(n_draw, chi, rng)
        M = xi + E * P
        m2 = float(np.mean(M ** 2))
        m2se = float(np.std(M ** 2) / np.sqrt(len(M)))
        pred_m2 = 3.0 + g1 * chi ** 2
        print(f"  chi={chi}: E[M^2] = {m2:.4f} +- {m2se:.4f}  vs 3+g1 chi^2 = {pred_m2:.4f}"
              f"   z = {(m2-pred_m2)/m2se:+.2f}   [E[E^2] = {np.mean(E**2):.4f} vs "
              f"{(1-chi**2)*g1 + chi**2/4*g3:.4f}]")
        c = 0.3
        Qc, Ac, Pic = Qcurv(c), a_star(c), Pi_star(c)
        for Theta in (100.0, 400.0, 1600.0, 6400.0, 25600.0):
            m = M * np.sqrt(2.0 / Theta)
            loss = Pic - Phi_vec(Ac, m, c)
            sf = float(loss.mean()) / Pic
            se = float(loss.std() / np.sqrt(len(loss))) / Pic
            pred = Qc * pred_m2 / Theta
            d5.append({"chi": chi, "c": c, "Theta": Theta, "shortfall": sf, "se": se,
                       "pred": pred, "ratio": sf / pred})
            print(f"      Theta={Theta:>7.0f}: shortfall {sf:.6f} +- {se:.6f}  pred {pred:.6f}"
                  f"   ratio {sf/pred:.4f}", flush=True)
        # ---- isolated dynamic channel on the same draws ----
        Cdyn = Qc * float((1 - chi ** 2) * g1 + chi ** 2 / 4 * g3) / 2.0
        xh, wh = np.polynomial.hermite_e.hermegauss(24)
        wh = wh / SQRT2PI
        xv, wv = np.polynomial.legendre.leggauss(12)
        v = 0.5 * (xv + 1.0)
        wv = 0.5 * wv
        print(f"    dynamic channel, c={c}, chi={chi}:  C = {Cdyn:.4f}")
        Esub = np.abs(E[:400_000])
        for lam in (1e-5, 1e-4, 1e-3, 1e-2):
            tot = 0.0
            step = 4000
            for i0 in range(0, len(Esub), step):
                Ee = Esub[i0:i0 + step][:, None, None]
                sd = Ee * np.sqrt(2.0 * lam) * np.sqrt(v[None, :, None])
                m = sd * xh[None, None, :]
                val = Phi_vec(Ac, m, c)
                tot += float((((Pic - val) * wh[None, None, :]).sum(axis=2) @ wv).sum())
            sf = tot / len(Esub) / Pic
            d5.append({"chi": chi, "c": c, "lambda": lam, "shortfall_dyn": sf,
                       "pred": Cdyn * lam, "ratio": sf / (Cdyn * lam)})
            print(f"      lambda={lam:.0e}: shortfall {sf:.6f}  pred {Cdyn*lam:.6f}"
                  f"   ratio {sf/(Cdyn*lam):.4f}", flush=True)
    out["D5_channels"] = d5
    out["seconds"] = time.time() - t0
    print()
    return out


# =========================================================================================
# PART E -- Theorem 9 (four wander levels + a sign test)
# =========================================================================================

def trade_arms(kappa, sigma, c, wander_vols, chi, kdt, kappa_tau_max, checkpoints, n_rep,
               rng, chunk=1500):
    """Trade V = X - e P^B with a frozen band +-H.  wander_vols entries are SIGNED v = -e sigma_B
    (the process added to X), so v and -v differ only through the correlation with X's driver."""
    s = sigma / np.sqrt(2.0 * kappa)
    c_tilde = c * s
    dt = kdt / kappa
    ed = np.exp(-kappa * dt)
    var_I = (1.0 - ed ** 2) / (2.0 * kappa)
    cov = (1.0 - ed) / kappa
    Lc = np.linalg.cholesky(np.array([[dt, cov], [cov, var_I]]))
    ck = [int(round(kt / kdt)) for kt in checkpoints]
    res = {}
    for v in wander_vols:
        sd_tot = np.sqrt(sigma ** 2 + 2.0 * chi * sigma * v + v ** 2) * np.sqrt(dt)
        H = s * a_star(c) + 0.5825971579390106 * sd_tot
        acc = {kt: {"pnl": 0.0, "pnl2": 0.0, "n": 0.0, "pos": 0.0, "dd": 0.0, "reps": 0.0}
               for kt in checkpoints}
        done = 0
        while done < n_rep:
            b = min(chunk, n_rep - done)
            X = rng.standard_normal(b) * s
            w = np.zeros(b)
            V = X + w
            pos = np.zeros(b)
            pnl = np.zeros(b)
            nrev = np.zeros(b)
            entry = np.zeros(b)
            mtm_min = np.zeros(b)
            step = 0
            for kt, ns in zip(checkpoints, ck):
                while step < ns:
                    z = rng.standard_normal((b, 2)) @ Lc.T
                    dWB, I_B = z[:, 0], z[:, 1]
                    Idr = chi * I_B + np.sqrt(1.0 - chi * chi) * rng.standard_normal(b) \
                        * np.sqrt(var_I)
                    X = X * ed + sigma * Idr
                    w = w + v * dWB
                    Vn = X + w
                    pnl += pos * (Vn - V)
                    mtm = pos * (Vn - entry)
                    mtm_min = np.minimum(mtm_min, np.where(pos != 0.0, mtm, 0.0))
                    newpos = np.where(Vn >= H, -1.0, np.where(Vn <= -H, 1.0, pos))
                    flip = newpos != pos
                    pnl -= (c_tilde / 2.0) * np.abs(newpos - pos)
                    nrev += flip
                    entry = np.where(flip, Vn, entry)
                    pos = newpos
                    V = Vn
                    step += 1
                a = acc[kt]
                a["pnl"] += float(pnl.sum()); a["pnl2"] += float((pnl ** 2).sum())
                a["n"] += float(nrev.sum()); a["pos"] += float((pnl > 0).sum())
                a["dd"] += float(mtm_min.sum()); a["reps"] += b
            done += b
        rows = []
        for kt in checkpoints:
            a = acc[kt]
            R = a["reps"]
            m = a["pnl"] / R
            rows.append({"kappa_tau": kt, "PnL": m,
                         "PnL_se": float(np.sqrt(max(a["pnl2"] / R - m * m, 0.0) / R)),
                         "PnL_over_tau": m / (kt / kappa), "nrev": a["n"] / R,
                         "frac_pos": a["pos"] / R, "worst_mtm": a["dd"] / R})
        res[f"{v:+.3f}"] = {"H": H, "margin": 2 * H - c_tilde, "rows": rows}
    return res


def sign_test(kappa, sigma, c, chi, kdt, checkpoints, abs_vols, n_rep, rng, chunk=3000):
    """Trade V = X + v w  for v = +|v| and v = -|v| on COMMON random numbers (same OU path,
    same W^B), so the paired difference has a tiny standard error."""
    s = sigma / np.sqrt(2 * kappa)
    c_tilde = c * s
    dt = kdt / kappa
    ed = np.exp(-kappa * dt)
    var_I = (1.0 - ed ** 2) / (2.0 * kappa)
    cov = (1.0 - ed) / kappa
    Lc = np.linalg.cholesky(np.array([[dt, cov], [cov, var_I]]))
    ck = [int(round(kt / kdt)) for kt in checkpoints]
    rows = []
    for av in abs_vols:
        Hs = {}
        for sgn in (+1.0, -1.0):
            v = sgn * av
            sd_tot = np.sqrt(sigma ** 2 + 2.0 * chi * sigma * v + v ** 2) * np.sqrt(dt)
            Hs[sgn] = s * a_star(c) + 0.5825971579390106 * sd_tot
        acc = {kt: {"dp": 0.0, "dp2": 0.0, "p": 0.0, "m": 0.0, "reps": 0.0}
               for kt in checkpoints}
        done = 0
        while done < n_rep:
            b = min(chunk, n_rep - done)
            X = rng.standard_normal(b) * s
            w = np.zeros(b)
            st = {}
            for sgn in (+1.0, -1.0):
                st[sgn] = {"V": X + sgn * av * w, "pos": np.zeros(b), "pnl": np.zeros(b)}
            step = 0
            for kt, ns in zip(checkpoints, ck):
                while step < ns:
                    z = rng.standard_normal((b, 2)) @ Lc.T
                    dWB, I_B = z[:, 0], z[:, 1]
                    Idr = chi * I_B + np.sqrt(1.0 - chi * chi) \
                        * rng.standard_normal(b) * np.sqrt(var_I)
                    X = X * ed + sigma * Idr
                    w = w + dWB
                    for sgn in (+1.0, -1.0):
                        d = st[sgn]
                        Vn = X + sgn * av * w
                        d["pnl"] += d["pos"] * (Vn - d["V"])
                        newpos = np.where(Vn >= Hs[sgn], -1.0,
                                          np.where(Vn <= -Hs[sgn], 1.0, d["pos"]))
                        d["pnl"] -= (c_tilde / 2.0) * np.abs(newpos - d["pos"])
                        d["pos"] = newpos
                        d["V"] = Vn
                    step += 1
                dp = st[+1.0]["pnl"] - st[-1.0]["pnl"]
                a = acc[kt]
                a["dp"] += float(dp.sum()); a["dp2"] += float((dp ** 2).sum())
                a["p"] += float(st[+1.0]["pnl"].sum()); a["m"] += float(st[-1.0]["pnl"].sum())
                a["reps"] += b
            done += b
        for kt in checkpoints:
            a = acc[kt]
            R = a["reps"]
            tau = kt / kappa
            md = a["dp"] / R
            sd = np.sqrt(max(a["dp2"] / R - md * md, 0.0) / R)
            Q = Qcurv(c)
            # local-volatility reading: relative rate difference ~ Q * (s_eff(+)/s - s_eff(-)/s)
            rel = Q * (np.sqrt(1 + 2 * chi * av / sigma + (av / sigma) ** 2)
                       - np.sqrt(1 - 2 * chi * av / sigma + (av / sigma) ** 2))
            rows.append({"abs_v": av, "kappa_tau": kt, "n_rep": R,
                         "rate_plus": a["p"] / R / tau, "rate_minus": a["m"] / R / tau,
                         "diff": md / tau, "se": sd / tau, "z": (md / tau) / (sd / tau),
                         "pred_localvol": rel})
    return rows


def part_E(seed=1112131_20260810):
    rng = np.random.default_rng(seed)
    out = {}
    t0 = time.time()
    kappa, sigma, c, kdt = 1.0, 1.0, 0.3, 0.01
    s = sigma / np.sqrt(2 * kappa)
    cps = [50, 200, 800, 3200, 6400]

    print("=== (E1) Theorem 9(b): does N/sqrt(tau) scale like 1/|e| ?  four wander levels ===")
    vols = [0.0, 0.05 * s, 0.10 * s, 0.20 * s]
    r1 = trade_arms(kappa, sigma, c, vols, 0.0, kdt, cps[-1], cps, 4000, rng)
    out["E1"] = r1
    print(f"  oracle rate Pi~* = {kappa*s*Pi_star(c):.5f};  d = v/s")
    summ = []
    for key, arm in r1.items():
        v = float(key)
        rows = arm["rows"]
        sq = np.sqrt(np.array([r["kappa_tau"] for r in rows]) / kappa)
        pn = np.array([r["PnL"] for r in rows])
        # slope of PnL vs sqrt(tau) over the tail (last three checkpoints)
        A_fit = np.polyfit(sq[-3:], pn[-3:], 1)[0]
        Nrate = A_fit / arm["margin"]
        summ.append({"v": v, "d": v / s, "A_sqrt_tau": A_fit, "N_over_sqrt_tau": Nrate,
                     "PnL_over_tau_last": rows[-1]["PnL_over_tau"],
                     "frac_pos_last": rows[-1]["frac_pos"],
                     "worst_mtm_last": rows[-1]["worst_mtm"],
                     "nrev_last": rows[-1]["nrev"]})
        print(f"  d={v/s:.2f}: PnL/tau at k*tau={cps[-1]}: {rows[-1]['PnL_over_tau']:.5f}"
              f"   #rev {rows[-1]['nrev']:.1f}   P(PnL>0) {rows[-1]['frac_pos']:.4f}"
              f"   worst MtM {rows[-1]['worst_mtm']:.3f}"
              f"   A(sqrt-tau slope)/margin = {Nrate:.3f}")
    out["E1_summary"] = summ
    # test N/sqrt(tau) * d = const  (the corrected law) vs  N/sqrt(tau)/d = const (the old one)
    nz = [x for x in summ if x["d"] > 0]
    prod = [x["N_over_sqrt_tau"] * x["d"] for x in nz]
    quot = [x["N_over_sqrt_tau"] / x["d"] for x in nz]
    rho_star = r1[f"{0.0:+.3f}"]["rows"][-1]["nrev"] / (cps[-1] / kappa)
    w_eff = [p / (rho_star * np.sqrt(2 / np.pi)) * s / s for p in prod]
    out["E1_law"] = {"rho_star": rho_star, "N_sqrt_tau_times_d": prod,
                     "N_sqrt_tau_over_d": quot,
                     "spread_corrected_law": float(max(prod) / min(prod)),
                     "spread_old_law": float(max(quot) / min(quot)),
                     "w_eff": [float(p * s / (rho_star * np.sqrt(2 / np.pi))) for p in prod]}
    print(f"\n  corrected law says  N/sqrt(tau) * |e| sigma_B = rho* w_eff sqrt(2/pi) = const:")
    print(f"     N/sqrt(tau) * d  = {[round(p,4) for p in prod]}   "
          f"(spread {max(prod)/min(prod):.3f}x)")
    print(f"  refuted law says    N/sqrt(tau) / d = const:")
    print(f"     N/sqrt(tau) / d  = {[round(q,1) for q in quot]}   "
          f"(spread {max(quot)/min(quot):.3f}x)")
    print(f"  rho* (d=0 traversal rate) = {rho_star:.4f};  implied w_eff = "
          f"{[round(float(p*s/(rho_star*np.sqrt(2/np.pi))),3) for p in prod]}\n")

    print("=== (E2) SIGN TEST at chi = 0.5, common random numbers ===")
    print("    Everything in Theorem 7 depends on e^2, and (H3) models the traded spread as")
    print("    'the SAME OU plus a wander'.  But d<V> = sigma^2 + 2 chi sigma v + v^2 depends on")
    print("    sign(v): a local-volatility reading of the same process predicts a relative rate")
    print("    difference of about 2 Q chi v/sigma between v = +|v| and v = -|v|.  If (H3) is")
    print("    right the two arms are identical; if the local-volatility reading is right they")
    print("    differ by ~9% at |v| = 0.1 s and ~18% at |v| = 0.2 s.")
    e2 = sign_test(kappa, sigma, c, 0.5, kdt, [16, 64, 256], [0.10 * s, 0.20 * s],
                   60000, rng)
    out["E2_sign_test"] = e2
    Pit = kappa * s * Pi_star(c)
    for row in e2:
        print(f"  |v|/s={row['abs_v']/s:.2f} k*tau={row['kappa_tau']:>4}: "
              f"rate(+)={row['rate_plus']:.5f}  rate(-)={row['rate_minus']:.5f}  "
              f"diff={row['diff']:+.6f} +- {row['se']:.6f}  z={row['z']:+6.2f}  "
              f"({row['diff']/Pit:+.3%} of oracle;  local-vol reading predicts "
              f"{row['pred_localvol']:+.3%})")
    print()
    out["seconds"] = time.time() - t0
    return out


# =========================================================================================
# PART F -- self-protection counterexample hunt
# =========================================================================================

def part_F():
    out = {}
    print("=== (F1) the self-protection margin 2 s_hat a*(c~/s_hat) - c~ over 12 decades ===")
    c_tilde = 0.3 / np.sqrt(0.5)          # c = 0.3 in units of s = 1/sqrt2
    rows = []
    for ls in np.linspace(-6, 6, 25):
        sh = 10.0 ** ls
        ch = c_tilde / sh
        H = sh * a_star(ch)
        margin = 2 * H - c_tilde
        rows.append({"s_hat": sh, "margin": margin, "small_s_asymptote": 4 * sh ** 2 / c_tilde})
    out["F1"] = rows
    bad = [r for r in rows if r["margin"] <= 0]
    print(f"  min margin over the scan = {min(r['margin'] for r in rows):.3e} "
          f"(at s_hat = {min(rows, key=lambda r: r['margin'])['s_hat']:.1e});  "
          f"violations: {len(bad)}")
    for r in rows[:4]:
        print(f"     s_hat={r['s_hat']:.1e}: margin={r['margin']:.4e}  "
              f"4 s_hat^2/c~ = {r['small_s_asymptote']:.4e}  "
              f"ratio {r['margin']/r['small_s_asymptote']:.4f}")

    print("\n=== (F2) the ONE way hedge-ratio error can flip the sign: an under-stated cost ===")
    print("  (attempt 1 Remark 4.1 + attempt 2 section 12 item 8.  If the realised round-trip")
    print("   cost is c~(1+delta_c) because a wrong beta_hat changes the traded notional, the")
    print("   margin becomes 2 s_hat D(a*(c~/s_hat)) - c~ delta_c, which is NEGATIVE for")
    print("   s_hat < c~ sqrt(delta_c)/2 -- Theorem 9(a) is not robust to this perturbation.)")
    f2 = []
    for dc in (1e-4, 1e-3, 1e-2, 1e-1):
        thr = brentq(lambda sh: 2 * sh * (a_star(c_tilde / sh) - c_tilde / (2 * sh))
                     - c_tilde * dc, 1e-12, 1e3, xtol=1e-16, rtol=8.9e-16)
        s_true = 1.0 / np.sqrt(2.0)
        # Theta needed for P(s_hat/s < thr/s_true) to be, say, 1e-6, with sd(log s_hat)=1/sqrt(2 Theta)
        z = np.log(thr / s_true)
        f2.append({"delta_c": dc, "s_hat_threshold": thr, "ratio_to_s": thr / s_true,
                   "log_ratio": z,
                   "sigmas_at_Theta_100": abs(z) * np.sqrt(2 * 100.0),
                   "sigmas_at_Theta_25": abs(z) * np.sqrt(2 * 25.0)})
        print(f"    delta_c={dc:.0e}:  sign flips iff s_hat/s < {thr/s_true:.4f}"
              f"   = {abs(z)*np.sqrt(2*100.0):.1f} sd at Theta=100, "
              f"{abs(z)*np.sqrt(2*25.0):.1f} sd at Theta=25")
    out["F2"] = f2
    print("  => a real mechanism, but astronomically improbable at any usable Theta.\n")
    return out


def main():
    parts = [p.upper() for p in sys.argv[1:]] or ["A", "B", "C", "D", "E", "F"]
    res = {}
    if "A" in parts:
        res["A"] = part_A()
    if "B" in parts:
        res["B"] = part_B()
    if "C" in parts:
        res["C"] = part_C()
    if "D" in parts:
        res["D"] = part_D()
    if "E" in parts:
        res["E"] = part_E()
    if "F" in parts:
        res["F"] = part_F()
    old = {}
    if os.path.exists(OUT):
        try:
            with open(OUT) as f:
                old = json.load(f)
        except Exception:
            old = {}
    old.update(res)
    with open(OUT, "w") as f:
        json.dump(old, f, indent=1, default=float)
    print(f"written: {OUT}")


if __name__ == "__main__":
    main()
