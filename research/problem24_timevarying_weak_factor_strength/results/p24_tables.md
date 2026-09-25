### Exp1 (constant alpha2=0.55, T=1500, sigma_e=2, 8 seeds)

| d | median abs err alpha2 | err*log d | idiosyncratic-noise bias log(1+s^2/d^a2)/log d (analytic) | d^gamma/T (gamma=0.9) |
|---|---|---|---|---|
| 200 | 0.0419 | 0.222 | 0.0371 | 0.08 |
| 500 | 0.0265 | 0.165 | 0.0198 | 0.18 |
| 1000 | 0.0231 | 0.160 | 0.0124 | 0.33 |
| 2000 | 0.0207 | 0.157 | 0.0078 | 0.62 |
| 5000 | 0.0188 | 0.160 | 0.0043 | 1.42 |
| 10000 | 0.0195 | 0.179 | 0.0027 | 2.65 |
| 20000 | 0.0232 | 0.230 | 0.0017 | 4.95 |

### Exp2 vs first-principles prediction (linear ramp 0.55->0.70, d=3000, T=20000, u0=0.5, 8 seeds)

| h | T_eff | observed median abs err | first-principles predicted | smoothing part of bias | idiosyncratic-noise part of bias | sampling sd |
|---|---|---|---|---|---|---|
| 0.001 | 40 | 0.00906 | 0.01884 | 0.00000 | 0.00331 | 0.02793 |
| 0.0015 | 60 | 0.01857 | 0.01580 | 0.00000 | 0.00331 | 0.02280 |
| 0.002 | 80 | 0.01561 | 0.01354 | 0.00000 | 0.00331 | 0.01975 |
| 0.003 | 120 | 0.01522 | 0.01119 | 0.00000 | 0.00331 | 0.01612 |
| 0.005 | 200 | 0.01154 | 0.00871 | 0.00000 | 0.00331 | 0.01249 |
| 0.008 | 320 | 0.01237 | 0.00704 | 0.00000 | 0.00331 | 0.00987 |
| 0.012 | 480 | 0.01014 | 0.00586 | 0.00000 | 0.00331 | 0.00806 |
| 0.02 | 800 | 0.00629 | 0.00482 | 0.00001 | 0.00331 | 0.00625 |
| 0.03 | 1200 | 0.00533 | 0.00421 | 0.00003 | 0.00331 | 0.00510 |
| 0.05 | 2000 | 0.00515 | 0.00373 | 0.00008 | 0.00331 | 0.00395 |
| 0.08 | 3200 | 0.00452 | 0.00357 | 0.00019 | 0.00330 | 0.00312 |
| 0.12 | 4800 | 0.00488 | 0.00374 | 0.00043 | 0.00330 | 0.00255 |
| 0.18 | 7200 | 0.00528 | 0.00423 | 0.00097 | 0.00328 | 0.00208 |
| 0.25 | 10000 | 0.00589 | 0.00514 | 0.00187 | 0.00326 | 0.00177 |
| 0.35 | 14000 | 0.00780 | 0.00688 | 0.00366 | 0.00321 | 0.00149 |
| 0.45 | 18000 | 0.01009 | 0.00917 | 0.00602 | 0.00315 | 0.00132 |

summary: {'corr_obs_pred': 0.7422391092048821, 'median_ratio_obs_over_pred': 1.2658250495238623, 'max_ratio': 1.757524540142647, 'min_ratio': 0.4812450849122452}; analytic smoothing-bias log-log slope in h = 1.9966

best local h = 0.08 (median abs err 0.00452); matched-global benchmark at the same T_eff: {'T_eff_used': 3200.0, 'median_abs_err': 0.00437660583575733, 'mean_abs_err': 0.005009529930163917}

### Exp3 (step 0.55 -> 0.85 at u=0.5, d=3000, T=20000, 8 seeds): observed median estimate vs first-principles

