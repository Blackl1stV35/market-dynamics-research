### T1. Rows, exclusions and hygiene (rd2)

| item | BTCUSDT | ETHUSDT |
|---|---|---|
| rows in file | 1,928,160 | 1,928,160 |
| first row (no previous bar) | 1 | 1 |
| calendar-gap rows (previous bar not 60 s earlier) | 0 | 0 |
| filler rows (volume = 0 or count <= 1) | 245 | 149 |
|   of which volume = 0 | 244 | 149 |
|   of which count <= 1 with volume > 0 | 1 | 0 |
| non-filler rows directly after a filler run (return would span > 1 min) | 9 | 10 |
| total excluded rows | 255 | 160 |
| valid rows used | 1,927,905 | 1,928,000 |
| valid rows with exactly zero return (kept; sensitivity in T8) | 39,122 | 23,396 |
| valid rows with exactly zero flow | 35 | 1 |
| calendar days | 1,339 | 1,339 |
| days with rows != 1440 | 0 | 0 |
| duplicate timestamps | 0 | 0 |
| duplicated consecutive bars (all / with volume > 0) | 235 / 0 | 139 / 0 |
| filler rows on weekends (share; weekend share of all rows = 0.286) | 0.000 | 0.000 |
| filler days (UTC, rows) | {'2023-09-12': 19, '2023-11-10': 99, '2024-10-28': 89, '2025-01-14': 2, '2025-01-29': 17, '2025-08-29': 19} | {'2023-09-12': 19, '2023-11-14': 3, '2024-10-28': 89, '2025-01-14': 3, '2025-01-29': 17, '2025-08-29': 18} |
| valid rows by year | {'2023': 525479, '2024': 526948, '2025': 525558, '2026': 349920} | {'2023': 525575, '2024': 526948, '2025': 525557, '2026': 349920} |
| 2026 = Jan-Aug only: days present, share of all valid rows | 243, 0.182 | 243, 0.181 |
| largest single bar's share of the sum of squared returns (top 10 / top 100 bars) | 0.0030 (0.018 / 0.052) | 0.0100 (0.031 / 0.075) |
| largest single bar's share of the sum of squared flow (top 10 / top 100 bars) | 0.0043 (0.026 / 0.115) | 0.0031 (0.018 / 0.077) |
| largest single day's share of the sum of squared returns (average day = 0.00075) | ('2024-08-05', 0.014420350648070982) | ('2025-02-03', 0.02649901516305332) |
| returns: sd, excess kurtosis | 6.72e-04, 117 | 8.90e-04, 386 |
| flow (base units): sd, excess kurtosis, mean/sd | 134.9, 469, -0.0061 | 1797.8, 251, -0.0137 |
| corr(flow, same-minute return): base / USD flow | 0.626 / 0.636 | 0.632 / 0.609 |
| flow autocorrelation lags 1/2/5/15/60 | [0.143, 0.05, 0.014, 0.008, 0.003] | [0.152, 0.059, 0.019, 0.009, 0.004] |
| corr(flow_t, return_(t-1)) ; corr(return_t, flow_(t-1)) | 0.157 ; -0.011 | 0.160 ; -0.018 |

by year (valid rows, sd of return, sd of flow, mean flow / sd, corr(flow, return), share of exactly-zero returns):

| symbol | year | n | sd return | sd flow | mean flow/sd | corr | zero-return share |
|---|---|---|---|---|---|---|---|
| BTCUSDT | 2023 | 525,479 | 6.17e-04 | 196.4 | -0.0043 | 0.720 | 0.0306 |
| BTCUSDT | 2024 | 526,948 | 7.66e-04 | 124.2 | -0.0105 | 0.688 | 0.0090 |
| BTCUSDT | 2025 | 525,558 | 6.40e-04 | 84.2 | -0.0119 | 0.601 | 0.0198 |
| BTCUSDT | 2026 | 349,920 | 6.46e-04 | 92.1 | 0.0024 | 0.580 | 0.0225 |
| ETHUSDT | 2023 | 525,575 | 6.75e-04 | 1367.3 | -0.0077 | 0.695 | 0.0246 |
| ETHUSDT | 2024 | 526,948 | 9.27e-04 | 1282.8 | -0.0252 | 0.655 | 0.0058 |
| ETHUSDT | 2025 | 525,557 | 1.05e-03 | 2269.8 | -0.0195 | 0.632 | 0.0047 |
| ETHUSDT | 2026 | 349,920 | 8.57e-04 | 2187.1 | -0.0020 | 0.631 | 0.0141 |

### T3. Regime variances and the Rigobon rank-condition diagnostics, pooled sample (rd3)

Variance ratios are regime j over regime i for the pair shown; 'eig' are the two generalised eigenvalues of Sigma_i^-1 Sigma_j, i.e. the structural variance ratios of the two shocks; the rank condition needs them distinct; log gap = ln(hi/lo) (biased upward under equality because the eigenvalues are sorted); brackets are block-bootstrap 95% intervals (B = 1000, 3-day blocks).

**BTCUSDT**

| design | n per regime | sd return per regime (bp) | sd flow per regime | pair | return var ratio | flow var ratio | ln(flow ratio / return ratio) [95%] (z) | eig lo, hi | log gap [2.5, 97.5] |
|---|---|---|---|---|---|---|---|---|---|
| sessions3 | 642,680, 482,017, 803,208 | 5.70, 6.05, 7.77 | 111, 127, 156 | 0-1 | 1.13 [1.05, 1.23] | 1.31 [1.17, 1.49] | 0.150 [0.053, 0.246] (z = +3.0) | 1.07, 1.32 | 0.204 [0.105, 0.322] |
| sessions3 | 642,680, 482,017, 803,208 | 5.70, 6.05, 7.77 | 111, 127, 156 | 0-2 | 1.86 [1.72, 2.01] | 1.99 [1.77, 2.23] | 0.067 [-0.032, 0.169] (z = +1.3) | 1.81, 1.99 | 0.096 [0.028, 0.222] |
| sessions3 | 642,680, 482,017, 803,208 | 5.70, 6.05, 7.77 | 111, 127, 156 | 1-2 | 1.65 [1.50, 1.81] | 1.52 [1.34, 1.70] | -0.083 [-0.171, 0.003] (z = -1.9) | 1.51, 1.68 | 0.110 [0.026, 0.229] |
| asia_vs_us2 | 642,680, 642,528 | 5.70, 8.03 | 111, 163 | 0-1 | 1.98 [1.82, 2.16] | 2.18 [1.92, 2.45] | 0.095 [-0.012, 0.188] (z = +1.9) | 1.93, 2.19 | 0.127 [0.033, 0.243] |
| weekend2 | 1,376,386, 551,519 | 7.34, 4.84 | 147, 98 | 0-1 | 0.43 [0.37, 0.51] | 0.45 [0.37, 0.53] | 0.026 [-0.139, 0.195] (z = +0.3) | 0.43, 0.45 | 0.035 [0.012, 0.263] |
| trailvol3 | 653,729, 605,157, 625,760 | 3.42, 5.29, 9.84 | 71, 112, 189 | 0-1 | 2.40 [2.29, 2.51] | 2.45 [2.12, 2.78] | 0.022 [-0.109, 0.142] (z = +0.4) | 2.39, 2.47 | 0.029 [0.009, 0.185] |
| trailvol3 | 653,729, 605,157, 625,760 | 3.42, 5.29, 9.84 | 71, 112, 189 | 0-2 | 8.29 [7.58, 9.03] | 7.01 [5.97, 8.04] | -0.167 [-0.325, -0.028] (z = -2.2) | 6.47, 8.29 | 0.248 [0.131, 0.435] |
| trailvol3 | 653,729, 605,157, 625,760 | 3.42, 5.29, 9.84 | 71, 112, 189 | 1-2 | 3.46 [3.20, 3.73] | 2.86 [2.57, 3.15] | -0.190 [-0.297, -0.081] (z = -3.4) | 2.62, 3.46 | 0.277 [0.169, 0.401] |
| trailvol_extremes2 | 653,729, 625,760 | 3.42, 9.84 | 71, 189 | 0-1 | 8.29 [7.59, 9.12] | 7.01 [6.07, 8.13] | -0.167 [-0.315, -0.018] (z = -2.2) | 6.47, 8.29 | 0.248 [0.125, 0.419] |
| topofhour2 | 674,734, 96,398 | 6.81, 7.31 | 138, 145 | 0-1 | 1.15 [1.09, 1.22] | 1.12 [0.98, 1.26] | -0.034 [-0.138, 0.072] (z = -0.6) | 1.09, 1.15 | 0.054 [0.014, 0.187] |
| funding2 | 28,117, 4,015 | 7.65, 6.70 | 148, 135 | 0-1 | 0.77 [0.66, 0.88] | 0.83 [0.64, 1.06] | 0.075 [-0.150, 0.283] (z = +0.7) | 0.76, 0.92 | 0.185 [0.050, 0.437] |

**ETHUSDT**

| design | n per regime | sd return per regime (bp) | sd flow per regime | pair | return var ratio | flow var ratio | ln(flow ratio / return ratio) [95%] (z) | eig lo, hi | log gap [2.5, 97.5] |
|---|---|---|---|---|---|---|---|---|---|
| sessions3 | 642,681, 482,013, 803,306 | 8.09, 7.93, 10.00 | 1534, 1747, 2011 | 0-1 | 0.96 [0.80, 1.14] | 1.30 [1.17, 1.44] | 0.300 [0.156, 0.456] (z = +3.9) | 0.90, 1.32 | 0.392 [0.207, 0.593] |
| sessions3 | 642,681, 482,013, 803,306 | 8.09, 7.93, 10.00 | 1534, 1747, 2011 | 0-2 | 1.53 [1.26, 1.84] | 1.72 [1.57, 1.89] | 0.118 [-0.027, 0.279] (z = +1.5) | 1.43, 1.72 | 0.185 [0.060, 0.385] |
| sessions3 | 642,681, 482,013, 803,306 | 8.09, 7.93, 10.00 | 1534, 1747, 2011 | 1-2 | 1.59 [1.46, 1.73] | 1.32 [1.20, 1.45] | -0.181 [-0.255, -0.103] (z = -4.7) | 1.28, 1.62 | 0.237 [0.141, 0.334] |
| asia_vs_us2 | 642,681, 642,626 | 8.09, 10.34 | 1534, 2104 | 0-1 | 1.63 [1.34, 1.97] | 1.88 [1.72, 2.07] | 0.142 [-0.001, 0.294] (z = +1.9) | 1.52, 1.88 | 0.215 [0.070, 0.405] |
| weekend2 | 1,376,481, 551,519 | 9.54, 7.04 | 1905, 1498 | 0-1 | 0.54 [0.45, 0.64] | 0.62 [0.53, 0.71] | 0.129 [-0.010, 0.267] (z = +1.8) | 0.52, 0.62 | 0.177 [0.043, 0.353] |
| trailvol3 | 651,525, 601,034, 632,212 | 4.75, 7.01, 12.93 | 1076, 1524, 2497 | 0-1 | 2.18 [2.08, 2.28] | 2.01 [1.84, 2.19] | -0.083 [-0.149, -0.018] (z = -2.5) | 1.96, 2.19 | 0.109 [0.039, 0.192] |
| trailvol3 | 651,525, 601,034, 632,212 | 4.75, 7.01, 12.93 | 1076, 1524, 2497 | 0-2 | 7.42 [6.55, 8.42] | 5.39 [4.85, 6.00] | -0.321 [-0.442, -0.196] (z = -5.1) | 4.97, 7.58 | 0.422 [0.280, 0.572] |
| trailvol3 | 651,525, 601,034, 632,212 | 4.75, 7.01, 12.93 | 1076, 1524, 2497 | 1-2 | 3.40 [3.04, 3.83] | 2.68 [2.48, 2.91] | -0.238 [-0.344, -0.139] (z = -4.5) | 2.53, 3.46 | 0.313 [0.201, 0.444] |
| trailvol_extremes2 | 651,525, 632,212 | 4.75, 12.93 | 1076, 2497 | 0-1 | 7.42 [6.59, 8.40] | 5.39 [4.88, 5.97] | -0.321 [-0.441, -0.200] (z = -5.2) | 4.97, 7.58 | 0.422 [0.280, 0.569] |
| topofhour2 | 674,774, 96,399 | 8.95, 9.72 | 1831, 1983 | 0-1 | 1.18 [1.09, 1.29] | 1.17 [1.03, 1.36] | -0.006 [-0.117, 0.108] (z = -0.1) | 1.10, 1.19 | 0.076 [0.033, 0.198] |
| funding2 | 28,117, 4,016 | 10.08, 8.63 | 2112, 1801 | 0-1 | 0.73 [0.61, 0.85] | 0.73 [0.47, 1.03] | -0.007 [-0.334, 0.281] (z = -0.0) | 0.72, 0.76 | 0.049 [0.032, 0.495] |

