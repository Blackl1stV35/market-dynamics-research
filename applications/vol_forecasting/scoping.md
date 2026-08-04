# Application scoping — does the problem-2 hyper-rough machinery forecast volatility?

Branch `applications/volatility-forecasting-rough-vol`. Stage 1 (cheap go/no-go gate).
2026-08-04. Claim labels as elsewhere in this repo: **[NUMERICAL]** (measured here,
scripts committed), **[KNOWN]**, **[PROVEN, P2]** (established in
`notes/problem2_hawkes_exponent_gap/attempt1.md`, not re-derived), **[READING]**
(interpretation).

---

## 0. Verdict up front

**NO-GO. Do not proceed to a pre-registered stage 2.**

The theory-corrected hyper-rough forecaster beats the two baselines this scoping stage was
asked to beat (EWMA, GARCH(1,1)) — but so does every other realized-variance model,
including a 4-parameter HAR regression. Against the standards that actually matter it is
**not better and carries no incremental information**:

| test | result |
|---|---|
| best model in any of the 12 symbol×horizon cells (QLIKE) | **0 of 12** (the α≤0.45 variant wins 1) |
| Diebold–Mariano vs HAR-RV | better in 5/12 cells, **0 significant wins**, 1 significant loss |
| DM vs the plain 2018 RFSV forecast formula | better in 5/12, 3 significant wins, 1 significant loss |
| DM vs a nonparametric ACF BLUP (same lag window, no theory) | better in 6/12, 3 wins / 3 losses |
| **joint forecast-encompassing**: add the theory forecast to {HAR, RFSV, AR-BLUP} | **0 of 12 significant positive coefficients** (largest positive t = +1.21) |

And the mechanism is not a tuning failure — it is structural, and §5 argues that
**problem 2's own Proposition 1 predicts it**. The α-dependent part of the hyper-rough
two-point function is precisely the part that whitens under aggregation; at any window long
enough for the integrated object to exist, there is nothing α-specific left to forecast.
Out-of-sample forecasts built at α = 0.15 (deep hyper-rough) and α = 0.70 (ordinary rough)
correlate **0.91–0.99**. The parameter that the whole reconciliation is about has no
forecasting footprint.

One thing that did come out clean and is worth recording: the GJR pipeline run on these four
real series returns apparent Ĥ = 0.084–0.211 (§4), i.e. real data sits in the band problem 2
predicts for empirically-measured Hawkes kernels. The reconciliation is not contradicted.
It just is not a forecasting edge.

---

## 1. What was actually built, and why that is the right object

Problem 2 constrains the design in three ways that were honoured literally:

1. **[PROVEN, P2 §4]** For α ≤ 1/2 the spot variance does not exist — the mean-rescaled
   intensity degenerates into a sparse spike field (Var ≥ cT^{1−2α} → ∞ while C^T_t → 0 in
   probability). So there is no "local volatility roughness" to estimate, at any window
   length. Only the **integrated** variance is an honest observable. Everything here is
   built on daily realized variance and nothing else. (This is also independently why the
   short-intraday-window local-Hurst approach flagged as a prior dead end could never have
   worked: it estimates a quantity the theory says does not exist.)
2. **[PROVEN, P2 §5]** H = α − 1/2 < 0 is *not* a Hölder exponent; it indexes the
   on-diagonal divergence of the two-point function γ(u) ≍ c_α u^{2H}. Substituting a
   negative H into an fBm/RFSV kernel is exactly the error P2 diagnoses, so the forecaster
   is built from γ itself, never from an H.
3. **[PROVEN, P2 §3+§7]** The right γ is the Mittag-Leffler one, f^{α,λ} with Laplace
   transform λ/(λ + z^α), and it must be aggregated to the observation window before being
   compared to anything measurable.

Implementation (`hyperrough.py`). γ is computed in the frequency domain rather than from the
Mittag-Leffler series (which is numerically unusable for α < 1/2 — P2 §10 hit the same wall
and used a spectral quadrature):

    S(ω) = |λ/(λ + (iω)^α)|²  = λ² / [ (λ + ω^α cos(πα/2))² + ω^{2α} sin²(πα/2) ]
    C(ℓ) = (1/π) ∫₀^∞ S(ω) · 2(1−cos ω)/ω² · cos(ωℓ) dω          (Δ = 1 day)

