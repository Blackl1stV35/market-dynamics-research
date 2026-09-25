# Problem 23, real-data feasibility scoping on the `crypto_bookdepth` files: can a real-data test of Proposition D (curvature from regime means) or of Theorem A (linear slopes) be run on BTC/ETH 1-minute signed taker flow?

*Branch `attempts/problem23-real-data-scoping` (from `attempts/problem23-nonlinear-price-orderflow-identification` at `934551b`). Written 2026-09-25. This is a feasibility scoping, **not an edge search**: nothing here says anything about trading profitability, and no strategy, signal or backtest was built. All numbers in the tables are emitted by the scripts in `research/problem23_nonlinear_price_orderflow_identification/real_data/` (outputs in `results/`); the figures quoted in the running text were typed by me from those tables and from the JSON files. [REFEREE 2026-09-25] Verification status: self-verified, then independently refereed once (referee verdict MINOR_ISSUES; see "Independent referee round (2026-09-25)" below); the corrections made in response to the referee have not been re-refereed. This replaces the earlier sentence "Nothing in this note has been refereed."*

**Data used (read-only; nothing was written under `D:\market-dynamics-research\data\`).** `data/crypto_bookdepth/BTCUSDT_perp_1m.npz` and `ETHUSDT_perp_1m.npz` (1,928,160 one-minute rows each, 2023-01-01 00:00 to 2026-08-31 23:59 UTC; arrays `open_ms, open, high, low, close, volume, taker_buy, count`), plus `*_bookdepth.npz` (every third row of the ~30-second snapshots, only to establish column semantics). The per-second `bookticker` files (two days) were not used in any estimate.

## Independent referee round (2026-09-25)

[REFEREE 2026-09-25] An independent referee re-ran the main numbers with its own code and read this note against them. **Referee verdict: MINOR_ISSUES.** It reproduced the main numbers and confirmed that the verdict (Proposition D real-data test not meaningful, Theorem A slopes only weakly identified; overall NOT_USABLE) follows from them. Its full output is not stored in the repository; what follows is my summary of its findings, each of which it graded minor. **Verification status: self-verified, then independently refereed once with minor findings; the corrections listed here have not been re-refereed.** The few numbers I added or restated in this round (the counts of pooled rows within two bootstrap standard errors of zero, the pooled return-mean range 0.05 to 0.6 times the tolerance, and the T4-versus-T5b normalisation check below) were computed by me from `results/rd4_drift_tolerance_and_scale.json` and the note's own tables and are part of the un-re-refereed corrections.

What the referee reproduced (with its own estimator, not by re-reading my code): the hygiene counts and the flow and return proxies; the regime variance ratios and regime-mean differences; the 3-day block-bootstrap slope intervals (for example BTC `sessions3` `b~` = 0.49 [0.36, 0.66], `c~` = 0.19 [-0.07, 0.33] against this note's 0.49 [0.37, 0.65] and 0.19 [-0.06, 0.33]); the first-order drift tolerance `0.1 q e dVy = 0.00263` (0.34% of the regime-2 shock sd) and the data-scale ratios 0.76 (BTC sessions), 1.36 (BTC trailing volatility), 3.0 (ETH trailing volatility); the small-shock and near-zero-operating-point quantities; the funding-minute differences. No profitability or edge claim was found.

Findings and how the note now treats each one (all six are minor):

1. **Data hygiene reproduced** (continuous timestamps, 1,339 days, 1,440 rows per day, filler and valid-row counts, taker-share, flow-return correlations, single-day dominance). Nit: the kurtosis values quoted (117 and 386 for returns, 469 and 251 for flow) are *excess* kurtosis (Pearson kurtosis is 3 higher: 120, 389, 472, 254) and the summary row in §0 did not say so. *Treatment:* §0 now says "excess kurtosis"; T1, §3 and §8 already labelled it. No number changed.
2. **Regime variances, regime means and slope intervals reproduced.** Small differences: the lower bound of the pooled BTC `trailvol3` `b~` interval was -0.25 in the referee's 300 bootstrap draws against -0.14 in this note's 500; and the bootstrap resamples 3-day blocks of daily sufficient statistics but does not re-estimate the regime labels or tercile thresholds per draw (I confirmed this in `rd_designs.py`: labels are computed once), a small additional understatement of uncertainty. *Treatment:* no number changed; the note already says the intervals are probably too narrow, and §8 now also records the fixed-label bootstrap and the -0.14 versus -0.25 instability.
3. **Small-shock premise and near-zero operating point reproduced** (sd/mean|flow| 2.60 BTC and 2.47 ETH; sd/median|flow| 6.6 and 6.0; sd/99th-percentile|flow| 0.278 and 0.263; sd/|mean flow| 165 and 73; even part of `E[return | flow]` 3% to 9% of the odd part in the four lower bins). *Treatment:* no change.
4. **Drift tolerance and funding-minute result reproduced** (funding-minute return differences 0.099 BTC and 0.058 ETH, flow 0.042 and 0.009). The referee did not re-run the 2-D Newton and quadrature solve (see the list below). Two nits: (a) the note's "6 standard errors" (BTC) and "3.5" (ETH) are slightly generous against the referee's 5.3 and 3.4 from its own 1000-draw day-block bootstrap; (b) the note text quoted `d_y` = +0.092 and +0.055 where T5b and the scoping report have 0.099 and 0.058. *Treatment:* (a) the standard-error statements now read "about 6.0 and 3.5 in this note's bootstrap (5.3 and 3.4 in the referee's)"; (b) both are the same regime-mean difference under two normalisations, not a structural-shock difference: T4 divides by the root of the average regime variance (0.0923 BTC, 0.0550 ETH), T5b by the overall standard deviation (0.0988, 0.0580); the ratios 0.934 and 0.948 equal the ratios of the two standard deviations (6.72 / 7.19 bp for BTC and 8.90 / 9.38 bp for ETH, from T1 and T3), which is now stated in §5.3.
5. **Wording overreach on the zero-drift conclusion.** The scoping report said the zero-drift premise "is not true by orders of magnitude" and "where resolvable fails by 1.4x to 122x". Only the single funding-minute design is an order of magnitude or more (39x and 122x for the return). In the well-measured designs the point estimates are 0.2 to 3x the tolerance with standard errors of 0.4 to 1.2 times the tolerance, and several are consistent with zero drift; and these raw regime-mean differences could also be genuine curvature signal ("not separable", as §5.3 already says). The defensible statement is that zero drift cannot be verified to the required precision and that one scheduled-event design plainly violates it. The referee noted that the verdict does not depend on the stronger phrasing, because the small-shock and operating-point arguments are each sufficient. *Treatment:* corrected in §0 (first row and the closing paragraph), §5.3, §7 and requirement 2 of the list in §7, each edit tagged. To be exact about what was in the file: I searched the committed note for those two quoted phrases and found neither; what the note itself carried was the parenthesis "(and does not hold by orders of magnitude)" in §0 and the description of reason (ii) as one of three "each sufficient" reasons, and both are corrected.
6. **Heavy tails and dependence limit the slope and interval statements** (return kurtosis about 120 to 390 with clustering, so the 3-day block bootstrap probably understates uncertainty; the pooled BTC `sessions3` and `trailvol3` estimates do not overlap, `b~` 0.49 [0.36, 0.66] against 0.08 [-0.25, 0.23]; trailing-volatility regimes are endogenous because `corr(flow_t, return_(t-1))` = 0.16). The referee agreed with the note's characterisation of the slopes as a design-dependent range for a linear system. *Treatment:* the note already says all of this (§0, §3, §6, §8); nothing changed beyond recording the referee's agreement here.

**Narrowing made in response, stated plainly.** Before: the zero-drift premise was described as not holding "by orders of magnitude" and as one of three reasons "each sufficient". After: the note claims only that (a) the zero-drift premise *cannot be established* on this data; (b) it is violated by an order of magnitude or more in the one scheduled-event design tried (funding-settlement minutes: return-mean difference 122 and 39 times the tolerance for BTC and ETH; flow-mean difference 32 and 5.8 times, the ETH flow difference being 0.5 standard errors from zero); (c) in the four well-measured designs (`sessions3`, `asia_vs_us2`, `weekend2`, `trailvol3`, pooled) the observed flow-mean differences are 0.2 to 3.0 times a tolerance that is itself only 0.0019 to 0.0081 of a standard deviation, with standard errors of 0.4 to 1.2 times the tolerance, several of them consistent with zero, so drift can be neither excluded nor detected there; (d) verifying zero drift would need many more independent blocks (1 to 14 times the present 446 three-day blocks at the note's own curvature strength, 99 to 1,238 times at square-root-law strength for `h` = 0.03; T5c). Reason (ii) is therefore now a *supporting* reason, not a sufficient one. Nothing else was narrowed or widened.

**Which reasons carry the NOT_USABLE verdict after this correction.** Proposition D real-data test (not meaningful): carried by reason (i), the small-shock premise failing (`h` of 2.3 to 6.8 at the typical absolute flow and 0.25 to 0.29 at best, against `h <= 0.06`), and by reason (iii), an operating point at `f0 ~ 0` with `E[return | flow]` close to odd, each of them sufficient on its own; reinforced by the counting being short by two (drift and curvature cannot be separated from regime means, and zero drift is a restriction the data cannot test, §5.3), and by reason (ii) at its narrowed strength (zero drift cannot be verified with this sample). It is not carried by any claim that zero drift is violated by orders of magnitude. Theorem A slopes (weakly identified only): carried by the wide, design-dependent intervals (two-regime designs 0.63 to 1.87 wide; the two three-regime designs disagree in the pooled sample; a 0.1% winsorisation moves the BTC session estimates by about a third of the interval width; intervals 5.6 to 38 times wider than i.i.d. Gaussian would give) and by the local-slope reading of Theorem A needing the small-shock premise that fails in (i). The overall verdict stands on these reasons.

**Not independently checked by the referee** (an honest list; the corresponding statements in this note are self-verified only):

- The 2-D Newton and Gauss-Hermite quadrature solve of Proposition D was not re-run; the referee checked only the first-order tolerance formula and the data-scale conversion.
- Per-year strata, the 5.6x to 38x width comparison against i.i.d. Gaussian intervals, the sensitivity variants (USD flow, 7-day blocks, winsorisation at 0.1%) and the OLS reference slopes were not recomputed.
- The two-regime clock designs (`asia_vs_us2`, `weekend2`, top-of-hour) were not checked; for `weekend2` and `funding2` the referee reproduced only mean differences and variance ratios, not the bootstrap slope widths.
- The "counting is short by two" identifiability claim, the rank-condition log-gap table, the numbers of independent blocks needed (446, 1 to 14x, 99 to 1,238x) and the `bookdepth` column semantics (`bid1`/`ask1` mapping) were not checked.
- The `taker_buy` semantics were not checked against external Binance documentation (only data consistency was), and the funding times 00/08/16 UTC are unverified.
- No over-identification test of the three-regime least-squares fit and no multiplicity correction were run, and the referee's bootstrap used 300 draws against this note's 500 to 1000.

## 0. Verdict, stated first

| question | answer |
|---|---|
| Is a real-data test of **Proposition D** (curvature `(p,q)` from regime means) meaningful on this data? | **No.** [REFEREE 2026-09-25, narrowed] Three reasons, of which (i) and (iii) are each sufficient and (ii) is supporting only (it was previously called sufficient; see the referee section above): (i) the small-shock premise fails at every natural operating-point scale, by a factor of 40 to 110 at the typical absolute flow of a bar and by 4 to 5 even in the most favourable mapping (§5.2: `h` = 2.3 to 6.8 across strata when the operating point is the mean or median absolute flow of a bar, 40 to 507 when it is the mean flow (pooled 165 BTC, 73 ETH), 0.25 to 0.29 only if the operating point is the 99th percentile of absolute flow, against `h <= 0.06` where the note checked the expansion); (ii) [REFEREE 2026-09-25, narrowed; the earlier text said the premise "does not hold by orders of magnitude"] the zero-drift premise cannot be established on this data: it is violated by an order of magnitude or more only in the one scheduled-event design tried, and in the other designs the observed differences are of the same order as a tolerance that is itself tiny, so drift cannot be excluded. The drift that moves `q^` by 10% is 0.34% of a shock sd for the note's curvature strength; in the four well-measured designs (`sessions3`, `asia_vs_us2`, `weekend2`, `trailvol3`, pooled) the standardised regime-mean differences are 0.2 to 3.0 times that tolerance for the flow (0.05 to 0.6 times for the return) with bootstrap standard errors of 0.4 to 1.2 times the tolerance, so a drift of the size that matters is neither excluded nor detected, and several differences are consistent with zero (within two bootstrap standard errors in 5 of the 8 pooled flow rows and in all 8 pooled return rows; the standard errors are probably too small, §3), while a raw regime-mean difference could equally be genuine curvature signal and cannot be split from drift (§5.3). Only in the funding-settlement-minute design is the mismatch an order of magnitude or more: 32 and 5.8 times the tolerance for the flow and 122 and 39 times for the return in BTC and ETH (the return differences are about 6.0 and 3.5 standard errors from zero in this note's bootstrap, 5.3 and 3.4 in the referee's). Verifying zero drift would need many more independent blocks (§5.3, T5c); (iii) the natural operating point of signed flow is `f0 ~ 0` (pooled mean flow is 0.6% (BTC) and 1.4% (ETH) of one sd), where an odd impact function has no second-order Taylor term, and `E[return | flow]` is approximately odd (§5.4), so the quantity Proposition D would identify is near zero by symmetry and the interesting nonlinearity (a kink at zero flow) is outside what Propositions D and E cover (the note's own residue 2). |
| Did the drift/curvature pipeline give any usable number anyway? | No. Fed to the Proposition D mean map, the data return `p~` between `+0.001` and `+0.005` (dimensionless, near zero) and, in the designs with finite intervals, `q~` between `-0.013` and `+0.003` with a sign that depends on the regime design (§5.5). These are regime-dependent mean shifts (drift or asymmetry), not curvature estimates, and are reported only as a diagnostic. |
| Are the **Theorem A** linear slopes `b` (impact) and `c` (flow response) estimable? | **Only weakly and only in a restricted sense.** All four two-regime clock designs (Asia/US, weekday/weekend, top-of-hour, funding minute) are uninformative: 95% block-bootstrap intervals for `b~` are 0.63 to 1.87 wide, typically most of the stability region. Only the two **three**-regime designs (UTC sessions; past-only trailing-volatility terciles) give 95% intervals of width 0.14 to 0.47 in 17 of their 20 cells (pooled and four calendar years, two symbols; the other three are degenerate), with `b~` about 0.2 to 0.5 (0.08 for the pooled BTC trailing-volatility estimate), `c~` about 0.2 to 0.55 and `b~ c~` about 0.1 to 0.16, on both BTC and ETH and consistent across years within a design; but the two designs disagree with each other in the pooled sample (intervals do not overlap for BTC `b~` and `c~`, ETH `b~`), a 0.1% winsorisation moves the BTC UTC-session estimates by about a third of their interval width, and in nine of the ten symbol-by-design two-regime cases benchmarked the intervals are 5.6 to 38 times wider than i.i.d. Gaussian shocks with the same sizes and variance ratios would give (heavy tails, dependence). In addition Theorem A's own reading ("local slopes at a reference point") needs the same small-shock premise that fails in (i). So the estimates can be described as a design-dependent, weakly identified range for a *linear* simultaneous system, not as validated local slopes. |
| Is the rank condition satisfied? | Barely, and for a clock regime only through a small margin: the two structural variance ratios (generalised eigenvalues) differ by a log gap of 0.03 to 0.42 in the pooled sample (clock designs 0.03 to 0.39); in 7 of 11 BTC and 5 of 11 ETH pooled pair rows the flow and return variance ratios are statistically indistinguishable (§4.2). Return and flow variances move together across sessions (US session over Asian session: 1.98 and 2.18 in BTC, 1.63 and 1.88 in ETH), which is the weak-identification direction. |
| Is the data clean enough? | Yes after explicit exclusions: no calendar holes, no duplicate timestamps, 245 (BTC) and 149 (ETH) filler rows removed together with the 9 and 10 rows that follow a filler run; 255 (0.013%) and 160 (0.008%) rows excluded in total (§3). Two data features matter for inference rather than correctness: extreme excess kurtosis [REFEREE 2026-09-25: label added, the numbers were already excess kurtosis] (returns 117 and 386, flow 469 and 251) with single days carrying up to 2.6% of the total squared return (35 average days), and 2026 being a Jan-Aug partial year (18% of rows). |
| Column semantics | `volume` and `taker_buy` are base-asset (coin) quantities, `taker_buy` is the taker-buy (aggressor-buy) volume, `count` is the number of trades; `bookdepth` `bidK/askK` are USD notional of resting depth within K% of the mid and `bidK_qty/askK_qty` the coin depth within K%. Confidence high for the kline columns (three independent data tests plus the exchange's published column list) and high but not proven for `bookdepth` (data tests plus a community explanation; no producing script exists in the repository). §2. |

**What would have to be true for a real-data test of Proposition D to be meaningful** (§7): shocks small relative to an operating point that is far from zero flow (`h <~ 0.06`), which 1-minute signed flow does not provide; regimes defined by exogenous *scheduled* events whose differential flow-shock and return-shock mean is *verified* to be below about `0.1 x` (curvature strength) `x` (variance contrast) of a standard deviation, i.e. 0.0003 to 0.003 sd, against a regime-mean standard error of 0.002 to 0.005 sd in this sample; regime-invariant structural coefficients; and an eigenvalue gap of the two structural variance ratios of at least about 0.3 in logs with light enough tails that the resulting intervals are finite. [REFEREE 2026-09-25, narrowed] None of these is established here. The zero-drift requirement in particular cannot be verified with this sample (the regime-mean standard error is of the same order as the tolerance, so drift cannot be excluded in the well-measured designs), and the one exogenous scheduled design tried (funding minutes) violates it by an order of magnitude or more in the return mean (122 and 39 times the tolerance, about 6.0 and 3.5 standard errors from zero in this note's bootstrap, 5.3 and 3.4 in the referee's). The verdict (§0 first row, §7) rests on the small-shock and operating-point reasons, not on the size of this violation.

## 1. What was done

1. Column semantics from the data and from Binance public documentation (§2).
2. Signed flow `x = 2 taker_buy - volume` (base units) and a USD version `x_usd = x * hlc3`, and close-to-close 1-minute log returns `y`; filler and gap bars excluded and counted (§3).
3. Seven regime designs, including the three families named in the scoping request: UTC session blocks (`sessions3`: Asia 00-08, Europe 08-14, US/late 14-24; `asia_vs_us2`: Asia 00-08 versus US 14-22), weekday versus weekend (`weekend2`), past-only trailing-volatility terciles (`trailvol3`, and its bottom-versus-top pair `trailvol_extremes2`), and two scheduled-clock designs (`topofhour2`: minutes 0-2 of the hour versus minutes 20-40; `funding2`: minute 00 of the 00/08/16 UTC perpetual-funding hours versus minute 00 of the other hours). `trailvol3` uses the trailing 60-minute realised variance of bars `t-60..t-1` and terciles from the previous 30 UTC days only, so regime membership uses no information from bar `t` or later (first 30 days excluded). For each design: regime variances, rank-condition diagnostics, regime means (§4).
4. The drift tolerance of Proposition D re-derived with fresh code and compared with the observed regime-mean differences, and the shock-size mapping `h` (§5).
5. Theorem A slopes by Rigobon identification with a block bootstrap (non-overlapping blocks of 3 UTC days), pooled and by calendar year, with sensitivities (§6).
6. Verdict (§0, §7) and what was not checked (§8).

Estimator self-check (`rd0_estimator_selfcheck.py`, simulated exactly linear data, so that a failure on real data cannot be blamed on a coding bug): the closed-form two-regime estimator returns the true `(b,c) = (0.5, -0.3)` to 16 digits from population covariances, and to `(0.4996, -0.2992)` from 300,000 simulated draws per regime; the three-regime least-squares fit to `(0.5003, -0.2996)`. With proportional variance changes (both shock variances scaling by the same factor) the generalised eigenvalues coincide (`2.0, 2.0`) and `b^` has a 95% range of `(-1.02, 0.90)` at 100,000 draws per regime; with a 5% excess in the flow-shock variance ratio the range is `(0.31, 0.73)`, with 20% it is `(0.45, 0.55)` (true `b = 0.5`).

## 2. Column semantics: evidence and confidence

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

**`taker_buy`** is the taker-buy base-asset volume: the volume of trades in the minute in which the aggressor was the buyer, in coins. Evidence: (a) every `volume` and `taker_buy` value is an integer multiple of 0.001 coin (the coin lot step; share 1.0 for both symbols), whereas the same test applied to `volume x close` (what a quote-volume column would show) is passed by 0.46% (BTC) and 0.04% (ETH) of rows; (b) median BTC `volume` is 82 coins per minute and the median average trade size `volume/count` is 0.054 BTC (ETH 0.69 ETH), smallest 0.002 BTC, above the 0.001 lot step, which no USDT-denominated column could produce; (c) `taker_buy <= volume` in every row and the volume-weighted taker-buy share is 0.498 (BTC) and 0.495 (ETH); (d) the sign convention is confirmed by the data, not by the file: `corr(2 taker_buy - volume, same-minute return) = +0.626` (BTC) and `+0.632` (ETH) while the correlation with the next minute's return is `-0.011` and `-0.018`, so aggressive buying coincides with price rises in the same minute and `2 taker_buy - volume` is the buyer-initiated minus seller-initiated volume. The exchange side: the `binance/binance-public-data` README (fetched 2026-09-25) lists the USD-M futures kline columns as "Open time, Open, High, Low, Close, Volume, Close time, Quote asset volume, Number of trades, Taker buy base asset volume, Taker buy quote asset volume, Ignore". I could not fetch the official kline endpoint page (the fetch returned only the developer-portal landing page); a web-search result gave the same array layout (index 9 = taker buy base asset volume, index 10 = taker buy quote asset volume), which is secondary. No script producing the `.npz` files was found in the repository, so the mapping of `volume`, `taker_buy`, `count` to indices 5, 9 and 8 is inferred from the data tests above. **Confidence: high.**

**`count`** is the number of trades in the bar: integer-valued in every row; `count = 0` occurs exactly on the `volume = 0` rows (244 BTC, 149 ETH); `corr(log volume, log count)` is 0.88 (BTC) and 0.90 (ETH); implied average trade sizes are plausible. **Confidence: high.**

**Bar alignment.** `open_ms` is the bar open time (every value a multiple of 60,000 ms). The close-to-close return of row `t` therefore spans exactly the minute over which row `t`'s flow was accumulated, provided row `t-1` is a real bar (otherwise the return would span more than one minute; such rows are excluded, §3). In 52% of bars the next bar's open equals this bar's close, and no row has an inconsistent high/low.

**`bookdepth` columns.** They are not prices (values 5e2 to 1e9). The Binance USD-M "bookDepth" data product has `percentage` in `-5..-1` and `1..5`, `depth` the cumulative quantity from the mid out to that percentage and `notional` its monetary value (explanation in the `dev.binance.vision` thread "What is the meaning of the percentage in bookDepth data", fetched 2026-09-25; the official page was not located). The data behave exactly like this: `bid2 >= bid1` and `ask2 >= ask1` in 100% of rows, `bid2/bid1` is about 2.0 (cumulative to 2% against 1%), and `bid1/bid1_qty` is 0.9954 times the concurrent perpetual close (`ask1/ask1_qty` 1.0045 times), i.e. the average price of the resting quantity within a 1% band on each side, not a top-of-book quote. Reading adopted: `bid1`/`ask1` = USD notional of bids/asks within 1% below/above the mid, `bid2`/`ask2` the same within 2%, `bid1_qty`/`ask1_qty` = coin depth within 1% (BTC median 2,269 coins per side, about USD 134 million). **Confidence: high on the structure, not proven** (mapping of the names to percentages inferred; no producing script; 8 rows in the BTC and 440 rows in the ETH subsample have `bid1` below USD 100,000, apparently snapshot glitches). The 1% depth in coins varies little across UTC hours (largest to smallest hourly median: ratio 1.094 BTC, 1.173 ETH) while return variance differs by a factor 1.98 (BTC) and 1.63 (ETH) between Asia and the US session, so a Kyle-type session-varying impact coefficient (proportional to inverse depth) is not suggested by this proxy; that is weak evidence for regime-invariance of `b`, not a test of it (depth within 1% is far from top-of-book).

## 3. Proxies, exclusions and hygiene

Definitions used everywhere below. Flow `x_t = 2 taker_buy_t - volume_t` (coins). USD flow `x_usd = x * (high + low + close)/3` (an approximation: exact signed quote volume would need the taker-buy quote volume, which the file does not have). Return `y_t = ln(close_t / close_(t-1))`. A bar is **filler** if `volume = 0` or `count <= 1` (this project's definition); a row is **valid** if it is not filler, the previous bar exists exactly 60 s earlier and the previous bar is not filler.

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

Reading of the hygiene results.

- **Calendar:** 1,339 UTC days, 1,440 rows on every day, no duplicate timestamps, no gap: the timestamps are continuous (bars are gap-filled, so this alone proves nothing about content).
- **Filler:** 245 BTC rows (244 with `volume = 0`, 1 with `count = 1` and positive volume) and 149 ETH rows, on six UTC days per file, none on a weekend; all "duplicated consecutive bars" (235 and 139) are filler rows, none has positive volume. The rows directly after a filler run (9 and 10) are dropped because their close-to-close return would span more than one minute. Exactly-zero-return bars with positive volume (39,122 BTC = 2.0% of valid rows; 23,396 ETH = 1.2%) are genuine quiet minutes at the tick size and are **kept**; removing them changes nothing material (T8, sensitivity `exact_zero_return_bars_removed`).
- **Partial year:** 2026 is January to August (243 days, 18% of rows); every table therefore gives the pooled sample and each calendar year separately, and 2026 is labelled.
- **Single-observation and single-day dominance:** no single bar exceeds 0.30% (BTC) or 1.0% (ETH) of the total squared return, but one day (BTC 2024-08-05, ETH 2025-02-03) carries 1.4% and 2.6% (19 and 35 average days; average day = 0.075%). Inside individual regimes a single day carries up to 8.5% (ETH `sessions3` regime 0 returns, presumably 2025-02-03, not checked) and 6.2% (BTC `funding2` regime 0 returns) of that regime's squared returns (T4dom). Returns and flow are extremely heavy-tailed (excess kurtosis 117 and 386 for returns, 469 and 251 for flow), which is why the variance-based estimators below have intervals far wider than the sample sizes suggest (§6).
- **Dependence the model ignores:** flow autocorrelation 0.14 to 0.15 at lag 1 (0.05 to 0.06 at lag 2), `corr(flow_t, return_(t-1)) = 0.16` (the flow responds to the lagged return, an effect outside the contemporaneous simultaneous system), absolute-return autocorrelation 0.38 at lag 1. Block bootstrap intervals with 3-day blocks are the only account of dependence in this note; longer-memory volatility clustering means they are probably still too narrow.

## 4. Regime designs: variances, the rank condition and regime means

### 4.1 Regime variances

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

Return variance differs across regimes by factors of about 1.1 to 2.3 in the clock designs (US session 1.98 times Asia in BTC and 1.63 in ETH; weekend variance 0.43 (BTC) and 0.54 (ETH) times weekday), and, by construction, by 2.2 to 8.3 in the trailing-volatility designs. The flow variance moves almost one-for-one with the return variance in every clock design (the two ratios are within 16% of each other in BTC; up to 35% apart in ETH `sessions3`, Asia against Europe: 0.96 against 1.30).

### 4.2 The rank condition (`sigma^2_(r,s) sigma^2_(f,s') - sigma^2_(r,s') sigma^2_(f,s) != 0`)

The two generalised eigenvalues of `Sigma_i^-1 Sigma_j` are the structural variance ratios of the price shock and the flow shock across the two regimes, so the rank condition is that they differ. Their log gap is positive by construction because they are sorted, so the table also reports the reduced-form log ratio of the flow to the return variance ratio with its bootstrap standard-error z-score (which is signed and not biased upward). A gap small compared with the sampling error means that a change of regime is (nearly) a common rescaling of both shocks, the weak-identification case of §1.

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

In the clock designs the pooled log gap is 0.03 to 0.39; for the trailing-volatility terciles it is 0.03 to 0.42 in the pooled sample (0.03 and 0.11 for the lowest two terciles, 0.25 to 0.42 for the other pairs) and 0.17 to 0.53 for the bottom-versus-top pair by year, and those regimes are not exogenous (§4.3). The rank condition is satisfied to a degree that cannot be called strong in any exogenous design.

### 4.3 Regime means (the quantities Proposition D uses)

`d_x` and `d_y` are the last regime's mean minus the first regime's mean, divided by the root of the average regime variance (i.e. in units of the sd of the flow and of the return), with the block-bootstrap standard error after `+/-`. The regime means of the standardised flow itself (mean flow divided by the regime's own sd) are in the second table.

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

Reading. Regime means of standardised flow sit between `-0.020` and `-0.004` in the pooled sample for every design except the funding minutes (BTC `+0.0085` and `+0.0511`, ETH `+0.0001` and `+0.0088`), i.e. a common slight net taker selling of 0.4% to 2% of a sd, which cancels in differences. The differences are small in sd units (0.0002 to 0.024 in the pooled rows of every clock and volatility design except the funding minutes) but so are the standard errors of `0.002` to `0.005`, and both are of the same order as the drift tolerance derived next. The largest differences occur in the past-defined designs (`trailvol`: `-0.010` BTC, `-0.022` ETH pooled, `-0.038` ETH in 2024) and in the funding-minute design (returns `+0.092` BTC, `+0.055` ETH; flow `+0.040` BTC) [REFEREE 2026-09-25: in the T4 units; T5b, per overall sd, has 0.0988, 0.0580 and 0.0416, the same differences under a different denominator, see §5.3]. A regime defined from past returns selects on lagged shocks, and flow is persistent (lag-1 autocorrelation 0.15), so a directional mean in such regimes is what one would expect; that reading is consistent with the numbers but was not tested separately.

## 5. Proposition D against the data

### 5.1 Drift tolerance re-derived (fresh code, note's system)

Setting (from the note): `y = b x + p x^2 + h eta_r`, `x = c y + q y^2 + h eta_f` with `(b,c,p,q) = (0.35, -0.2, -1.8, 0.9)`, regimes `(tau_r^2, tau_f^2) = (1, 1.3)` and `(2.2, 0.6)`, independent Gaussian shocks; a differential drift `m` of the shock mean in regime 2 is added; `(b^, c^)` from the two regime covariances, then `(p^, q^)` from the regime-mean difference. `rd4_drift_tolerance_and_scale.py` uses its own 2-D Newton solver and Gauss-Hermite quadrature (90 nodes per axis), the closed-form two-regime eigen solution and the mean map of Proposition D, and finds the drift that moves `q^` (for an `eta_f` drift) or `p^` (for an `eta_r` drift) by 10% of its zero-drift value by root finding.

**Closed form in data coordinates.** With `x~ = x/sd_x`, `y~ = y/sd_y` (overall sds), the curvature strengths that the data can express are dimensionless: `p~ = p sd_x^2 / sd_y`, `q~ = q sd_y^2 / sd_x` (`h` is absorbed: `p~ = h p` up to factors of order one). Proposition D reads `E[x~|s] = (c~ p~ V~x_s + q~ V~y_s)/gamma`, `E[y~|s] = (p~ V~x_s + b~ q~ V~y_s)/gamma` with `V~` the regime variances in overall-sd^2 units. A differential drift `m~_r`, `m~_f` of the shock means adds `(c~ m~_r + m~_f)/gamma` and `(m~_r + b~ m~_f)/gamma` to the two means, and inverting the mean map gives `p^ - p = m~_r / dV~x`, `q^ - q = m~_f / dV~y` (`dV~` = regime-2 minus regime-1 variance in overall-sd^2 units). Hence the drift that moves the curvature estimate by 10% is

`T_flow = 0.1 |q~| |dV~y|` (in units of the overall flow sd), `T_return = 0.1 |p~| |dV~x|` (in units of the overall return sd).

**The tolerance is proportional to the (unknown) curvature strength, so "0.34% of a sd" is not a universal number**: it is the value for `|q~| = 0.043`, which is what the note's system has at `h = 0.03` (its `p = -1.8`, `q = 0.9` are several times larger relative to the slopes than a square-root law would give: `p/b = -1/4` in units of the operating point, against `-1.8/0.35 = -5.1`). The check against the quadrature values:

### T5a. Proposition D drift tolerance re-derived for the note's system (rd4 part A, fresh code)

Zero-drift recomputation: h = 0.06: (b^, c^, p^, q^) = (0.3120, -0.1969, -1.8226, 0.8879); h = 0.03: (b^, c^, p^, q^) = (0.3405, -0.1986, -1.8050, 0.8960); h = 0.01: (b^, c^, p^, q^) = (0.3489, -0.1998, -1.8005, 0.8995).

eta_f drift in regime 2 at h = 0.03: m_f = 0.01: q^ = 1.235; m_f = 0.05: q^ = 2.587; m_f = 0.2: q^ = 7.604. eta_r drift: m_r = 0.05: p^ = -4.758; m_r = 0.2: p^ = -13.525.

| h | sd_x, sd_y of the note's system | p~, q~ (dimensionless strengths) | dVx~, dVy~ | eta_f drift moving q^ by 10% (shock units; % of regime-2 eta_f sd; first-order prediction) | resulting shift of the flow-mean difference in units of sd_x | std-coordinate formula 0.1 abs(q~) abs(dVy~) | eta_r drift moving p^ by 10% (shock units; % of regime-2 eta_r sd) | resulting shift of return-mean difference / sd_y | formula 0.1 abs(p~) abs(dVx~) |
|---|---|---|---|---|---|---|---|---|---|
| 0.06 | 0.0572, 0.0741 | -0.0795, 0.0864 | -0.598, 0.663 | 0.00539; 0.695%; 0.00518 | 0.00534 | 0.00573 | 0.00594; 0.400% | 0.00454 | 0.00475 |
| 0.03 | 0.0283, 0.0368 | -0.0392, 0.0431 | -0.632, 0.653 | 0.00264; 0.341%; 0.00262 | 0.00263 | 0.00281 | 0.00305; 0.206% | 0.00233 | 0.00248 |
| 0.02 | 0.0188, 0.0245 | -0.0261, 0.0287 | -0.638, 0.651 | 0.00176; 0.227%; 0.00175 | 0.00174 | 0.00187 | 0.00204; 0.138% | 0.00156 | 0.00166 |
| 0.01 | 0.0094, 0.0122 | -0.0130, 0.0143 | -0.642, 0.650 | 0.00088; 0.113%; 0.00088 | 0.00087 | 0.00093 | 0.00102; 0.069% | 0.00078 | 0.00084 |

At `h = 0.03` the drift of `eta_f` that moves `q^` by 10% is 0.00264 in shock units, i.e. 0.341% of regime 2's `eta_f` standard deviation (the referee's 0.34% is reproduced) and 0.00263 of the overall flow sd; the drift of `eta_r` that moves `p^` by 10% is 0.00305 (0.206% of that shock's sd, 0.00233 of the return sd). It halves when `h` halves (0.00539, 0.00264, 0.00176, 0.00088 at `h` = 0.06, 0.03, 0.02, 0.01). The closed form `0.1 |q~| |dV~y|` gives 0.00281 against the quadrature value 0.00263 (7% high, the neglected second-order terms); the first-order prediction in shock units (0.00262) matches to 1%. The zero-drift and drifted values of the note's referee-2 paragraph are reproduced (`q^ = 1.235 / 2.587 / 7.604` for `m_f = 0.01 / 0.05 / 0.2`, `p^ = -4.758 / -13.525` for `m_r = 0.05 / 0.2`; and `(p^, q^) = (-1.805, 0.896)` at zero drift).

### 5.2 Mapping the shock size `h` to the data

`h` is the shock standard deviation relative to the operating-point scale. In Proposition D the operating point `(f0, r0)` is the fixed point around which `x = f - f0`, `y = r - r0` are measured, and the curvature is that of `phi` at `f0` (for a square-root law `p/b = -1/(4 f0)` in units where `f0` is the scale). The mapping used: `h_x = sd(flow shock) / |f0|`, with `f0` alternatively the absolute mean flow, the median absolute flow, the mean absolute flow or the 99th percentile of absolute flow of a bar, and `h_y` the same for returns; there is no single correct choice because signed flow has no natural nonzero level, so all are reported.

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

The mean signed flow of a bar is 0.2% to 2.5% of its standard deviation by stratum (pooled `-0.006` BTC, `-0.014` ETH), so an operating point at the mean has `h_x` of 40 to 507 (pooled 165 and 73). With `f0` = the typical absolute flow of a bar (mean or median) `h_x` = 2.3 to 6.8. Only if the reference point is the 99th percentile of absolute flow (3.4 to 4.0 sd) does `h_x` fall to 0.25 to 0.29, and that is not a typical state. The note checked the expansion up to `h = 0.06` (errors `O(h^2)`, about 1.3% relative at `h = 0.06`) and found that the quadratic system has no real solution in 9.1% and 19.9% of Gaussian draws at shock scale 0.2 and 0.3 (its own Lemma-1 check, quoted from the note, not re-run). The small-shock premise of Propositions D and E therefore fails by a factor of 40 to 110 at the typical-flow scale and by 4 to 5 even in the most favourable mapping.

### 5.3 Observed regime-mean differences against the tolerance

`T` below is `0.1 x kappa x |dV~|` at the variance contrast of each design (regime 0 against the last regime), with `kappa` the curvature strength: the note system's own strengths at `h = 0.03` (`|p~| = 0.039`, `|q~| = 0.043`), and a square-root-law reference (`|b~| = |c~| = 0.6`, `kappa = 0.6 h/4` = 0.0045, 0.015, 0.045, 0.15 for `h` = 0.03, 0.1, 0.3, 1). `obs` = |regime-mean difference| / overall sd; `se` = block-bootstrap standard error.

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

Reading.

- **[REFEREE 2026-09-25, added; summary of the drift finding in the corrected wording]** The zero-drift premise cannot be established on this data. It is violated by an order of magnitude or more in the one scheduled-event design tried (funding minutes, below). In the other designs the observed differences are of the same order as a tolerance that is itself tiny (0.0019 to 0.0081 of a standard deviation for the flow in the four well-measured designs), so drift cannot be excluded, and verifying it would need many more independent blocks (next bullets and T5c). Earlier drafts described the premise as failing "by orders of magnitude"; that was stronger than the data support outside the funding-minute design.
- **Neither zero drift nor a large violation is established in the well-measured clock and volatility designs.** `obs/T` (note strength) is 0.2 to 1.6 in BTC and 0.4 to 3.0 in ETH for `sessions3`, `asia_vs_us2`, `weekend2`, `trailvol3`; `se/T` is 0.4 to 1.2 there. So a differential drift of the size that corrupts `q^` by 10% is neither excluded nor detected. [REFEREE 2026-09-25, added: several of these differences are consistent with zero, namely within two bootstrap standard errors in 5 of the 8 pooled flow rows (all except `trailvol3`, 3.7 and 7.9 standard errors, and ETH `weekend2`, 2.2) and in all 8 pooled return rows, where `obs/T` is 0.05 to 0.6 (the standard errors are probably too small, §3). The `trailvol3` regimes are defined from past returns and are endogenous (§4.3).] Where the mean difference is large enough to see, the point estimate exceeds the tolerance: `trailvol3` 1.4 times in BTC (about one standard error above the tolerance) and 3.0 times in ETH (about five standard errors above it), ETH `weekend2` 2.5 times (1.3 standard errors above), and in single calendar years up to 5.4 times (for example BTC `sessions3` in 2026; T5b summary).
- **The scheduled-event design fails the zero-drift requirement in the return mean, by an order of magnitude or more; this is the only design where it does.** In the funding-minute design the differential return mean is 122 times (BTC, about 6.0 standard errors from zero in this note's bootstrap, 5.3 in the referee's own) and 39 times (ETH, 3.5 standard errors, 3.4 in the referee's) the tolerance (`d_y = +0.092` and `+0.055` sd in the units of T4, bootstrap se 0.017 [REFEREE 2026-09-25: the same differences are 0.0988 and 0.0580 in T5b, whose denominator is the overall sd instead of the root of the average regime variance; the ratio 0.934 (BTC) and 0.948 (ETH) equals the ratio of the two sds, 6.72 / 7.19 bp and 8.90 / 9.38 bp from T1 and T3, so this is a normalisation difference, not two different quantities]), and the differential flow mean is 32 times (BTC, 2.5 standard errors) and 5.8 times (ETH, 0.5 standard errors, not distinguishable from zero) the tolerance. The comparison group is the minute 00 of the other hours, the regime sizes are small (28,117 and 4,015 bars), the funding hours 00/08/16 UTC are the Binance USDT-perpetual settlement times from my background knowledge and were not verified in this data, and no multiplicity correction was made; the point is only that an exogenous, scheduled regime does not by itself carry zero drift. The top-of-hour design cannot be assessed at all: `se/T` is 5.2 to 5.3 for the flow and 5.2 to 7.1 for the return.
- **The tolerance is about ten times smaller if the curvature is that of a square-root law at a valid `h = 0.03`** (`kappa = 0.0045`): `se/T` then becomes 3.5 to 12 in the four well-measured designs. To verify a zero differential drift to within a third of that tolerance would need (3 se/T)^2 times as many independent blocks: 1 to 14 times the present sample at the note's curvature strength, 99 to 1,238 times at the square-root strength for `h = 0.03` (T5c; the present sample is 446 three-day blocks, 3.7 years).
- **Drift and curvature are not separable from the regime means.** With two regimes the two mean differences are two equations for the two curvatures and the two differential drifts; with `S` regimes there are `2(S-1)` difference equations for the two curvatures plus `2(S-1)` differential drifts, so the counting is short by two for every `S`; Proposition D is identified only under the extra restriction that the drifts are zero, and nothing in the data can test that restriction.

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

### 5.4 Sign symmetry of `E[return | flow]`

The square-root law is an odd function, and signed flow has mean about zero, so the natural operating point of a signed-flow model is `f0 ~ 0`, where the second-order Taylor coefficient of an odd smooth function vanishes (and where the square-root law itself has a cusp, outside every local expansion in the note: its residue 2). A direct check: bin the bars by `|flow|` (quantiles 0, 50, 80, 95, 99, 100%), take the mean return over positive-flow bars `m+` and over the mirrored negative-flow bars `m-`; an odd conditional mean has `m+ + m- = 0`.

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

The even part `A = m+ + m-` is 3% to 9% of the odd part in the four lower bins (block-bootstrap sd 0.4% to 0.9%: nonzero but small) and statistically zero in the top 1% bin. So `E[y | x]` is close to odd; a quadratic (even) component exists but is small, and it cannot be told apart from drift, the simultaneity of the two equations and the sample's upward BTC trend (mean return 0.0012 sd) without an identifying assumption. This is a reduced-form check, not a test of the structural `phi`.

### 5.5 What the mean-channel pipeline returns (diagnostic only)

The Proposition D output for the data, with `(b~, c~)` from the same regime covariances (§6) and the first and last regime's mean and variance differences. **These are not curvature estimates**: the premises (small shock, zero drift) fail, and the numbers are shown to see how design-dependent they are.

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

`p~` has point estimates between `+0.001` and `+0.005` in every design with a finite interval (95% intervals within about `+/-0.011`); `q~` is `+0.003` for BTC `sessions3` and `-0.006` for BTC `trailvol3` (95% intervals `[-0.003, +0.009]` and `[-0.009, -0.003]`, touching but not overlapping), `-0.002` and `-0.013` for the same two ETH designs, `-0.007` and `-0.010` for `weekend2`, and it changes sign across calendar years within a design (BTC `sessions3`: `+0.021` [0.005, 0.044] in 2026 against `+0.003` pooled; full year-by-year table in `results/tables.md`, T9). For scale, the small-`h` square-root formula `|p~| = 0.6 h/4`, applied outside its range as an order of magnitude only at the typical-flow `h_x` of 2.3 to 6.8, would give 0.35 to 1.0, about two orders of magnitude larger than anything observed.

## 6. Theorem A: the linear slopes

Model `y = b x + eta_r`, `x = c y + eta_f` in standardised coordinates (`b~ = b sd_x/sd_y`, `c~ = c sd_y/sd_x`, `b~ c~ = b c`; stability needs `|bc| < 1`). Two regimes: exactly identified, the eigenvectors of `Sigma_1^-1 Sigma_2` give the rows of the structural matrix, and of the two labellings of the eigenvectors the one with `|bc| < 1` is chosen (the other gives `1/(bc)`). Three regimes: least squares on the nine covariance moments with the eight parameters `(b, c, 3 tau_r^2, 3 tau_f^2)` (over-identified), and the three pairwise two-regime solutions are reported as a stability check. Block bootstrap: non-overlapping 3-day blocks, `B = 1000` (`S = 2`) or 500 (`S = 3`), the shares of draws with a stable root are 1.00 everywhere. OLS in the same coordinates gives `b~ = c~ = corr` = 0.63 (simultaneity-biased reference).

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

Reading.

- **Two-regime clock designs are not informative.** For `asia_vs_us2`, `weekend2`, `topofhour2`, `funding2` the 95% interval of `b~` is 0.63 to 1.87 wide in the pooled sample, and narrow (width at most 0.5) in at most one of the five cells of a design (BTC `asia_vs_us2`: one; the others none for `b~`; ETH `topofhour2`: one for `c~`). The interval typically spans most of the stability region and the point estimates jump between years (BTC `asia_vs_us2`: `b~` = 0.85, 0.38, 0.11, 1.03 and `c~` = -0.40, 0.42, 0.52, -0.92 in 2023-2026).
- **Three-regime designs give finite intervals** (4 to 5 of 5 cells with width at most 0.5 for `sessions3` in both symbols and for `trailvol3`, with the exception of the 2023 BTC `sessions3` and the 2024 `trailvol3` cells, where the bootstrap includes degenerate draws). BTC `sessions3`: `b~ = 0.53, 0.35, 0.36, 0.29` and `c~ = 0.30, 0.44, 0.31, 0.34` in 2023-2026, pooled `0.49` [0.37, 0.65] and `0.19` [-0.06, 0.33]; ETH `sessions3`: `b~ = 0.43, 0.42, 0.50, 0.37`, `c~ = 0.38, 0.31, 0.19, 0.33`, pooled `0.43` [0.32, 0.50] and `0.27` [0.19, 0.39]. `trailvol3` by year gives `b~` 0.31 / 0.23 / 0.22 / 0.28 and `c~` 0.53 / 0.52 / 0.44 / 0.35 for BTC, `b~` 0.38 / -0.30 / 0.28 / 0.32 and `c~` 0.43 / 0.79 / 0.43 / 0.39 for ETH (the 2024 cells are degenerate). So by calendar year the two three-regime designs overlap in all eight comparisons (T7d), but the pooled sample does not agree: the BTC pooled `trailvol3` estimate `b~ = 0.08` [-0.14, 0.23], `c~ = 0.56` [0.45, 0.71] differs from every yearly `trailvol3` estimate (0.22 to 0.31) and from `sessions3` (`0.49`, `0.19`), with non-overlapping intervals for BTC `b~` and `c~` and for ETH `b~`. Pooling across years mixes different volatility levels within a regime, and the trailing-volatility regimes are endogenous (§4.3), so I read the disagreement as a violation of the identifying assumption in at least one design rather than as sampling noise, but this was not isolated further.
- **The pairwise two-regime estimates within `sessions3`** are consistent with each other (BTC `b~` 0.49 [0.38, 0.68], 0.55 [-0.66, 0.91], 0.45 [0.15, 0.74]) but the pair (Asia, US) alone is uninformative: the information comes from the (Asia, Europe) contrast, whose eigenvalue gap is the largest (0.20, z = +3.0), not from the pair with the largest variance contrast (Asia, US: return variance ratio 1.86, gap 0.10).
- **The intervals are 5.6 to 38 times wider than i.i.d. Gaussian shocks would give** in nine of the ten two-regime designs, for the same sample sizes and the same estimated eigenvalues (T7c; ETH `funding2`, with 4,016 bars in one regime, gives ratio 1.0 because the Gaussian interval is wide too): the eigenvalue gap alone would give widths of 0.014 to 0.33 (1.58 for ETH `funding2`), the bootstrap on the data gives 0.16 to 1.87, so most of the weak identification comes from heavy tails and dependence, not from the size of the variance contrast.
- **Sensitivity.** The USD-weighted flow, 7-day blocks and the removal of exactly-zero-return bars leave the well-identified cells nearly unchanged (BTC `sessions3` `b~` 0.38 to 0.49; the two-regime cells stay uninformative; BTC `asia_vs_us2` with USD flow flips to `b~ = -0.78`, an unstable draw). Winsorising both series at their 99.9th percentile of absolute value (0.1% of bars) moves the BTC `sessions3` estimate from `b~ = 0.49`, `c~ = 0.19` to `0.39`, `0.33`, a change of about a third of the interval width (to the edge of the interval for `c~`), so the pooled slope estimates depend on a handful of extreme bars (the top 100 bars carry 5.2% of BTC and 7.5% of ETH squared returns; ETH `sessions3` moves less: `0.43` to `0.41` and `0.27` to `0.30`).
- **`b~ c~` is 0.09 to 0.16** in the finite-interval cells (0.05 for the pooled BTC `trailvol3` estimate), so the simultaneity factor `1 - bc` is about 0.84 to 0.91 and the feedback loop is weak; this holds in both symbols. The 3-regime least-squares residual (rms of the scaled moment residuals) is 0.0004 to 0.0059; I did not compute an over-identification test, and with kurtosis above 100 the residual scale that noise alone would produce was not established.

## 7. Verdict and what would have to be true

**Proposition D (curvature from regime means): not meaningful on this data.** A real-data test would either return a regime-dependent drift, or nothing, and could not be distinguished from a curvature estimate. The reasons of §0 are (i) `h` far above the small-shock range, (ii) a zero-drift premise that cannot be established (regime-mean standard error 0.002 to 0.005 sd against a tolerance of 0.0003 to 0.003 sd, so drift cannot be excluded in the well-measured designs; it is violated by an order of magnitude or more, 39 to 122 times the tolerance in the return mean, only in the one scheduled design tried), and (iii) a natural operating point at zero flow where the local quadratic term of an approximately odd impact function is near zero. Running the pipeline is possible (§5.5) but its output has no interpretation under the note's assumptions. [REFEREE 2026-09-25, narrowed; the earlier text called these "three independent reasons" and called (ii) "not verified ... and violated ... by 39 to 122 times" without the qualification above.] **Which reasons carry the verdict after the correction:** (i) and (iii) are each sufficient on their own and carry the verdict for Proposition D; they are reinforced by the counting being short by two (§5.3: drift and curvature cannot be separated from regime means and the zero-drift restriction cannot be tested from the data) and by (ii) at its narrowed strength (zero drift cannot be verified with this sample, and one design violates it clearly). The verdict does not rest on a claim that zero drift fails by orders of magnitude. For Theorem A the "weakly identified only" verdict below rests on the wide, design-dependent intervals and on the local-slope reading needing the small-shock premise of (i).

**Theorem A slopes: meaningful only as a weakly identified, design-dependent linear-system summary**, and only from three-regime designs estimated year by year. It says nothing about nonlinearity, and Theorem A's reading as a local slope at a reference point also needs the small-shock premise. The `b~`, `c~` ranges above are usable as an order-of-magnitude description of the simultaneous linear system at one-minute resolution (impact about 0.2 to 0.5 sd of return per sd of flow, feedback about 0.2 to 0.55, feedback loop `b c` about 0.1 to 0.16), not as validated structural slopes.

**What would have to be true for a real-data test of Proposition D to be meaningful:**

1. *A small-shock operating point.* `h = sd(shock)/|f0| <= 0.06`, i.e. a persistent flow level `|f0|` of at least 17 shock standard deviations. One-minute signed taker flow has mean about zero and its 99th percentile of absolute flow is only 3.4 to 4.0 standard deviations; states with a sustained large flow imbalance would have to be the regimes (an operating-point regime, not a variance regime), or the data would have to come from a coarser, persistent order-flow measure (metaorder flow), which the files here do not contain.
2. *Exogenous scheduled regimes with verified zero differential drift.* Regimes fixed by the clock or by an event calendar (scheduled macro releases, auctions), not by past returns or flow (the past-only trailing-volatility regimes already carry the largest flow-mean differences), with a differential mean of the flow shock and of the return shock below `0.1 kappa |dV~|`, about 0.0003 to 0.003 of a sd, verified with a standard error at most a third of that: 1 to 14 times (note curvature strength) or 99 to 1,238 times (square-root strength at `h = 0.03`) the present number of independent blocks, before any multiplicity issue. The funding-minute regime, the only scheduled one tried, is off by 39 to 122 times the tolerance in the return mean [REFEREE 2026-09-25: this is one design, so it shows that a scheduled regime does not by itself carry zero drift, not that zero drift fails generally; in the other designs drift can be neither excluded nor detected]. An event calendar (FOMC, CPI, payrolls with known timestamps) was not available in this environment and was not tried.
3. *Regime-invariant structural functions.* `b`, `c` and the shape of `phi` identical across regimes. The 1% depth proxy does not suggest a session-varying impact coefficient, but the pooled `sessions3` and `trailvol3` slope estimates disagree, so at least one design violates the assumption.
4. *A non-negligible structural variance contrast between the two shocks.* A log gap of the two structural variance ratios of at least about 0.3 with tails light enough that the interval is finite; observed clock gaps are 0.03 to 0.39 (BTC 0.03 to 0.20, ETH 0.05 to 0.39), and the iid-Gaussian benchmark shows heavy tails and dependence multiplying interval widths by 5.6 to 38.
5. *Coverage of the second-order term.* A local quadratic expansion also requires `f0 != 0` and a smooth impact function there; the literal square-root law is not.

## 8. Not checked (and open)

- The over-identification test of the three-regime least-squares fit (size and power under heavy tails and dependence) was not computed; only the residual rms is reported.
- Bar sizes other than one minute; other regime definitions (trailing volume or depth terciles, event calendars, announcement windows, volatility measures other than the trailing 60-minute realised variance, other lookback lengths); the intraday `bookdepth` liquidity as a regime variable or as a regressor; the per-second `bookticker` `ofi` (two days, construction not established).
- The official Binance kline endpoint documentation could not be fetched (only the landing page); the taker-buy definition rests on the data tests, the public-data README's column list and a search result of the array layout. The `bookdepth` mapping (`bid1` = 1% band notional, and so on) rests on the data behaviour and a community post; no producing script exists in the repository. The funding-time assumption (00/08/16 UTC) is background knowledge, not checked.
- The USD flow is `x * hlc3`, not signed quote volume; the results for it are a sensitivity only.
- The drift-tolerance analysis is first-order and for independent Gaussian shocks (as in the note); the data are heavy-tailed (excess kurtosis 117 to 469) and dependent. The tolerance for other shock families, for a drift that also changes the variance, and for the `S >= 3` mean map was not analysed. The `h` mapping has no unique definition; four are reported.
- The block bootstrap with 3-day blocks (7-day blocks as a sensitivity) does not capture the long memory of volatility; the intervals are probably too narrow. [REFEREE 2026-09-25, added: the bootstrap also holds the regime labels and the trailing-volatility tercile thresholds fixed (it resamples blocks of daily sufficient statistics), a further small understatement of uncertainty; and the referee's own 300-draw bootstrap gave -0.25 for the lower bound of the pooled BTC `trailvol3` `b~` interval against -0.14 here (500 draws), so that bound is not stable.]
- [REFEREE 2026-09-25, added] The independent referee did not check a number of items in this note (the Proposition D quadrature solve, per-year strata, the Gaussian-benchmark widths, the sensitivity variants, several two-regime designs, the counting and rank-condition claims, the block-count multiples, the `bookdepth` semantics, the Binance documentation for `taker_buy`, the funding times); the full list is in "Independent referee round (2026-09-25)" above. The corrections made after the referee round have not been re-refereed.
- I did not test whether the heavy-tail sensitivity (winsorisation) also affects the mean-difference results; the regime means were not winsorised.
- Multiple comparisons: seven designs, five strata and two symbols were examined and no multiplicity correction was applied; the funding-minute result in particular is one of many.
- The by-year and pooled interpretations in §6 of *why* the pooled `sessions3` and `trailvol3` estimates disagree are readings, not isolated by an experiment.
- Statements about the note's own earlier numbers (`h <= 0.06` checks, the no-real-root fractions) are quoted from the note and were not re-run in this scoping, except the Proposition D drift tolerance (§5.1), which was recomputed.
- The naive-hedge paper-trading test on this machine and everything under `applications/crypto_prop_trading` were not opened, run or modified. One repository-wide content search for the strings `bookdepth`/`bid1_qty` (to look for a producing script; it reported file names only) also scanned that directory read-only and listed three JSON files there, which I did not open. The main working tree of the repository was never switched (no `git checkout` was run there; the worktree `D:/mdr-p23b` was used throughout).

## 9. Files and reproduction

All under `research/problem23_nonlinear_price_orderflow_identification/real_data/` (small files only, no data copies; scripts run one at a time with `OMP_NUM_THREADS=MKL_NUM_THREADS=OPENBLAS_NUM_THREADS=1`, each under a minute to ten minutes on this laptop except `rd5`, about ten minutes):

- `rd_common.py` (loader, proxies, exclusions, sufficient statistics, Rigobon estimators, Proposition D mean map), `rd_designs.py` (regime designs, block bootstrap).
- `rd0_estimator_selfcheck.py` (estimators on simulated linear data), `rd1_column_semantics.py`, `rd2_proxies_and_hygiene.py`, `rd3_regime_variances_and_means.py`, `rd4_drift_tolerance_and_scale.py`, `rd5_linear_slopes_block_bootstrap.py`, `rd7_gaussian_iid_benchmark.py`, `rd6_make_tables.py` (+ `rd6_extra_blocks.py`) which writes `results/tables.md` and `results/tables_blocks.json`, and `rd8_assemble_note.py` with `note_template.md`, which assembles this note from the template and the table blocks.
- `results/rd0_...json` to `rd7_...json` (all numbers), `results/tables.md` (all tables, including the year-by-year mean-channel diagnostic T9 not reproduced here).