Log eigenvalue gap of the first-last pair by calendar year (point [bootstrap 95%]):

| symbol | design | pooled | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| BTCUSDT | sessions3 | 0.10 [0.03, 0.22] | 0.08 [0.03, 0.28] | 0.13 [0.03, 0.27] | 0.15 [0.04, 0.32] | 0.05 [0.01, 0.25] |
| BTCUSDT | asia_vs_us2 | 0.13 [0.03, 0.24] | 0.08 [0.03, 0.25] | 0.17 [0.05, 0.30] | 0.15 [0.05, 0.32] | 0.04 [0.02, 0.24] |
| BTCUSDT | weekend2 | 0.04 [0.01, 0.26] | 0.03 [0.02, 0.28] | 0.15 [0.03, 0.37] | 0.15 [0.04, 0.34] | 0.14 [0.05, 0.37] |
| BTCUSDT | trailvol3 | 0.25 [0.13, 0.44] | 0.51 [0.25, 0.80] | 0.17 [0.13, 0.26] | 0.35 [0.17, 0.52] | 0.26 [0.04, 0.53] |
| BTCUSDT | trailvol_extremes2 | 0.25 [0.13, 0.42] | 0.51 [0.26, 0.80] | 0.17 [0.13, 0.25] | 0.35 [0.17, 0.54] | 0.26 [0.04, 0.52] |
| BTCUSDT | topofhour2 | 0.05 [0.01, 0.19] | 0.04 [0.02, 0.25] | 0.11 [0.04, 0.33] | 0.05 [0.01, 0.25] | 0.13 [0.04, 0.32] |
| BTCUSDT | funding2 | 0.19 [0.05, 0.44] | skipped (too few bars) | skipped (too few bars) | skipped (too few bars) | skipped (too few bars) |
| ETHUSDT | sessions3 | 0.19 [0.06, 0.38] | 0.08 [0.02, 0.33] | 0.24 [0.09, 0.47] | 0.23 [0.06, 0.63] | 0.09 [0.03, 0.23] |
| ETHUSDT | asia_vs_us2 | 0.22 [0.07, 0.40] | 0.11 [0.02, 0.38] | 0.27 [0.11, 0.50] | 0.27 [0.06, 0.70] | 0.11 [0.03, 0.26] |
| ETHUSDT | weekend2 | 0.18 [0.04, 0.35] | 0.06 [0.03, 0.37] | 0.07 [0.04, 0.38] | 0.21 [0.04, 0.52] | 0.14 [0.06, 0.44] |
| ETHUSDT | trailvol3 | 0.42 [0.28, 0.57] | 0.53 [0.31, 0.76] | 0.24 [0.18, 0.38] | 0.49 [0.25, 0.75] | 0.36 [0.11, 0.61] |
| ETHUSDT | trailvol_extremes2 | 0.42 [0.28, 0.57] | 0.53 [0.31, 0.75] | 0.24 [0.18, 0.37] | 0.49 [0.26, 0.75] | 0.36 [0.11, 0.57] |
| ETHUSDT | topofhour2 | 0.08 [0.03, 0.20] | 0.29 [0.08, 0.54] | 0.19 [0.04, 0.39] | 0.07 [0.03, 0.32] | 0.13 [0.03, 0.33] |
| ETHUSDT | funding2 | 0.05 [0.03, 0.49] | skipped (too few bars) | skipped (too few bars) | skipped (too few bars) | skipped (too few bars) |

### T4. Regime means: standardised regime-mean differences of flow (d_x) and return (d_y), last regime minus first, in units of the pooled regime sd (rd3)

Point +/- block-bootstrap standard error (3-day blocks, B = 1000). Regime-mean/sd of flow for each regime (pooled) are in the JSON.

| symbol | design | d_x pooled | d_x 2023 | d_x 2024 | d_x 2025 | d_x 2026 |
|---|---|---|---|---|---|---|
| BTCUSDT | sessions3 | +0.0020 +/- 0.0022 | +0.0013 +/- 0.0039 | -0.0025 +/- 0.0045 | +0.0038 +/- 0.0048 | +0.0121 +/- 0.0058 |
| BTCUSDT | asia_vs_us2 | +0.0005 +/- 0.0022 | -0.0006 +/- 0.0041 | -0.0035 +/- 0.0050 | +0.0003 +/- 0.0049 | +0.0130 +/- 0.0059 |
| BTCUSDT | weekend2 | +0.0049 +/- 0.0025 | +0.0070 +/- 0.0046 | +0.0087 +/- 0.0041 | +0.0047 +/- 0.0046 | -0.0070 +/- 0.0069 |
| BTCUSDT | trailvol3 | -0.0104 +/- 0.0030 | -0.0083 +/- 0.0059 | -0.0184 +/- 0.0048 | -0.0157 +/- 0.0053 | +0.0035 +/- 0.0083 |
| BTCUSDT | trailvol_extremes2 | -0.0104 +/- 0.0030 | -0.0083 +/- 0.0062 | -0.0184 +/- 0.0047 | -0.0157 +/- 0.0053 | +0.0035 +/- 0.0082 |
| BTCUSDT | topofhour2 | +0.0002 +/- 0.0036 | -0.0002 +/- 0.0062 | +0.0007 +/- 0.0066 | +0.0063 +/- 0.0085 | -0.0085 +/- 0.0098 |
| BTCUSDT | funding2 | +0.0397 +/- 0.0163 | skipped | skipped | skipped | skipped |
| ETHUSDT | sessions3 | -0.0008 +/- 0.0023 | -0.0014 +/- 0.0042 | -0.0075 +/- 0.0048 | -0.0019 +/- 0.0049 | +0.0075 +/- 0.0055 |
| ETHUSDT | asia_vs_us2 | -0.0026 +/- 0.0024 | -0.0042 +/- 0.0045 | -0.0102 +/- 0.0054 | -0.0049 +/- 0.0053 | +0.0091 +/- 0.0059 |
| ETHUSDT | weekend2 | +0.0059 +/- 0.0026 | +0.0051 +/- 0.0049 | +0.0161 +/- 0.0049 | +0.0065 +/- 0.0047 | -0.0022 +/- 0.0072 |
| ETHUSDT | trailvol3 | -0.0221 +/- 0.0030 | -0.0106 +/- 0.0056 | -0.0379 +/- 0.0050 | -0.0306 +/- 0.0046 | -0.0066 +/- 0.0068 |
| ETHUSDT | trailvol_extremes2 | -0.0221 +/- 0.0027 | -0.0106 +/- 0.0054 | -0.0379 +/- 0.0049 | -0.0306 +/- 0.0045 | -0.0066 +/- 0.0067 |
| ETHUSDT | topofhour2 | +0.0007 +/- 0.0041 | -0.0019 +/- 0.0065 | +0.0076 +/- 0.0074 | +0.0050 +/- 0.0093 | -0.0100 +/- 0.0107 |
| ETHUSDT | funding2 | +0.0079 +/- 0.0157 | skipped | skipped | skipped | skipped |

| symbol | design | d_y pooled | d_y 2023 | d_y 2024 | d_y 2025 | d_y 2026 |
|---|---|---|---|---|---|---|
| BTCUSDT | sessions3 | +0.0016 +/- 0.0014 | +0.0035 +/- 0.0026 | +0.0001 +/- 0.0028 | +0.0009 +/- 0.0030 | +0.0027 +/- 0.0033 |
| BTCUSDT | asia_vs_us2 | +0.0014 +/- 0.0015 | +0.0022 +/- 0.0028 | -0.0003 +/- 0.0031 | +0.0006 +/- 0.0034 | +0.0045 +/- 0.0038 |
| BTCUSDT | weekend2 | -0.0002 +/- 0.0013 | +0.0002 +/- 0.0023 | -0.0010 +/- 0.0022 | +0.0011 +/- 0.0029 | -0.0011 +/- 0.0039 |
| BTCUSDT | trailvol3 | +0.0008 +/- 0.0016 | +0.0013 +/- 0.0031 | +0.0011 +/- 0.0027 | +0.0010 +/- 0.0028 | -0.0007 +/- 0.0048 |
| BTCUSDT | trailvol_extremes2 | +0.0008 +/- 0.0016 | +0.0013 +/- 0.0032 | +0.0011 +/- 0.0027 | +0.0010 +/- 0.0027 | -0.0007 +/- 0.0048 |
| BTCUSDT | topofhour2 | -0.0011 +/- 0.0034 | +0.0004 +/- 0.0061 | -0.0029 +/- 0.0054 | +0.0081 +/- 0.0082 | -0.0133 +/- 0.0076 |
| BTCUSDT | funding2 | +0.0923 +/- 0.0165 | skipped | skipped | skipped | skipped |
| ETHUSDT | sessions3 | +0.0003 +/- 0.0015 | +0.0006 +/- 0.0027 | -0.0021 +/- 0.0028 | -0.0004 +/- 0.0033 | +0.0049 +/- 0.0034 |
| ETHUSDT | asia_vs_us2 | -0.0001 +/- 0.0017 | -0.0014 +/- 0.0029 | -0.0022 +/- 0.0032 | -0.0016 +/- 0.0035 | +0.0076 +/- 0.0038 |
| ETHUSDT | weekend2 | +0.0006 +/- 0.0014 | -0.0000 +/- 0.0025 | +0.0014 +/- 0.0024 | +0.0017 +/- 0.0031 | -0.0015 +/- 0.0041 |
| ETHUSDT | trailvol3 | -0.0008 +/- 0.0017 | +0.0019 +/- 0.0029 | +0.0016 +/- 0.0028 | -0.0037 +/- 0.0028 | -0.0024 +/- 0.0042 |
| ETHUSDT | trailvol_extremes2 | -0.0008 +/- 0.0016 | +0.0019 +/- 0.0029 | +0.0016 +/- 0.0029 | -0.0037 +/- 0.0028 | -0.0024 +/- 0.0041 |
| ETHUSDT | topofhour2 | -0.0027 +/- 0.0036 | +0.0038 +/- 0.0059 | -0.0010 +/- 0.0061 | -0.0003 +/- 0.0082 | -0.0178 +/- 0.0084 |
| ETHUSDT | funding2 | +0.0550 +/- 0.0165 | skipped | skipped | skipped | skipped |

Mean flow / regime sd of each regime, pooled sample (point [bootstrap 95%]):