| location | h | observed median alphahat2 | first-principles |
|---|---|---|---|
| u0=0.25 (away) | 0.01 | 0.5560 | 0.5560 |
| u0=0.25 (away) | 0.02 | 0.5560 | 0.5560 |
| u0=0.25 (away) | 0.05 | 0.5597 | 0.5560 |
| u0=0.25 (away) | 0.1 | 0.5567 | 0.5560 |
| u0=0.25 (away) | 0.15 | 0.5557 | 0.5560 |
| u0=0.25 (away) | 0.2 | 0.5553 | 0.5560 |
| u0=0.5 (at jump) | 0.002 | 0.7781 | 0.7753 |
| u0=0.5 (at jump) | 0.005 | 0.7768 | 0.7753 |
| u0=0.5 (at jump) | 0.01 | 0.7745 | 0.7753 |
| u0=0.5 (at jump) | 0.02 | 0.7756 | 0.7753 |
| u0=0.5 (at jump) | 0.05 | 0.7724 | 0.7753 |
| u0=0.5 (at jump) | 0.1 | 0.7748 | 0.7753 |
| u0=0.5 (at jump) | 0.2 | 0.7745 | 0.7753 |
| u0=0.5 (at jump) | 0.3 | 0.7749 | 0.7753 |

### Exp5 (fixed h=0.45, ramp 0.50->0.80, sigma_e=0.5, T=6000, 10 seeds): bias vs d

| d | log d | observed mean signed err (se) | first-principles total | closed form (1/th)log(sinh x/x) | quadratic th*s^2h^2/6 | original WRONG claim s^2h^2/6 (+noise part) |
|---|---|---|---|---|---|---|
| 300 | 5.704 | 0.01721 (0.00113) | 0.01797 | 0.01700 | 0.01733 | 0.00401 |
| 900 | 6.802 | 0.02114 (0.00080) | 0.02050 | 0.02011 | 0.02066 | 0.00342 |
| 2700 | 7.901 | 0.02292 (0.00121) | 0.02330 | 0.02315 | 0.02400 | 0.00319 |
| 5400 | 8.594 | 0.02497 (0.00071) | 0.02511 | 0.02502 | 0.02610 | 0.00313 |

linear fit of observed mean signed error on log d: {'slope': 0.0025687304755571618, 'intercept': 0.002939262134702912}

### Exp6 (d=1000, T=6000, sigma_e=0.5, 10 seeds)

| case | u0 | h | T_eff | observed mean signed err (se) | first-principles |
|---|---|---|---|---|---|
| ramp_symmetric_interior | 0.5 | 0.1 | 1200 | 0.00079 (0.00229) | 0.00144 |
| ramp_asymmetric_boundary | 0.05 | 0.1 | 900 | 0.00995 (0.00176) | 0.00905 |
| cusp_h0.02 | 0.5 | 0.02 | 240 | 0.03150 (0.00476) | 0.03445 |
| cusp_h0.05 | 0.5 | 0.05 | 600 | 0.05505 (0.00285) | 0.05443 |
| cusp_h0.10 | 0.5 | 0.1 | 1200 | 0.07669 (0.00150) | 0.07732 |
| cusp_h0.20 | 0.5 | 0.2 | 2400 | 0.10873 (0.00095) | 0.11034 |

cusp log-log slope of bias in h: observed 0.535, first-principles 0.505 (beta=0.5 predicts ~0.5 first-order; a quadratic law would give 2)

### Analysis2 (script-local labels; NOT Theorem L1): Bias-Lemma sandwich (note Prop. 1; JSON key 'L1') {'n_tests': 4000, 'violations': 0, 'max(|B|-bound) (should be <=0)': -0.005676715623191825}; ramp closed form (note Prop. 2a; JSON key 'L3') vs brute force max rel err 5.00e-06

### Exp4 -- ORIGINAL, RETRACTED (gap-contaminated: the panel silently contains a 311-day return; see Exp4b). 169 symbols, 1369 rows spanning 1703 calendar days; window = 182 consecutive ROWS (half-width ~91 rows; the 2026-09-24 draft mislabelled this 'half-window 182 days'); every 4th window

