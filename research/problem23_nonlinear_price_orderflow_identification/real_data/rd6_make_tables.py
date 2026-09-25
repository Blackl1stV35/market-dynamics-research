"""
Real-data scoping, step 6: turn the JSON outputs of rd1-rd5 into the markdown tables quoted in the note, so that
every number in the write-up is emitted by code (nothing is hand-transcribed).  Output: results/tables.md
"""
import json
import os

import numpy as np

from rd_common import OUT_DIR

J = lambda n: json.load(open(os.path.join(OUT_DIR, n)))
r1, r2, r3, r4, r5 = (J("rd1_column_semantics.json"), J("rd2_proxies_and_hygiene.json"), J("rd3_regime_variances_and_means.json"),
                      J("rd4_drift_tolerance_and_scale.json"), J("rd5_linear_slopes_block_bootstrap.json"))
DESIGNS = list(r3["BTCUSDT"]["designs"].keys())
STRATA = ["pooled", "2023", "2024", "2025", "2026"]
SYMS = ("BTCUSDT", "ETHUSDT")
out = []
blocks = {}
_cur = [None]


def begin(name):
    _cur[0] = name
    blocks[name] = []


def w(s=""):
    out.append(s)
    if _cur[0] is not None:
        blocks[_cur[0]].append(s)


def f(v, nd=3):
    if v is None:
        return "n/a"
    if isinstance(v, float) and not np.isfinite(v):
        return "nan"
    return f"{v:.{nd}f}"


def ci(c, nd=3):
    return "n/a" if c is None or c[0] is None else f"[{c[0]:.{nd}f}, {c[2 if len(c) == 3 else 1]:.{nd}f}]"


# ---------------------------------------------------------------- T1 accounting
begin("T1")
w("### T1. Rows, exclusions and hygiene (rd2)\n")
w("| item | BTCUSDT | ETHUSDT |\n|---|---|---|")
keys = [("rows", "rows in file"), ("first_row_no_previous_bar", "first row (no previous bar)"), ("gap_rows_(previous_bar_not_60s_earlier)", "calendar-gap rows (previous bar not 60 s earlier)"),
        ("filler_rows_volume0_or_count_le1", "filler rows (volume = 0 or count <= 1)"), ("filler_volume0", "  of which volume = 0"), ("filler_count_le1_volume_gt0", "  of which count <= 1 with volume > 0"),
        ("rows_after_a_filler_row_(return_spans_>1min)_not_itself_filler", "non-filler rows directly after a filler run (return would span > 1 min)"),
        ("excluded_total", "total excluded rows"), ("valid_rows", "valid rows used"), ("exact_zero_return_rows_among_valid", "valid rows with exactly zero return (kept; sensitivity in T8)"),
        ("exact_zero_flow_rows_among_valid", "valid rows with exactly zero flow")]
for k, lab in keys:
    w(f"| {lab} | {r2['BTCUSDT']['accounting'][k]:,} | {r2['ETHUSDT']['accounting'][k]:,} |")
for k, lab in (("n_calendar_days", "calendar days"), ("days_with_rows_ne_1440", "days with rows != 1440"), ("duplicate_timestamps", "duplicate timestamps")):
    w(f"| {lab} | {r2['BTCUSDT']['calendar'][k]:,} | {r2['ETHUSDT']['calendar'][k]:,} |")
