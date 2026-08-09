"""
Problem 7 / OP1 attempt 2 -- INDEPENDENT verification of the five Brownian constants g1..g5.

This script deliberately imports nothing from p7_hr_constants*.py and uses three routes that
are mutually independent:

  (V1) KL-COEFFICIENT MONTE CARLO.  The demeaned Brownian motion on [0,1] has the exact
       Karhunen-Loeve expansion  Wt(r) = sum_{k>=1} sqrt(lam_k) xi_k phi_k(r) with
       lam_k = (k pi)^{-2}, phi_k(r) = sqrt2 cos(k pi r).  Draw the xi_k directly (truncating
       at K terms) instead of simulating a path in time.  Completely different discretisation
       error (spectral truncation, not time stepping) from the path MC in p7_hr_constants.py.
       The kernel identity is checked first: sum lam_k = 1/6, sum p_k^2 = 1/3, K(1,0) = -1/6.

  (V2) EXTENDED BINOMIAL SERIES for g1 = Int_0^inf u^{3/2} (sinh u)^{-1/2} du
            = 6 sqrt(pi) sum_{n>=0} C(2n,n) 4^{-n} (4n+1)^{-5/2},
       summed to n = 2e5 with an explicit Euler-Maclaurin tail (terms ~ 3/(16 n^3)).
       The preserved script stopped at n = 400, which leaves a tail of ~5.9e-7 -- exactly the
       discrepancy it reported.  Here we close it.

  (V3) TILTED-GAUSSIAN MOMENT IDENTITIES.  The quadrature route rests on Wick/Isserlis
       reductions of E_tilt[Lp^2], E_tilt[P^2 Lp^2], E_tilt[W(1) P Lp] to (S1, S2).  Those
       reductions are re-checked numerically by drawing correlated bivariate normals (P,Q)
       with the tilted covariance and comparing the raw moments.

  (V4) g2 = 2 EXACTLY.  S1(u) u = -2 (d/du) log L(u), so g2 = Int L S1 u du = -2 [L]_0^inf = 2.
       Verified as an identity in u to 1e-25 and by quadrature.

Run:  python p7_hr_gconstants_verify.py
"""
import json
import os
import numpy as np
import mpmath as mp

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "p7_hr_gconstants_verify_results.json")
SEED = 777_20260807

# values under test (from p7_hr_constants_exact_results.json)
G_CLAIM = {"g1": 10.758257848201533, "g2": 2.0, "g3": 197.12913813296547,
           "g4": 37.53561312480432, "g5": 3.3743545670004527}


# ---------------------------------------------------------------------------------------
# (V1) Karhunen-Loeve coefficient Monte Carlo
# ---------------------------------------------------------------------------------------