| symbol | design | regime 0 | regime 1 | regime 2 |
|---|---|---|---|---|
| BTCUSDT | sessions3 | -0.0090 [-0.0125, -0.0053] | -0.0058 [-0.0093, -0.0022] | -0.0047 [-0.0086, -0.0006] |
| BTCUSDT | asia_vs_us2 | -0.0090 [-0.0128, -0.0054] | -0.0057 [-0.0096, -0.0019] |  |
| BTCUSDT | weekend2 | -0.0067 [-0.0100, -0.0034] | -0.0039 [-0.0082, 0.0005] |  |
| BTCUSDT | trailvol3 | -0.0037 [-0.0070, -0.0005] | -0.0061 [-0.0095, -0.0026] | -0.0093 [-0.0136, -0.0049] |
| BTCUSDT | trailvol_extremes2 | -0.0037 [-0.0071, -0.0005] | -0.0093 [-0.0136, -0.0047] |  |
| BTCUSDT | topofhour2 | -0.0046 [-0.0082, -0.0012] | -0.0042 [-0.0104, 0.0029] |  |
| BTCUSDT | funding2 | +0.0085 [-0.0043, 0.0198] | +0.0511 [0.0199, 0.0800] |  |
| ETHUSDT | sessions3 | -0.0151 [-0.0192, -0.0115] | -0.0151 [-0.0189, -0.0110] | -0.0122 [-0.0159, -0.0083] |
| ETHUSDT | asia_vs_us2 | -0.0151 [-0.0189, -0.0112] | -0.0133 [-0.0173, -0.0094] |  |
| ETHUSDT | weekend2 | -0.0144 [-0.0176, -0.0114] | -0.0116 [-0.0159, -0.0075] |  |
| ETHUSDT | trailvol3 | -0.0066 [-0.0099, -0.0033] | -0.0134 [-0.0169, -0.0101] | -0.0198 [-0.0240, -0.0154] |
| ETHUSDT | trailvol_extremes2 | -0.0066 [-0.0097, -0.0033] | -0.0198 [-0.0240, -0.0158] |  |
| ETHUSDT | topofhour2 | -0.0137 [-0.0173, -0.0103] | -0.0120 [-0.0196, -0.0047] |  |
| ETHUSDT | funding2 | +0.0001 [-0.0108, 0.0124] | +0.0088 [-0.0213, 0.0433] |  |

Largest single UTC day's share of a regime's sum of squared returns / flow (pooled; an average day is 1/1339 = 0.00075):

| symbol | design | max day share, returns, per regime | max day share, flow, per regime |
|---|---|---|---|
| BTCUSDT | sessions3 | 0.0282, 0.0216, 0.0135 | 0.0204, 0.0210, 0.0163 |
| BTCUSDT | asia_vs_us2 | 0.0282, 0.0146 | 0.0204, 0.0180 |
| BTCUSDT | weekend2 | 0.0169, 0.0289 | 0.0127, 0.0393 |
| BTCUSDT | trailvol3 | 0.0047, 0.0041, 0.0207 | 0.0454, 0.0145, 0.0168 |
| BTCUSDT | trailvol_extremes2 | 0.0047, 0.0207 | 0.0454, 0.0168 |
| BTCUSDT | topofhour2 | 0.0136, 0.0252 | 0.0146, 0.0324 |
| BTCUSDT | funding2 | 0.0618, 0.0153 | 0.0268, 0.0528 |
| ETHUSDT | sessions3 | 0.0852, 0.0192, 0.0163 | 0.0144, 0.0144, 0.0123 |
| ETHUSDT | asia_vs_us2 | 0.0852, 0.0179 | 0.0144, 0.0137 |
| ETHUSDT | weekend2 | 0.0323, 0.0316 | 0.0076, 0.0342 |
| ETHUSDT | trailvol3 | 0.0037, 0.0065, 0.0383 | 0.0109, 0.0105, 0.0106 |
| ETHUSDT | trailvol_extremes2 | 0.0037, 0.0383 | 0.0109, 0.0106 |
| ETHUSDT | topofhour2 | 0.0131, 0.0292 | 0.0088, 0.0525 |
| ETHUSDT | funding2 | 0.0529, 0.0195 | 0.1489, 0.0747 |

### T5a. Proposition D drift tolerance re-derived for the note's system (rd4 part A, fresh code)

Zero-drift recomputation: h = 0.06: (b^, c^, p^, q^) = (0.3120, -0.1969, -1.8226, 0.8879); h = 0.03: (b^, c^, p^, q^) = (0.3405, -0.1986, -1.8050, 0.8960); h = 0.01: (b^, c^, p^, q^) = (0.3489, -0.1998, -1.8005, 0.8995).

eta_f drift in regime 2 at h = 0.03: m_f = 0.01: q^ = 1.235; m_f = 0.05: q^ = 2.587; m_f = 0.2: q^ = 7.604. eta_r drift: m_r = 0.05: p^ = -4.758; m_r = 0.2: p^ = -13.525.

| h | sd_x, sd_y of the note's system | p~, q~ (dimensionless strengths) | dVx~, dVy~ | eta_f drift moving q^ by 10% (shock units; % of regime-2 eta_f sd; first-order prediction) | resulting shift of the flow-mean difference in units of sd_x | std-coordinate formula 0.1 abs(q~) abs(dVy~) | eta_r drift moving p^ by 10% (shock units; % of regime-2 eta_r sd) | resulting shift of return-mean difference / sd_y | formula 0.1 abs(p~) abs(dVx~) |
|---|---|---|---|---|---|---|---|---|---|
| 0.06 | 0.0572, 0.0741 | -0.0795, 0.0864 | -0.598, 0.663 | 0.00539; 0.695%; 0.00518 | 0.00534 | 0.00573 | 0.00594; 0.400% | 0.00454 | 0.00475 |
| 0.03 | 0.0283, 0.0368 | -0.0392, 0.0431 | -0.632, 0.653 | 0.00264; 0.341%; 0.00262 | 0.00263 | 0.00281 | 0.00305; 0.206% | 0.00233 | 0.00248 |
| 0.02 | 0.0188, 0.0245 | -0.0261, 0.0287 | -0.638, 0.651 | 0.00176; 0.227%; 0.00175 | 0.00174 | 0.00187 | 0.00204; 0.138% | 0.00156 | 0.00166 |
| 0.01 | 0.0094, 0.0122 | -0.0130, 0.0143 | -0.642, 0.650 | 0.00088; 0.113%; 0.00088 | 0.00087 | 0.00093 | 0.00102; 0.069% | 0.00078 | 0.00084 |

### T5b. Observed regime-mean differences against the 10% drift tolerance at the data's own variance contrast (rd4 part B)

Curvature strengths kappa used: note system at h = 0.03: {'p_tilde_abs': 0.03919301959755145, 'q_tilde_abs': 0.04306292414077356}; square-root-law reference (|b~| = |c~| = 0.6, kappa = 0.6 h / 4) for h = 0.03, 0.1, 0.3, 1: [0.0045, 0.015, 0.045, 0.15]. T = 0.1 kappa |dV~| in units of the overall sd; 'obs' = |regime-mean difference|/overall sd, first minus last regime; se = block-bootstrap standard error.

| symbol | design | stratum | obs flow | se | T_flow note | T_flow sqrt h=0.3 | obs/T (note) | obs/T (sqrt h=0.3) | se/T (note) | obs return | se | T_return note | obs/T (note) | se/T (note) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BTCUSDT | sessions3 | pooled | 0.0020 | 0.0022 | 0.00265 | 0.00277 | 0.76 | 0.72 | 0.81 | 0.0016 | 0.0014 | 0.00260 | 0.62 | 0.55 |
| BTCUSDT | asia_vs_us2 | pooled | 0.0005 | 0.0022 | 0.00305 | 0.00319 | 0.17 | 0.16 | 0.74 | 0.0015 | 0.0015 | 0.00311 | 0.47 | 0.48 |
| BTCUSDT | weekend2 | pooled | 0.0045 | 0.0025 | 0.00291 | 0.00304 | 1.56 | 1.49 | 0.85 | 0.0002 | 0.0013 | 0.00258 | 0.06 | 0.51 |
| BTCUSDT | trailvol3 | pooled | 0.0110 | 0.0030 | 0.00812 | 0.00849 | 1.36 | 1.30 | 0.37 | 0.0009 | 0.0016 | 0.00659 | 0.14 | 0.24 |
| BTCUSDT | trailvol_extremes2 | pooled | 0.0110 | 0.0030 | 0.00812 | 0.00849 | 1.36 | 1.30 | 0.37 | 0.0009 | 0.0016 | 0.00659 | 0.14 | 0.24 |
| BTCUSDT | topofhour2 | pooled | 0.0002 | 0.0036 | 0.00068 | 0.00071 | 0.25 | 0.24 | 5.24 | 0.0011 | 0.0034 | 0.00047 | 2.41 | 7.11 |
| BTCUSDT | funding2 | pooled | 0.0416 | 0.0163 | 0.00129 | 0.00135 | 32.18 | 30.80 | 12.62 | 0.0988 | 0.0165 | 0.00081 | 122.05 | 20.33 |
| ETHUSDT | sessions3 | pooled | 0.0008 | 0.0023 | 0.00188 | 0.00196 | 0.41 | 0.40 | 1.23 | 0.0003 | 0.0015 | 0.00205 | 0.13 | 0.74 |
| ETHUSDT | asia_vs_us2 | pooled | 0.0027 | 0.0024 | 0.00225 | 0.00235 | 1.19 | 1.13 | 1.08 | 0.0001 | 0.0017 | 0.00251 | 0.05 | 0.67 |
| ETHUSDT | weekend2 | pooled | 0.0056 | 0.0026 | 0.00226 | 0.00236 | 2.49 | 2.39 | 1.15 | 0.0006 | 0.0014 | 0.00168 | 0.36 | 0.85 |
| ETHUSDT | trailvol3 | pooled | 0.0236 | 0.0030 | 0.00787 | 0.00822 | 3.00 | 2.87 | 0.38 | 0.0009 | 0.0017 | 0.00616 | 0.15 | 0.28 |
| ETHUSDT | trailvol_extremes2 | pooled | 0.0236 | 0.0027 | 0.00787 | 0.00822 | 3.00 | 2.87 | 0.35 | 0.0009 | 0.0016 | 0.00616 | 0.15 | 0.26 |
| ETHUSDT | topofhour2 | pooled | 0.0007 | 0.0041 | 0.00078 | 0.00081 | 0.90 | 0.86 | 5.31 | 0.0029 | 0.0036 | 0.00070 | 4.08 | 5.15 |
| ETHUSDT | funding2 | pooled | 0.0086 | 0.0157 | 0.00148 | 0.00155 | 5.83 | 5.58 | 10.61 | 0.0580 | 0.0165 | 0.00148 | 39.26 | 11.20 |

All strata (pooled + years), ratio obs/T with the note's curvature strength, min / median / max over the rows of each design:

| symbol | design | rows | flow obs/T min, median, max | return obs/T min, median, max | flow se/T min, median, max |
|---|---|---|---|---|---|
| BTCUSDT | sessions3 | 5 | 0.38, 1.07, 5.36 | 0.03, 0.62, 1.37 | 0.81, 1.68, 2.62 |
| BTCUSDT | asia_vs_us2 | 5 | 0.11, 0.17, 5.08 | 0.10, 0.47, 2.19 | 0.74, 1.45, 2.33 |
| BTCUSDT | weekend2 | 5 | 1.45, 2.32, 2.70 | 0.06, 0.30, 0.55 | 0.85, 1.52, 2.82 |
| BTCUSDT | trailvol3 | 5 | 0.48, 1.36, 2.53 | 0.11, 0.16, 0.21 | 0.37, 0.64, 1.05 |
| BTCUSDT | trailvol_extremes2 | 5 | 0.48, 1.36, 2.53 | 0.11, 0.16, 0.21 | 0.37, 0.64, 1.04 |
| BTCUSDT | topofhour2 | 5 | 0.25, 0.91, 10.60 | 1.36, 3.62, 43.44 | 5.24, 11.97, 15.86 |
| BTCUSDT | funding2 | 1 | 32.18, 32.18, 32.18 | 122.05, 122.05, 122.05 | 12.62, 12.62, 12.62 |
| ETHUSDT | sessions3 | 5 | 0.41, 1.21, 4.81 | 0.13, 0.25, 2.31 | 1.23, 2.30, 3.22 |
| ETHUSDT | asia_vs_us2 | 5 | 1.19, 2.65, 5.26 | 0.05, 0.73, 3.10 | 1.08, 2.19, 2.76 |
| ETHUSDT | weekend2 | 5 | 1.25, 2.49, 5.33 | 0.00, 0.51, 1.13 | 1.15, 2.14, 4.21 |
| ETHUSDT | trailvol3 | 5 | 0.89, 3.00, 5.34 | 0.15, 0.37, 0.67 | 0.38, 0.66, 0.85 |
| ETHUSDT | trailvol_extremes2 | 5 | 0.89, 3.00, 5.34 | 0.15, 0.37, 0.67 | 0.35, 0.65, 0.84 |
| ETHUSDT | topofhour2 | 5 | 0.90, 7.30, 15.88 | 0.47, 2.53, 118.15 | 5.31, 12.07, 16.80 |
| ETHUSDT | funding2 | 1 | 5.83, 5.83, 5.83 | 39.26, 39.26, 39.26 | 10.61, 10.61, 10.61 |

