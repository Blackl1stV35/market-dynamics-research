"""
MAIN verification of OP1 Theorem 3 (the 1/T expansion) and Theorem 1 (s-sufficiency).

Experiment (exactly the OP1 set-up):
   * true OU  dX = kappa(mu - X)ds + sigma dW  on the training window [-T,0], spacing Delta
   * fit the AR(1)/OU parameters -> (kappa_hat, mu_hat, sigma_hat)
   * form the plug-in Bertram policy  enter/exit at  mu_hat -/+ sqrt(sigma_hat^2/2 kappa_hat) a*(c_hat)
   * evaluate its TRUE long-run profit rate EXACTLY, via the Lemma-1 closed form (no trading
     simulation needed -- this is what makes the test sharp)
   * average over replications  ->  R(T,Delta,c_tilde)

Predicted:   R = Pi_tilde*(c) [ 1 - A_rel(c, kappa Delta)/(kappa T) + o(1/T) ],
             A_rel = Q(c)[ Psi'(c)^2 phi_s(kD)/4 + phi_mu(kD) ].

Also checks:
   T1  the policy computed from (kappa_hat, mu_hat, sigma_hat) is IDENTICAL to the one
       computed from (s_hat, mu_hat) alone, where s_hat = sigma_hat/sqrt(2 kappa_hat)
       (Theorem 1: s-sufficiency)
   T4  R > 0 in EVERY replication (Theorem 4: self-protection / no-ruin)
"""
import json
import os
import sys
import numpy as np

from op1_core import a_star, Pi_star, Phi, A_rel, Qcurv, Psi_prime, phi_s, phi_mu
from op1_estimator_moments import simulate_estimates


def realised_rates(s_hat, mu_hat, kappa, sigma, mu, c_tilde, estimator_kappa=None,
                   estimator_sigma=None):
    """Exact realised long-run profit rate (ORIGINAL units) for each replication."""
    s = sigma / np.sqrt(2.0 * kappa)
    c = c_tilde / s
    rho = s_hat / s
    m = (mu_hat - mu) / s
    A = np.array([r * a_star(c / r) for r in rho])
    val = np.array([Phi(A[i], m[i], c) for i in range(len(A))])
    return kappa * s * val, A, m, rho


