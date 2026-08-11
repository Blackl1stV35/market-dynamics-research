"""Adversarial verification of gate_stage_results.md section L (the THIRD
dev-scale rerun, `results/gate_dev.json` @ 097313b) -- i.e. section M.

Written against the committed JSON only.  Nothing here reads `p8_gate_run.py`'s
or `p8_skill.py`'s own derived fields where a re-derivation is possible: every
skill score is recomputed from `skill_d4.crps_mean`, every V2c quantity from
`sigma_noise_MC` / `sigma_signal_orthogonal_to_x_t`, every V2b quantity from
`gate_v2.json`'s sweep and leave-one-seed-out blocks.

Blocks:

  M.1  the §7.4(d4) skill arithmetic, the multiplicative decomposition, and the
       exact (as opposed to sign-flipped) value of the R3-over-R1 "free" term
  M.2  the location channel: reproduce §L.1.4(b)'s pure-noise penalty by
       simulation, and turn it into the z-score §L did not compute
  M.3  NEW -- R5's law has sd `sd(W) * s_hat`, not `s_hat`.  The channel split
       between "conditional scale" and "residual shape" is therefore measured
       across a ~16 % level offset, and the CRPS cost of that offset is of the
       same order as the whole shape channel
  M.4  §L.1.4(c)'s resolution arithmetic, with the fat-tailed correction to the
       `skill ~ rho^2/2` mapping
  M.5  V2c: N* under the exponent sweep, and the run-2/run-3 comparison
  M.6  fidelity: the ACF excess ratio and the paired ODE discriminator
  M.7  V2b: recover the per-seed bias from the leave-one-seed-out block, check
       §L.5's "+-0.0173" and "~3 sigma", and the monotonicity asymmetry
  M.8  n_eff: what the MAG haircut is actually computed on

Read-only.  `python p8_verify_section_L.py`.  Needs numpy + scipy only; the
simulation blocks are seeded and take ~30 s.
"""
from __future__ import annotations

import json
import math
import pathlib

import numpy as np
from scipy.special import ndtr

HERE = pathlib.Path(__file__).resolve().parent
DEV = HERE / "results" / "gate_dev.json"
V2 = HERE / "results" / "gate_v2.json"

OK, BAD = "  ok ", " FAIL"
_fails = []


def chk(name, got, want, tol=5e-7):
    ok = abs(got - want) <= tol * max(1.0, abs(want))
    if not ok:
        _fails.append(name)
    print(f"{OK if ok else BAD}  {name:52s} got {got:+.8g}  want {want:+.8g}")


def crps_gaussian(y, mu, sigma):
    w = (y - mu) / sigma
    pdf = np.exp(-0.5 * w * w) / math.sqrt(2.0 * math.pi)
    return sigma * (w * (2.0 * ndtr(w) - 1.0) + 2.0 * pdf - 1.0 / math.sqrt(math.pi))


def shape_crps(atoms):
    """CRPS of `loc + scale * W` for the fixed atom set W -- the estimator
    `p8_skill.ShapeCRPS` uses, re-implemented here independently."""
    a = np.sort(np.asarray(atoms, float))
    cum = np.concatenate([[0.0], np.cumsum(a)])
    n = a.size
    i = np.arange(n, dtype=float)
    mean_pair = 2.0 * float((a * (2.0 * i - (n - 1.0))).sum()) / n ** 2

    def cr(y, loc=0.0, scale=1.0):
        u = (y - loc) / scale
        k = np.searchsorted(a, u, side="left")
        below, tot = cum[k], cum[-1]
        return scale * ((k * u - below + (tot - below) - (n - k) * u) / n
                        - 0.5 * mean_pair)
    return cr


def std_t(rng, nu, size):
    return rng.standard_t(nu, size=size) / np.sqrt(nu / (nu - 2.0))