The middle factor is the Fejér kernel of the one-day aggregation window; C(0) = Var(RV_daily),
C(ℓ) its autocovariance. Evaluated by alias-folding a fine ω-grid onto a 4096-point real FFT,
which gives all lags at once. Sanity check reproduced: γ(u) ~ u^{2α−1} at small u for α<1/2,
finite γ(0) for α>1/2. Only correlations C(ℓ)/C(0) are used, so the level constant
Fbar/(μ*λ) never needs calibrating.

Two further terms, both from P2 §7: a **nugget** at lag 0 only (P2's point-process "quantum
noise" σ²_q, plus real-data RV estimation error), and the map from the level ACF of RV to the
ACF of log RV under a lognormal marginal, ρ_log = log(1 + ρ_lev·CV²)/log(1+CV²). The forecast
is then the exact best linear predictor (BLUP, 100 lags) of h-day-ahead average log RV under
that theory-implied ACF. (α, λ, nugget) are fit on the training window only, by least squares
against the empirical log-RV ACF at lags 1–120.

**Honest flag** [READING]: P2 §7 caveat (a) already notes that the exact theory is for second
moments of *linear* RV while the empirical pipeline lives in logs, and that no log-moment
theorem exists. The lognormal map above is the minimal bridge, not a theorem. §5 shows the
verdict is insensitive to it: the forecast barely moves across the whole α range, so no
refinement of the log-mapping could rescue it.

## 2. Data and protocol

`build_rv.py`. No new data acquisition.

| series | RV construction | span | days |
|---|---|---|---|
| XAUUSD | Σ squared 5-min log returns per session | 2020-01-03 .. 2026-06-23 | 1665 |
| USDJPY | same | 2020-01-03 .. 2026-07-08 | 1085 |
| GBPJPY | same | 2020-01-03 .. 2026-07-08 | 1033 |
| BTC | Garman–Klass from daily OHLC (no intraday history in-repo) | 2015-07-21 .. 2026-08-02 | 4030 |

Two data traps found and fixed, both worth recording:
* The MT5 M1 exports are **padded to a full 1440 bars/day**: Saturdays and Sunday 00:00–22:00
  are repeats of the last real price. Naively grouping by calendar date manufactured ~340
  phantom "Sunday" sessions per symbol and inflated XAUUSD to 2007 days. The real week runs
  Sun 22:00 → Fri 21:00 in file timestamps, so the session day is the 22:00→22:00 window
  (+2h shift); days with fewer than 100 non-zero 5-min moves are dropped as padded/holiday.
  After the fix: Mon–Fri only, daily vol √RV for XAUUSD 0.84% (median) / 1.09% (RMS) and
  USDJPY 0.43% / 0.57%, both plausible.
* One corrupt Coinbase bar (2017-04-15, low = 0.06 against an open of 1173) put a
  log-range of 9.9 into BTC, contributing a single GK "variance" of 49 and dragging mean
  BTC daily vol to 11.7%. Filtered on OHLC consistency; mean drops to a sane 3.9%.

Protocol (`run_scoping.py`), fixed before any test-set number was looked at:
expanding window, initial train 800/500/500/1500 days, all models re-estimated every 126
days on data strictly up to the forecast origin; target at origin t is
(1/h)·Σ_{i=1..h} RV_{t+i} for h ∈ {1, 5, 22}; losses QLIKE (variance scale) and MSE on
log RV; every model receives the same in-sample-only additive shift in log space (the
QLIKE-optimal shift has the closed form b = log mean(y/e^f)), so no model is penalised for
a Jensen/scale offset it does not own; Diebold–Mariano with Newey–West HAC, lag h+10.

Competitor set — deliberately including two baselines *stronger* than the ones asked for,
because a comparison against EWMA and GARCH alone would have produced a misleadingly
positive answer:

| model | what it is |
|---|---|
| `const` | training-mean RV (floor) |
| `ewma` | EWMA on RV, decay fit in-sample by QLIKE — **dumb baseline 1** |
| `garch11` | GARCH(1,1) QMLE on daily returns — **dumb baseline 2** |
| `har` | Corsi HAR-RV in logs, direct h-step — the field's workhorse |
| `rfsv` | Gatheral–Jaisson–Rosenbaum 2018 rough-vol forecast formula, H from the GJR pipeline on train — the *standard* rough-vol forecaster |
| `ar_yw` | BLUP on the **empirical** training ACF, same 100-lag window — isolates "generic long-memory linear prediction" from anything theoretical |
| `hyperrough` | the object above, α free |
| `hr_a45` | the same, α constrained to ≤ 0.45 (the measured Hawkes range: Hardiman–Bouchaud ≈ 0.45, empirical band 0.15–0.45) |

`ar_yw` is the load-bearing control. Without it, any win of `hyperrough` over HAR would be
uninterpretable — it could just be "100 lags beat 22 lags".

## 3. Results [NUMERICAL]

Out-of-sample QLIKE (lower better; `*` = best in row). n_oos ranges 511–2529.

| sym | h | const | ewma | garch11 | har | rfsv | ar_yw | **hyperrough** | hr_a45 |
|---|---|---|---|---|---|---|---|---|---|
| XAUUSD | 1 | 0.5920 | 0.1913 | 0.1840 | 0.1386 | **0.1329\*** | 0.1490 | 0.1373 | 0.1367 |
| XAUUSD | 5 | 0.5211 | 0.1788 | 0.1984 | 0.1458 | **0.1296\*** | 0.1464 | 0.1444 | 0.1479 |
| XAUUSD | 22 | 0.4633 | 0.2279 | 0.2655 | 0.2290 | **0.1588\*** | 0.2131 | 0.2178 | 0.2065 |
| USDJPY | 1 | 0.4438 | 0.3716 | 0.3741 | **0.2581\*** | 0.2678 | 0.2822 | 0.2931 | 0.2634 |
| USDJPY | 5 | 0.3195 | 0.2779 | 0.3078 | **0.2220\*** | 0.2418 | 0.2306 | 0.2373 | 0.2284 |
| USDJPY | 22 | 0.1939 | 0.1986 | 0.2127 | 0.1786 | 0.2016 | 0.1916 | 0.1874 | **0.1694\*** |
| GBPJPY | 1 | 0.4928 | 0.2522 | 0.2934 | 0.1918 | **0.1912\*** | 0.2194 | 0.1997 | 0.1971 |
| GBPJPY | 5 | 0.3966 | 0.2077 | 0.2657 | 0.1840 | **0.1751\*** | 0.2022 | 0.1864 | 0.1814 |
| GBPJPY | 22 | 0.3083 | 0.1839 | 0.2367 | 0.1737 | **0.1529\*** | 0.1822 | 0.1698 | 0.1655 |
| BTC | 1 | 0.8754 | 0.6671 | 0.5610 | 0.5438 | 0.5638 | **0.4977\*** | 0.5538 | 0.5529 |
| BTC | 5 | 0.5732 | 0.4126 | 0.3388 | 0.3366 | 0.3618 | **0.3303\*** | 0.3465 | 0.3478 |
| BTC | 22 | 0.4154 | 0.2753 | 0.2881 | 0.2827 | 0.3120 | **0.2746\*** | 0.2806 | 0.2779 |

log-MSE ranks the same models the same way (full table in `results/scoping_results.json`).

DM tallies for `hyperrough` (12 cells, QLIKE):

| vs | better in | significant wins | significant losses |
|---|---|---|---|
| ewma | 11/12 | 4 | 0 |
| garch11 | 11/12 | 5 | 0 |
| **har** | 5/12 | **0** | 1 |
| **rfsv** | 5/12 | 3 | 1 |
| **ar_yw** | 6/12 | 3 | 3 |

So the headline the scoping brief asked about — "beyond a simple GARCH(1,1) or EWMA" — is
technically *yes* on the three FX/metal series: +11.9% to +31.9% QLIKE against GARCH(1,1)
and +4.4% to +28.2% against EWMA, mostly significant. (On BTC even that evaporates:
+1.3 / −2.3 / +2.6% against GARCH(1,1), because a GK range proxy makes the daily-return
GARCH relatively stronger.) And the FX/metal improvement is entirely attributable to *using
realized variance in logs with a long memory*, which HAR and RFSV had in 2009 and 2018
respectively. Against those, zero significant wins over HAR and a coin flip against
everything else.

**The decisive test.** Regress out-of-sample log RV on the three standard forecasts jointly
plus the theory forecast, HAC t-stat on the last coefficient:

    log y = a + b₁·f_HAR + b₂·f_RFSV + b₃·f_AR-BLUP + c·f_theory

| theory forecast | max abs t on c | significant at 5% | of which **positive** |
|---|---|---|---|
| `hyperrough` | 1.84 | 0 / 12 | **0** |
| `hr_a45` | 3.17 | 3 / 12 | **0** (all three negative) |

Zero incremental information, on four series, three horizons, two loss functions. The three
"significant" cells for the α≤0.45 variant have negative coefficients — that is collinearity
noise, not signal. For contrast, the nonparametric `ar_yw` control *does* add real information
beyond HAR (t = +19.7, +9.1, +5.8 on BTC): the long-lag linear machinery is genuinely worth
something; the theory-specified version of it is not.

## 4. What the calibration says [NUMERICAL]

Fitted parameters on each first/last training window (`diagnostics` in the results JSON):

| sym | train end | α (free) | λ | nugget | ACF SSE | Ĥ (GJR, q=2, log-RV) |
|---|---|---|---|---|---|---|
| XAUUSD | 801 / 1557 | 0.95 / 0.81 | 0.10 / 0.10 | 0.36 / 0.28 | 0.87 / 0.39 | 0.150 / 0.140 |
| USDJPY | 501 / 1005 | 0.81 / 0.49 | 0.040 / 0.020 | 0.46 / 0.22 | 0.34 / 0.14 | 0.116 / 0.115 |
| GBPJPY | 501 / 1005 | 0.79 / 0.95 | 0.079 / 0.040 | 0.20 / 0.44 | 0.19 / 0.27 | 0.211 / 0.158 |
| BTC | 1501 / 4021 | 0.61 / 0.53 | 0.063 / 0.040 | 0.54 / 0.54 | 0.04 / 0.16 | 0.119 / 0.084 |

Two readings.

**(a) The one positive result.** The GJR pipeline on real daily log-RV returns Ĥ = 0.084–0.211
across four independent series. P2 §7 predicts that empirically-measured Hawkes kernels
(α ∈ 0.15–0.45) fed through the *extended* theory should make this pipeline read
Ĥ ≈ 0.03–0.11 on the linear-RV chord and lower on log-RV moments, against a naive
α − 1/2 < 0. The measured values sit at or slightly above that band and comfortably inside
the literature's 0.05–0.15. **[READING]** This is a consistency observation on four series,
not a test — but it does not contradict the reconciliation, and the three FX/metal series
were never part of the evidence P2 was built on.

**(b) Daily data does not select the hyper-rough regime.** Fitting α freely against daily
log-RV drives it to 0.49–0.95, i.e. *out* of the hyper-rough band, and the ACF SSE is
monotone decreasing in α on every series (XAUUSD: 2.45 / 1.27 / 1.09 / 0.95 / 0.88 at
α = 0.15 / 0.30 / 0.45 / 0.70 / 0.90). This is not evidence against P2 — the microstructure
α is measured on order flow at the tick scale, not on daily RV — but it does say the
daily-aggregated observable carries almost no information about α. Which is §5.

## 5. Why it fails — and why P2 says it had to

**[NUMERICAL]** Refit the model at *fixed* α ∈ {0.15, 0.30, 0.45, 0.70, 0.90}, each with its
own best λ and nugget, and correlate the resulting out-of-sample forecast series
(`diagnose.py`):

| sym | min pairwise corr across α, h=1 | h=5 | h=22 | corr(α=0.15, α=0.70) at h=1 |
|---|---|---|---|---|
| XAUUSD | 0.977 | 0.944 | 0.909 | 0.979 |
| USDJPY | 0.907 | 0.959 | 0.926 | 0.989 |
| GBPJPY | 0.953 | 0.926 | 0.889 | 0.953 |
| BTC | 0.888 | 0.953 | 0.963 | 0.970 |

Deep hyper-rough and ordinary rough produce the *same forecast*. And the theory forecast is
in turn numerically the same object as the standard ones: corr(hyperrough, RFSV) = 0.962–0.998,
corr(hyperrough, HAR) = 0.918–0.993.

The mechanism is exactly P2's own structure, read forward instead of backward:

* γ(u) ≍ c_α u^{2α−1} with 2α−1 < 0 (P2 Prop. 3) is an **on-diagonal divergence**. Integrated
  against the one-day Fejér kernel it contributes to C(0) and almost nothing to C(ℓ≥1) — i.e.
  the α-signature enters daily RV as a **nugget**, which is by definition unforecastable. The
  fitted nuggets (0.20–0.54) are exactly this term.
* P2 Prop. 1(iii) is the sharp statement: for α < 1/2 *all macroscopic covariance dies*,
  Corr(C^T_s, C^T_t) → 0, "the surviving randomness of the intensity lives at lags o(T)".
  The whitening theorem is a no-forecasting theorem once you fix the aggregation scale.
* What survives at daily lags is only the Mittag-Leffler mean-reversion tail, γ(u) ~ u^{−1−α}
  — a generic slowly-decaying kernel with one shape parameter, which HAR's three-component
  cascade and RFSV's power-law kernel already approximate to within 0.96–0.99 correlation.

**[READING]** So the honest summary is stronger than "we tried and it didn't work": *the
theory predicts there is nothing to extract here, and the data agrees*. Hyper-roughness is a
statement about structure strictly below the aggregation window; problem 2 simultaneously
proves (Prop. 1) that no legitimate observable exists below that window. Those two facts
close the forecasting question from both ends.

## 6. Why there is no cheap rescue

* **Shorter aggregation window** (hourly/intraday RV) is the only place α-specific structure
  survives — and it is ruled out on the theory's own terms: Prop. 1 says the spot object does
  not exist for α ≤ 1/2 under *any* normalization, so the α-signature there is a divergence,
  not a signal. (This is also the independently-known dead end from the sibling project.)
* **Better log-mapping / better estimator of α**: §5 shows the forecast is flat in α over
  [0.15, 0.90]. There is no estimator precision that turns a flat objective into an edge.
* **More series / longer history**: the encompassing coefficient is not marginally
  insignificant, it is centred on zero — the 12 t-statistics are
  {0.13, 0.37, −1.54, −0.60, −0.60, −0.38, −1.74, −1.84, −1.06, 1.21, −1.41, −0.53}, with n
  up to 2529. More data sharpens a null, it does not move it.
* **A trading application**: not reached, correctly. There is no forecasting improvement to
  monetise, and the sibling project already established that volatility-scaled sizing made
  cost-adjusted performance worse in 9 of 9 tested combinations.

## 7. Recommendation

**NO-GO for stage 2.** Close this application branch. Do not build a pre-registered pipeline.

What to keep from it:
1. §4(a) — an out-of-sample consistency check of P2 §7 on four series it was not built from
   (Ĥ = 0.084–0.211). Small, but it is free corroboration.
2. §5 — a concrete, quantified statement that the hyper-rough exponent has no forecasting
   footprint at daily aggregation, with the mechanism traced to P2 Prop. 1(iii) and Prop. 3.
   This is arguably the more useful output: it tells the rough-volatility literature that the
   microstructural α and the daily forecasting problem are causally disconnected, and it
   explains *why* twenty years of HAR has been hard to beat with roughness-based models.
   If any of this is written up, that is the finding, not a forecast improvement.
3. The data-preparation traps in §2 (MT5 1440-bar padding; the 2017-04-15 Coinbase tick) —
   both silently corrupt daily RV and both are easy to miss.

If rough-volatility applications are revisited at all, the honest next candidate is *not*
forecasting the level of RV. The one place the hyper-rough limit makes a prediction that HAR
structurally cannot is the **scale-dependence of apparent exponents** (P2 §7 caveat (c): the
theory predicts effective exponents drift with the measurement scale, ≈0.1 below asymptotia
at daily scales). That is a testable model-discrimination signature, not a forecasting edge,
and it belongs in `notes/`, not in `applications/`.

## 8. Reproducibility

    python applications/vol_forecasting/build_rv.py      # M1/OHLC -> daily RV
    python applications/vol_forecasting/hyperrough.py    # build (alpha,lambda) ACF cache (~110s)
    python applications/vol_forecasting/run_scoping.py   # OOS comparison + DM + encompassing
    python applications/vol_forecasting/diagnose.py      # alpha-identification diagnostics

Outputs: `results/rv_<SYM>.csv`, `results/scoping_results.json` (all losses, DM tests,
encompassing regressions, fitted parameters, ACF fits), `results/diagnostics.json`,
`results/fc_<SYM>_h<h>.npz` (every out-of-sample forecast series, so any further test can be
run without refitting). Deterministic — no random seeds anywhere in the pipeline.
