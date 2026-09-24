"""Emit the markdown tables quoted in the problem-24 note directly from results/*.json (no hand transcription)."""
import json
import numpy as np


def L(f):
    return json.load(open("results/" + f))


out = []

# Exp 1
e1 = L("p24_exp1_baseline_replication.json")
out.append("### Exp1 (constant alpha2=0.55, T=1500, sigma_e=2, 8 seeds)\n")
out.append("| d | median abs err alpha2 | err*log d | idiosyncratic-noise bias log(1+s^2/d^a2)/log d (analytic) | d^gamma/T (gamma=0.9) |\n|---|---|---|---|---|")
for r, p in zip(e1["rows"], e1["err2_times_logd"]):
    d = r["d"]
    nb = np.log(1 + 4.0 / d ** 0.55) / np.log(d)
    out.append(f"| {d} | {r['median_abs_err_alpha2']:.4f} | {p:.3f} | {nb:.4f} | {d ** 0.9 / r['T']:.2f} |")

# Exp 2 + analysis 1
a1 = L("p24_analysis1_first_principles.json")
out.append("\n### Exp2 vs first-principles prediction (linear ramp 0.55->0.70, d=3000, T=20000, u0=0.5, 8 seeds)\n")
out.append("| h | T_eff | observed median abs err | first-principles predicted | smoothing part of bias | idiosyncratic-noise part of bias | sampling sd |\n|---|---|---|---|---|---|---|")
for r in a1["exp2"]:
    out.append(f"| {r['h']} | {r['T_eff']} | {r['obs_median_abs_err']:.5f} | {r['pred_median_abs_err']:.5f} | {r['bias_smoothing_part']:.5f} | {r['bias_idiosyncratic_noise_part']:.5f} | {r['sampling_sd']:.5f} |")
out.append(f"\nsummary: {a1['exp2_summary']}; analytic smoothing-bias log-log slope in h = {a1['analytic_smoothing_slope_in_h']:.4f}")
e2 = L("p24_exp2_smooth_drift_bandwidth_sweep.json")
out.append(f"\nbest local h = {e2['best_h']} (median abs err {e2['best_h_median_abs_err']:.5f}); matched-global benchmark at the same T_eff: {e2['matched_global_benchmark']}")

# Exp 3
out.append("\n### Exp3 (step 0.55 -> 0.85 at u=0.5, d=3000, T=20000, 8 seeds): observed median estimate vs first-principles\n")
out.append("| location | h | observed median alphahat2 | first-principles |\n|---|---|---|---|")
for r in a1["exp3_away"]:
    out.append(f"| u0=0.25 (away) | {r['h']} | {r['obs_median_est']:.4f} | {r['pred_est']:.4f} |")
for r in a1["exp3_jump"]:
    out.append(f"| u0=0.5 (at jump) | {r['h']} | {r['obs_median_est']:.4f} | {r['pred_est']:.4f} |")

# Exp 5
e5 = L("p24_exp5_adversarial_logd_bias_check.json")
out.append("\n### Exp5 (fixed h=0.45, ramp 0.50->0.80, sigma_e=0.5, T=6000, 10 seeds): bias vs d\n")
out.append("| d | log d | observed mean signed err (se) | first-principles total | closed form (1/th)log(sinh x/x) | quadratic th*s^2h^2/6 | original WRONG claim s^2h^2/6 (+noise part) |\n|---|---|---|---|---|---|---|")
for r in e5["rows"]:
    out.append(f"| {r['d']} | {r['log_d']:.3f} | {r['mean_signed_err']:.5f} ({r['se_of_mean']:.5f}) | {r['pred_first_principles_total']:.5f} | {r['pred_smoothing_closed_form_(1/theta)log(sinh x/x)']:.5f} | {r['pred_smoothing_quadratic_corrected_(logd*s^2h^2/6)']:.5f} | {r['pred_total_if_original_claim_were_true']:.5f} |")
out.append(f"\nlinear fit of observed mean signed error on log d: {e5['linear_fit_mean_signed_err_vs_logd']}")

# Exp 6
e6 = L("p24_exp6_asymmetric_and_cusp_bias.json")
out.append("\n### Exp6 (d=1000, T=6000, sigma_e=0.5, 10 seeds)\n")
out.append("| case | u0 | h | T_eff | observed mean signed err (se) | first-principles |\n|---|---|---|---|---|---|")
for r in e6["rows"]:
    out.append(f"| {r['case']} | {r['u0']} | {r['h']} | {r['T_eff']} | {r['mean_signed_err']:.5f} ({r['se']:.5f}) | {r['pred_first_principles']:.5f} |")
cus = [r for r in e6["rows"] if r["case"].startswith("cusp")]
hs = np.array([r["h"] for r in cus]); ob = np.array([r["mean_signed_err"] for r in cus]); pr = np.array([r["pred_first_principles"] for r in cus])
out.append(f"\ncusp log-log slope of bias in h: observed {np.polyfit(np.log(hs), np.log(ob), 1)[0]:.3f}, first-principles {np.polyfit(np.log(hs), np.log(pr), 1)[0]:.3f} (beta=0.5 predicts ~0.5 first-order; a quadratic law would give 2)")

# Analysis 2
a2 = L("p24_analysis2_bias_lemma_checks.json")
out.append(f"\n### Analysis2: L1 sandwich {a2['L1']}; L3 closed form vs brute force max rel err {a2['L3_max_rel_err_bruteforce_vs_closedform']:.2e}")

# Exp 4
e4 = L("p24_exp4_real_data_crypto_xsec.json")
out.append("\n### Exp4 (crypto, 169 symbols, 1369 daily log returns 2022-01-02..2026-08-31, half-window 182 days; every 4th window)\n")
out.append("| window centre | alphahat sorted desc (top 4) |\n|---|---|")
for r in e4["rolling_local"][::4]:
    out.append(f"| {r['date']} | {[round(a, 3) for a in r['alpha_est_sorted_desc']]} |")
out.append(f"\nglobal (whole-sample) top-4: {[round(a, 3) for a in e4['global_alpha_top_r']]}; log d = {np.log(e4['config']['N_symbols']):.3f}")

open("results/p24_tables.md", "w").write("\n".join(out))
print("\n".join(out))