if __name__ == "__main__":
    rng = np.random.default_rng(31415926)
    kappa, sigma, mu = 1.0, 1.0, 0.0
    s = sigma / np.sqrt(2 * kappa)
    REPS = int(sys.argv[1]) if len(sys.argv) > 1 else 40000
    out = {"config": {"kappa": kappa, "sigma": sigma, "mu": mu, "reps": REPS}}

    # ---------------------------------------------------------------- T1: s-sufficiency
    print("T1  s-sufficiency: policy from (kappa^,mu^,sigma^) == policy from (s^,mu^)")
    e = simulate_estimates(kappa, sigma, mu, 100.0, 0.25, 2000, rng)
    kh, sh = e["kappa"], e["s_mle"]
    sg = sh * np.sqrt(2.0 * kh)                       # sigma_hat implied
    c_tilde = 0.3 * s
    lo_direct, lo_via_s = [], []
    for i in range(200):
        c_hat_direct = np.sqrt(2 * kh[i] / sg[i] ** 2) * c_tilde
        half_direct = np.sqrt(sg[i] ** 2 / (2 * kh[i])) * a_star(c_hat_direct)
        c_hat_via_s = c_tilde / sh[i]
        half_via_s = sh[i] * a_star(c_hat_via_s)
        lo_direct.append(half_direct); lo_via_s.append(half_via_s)
    d = np.max(np.abs(np.array(lo_direct) - np.array(lo_via_s)))
    print(f"    max |half-width difference| over 200 draws = {d:.3e}   (identity, expect ~1e-16)")
    out["T1_s_sufficiency_max_abs_diff"] = float(d)

    # ---------------------------------------------------------------- T3: the expansion
    print("\nT3  R(T,Delta,c) vs the predicted 1/T expansion")
    print(f"    kappa={kappa}, sigma={sigma}; reps={REPS} per cell")
    print(f"    {'c':>5} {'Delta':>7} {'kT':>6} {'R/Pi*':>10} {'+-se':>8} {'pred R/Pi*':>11} "
          f"{'A_rel':>8} {'A_emp':>8} {'A_emp/A_rel':>11} {'min R':>10}")
    rows = []
    for c in (0.3, 1.0, 3.0):
        c_tilde = c * s
        Pi_or = kappa * s * Pi_star(c)
        for Delta in (0.25, 1.0):
            for T in (25.0, 50.0, 100.0, 200.0, 400.0):
                e = simulate_estimates(kappa, sigma, mu, T, Delta, REPS, rng)
                R_i, A, m, rho = realised_rates(e["s_mle"], e["mu_mean"], kappa, sigma, mu,
                                                c_tilde)
                R = R_i.mean()
                se = R_i.std(ddof=1) / np.sqrt(len(R_i))
                Ar = A_rel(c, kappa * Delta)
                pred = Pi_or * (1.0 - Ar / (kappa * T))
                A_emp = (1.0 - R / Pi_or) * kappa * T
                rows.append({"c": c, "Delta": Delta, "T": T, "kT": kappa * T,
                             "R": float(R), "se": float(se), "R_over_Pistar": float(R / Pi_or),
                             "pred_over_Pistar": float(pred / Pi_or), "A_rel": float(Ar),
                             "A_emp": float(A_emp), "ratio": float(A_emp / Ar),
                             "min_R": float(R_i.min()), "frac_R_nonpositive":
                             float((R_i <= 0).mean())})
                print(f"    {c:5.2f} {Delta:7.3f} {kappa*T:6.0f} {R/Pi_or:10.6f} "
                      f"{se/Pi_or:8.6f} {pred/Pi_or:11.6f} {Ar:8.4f} {A_emp:8.4f} "
                      f"{A_emp/Ar:11.4f} {R_i.min():10.3e}")
            print()
    out["T3_expansion"] = rows

    # ---------------------------------------------------------------- Richardson check
    print("Richardson extrapolation  2*A_emp(2T) - A_emp(T)  ->  A_rel  (kills the O(1/T) tail)")
    print(f"    {'c':>5} {'Delta':>7} {'T,2T':>9} {'Rich':>9} {'+-se':>7} {'A_rel':>9} {'z':>7}")
    rich = []
    for key in sorted({(r["c"], r["Delta"]) for r in rows}):
        cc_, dd_ = key
        sub = sorted([r for r in rows if r["c"] == cc_ and r["Delta"] == dd_],
                     key=lambda r: r["T"])
        for i in range(len(sub) - 1):
            r1, r2 = sub[i], sub[i + 1]
            val = 2 * r2["A_emp"] - r1["A_emp"]
            se_ = np.hypot(2 * r2["se"] / r2["R"] * r2["A_emp"] * 0 +
                           2 * r2["se"] * r2["kT"] / (kappa * s * Pi_star(cc_)),
                           r1["se"] * r1["kT"] / (kappa * s * Pi_star(cc_)))
            z = (val - r1["A_rel"]) / se_ if se_ > 0 else np.nan
            rich.append({"c": cc_, "Delta": dd_, "T": r1["T"], "T2": r2["T"],
                         "richardson": float(val), "se": float(se_),
                         "A_rel": float(r1["A_rel"]), "z": float(z)})
            print(f"    {cc_:5.2f} {dd_:7.3f} {int(r1['T']):4d},{int(r2['T']):4d} "
                  f"{val:9.4f} {se_:7.4f} {r1['A_rel']:9.4f} {z:7.2f}")
    out["T3b_richardson"] = rich

    # ---------------------------------------------------------------- T4: no-ruin
    nonpos = max(r["frac_R_nonpositive"] for r in rows)
    print(f"\nT4  self-protection: fraction of replications with R <= 0, over ALL cells = {nonpos}")
    print("    (Theorem 4 says this must be exactly 0 for every T, however short.)")
    out["T4_max_frac_nonpositive"] = float(nonpos)

    # ---------------------------------------------------------------- stress: tiny spans
    print("\nT4b stress test: absurdly short training spans (kT = 2, 4, 8).")
    print("    float64 UNDERFLOWS Phi to 0 for the worst draws; every such draw is re-evaluated")
    print("    in 60-digit arithmetic to confirm Phi > 0 strictly (Theorem 4).")
    print(f"    {'c':>5} {'kT':>5} {'R/Pi*':>10} {'GH pred':>9} {'#underflow':>11} "
          f"{'min log10 Phi':>14} {'any 2A<=c?':>11}")
    rows2 = []
    from op1_core import log_Phi_mp, R_over_oracle_gauss
    for c in (0.3, 3.0):
        c_tilde = c * s
        Pi_or = kappa * s * Pi_star(c)
        for T in (2.0, 4.0, 8.0):
            e = simulate_estimates(kappa, sigma, mu, T, 0.25, 20000, rng)
            R_i, A, m, rho = realised_rates(e["s_mle"], e["mu_mean"], kappa, sigma, mu, c_tilde)
            under = np.flatnonzero(R_i <= 0)
            worst = np.inf
            bad_margin = False
            for i in under:
                if 2 * A[i] - c <= 0:
                    bad_margin = True
                lp = log_Phi_mp(A[i], m[i], c)
                if lp is None:
                    bad_margin = True
                else:
                    worst = min(worst, lp / np.log(10))
            gh = R_over_oracle_gauss(c, kappa * T, kappa * 0.25)
            rows2.append({"c": c, "T": T, "R_over_Pistar": float(R_i.mean() / Pi_or),
                          "gh_pred": float(gh), "n_underflow": int(len(under)),
                          "min_log10_Phi": (None if worst == np.inf else float(worst)),
                          "any_margin_violation": bool(bad_margin),
                          "min_2A_minus_c": float((2 * A - c).min())})
            print(f"    {c:5.2f} {T:5.0f} {R_i.mean()/Pi_or:10.6f} {gh:9.6f} {len(under):11d} "
                  f"{('n/a' if worst == np.inf else f'{worst:14.1f}')} {str(bad_margin):>11}")
    out["T4b_short_spans"] = rows2

    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "op1_expansion_mc_results.json")
    with open(p, "w", encoding="utf8") as fh:
        json.dump(out, fh, indent=2)
    print(f"\nwritten to {p}")