| window centre | alphahat sorted desc (top 4) |
|---|---|
| 2022-04-04 | [0.984, 0.503, 0.23, 0.147] |
| 2022-08-19 | [0.994, 0.801, 0.536, 0.258] |
| 2023-10-23 | [0.862, 0.796, 0.215, 0.123] |
| 2024-02-20 | [0.85, 0.119, 0.034, 0.0] |
| 2024-06-26 | [0.858, 0.069, 0.005, -0.095] |
| 2024-10-24 | [0.89, 0.304, 0.185, 0.019] |
| 2025-02-21 | [0.914, 0.297, 0.162, 0.007] |
| 2025-06-21 | [0.817, 0.149, 0.05, -0.049] |
| 2025-10-19 | [0.862, 0.14, 0.061, -0.05] |
| 2026-02-16 | [0.744, 0.061, 0.053, -0.071] |

global (whole-sample) top-4 [contaminated]: [0.869, 0.425, 0.251, 0.145]; log d = 5.130

### Exp4b -- gap-artefact diagnosis and corrected real-data runs (correction of section 7, 2026-09-25)

symbols with trading-history holes (missing calendar days): {'CVCUSDT': 153, 'FTTUSDT': 310, 'LUNAUSDT': 17, 'QUICKUSDT': 3, 'STRAXUSDT': 7}
V0 panel: 1369 returns x 169 symbols spanning 1703 calendar days; return rows spanning more than one calendar day: [{'return_row_index': 132, 'return_date': '2022-05-31', 'calendar_days_spanned': 18}, {'return_row_index': 301, 'return_date': '2023-09-22', 'calendar_days_spanned': 311}, {'return_row_index': 482, 'return_date': '2024-03-28', 'calendar_days_spanned': 8}]
V0 exp4 reproduction: max |diff| vs stored Experiment 4 windows = 1.3e-11
311-day row (index 301, 2023-09-22): standardised squared norm 12801 vs median row 92.0; squared projection on directions 1-4 = [1966.5, 10604.6, 165.1, 21.2]; share of the whole-sample sum of squares on directions 1-4 coming from this ONE row = [0.017, 0.874, 0.033, 0.007]; share of its squared norm from the FTT column = 0.0009
other two gap rows' squared norms: [3123, 1859]; largest row squared norm / median row: {'V0': 139.1087506689852, 'V1': 63.472110767050914, 'V2': 65.3870345487412}
V0 windows (of 40) that contain the 311-day row: 7
gap row 132 (2022-05-31, spans 18 days, squared norm 3123): share of whole-sample sum of squares on directions 1-4 = [0.006, 0.003, 0.317, 0.04]
gap row 301 (2023-09-22, spans 311 days, squared norm 12801): share of whole-sample sum of squares on directions 1-4 = [0.017, 0.874, 0.033, 0.007]
gap row 482 (2024-03-28, spans 8 days, squared norm 1859): share of whole-sample sum of squares on directions 1-4 = [0.004, 0.0, 0.012, 0.006]
V0 windows containing gap row 132: direction-3 largest single-day share (and whether that day is the gap row): [('2022-04-04', 0.657, True), ('2022-05-04', 0.613, True), ('2022-06-20', 0.602, True), ('2022-07-20', 0.616, True), ('2022-08-19', 0.553, True)]
V0 windows containing gap row 301: direction-3 largest single-day share (and whether that day is the gap row): [('2022-08-19', 0.553, False), ('2022-09-18', 0.219, True), ('2022-10-18', 0.227, True), ('2023-09-23', 0.242, True), ('2023-10-23', 0.301, True), ('2023-11-22', 0.321, True), ('2023-12-22', 0.371, True)]
V0 windows containing gap row 482: direction-3 largest single-day share (and whether that day is the gap row): [('2023-12-22', 0.371, False), ('2024-01-21', 0.166, True), ('2024-02-20', 0.176, True), ('2024-03-28', 0.164, True), ('2024-04-27', 0.191, True), ('2024-05-27', 0.192, True), ('2024-06-26', 0.227, True)]

