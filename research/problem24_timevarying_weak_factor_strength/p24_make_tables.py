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
out.append("\n### Exp4 -- ORIGINAL, RETRACTED (gap-contaminated: the panel silently contains a 311-day return; see Exp4b). 169 symbols, 1369 rows spanning 1703 calendar days; window = 182 consecutive ROWS (half-width ~91 rows; the 2026-09-24 draft mislabelled this 'half-window 182 days'); every 4th window\n")
out.append("| window centre | alphahat sorted desc (top 4) |\n|---|---|")
for r in e4["rolling_local"][::4]:
    out.append(f"| {r['date']} | {[round(a, 3) for a in r['alpha_est_sorted_desc']]} |")
out.append(f"\nglobal (whole-sample) top-4 [contaminated]: {[round(a, 3) for a in e4['global_alpha_top_r']]}; log d = {np.log(e4['config']['N_symbols']):.3f}")

# Exp 4b (correction, 2026-09-25)
e4b = L("p24_exp4b_gap_artefact_diagnostic.json")
dg = e4b["diagnosis"]
out.append("\n### Exp4b -- gap-artefact diagnosis and corrected real-data runs (correction of section 7, 2026-09-25)\n")
out.append(f"symbols with trading-history holes (missing calendar days): {e4b['symbols_with_holes']}")
out.append(f"V0 panel: {e4b['V0_shape'][0]} returns x {e4b['V0_shape'][1]} symbols spanning {e4b['V0_calendar_span_days']} calendar days; return rows spanning more than one calendar day: {e4b['V0_gap_rows']}")
out.append(f"V0 exp4 reproduction: max |diff| vs stored Experiment 4 windows = {e4b['V0_reproduction_max_abs_diff_vs_exp4_windows']:.1e}")
out.append(f"311-day row (index {dg['gap_row_index']}, {dg['gap_row_date']}): standardised squared norm {dg['gap_row_sumsq_standardised']:.0f} vs median row {dg['median_row_sumsq']:.1f}; squared projection on directions 1-4 = {[round(x, 1) for x in dg['gap_row_squared_projection_by_direction']]}; "
           f"share of the whole-sample sum of squares on directions 1-4 coming from this ONE row = {[round(x, 3) for x in dg['share_of_whole_sample_direction_SS_from_gap_row']]}; share of its squared norm from the FTT column = {dg['gap_row_sumsq_share_from_FTT_column']:.4f}")
out.append(f"other two gap rows' squared norms: {[round(x) for x in dg['sumsq_of_the_other_two_gap_rows']]}; largest row squared norm / median row: {e4b['row_sumsq_max_over_median']}")
out.append(f"V0 windows (of {len(e4b['V0_rows'])}) that contain the 311-day row: {e4b['V0_windows_containing_311day_row']}")
for g in dg["all_gap_rows_share_of_whole_sample_direction_SS"]:
    out.append(f"gap row {g['return_row_index']} ({g['return_date']}, spans {g['calendar_days_spanned']} days, squared norm {g['sumsq']:.0f}): share of whole-sample sum of squares on directions 1-4 = {[round(x, 3) for x in g['share_by_direction']]}")
for k, lst in dg["windows_containing_each_gap_row_max_single_day_share_direction3"].items():
    if lst:
        out.append(f"V0 windows containing gap row {k}: direction-3 largest single-day share (and whether that day is the gap row): {[(w['centre'], round(w['share'], 3), w['argmax_day_is_this_gap_row']) for w in lst]}")
out.append("\n**V0b**: the 311-day row left out of the window sums only (Qhat NOT re-estimated; still contaminated):\n")
out.append("| window centre | direction-2 alphahat with row | without row | sorted desc with row | sorted desc without row |\n|---|---|---|---|---|")
for r in e4b["V0b_leave_row_out_fixed_Qhat"]:
    out.append(f"| {r['date']} | {r['alpha_direction2_with']:.3f} | {r['alpha_direction2_without']:.3f} | {[round(a, 3) for a in r['alpha_with_row_sorted_desc']]} | {[round(a, 3) for a in r['alpha_without_row_sorted_desc']]} |")
