"""Exp 3a -- deterministic constants.
 (i) Theorem-B lower-bound constants for the OW subfamily (lambda known, a unknown): a crude version (nearest-point
     projection + mu_min) and the sharper TANGENT-FUNCTIONAL version; implied lower bound LB(K) from the
     self-consistent inequality, and where it is vacuous;
 (ii) the constant ordering  c_sharp(a) <= (1/2) tr(H^-1 Sigma) <= c_asym(SGD-R)  over a grid of a and m, where
     c_sharp = 1/2 (dx*/da)'Gamma(dx*/da)/I_1 is the heuristic sharp Bayes-regret constant of the parametric
     (1-parameter) learner, (1/2) tr(H^-1 Sigma) is the regret constant of SGD preconditioned by the TRUE Hessian
     (an oracle reference, not an attainable algorithm here), and c_asym is the constant of SGD-R (proved upper bound).
     The second inequality is algebra (beta^2/(2 beta-1) >= 1); the first is only an OBSERVED ordering,
     not a theorem (the parametric learner is not shown to dominate an oracle-Hessian learner)."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from p26_common import *

OUT = os.path.join(os.path.dirname(__file__), "results"); os.makedirs(OUT, exist_ok=True)


from p26_exp3a_helpers import *


res = {"checks": {}, "thmB": [], "chain": []}
res["checks"]["dB_finite_difference_err"] = check_B_derivative()
res["checks"]["B_vs_state_recursion_err"] = check_B_vs_recursion()
res["checks"]["xstar_closed_form_err"] = float(max(
    np.abs(xstar_ow(mm, aa) - optimum(build_kernel(1.0, ow_kernel(1.0, aa, mm))[0])).max()
    for mm in (4, 7, 12) for aa in (0.2, 0.6, 0.9)))
res["checks"]["dxstar_closed_form_err"] = float(max(
    np.abs(dxstar_ow(mm, aa) - (xstar_ow(mm, aa + 1e-6) - xstar_ow(mm, aa - 1e-6)) / 2e-6).max()
    for mm in (4, 7, 12) for aa in (0.2, 0.6, 0.9)))
print("checks", res["checks"], flush=True)

# ---- Theorem B constants, TANGENT-FUNCTIONAL version (sharper; used in the note) ----------------
res["thmB_tangent"] = []
for (m, lam, sig_tau, a_c, ell, nu) in [(10, 1.0, 1.0, 0.7, 0.2, 0.25), (10, 1.0, 1.0, 0.7, 0.1, 0.1),
                                       (10, 1.0, 1.0, 0.7, 0.4, 0.25), (20, 1.0, 1.0, 0.7, 0.2, 0.25),
                                       (10, 1.0, 1.0, 0.5, 0.2, 0.25), (10, 1.0, 1.0, 0.85, 0.1, 0.25)]:
    row = lb_tangent(m, lam, sig_tau, a_c, ell, nu)
    row["LB_at_K"] = {str(K): float(LB_solve(K, row["c_Rprime"], row["beta"], row["B_coef"], row["J_prior"]))
                      for K in (1e2, 1e3, 1e4, 1e5, 1e7, 1e9)}
    row["LB_asymptotic_form_slope_times_lnK_minus_ln(J/beta)"] = None
    res["thmB_tangent"].append(row)
    print("TANGENT m", m, "a_c", a_c, "ell", ell, "nu", nu, "slope_LB", round(row["slope_LB"], 4),
          "c_sharp", round(row["c_sharp_at_center"], 4), "ratio", round(row["ratio_slopeLB_over_csharp"], 3),
          "LB(1e3)", round(row["LB_at_K"]["1000.0"], 4), "LB(1e5)", round(row["LB_at_K"]["100000.0"], 4),
          "LB(1e9)", round(row["LB_at_K"]["1000000000.0"], 3), flush=True)

# ---- Theorem B constants -------------------------------------------------------------------
for (m, lam, sig_tau, a1, a2) in [(10, 1.0, 1.0, 0.5, 0.9), (10, 1.0, 1.0, 0.6, 0.8), (20, 1.0, 1.0, 0.5, 0.9),
                                 (10, 1.0, 0.1, 0.5, 0.9), (10, 1.0, 0.02, 0.5, 0.9)]:
    X0 = 1.0
    ell = a2 - a1
    Jp = 4 * np.pi ** 2 / ell ** 2
    c0 = X0 * (m - 2) / (2 + (m - 2) * (1 - a1)) ** 2
    mu_min = lam * (1 - a2) / (1 + a2)              # symbol infimum of lam*KMS(a) for a<=a2 (rigorous eigenvalue lower bound)
    grid = np.linspace(a1, a2, 2001)
    Ibar = max(float(np.sum((dB_matrix(m, lam, a) @ xstar_ow(m, a, X0)) ** 2)) for a in grid) / sig_tau ** 2
    lam_B = max(float(np.linalg.norm(dB_matrix(m, lam, a), 2) ** 2) for a in grid)
    nu = 1.0
    beta = (1 + nu) * Ibar
    Bc = (1 + 1 / nu) * lam_B * (2 / mu_min) / sig_tau ** 2
    c_R = mu_min * c0 ** 2 / 4
    # sharp heuristic constants (per unit ln K), maximised over the interval (worst-case a)
    csharp = []
    for a in grid[::100]:
        Gam = lam * a ** np.abs(np.subtract.outer(np.arange(m), np.arange(m)))
        dx = dxstar_ow(m, a, X0)
        I1 = float(np.sum((dB_matrix(m, lam, a) @ xstar_ow(m, a, X0)) ** 2)) / sig_tau ** 2
        csharp.append(0.5 * dx @ Gam @ dx / I1)
    row = dict(m=m, lam=lam, sig_tau=sig_tau, a1=a1, a2=a2, ell=ell, J_prior=Jp, c0=c0, mu_min=mu_min,
               I_star_bar=Ibar, lambda_B=lam_B, beta=beta, B_coef=Bc, c_R=c_R,
               lb_slope_c_R_over_2beta=c_R / (2 * beta), sharp_heuristic_slope_range=[float(min(csharp)), float(max(csharp))])
    row["LB_at_K"] = {str(K): float(LB_solve(K, c_R, beta, Bc, Jp)) for K in (10, 1e3, 1e5, 1e7, 1e9, 1e12)}
    # smallest K at which the rigorous LB exceeds 1 (one unit of X0*... cost)
    Ks = np.logspace(1, 30, 300)
    firsts = [K for K in Ks if LB_solve(K, c_R, beta, Bc, Jp) > 1.0]
    row["K_first_LB_exceeds_1"] = float(firsts[0]) if firsts else None
    res["thmB"].append(row)
    print("m", m, "sig_tau", sig_tau, "a in", (a1, a2), "c_R/(2beta)", c_R / (2 * beta),
          "sharp slope", row["sharp_heuristic_slope_range"], "LB(1e5)", row["LB_at_K"]["100000.0"],
          "LB(1e9)", row["LB_at_K"]["1000000000.0"], "K_first>1", row["K_first_LB_exceeds_1"], flush=True)

# ---- constant chain -----------------------------------------------------------------------
worst_ratio = 0.0
for m in (6, 10, 20, 40):
    for a in (0.3, 0.5, 0.7, 0.8, 0.9, 0.95):
        lam, sig_tau = 1.0, 1.0
        Gam = lam * a ** np.abs(np.subtract.outer(np.arange(m), np.arange(m)))
        ex = exact_sgd_regret(Gam, sig_tau, np.ones(m) / m, 2)
        dx = dxstar_ow(m, a); I1 = float(np.sum((dB_matrix(m, lam, a) @ xstar_ow(m, a)) ** 2)) / sig_tau ** 2
        cs = 0.5 * dx @ Gam @ dx / I1
        row = dict(m=m, a=a, c_sharp_param=float(cs), half_trHinvS=ex["half_trHinvS"], c_asym_SGD=ex["c_asym"],
                   kappa=ex["Lam"] / ex["mu"])
        row["param_le_nonparam_avg"] = bool(cs <= ex["half_trHinvS"])
        row["nonparam_avg_le_SGD"] = bool(ex["half_trHinvS"] <= ex["c_asym"] + 1e-12)
        row["ratio_SGD_over_param"] = ex["c_asym"] / cs
        res["chain"].append(row)
        print(m, a, "c_sharp", round(cs, 3), "1/2trHinvS", round(ex["half_trHinvS"], 3), "SGD", round(ex["c_asym"], 3),
              row["param_le_nonparam_avg"], row["nonparam_avg_le_SGD"], "ratio", round(row["ratio_SGD_over_param"], 1), flush=True)
res["chain_all_ok"] = all(r["param_le_nonparam_avg"] and r["nonparam_avg_le_SGD"] for r in res["chain"])
print("chain_all_ok", res["chain_all_ok"])
json.dump(res, open(os.path.join(OUT, "p26_exp3a_constants.json"), "w"), indent=1)