**V0b**: the 311-day row left out of the window sums only (Qhat NOT re-estimated; still contaminated):

| window centre | direction-2 alphahat with row | without row | sorted desc with row | sorted desc without row |
|---|---|---|---|---|
| 2022-08-19 | 0.801 | 0.179 | [0.994, 0.801, 0.536, 0.258] | [0.982, 0.526, 0.253, 0.179] |
| 2022-09-18 | 0.798 | 0.107 | [0.888, 0.798, 0.277, 0.163] | [0.865, 0.23, 0.154, 0.107] |
| 2022-10-18 | 0.798 | 0.100 | [0.879, 0.798, 0.27, 0.162] | [0.856, 0.221, 0.153, 0.1] |
| 2023-09-23 | 0.798 | 0.094 | [0.871, 0.798, 0.258, 0.154] | [0.846, 0.205, 0.144, 0.094] |
| 2023-10-23 | 0.796 | 0.022 | [0.862, 0.796, 0.215, 0.123] | [0.836, 0.147, 0.112, 0.022] |
| 2023-11-22 | 0.796 | 0.005 | [0.86, 0.796, 0.203, 0.087] | [0.833, 0.128, 0.073, 0.005] |
| 2023-12-22 | 0.796 | 0.011 | [0.818, 0.796, 0.174, 0.049] | [0.784, 0.085, 0.031, 0.011] |

first V0 window free of the row: 2024-01-21 sorted desc [0.846, 0.13, 0.059, 0.022]

**V1** (original 169 symbols, the 3 gap-spanning returns dropped, everything re-estimated; 1366 returns x 169; global alphahat [0.878, 0.258, 0.153, 0.126]; every 3rd window):

| window centre (calendar) | T_eff | alphahat sorted desc (top 4) | largest single-day share of a direction's window sum of squares |
|---|---|---|---|
| 2022-04-03 | 164 | [1.003, 0.393, 0.244, 0.153] | 0.37 |
| 2022-07-02 | 164 | [0.981, 0.449, 0.212, 0.18] | 0.28 |
| 2022-09-30 | 138 | skipped (fewer than 146 returns: the 311-day hole) | |
| 2022-12-29 | 48 | skipped (fewer than 146 returns: the 311-day hole) | |
| 2023-03-29 | 0 | skipped (fewer than 146 returns: the 311-day hole) | |
| 2023-06-27 | 3 | skipped (fewer than 146 returns: the 311-day hole) | |
| 2023-09-25 | 93 | skipped (fewer than 146 returns: the 311-day hole) | |
| 2023-12-24 | 179 | [0.791, 0.127, 0.097, 0.056] | 0.11 |
| 2024-03-23 | 174 | [0.86, 0.178, 0.135, 0.044] | 0.15 |
| 2024-06-21 | 175 | [0.862, 0.093, 0.045, 0.039] | 0.15 |
| 2024-09-19 | 182 | [0.885, 0.345, 0.262, 0.17] | 0.62 |
| 2024-12-18 | 182 | [0.927, 0.356, 0.303, 0.203] | 0.59 |
| 2025-03-18 | 182 | [0.899, 0.186, 0.103, 0.098] | 0.17 |
| 2025-06-16 | 182 | [0.831, 0.24, 0.049, 0.013] | 0.11 |
| 2025-09-14 | 182 | [0.882, 0.219, 0.143, 0.011] | 0.29 |
| 2025-12-13 | 182 | [0.884, 0.161, 0.154, 0.042] | 0.28 |
| 2026-03-13 | 182 | [0.768, 0.11, 0.082, 0.042] | 0.23 |

**V2** (complete calendar panel, 1703 returns x 164 symbols after dropping ['CVCUSDT', 'FTTUSDT', 'LUNAUSDT', 'QUICKUSDT', 'STRAXUSDT']; global alphahat [0.876, 0.271, 0.142, 0.12]; every 3rd window):