w(f"| duplicated consecutive bars (all / with volume > 0) | {r2['BTCUSDT']['duplicated_consecutive_bars_(identical_OHLC_volume_takerbuy_count)']['all']} / {r2['BTCUSDT']['duplicated_consecutive_bars_(identical_OHLC_volume_takerbuy_count)']['with_volume_gt0']} | {r2['ETHUSDT']['duplicated_consecutive_bars_(identical_OHLC_volume_takerbuy_count)']['all']} / {r2['ETHUSDT']['duplicated_consecutive_bars_(identical_OHLC_volume_takerbuy_count)']['with_volume_gt0']} |")
w(f"| filler rows on weekends (share; weekend share of all rows = {r2['BTCUSDT']['weekend_share_of_all_rows']:.3f}) | {r2['BTCUSDT']['filler_rows_on_weekend_share']:.3f} | {r2['ETHUSDT']['filler_rows_on_weekend_share']:.3f} |")
w(f"| filler days (UTC, rows) | {r2['BTCUSDT']['filler_days_utc(count)']} | {r2['ETHUSDT']['filler_days_utc(count)']} |")
w(f"| valid rows by year | {r2['BTCUSDT']['valid_rows_by_year']} | {r2['ETHUSDT']['valid_rows_by_year']} |")
w(f"| 2026 = Jan-Aug only: days present, share of all valid rows | {r2['BTCUSDT']['partial_year_flag']['2026_days_present']}, {r2['BTCUSDT']['partial_year_flag']['2026_share_of_all_valid_rows']:.3f} | {r2['ETHUSDT']['partial_year_flag']['2026_days_present']}, {r2['ETHUSDT']['partial_year_flag']['2026_share_of_all_valid_rows']:.3f} |")
for nm, lab in (("dominance_y2", "sum of squared returns"), ("dominance_x2", "sum of squared flow")):
    w(f"| largest single bar's share of the {lab} (top 10 / top 100 bars) | {r2['BTCUSDT'][nm]['max_single_obs_share']:.4f} ({r2['BTCUSDT'][nm]['top10_share']:.3f} / {r2['BTCUSDT'][nm]['top100_share']:.3f}) | {r2['ETHUSDT'][nm]['max_single_obs_share']:.4f} ({r2['ETHUSDT'][nm]['top10_share']:.3f} / {r2['ETHUSDT'][nm]['top100_share']:.3f}) |")
w(f"| largest single day's share of the sum of squared returns (average day = {r2['BTCUSDT']['average_day_share_(1/n_days)']:.5f}) | {list(r2['BTCUSDT']['top_days_share_of_sum_y2'].items())[0]} | {list(r2['ETHUSDT']['top_days_share_of_sum_y2'].items())[0]} |")
w(f"| returns: sd, excess kurtosis | {r2['BTCUSDT']['returns_valid']['sd']:.2e}, {r2['BTCUSDT']['returns_valid']['excess_kurtosis']:.0f} | {r2['ETHUSDT']['returns_valid']['sd']:.2e}, {r2['ETHUSDT']['returns_valid']['excess_kurtosis']:.0f} |")
w(f"| flow (base units): sd, excess kurtosis, mean/sd | {r2['BTCUSDT']['flow_base_valid']['sd']:.1f}, {r2['BTCUSDT']['flow_base_valid']['excess_kurtosis']:.0f}, {r2['BTCUSDT']['flow_base_valid']['mean_over_sd']:.4f} | {r2['ETHUSDT']['flow_base_valid']['sd']:.1f}, {r2['ETHUSDT']['flow_base_valid']['excess_kurtosis']:.0f}, {r2['ETHUSDT']['flow_base_valid']['mean_over_sd']:.4f} |")
w(f"| corr(flow, same-minute return): base / USD flow | {r2['BTCUSDT']['corr_flow_base_vs_return']:.3f} / {r2['BTCUSDT']['corr_flow_usd_vs_return']:.3f} | {r2['ETHUSDT']['corr_flow_base_vs_return']:.3f} / {r2['ETHUSDT']['corr_flow_usd_vs_return']:.3f} |")
w(f"| flow autocorrelation lags 1/2/5/15/60 | {[round(v, 3) for v in r2['BTCUSDT']['flow_autocorr_lags_1_2_5_15_60'].values()]} | {[round(v, 3) for v in r2['ETHUSDT']['flow_autocorr_lags_1_2_5_15_60'].values()]} |")
w(f"| corr(flow_t, return_(t-1)) ; corr(return_t, flow_(t-1)) | {r2['BTCUSDT']['autocorr_on_pairs_of_consecutive_valid_bars']['corr_flow_t_return_t-1']:.3f} ; {r2['BTCUSDT']['autocorr_on_pairs_of_consecutive_valid_bars']['corr_return_t_flow_t-1']:.3f} | {r2['ETHUSDT']['autocorr_on_pairs_of_consecutive_valid_bars']['corr_flow_t_return_t-1']:.3f} ; {r2['ETHUSDT']['autocorr_on_pairs_of_consecutive_valid_bars']['corr_return_t_flow_t-1']:.3f} |")
w("")
w("by year (valid rows, sd of return, sd of flow, mean flow / sd, corr(flow, return), share of exactly-zero returns):\n")
w("| symbol | year | n | sd return | sd flow | mean flow/sd | corr | zero-return share |\n|---|---|---|---|---|---|---|---|")
for s in SYMS:
    for y, v in r2[s]["by_year"].items():
        w(f"| {s} | {y} | {v['n']:,} | {v['sd_return']:.2e} | {v['sd_flow_base']:.1f} | {v['mean_flow_over_sd']:.4f} | {v['corr_flow_return']:.3f} | {v['share_exact_zero_return']:.4f} |")