### T6. Shock size relative to the operating point (rd4 part C): h = sd(shock) / operating-point scale under several mappings

| symbol | stratum | mean flow / sd | h (op = abs mean flow) | h (op = median abs flow) | h (op = mean abs flow) | h (op = 99th pct of abs flow) | h return (op = median abs return) | h return (op = mean abs return) |
|---|---|---|---|---|---|---|---|---|
| BTCUSDT | pooled | -0.0061 | 165.1 | 6.58 | 2.60 | 0.278 | 2.55 | 1.63 |
| BTCUSDT | 2023 | -0.0043 | 234.7 | 5.98 | 2.58 | 0.292 | 2.77 | 1.73 |
| BTCUSDT | 2024 | -0.0105 | 95.4 | 5.30 | 2.26 | 0.252 | 2.33 | 1.56 |
| BTCUSDT | 2025 | -0.0119 | 84.0 | 5.60 | 2.35 | 0.252 | 2.50 | 1.60 |
| BTCUSDT | 2026 | +0.0024 | 414.3 | 6.83 | 2.65 | 0.263 | 2.57 | 1.62 |
| ETHUSDT | pooled | -0.0137 | 73.2 | 6.05 | 2.47 | 0.263 | 2.56 | 1.65 |
| ETHUSDT | 2023 | -0.0077 | 129.7 | 5.38 | 2.42 | 0.286 | 2.68 | 1.71 |
| ETHUSDT | 2024 | -0.0252 | 39.6 | 5.26 | 2.28 | 0.258 | 2.32 | 1.58 |
| ETHUSDT | 2025 | -0.0195 | 51.4 | 5.57 | 2.32 | 0.255 | 2.38 | 1.60 |
| ETHUSDT | 2026 | -0.0020 | 506.9 | 6.74 | 2.57 | 0.253 | 2.68 | 1.67 |

### T6b. Sign symmetry of E[return | flow] (rd4 part D)

Bins of abs flow at the 0/50/80/95/99/100% quantiles; m+ = mean same-minute return over bars with flow in the bin, m- = the mirrored negative-flow bin; an odd conditional mean has m+ + m- = 0. A = m+ + m-, shown relative to (m+ - m-)/2, with block-bootstrap sd.

| symbol | bin | n(+) / n(-) | m+ | m- | A / ((m+ - m-)/2) | boot sd of A / ((m+ - m-)/2) |
|---|---|---|---|---|---|---|
| BTCUSDT | 0 | 477,991 / 485,926 | 1.144e-04 | -1.056e-04 | +0.0799 | 0.0091 |
| BTCUSDT | 1 | 282,735 / 295,636 | 3.322e-04 | -3.212e-04 | +0.0336 | 0.0044 |
| BTCUSDT | 2 | 141,536 / 147,650 | 6.170e-04 | -5.978e-04 | +0.0316 | 0.0040 |
| BTCUSDT | 3 | 38,113 / 39,003 | 1.132e-03 | -1.089e-03 | +0.0392 | 0.0065 |
| BTCUSDT | 4 | 9,652 / 9,628 | 2.305e-03 | -2.364e-03 | -0.0252 | 0.0153 |
| ETHUSDT | 0 | 479,905 / 484,094 | 1.377e-04 | -1.264e-04 | +0.0856 | 0.0093 |
| ETHUSDT | 1 | 285,351 / 293,049 | 4.098e-04 | -3.927e-04 | +0.0425 | 0.0045 |
| ETHUSDT | 2 | 141,369 / 147,831 | 7.785e-04 | -7.555e-04 | +0.0300 | 0.0051 |
| ETHUSDT | 3 | 37,426 / 39,694 | 1.469e-03 | -1.387e-03 | +0.0572 | 0.0073 |
| ETHUSDT | 4 | 8,978 / 10,302 | 3.116e-03 | -3.133e-03 | -0.0054 | 0.0160 |

### T7. Linear structural slopes (Theorem A), Rigobon estimates in standardised coordinates with block-bootstrap 95% intervals (rd5)

b~ = return-per-flow slope in sd units (price impact), c~ = flow-per-return slope in sd units, bc = their product (invariant to units; stability needs |bc| < 1). S = 2 designs: closed-form eigen solution; S = 3 designs: least squares on 9 moments. OLS reference (simultaneity-biased): y on x slope = x on y slope = corr in these coordinates.

**b~ (impact), BTCUSDT**

| design | pooled | 2023 | 2024 | 2025 | 2026 | share of pooled bootstrap draws with a stable root |
|---|---|---|---|---|---|---|
| sessions3 | 0.49 [0.37, 0.65] | 0.53 [-0.34, 0.88] | 0.35 [0.14, 0.48] | 0.36 [0.24, 0.45] | 0.29 [0.19, 0.40] | 1.00 |
| asia_vs_us2 | 0.48 [0.15, 0.83] | 0.85 [-0.74, 0.95] | 0.38 [0.16, 0.62] | 0.11 [-0.56, 0.87] | 1.03 [-0.84, 0.98] | 1.00 |
| weekend2 | 0.45 [-0.56, 0.89] | 0.73 [-0.63, 0.94] | 0.53 [-0.34, 0.91] | 0.50 [-0.49, 0.85] | 0.56 [-0.75, 0.92] | 1.00 |
| trailvol3 | 0.08 [-0.14, 0.23] | 0.31 [0.18, 0.38] | 0.23 [-0.81, 0.92] | 0.22 [0.10, 0.29] | 0.28 [0.07, 0.54] | 1.00 |
| trailvol_extremes2 | 0.08 [-0.58, 0.24] | 0.34 [0.15, 0.41] | 0.91 [-0.91, 1.00] | 0.22 [0.10, 0.29] | 0.27 [-0.13, 0.62] | 1.00 |
| topofhour2 | 0.04 [-0.75, 0.92] | 0.67 [-0.73, 0.92] | 0.88 [-0.87, 0.99] | 0.30 [-0.61, 0.88] | 0.05 [-0.87, 0.96] | 1.00 |
| funding2 | -0.25 [-0.88, 0.99] | skipped | skipped | skipped | skipped | 1.00 |

**b~ (impact), ETHUSDT**

| design | pooled | 2023 | 2024 | 2025 | 2026 | share of pooled bootstrap draws with a stable root |
|---|---|---|---|---|---|---|
| sessions3 | 0.43 [0.32, 0.50] | 0.43 [0.25, 0.60] | 0.42 [0.25, 0.68] | 0.50 [0.34, 0.56] | 0.37 [0.24, 0.50] | 1.00 |
| asia_vs_us2 | 0.60 [-0.12, 0.91] | 0.42 [-0.42, 0.91] | 0.48 [0.35, 0.85] | 0.66 [-0.67, 0.89] | 0.66 [-0.78, 0.96] | 1.00 |
| weekend2 | 0.49 [0.16, 0.79] | -0.19 [-0.66, 0.90] | -0.66 [-0.71, 0.95] | 0.57 [-0.49, 0.88] | 0.66 [-0.80, 0.95] | 1.00 |
| trailvol3 | 0.24 [0.12, 0.31] | 0.38 [0.30, 0.44] | -0.30 [-0.81, 0.95] | 0.28 [0.07, 0.37] | 0.32 [0.12, 0.42] | 1.00 |
| trailvol_extremes2 | 0.24 [0.14, 0.30] | 0.40 [0.30, 0.47] | -0.48 [-0.92, 0.97] | 0.27 [0.04, 0.36] | 0.32 [0.06, 0.41] | 1.00 |
| topofhour2 | -0.80 [-0.80, 0.96] | 0.35 [-0.02, 0.51] | -0.70 [-0.94, 1.00] | -0.89 [-0.78, 0.94] | 0.17 [-0.47, 0.82] | 1.00 |
| funding2 | 0.89 [-0.64, 0.91] | skipped | skipped | skipped | skipped | 1.00 |

**c~ (flow response), BTCUSDT**

| design | pooled | 2023 | 2024 | 2025 | 2026 | share of pooled bootstrap draws with a stable root |
|---|---|---|---|---|---|---|
| sessions3 | 0.19 [-0.06, 0.33] | 0.30 [-0.39, 0.86] | 0.44 [0.30, 0.59] | 0.31 [0.21, 0.42] | 0.34 [0.24, 0.44] | 1.00 |
| asia_vs_us2 | 0.20 [-0.46, 0.50] | -0.40 [-0.84, 0.97] | 0.42 [0.09, 0.59] | 0.52 [-0.52, 0.86] | -0.92 [-0.79, 0.90] | 1.00 |
| weekend2 | 0.24 [-0.63, 0.90] | -0.02 [-0.68, 0.93] | 0.25 [-0.60, 0.83] | 0.14 [-0.54, 0.87] | 0.04 [-0.76, 0.93] | 1.00 |
| trailvol3 | 0.56 [0.45, 0.71] | 0.53 [0.46, 0.64] | 0.52 [-0.66, 0.95] | 0.44 [0.36, 0.55] | 0.35 [0.01, 0.53] | 1.00 |
| trailvol_extremes2 | 0.57 [0.43, 0.88] | 0.51 [0.44, 0.64] | -0.58 [-0.93, 0.97] | 0.44 [0.37, 0.56] | 0.37 [-0.06, 0.69] | 1.00 |
| topofhour2 | 0.61 [-0.77, 0.92] | 0.08 [-0.74, 0.99] | -0.45 [-0.83, 0.96] | 0.37 [-0.62, 0.90] | 0.54 [-0.73, 0.89] | 1.00 |
| funding2 | 0.75 [-0.84, 0.94] | skipped | skipped | skipped | skipped | 1.00 |

**c~ (flow response), ETHUSDT**

| design | pooled | 2023 | 2024 | 2025 | 2026 | share of pooled bootstrap draws with a stable root |
|---|---|---|---|---|---|---|
| sessions3 | 0.27 [0.19, 0.39] | 0.38 [0.15, 0.55] | 0.31 [-0.07, 0.47] | 0.19 [0.11, 0.40] | 0.33 [0.20, 0.46] | 1.00 |
| asia_vs_us2 | 0.07 [-0.67, 0.68] | 0.39 [-0.54, 0.85] | 0.26 [-0.47, 0.41] | -0.02 [-0.63, 0.95] | -0.01 [-0.75, 0.92] | 1.00 |
| weekend2 | 0.21 [-0.32, 0.53] | 0.78 [-0.53, 0.93] | 0.92 [-0.81, 0.94] | 0.09 [-0.61, 0.90] | -0.06 [-0.76, 0.95] | 1.00 |
| trailvol3 | 0.46 [0.39, 0.57] | 0.43 [0.37, 0.52] | 0.79 [-0.93, 0.97] | 0.43 [0.31, 0.64] | 0.39 [0.27, 0.59] | 1.00 |
| trailvol_extremes2 | 0.46 [0.39, 0.56] | 0.42 [0.35, 0.52] | 0.86 [-0.93, 0.99] | 0.43 [0.31, 0.66] | 0.39 [0.29, 0.62] | 1.00 |
| topofhour2 | 0.97 [-0.91, 0.96] | 0.48 [0.28, 0.75] | 0.92 [-0.92, 0.99] | 1.00 [-0.87, 0.98] | 0.51 [-0.33, 0.84] | 1.00 |
| funding2 | -0.69 [-0.74, 0.95] | skipped | skipped | skipped | skipped | 1.00 |