| window centre (calendar) | T_eff | alphahat sorted desc (top 4) | largest single-day share of a direction's window sum of squares |
|---|---|---|---|
| 2022-04-03 | 182 | [1.015, 0.466, 0.211, 0.176] | 0.23 |
| 2022-07-02 | 182 | [0.995, 0.505, 0.194, 0.176] | 0.19 |
| 2022-09-30 | 182 | [0.887, 0.405, 0.103, 0.06] | 0.18 |
| 2022-12-29 | 182 | [0.897, 0.282, 0.095, 0.06] | 0.17 |
| 2023-03-29 | 182 | [0.831, 0.207, 0.016, -0.001] | 0.18 |
| 2023-06-27 | 182 | [0.727, 0.212, -0.003, -0.033] | 0.18 |
| 2023-09-25 | 182 | [0.71, 0.08, 0.049, 0.028] | 0.13 |
| 2023-12-24 | 182 | [0.799, 0.143, 0.099, 0.058] | 0.11 |
| 2024-03-23 | 182 | [0.868, 0.179, 0.15, 0.059] | 0.13 |
| 2024-06-21 | 182 | [0.871, 0.105, 0.061, 0.06] | 0.14 |
| 2024-09-19 | 182 | [0.897, 0.365, 0.262, 0.206] | 0.62 |
| 2024-12-18 | 182 | [0.94, 0.376, 0.3, 0.231] | 0.59 |
| 2025-03-18 | 182 | [0.913, 0.178, 0.117, 0.106] | 0.20 |
| 2025-06-16 | 182 | [0.844, 0.24, 0.057, 0.023] | 0.12 |
| 2025-09-14 | 182 | [0.894, 0.221, 0.133, 0.035] | 0.28 |
| 2025-12-13 | 182 | [0.896, 0.149, 0.148, 0.077] | 0.28 |
| 2026-03-13 | 182 | [0.78, 0.111, 0.078, 0.071] | 0.23 |