# ---------------------------------------------------------------- T3 regime variances and rank condition
begin("T3")
w("\n### T3. Regime variances and the Rigobon rank-condition diagnostics, pooled sample (rd3)\n")
w("Variance ratios are regime j over regime i for the pair shown; 'eig' are the two generalised eigenvalues of Sigma_i^-1 Sigma_j, i.e. the structural variance ratios of the two shocks; the rank condition needs them distinct; log gap = ln(hi/lo) (biased upward under equality because the eigenvalues are sorted); brackets are block-bootstrap 95% intervals (B = 1000, 3-day blocks).\n")
for s in SYMS:
    w(f"**{s}**\n")
    w("| design | n per regime | sd return per regime (bp) | sd flow per regime | pair | return var ratio | flow var ratio | ln(flow ratio / return ratio) [95%] (z) | eig lo, hi | log gap [2.5, 97.5] |\n|---|---|---|---|---|---|---|---|---|---|")
    for dn in DESIGNS:
        e = r3[s]["designs"][dn]["pooled"]
        if "skipped" in e:
            continue
        sdy = ", ".join(f"{g['sd_return_raw'] * 1e4:.2f}" for g in e["regimes"])
        sdx = ", ".join(f"{g['sd_flow_raw']:.0f}" for g in e["regimes"])
        for pk, p in e["pairs"].items():
            eg = p["generalised_eigenvalues_lo_hi"]
            gc = p["log_eigenvalue_gap_boot_(2.5,50,97.5)"]
            w(f"| {dn} | {', '.join(f'{v:,}' for v in e['n_per_regime'])} | {sdy} | {sdx} | {pk} | {p['var_ratio_return']:.2f} {ci(p['var_ratio_return_CI95'], 2)} | {p['var_ratio_flow']:.2f} {ci(p['var_ratio_flow_CI95'], 2)} | {p['log_ratio_of_ratios_flow_over_return']:.3f} {ci(p['log_ratio_of_ratios_CI95'])} (z = {p['log_ratio_of_ratios_flow_over_return'] / ((p['log_ratio_of_ratios_CI95'][2] - p['log_ratio_of_ratios_CI95'][0]) / 3.92):+.1f}) | {f(eg[0], 2) if eg else 'n/a'}, {f(eg[1], 2) if eg else 'n/a'} | {f(p['log_eigenvalue_gap'])} [{f(gc[0])}, {f(gc[2])}] |")
    w("")
begin("T3year")
w("Log eigenvalue gap of the first-last pair by calendar year (point [bootstrap 95%]):\n")
w("| symbol | design | " + " | ".join(STRATA) + " |\n|---|---|" + "---|" * len(STRATA))
for s in SYMS:
    for dn in DESIGNS:
        cells = []
        for st in STRATA:
            e = r3[s]["designs"][dn][st]
            if "skipped" in e:
                cells.append("skipped (too few bars)")
                continue
            p = e["pairs"][f"0-{r3[s]['designs'][dn]['n_regimes'] - 1}"]
            gc = p["log_eigenvalue_gap_boot_(2.5,50,97.5)"]
            cells.append(f"{f(p['log_eigenvalue_gap'], 2)} [{f(gc[0], 2)}, {f(gc[2], 2)}]")
        w(f"| {s} | {dn} | " + " | ".join(cells) + " |")

# ---------------------------------------------------------------- T4 regime means
begin("T4")
w("\n### T4. Regime means: standardised regime-mean differences of flow (d_x) and return (d_y), last regime minus first, in units of the pooled regime sd (rd3)\n")
w("Point +/- block-bootstrap standard error (3-day blocks, B = 1000). Regime-mean/sd of flow for each regime (pooled) are in the JSON.\n")
w("| symbol | design | " + " | ".join(f"d_x {st}" for st in STRATA) + " |\n|---|---|" + "---|" * len(STRATA))
for s in SYMS:
    for dn in DESIGNS:
        cells = []
        for st in STRATA:
            e = r3[s]["designs"][dn][st]
            if "skipped" in e:
                cells.append("skipped")
                continue
            p = e["pairs"][f"0-{r3[s]['designs'][dn]['n_regimes'] - 1}"]
            cells.append(f"{p['d_flow_mean_diff_over_sd']:+.4f} +/- {p['d_flow_boot_sd']:.4f}")
        w(f"| {s} | {dn} | " + " | ".join(cells) + " |")