**b~ c~, BTCUSDT**

| design | pooled | 2023 | 2024 | 2025 | 2026 | share of pooled bootstrap draws with a stable root |
|---|---|---|---|---|---|---|
| sessions3 | 0.10 [-0.04, 0.12] | 0.16 [-0.55, 0.18] | 0.16 [0.08, 0.16] | 0.11 [0.09, 0.11] | 0.10 [0.08, 0.11] | 1.00 |
| asia_vs_us2 | 0.10 [-0.49, 0.12] | -0.34 [-0.89, 0.18] | 0.16 [0.01, 0.16] | 0.06 [-0.72, 0.11] | -0.95 [-0.89, 0.10] | 1.00 |
| weekend2 | 0.11 [-0.71, 0.13] | -0.01 [-0.77, 0.18] | 0.13 [-0.63, 0.16] | 0.07 [-0.66, 0.11] | 0.02 [-0.84, 0.10] | 1.00 |
| trailvol3 | 0.05 [-0.10, 0.10] | 0.16 [0.11, 0.18] | 0.12 [-0.83, 0.15] | 0.10 [0.05, 0.11] | 0.10 [-0.04, 0.11] | 1.00 |
| trailvol_extremes2 | 0.04 [-0.57, 0.10] | 0.17 [0.10, 0.19] | -0.53 [-0.95, 0.05] | 0.10 [0.05, 0.11] | 0.10 [-0.20, 0.11] | 1.00 |
| topofhour2 | 0.02 [-0.82, 0.13] | 0.05 [-0.89, 0.19] | -0.39 [-0.93, 0.16] | 0.11 [-0.68, 0.12] | 0.03 [-0.88, 0.11] | 1.00 |
| funding2 | -0.19 [-0.91, 0.12] | skipped | skipped | skipped | skipped | 1.00 |

**b~ c~, ETHUSDT**

| design | pooled | 2023 | 2024 | 2025 | 2026 | share of pooled bootstrap draws with a stable root |
|---|---|---|---|---|---|---|
| sessions3 | 0.12 [0.09, 0.13] | 0.16 [0.08, 0.17] | 0.13 [-0.06, 0.14] | 0.09 [0.06, 0.13] | 0.12 [0.10, 0.13] | 1.00 |
| asia_vs_us2 | 0.04 [-0.73, 0.10] | 0.16 [-0.68, 0.17] | 0.12 [-0.53, 0.15] | -0.02 [-0.79, 0.12] | -0.01 [-0.87, 0.12] | 1.00 |
| weekend2 | 0.10 [-0.32, 0.13] | -0.15 [-0.76, 0.17] | -0.60 [-0.84, 0.14] | 0.05 [-0.73, 0.13] | -0.04 [-0.84, 0.13] | 1.00 |
| trailvol3 | 0.11 [0.07, 0.12] | 0.16 [0.15, 0.17] | -0.23 [-0.90, 0.09] | 0.12 [0.04, 0.12] | 0.12 [0.07, 0.13] | 1.00 |
| trailvol_extremes2 | 0.11 [0.08, 0.12] | 0.17 [0.15, 0.17] | -0.42 [-0.95, -0.01] | 0.12 [0.03, 0.12] | 0.12 [0.03, 0.13] | 1.00 |
| topofhour2 | -0.78 [-0.91, 0.13] | 0.17 [-0.08, 0.18] | -0.64 [-0.95, 0.13] | -0.90 [-0.89, 0.13] | 0.09 [-0.66, 0.13] | 1.00 |
| funding2 | -0.61 [-0.79, 0.15] | skipped | skipped | skipped | skipped | 1.00 |

Bootstrap interval widths (95% CI upper - lower) of b~ and of b~ c~ and share of draws with a stable root, pooled sample:

| symbol | design | width b~ | width c~ | width bc | OLS y-on-x, x-on-y | S=3 LS residual rms |
|---|---|---|---|---|---|---|
| BTCUSDT | sessions3 | 0.28 | 0.39 | 0.16 | 0.626, 0.626 | 0.0010 |
| BTCUSDT | asia_vs_us2 | 0.68 | 0.96 | 0.61 | 0.624, 0.621 | n/a |
| BTCUSDT | weekend2 | 1.45 | 1.53 | 0.83 | 0.626, 0.626 | n/a |
| BTCUSDT | trailvol3 | 0.37 | 0.26 | 0.20 | 0.635, 0.615 | 0.0004 |
| BTCUSDT | trailvol_extremes2 | 0.83 | 0.45 | 0.68 | 0.655, 0.612 | n/a |
| BTCUSDT | topofhour2 | 1.68 | 1.69 | 0.94 | 0.626, 0.632 | n/a |
| BTCUSDT | funding2 | 1.87 | 1.78 | 1.03 | 0.677, 0.632 | n/a |
| ETHUSDT | sessions3 | 0.18 | 0.21 | 0.04 | 0.632, 0.632 | 0.0059 |
| ETHUSDT | asia_vs_us2 | 1.03 | 1.35 | 0.83 | 0.644, 0.621 | n/a |
| ETHUSDT | weekend2 | 0.63 | 0.85 | 0.45 | 0.632, 0.632 | n/a |
| ETHUSDT | trailvol3 | 0.19 | 0.19 | 0.05 | 0.633, 0.630 | 0.0007 |
| ETHUSDT | trailvol_extremes2 | 0.16 | 0.17 | 0.04 | 0.650, 0.621 | n/a |
| ETHUSDT | topofhour2 | 1.76 | 1.87 | 1.03 | 0.631, 0.647 | n/a |
| ETHUSDT | funding2 | 1.54 | 1.69 | 0.94 | 0.649, 0.696 | n/a |

Three-regime designs: pairwise S = 2 estimates (stability across regime pairs), pooled, point [bootstrap 95%]:

| symbol | design | pair | b~ | c~ | share of draws with stable root |
|---|---|---|---|---|---|
| BTCUSDT | sessions3 | 0-1 | 0.49 [0.38, 0.68] | 0.19 [-0.10, 0.32] | 1.00 |
| BTCUSDT | sessions3 | 0-2 | 0.55 [-0.66, 0.91] | 0.13 [-0.62, 0.90] | 1.00 |
| BTCUSDT | sessions3 | 1-2 | 0.45 [0.15, 0.74] | 0.25 [-0.24, 0.54] | 1.00 |
| BTCUSDT | trailvol3 | 0-1 | 0.17 [-0.48, 0.78] | 0.49 [-0.46, 0.87] | 1.00 |
| BTCUSDT | trailvol3 | 0-2 | 0.08 [-0.56, 0.26] | 0.57 [0.43, 0.84] | 1.00 |
| BTCUSDT | trailvol3 | 1-2 | 0.09 [-0.23, 0.21] | 0.56 [0.46, 0.73] | 1.00 |
| ETHUSDT | sessions3 | 0-1 | 0.43 [0.36, 0.49] | 0.25 [0.18, 0.34] | 1.00 |
| ETHUSDT | sessions3 | 0-2 | 0.62 [-0.59, 0.94] | 0.04 [-0.74, 0.88] | 1.00 |
| ETHUSDT | sessions3 | 1-2 | 0.30 [0.20, 0.38] | 0.42 [0.35, 0.51] | 1.00 |
| ETHUSDT | trailvol3 | 0-1 | 0.20 [-0.33, 0.35] | 0.50 [0.33, 0.87] | 1.00 |
| ETHUSDT | trailvol3 | 0-2 | 0.24 [0.11, 0.30] | 0.46 [0.39, 0.57] | 1.00 |
| ETHUSDT | trailvol3 | 1-2 | 0.25 [0.09, 0.34] | 0.45 [0.37, 0.60] | 1.00 |

### T8. Sensitivities of the pooled slope estimates (rd5)