max over windows of the window-rank-2 alphahat: V1 0.461, V2 0.513; min: V1 0.071, V2 0.056
V1: window-rank-1 minus window-rank-2 alphahat over the 37 windows: min 0.509, median 0.638, max 0.769; rank-1 range 0.663..1.003; Pearson corr(rank-1, rank-2) = 0.809
V2: window-rank-1 minus window-rank-2 alphahat over the 51 windows: min 0.470, median 0.620, max 0.767; rank-1 range 0.674..1.015; Pearson corr(rank-1, rank-2) = 0.794
V2 largest row squared norms (date, sumsq, mean standardised return; median row = 97.1): [('2022-05-11', 6348, -5.83), ('2025-10-10', 5367, -5.38), ('2022-11-09', 3326, -4.27), ('2022-05-09', 2528, -3.8), ('2024-12-09', 2293, -3.59), ('2022-11-10', 1800, 3.13)]
V2 single largest day per direction (date, share of that direction's whole-sample sum of squares): [(1, '2022-05-11', 0.037), (2, '2022-05-11', 0.065), (3, '2024-12-03', 0.207), (4, '2024-12-03', 0.046)]
V2 number of windows with largest single-day share > 0.30 = 8 of 51; log d (V2) = 5.100

### Second referee pass, Part A -- Prop. 3 two-point pairs (data law depends on d_j = C_j d^alpha_j only)

| d | kappa0 | max rel diff of d_j, up-shift pair | max rel diff of d_j, mirror pair (alpha_1 = 1) | mirror partner's alpha_1 | alpha the up-shift partner would need at alpha_1 = 1 | C the down-shift partner would need at the corner (1, C = 1) |
|---|---|---|---|---|---|---|
| 300 | 0.25 | 1.2e-16 | 0.0e+00 | 0.9562 | 1.0438 (> 1: outside class) | 1.2840 (> 1: outside class) |
| 300 | 0.5 | 1.2e-16 | 0.0e+00 | 0.9123 | 1.0877 (> 1: outside class) | 1.6487 (> 1: outside class) |
| 300 | 1.0 | 1.2e-16 | 1.3e-16 | 0.8247 | 1.1753 (> 1: outside class) | 2.7183 (> 1: outside class) |
| 3000 | 0.25 | 3.5e-16 | 1.9e-16 | 0.9688 | 1.0312 (> 1: outside class) | 1.2840 (> 1: outside class) |
| 3000 | 0.5 | 2.3e-16 | 2.5e-16 | 0.9375 | 1.0625 (> 1: outside class) | 1.6487 (> 1: outside class) |
| 3000 | 1.0 | 3.5e-16 | 4.1e-16 | 0.8751 | 1.1249 (> 1: outside class) | 2.7183 (> 1: outside class) |
| 1e+06 | 0.25 | 0.0e+00 | 1.5e-16 | 0.9819 | 1.0181 (> 1: outside class) | 1.2840 (> 1: outside class) |
| 1e+06 | 0.5 | 0.0e+00 | 1.9e-16 | 0.9638 | 1.0362 (> 1: outside class) | 1.6487 (> 1: outside class) |
| 1e+06 | 1.0 | 2.3e-16 | 3.2e-16 | 0.9276 | 1.0724 (> 1: outside class) | 2.7183 (> 1: outside class) |

### Second referee pass, Part B -- ramp bias times theta = log(sinh x / x), x = theta*s*h

| x | theta*B | x^2/6 | x | theta*B / (x^2/6) | theta*B / x |
|---|---|---|---|---|---|
| 0.25 | 0.0104 | 0.0104 | 0.25 | 0.998 | 0.042 |
| 0.5 | 0.0413 | 0.0417 | 0.5 | 0.992 | 0.083 |
| 1.0 | 0.1614 | 0.1667 | 1.0 | 0.969 | 0.161 |
| 2.0 | 0.5952 | 0.6667 | 2.0 | 0.893 | 0.298 |
| 4.0 | 1.9202 | 2.6667 | 4.0 | 0.720 | 0.480 |
| 8.0 | 5.2274 | 10.6667 | 8.0 | 0.490 | 0.653 |
| 16.0 | 12.5343 | 42.6667 | 16.0 | 0.294 | 0.783 |

### Second referee pass, Part C -- filler / duplicate hygiene of the corrected panels

- V2_n_symbols: 164
- V2_price_rows: 1704
- V2_all_consecutive_days: True
- duplicate_open_time_rows_dropped_in_selected_files: 0
- V2_zero_volume_cells: 0
- V2_trades_le_1_cells: 0
- V2_nonpositive_price_cells: 0
- V2_nan_volume_or_trades_cells: 0
- V2_total_exact_zero_return_share: 0.009763974621543044
- V2_n_columns_with_ge_2pct_exact_zero_returns: 9
- V2_n_columns_with_gt_1pct_exact_zero_returns: 60
- V2_min_trades_on_any_exact_zero_return_day: 208
- V2_min_volume_on_any_exact_zero_return_day: 103.531
- top exact-zero-return columns (symbol, share of days, min trades that day): [('PAXGUSDT', 0.0335, 1042), ('BARUSDT', 0.0317, 1135), ('CITYUSDT', 0.0258, 1626), ('RAREUSDT', 0.0241, 321), ('RADUSDT', 0.0241, 1266), ('GTCUSDT', 0.0217, 351), ('FLOWUSDT', 0.0211, 1136), ('XVSUSDT', 0.0211, 1166), ('PSGUSDT', 0.0206, 1613)]
- windows with a single day above 0.30 of some direction's window sum of squares: V1 11 of 37 used (of 51); V2 8 of 51

### Second referee pass, Part D -- independent re-implementation of V1/V2 window statistics (same agent, same data files)

- V2: shape [1703, 164], windows used 51 of 51; max |alphahat diff| vs stored exp4b JSON 1.7e-15; rank-1 minus rank-2 (min, median, max) = [0.47, 0.62, 0.767]; rank-1 range [0.674, 1.015]; rank-2 range [0.056, 0.513]; Pearson(rank-1, rank-2) = 0.794; max row sumsq / median = 65.4; windows with single-day share > 0.30: 8; top-6 row-sumsq days [('2022-05-11', 6348, -5.83), ('2025-10-10', 5367, -5.38), ('2022-11-09', 3326, -4.27), ('2022-05-09', 2528, -3.8), ('2024-12-09', 2293, -3.59), ('2022-11-10', 1800, 3.13)]; top day per direction [(1, '2022-05-11', 0.037), (2, '2022-05-11', 0.065), (3, '2024-12-03', 0.207), (4, '2024-12-03', 0.046)]
- V1: shape [1366, 169], windows used 37 of 51; max |alphahat diff| vs stored exp4b JSON 0.0e+00; rank-1 minus rank-2 (min, median, max) = [0.509, 0.638, 0.769]; rank-1 range [0.663, 1.003]; rank-2 range [0.071, 0.461]; Pearson(rank-1, rank-2) = 0.809; max row sumsq / median = 63.5; windows with single-day share > 0.30: 11; top-6 row-sumsq days [('2022-05-11', 6298, -5.69), ('2025-10-10', 5191, -5.21), ('2022-11-09', 3373, -4.2), ('2022-05-09', 2459, -3.68), ('2024-12-09', 2213, -3.48), ('2022-11-08', 2061, -3.14)]; top day per direction [(1, '2022-05-11', 0.043), (2, '2022-05-11', 0.089), (3, '2024-12-03', 0.222), (4, '2025-10-10', 0.042)]

### Second referee pass, Part E -- probe of (V4-loc), d = 300, sigma = 1.0, u0 = 0.5, h = 0.17, 5 seeds, alpha_1 = 1, C = 1; ONE family, not a test of Theorem L1

| config | T | window n | d^gamma | V4-loc rate d^(a2(u0)-1) | half-exponent rate | mean ‖Qhat_2 - Q_2‖ | mean / max abs M12 = Q_1'Qhat_2 | mean R_2 = Shat_22 / dbar_2 (min) | mean local error alphahat_2 - alpha_2(u0) | 1/log d |
|---|---|---|---|---|---|---|---|---|---|---|
| const05 | 1000 | 340 | 300.0 | 0.0577 | 0.2403 | 0.1365 | 0.0040 / 0.0081 | 1.012 (0.875) | +0.0015 | 0.1753 |
| const05 | 4000 | 1360 | 300.0 | 0.0577 | 0.2403 | 0.0666 | 0.0049 / 0.0111 | 1.049 (1.021) | +0.0083 | 0.1753 |
| const05 | 16000 | 5440 | 300.0 | 0.0577 | 0.2403 | 0.0336 | 0.0017 / 0.0024 | 1.056 (1.036) | +0.0095 | 0.1753 |
| dip | 1000 | 340 | 300.0 | 0.0577 | 0.2403 | 0.0617 | 0.0137 / 0.0287 | 0.980 (0.858) | +0.0878 | 0.1753 |
| dip | 4000 | 1360 | 300.0 | 0.0577 | 0.2403 | 0.0330 | 0.0138 / 0.0302 | 1.016 (0.972) | +0.0946 | 0.1753 |
| dip | 16000 | 5440 | 300.0 | 0.0577 | 0.2403 | 0.0153 | 0.0037 / 0.0071 | 1.030 (1.012) | +0.0970 | 0.1753 |
| peak | 1000 | 340 | 3.1 | 0.5653 | 0.7519 | 0.0763 | 0.0115 / 0.0226 | 0.952 (0.818) | -0.0878 | 0.1753 |
| peak | 4000 | 1360 | 3.1 | 0.5653 | 0.7519 | 0.0383 | 0.0097 / 0.0227 | 1.006 (0.980) | -0.0772 | 0.1753 |
| peak | 16000 | 5440 | 3.1 | 0.5653 | 0.7519 | 0.0187 | 0.0041 / 0.0068 | 1.004 (0.984) | -0.0775 | 0.1753 |