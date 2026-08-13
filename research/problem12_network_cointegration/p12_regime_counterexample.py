"""
Part 3 (adversarial self-refutation attempt) -- the strongest case FOR
"spillover carries real information", as the task demands: a single latent
"connectedness regime" r simultaneously drives (i) the strength of the
extra short-run propagation lags (the survey's "Gamma", what a spillover
network is built from) and (ii) -- MECHANICALLY, not by a separate
assumption -- the aggregate persistence kappa_eff = 1 - sum(phi_j), because
in a scalar cointegrating-residual AR(k) any extra short-run feedback of
ANY kind adds to the total feedback the mean-reversion speed feels. This is
the natural realisation, in this note's model, of "a shared shock drives
both short-run and long-run dynamics."

Design: phi_1 = phi1_base (fixed, a weak baseline adjustment speed) plus
extra lags phi_2..phi_5 = r * gamma0 * shape_j, shape fixed, r the single
free "regime strength" scalar. As r increases, kappa_eff falls (worse
precision) AND the GFEVD spillover index rises (more short-run energy) --
by construction both track the same r, so they SHOULD correlate.

The honest question: how much does this correlation survive once the
shared regime does not pin the short-run SHAPE exactly -- i.e. once real
extra-lag heterogeneity (independent of r) is layered on top, only the
*aggregate* extra-lag strength being r-linked? This directly tests how much
of "spillover is informative" requires the *exact* coupling from Theorem 2
versus degrading toward Theorem 1's genericity as soon as any independent
shape freedom is reintroduced.
"""
import json
import numpy as np
from p12_lib import (ar_to_psi, kappa_eff, ar_is_stable, omega_delta_closed_form,
                      triangular_Psi_matrices, gfevd, make_sigma)
from scipy.stats import spearmanr

results = {}
sigma1, sigma2, chi = 1.3, 0.9, 0.4
beta0 = 1.7
Sigma = make_sigma(sigma1, sigma2, chi)
H = 10
phi1_base = 0.30
shape = np.array([0.50, 0.30, 0.15, 0.05])   # fixed extra-lag decay profile, sums to 1
gamma0 = 0.60                                 # max extra-lag mass at r=1

rng = np.random.default_rng(20260813)


def build_phi(r, shape_noise_sd=0.0, rng=None):
    s = shape.copy()
    if shape_noise_sd > 0:
        s = s + rng.normal(0, shape_noise_sd, size=len(s))
        s = np.clip(s, 1e-6, None)
        s = s / s.sum() * shape.sum()   # renormalise so the AGGREGATE extra strength is exactly r*gamma0
    return np.concatenate([[phi1_base], r * gamma0 * s])


# --- exact coupling: shape fixed, only r varies --------------------------
r_grid = np.linspace(0.0, 0.98, 25)
rows = []
for r in r_grid:
    phi = build_phi(r)
    if not ar_is_stable(phi):
        continue
    ke = kappa_eff(phi)
    cf = omega_delta_closed_form(phi, sigma1, sigma2, chi)
    Psi_ret = triangular_Psi_matrices(phi, beta0, H, convention="returns")
    _, _, spillover = gfevd(Psi_ret, Sigma, H)
    rows.append(dict(r=float(r), kappa_eff=float(ke), Omega11=float(cf["Omega11"]),
                      spillover_pct=float(spillover)))

om = np.array([x["Omega11"] for x in rows])
sp = np.array([x["spillover_pct"] for x in rows])
rho_exact, p_exact = spearmanr(om, sp)
print("Exact regime coupling (shape fixed, only r varies):")
print(f"  {'r':>6s} {'kappa_eff':>10s} {'Omega11':>10s} {'spillover%':>11s}")
for x in rows[::4]:
    print(f"  {x['r']:6.3f} {x['kappa_eff']:10.4f} {x['Omega11']:10.4f} {x['spillover_pct']:11.4f}")
print(f"  Spearman rho(Omega11, spillover%) = {rho_exact:.4f}  (p={p_exact:.2e}), n={len(rows)}")
results["exact_coupling"] = dict(rows=rows, spearman_rho=float(rho_exact), spearman_p=float(p_exact))

# --- degraded coupling: add independent shape noise on top of r ----------
print("\nDegraded coupling: shape noise sd swept, aggregate extra-lag strength still r*gamma0 exactly")
degrade_rows = []
for noise_sd in [0.0, 0.02, 0.05, 0.10, 0.20, 0.40, 0.80]:
    oms, sps = [], []
    for r in np.linspace(0.05, 0.95, 40):
        phi = build_phi(r, shape_noise_sd=noise_sd, rng=rng)
        if not ar_is_stable(phi):
            continue
        cf = omega_delta_closed_form(phi, sigma1, sigma2, chi)
        Psi_ret = triangular_Psi_matrices(phi, beta0, H, convention="returns")
        _, _, spillover = gfevd(Psi_ret, Sigma, H)
        oms.append(cf["Omega11"])
        sps.append(spillover)
    rho, p = spearmanr(oms, sps)
    degrade_rows.append(dict(noise_sd=noise_sd, n=len(oms), spearman_rho=float(rho), spearman_p=float(p)))
    print(f"  shape_noise_sd={noise_sd:5.2f}  n={len(oms):3d}  Spearman rho(Omega11, spillover%) = {rho:+.4f}  (p={p:.2e})")
results["degraded_coupling"] = degrade_rows

with open("results/p12_regime_counterexample_results.json", "w") as f:
    json.dump(results, f, indent=2, default=float)
print("\nWrote results/p12_regime_counterexample_results.json")