| symbol | variant | design | b~ point [CI] | c~ point [CI] | bc point [CI] |
|---|---|---|---|---|---|
| BTCUSDT | baseline (base-unit flow, 3-day blocks) | sessions3 | 0.49 [0.37, 0.65] | 0.19 [-0.06, 0.33] | 0.10 [-0.04, 0.12] |
| BTCUSDT | baseline (base-unit flow, 3-day blocks) | asia_vs_us2 | 0.48 [0.15, 0.83] | 0.20 [-0.46, 0.50] | 0.10 [-0.49, 0.12] |
| BTCUSDT | baseline (base-unit flow, 3-day blocks) | weekend2 | 0.45 [-0.56, 0.89] | 0.24 [-0.63, 0.90] | 0.11 [-0.71, 0.13] |
| BTCUSDT | baseline (base-unit flow, 3-day blocks) | trailvol_extremes2 | 0.08 [-0.58, 0.24] | 0.57 [0.43, 0.88] | 0.04 [-0.57, 0.10] |
| BTCUSDT | usd_weighted_flow | sessions3 | 0.38 [0.16, 0.54] | 0.33 [0.15, 0.53] | 0.13 [0.05, 0.13] |
| BTCUSDT | usd_weighted_flow | asia_vs_us2 | -0.78 [-0.90, 0.99] | 0.94 [-0.92, 0.98] | -0.73 [-0.95, 0.10] |
| BTCUSDT | usd_weighted_flow | weekend2 | 0.34 [-0.63, 0.89] | 0.37 [-0.60, 0.91] | 0.13 [-0.72, 0.13] |
| BTCUSDT | usd_weighted_flow | trailvol_extremes2 | 0.17 [-0.06, 0.26] | 0.52 [0.45, 0.69] | 0.09 [-0.04, 0.12] |
| BTCUSDT | blocks_7_days | sessions3 | 0.49 [0.35, 0.65] | 0.19 [-0.07, 0.35] | 0.10 [-0.05, 0.12] |
| BTCUSDT | blocks_7_days | asia_vs_us2 | 0.48 [-0.20, 0.84] | 0.20 [-0.41, 0.74] | 0.10 [-0.51, 0.12] |
| BTCUSDT | blocks_7_days | weekend2 | 0.45 [-0.67, 0.90] | 0.24 [-0.68, 0.92] | 0.11 [-0.78, 0.13] |
| BTCUSDT | blocks_7_days | trailvol_extremes2 | 0.08 [-0.64, 0.86] | 0.57 [-0.50, 0.89] | 0.04 [-0.70, 0.11] |
| BTCUSDT | exact_zero_return_bars_removed | sessions3 | 0.49 [0.36, 0.64] | 0.19 [-0.05, 0.35] | 0.10 [-0.03, 0.12] |
| BTCUSDT | exact_zero_return_bars_removed | asia_vs_us2 | 0.48 [-0.08, 0.84] | 0.20 [-0.49, 0.64] | 0.10 [-0.58, 0.12] |
| BTCUSDT | exact_zero_return_bars_removed | weekend2 | 0.46 [-0.60, 0.89] | 0.23 [-0.62, 0.89] | 0.11 [-0.72, 0.13] |
| BTCUSDT | exact_zero_return_bars_removed | trailvol_extremes2 | 0.08 [-0.51, 0.24] | 0.57 [0.43, 0.85] | 0.04 [-0.49, 0.10] |
| BTCUSDT | winsorised_99.9pct | sessions3 | 0.39 [0.34, 0.44] | 0.33 [0.28, 0.38] | 0.13 [0.12, 0.13] |
| BTCUSDT | winsorised_99.9pct | asia_vs_us2 | 0.50 [0.44, 0.59] | 0.20 [0.08, 0.29] | 0.10 [0.05, 0.12] |
| BTCUSDT | winsorised_99.9pct | weekend2 | 0.43 [-0.53, 0.87] | 0.29 [-0.56, 0.88] | 0.12 [-0.73, 0.13] |
| BTCUSDT | winsorised_99.9pct | trailvol_extremes2 | 0.10 [-0.30, 0.24] | 0.57 [0.45, 0.80] | 0.06 [-0.26, 0.11] |
| ETHUSDT | baseline (base-unit flow, 3-day blocks) | sessions3 | 0.43 [0.32, 0.50] | 0.27 [0.19, 0.39] | 0.12 [0.09, 0.13] |
| ETHUSDT | baseline (base-unit flow, 3-day blocks) | asia_vs_us2 | 0.60 [-0.12, 0.91] | 0.07 [-0.67, 0.68] | 0.04 [-0.73, 0.10] |
| ETHUSDT | baseline (base-unit flow, 3-day blocks) | weekend2 | 0.49 [0.16, 0.79] | 0.21 [-0.32, 0.53] | 0.10 [-0.32, 0.13] |
| ETHUSDT | baseline (base-unit flow, 3-day blocks) | trailvol_extremes2 | 0.24 [0.14, 0.30] | 0.46 [0.39, 0.56] | 0.11 [0.08, 0.12] |
| ETHUSDT | usd_weighted_flow | sessions3 | 0.42 [0.29, 0.52] | 0.25 [0.12, 0.39] | 0.10 [0.06, 0.12] |
| ETHUSDT | usd_weighted_flow | asia_vs_us2 | 0.61 [-0.70, 0.92] | 0.02 [-0.72, 0.94] | 0.01 [-0.84, 0.09] |
| ETHUSDT | usd_weighted_flow | weekend2 | 0.62 [-0.79, 0.93] | -0.03 [-0.74, 0.95] | -0.02 [-0.84, 0.12] |
| ETHUSDT | usd_weighted_flow | trailvol_extremes2 | 0.24 [0.13, 0.31] | 0.43 [0.36, 0.54] | 0.10 [0.07, 0.11] |
| ETHUSDT | blocks_7_days | sessions3 | 0.43 [0.31, 0.50] | 0.27 [0.19, 0.40] | 0.12 [0.09, 0.13] |
| ETHUSDT | blocks_7_days | asia_vs_us2 | 0.60 [-0.50, 0.86] | 0.07 [-0.51, 0.87] | 0.04 [-0.64, 0.10] |
| ETHUSDT | blocks_7_days | weekend2 | 0.49 [0.37, 0.69] | 0.21 [-0.16, 0.34] | 0.10 [-0.12, 0.13] |
| ETHUSDT | blocks_7_days | trailvol_extremes2 | 0.24 [0.10, 0.30] | 0.46 [0.39, 0.58] | 0.11 [0.06, 0.12] |
| ETHUSDT | exact_zero_return_bars_removed | sessions3 | 0.43 [0.33, 0.50] | 0.27 [0.19, 0.38] | 0.12 [0.09, 0.13] |
| ETHUSDT | exact_zero_return_bars_removed | asia_vs_us2 | 0.60 [-0.56, 0.85] | 0.07 [-0.48, 0.87] | 0.04 [-0.66, 0.10] |
| ETHUSDT | exact_zero_return_bars_removed | weekend2 | 0.49 [0.28, 0.78] | 0.21 [-0.30, 0.43] | 0.10 [-0.35, 0.13] |
| ETHUSDT | exact_zero_return_bars_removed | trailvol_extremes2 | 0.24 [0.12, 0.30] | 0.46 [0.39, 0.57] | 0.11 [0.07, 0.12] |
| ETHUSDT | winsorised_99.9pct | sessions3 | 0.41 [0.37, 0.46] | 0.30 [0.25, 0.34] | 0.12 [0.11, 0.13] |
| ETHUSDT | winsorised_99.9pct | asia_vs_us2 | 0.71 [0.58, 0.90] | -0.13 [-0.60, 0.09] | -0.09 [-0.62, 0.05] |
| ETHUSDT | winsorised_99.9pct | weekend2 | 0.37 [-0.41, 0.82] | 0.34 [-0.42, 0.82] | 0.13 [-0.66, 0.13] |
| ETHUSDT | winsorised_99.9pct | trailvol_extremes2 | 0.21 [0.12, 0.27] | 0.49 [0.43, 0.56] | 0.10 [0.07, 0.12] |

### T9. Diagnostic output of the Proposition D mean channel (NOT curvature estimates), rd5

(p~, q~) are the dimensionless curvature strengths the mean map would return from the regime-mean differences of the first and last regime given the estimated (b~, c~); dm_f, dm_r are the structural-shock mean differences in units of the pooled structural sd (they contain any curvature contribution). Point [bootstrap 95%].

