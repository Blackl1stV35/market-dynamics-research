"""
Part 0 -- sanity checks on the machinery itself, before using it for anything.

(A) Verify the closed-form Omega_11 = psi(1)^2 sigma1^2 against an
    independent route (direct autocovariance summation via the discrete
    Lyapunov equation, not using psi1_closed_form at all).
(B) Verify Omega_11, Omega_12, Delta_21 against a long-simulation partial-sum
    estimator (Var(sum_{t=1}^n u_t)/n -> Omega, the textbook definition of
    long-run variance).
(C) Verify the core structural claim: two AR(k) shapes with IDENTICAL
    kappa_eff = 1 - sum(phi_j) give IDENTICAL Omega, Delta (to numerical
    precision) while their psi_h / Delta-psi_h sequences (and hence, per
    p12_genericity_check.py, their GFEVD) genuinely differ.
"""
import json
import numpy as np
from p12_lib import (ar_to_psi, psi1_closed_form, kappa_eff, ar_is_stable,
                      omega_delta_closed_form, omega_via_acf, acf_Z)

results = {}

# --- (A) closed form vs. direct ACF summation ---------------------------
cases = [
    dict(name="AR1_k0.1", phi=[0.90]),
    dict(name="AR2_k0.1_split", phi=[0.45, 0.45]),
    dict(name="AR3_k0.1_oscillating", phi=[1.20, -0.50, 0.20]),
    dict(name="AR1_k0.3", phi=[0.70]),
    dict(name="AR4_k0.05_negative_lag", phi=[1.10, -0.30, 0.10, 0.05]),
]
sigma1 = 1.3
partA = []
for c in cases:
    phi = c["phi"]
    assert ar_is_stable(phi), c["name"]
    psi1_cf = psi1_closed_form(phi)
    Omega11_cf = psi1_cf ** 2 * sigma1 ** 2
    Omega11_acf = omega_via_acf(phi, sigma1, Hmax=6000)
    rel_err = abs(Omega11_cf - Omega11_acf) / Omega11_cf
    partA.append(dict(name=c["name"], phi=phi, kappa_eff=kappa_eff(phi),
                       psi1_closed_form=psi1_cf,
                       Omega11_closed_form=Omega11_cf,
                       Omega11_via_ACF_sum=Omega11_acf,
                       rel_err=rel_err))
results["partA_closed_form_vs_ACF"] = partA
print("Part A: closed form vs. direct ACF summation")
for row in partA:
    print(f"  {row['name']:28s} kappa_eff={row['kappa_eff']:.4f}  "
          f"Omega11_cf={row['Omega11_closed_form']:.6f}  "
          f"Omega11_acf={row['Omega11_via_ACF_sum']:.6f}  rel_err={row['rel_err']:.2e}")

# --- (B) closed form vs. long-simulation partial-sum estimator ----------
rng = np.random.default_rng(12012)
sigma2 = 0.9
chi = 0.4
n_long = 4_000_000
partB = []
for c in cases[:3]:
    phi = c["phi"]
    k = len(phi)
    Sigma = np.array([[sigma1 ** 2, chi * sigma1 * sigma2],
                       [chi * sigma1 * sigma2, sigma2 ** 2]])
    L = np.linalg.cholesky(Sigma)
    eps = rng.standard_normal((n_long, 2)) @ L.T
    Z = np.zeros(n_long)
    for t in range(k, n_long):
        Z[t] = np.dot(phi, Z[t - k:t][::-1]) + eps[t, 0]
    Z = Z[2000:]
    e2 = eps[2000:, 1]
    n = len(Z)
    block = 20000
    nblocks = n // block
    Zb = Z[:nblocks * block].reshape(nblocks, block)
    e2b = e2[:nblocks * block].reshape(nblocks, block)
    per_block_11 = Zb.sum(axis=1) ** 2 / block
    per_block_12 = Zb.sum(axis=1) * e2b.sum(axis=1) / block
    Omega11_sim = per_block_11.mean()
    Omega12_sim = per_block_12.mean()
    se11 = per_block_11.std(ddof=1) / np.sqrt(nblocks)
    se12 = per_block_12.std(ddof=1) / np.sqrt(nblocks)
    cf = omega_delta_closed_form(phi, sigma1, sigma2, chi)
    z11 = (Omega11_sim - cf["Omega11"]) / se11
    z12 = (Omega12_sim - cf["Omega12"]) / se12
    row = dict(name=c["name"], phi=phi, nblocks=int(nblocks), block=block,
               Omega11_closed_form=cf["Omega11"], Omega11_sim=Omega11_sim, Omega11_se=se11, Omega11_z=z11,
               Omega12_closed_form=cf["Omega12"], Omega12_sim=Omega12_sim, Omega12_se=se12, Omega12_z=z12)
    partB.append(row)
    print(f"  sim-check {c['name']:28s} Omega11 cf={cf['Omega11']:.4f} sim={Omega11_sim:.4f}+-{se11:.4f} (z={z11:+.2f}) "
          f"| Omega12 cf={cf['Omega12']:.4f} sim={Omega12_sim:.4f}+-{se12:.4f} (z={z12:+.2f})")
results["partB_closed_form_vs_simulation"] = partB

# --- (C) shape-invariance of Omega, Delta at fixed kappa_eff -------------
shapes_kappa01 = {
    "AR1_pure":            [0.90],
    "AR2_split_even":      [0.45, 0.45],
    "AR2_front_loaded":    [0.85, 0.05],
    "AR3_oscillating":     [1.20, -0.50, 0.20],
    "AR5_spread_out":      [0.30, 0.15, 0.15, 0.15, 0.15],
    "AR4_negative_lag":    [1.10, -0.30, 0.10, 0.00],
}
partC = []
print("\nPart C: shape-invariance of Omega/Delta at fixed kappa_eff=0.10")
for name, phi in shapes_kappa01.items():
    ke = kappa_eff(phi)
    assert ar_is_stable(phi), name
    assert abs(ke - 0.10) < 1e-9, (name, ke)
    cf = omega_delta_closed_form(phi, sigma1, sigma2, chi)
    psi = ar_to_psi(phi, 30)
    partC.append(dict(name=name, phi=phi, kappa_eff=ke,
                       Omega11=cf["Omega11"], Omega12=cf["Omega12"],
                       Omega11_given_2=cf["Omega11_given_2"], Delta21=cf["Delta21"],
                       psi_first10=list(psi[:10])))
    print(f"  {name:20s} Omega11={cf['Omega11']:.6f}  Omega11.2={cf['Omega11_given_2']:.6f}  "
          f"Delta21={cf['Delta21']:.6f}  psi_h[0:6]={np.round(psi[:6],4)}")

om11 = [r["Omega11"] for r in partC]
d21 = [r["Delta21"] for r in partC]
print(f"\n  Omega11 across 5 shapes: min={min(om11):.8f} max={max(om11):.8f} "
      f"spread={ (max(om11)-min(om11))/np.mean(om11):.2e} (relative)")
print(f"  Delta21 across 5 shapes: min={min(d21):.8f} max={max(d21):.8f} "
      f"spread={ (max(d21)-min(d21))/np.mean(d21):.2e} (relative)")
results["partC_shape_invariance"] = dict(rows=partC,
    Omega11_relative_spread=(max(om11) - min(om11)) / np.mean(om11),
    Delta21_relative_spread=(max(d21) - min(d21)) / np.mean(d21))

with open("results/p12_formula_check_results.json", "w") as f:
    json.dump(results, f, indent=2, default=float)
print("\nWrote results/p12_formula_check_results.json")