w("")
w("| symbol | design | " + " | ".join(f"d_y {st}" for st in STRATA) + " |\n|---|---|" + "---|" * len(STRATA))
for s in SYMS:
    for dn in DESIGNS:
        cells = []
        for st in STRATA:
            e = r3[s]["designs"][dn][st]
            if "skipped" in e:
                cells.append("skipped")
                continue
            p = e["pairs"][f"0-{r3[s]['designs'][dn]['n_regimes'] - 1}"]
            cells.append(f"{p['d_return_mean_diff_over_sd']:+.4f} +/- {p['d_return_boot_sd']:.4f}")
        w(f"| {s} | {dn} | " + " | ".join(cells) + " |")
begin("T4means")
w("\nMean flow / regime sd of each regime, pooled sample (point [bootstrap 95%]):\n")
w("| symbol | design | regime 0 | regime 1 | regime 2 |\n|---|---|---|---|---|")
for s in SYMS:
    for dn in DESIGNS:
        e = r3[s]["designs"][dn]["pooled"]
        cells = [f"{g['mean_flow_over_regime_sd']:+.4f} {ci(g['mean_flow_over_regime_sd_boot_CI95'], 4)}" for g in e["regimes"]]
        cells += [""] * (3 - len(cells))
        w(f"| {s} | {dn} | " + " | ".join(cells) + " |")
begin("T4dom")
w("\nLargest single UTC day's share of a regime's sum of squared returns / flow (pooled; an average day is 1/1339 = 0.00075):\n")
w("| symbol | design | max day share, returns, per regime | max day share, flow, per regime |\n|---|---|---|---|")
for s in SYMS:
    for dn in DESIGNS:
        e = r3[s]["designs"][dn]["pooled"]
        w(f"| {s} | {dn} | {', '.join(f'{g['max_single_day_share_of_sum_return_sq']:.4f}' for g in e['regimes'])} | {', '.join(f'{g['max_single_day_share_of_sum_flow_sq']:.4f}' for g in e['regimes'])} |")

# ---------------------------------------------------------------- T5 tolerance
A = r4["A_tolerance_rederivation"]
begin("T5a")
w("\n### T5a. Proposition D drift tolerance re-derived for the note's system (rd4 part A, fresh code)\n")
w("Zero-drift recomputation: " + "; ".join(f"h = {h}: (b^, c^, p^, q^) = ({v['b']:.4f}, {v['c']:.4f}, {v['p']:.4f}, {v['q']:.4f})" for h, v in A["baseline"].items()) + ".\n")
w("eta_f drift in regime 2 at h = 0.03: " + "; ".join(f"m_f = {m}: q^ = {v['q_hat']:.3f}" for m, v in A["drift_scan_h=0.03_eta_f_drift_regime2"].items()) + ". eta_r drift: " + "; ".join(f"m_r = {m}: p^ = {v['p_hat']:.3f}" for m, v in A["drift_scan_h=0.03_eta_r_drift_regime2"].items()) + ".\n")
w("| h | sd_x, sd_y of the note's system | p~, q~ (dimensionless strengths) | dVx~, dVy~ | eta_f drift moving q^ by 10% (shock units; % of regime-2 eta_f sd; first-order prediction) | resulting shift of the flow-mean difference in units of sd_x | std-coordinate formula 0.1 abs(q~) abs(dVy~) | eta_r drift moving p^ by 10% (shock units; % of regime-2 eta_r sd) | resulting shift of return-mean difference / sd_y | formula 0.1 abs(p~) abs(dVx~) |\n|---|---|---|---|---|---|---|---|---|---|")
for h, v in A["tolerance_by_h"].items():
    a, b = v["eta_f_drift_for_10pct_shift_in_q_hat"], v["eta_r_drift_for_10pct_shift_in_p_hat"]
    w(f"| {h} | {v['sd_x']:.4f}, {v['sd_y']:.4f} | {v['p_tilde']:.4f}, {v['q_tilde']:.4f} | {v['dVx_tilde']:.3f}, {v['dVy_tilde']:.3f} | {a['m_f_shock_units']:.5f}; {100 * a['m_f_over_regime2_eta_f_sd']:.3f}%; {a['first_order_prediction_m_f_in_shock_units_(0.1*q_hat0*h*dVy_eta)']:.5f} | {a['resulting_shift_of_flow_mean_difference_over_sd_x']:.5f} | {a['std_coordinates_formula_T_flow=0.1|q_tilde||dVy_tilde|']:.5f} | {b['m_r_shock_units']:.5f}; {100 * b['m_r_over_regime2_eta_r_sd']:.3f}% | {b['resulting_shift_of_return_mean_difference_over_sd_y']:.5f} | {b['std_coordinates_formula_T_return=0.1|p_tilde||dVx_tilde|']:.5f} |")