| symbol | design | stratum | p~ | q~ | dm_f (sd) | dm_r (sd) |
|---|---|---|---|---|---|---|
| BTCUSDT | sessions3 | pooled | +0.001 [-0.002, +0.004] | +0.003 [-0.003, +0.009] | +0.0019 [-0.0024, +0.0063] | +0.0008 [-0.0018, +0.0031] |
| BTCUSDT | sessions3 | 2023 | +0.004 [-0.001, +0.011] | +0.000 [-0.009, +0.009] | +0.0003 [-0.0091, +0.0069] | +0.0039 [-0.0009, +0.0082] |
| BTCUSDT | sessions3 | 2024 | +0.002 [-0.004, +0.009] | -0.005 [-0.016, +0.009] | -0.0033 [-0.0123, +0.0056] | +0.0012 [-0.0028, +0.0055] |
| BTCUSDT | sessions3 | 2025 | -0.001 [-0.010, +0.009] | +0.005 [-0.007, +0.018] | +0.0041 [-0.0056, +0.0125] | -0.0005 [-0.0059, +0.0046] |
| BTCUSDT | sessions3 | 2026 | -0.002 [-0.012, +0.009] | +0.021 [+0.005, +0.044] | +0.0132 [+0.0026, +0.0238] | -0.0009 [-0.0068, +0.0049] |
| BTCUSDT | asia_vs_us2 | pooled | +0.002 [-0.001, +0.004] | +0.000 [-0.006, +0.007] | +0.0002 [-0.0044, +0.0047] | +0.0015 [-0.0014, +0.0042] |
| BTCUSDT | asia_vs_us2 | 2023 | +0.003 [-0.003, +0.009] | +0.000 [-0.011, +0.012] | +0.0002 [-0.0100, +0.0078] | +0.0038 [-0.0023, +0.0076] |
| BTCUSDT | asia_vs_us2 | 2024 | +0.001 [-0.003, +0.007] | -0.006 [-0.017, +0.007] | -0.0044 [-0.0131, +0.0049] | +0.0014 [-0.0025, +0.0058] |
| BTCUSDT | asia_vs_us2 | 2025 | +0.001 [-0.009, +0.012] | +0.000 [-0.010, +0.011] | +0.0001 [-0.0097, +0.0091] | +0.0006 [-0.0054, +0.0069] |
| BTCUSDT | asia_vs_us2 | 2026 | -0.016 [-0.019, +0.035] | +0.029 [+0.002, +0.050] | +0.0099 [+0.0018, +0.0251] | -0.0092 [-0.0123, +0.0137] |
| BTCUSDT | weekend2 | pooled | +0.003 [-0.005, +0.008] | -0.007 [-0.013, -0.001] | +0.0057 [+0.0006, +0.0108] | -0.0030 [-0.0067, +0.0025] |
| BTCUSDT | weekend2 | 2023 | +0.007 [-0.008, +0.013] | -0.010 [-0.025, +0.001] | +0.0069 [-0.0007, +0.0177] | -0.0071 [-0.0108, +0.0038] |
| BTCUSDT | weekend2 | 2024 | +0.007 [-0.004, +0.012] | -0.011 [-0.021, -0.003] | +0.0106 [+0.0024, +0.0194] | -0.0075 [-0.0142, +0.0025] |
| BTCUSDT | weekend2 | 2025 | +0.002 [-0.006, +0.009] | -0.006 [-0.017, +0.006] | +0.0049 [-0.0042, +0.0132] | -0.0015 [-0.0068, +0.0041] |
| BTCUSDT | weekend2 | 2026 | -0.005 [-0.021, +0.022] | +0.012 [-0.008, +0.044] | -0.0071 [-0.0195, +0.0058] | +0.0034 [-0.0085, +0.0093] |
| BTCUSDT | trailvol3 | pooled | +0.001 [-0.001, +0.003] | -0.006 [-0.009, -0.003] | -0.0141 [-0.0196, -0.0079] | +0.0018 [-0.0014, +0.0049] |
| BTCUSDT | trailvol3 | 2023 | +0.002 [+0.000, +0.005] | -0.005 [-0.010, -0.000] | -0.0126 [-0.0253, -0.0004] | +0.0047 [+0.0003, +0.0090] |
| BTCUSDT | trailvol3 | 2024 | +0.003 [-0.008, +0.012] | -0.011 [-0.016, -0.006] | -0.0257 [-0.0346, -0.0079] | +0.0062 [-0.0091, +0.0269] |
| BTCUSDT | trailvol3 | 2025 | +0.003 [+0.000, +0.006] | -0.009 [-0.014, -0.005] | -0.0199 [-0.0311, -0.0100] | +0.0050 [+0.0001, +0.0101] |
| BTCUSDT | trailvol3 | 2026 | -0.001 [-0.005, +0.003] | +0.002 [-0.005, +0.012] | +0.0044 [-0.0095, +0.0211] | -0.0019 [-0.0090, +0.0053] |
| BTCUSDT | trailvol_extremes2 | pooled | +0.001 [-0.004, +0.003] | -0.006 [-0.009, -0.004] | -0.0141 [-0.0196, -0.0081] | +0.0017 [-0.0042, +0.0054] |
| BTCUSDT | trailvol_extremes2 | 2023 | +0.003 [+0.000, +0.005] | -0.005 [-0.010, +0.000] | -0.0125 [-0.0251, +0.0001] | +0.0050 [+0.0004, +0.0092] |
| BTCUSDT | trailvol_extremes2 | 2024 | +0.011 [-0.011, +0.014] | -0.011 [-0.017, -0.005] | -0.0122 [-0.0339, -0.0052] | +0.0237 [-0.0119, +0.0301] |
| BTCUSDT | trailvol_extremes2 | 2025 | +0.003 [+0.000, +0.005] | -0.009 [-0.014, -0.005] | -0.0199 [-0.0303, -0.0099] | +0.0050 [+0.0004, +0.0094] |
| BTCUSDT | trailvol_extremes2 | 2026 | -0.001 [-0.005, +0.004] | +0.002 [-0.005, +0.011] | +0.0044 [-0.0106, +0.0194] | -0.0018 [-0.0091, +0.0064] |
| BTCUSDT | topofhour2 | pooled | -0.009 [-0.175, +0.132] | +0.005 [-0.042, +0.051] | +0.0011 [-0.0064, +0.0079] | -0.0011 [-0.0079, +0.0054] |
| BTCUSDT | topofhour2 | 2023 | +0.007 [-0.415, +0.472] | -0.003 [-0.574, +0.442] | -0.0002 [-0.0125, +0.0102] | +0.0007 [-0.0112, +0.0112] |
| BTCUSDT | topofhour2 | 2024 | -0.017 [-0.221, +0.171] | -0.003 [-0.083, +0.103] | -0.0004 [-0.0119, +0.0159] | -0.0048 [-0.0148, +0.0083] |
| BTCUSDT | topofhour2 | 2025 | +0.031 [-0.103, +0.285] | +0.023 [-0.093, +0.183] | +0.0040 [-0.0131, +0.0226] | +0.0072 [-0.0092, +0.0236] |
| BTCUSDT | topofhour2 | 2026 | -0.165 [-2.159, +1.271] | -0.005 [-0.193, +0.084] | -0.0012 [-0.0236, +0.0185] | -0.0133 [-0.0287, +0.0039] |
| BTCUSDT | funding2 | pooled | -0.529 [-4.147, +2.566] | +0.108 [-0.540, +0.268] | -0.0395 [-0.0731, +0.0792] | +0.0871 [+0.0501, +0.1225] |
| ETHUSDT | sessions3 | pooled | +0.001 [-0.003, +0.005] | -0.002 [-0.010, +0.008] | -0.0010 [-0.0054, +0.0036] | +0.0007 [-0.0018, +0.0033] |
| ETHUSDT | sessions3 | 2023 | +0.002 [-0.003, +0.007] | -0.003 [-0.014, +0.009] | -0.0022 [-0.0108, +0.0062] | +0.0016 [-0.0023, +0.0057] |
| ETHUSDT | sessions3 | 2024 | +0.002 [-0.006, +0.010] | -0.019 [-0.049, +0.007] | -0.0083 [-0.0176, +0.0015] | +0.0013 [-0.0032, +0.0067] |
| ETHUSDT | sessions3 | 2025 | +0.001 [-0.010, +0.011] | -0.005 [-0.057, +0.061] | -0.0020 [-0.0100, +0.0086] | +0.0006 [-0.0051, +0.0055] |
| ETHUSDT | sessions3 | 2026 | +0.004 [-0.003, +0.014] | +0.010 [-0.004, +0.029] | +0.0070 [-0.0027, +0.0177] | +0.0028 [-0.0021, +0.0089] |
| ETHUSDT | asia_vs_us2 | pooled | +0.002 [-0.002, +0.006] | -0.005 [-0.014, +0.005] | -0.0027 [-0.0071, +0.0021] | +0.0018 [-0.0014, +0.0051] |
| ETHUSDT | asia_vs_us2 | 2023 | +0.000 [-0.008, +0.005] | -0.005 [-0.017, +0.006] | -0.0046 [-0.0130, +0.0038] | +0.0004 [-0.0050, +0.0054] |
| ETHUSDT | asia_vs_us2 | 2024 | +0.004 [-0.002, +0.012] | -0.021 [-0.046, -0.002] | -0.0113 [-0.0208, -0.0013] | +0.0035 [-0.0013, +0.0110] |
| ETHUSDT | asia_vs_us2 | 2025 | +0.003 [-0.019, +0.011] | -0.011 [-0.060, +0.020] | -0.0049 [-0.0152, +0.0054] | +0.0020 [-0.0090, +0.0081] |
| ETHUSDT | asia_vs_us2 | 2026 | +0.003 [-0.006, +0.031] | +0.015 [-0.004, +0.042] | +0.0091 [-0.0029, +0.0199] | +0.0023 [-0.0046, +0.0130] |
| ETHUSDT | weekend2 | pooled | +0.005 [-0.001, +0.011] | -0.010 [-0.020, -0.003] | +0.0065 [+0.0014, +0.0122] | -0.0029 [-0.0059, +0.0004] |
| ETHUSDT | weekend2 | 2023 | -0.002 [-0.013, +0.014] | -0.011 [-0.040, +0.007] | +0.0070 [-0.0039, +0.0152] | +0.0008 [-0.0078, +0.0043] |
| ETHUSDT | weekend2 | 2024 | -0.017 [-0.019, +0.021] | -0.021 [-0.037, -0.011] | +0.0185 [+0.0077, +0.0293] | +0.0079 [-0.0197, +0.0098] |
| ETHUSDT | weekend2 | 2025 | +0.005 [-0.014, +0.017] | -0.012 [-0.028, +0.006] | +0.0067 [-0.0028, +0.0163] | -0.0027 [-0.0083, +0.0051] |
| ETHUSDT | weekend2 | 2026 | +0.000 [-0.019, +0.098] | +0.006 [-0.026, +0.086] | -0.0022 [-0.0140, +0.0108] | -0.0001 [-0.0103, +0.0060] |
| ETHUSDT | trailvol3 | pooled | +0.003 [+0.001, +0.005] | -0.013 [-0.015, -0.010] | -0.0274 [-0.0329, -0.0207] | +0.0050 [+0.0009, +0.0082] |
| ETHUSDT | trailvol3 | 2023 | +0.004 [+0.002, +0.007] | -0.007 [-0.012, -0.002] | -0.0151 [-0.0261, -0.0040] | +0.0072 [+0.0027, +0.0110] |
| ETHUSDT | trailvol3 | 2024 | -0.006 [-0.018, +0.024] | -0.024 [-0.029, -0.018] | -0.0515 [-0.0609, -0.0189] | -0.0079 [-0.0184, +0.0493] |
| ETHUSDT | trailvol3 | 2025 | +0.003 [-0.002, +0.007] | -0.017 [-0.023, -0.012] | -0.0364 [-0.0454, -0.0267] | +0.0054 [-0.0026, +0.0107] |
| ETHUSDT | trailvol3 | 2026 | -0.000 [-0.004, +0.004] | -0.003 [-0.009, +0.003] | -0.0070 [-0.0186, +0.0061] | -0.0004 [-0.0069, +0.0061] |
| ETHUSDT | trailvol_extremes2 | pooled | +0.003 [+0.001, +0.005] | -0.013 [-0.015, -0.010] | -0.0275 [-0.0333, -0.0219] | +0.0049 [+0.0012, +0.0080] |
| ETHUSDT | trailvol_extremes2 | 2023 | +0.004 [+0.002, +0.007] | -0.007 [-0.012, -0.002] | -0.0150 [-0.0258, -0.0042] | +0.0075 [+0.0032, +0.0115] |
| ETHUSDT | trailvol_extremes2 | 2024 | -0.011 [-0.022, +0.025] | -0.024 [-0.029, -0.018] | -0.0506 [-0.0591, -0.0185] | -0.0122 [-0.0217, +0.0503] |
| ETHUSDT | trailvol_extremes2 | 2025 | +0.003 [-0.002, +0.007] | -0.017 [-0.022, -0.012] | -0.0364 [-0.0452, -0.0273] | +0.0052 [-0.0038, +0.0109] |
| ETHUSDT | trailvol_extremes2 | 2026 | -0.000 [-0.004, +0.004] | -0.003 [-0.009, +0.003] | -0.0070 [-0.0194, +0.0067] | -0.0004 [-0.0066, +0.0063] |
| ETHUSDT | topofhour2 | pooled | -0.013 [-0.104, +0.066] | +0.019 [-0.055, +0.066] | +0.0040 [-0.0070, +0.0107] | -0.0013 [-0.0095, +0.0051] |
| ETHUSDT | topofhour2 | 2023 | +0.012 [-0.015, +0.069] | -0.032 [-0.299, +0.212] | -0.0047 [-0.0169, +0.0087] | +0.0058 [-0.0056, +0.0177] |
| ETHUSDT | topofhour2 | 2024 | +0.021 [-0.243, +0.233] | +0.037 [-0.060, +0.299] | +0.0110 [-0.0069, +0.0248] | +0.0028 [-0.0193, +0.0131] |
| ETHUSDT | topofhour2 | 2025 | +0.025 [-0.559, +0.353] | +0.033 [-0.100, +0.260] | +0.0064 [-0.0119, +0.0218] | +0.0024 [-0.0173, +0.0134] |
| ETHUSDT | topofhour2 | 2026 | -0.420 [-4.124, +3.010] | -0.004 [-0.180, +0.113] | -0.0008 [-0.0216, +0.0193] | -0.0179 [-0.0334, -0.0027] |
| ETHUSDT | funding2 | pooled | -0.133 [-1.212, +0.971] | -0.140 [-0.140, +0.215] | +0.0291 [-0.0673, +0.0345] | +0.0606 [+0.0289, +0.0987] |
### T2. Column-semantics tests (rd1)

| test | BTCUSDT | ETHUSDT |
|---|---|---|
| volume x 1000 within 1e-6 of an integer (coin lot step 0.001), share of rows with volume > 0 | 1 | 1 |
| same for taker_buy | 1 | 1 |
| control: volume x close within 1e-6 of an integer (quote-volume hypothesis), share | 0.004573 | 0.0004346 |
| volume quantiles min/1%/50%/99%/max | [0.002, 6.191, 82.03, 1620, 2.876e+04] | [1.462, 108.7, 1280, 2.279e+04, 5.232e+05] |
| volume/count (average trade size) quantiles min/1%/50%/99%/max | [0.002, 0.01567, 0.05378, 0.1908, 0.9602] | [0.02702, 0.2267, 0.6892, 2.186, 12.18] |
| count integer-valued share; rows with count = 0 | 1.000; 244 (of which volume = 0: 244) | 1.000; 149 (of which volume = 0: 149) |
| corr(log volume, log count), volume > 0 | 0.8837 | 0.8984 |
| rows with taker_buy > volume | 0 | 0 |
| taker_buy/volume quantiles min/1%/5%/50%/95%/99%/max | [0.002344, 0.09364, 0.1827, 0.4961, 0.8116, 0.9027, 1] | [0.0006524, 0.1091, 0.2017, 0.4971, 0.7943, 0.8897, 0.9991] |
| volume-weighted taker_buy/volume | 0.4978 | 0.4954 |
| share of bars with open_(t+1) == close_t | 0.5237 | 0.5211 |
| OHLC-inconsistent rows | 0 | 0 |
| corr(2*taker_buy - volume, same-minute return) | 0.6262 | 0.6324 |
| corr(2*taker_buy - volume, NEXT-minute return) | -0.01094 | -0.01839 |
| bookdepth: share of rows with bid2 >= bid1 ; ask2 >= ask1 | 1.0000 ; 1.0000 | 1.0000 ; 1.0000 |
| bookdepth: median bid2/bid1 ; ask2/ask1 | 2.022 ; 1.987 | 2.006 ; 1.932 |
| bookdepth: (bid1/bid1_qty)/perp_close quantiles 5% / 50% / 95% | 0.9938 / 0.9954 / 0.9966 | 0.9940 / 0.9957 / 0.9974 |
| bookdepth: (ask1/ask1_qty)/perp_close quantiles 5% / 50% / 95% | 1.0030 / 1.0045 / 1.0058 | 1.0025 / 1.0042 / 1.0060 |
| bookdepth: bid1_qty quantiles min/1%/50%/99%/max (coins) | [0.006, 1093, 2269, 6214, 1.61e+04] | [0.329, 105.4, 2.579e+04, 5.896e+04, 1.527e+05] |
| bookdepth: bid1 quantiles min/1%/50%/99%/max (USD) | [589.5, 5.655e+07, 1.339e+08, 4.23e+08, 1.029e+09] | [526.4, 4.194e+05, 5.835e+07, 1.731e+08, 4.499e+08] |
| bookdepth: rows with bid1 below 1e5 USD (in the every-3rd-row subsample) | 8 | 440 |
| bookdepth: median total +/-1% coin depth by UTC hour, min / max over the 24 hours | 4210 / 4606 (ratio 1.094) | 47410 / 55626 (ratio 1.173) |
### T7c. Width of the 95% interval of b~: block bootstrap on the data against i.i.d. Gaussian shocks with the same sample sizes and the same estimated variance-ratio eigenvalues (rd7; true b~ = 0.45, c~ = 0.20; 400 Wishart draws)