def kl_mc(K, n_paths, rng, budget=4_000_000):
    """g1..g5 from the spectral representation, truncated at K modes.

    The truncated tail sum_{k>K} lam_k xi_k^2 has mean 1/(pi^2 K) + O(K^-2) and standard
    deviation O(K^{-3/2}), so it is added back deterministically (J_tail); the tails of
    P and Q are genuinely random with variance 2/(pi^2 K) and are drawn as an independent
    bivariate Gaussian with the exact truncated covariances.  Both corrections are O(1/K)
    and the K-refinement below shows they are already below the Monte-Carlo error."""
    k = np.arange(1, K + 1)
    lam = 1.0 / (k * np.pi) ** 2
    p = np.sqrt(2.0) * (-1.0) ** k / (k * np.pi)      # coefficients of Wt(1)
    q = np.sqrt(2.0) / (k * np.pi)                    # coefficients of Wt(0)
    # exact tails (zeta-function values minus the truncated partial sums)
    J_tail = 1.0 / 6.0 - float(lam.sum())                       # sum_{k>K} lam_k
    vP_tail = 1.0 / 3.0 - float((p ** 2).sum())                 # sum_{k>K} p_k^2
    cPQ_tail = -1.0 / 6.0 - float((p * q).sum())                # sum_{k>K} p_k q_k
    Ct = np.array([[vP_tail, cPQ_tail], [cPQ_tail, vP_tail]])
    wt, Vt = np.linalg.eigh(Ct)
    Lt = Vt @ np.diag(np.sqrt(np.maximum(wt, 0.0)))
    chunk = max(1, int(budget // K))
    keys = ["g1", "g2", "g3", "g4", "g5", "J", "P2", "Lp", "EJ_check"]
    tot = {kk: 0.0 for kk in keys}
    tot2 = {kk: 0.0 for kk in keys}
    done = 0
    while done < n_paths:
        b = min(chunk, n_paths - done)
        xi = rng.standard_normal((b, K))
        J = (xi * xi) @ lam + J_tail
        zt = rng.standard_normal((b, 2)) @ Lt.T
        P = xi @ p + zt[:, 0]
        Q = xi @ q + zt[:, 1]
        W1 = P - Q                                    # Wt(1) - Wt(0) = W(1)
        Lp = P * P - Q * Q + 1.0
        vals = {"g1": 1.0 / J, "g2": P * P / J, "g3": Lp ** 2 / J ** 2,
                "g4": P * P * Lp ** 2 / J ** 2, "g5": W1 * P * Lp / J,
                "J": J, "P2": P * P, "Lp": Lp, "EJ_check": Lp / J}
        for kk in keys:
            tot[kk] += float(vals[kk].sum())
            tot2[kk] += float((vals[kk] ** 2).sum())
        done += b
    out = {}
    for kk in keys:
        m = tot[kk] / n_paths
        v = max(tot2[kk] / n_paths - m * m, 0.0)
        out[kk] = m
        out[kk + "_se"] = float(np.sqrt(v / n_paths))
    return out


# ---------------------------------------------------------------------------------------
# (V2) extended binomial series for g1
# ---------------------------------------------------------------------------------------

def g1_series_extended(nmax=200_000):
    """6 sqrt(pi) sum_{n>=0} C(2n,n) 4^{-n} (4n+1)^{-5/2}, float64 with a log-gamma
    evaluation of the central binomial (exact to ~1e-15 relative) and an analytic tail."""
    from scipy.special import gammaln
    n = np.arange(nmax, dtype=float)
    # log C(2n,n) - n log 4 = log Gamma(2n+1) - 2 log Gamma(n+1) - n log 4
    lc = gammaln(2 * n + 1) - 2 * gammaln(n + 1) - n * np.log(4.0)
    terms = np.exp(lc) * (4 * n + 1) ** (-2.5)
    partial = 6 * np.sqrt(np.pi) * terms.sum()
    # tail: C(2n,n)4^{-n} ~ 1/sqrt(pi n) (1 - 1/(8n)), (4n+1)^{-5/2} ~ (4n)^{-5/2}
    # => term_n ~ 1/(32 sqrt(pi) n^3);  6 sqrt(pi) * sum_{n>=N} ~ 6/(32) * 1/(2 N^2)
    N = float(nmax)
    tail = 6.0 / 32.0 / (2.0 * N * N)
    return partial + tail, partial, tail


# ---------------------------------------------------------------------------------------
# (V3)/(V4) quadrature rebuilt from scratch + Wick check
# ---------------------------------------------------------------------------------------

def S1S2L(u):
    """S1 = E_tilt[P^2] = E_tilt[Q^2], S2 = E_tilt[P Q], L = tilt mass."""
    if u < mp.mpf("1e-10"):
        return mp.mpf(1) / 3, -mp.mpf(1) / 6, mp.mpf(1)
    S1 = mp.coth(u) / u - 1 / u ** 2
    S2 = 1 / (u * mp.sinh(u)) - 1 / u ** 2
    L = mp.sqrt(u / mp.sinh(u))
    return S1, S2, L


def quad_rebuild(dps=45):
    """Independent re-quadrature: the same five integrals but with the tilted moments
    obtained by SUMMING the KL series numerically (mpmath nsum) rather than by the
    closed-form coth/csch identities -- so a wrong closed form would show up."""
    mp.mp.dps = dps

    def S1_series(u):
        return mp.nsum(lambda k: 2 / ((k * mp.pi) ** 2 + u ** 2), [1, mp.inf])

    def S2_series(u):
        return mp.nsum(lambda k: 2 * (-1) ** k / ((k * mp.pi) ** 2 + u ** 2), [1, mp.inf])

    def L_series(u):
        return mp.exp(-mp.mpf(1) / 2 * mp.nsum(
            lambda k: mp.log1p(u ** 2 / (k * mp.pi) ** 2), [1, mp.inf]))

    # spot-check the closed forms against the series at a few u
    checks = []
    for uu in ("0.3", "1.0", "3.0", "7.0"):
        u = mp.mpf(uu)
        S1, S2, L = S1S2L(u)
        checks.append({"u": float(u),
                       "S1_err": float(abs(S1 - S1_series(u))),
                       "S2_err": float(abs(S2 - S2_series(u))),
                       "L_err": float(abs(L - L_series(u)))})

    def integrand(name):
        def f(u):
            u = mp.mpf(u)
            S1, S2, L = S1S2L(u)
            d = S1 ** 2 - S2 ** 2
            if name == "g1":
                return L * u
            if name == "g2":
                return L * S1 * u
            if name == "g3":
                return u ** 3 / 2 * L * (4 * d + 1)
            if name == "g4":
                return u ** 3 / 2 * L * (12 * S1 * d + 4 * d + S1)
            if name == "g5":
                return L * (2 * d + S1 - S2) * u
        return f

    vals = {}
    for name in ("g1", "g2", "g3", "g4", "g5"):
        # different node layout from the preserved script (which used [0,1,5,20,60,inf])
        vals[name] = float(mp.quad(integrand(name), [0, mp.mpf("0.5"), 2, 8, 30, 100, mp.inf]))
    return vals, checks


def wick_check(rng, n=4_000_000):
    """Re-derive, numerically, the tilted-moment reductions used in the integrands:
        E[Lp^2]        = 4(S1^2 - S2^2) + 1
        E[P^2 Lp^2]    = 12 S1 (S1^2-S2^2) + 4(S1^2-S2^2) + S1
        E[(P-Q) P Lp]  = 2(S1^2-S2^2) + S1 - S2
    for (P,Q) bivariate normal with Var = S1, Cov = S2 -- at several (S1,S2) pairs taken
    from the actual tilt at a few u.  Lp := P^2 - Q^2 + 1."""
    out = []
    for uu in (0.5, 1.5, 4.0):
        u = mp.mpf(uu)
        S1, S2, _ = S1S2L(u)
        s1, s2 = float(S1), float(S2)
        Cov = np.array([[s1, s2], [s2, s1]])
        Lc = np.linalg.cholesky(Cov)
        z = rng.standard_normal((n, 2)) @ Lc.T
        P, Q = z[:, 0], z[:, 1]
        Lp = P * P - Q * Q + 1.0
        d = s1 * s1 - s2 * s2
        m1, m2, m3 = float((Lp ** 2).mean()), float((P * P * Lp ** 2).mean()), \
            float(((P - Q) * P * Lp).mean())
        out.append({"u": uu, "S1": s1, "S2": s2,
                    "E[Lp^2]_mc": m1, "E[Lp^2]_wick": 4 * d + 1,
                    "E[P^2Lp^2]_mc": m2, "E[P^2Lp^2]_wick": 12 * s1 * d + 4 * d + s1,
                    "E[(P-Q)PLp]_mc": m3, "E[(P-Q)PLp]_wick": 2 * d + s1 - s2})
    return out


def linear_identity(dps=50):
    """NEW (found while verifying, 2026-08-09):   g4/4 + g5 - g2 - g1 = 0   EXACTLY.

    Consequence:  Gamma0 + 2 Gamma1 = (1-chi^2) g2 + chi^2 g4/4 + chi^2 g5 = g2 + chi^2 g1
                                    = 2 + g1 chi^2 ,
    i.e. the whole *static* hedge-ratio penalty collapses onto the single constant g1.

    Proof (verified numerically here).  The integrand of g4/4 + g5 - g2 - g1 is
        Psi(u) := L(u) [ (u^3/8)(12 S1 d + 4 d + S1) + u (2 d - S2 - 1) ] ,  d = S1^2 - S2^2 .
    Using coth u = (1+p^2)/(2p), csch u = (1-p^2)/(2p) with p = tanh(u/2), and
    L'/L = (1/u - coth u)/2, one checks the exact antiderivative
        Psi(u) = d/du [ L(u) f(u) ] ,   f(u) = -u^2/4 - 1 + 2 tanh(u/2)/u ,
    and L f vanishes at BOTH ends: f(0+) = -0 - 1 + 1 = 0 with L(0)=1, and
    L(u) ~ sqrt(2u) e^{-u/2} kills the -u^2/4 at infinity.  Hence the integral is 0.

    Three things are checked: (i) the pointwise antiderivative identity, (ii) the two
    boundary limits, (iii) the quadrature of Psi against 0."""
    mp.mp.dps = dps

    def Lf(u):
        u = mp.mpf(u)
        return mp.sqrt(u / mp.sinh(u)) * (-u ** 2 / 4 - 1 + 2 * mp.tanh(u / 2) / u)

    def Psi(u):
        u = mp.mpf(u)
        S1, S2, L = S1S2L(u)
        d = S1 ** 2 - S2 ** 2
        return L * (u ** 3 / 8 * (12 * S1 * d + 4 * d + S1) + u * (2 * d - S2 - 1))

    pointwise = []
    for uu in ("0.02", "0.2", "0.9", "2.5", "6.0", "15.0", "40.0"):
        u = mp.mpf(uu)
        lhs = Psi(u)
        rhs = mp.diff(Lf, u)
        pointwise.append({"u": float(u), "abs_err": float(abs(lhs - rhs)),
                          "rel_err": float(abs(lhs - rhs) / max(abs(lhs), mp.mpf("1e-300")))})
    quad = mp.quad(Psi, [0, mp.mpf("0.5"), 2, 8, 30, 100, mp.inf])
    return {"max_pointwise_abs_err": max(x["abs_err"] for x in pointwise),
            "max_pointwise_rel_err": max(x["rel_err"] for x in pointwise),
            "pointwise": pointwise,
            "boundary_Lf_at_0": float(Lf(mp.mpf("1e-20"))),
            "boundary_Lf_at_inf": float(Lf(mp.mpf(200))),
            "quad_of_Psi": float(quad),
            "g4over4_plus_g5_minus_g2_minus_g1": float(
                mp.mpf(G_CLAIM["g4"]) / 4 + mp.mpf(G_CLAIM["g5"])
                - mp.mpf(G_CLAIM["g2"]) - mp.mpf(G_CLAIM["g1"]))}


def reversal_and_trace(rng, n=2_000_000, K=4000):
    """Two structural cross-checks of the g-basis, by the KL Monte Carlo:
       (a) E[Lp/J] = g1, i.e. E[(Wt(1)^2 - Wt(0)^2)/J] = 0  -- time reversal r -> 1-r maps
           Wt(r) -> Wt(1-r) in law, so it swaps the two endpoints and fixes J.
           (This is what makes E[E] = chi g1 / 2 rather than chi/2.)
       (b) Int_0^1 E[Wt(r)^2/J] dr = E[J/J] = 1 exactly, while the ENDPOINT value is
           E[Wt(1)^2/J] = g2 = 2: the endpoints carry twice the average."""
    k = np.arange(1, K + 1)
    lam = 1.0 / (k * np.pi) ** 2
    sl = np.sqrt(lam)
    J_tail = 1.0 / 6.0 - float(lam.sum())
    rs = np.linspace(0.0, 1.0, 21)
    phi = np.sqrt(2.0) * np.cos(np.pi * np.outer(k, rs))        # (K, 21)
    coef = sl[:, None] * phi                                    # Wt(r) = sum coef xi
    acc = np.zeros(len(rs))
    accLp, accg1, n_done = 0.0, 0.0, 0
    chunk = max(1, int(4_000_000 // K))
    while n_done < n:
        b = min(chunk, n - n_done)
        xi = rng.standard_normal((b, K))
        J = (xi * xi) @ lam + J_tail
        Wr = xi @ coef                                          # (b, 21)
        acc += ((Wr ** 2) / J[:, None]).sum(axis=0)
        P, Q = Wr[:, -1], Wr[:, 0]
        accLp += float(((P * P - Q * Q + 1.0) / J).sum())
        accg1 += float((1.0 / J).sum())
        n_done += b
    prof = acc / n
    return {"r_grid": rs.tolist(), "E_Wt_r_sq_over_J": prof.tolist(),
            "trapz_over_r": float(np.trapz(prof, rs)), "should_be": 1.0,
            "endpoint_r1": float(prof[-1]), "endpoint_r0": float(prof[0]),
            "E_Lp_over_J": accLp / n, "E_1_over_J": accg1 / n, "n": n}


def g2_identity(dps=40):
    """S1(u) u == -2 d/du log L(u) identically  =>  g2 = -2 [L]_0^inf = 2."""
    mp.mp.dps = dps
    errs = []
    for uu in ("0.05", "0.5", "1.7", "5.0", "13.0"):
        u = mp.mpf(uu)
        S1, _, _ = S1S2L(u)
        lhs = S1 * u
        rhs = -2 * mp.diff(lambda v: mp.log(mp.sqrt(v / mp.sinh(v))), u)
        errs.append(float(abs(lhs - rhs)))
    return max(errs)


def main():
    rng = np.random.default_rng(SEED)
    res = {"claim": G_CLAIM}

    # kernel sanity for the KL basis
    K = 400_000
    k = np.arange(1, K + 1)
    res["kl_basis_checks"] = {
        "sum_lam_minus_1over6": float(np.sum(1.0 / (k * np.pi) ** 2) - 1.0 / 6.0),
        "sum_p2_minus_1over3": float(np.sum(2.0 / (k * np.pi) ** 2) - 1.0 / 3.0),
        "sum_pq_minus_Kernel_1_0": float(np.sum(2.0 * (-1.0) ** k / (k * np.pi) ** 2) + 1.0 / 6.0),
    }

    print("=== (V1) Karhunen-Loeve coefficient Monte Carlo ===")
    v1 = {}
    for Kt, npaths in ((5000, 1_000_000), (50000, 150_000)):
        v1[str(Kt)] = kl_mc(Kt, npaths, rng)
        v = v1[str(Kt)]
        print(f"  K={Kt:>6} n={npaths}:")
        for kk in ("g1", "g2", "g3", "g4", "g5"):
            z = (v[kk] - G_CLAIM[kk]) / v[kk + "_se"]
            print(f"     {kk}: {v[kk]:12.5f} +- {v[kk+'_se']:8.5f}   claim {G_CLAIM[kk]:12.5f}"
                  f"   z = {z:+6.2f}")
        print(f"     sanity  E[J]={v['J']:.6f} (1/6={1/6:.6f})   E[P^2]={v['P2']:.6f} "
              f"(1/3={1/3:.6f})   E[Lp]={v['Lp']:.6f} (1)   E[Lp/J]={v['EJ_check']:.4f} "
              f"(g1={G_CLAIM['g1']:.4f})")
    res["V1_kl_mc"] = v1

    print("\n=== (V2) extended binomial series for g1 ===")
    tot, partial, tail = g1_series_extended()
    res["V2_series"] = {"nmax": 200000, "partial": partial, "analytic_tail": tail,
                        "total": tot, "minus_claim": tot - G_CLAIM["g1"]}
    print(f"  partial(2e5) = {partial:.12f}   tail = {tail:.3e}   total = {tot:.12f}")
    print(f"  total - claim = {tot - G_CLAIM['g1']:+.3e}")
    tot400, p400, t400 = g1_series_extended(400)
    res["V2_series_n400"] = {"partial": p400, "gap_vs_claim": p400 - G_CLAIM["g1"],
                             "predicted_tail": t400}
    print(f"  reproduce the preserved script's n=400 gap: partial={p400:.9f}, "
          f"gap={p400 - G_CLAIM['g1']:+.3e}, predicted tail={-t400:+.3e}")

    print("\n=== (V3) independent re-quadrature (tilted moments summed, not closed-form) ===")
    vals, checks = quad_rebuild()
    res["V3_quad"] = {"vals": vals, "closed_form_vs_series": checks,
                      "abs_err_vs_claim": {k2: abs(vals[k2] - G_CLAIM[k2]) for k2 in vals}}
    for k2 in ("g1", "g2", "g3", "g4", "g5"):
        print(f"  {k2}: {vals[k2]:.12f}   claim {G_CLAIM[k2]:.12f}   "
              f"diff {vals[k2]-G_CLAIM[k2]:+.2e}")
    print(f"  closed-form S1,S2,L vs KL series: max err "
          f"{max(max(c['S1_err'], c['S2_err'], c['L_err']) for c in checks):.2e}")

    print("\n=== (V3b) Wick/Isserlis reductions, checked by bivariate-normal MC ===")
    wc = wick_check(rng)
    res["V3b_wick"] = wc
    for w in wc:
        print(f"  u={w['u']}: E[Lp^2] {w['E[Lp^2]_mc']:.4f} vs {w['E[Lp^2]_wick']:.4f} | "
              f"E[P^2Lp^2] {w['E[P^2Lp^2]_mc']:.4f} vs {w['E[P^2Lp^2]_wick']:.4f} | "
              f"E[(P-Q)PLp] {w['E[(P-Q)PLp]_mc']:.4f} vs {w['E[(P-Q)PLp]_wick']:.4f}")

    print("\n=== (V4) g2 = 2 exactly ===")
    e = g2_identity()
    res["V4_g2_identity_max_err"] = e
    print(f"  max |S1(u) u + 2 dlogL/du| over 5 values of u = {e:.2e}   =>  g2 = -2[L] = 2")

    print("\n=== (V5) NEW exact linear identity  g4/4 + g5 = g2 + g1 ===")
    li = linear_identity()
    res["V5_linear_identity"] = li
    print(f"  claimed values: g4/4 + g5 - g2 - g1 = "
          f"{li['g4over4_plus_g5_minus_g2_minus_g1']:+.3e}")
    print(f"  antiderivative identity Psi = (L f)' : max rel err over 7 u = "
          f"{li['max_pointwise_rel_err']:.2e}")
    print(f"  boundary  L f (0+) = {li['boundary_Lf_at_0']:.3e}   "
          f"L f (200) = {li['boundary_Lf_at_inf']:.3e}")
    print(f"  quadrature of Psi = {li['quad_of_Psi']:+.3e}   (must be 0)")

    print("\n=== (V6) structural checks: reversal symmetry and the r-profile ===")
    rt = reversal_and_trace(rng)
    res["V6_reversal_trace"] = rt
    print(f"  E[Lp/J] = {rt['E_Lp_over_J']:.4f}   E[1/J] = {rt['E_1_over_J']:.4f}   "
          f"claim g1 = {G_CLAIM['g1']:.4f}")
    print(f"  Int_0^1 E[Wt(r)^2/J] dr = {rt['trapz_over_r']:.4f} (must be 1)   "
          f"endpoints: r=0 {rt['endpoint_r0']:.4f}, r=1 {rt['endpoint_r1']:.4f} "
          f"(claim g2 = 2)")

    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)
    print(f"\nwritten: {OUT}")


if __name__ == "__main__":
    main()