B = r4["B_observed_vs_tolerance"]
begin("T5b")
w("\n### T5b. Observed regime-mean differences against the 10% drift tolerance at the data's own variance contrast (rd4 part B)\n")
w(f"Curvature strengths kappa used: note system at h = 0.03: {B['kappa_grid']['note_h=0.03_(|p~|,|q~|)']}; square-root-law reference (|b~| = |c~| = 0.6, kappa = 0.6 h / 4) for h = 0.03, 0.1, 0.3, 1: {B['kappa_grid']['sqrt-law_reference_|b~|=|c~|=0.6_kappa=0.6*h/4_for_h=0.03,0.1,0.3,1']}. T = 0.1 kappa |dV~| in units of the overall sd; 'obs' = |regime-mean difference|/overall sd, first minus last regime; se = block-bootstrap standard error.\n")
w("| symbol | design | stratum | obs flow | se | T_flow note | T_flow sqrt h=0.3 | obs/T (note) | obs/T (sqrt h=0.3) | se/T (note) | obs return | se | T_return note | obs/T (note) | se/T (note) |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for row in B["rows"]:
    if row["stratum"] != "pooled":
        continue
    tf, tr = row["tolerance_flow_drift_T=0.1*kappa*dVy"], row["tolerance_return_drift_T=0.1*kappa*dVx"]
    w(f"| {row['sym']} | {row['design']} | {row['stratum']} | {row['obs_abs_flow_mean_diff_over_sd_x']:.4f} | {row['flow_mean_diff_boot_se']:.4f} | {tf['note_h=0.03']:.5f} | {tf['sqrt-law_h=0.3']:.5f} | {row['ratio_obs_over_T_flow']['note_h=0.03']:.2f} | {row['ratio_obs_over_T_flow']['sqrt-law_h=0.3']:.2f} | {row['ratio_se_over_T_flow']['note_h=0.03']:.2f} | {row['obs_abs_return_mean_diff_over_sd_y']:.4f} | {row['return_mean_diff_boot_se']:.4f} | {tr['note_h=0.03']:.5f} | {row['ratio_obs_over_T_return']['note_h=0.03']:.2f} | {row['ratio_se_over_T_return']['note_h=0.03']:.2f} |")
begin("T5bsum")
w("\nAll strata (pooled + years), ratio obs/T with the note's curvature strength, min / median / max over the rows of each design:\n")
w("| symbol | design | rows | flow obs/T min, median, max | return obs/T min, median, max | flow se/T min, median, max |\n|---|---|---|---|---|---|")
for s in SYMS:
    for dn in DESIGNS:
        rows = [r for r in B["rows"] if r["sym"] == s and r["design"] == dn]
        if not rows:
            continue
        a = np.array([r["ratio_obs_over_T_flow"]["note_h=0.03"] for r in rows]); b = np.array([r["ratio_obs_over_T_return"]["note_h=0.03"] for r in rows]); c = np.array([r["ratio_se_over_T_flow"]["note_h=0.03"] for r in rows])
        w(f"| {s} | {dn} | {len(rows)} | {a.min():.2f}, {np.median(a):.2f}, {a.max():.2f} | {b.min():.2f}, {np.median(b):.2f}, {b.max():.2f} | {c.min():.2f}, {np.median(c):.2f}, {c.max():.2f} |")

# ---------------------------------------------------------------- T6 h mapping
C = r4["C_small_shock_mapping"]
begin("T6")
w("\n### T6. Shock size relative to the operating point (rd4 part C): h = sd(shock) / operating-point scale under several mappings\n")
w("| symbol | stratum | mean flow / sd | h (op = abs mean flow) | h (op = median abs flow) | h (op = mean abs flow) | h (op = 99th pct of abs flow) | h return (op = median abs return) | h return (op = mean abs return) |\n|---|---|---|---|---|---|---|---|---|")
for s in SYMS:
    for st, v in C[s].items():
        w(f"| {s} | {st} | {v['mean_flow'] / v['sd_flow']:+.4f} | {v['h_flow_if_operating_point=|mean flow|']:.1f} | {v['h_flow_if_operating_point=median|flow|']:.2f} | {v['h_flow_if_operating_point=mean|flow|']:.2f} | {v['h_flow_if_operating_point=99th_pct_of_|flow|']:.3f} | {v['h_return_if_operating_point=median|return|']:.2f} | {v['h_return_if_operating_point=mean|return|']:.2f} |")

D = r4["D_sign_symmetry_of_conditional_mean_return"]
begin("T6b")
w("\n### T6b. Sign symmetry of E[return | flow] (rd4 part D)\n")
w("Bins of abs flow at the 0/50/80/95/99/100% quantiles; m+ = mean same-minute return over bars with flow in the bin, m- = the mirrored negative-flow bin; an odd conditional mean has m+ + m- = 0. A = m+ + m-, shown relative to (m+ - m-)/2, with block-bootstrap sd.\n")
w("| symbol | bin | n(+) / n(-) | m+ | m- | A / ((m+ - m-)/2) | boot sd of A / ((m+ - m-)/2) |\n|---|---|---|---|---|---|---|")
for s in SYMS:
    for b in D[s]["bins"]:
        w(f"| {s} | {b['bin']} | {b['n_pos']:,} / {b['n_neg']:,} | {b['mean_return_flow_positive_bin']:.3e} | {b['mean_return_flow_negative_bin']:.3e} | {b['A_over_(m+ - m-)/2']:+.4f} | {b['A_boot_sd_over_(m+ - m-)/2']:.4f} |")

# ---------------------------------------------------------------- T7 slopes
def cell5(rec, key, nd=2):
    if rec is None or "skipped" in rec:
        return "skipped"
    pt = rec["point"]
    bs = rec.get(f"boot_{key}")
    if pt is None:
        return f"no stable root (share {rec['share_boot_draws_with_stable_solution']:.2f})"
    if bs is None:
        return f"{pt[key]:.{nd}f} [n/a]"
    return f"{pt[key]:.{nd}f} [{bs['CI95'][0]:.{nd}f}, {bs['CI95'][1]:.{nd}f}]"


begin("T7")
w("\n### T7. Linear structural slopes (Theorem A), Rigobon estimates in standardised coordinates with block-bootstrap 95% intervals (rd5)\n")
w("b~ = return-per-flow slope in sd units (price impact), c~ = flow-per-return slope in sd units, bc = their product (invariant to units; stability needs |bc| < 1). S = 2 designs: closed-form eigen solution; S = 3 designs: least squares on 9 moments. OLS reference (simultaneity-biased): y on x slope = x on y slope = corr in these coordinates.\n")
for key, lab in (("b", "b~ (impact)"), ("c", "c~ (flow response)"), ("bc", "b~ c~")):
    for s in SYMS:
        w(f"**{lab}, {s}**\n")
        w("| design | " + " | ".join(STRATA) + " | share of pooled bootstrap draws with a stable root |\n|---|" + "---|" * (len(STRATA) + 1))
        for dn in DESIGNS:
            d = r5[s]["designs"][dn]
            w(f"| {dn} | " + " | ".join(cell5(d[st], key) for st in STRATA) + f" | {d['pooled']['share_boot_draws_with_stable_solution']:.2f} |")
        w("")
begin("T7width")
w("Bootstrap interval widths (95% CI upper - lower) of b~ and of b~ c~ and share of draws with a stable root, pooled sample:\n")
w("| symbol | design | width b~ | width c~ | width bc | OLS y-on-x, x-on-y | S=3 LS residual rms |\n|---|---|---|---|---|---|---|")
for s in SYMS:
    for dn in DESIGNS:
        d = r5[s]["designs"][dn]["pooled"]
        if "skipped" in d:
            continue
        wb, wc, wbc = (d[f"boot_{k}"]["CI95"][1] - d[f"boot_{k}"]["CI95"][0] if d[f"boot_{k}"] else float("nan") for k in ("b", "c", "bc"))
        rr = d["point"].get("resid_rms") if d["point"] else None
        w(f"| {s} | {dn} | {wb:.2f} | {wc:.2f} | {wbc:.2f} | {d['ols_reference_(y_on_x, x_on_y)'][0]:.3f}, {d['ols_reference_(y_on_x, x_on_y)'][1]:.3f} | {f(rr, 4)} |")
begin("T7pairs")
w("\nThree-regime designs: pairwise S = 2 estimates (stability across regime pairs), pooled, point [bootstrap 95%]:\n")
w("| symbol | design | pair | b~ | c~ | share of draws with stable root |\n|---|---|---|---|---|---|")
for s in SYMS:
    for dn in ("sessions3", "trailvol3"):
        d = r5[s]["designs"][dn]["pooled"]
        for pk, p in d["pairs"].items():
            bb = p["boot_b"]; cc = p["boot_c"]
            pt = p["point"]
            w(f"| {s} | {dn} | {pk} | {f(pt['b'], 2) if pt else 'n/a'} {ci([bb['CI95'][0], None, bb['CI95'][1]], 2) if bb else ''} | {f(pt['c'], 2) if pt else 'n/a'} {ci([cc['CI95'][0], None, cc['CI95'][1]], 2) if cc else ''} | {p['share_boot_draws_with_stable_solution']:.2f} |")
begin("T8")
w("\n### T8. Sensitivities of the pooled slope estimates (rd5)\n")
w("| symbol | variant | design | b~ point [CI] | c~ point [CI] | bc point [CI] |\n|---|---|---|---|---|---|")
for s in SYMS:
    for dn in ("sessions3", "asia_vs_us2", "weekend2", "trailvol_extremes2"):
        rec = r5[s]["designs"][dn]["pooled"]
        w(f"| {s} | baseline (base-unit flow, 3-day blocks) | {dn} | {cell5(rec, 'b')} | {cell5(rec, 'c')} | {cell5(rec, 'bc')} |")
    for vn, vd in r5[s]["sensitivity_pooled"].items():
        for dn, rec in vd.items():
            w(f"| {s} | {vn} | {dn} | {cell5(rec, 'b')} | {cell5(rec, 'c')} | {cell5(rec, 'bc')} |")

begin("T9")
w("\n### T9. Diagnostic output of the Proposition D mean channel (NOT curvature estimates), rd5\n")
w("(p~, q~) are the dimensionless curvature strengths the mean map would return from the regime-mean differences of the first and last regime given the estimated (b~, c~); dm_f, dm_r are the structural-shock mean differences in units of the pooled structural sd (they contain any curvature contribution). Point [bootstrap 95%].\n")
w("| symbol | design | stratum | p~ | q~ | dm_f (sd) | dm_r (sd) |\n|---|---|---|---|---|---|---|")
for s in SYMS:
    for dn in DESIGNS:
        for st in STRATA:
            d = r5[s]["designs"][dn][st]
            if "skipped" in d or d["point"] is None:
                continue
            pt = d["point"]
            def cc(k, nd=3):
                b = d.get(f"boot_{k}")
                return f"{pt[k]:+.{nd}f} " + (f"[{b['CI95'][0]:+.{nd}f}, {b['CI95'][1]:+.{nd}f}]" if b else "")
            w(f"| {s} | {dn} | {st} | {cc('p_diag')} | {cc('q_diag')} | {cc('dm_flow_shock_over_sd', 4)} | {cc('dm_return_shock_over_sd', 4)} |")


exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rd6_extra_blocks.py"), encoding="utf-8").read(), "rd6_extra_blocks.py", "exec"))

with open(os.path.join(OUT_DIR, "tables_blocks.json"), "w", encoding="utf-8") as fh:
    json.dump({k: chr(10).join(v) for k, v in blocks.items()}, fh)
with open(os.path.join(OUT_DIR, "tables.md"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(out))
print("wrote tables.md", len("\n".join(out)), "chars")