| symbol | design | n per regime | eigenvalues lo, hi | real bootstrap width of b~ | iid-Gaussian width (labelling A) | ratio real / Gaussian | iid-Gaussian width (labelling B) |
|---|---|---|---|---|---|---|---|
| BTCUSDT | asia_vs_us2 | 642,680, 642,528 | 1.929, 2.190 | 0.68 | 0.050 | 13.6 | 0.055 |
| BTCUSDT | weekend2 | 1,376,386, 551,519 | 0.431, 0.447 | 1.45 | 0.142 | 10.2 | 0.147 |
| BTCUSDT | trailvol_extremes2 | 653,729, 625,760 | 6.471, 8.295 | 0.83 | 0.025 | 32.8 | 0.027 |
| BTCUSDT | topofhour2 | 674,734, 96,398 | 1.094, 1.154 | 1.68 | 0.232 | 7.2 | 0.229 |
| BTCUSDT | funding2 | 28,117, 4,015 | 0.764, 0.920 | 1.87 | 0.333 | 5.6 | 0.308 |
| ETHUSDT | asia_vs_us2 | 642,681, 642,626 | 1.518, 1.883 | 1.03 | 0.027 | 37.6 | 0.033 |
| ETHUSDT | weekend2 | 1,376,481, 551,519 | 0.521, 0.622 | 0.63 | 0.030 | 21.2 | 0.033 |
| ETHUSDT | trailvol_extremes2 | 651,525, 632,212 | 4.967, 7.575 | 0.16 | 0.014 | 11.5 | 0.015 |
| ETHUSDT | topofhour2 | 674,774, 96,399 | 1.104, 1.192 | 1.76 | 0.165 | 10.7 | 0.167 |
| ETHUSDT | funding2 | 28,117, 4,016 | 0.723, 0.760 | 1.54 | 1.581 | 1.0 | 1.524 |
### T9b. Proposition D mean-channel diagnostic, pooled sample only (NOT curvature estimates); (p~, q~) dimensionless strengths, dm_f / dm_r structural-shock mean differences in structural sd; point [bootstrap 95%]

| symbol | design | p~ | q~ | dm_f (sd) | dm_r (sd) |
|---|---|---|---|---|---|
| BTCUSDT | sessions3 | +0.001 [-0.002, +0.004] | +0.003 [-0.003, +0.009] | +0.0019 [-0.0024, +0.0063] | +0.0008 [-0.0018, +0.0031] |
| BTCUSDT | asia_vs_us2 | +0.002 [-0.001, +0.004] | +0.000 [-0.006, +0.007] | +0.0002 [-0.0044, +0.0047] | +0.0015 [-0.0014, +0.0042] |
| BTCUSDT | weekend2 | +0.003 [-0.005, +0.008] | -0.007 [-0.013, -0.001] | +0.0057 [+0.0006, +0.0108] | -0.0030 [-0.0067, +0.0025] |
| BTCUSDT | trailvol3 | +0.001 [-0.001, +0.003] | -0.006 [-0.009, -0.003] | -0.0141 [-0.0196, -0.0079] | +0.0018 [-0.0014, +0.0049] |
| BTCUSDT | trailvol_extremes2 | +0.001 [-0.004, +0.003] | -0.006 [-0.009, -0.004] | -0.0141 [-0.0196, -0.0081] | +0.0017 [-0.0042, +0.0054] |
| BTCUSDT | topofhour2 | -0.009 [-0.175, +0.132] | +0.005 [-0.042, +0.051] | +0.0011 [-0.0064, +0.0079] | -0.0011 [-0.0079, +0.0054] |
| BTCUSDT | funding2 | -0.529 [-4.147, +2.566] | +0.108 [-0.540, +0.268] | -0.0395 [-0.0731, +0.0792] | +0.0871 [+0.0501, +0.1225] |
| ETHUSDT | sessions3 | +0.001 [-0.003, +0.005] | -0.002 [-0.010, +0.008] | -0.0010 [-0.0054, +0.0036] | +0.0007 [-0.0018, +0.0033] |
| ETHUSDT | asia_vs_us2 | +0.002 [-0.002, +0.006] | -0.005 [-0.014, +0.005] | -0.0027 [-0.0071, +0.0021] | +0.0018 [-0.0014, +0.0051] |
| ETHUSDT | weekend2 | +0.005 [-0.001, +0.011] | -0.010 [-0.020, -0.003] | +0.0065 [+0.0014, +0.0122] | -0.0029 [-0.0059, +0.0004] |
| ETHUSDT | trailvol3 | +0.003 [+0.001, +0.005] | -0.013 [-0.015, -0.010] | -0.0274 [-0.0329, -0.0207] | +0.0050 [+0.0009, +0.0082] |
| ETHUSDT | trailvol_extremes2 | +0.003 [+0.001, +0.005] | -0.013 [-0.015, -0.010] | -0.0275 [-0.0333, -0.0219] | +0.0049 [+0.0012, +0.0080] |
| ETHUSDT | topofhour2 | -0.013 [-0.104, +0.066] | +0.019 [-0.055, +0.066] | +0.0040 [-0.0070, +0.0107] | -0.0013 [-0.0095, +0.0051] |
| ETHUSDT | funding2 | -0.133 [-1.212, +0.971] | -0.140 [-0.140, +0.215] | +0.0291 [-0.0673, +0.0345] | +0.0606 [+0.0289, +0.0987] |
### T3c. Reduced-form rank-condition proxy: z = ln(flow var ratio / return var ratio) / bootstrap sd, pooled sample (abs(z) < 2 means the two variance ratios are not distinguishable at the 5% level)

| symbol | design | pair | z | abs(z) < 2 ? |
|---|---|---|---|---|
| BTCUSDT | sessions3 | 0-1 | +3.0 | no |
| BTCUSDT | sessions3 | 0-2 | +1.3 | yes |
| BTCUSDT | sessions3 | 1-2 | -1.9 | yes |
| BTCUSDT | asia_vs_us2 | 0-1 | +1.9 | yes |
| BTCUSDT | weekend2 | 0-1 | +0.3 | yes |
| BTCUSDT | trailvol3 | 0-1 | +0.4 | yes |
| BTCUSDT | trailvol3 | 0-2 | -2.2 | no |
| BTCUSDT | trailvol3 | 1-2 | -3.4 | no |
| BTCUSDT | trailvol_extremes2 | 0-1 | -2.2 | no |
| BTCUSDT | topofhour2 | 0-1 | -0.6 | yes |
| BTCUSDT | funding2 | 0-1 | +0.7 | yes |
| ETHUSDT | sessions3 | 0-1 | +3.9 | no |
| ETHUSDT | sessions3 | 0-2 | +1.5 | yes |
| ETHUSDT | sessions3 | 1-2 | -4.7 | no |
| ETHUSDT | asia_vs_us2 | 0-1 | +1.9 | yes |
| ETHUSDT | weekend2 | 0-1 | +1.8 | yes |
| ETHUSDT | trailvol3 | 0-1 | -2.5 | no |
| ETHUSDT | trailvol3 | 0-2 | -5.1 | no |
| ETHUSDT | trailvol3 | 1-2 | -4.5 | no |
| ETHUSDT | trailvol_extremes2 | 0-1 | -5.2 | no |
| ETHUSDT | topofhour2 | 0-1 | -0.1 | yes |
| ETHUSDT | funding2 | 0-1 | -0.0 | yes |

BTCUSDT: 7 of 11 pooled pair rows have abs(z) < 2.
ETHUSDT: 5 of 11 pooled pair rows have abs(z) < 2.
### T7d. How often is the slope interval finite, and do the two three-regime designs agree? (code-derived from rd5)

Cells = design x stratum (pooled + 4 years, skipped strata excluded). 'narrow' = 95% bootstrap interval of b~ (and separately of c~) no wider than 0.5.

| symbol | design | cells | b~ narrow | c~ narrow |
|---|---|---|---|---|
| BTCUSDT | sessions3 | 5 | 4 | 4 |
| BTCUSDT | asia_vs_us2 | 5 | 1 | 1 |
| BTCUSDT | weekend2 | 5 | 0 | 0 |
| BTCUSDT | trailvol3 | 5 | 4 | 3 |
| BTCUSDT | trailvol_extremes2 | 5 | 2 | 3 |
| BTCUSDT | topofhour2 | 5 | 0 | 0 |
| BTCUSDT | funding2 | 1 | 0 | 0 |
| ETHUSDT | sessions3 | 5 | 5 | 4 |
| ETHUSDT | asia_vs_us2 | 5 | 0 | 0 |
| ETHUSDT | weekend2 | 5 | 0 | 0 |
| ETHUSDT | trailvol3 | 5 | 4 | 4 |
| ETHUSDT | trailvol_extremes2 | 5 | 4 | 4 |
| ETHUSDT | topofhour2 | 5 | 0 | 1 |
| ETHUSDT | funding2 | 1 | 0 | 0 |

sessions3 versus trailvol3: do the 95% bootstrap intervals overlap? (b~ ; c~)

| symbol | stratum | sessions3 b~ CI | trailvol3 b~ CI | overlap b~ | sessions3 c~ CI | trailvol3 c~ CI | overlap c~ |
|---|---|---|---|---|---|---|---|
| BTCUSDT | pooled | [0.37, 0.65] | [-0.14, 0.23] | NO | [-0.06, 0.33] | [0.45, 0.71] | NO |
| BTCUSDT | 2023 | [-0.34, 0.88] | [0.18, 0.38] | yes | [-0.39, 0.86] | [0.46, 0.64] | yes |
| BTCUSDT | 2024 | [0.14, 0.48] | [-0.81, 0.92] | yes | [0.30, 0.59] | [-0.66, 0.95] | yes |
| BTCUSDT | 2025 | [0.24, 0.45] | [0.10, 0.29] | yes | [0.21, 0.42] | [0.36, 0.55] | yes |
| BTCUSDT | 2026 | [0.19, 0.40] | [0.07, 0.54] | yes | [0.24, 0.44] | [0.01, 0.53] | yes |
| ETHUSDT | pooled | [0.32, 0.50] | [0.12, 0.31] | NO | [0.19, 0.39] | [0.39, 0.57] | yes |
| ETHUSDT | 2023 | [0.25, 0.60] | [0.30, 0.44] | yes | [0.15, 0.55] | [0.37, 0.52] | yes |
| ETHUSDT | 2024 | [0.25, 0.68] | [-0.81, 0.95] | yes | [-0.07, 0.47] | [-0.93, 0.97] | yes |
| ETHUSDT | 2025 | [0.34, 0.56] | [0.07, 0.37] | yes | [0.11, 0.40] | [0.31, 0.64] | yes |
| ETHUSDT | 2026 | [0.24, 0.50] | [0.12, 0.42] | yes | [0.20, 0.46] | [0.27, 0.59] | yes |
### T5c. How much more data would verify a zero differential drift to a third of the 10% tolerance? (arithmetic on T5b: required multiple of independent blocks = (3 se / T)^2; pooled rows, flow drift)

| symbol | design | se/T (note strength) | data multiple, note strength | se/T (sqrt-law kappa at h = 0.03) | data multiple, sqrt-law h = 0.03 |
|---|---|---|---|---|---|
| BTCUSDT | sessions3 | 0.81 | 6.0 | 7.78 | 545 |
| BTCUSDT | asia_vs_us2 | 0.74 | 4.9 | 7.04 | 447 |
| BTCUSDT | weekend2 | 0.85 | 6.4 | 8.10 | 591 |
| BTCUSDT | trailvol3 | 0.37 | 1.2 | 3.51 | 111 |
| BTCUSDT | trailvol_extremes2 | 0.37 | 1.2 | 3.54 | 113 |
| BTCUSDT | topofhour2 | 5.24 | 246.9 | 50.13 | 22615 |
| BTCUSDT | funding2 | 12.62 | 1433.9 | 120.79 | 131314 |
| ETHUSDT | sessions3 | 1.23 | 13.5 | 11.73 | 1238 |
| ETHUSDT | asia_vs_us2 | 1.08 | 10.4 | 10.30 | 955 |
| ETHUSDT | weekend2 | 1.15 | 11.9 | 11.02 | 1092 |
| ETHUSDT | trailvol3 | 0.38 | 1.3 | 3.61 | 117 |
| ETHUSDT | trailvol_extremes2 | 0.35 | 1.1 | 3.31 | 99 |
| ETHUSDT | topofhour2 | 5.31 | 254.2 | 50.86 | 23280 |
| ETHUSDT | funding2 | 10.61 | 1014.0 | 101.58 | 92859 |