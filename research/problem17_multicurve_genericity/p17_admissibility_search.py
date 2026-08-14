"""
Part 1 -- the headline search: restricted to the CFG-admissible manifold (as
formalized and grounded in p17_cfg_derivation_check.py), does problem 12's own
genericity counterexample family survive, or does admissibility collapse it?

Two readings are run side by side, because they give genuinely different
answers (this is the note's own central finding, not assumed going in):

  READING (i) -- mu FREE (mu1, mu2 recalibrated per shape to just clear the
  margin). Per p17_cfg_derivation_check.py Part C, this is ALWAYS achievable
  (mu does not enter Omega/Delta/Psi/Sigma/GFEVD at all -- it is a pure
  location shift of the spread's own level). So admissibility is a
  constraint on CALIBRATION only, orthogonal to the short-run Gamma-shape
  axis Theorem 1 varies -- genericity survives TRIVIALLY, by construction,
  under this reading. Verified here by running the SAME shape families as
  reading (ii) but with mu recalibrated per-shape, confirming 100% admissible
  and an UNCHANGED spillover range (full genericity range recovered exactly).

  READING (ii) -- mu FIXED (calibrated once, against a single reference
  shape, then held fixed while Gamma-shape is swept). This is the genuinely
  open numerical question: does the FIXED positivity/ordering margin end up
  excluding enough of the shape space that the SURVIVING (admissible) shapes
  no longer span a real spillover range?

For each reading, two independent sweeps are run over the short-run shape
space at FIXED (kappa_eff_1, kappa_eff_2) (hence fixed Omega/Delta/Var(beta_hat)
for BOTH tenors' own Engle-Granger cointegrating vectors, per Theorem 1,
reused unchanged from p12 and re-verified per-tenor below):
  (a) p12's own 6 named shapes (AR1_pure, AR2_split_even, AR2_front_loaded,
      AR3_oscillating, AR5_spread_out, AR4_negative_lag), retargeted via
      p17_lib.retarget_shape to the two target kappa_eff values -- reusing
      problem 12's own catalogue, not a fresh pick, per this problem's task
      instructions ("reuse/extend rather than reimplement from scratch").
  (b) a broad RANDOM sweep (orders of magnitude larger than p12's own n=6
      Theorem-2 check that was later refuted by adversarial verification for
      being checked at only one point -- this problem deliberately runs a
      large sweep from the start to avoid repeating that exact mistake).
"""
import json
import numpy as np
from scipy.stats import spearmanr
import p17_lib as L

results = {}
rng = np.random.default_rng(90210)

sigma1, sigma2, sigma0 = 1.1, 0.9, 1.3
beta01, beta02 = 1.3, 1.6
chi01, chi02 = 0.30, 0.35
H_LIST = [1, 5, 10, 40]
Q_POS, Q_ORD = 3.0, 3.0

KAPPA1, KAPPA2 = 0.10, 0.14  # representative (tenor1, tenor2) persistence pair, module-level
                              # so p17_threshold_robustness_check.py can import and reuse it.

P12_SHAPES = {
    "AR1_pure":         [0.90],
    "AR2_split_even":   [0.45, 0.45],
    "AR2_front_loaded": [0.85, 0.05],
    "AR3_oscillating":  [1.20, -0.50, 0.20],
    "AR5_spread_out":   [0.30, 0.15, 0.15, 0.15, 0.15],
    "AR4_negative_lag": [1.10, -0.30, 0.10, 0.00],
}


def per_tenor_omega_delta_check(kappa1, kappa2, shapes1, shapes2):
    """Re-verify (not assume) that Theorem 1's flatness holds per-tenor in
    THIS 3-variable system: each tenor's own (Omega11, Delta21) vs the OIS leg
    must depend on its OWN shape only through its own kappa_eff, exactly as in
    p12 -- since the OIS leg's dynamics and the other tenor's shape do not
    enter tenor i's own EG-OLS-relevant pair (Z_i, eps0) at all."""
    om1 = [L.omega_delta_closed_form(p, sigma1, sigma0, chi01)["Omega11"] for p in shapes1]
    d1 = [L.omega_delta_closed_form(p, sigma1, sigma0, chi01)["Delta21"] for p in shapes1]
    om2 = [L.omega_delta_closed_form(p, sigma2, sigma0, chi02)["Omega11"] for p in shapes2]
    d2 = [L.omega_delta_closed_form(p, sigma2, sigma0, chi02)["Delta21"] for p in shapes2]
    return dict(
        tenor1_Omega11_relspread=(max(om1) - min(om1)) / np.mean(om1),
        tenor1_Delta21_relspread=(max(d1) - min(d1)) / abs(np.mean(d1)),
        tenor2_Omega11_relspread=(max(om2) - min(om2)) / np.mean(om2),
        tenor2_Delta21_relspread=(max(d2) - min(d2)) / abs(np.mean(d2)),
    )


