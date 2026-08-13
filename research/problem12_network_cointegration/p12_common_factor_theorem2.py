"""
Part 2 (Theorem 2) -- the minimal common-factor / proportional-dynamics
restriction under which spillover centrality DOES carry information.

General 2-variable VAR(k)-in-differences (NOT the triangular/leg-B-exogenous
design of p12_lib's Z-AR(k) machinery -- both variables have genuine own AND
cross short-run dynamics here), restricted to a RANK-1 COMMON FACTOR:

    Gamma_j = c * rho0^(j-1) * M ,     M := v w' ,     j = 1..k

i.e. every lag's short-run coefficient matrix points in the SAME fixed
direction M (a single shared propagation channel), with a FIXED, known
geometric decay profile rho0, and only the OVERALL LOADING STRENGTH c free.
This is the "single common dynamic factor" restriction the survey's own
framing names as the minimal positive case.

Claim: under this restriction, Psi(1) = (I - c*Gamma(1)*M)^{-1} and the
GFEVD spillover index are BOTH strictly monotone functions of the single
scalar c alone (for a fixed, known shape M, rho0) -- so, unlike the
unrestricted case (p12_genericity_check.py), spillover centrality now
provably bounds/tracks the asymptotic-variance-relevant object Omega
(hence, via Phillips 1991, Var(beta_hat)) through the *shared* parameter c.
"""
import json
import numpy as np
from p12_lib import (var_psi_matrices, var_psi1_closed_form, var_is_stable,
                      gfevd, make_sigma)

results = {}

v = np.array([1.0, 0.3])
w = np.array([0.6, 1.0])
M = np.outer(v, w)
rho0 = 0.85
k = 30
sigma1, sigma2, chi = 1.0, 1.0, 0.2
Sigma = make_sigma(sigma1, sigma2, chi)
H = 10

print(f"M = v w' = \n{M}\nrho0={rho0}, k={k} lags, chi={chi}")

# Find the stable range of c by search
c_max = None
for c_try in np.linspace(0.01, 3.0, 300):
    Gammas = [c_try * rho0 ** j * M for j in range(k)]
    if not var_is_stable(Gammas):
        c_max = c_try
        break
print(f"Instability first detected near c = {c_max}")

c_grid = np.linspace(0.02, 0.9 * c_max, 24)
rows = []
for c in c_grid:
    Gammas = [c * rho0 ** j * M for j in range(k)]
    assert var_is_stable(Gammas)
    Psi1 = var_psi1_closed_form(Gammas)
    Omega = Psi1 @ Sigma @ Psi1.T
    Omega11_2 = Omega[0, 0] - Omega[0, 1] ** 2 / Omega[1, 1]
    Psi_h = var_psi_matrices(Gammas, H)
    _, _, spillover = gfevd(Psi_h, Sigma, H)
    rows.append(dict(c=float(c), Omega11=float(Omega[0, 0]),
                      Omega11_given_2=float(Omega11_2),
                      spillover_pct=float(spillover)))

print(f"\n{'c':>8s} {'Omega11':>12s} {'Omega11.2':>12s} {'spillover%':>12s}")
for r in rows:
    print(f"{r['c']:8.4f} {r['Omega11']:12.4f} {r['Omega11_given_2']:12.4f} {r['spillover_pct']:12.4f}")

# monotonicity checks
om = np.array([r["Omega11_given_2"] for r in rows])
sp = np.array([r["spillover_pct"] for r in rows])
c_arr = np.array([r["c"] for r in rows])
om_mono = np.all(np.diff(om) > 0)
sp_mono = np.all(np.diff(sp) > 0)
from scipy.stats import spearmanr
rho_spear, pval = spearmanr(om, sp)
print(f"\nOmega11.2 monotone increasing in c: {om_mono}")
print(f"spillover%   monotone increasing in c: {sp_mono}")
print(f"Spearman rank correlation(spillover%, Omega11.2) across the c-grid: {rho_spear:.6f} (p={pval:.2e})")

results["theorem2_common_factor"] = dict(
    v=v.tolist(), w=w.tolist(), rho0=rho0, k=k, chi=chi, H=H, c_max_stable=float(c_max),
    rows=rows, Omega_monotone=bool(om_mono), spillover_monotone=bool(sp_mono),
    spearman_rho=float(rho_spear), spearman_p=float(pval))

with open("results/p12_common_factor_theorem2_results.json", "w") as f:
    json.dump(results, f, indent=2, default=float)
print("\nWrote results/p12_common_factor_theorem2_results.json")