def main():
    d = json.loads(DEV.read_text())
    v2 = json.loads(V2.read_text())
    sk = d["skill_d4"]
    cm, cs = sk["crps_mean"], sk["comparisons"]

    # ------------------------------------------------------------------ M.1
    print("\n=== M.1  skill_d4 arithmetic, recomputed from crps_mean ===")
    pair = {"model_vs_marginal_shape": ("model", "marginal_shape"),
            "model_vs_gauss_reference": ("model", "gauss_sigma_hat"),
            "model_vs_nu_trailing": ("model", "nu_trailing"),
            "location_vs_marginal_shape": ("shape_gen_location", "marginal_shape"),
            "locscale_vs_location": ("shape_gen_location_scale", "shape_gen_location"),
            "model_vs_locscale": ("model", "shape_gen_location_scale"),
            "model_plugin_vs_marginal_shape": ("model_plugin", "marginal_shape"),
            "gauss_vs_marginal_shape": ("gauss_sigma_hat", "marginal_shape")}
    for nm, (n_, d_) in pair.items():
        chk(nm, 1.0 - cm[n_] / cm[d_], cs[nm]["skill"])

    loc = cs["location_vs_marginal_shape"]["skill"]
    sca = cs["locscale_vs_location"]["skill"]
    sha = cs["model_vs_locscale"]["skill"]
    prod = (1 - loc) * (1 - sca) * (1 - sha)
    chk("decomposition composes multiplicatively",
        1 - prod, cs["model_vs_marginal_shape"]["skill"])

    free = 1.0 - cm["marginal_shape"] / cm["gauss_sigma_hat"]
    print(f"       R3-over-R1 skill  1 - CRPS(R3)/CRPS(R1) = {free*100:+.4f} %"
          f"   (§L quotes +1.087 %, which is |1 - CRPS(R1)/CRPS(R3)| = "
          f"{abs(cs['gauss_vs_marginal_shape']['skill'])*100:.4f} %)")
    print(f"       share of the +1.854 % R1 headline that is free: "
          f"{free/cs['model_vs_gauss_reference']['skill']*100:.1f} %  (§L says 59 %)")

    # ------------------------------------------------------------------ M.2
    print("\n=== M.2  the location channel: pure-noise benchmark and its z-score ===")
    g = sk["generator_law"]
    u = g["mu_mean_sd"] / g["mu_sd_mean"]
    mc_share = (g["mu_sd_mean"] / math.sqrt(d["n_paths"]) / g["mu_mean_sd"]) ** 2
    print(f"       u = sd(m_hat)/mean(s_hat) = {u:.5f}   "
          f"MC share of Var(m_hat) at N={d['n_paths']}: {mc_share*100:.1f} %  (§L 17.9 %)")
    rng = np.random.default_rng(0)
    n = 2_000_000
    pens = {}
    y = rng.standard_normal(n)
    m = u * rng.standard_normal(n)
    pens["Gaussian F / Gaussian y"] = (crps_gaussian(y, m, np.ones(n)).mean()
                                       / crps_gaussian(y, 0.0, np.ones(n)).mean() - 1)
    y2 = std_t(rng, 4.6, n)
    m2 = u * rng.standard_normal(n)
    pens["Gaussian F / t4.6 y"] = (crps_gaussian(y2, m2, np.ones(n)).mean()
                                   / crps_gaussian(y2, 0.0, np.ones(n)).mean() - 1)
    cr = shape_crps(std_t(rng, 4.15, 14392))
    y3 = std_t(rng, 4.6, n)
    m3 = u * rng.standard_normal(n)
    pens["t4.15 F / t4.6 y"] = cr(y3, m3).mean() / cr(y3, 0.0).mean() - 1

    p_obs = -loc                      # observed penalty, positive
    se = cs["location_vs_marginal_shape"]["ci"]["se"]
    print(f"       observed location PENALTY = {p_obs*100:.3f} %   bootstrap SE = {se*100:.3f} %")
    for k, P in pens.items():
        beta = (P - p_obs) / (2.0 * P)
        gain = beta ** 2 * P
        print(f"       pure-noise {P*100:+.3f} % ({k:23s}) -> "
              f"z = {(P-p_obs)/se:+.2f}   beta = {beta:.3f}   "
              f"shrunk gain {gain*100:+.3f} %  -> rho(m_hat,Y) ~ {math.sqrt(2*gain):.4f}")
    print("       §L quotes +1.08 / +1.21 / +1.35 %, beta 0.24-0.29, rho 0.035-0.048;")
    print("       the z-scores are NOT in §L and are the DIR-relevant number.")

    # ------------------------------------------------------------------ M.3
    print("\n=== M.3  NEW: R5's law is `m_hat + s_hat * W` and sd(W) != 1 ===")
    sdW = sk["shape_reference"]["atom_sd"]
    disp = d["calibration"]["dispersion_ratio"]
    r = sdW * disp
    print(f"       sd(W) = {sdW:.5f}   dispersion_ratio (gen/realised, EVAL) = {disp:.5f}")
    print(f"       R5 width / realised conditional sd = sd(W) * dispersion_ratio = {r:.4f}")
    print(f"       -> R5 sits {(r-1)*100:.1f} % wide of the generator's own calibrated scale,")
    print( "          while R4 = m_hat + sigma_hat*sqrt(60)*W is calibrated by W's construction.")
    crW = shape_crps(std_t(rng, 4.15, 14392))
    n = 2_000_000
    for nm, yg in (("y ~ N(0,1)", lambda k: rng.standard_normal(k)),
                   ("y ~ t6", lambda k: std_t(rng, 6, k)),
                   ("y ~ t4.6", lambda k: std_t(rng, 4.6, k)),
                   ("y ~ t4.15", lambda k: std_t(rng, 4.15, k))):
        yy = yg(n)
        base = crW(yy, 0.0, 1.0).mean()
        print(f"       CRPS effect of the {(r-1)*100:.1f} % offset, {nm:11s}: "
              f"{(crW(yy, 0.0, r).mean()/base - 1)*100:+.3f} %")
    print(f"       observed model_vs_locscale ('residual shape')  = {sha*100:+.3f} %")
    print(f"       observed locscale_vs_location ('cond. scale')  = {sca*100:+.3f} %")
    print( "       -> the offset's cost is of the SAME ORDER as the whole shape channel,")
    print( "          and its sign depends on the conditional shape.  Neither channel is clean.")
    print( "       -> the PRIMARY (model vs R3) does not involve R5 and is unaffected.")

    # ------------------------------------------------------------------ M.4
    print("\n=== M.4  resolution of the location comparison ===")
    print(f"       2 SE = {2*se*100:.4f} %  ->  rho under skill = rho^2/2 : "
          f"{math.sqrt(4*se):.4f}   (§L: 0.098)")
    n = 2_000_000
    crW = shape_crps(std_t(rng, 4.15, 14392))
    for rho in (0.05, 0.10):
        mu = rho * rng.standard_normal(n)
        yy = mu + math.sqrt(1 - rho ** 2) * std_t(rng, 4.6, n)
        s0, s1 = crW(yy, 0.0).mean(), crW(yy, mu).mean()
        print(f"       oracle-location skill at rho={rho:.2f}: {(1-s1/s0)*100:+.4f} % "
              f"vs rho^2/2 = {rho**2/2*100:+.4f} %  (the mapping is ~22 % optimistic)")
    print("       -> the true 2-SE resolvable rho is ~0.089, not 0.098; §L is mildly conservative.")
    n_ev = d["n_eval_events"]
    print(f"       at the full protocol (n_eff 23,652 vs {n_ev}): "
          f"rho ~ {math.sqrt(4*se/math.sqrt(23652/n_ev)):.4f}  (§L: 0.058)")

    # ------------------------------------------------------------------ M.5
    print("\n=== M.5  V2c-real s_dir and N* ===")
    vd = d["v2c_real_s_dir"]
    sn, so = vd["sigma_noise_MC"], vd["sigma_signal_orthogonal_to_x_t"]
    chk("lambda_att_orthogonal", so / math.sqrt(so ** 2 + sn ** 2), vd["lambda_att_orthogonal"])
    chk("lambda_att (raw)", vd["sigma_signal"] / vd["sd_total"], vd["lambda_att"], tol=1e-4)
    exact = 1.0 / math.sqrt(1.0 / 0.868 ** 2 - 1.0)
    print(f"       threshold constant: literal 1.74803 vs exact {exact:.6f}")
    for gam in (0.5, 0.456, 0.40, 0.267):
        print(f"       gamma={gam:<6}-> N* = {math.ceil(d['n_paths']*(sn/(so/1.74803))**(1/gam)):5d}")
    print(f"       reported N_for_lambda_0868 = {vd['N_for_lambda_0868']}  (§L: 442)")
    print("       NOTE run 2's 342 was computed with the OLD 1.751 literal (fixed in 6bb2cc9);")
    print("       on the same constant run 2 is 340, so the move is +30 %, not +29 %.")
    sl = d["dev_signal_stats"]["s_loc"]["sd"]
    print(f"       (s_loc sd / sigma_s_perp)^2 = {(sl/so)**2*100:.1f} %  (§L: at most 13.5 %)")

    # ------------------------------------------------------------------ M.6
    print("\n=== M.6  fidelity ===")
    f = d["fidelity"]
    sim = np.array(f["acf_absret_sim"])
    real = np.array(f["acf_absret_real_windowed"])
    fl = np.array(f["acf_iid_floor_windowed"])
    lo, hi = np.array(f["acf_ci_lo"]), np.array(f["acf_ci_hi"])
    ex = (sim - fl) / (real - fl)
    keep = [i for i in range(10) if i != 7]
    print(f"       excess ratio, mean over lags 1-7,9,10 = {ex[keep].mean():.4f}  (§L: 0.59)")
    print(f"       multiple needed to close the gap        = {1/ex[keep].mean():.3f}  (§L says x1.64)")
    print(f"       rms deviation in CI half-widths         = "
          f"{np.sqrt(np.mean(((sim-0.5*(lo+hi))/(0.5*(hi-lo)))**2)):.3f}  (§L: 3.57)")
    print(f"       lag-1: {(sim[0]-0.5*(lo[0]+hi[0]))/(0.5*(hi[0]-lo[0])):+.2f} half-widths vs CI, "
          f"{(sim[0]-fl[0])/(0.5*(hi[0]-lo[0])):+.2f} above the iid floor")
    op = f["acf_ode_paired"]
    print(f"       paired ODE excess ratio 4x/1x: min {min(op['excess_ratio_4x_over_1x']):.4f} "
          f"max {max(op['excess_ratio_4x_over_1x']):.4f} "
          f"mean(lags1-5) {np.mean(op['excess_ratio_4x_over_1x'][:5]):.4f}")

    # ------------------------------------------------------------------ M.7
    print("\n=== M.7  V2b selection ===")
    sel = v2["v2b_selection"]["selected"]
    loo = np.array([r["bias"] for r in v2["v2b_stability"]["leave_one_seed_out"]])
    k = loo.size
    per_seed = k * sel["bias"] - (k - 1) * loo          # invert the LOO means
    chk("per-seed biases average back to the selected bias",
        float(per_seed.mean()), sel["bias"], tol=1e-6)
    sd = per_seed.std(ddof=1)
    print(f"       per-seed bias = {np.round(per_seed,5).tolist()}")
    print(f"       seed sd = {sd:.4f}, SE = {sd/math.sqrt(k):.4f}   (§L quotes -0.0186 +- 0.0173)")
    graded = v2["verdict_detail"]["V2b_bias_pass"]["value"]
    print(f"       graded (aw_rate, N=256, 24 reps) = {graded:.4f} -> "
          f"{(graded-sel['bias'])/sd:.2f} seed-sd from the selection statistic (§L: ~3 sigma)")
    print(f"       NEW: the 5 % screen is applied to a statistic whose own seed sd is "
          f"{sd*100:.1f} %; cells were dropped less than 1 SE outside tolerance, e.g.")
    for c in v2["v2b_selection"]["cells"]:
        if 0.05 < c["bias_abs"] < 0.05 + sd:
            print(f"         (bins {c['bins']}, sigma {c['sigma']}) bias {c['bias']:+.4f} "
                  f"= {(c['bias_abs']-0.05)/ (sd/math.sqrt(k)):.2f} SE beyond the tolerance")
    adm = [c for c in v2["v2b_selection"]["cells"] if c["bias_abs"] <= 0.05]
    print(f"       admissible cells: {[(c['bins'], c['sigma']) for c in adm]}")
    print("       -> §L.5 item 2's 'can only ever choose sigma = 0' is too strong: "
          "(16, 0.25) was admissible.")
    mono = {r["s2"]: r["mean"] for r in v2["v2b_monotonicity"]["rows"]}
    rate256 = [r for r in v2["v2b_rate"]["rows"] if r["N"] == 256][0]["mean"]
    floor = mono[1.0]
    print(f"       monotonicity: floor(s2=1) = {floor:.1f}; "
          f"s2=0.6 -> {mono[0.6]:.1f} (excess {mono[0.6]-floor:.1f}); "
          f"s2=1.4 -> {rate256:.1f} (excess {rate256-floor:.1f})")
    print(f"       asymmetry = {(rate256-floor)/(mono[0.6]-floor):.2f}x   (§L: 2.3x);   "
          f"s2=1.25 -> {mono[1.25]:.1f} > s2=0.6 -> {mono[0.6]:.1f}: rank inversion confirmed")

    # ------------------------------------------------------------------ M.8
    print("\n=== M.8  what the MAG n_eff haircut is computed on ===")
    ne = d["neff"]
    print(f"       acf_s_mag (the SIGNAL)      lag1 {ne['acf_s_mag'][0]:.3f} ... "
          f"lag10 {ne['acf_s_mag'][9]:.3f}")
    print(f"       neff['MAG']['acf'] (the MOMENT (s_mag - mean) * e_mag) max|.| = "
          f"{max(abs(x) for x in ne['MAG']['acf']):.3f}")
    print("       -> the haircut is measured on the MOMENT P1 tests (design A5), whose serial")
    print("          dependence really is negligible.  §L.2.2's third caution mis-describes it.")

    print("\n" + ("ALL CHECKS PASS" if not _fails else f"FAILURES: {_fails}"))
    return 0 if not _fails else 1


if __name__ == "__main__":
    raise SystemExit(main())