def spillover_row(phi1, phi2, chi12):
    if not L.is_valid_corr3(chi01, chi02, chi12):
        return None
    Sigma3 = L.make_sigma3(sigma1, sigma2, sigma0, chi01, chi02, chi12)
    Hmax = max(H_LIST)
    Psi = L.multicurve_Psi_matrices(phi1, phi2, beta01, beta02, Hmax, convention="returns")
    out = {}
    for H in H_LIST:
        theta_raw, theta_norm, S = L.gfevd(Psi[:H], Sigma3, H)
        out[H] = dict(S_total=float(S),
                       spill_1_from_2=float(theta_norm[0, 1]),
                       spill_2_from_1=float(theta_norm[1, 0]),
                       spill_1_from_0=float(theta_norm[0, 2]),
                       spill_2_from_0=float(theta_norm[1, 2]))
    return out


def run_reading(label, kappa1, kappa2, mu_mode, q_pos=Q_POS, q_ord=Q_ORD, n_random=3000, tag="",
                 q_cal_pos=None, q_cal_ord=None):
    """mu_mode: 'free' (recalibrate mu per shape -> always admissible) or
    'fixed' (mu1,mu2 fixed once, from the AR1_pure reference shape, then held
    fixed across the whole sweep).

    IMPORTANT, and the reason q_cal_pos/q_cal_ord exist as SEPARATE arguments
    from q_pos/q_ord: if mu_fixed were calibrated using the SAME q as the one
    used to TEST admissibility (mu1_fixed = q*sZ1_ref, then testing pm1>=q),
    the q cancels out of the test exactly (pm1 = q*sZ1_ref/sZ(phi) >= q  <=>
    sZ(phi)<=sZ1_ref, independent of q) -- so sweeping q while ALSO
    recalibrating mu at that same q would silently test the SAME event at
    every q, not a genuine threshold-strictness sweep (caught by hand before
    being used for any claim -- see p17_threshold_robustness_check.py, which
    calibrates ONCE at q_cal_pos=q_cal_ord=3.0 and then varies q_pos/q_ord,
    the actual admissibility test threshold, independently). Default:
    q_cal_pos/q_cal_ord fall back to q_pos/q_ord (reproducing the original,
    single-threshold behavior used by the main search in this file)."""
    if q_cal_pos is None:
        q_cal_pos = q_pos
    if q_cal_ord is None:
        q_cal_ord = q_ord
    print(f"\n{'='*70}\n{label}  (kappa1={kappa1}, kappa2={kappa2}, mu_mode={mu_mode}, "
          f"q_cal=({q_cal_pos},{q_cal_ord}), q_test=({q_pos},{q_ord}))\n{'='*70}")

    phi1_ref = L.retarget_shape(np.array(P12_SHAPES["AR1_pure"]), kappa1)
    phi2_ref = L.retarget_shape(np.array(P12_SHAPES["AR1_pure"]), kappa2)
    chi12_ref = 0.40
    sZ1_ref = np.sqrt(L.gammaZ0_fast(phi1_ref, sigma1))
    sZ2_ref = np.sqrt(L.gammaZ0_fast(phi2_ref, sigma2))
    vd_ref = L.var_diff_Z_fast(phi1_ref, sigma1, phi2_ref, sigma2, chi12_ref)
    mu1_fixed = q_cal_pos * sZ1_ref
    mu2_fixed = mu1_fixed + q_cal_ord * np.sqrt(vd_ref)
    print(f"  reference shape (AR1_pure retargeted): sZ1_ref={sZ1_ref:.4f} sZ2_ref={sZ2_ref:.4f} "
          f"vd_ref={vd_ref:.4f}")
    print(f"  mu1_fixed={mu1_fixed:.4f}  mu2_fixed={mu2_fixed:.4f} (mu_mode={mu_mode}, "
          f"calibrated at q_cal_pos={q_cal_pos}, q_cal_ord={q_cal_ord})")

    named_shapes1 = {name: L.retarget_shape(np.array(phi), kappa1) for name, phi in P12_SHAPES.items()}
    named_shapes2 = {name: L.retarget_shape(np.array(phi), kappa2) for name, phi in P12_SHAPES.items()}
    for name, phi in named_shapes1.items():
        assert L.ar_is_stable(phi), (name, phi)
    for name, phi in named_shapes2.items():
        assert L.ar_is_stable(phi), (name, phi)
    omega_check = per_tenor_omega_delta_check(kappa1, kappa2, named_shapes1.values(), named_shapes2.values())
    print(f"  per-tenor Omega/Delta flatness check (relative spread across the 6 named shapes): {omega_check}")

    chi12_grid = [-0.6, -0.3, 0.0, 0.3, 0.6]
    rows = []

    def process(phi1, phi2, chi12, shape1_name, shape2_name):
        if not L.is_valid_corr3(chi01, chi02, chi12):
            return
        sv = spillover_row(phi1, phi2, chi12)
        if sv is None:
            return
        if mu_mode == "free":
            mu1_use = q_pos * np.sqrt(L.gammaZ0_fast(phi1, sigma1)) + 1e-9
            vd = L.var_diff_Z_fast(phi1, sigma1, phi2, sigma2, chi12)
            mu2_use = mu1_use + q_ord * np.sqrt(vd) + 1e-9
        else:
            mu1_use, mu2_use = mu1_fixed, mu2_fixed
        pm1 = L.positivity_margin_fast(mu1_use, phi1, sigma1)
        pm2 = L.positivity_margin_fast(mu2_use, phi2, sigma2)
        om = L.ordering_margin_fast(mu1_use, phi1, sigma1, mu2_use, phi2, sigma2, chi12)
        admissible = bool(pm1 >= q_pos - 1e-6 and pm2 >= q_pos - 1e-6 and om >= q_ord - 1e-6)
        rows.append(dict(shape1=shape1_name, shape2=shape2_name, chi12=chi12,
                          pm1=float(pm1), pm2=float(pm2), om=float(om), admissible=admissible,
                          **{f"S_H{H}": sv[H]["S_total"] for H in H_LIST},
                          **{f"spill12_H{H}": sv[H]["spill_2_from_1"] for H in H_LIST},
                          **{f"spill21_H{H}": sv[H]["spill_1_from_2"] for H in H_LIST}))

    for n1, phi1 in named_shapes1.items():
        for n2, phi2 in named_shapes2.items():
            for chi12 in chi12_grid:
                process(phi1, phi2, chi12, n1, n2)
    n_named = len(rows)

    for _ in range(n_random):
        k1 = int(rng.integers(1, 6)); k2 = int(rng.integers(1, 6))
        phi1 = L.random_shape_at_kappa(k1, kappa1, rng)
        phi2 = L.random_shape_at_kappa(k2, kappa2, rng)
        if phi1 is None or phi2 is None:
            continue
        chi12 = float(rng.uniform(-0.85, 0.85))
        process(phi1, phi2, chi12, f"rand_k{k1}", f"rand_k{k2}")
    n_total = len(rows)

    n_admissible = sum(r["admissible"] for r in rows)
    print(f"  swept {n_named} named-shape combos + {n_total-n_named} random combos = {n_total} total; "
          f"{n_admissible} admissible ({100*n_admissible/n_total:.1f}%)")

    summary = {}
    for H in H_LIST:
        allS = np.array([r[f"S_H{H}"] for r in rows])
        admS = np.array([r[f"S_H{H}"] for r in rows if r["admissible"]])
        summary[str(H)] = dict(
            full_min=float(allS.min()), full_max=float(allS.max()),
            full_range_pct_of_mean=float((allS.max() - allS.min()) / allS.mean() * 100),
            n_admissible=int(len(admS)),
            adm_min=float(admS.min()) if len(admS) else None,
            adm_max=float(admS.max()) if len(admS) else None,
            adm_range_pct_of_mean=float((admS.max() - admS.min()) / admS.mean() * 100) if len(admS) > 1 else None,
        )
        print(f"  H={H:3d}  FULL range: [{allS.min():.3f},{allS.max():.3f}] "
              f"({(allS.max()-allS.min())/allS.mean()*100:.2f}% of mean)   "
              f"ADMISSIBLE-only range (n={len(admS)}): "
              + (f"[{admS.min():.3f},{admS.max():.3f}] ({(admS.max()-admS.min())/admS.mean()*100:.2f}% of mean)"
                 if len(admS) > 1 else "insufficient admissible points"))

    return dict(kappa1=kappa1, kappa2=kappa2, mu_mode=mu_mode, mu1_fixed=float(mu1_fixed),
                mu2_fixed=float(mu2_fixed), n_named=n_named, n_total=n_total,
                n_admissible=n_admissible, omega_check=omega_check, spillover_summary=summary,
                rows=rows, rows_named_only=rows[:n_named])