ff = e4b["V0_first_window_free_of_311day_row"]
out.append(f"\nfirst V0 window free of the row: {ff['date']} sorted desc {[round(a, 3) for a in ff['alpha_sorted_desc']]}")


def _table(rows, step):
    lines = ["| window centre (calendar) | T_eff | alphahat sorted desc (top 4) | largest single-day share of a direction's window sum of squares |\n|---|---|---|---|"]
    for r in rows[::step]:
        if r.get("skipped"):
            lines.append(f"| {r['date']} | {r['T_eff']} | skipped (fewer than 146 returns: the 311-day hole) | |")
        else:
            lines.append(f"| {r['date']} | {r['T_eff']} | {[round(a, 3) for a in r['alpha_sorted_desc']]} | {max(r['max_single_day_share_by_direction']):.2f} |")
    return "\n".join(lines)


out.append(f"\n**V1** (original 169 symbols, the 3 gap-spanning returns dropped, everything re-estimated; {e4b['V1_shape'][0]} returns x {e4b['V1_shape'][1]}; global alphahat {[round(a, 3) for a in e4b['V1_global_alpha']]}; every 3rd window):\n")
out.append(_table(e4b["V1_rows"], 3))
out.append(f"\n**V2** (complete calendar panel, {e4b['V2_shape'][0]} returns x {e4b['V2_shape'][1]} symbols after dropping {e4b['V2_dropped_symbols']}; global alphahat {[round(a, 3) for a in e4b['V2_global_alpha']]}; every 3rd window):\n")
out.append(_table(e4b["V2_rows"], 3))
v2 = [r for r in e4b["V2_rows"] if not r.get("skipped")]
v1 = [r for r in e4b["V1_rows"] if not r.get("skipped")]
out.append(f"\nmax over windows of the window-rank-2 alphahat: V1 {max(r['alpha_sorted_desc'][1] for r in v1):.3f}, V2 {max(r['alpha_sorted_desc'][1] for r in v2):.3f}; min: V1 {min(r['alpha_sorted_desc'][1] for r in v1):.3f}, V2 {min(r['alpha_sorted_desc'][1] for r in v2):.3f}")
for nm, rr in (("V1", v1), ("V2", v2)):
    a1 = np.array([r["alpha_sorted_desc"][0] for r in rr]); a2 = np.array([r["alpha_sorted_desc"][1] for r in rr])
    out.append(f"{nm}: window-rank-1 minus window-rank-2 alphahat over the {len(rr)} windows: min {np.min(a1 - a2):.3f}, median {np.median(a1 - a2):.3f}, max {np.max(a1 - a2):.3f}; "
               f"rank-1 range {a1.min():.3f}..{a1.max():.3f}; Pearson corr(rank-1, rank-2) = {np.corrcoef(a1, a2)[0, 1]:.3f}")
sd = e4b["V2_single_day_dominance"]
out.append("V2 largest row squared norms (date, sumsq, mean standardised return; median row = %.1f): %s" % (sd["median_row_sumsq_V2"], [(x["date"], round(x["sumsq"]), round(x["mean_standardised_return"], 2)) for x in sd["top6_row_sumsq_days_V2"]]))
out.append("V2 single largest day per direction (date, share of that direction's whole-sample sum of squares): %s" % [(x["direction"], x["date"], round(x["share_of_whole_sample_SS"], 3)) for x in sd["top_day_by_direction_V2"]])
out.append(f"V2 number of windows with largest single-day share > 0.30 = {sum(1 for r in v2 if max(r['max_single_day_share_by_direction']) > 0.30)} of {len(v2)}; log d (V2) = {np.log(e4b['V2_shape'][1]):.3f}")

open("results/p24_tables.md", "w").write("\n".join(out))
print("\n".join(out))