def main():
    # --- run both readings at one representative (kappa1, kappa2) pair -----
    res_free = run_reading("READING (i): mu FREE (recalibrated per shape)", KAPPA1, KAPPA2, "free")
    res_fixed = run_reading("READING (ii): mu FIXED (calibrated once, held fixed)", KAPPA1, KAPPA2, "fixed")

    results["kappa1"] = KAPPA1
    results["kappa2"] = KAPPA2
    # NOTE on what gets persisted: the full `rows` list (named-shape grid + the
    # large random sweep, thousands of dicts) is dropped from the committed JSON
    # here to keep the file a reasonable size -- it is fully, deterministically
    # reproducible by re-running this script (fixed rng seed 90210) per the
    # Reproduction section of the note. Only the named-shape rows (180, reused
    # from p12's own catalogue -- needed to cite the concrete counterexample pair
    # by name) and the summary statistics are kept.
    results["reading_free"] = {k: v for k, v in res_free.items() if k != "rows"}
    results["reading_fixed"] = {k: v for k, v in res_fixed.items() if k != "rows"}

    # --- secondary check: across DIFFERENT kappa pairs (Omega now varies too), -
    # does spillover among the ADMISSIBLE (mu-fixed) subset correlate with Omega? --
    # (the p12-Section-5-style "shared regime" question, but now under admissibility)
    print(f"\n{'='*70}\nSecondary check: across DIFFERENT (kappa1,kappa2) pairs, does admissible-subset\n"
          f"spillover correlate with Omega (worse precision)?\n{'='*70}")
    kappa_pairs = [(0.05, 0.06), (0.08, 0.10), (0.10, 0.14), (0.15, 0.18), (0.22, 0.28), (0.30, 0.32)]
    cross_kappa_rows = []
    for k1, k2 in kappa_pairs:
        r = run_reading(f"cross-kappa mu-fixed sweep k1={k1} k2={k2}", k1, k2, "fixed",
                         n_random=800, tag=f"k{k1}_{k2}")
        om1 = L.omega_delta_closed_form(L.retarget_shape(np.array(P12_SHAPES["AR1_pure"]), k1),
                                         sigma1, sigma0, chi01)["Omega11"]
        om2 = L.omega_delta_closed_form(L.retarget_shape(np.array(P12_SHAPES["AR1_pure"]), k2),
                                         sigma2, sigma0, chi02)["Omega11"]
        admS10 = [row["S_H10"] for row in r["rows"] if row["admissible"]]
        cross_kappa_rows.append(dict(kappa1=k1, kappa2=k2, Omega1=om1, Omega2=om2,
                                      n_admissible=len(admS10),
                                      mean_admissible_S_H10=float(np.mean(admS10)) if admS10 else None,
                                      median_admissible_S_H10=float(np.median(admS10)) if admS10 else None))
    results["cross_kappa_sweep"] = cross_kappa_rows

    om1s = [r["Omega1"] for r in cross_kappa_rows if r["mean_admissible_S_H10"] is not None]
    means = [r["mean_admissible_S_H10"] for r in cross_kappa_rows if r["mean_admissible_S_H10"] is not None]
    if len(om1s) >= 3:
        rho, p = spearmanr(om1s, means)
        print(f"\n  Spearman(Omega1, mean admissible-subset S(H=10)) across {len(om1s)} kappa-pairs: "
              f"rho={rho:.4f} (p={p:.4f})")
        results["cross_kappa_spearman_rho"] = float(rho)
        results["cross_kappa_spearman_p"] = float(p)

    with open("results/p17_admissibility_search_results.json", "w") as f:
        json.dump(results, f, indent=2, default=float)
    print("\nWrote results/p17_admissibility_search_results.json")


if __name__ == "__main__":
    main()
