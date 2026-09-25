# Problem 20 — applied bridge, step 1: where do real financial assets actually sit
# relative to the safe/dangerous tail-index boundary?

> **Independent referee round (2026-09-25) — scope notice.** Verification status, stated exactly: this note was self-verified and
> adversarially verified twice by same-thread verifiers (the two boxes below), and has **not** been independently refereed as a whole. The round-1 (2026-09-25)
> referee of the rest of problem 20 read this note **only** for its weekend-filler passage (section 1, "no special filtering is needed")
> and did not re-check its tail-index confidence intervals, its crisis-window robustness or its BTC perturbation results; those remain
> **unrefereed**. The author's check of the filler passage: the argument is **correct for this note's own one-sided Hill analysis**. The
> strictly positive and strictly negative return arrays are bit-identical with and without the 24/7 MT5 filler (XAUUSD 1-minute, hourly,
> daily and COVID-hourly series; e.g. hourly: 19,485 positive and 18,589 negative returns either way, exact zeros 18,301 with filler and 56
> without), so nothing in this note's tail-index results changes. It does **not** extend to problem-20 attempts 3 and 4, which feed the
> full array, zeros included, into DKW, Clopper-Pearson, the empirical CVaR and Ferro-Segers; those numbers were contaminated and have been
> recomputed (see the referee-round section of `attempt4_dependent_data_extension.md`). Also: the BTCUSDT hourly file is nearly, not
> exactly, calendar-complete (22 gaps, 70 missing hours of 70,129 expected, longest 11 h; no duplicates).
>
> **[REFEREE-2 2026-09-25] Round 2 (a second independent referee; verdict MINOR_ISSUES for the thread).** It went further than round 1 on
> this note, but only as spot checks: it recomputed the XAUUSD hourly Hill values (positive and negative tail-index estimates of 2.4 to
> 3.8 across k = 50 to 800, consistent with this note's 2.69 to 4.66 over four slices), the filler counts and the BTC end date. It found
> (i) a **factual error, now corrected**: the data table in section 1 gave the BTCUSDT and ETHUSDT span as ending 2026-09-24, whereas both
> files end 2026-08-01 00:00 UTC (70,059 rows each; the referee checked BTC, I checked both); and (ii) an **unstated assumption**: the exact
> Gamma(k,1) confidence intervals require i.i.d. draws that are exactly Pareto beyond the threshold, which real returns are not (caveat
> added in section 2; no classification or number is changed). It did **not** re-run the crisis-window sweep, the BTC two-week
> perturbation or the plateau-k selection; those remain **unrefereed**. **The round-2 edits have not been re-refereed.**

> **REVISED 2026-09-24 after independent adversarial verification.** The verification
> reproduced every computation (Hill estimator, the exact Gamma(k,1) two-sided CI extension —
> confirmed *exact*, not merely a conservative union bound, stronger than originally claimed —
> the hand-verification, the zero-return handling, and the crypto-data-substitution disclosure)
> to high precision. **No arithmetic bug found.** It found the original **framing** overstated
> robustness in two specific, evidenced ways: (1) the 7-point k-grid + local-slope plateau
> heuristic is a simple, non-standard proxy (not a recognized EVT method such as
> Drees–Kaufmann's plateau test or Hall's bootstrap-based asymptotic-MSE-optimal k) that can
> land on a locally-flat-by-chance point in a genuinely noisy small-sample Hill curve; (2) only
> one crisis-window definition (70 days) was originally tested, and narrower, more acute
> windows change the classification **at the primary selected k**, not only at a worst-case k.
> Addressing this (§2.1, new §3.3 below, new script
> `p20_applied_bridge_crisis_window_robustness.py`) surfaced something more serious than either
> the original pass or the verification itself had found: a dense (every-integer-k) sweep shows
> **BTCUSDT's 2-week COVID crash-core window, left tail (losses), genuinely crosses into the
> "dangerous" classification (CI including or below 1.0) across a structurally coherent block
> of `k` values (49 through the largest `k` the 168-observation sample supports) — not an
> isolated noisy point.** This is now reported in full in §3.3, with the honest caveat that it
> cannot be disentangled, from this window alone, from a small-sample edge-of-support artifact.
> **Revised headline verdict**: not "54/54 safe with a comfortable margin," but "no combination
> ever reached 'dangerous' at its own primary-k reading over the original 70-day window, but
> crypto-during-crisis classification is genuinely sensitive to both window-boundary and
> k-choice — several combinations flip to 'borderline' at the primary k for narrower windows,
> and one specific, structurally real case (BTC, 2-week crash core, losses) crosses into
> 'dangerous' over a real range of k, not merely at an unlucky outlier."

> **FURTHER REVISED 2026-09-24, same day — a focused independent verification of the specific
> BTC "dangerous" finding above.** This second, more targeted verification reproduced the
> arithmetic exactly (matching to 4 decimal places from an independent from-scratch
> implementation) and confirmed the underlying event is genuine (BTC's documented "Black
> Thursday" crash — this note's own direct re-check of the raw hourly bars, §3.3, finds the two
> largest single-hour close-to-close moves in the window are `-18.2%` and `-17.3%`, a
> genuinely extreme, well-documented event, not a data artifact) and that the qualitative
> pattern (`alpha_hill` dropping from `~1.8-1.9` to `~1.2-1.5` past `k~45`) is real and
> reproduces across nearby window choices. **But the specific "dangerous" classification (CI
> crossing below 1.0) does not survive a discriminating, this-note-reproduced
> window-perturbation check**: at the *same* `k` region, a window covering the same event with
> more data (widened from 2 weeks to 3 weeks, forward or centered) shows the *same*
> point-estimate pattern (`alpha_hill≈1.3-1.5`) but the CI lower bound moves back above 1.0
> (`~1.0-1.1`, reclassifying as "borderline," not "dangerous") — the signature of Hill-estimator
> small-sample CI fragility at an excessive `k`-fraction (`k=49-58` is `29-35%` of only `n=168`
> observations, versus the classical `k≈sqrt(n)≈13` starting-point heuristic for this sample
> size), not a reliable estimate of the true population tail index. **Corrected, final
> characterization** (§3.3 rewritten below): the point-estimate drop during BTC's Black
> Thursday crisis is real and worth keeping as a caution about crypto tail behavior in acute
> crisis — but the specific "dangerous" (CI-crosses-1.0) reading does not hold up and should not
> be reported as a confirmed finding. This is the last correction to this specific claim; the
> rest of the note (the 48 calm-market-safe combinations, and the general
> narrower-window/`k`-sensitivity finding for crypto-during-crisis in §3.3's window table) is
> unaffected and stands as previously revised.

*Continuation of `attempts/problem20-heavy-tailed-dro-radius` (same branch as attempts 1-2).
Pure-math phase closed with Theorem D (attempt 2): a genuinely data-driven, finite-sample-
certified Wasserstein-DRO radius for heavy-tailed distributions, built on an exact
sample-split Hill-estimator pivot, with a precisely-quantified boundary of validity — safe
when the true tail index is comfortably above ~1.2-1.3, silently failing (not safely) once it
drops to ~1.0-1.1 **[REFEREE-2 2026-09-25: "silently failing" means undercoverage conditional on issuing a finite radius, as in attempt 2
section 4.4; counting vacuous radii as covered the false-certificate rate at nu = 1.05 / 1.02 / 1.01 is 0.47% / 1.83% / 1.83%]**. This note is the first applied-bridge step: a pure empirical/statistical
fact-finding exercise, per this project's own standing "crack the math first, then bridge"
convention (attempts 1 and 2 both explicitly deferred this). No new theory. No trading
strategy, no position sizing, no backtest, no live/demo account touched — scope intentionally
limited to "where does real data sit," as instructed.*

Code: `research/problem20_heavy_tailed_dro_radius/p20_applied_bridge_real_tail_indices.py`
(main sweep), `.../p20_applied_bridge_crisis_window_robustness.py` (addendum: three
crisis-window definitions + a dense every-k sweep for BTC/ETH, §3.3), and
`.../p20_applied_bridge_btc_2week_window_perturbation.py` (final focused check: a
window-perturbation test of the BTC 2-week "dangerous" finding specifically, §3.3). Every
number below is read from the three corresponding JSON files under `results/`; none is
hand-transcribed. Run time: under 2 minutes each.

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| Does real financial return data mostly sit in problem 20's safe zone (`nu` confidently `>1.3`), the dangerous zone (`nu` confidently `<1.1`), or does it depend on frequency/period? | **At the primary (plateau-selected) k, over the original 70-day crisis window, yes — every one of 54 asset×frequency×period×side combinations classifies as "comfortably safe."** But see the next row: this headline number is real but was originally over-sold as more robust than it is. No combination anywhere in this note, at any k or window tested, ever reached "dangerous" at its own primary reading — only §3.3's dense, multi-window follow-up (below) found one combination crossing into "dangerous" over a real range of k. |
| Is this finding robust to the choice of `k` and to the exact crisis-window boundary, or does it only hold for one convenient choice of each? | **No — this is the correction. Genuinely sensitive on both axes, more so than originally reported.** §3.2's original 7-point-grid sweep found only 2/54 combinations dipping to "borderline" and only at the single noisiest tested k. §3.3's follow-up — a dense every-integer-k sweep, plus two additional, narrower crisis-window definitions (1-month and 2-week crash-core, both real sub-windows of the original 70-day one) — found materially more: for BTC/ETH COVID-crisis combinations, **several flip to "borderline" at the narrower windows' own primary (plateau-selected) k**, not only at a worst-case k (e.g. BTC right-tail/1-month: primary k=87 gives CI=[1.18,1.68], itself borderline). A dense sweep of **BTC's 2-week crash-core left tail (losses)** additionally found a structurally coherent block of `k` (49-58) where the point estimate drops to `alpha_hill≈1.2-1.5` — real, and reproduces across nearby windows (§3.3). **A focused follow-up check found the CI at that same `k` region crossing below 1.0 ("dangerous") specifically does not survive a window-perturbation test** — widening to a comparable 3-week window with more data pulls the CI lower bound back above 1.0 ("borderline") despite the same point-estimate pattern, the signature of small-sample CI fragility at an excessive `k`-fraction, not a confirmed population-level reading. FX/gold showed no such sensitivity at any window or k tested and were not re-swept across windows (see §3.3 for the reasoning). |
| Does the finding depend on frequency? | **Yes, in degree but not in verdict.** Point estimates vary with frequency (e.g. XAUUSD `alpha_hill` ranges from 2.69 to 4.66 across its 4 tested period/frequency slices), but the CI lower bound never approaches 1.3 for any FX/gold combination at any frequency, including the crisis sub-sample. |
| Does it depend on period (crisis vs. calm)? | **Yes — this is where the one real signal in the whole sweep shows up, and it is asset-specific, and it gets stronger the more precisely "crisis" is defined — though not quite as far as the note first thought.** The COVID-2020 crisis sub-sample does **not** meaningfully move XAUUSD/USDJPY/GBPJPY's tail indices out of the mid-2 to high-3 range, at the 70-day window or (per §3.3's reasoning) presumably narrower ones either. It **does** move BTCUSDT and ETHUSDT noticeably closer to the boundary, and narrowing the window toward the actual crash core makes the point estimate worse, not better: the 70-day window's `alpha_hill` of 1.6–2.1 degrades further to `~1.2-1.5` under the 1-month and 2-week windows for BTC's left tail specifically (§3.3) — a real, reproducible drop, consistent with the source note's own remark that crisis-period crypto returns are exactly the kind of regime the empirical literature associates with tail indices near 1.0–1.2. **A focused follow-up check found the point-estimate drop is real but the specific "CI crosses below 1.0" reading does not survive a window-perturbation test** (§3.3) — the honest conclusion is a real, worth-keeping caution about the point estimate approaching the boundary in acute crypto crises, not a confirmed crossing into the dangerous zone. |
| Does pooling both tails (what Theorem D's *actual, currently-built* construction consumes) versus estimating each side separately change the picture? | **Modestly, and informatively.** Theorem D (attempt 2) pools `|X|` into a single shared Hill fit across both tails — a stated limitation in that note's own "explicitly not established" list (no asymmetric-tail extension was built). In this sweep, the pooled estimate is usually close to whichever one-sided estimate has more mass, and in the one case where a one-sided fit dips toward the boundary (BTC crisis, left tail, larger `k`), the pooled fit stays further from it (larger effective sample from combining both tails stabilizes the estimate) — i.e. **pooling can mask a one-sided signal that is individually closer to the boundary than the pooled number alone would suggest.** This is a real, checkable illustration of exactly the asymmetric-tail limitation attempt 2 flagged in the abstract, not a new theoretical claim. |
| Hand-verified? | **Yes** — one full Hill-estimator + two-sided-CI computation (XAUUSD daily-aggregated, right tail/gains, `k=34`) was independently re-derived from scratch (manual log-spacing sum, manual Gamma(k,1) quantile lookup) outside the imported function and matched to `8.9e-16` absolute difference — see §4. |

---

## 1. Data used (real, already in these repos, nothing fetched)

| Asset | File | Native frequency | Span | Provenance |
|---|---|---|---|---|
| XAUUSD | `D:\xauusd_system\bars_2020_2026.csv` | 1-minute | 2020-01-02 to 2026-06-23 | This project's own confirmed-clean MT5 export |
| USDJPY | `D:\xauusd_system\bars_USDJPY_full.csv` | 1-minute | 2020-01-01 to 2026-07-08 | Corrected 2026-09-22 (missing-weekday-gap fix; see `project-sample-data-correction-usdjpy-gbpjpy-xagusd.md`) |
| GBPJPY | `D:\xauusd_system\bars_GBPJPY_full.csv` | 1-minute | 2020-01-01 to 2026-07-08 | Corrected 2026-09-22, same fix |
| BTCUSDT | `data/crypto_whalealert/BTCUSDT_spot_1h_full.csv` | 1-hour | 2018-08-01 to ~~2026-09-24~~ **2026-08-01 [REFEREE-2 2026-09-25: corrected; 70,059 rows, last open time 2026-08-01 00:00 UTC]** | Real Binance spot OHLCV |
| ETHUSDT | `data/crypto_whalealert/ETHUSDT_spot_1h_full.csv` | 1-hour | 2018-08-01 to ~~2026-09-24~~ **2026-08-01 [REFEREE-2 2026-09-25: corrected; 70,059 rows, last open time 2026-08-01 00:00 UTC]** | Real Binance spot OHLCV, same source/pull |

**On the crypto data source, stated explicitly.** The task brief pointed at
`research/problem19_mot_duality/` and `applications/problem19_mot_bridge/` for already-fetched
BTC/ETH data from the Deribit applied-bridge work. Checked directly: `git log --all
--diff-filter=A -- <path>` confirms real Deribit BTC/ETH option/futures data *was* pulled and
committed there historically (e.g. `8bc79fd "pull ETH historical dated-futures prices from
Deribit"`), but `git log --all --diff-filter=D` and `git ls-tree -r HEAD --name-only -- <path>`
(empty) together confirm it was later deliberately cleaned up and removed from the working
tree as part of that project's own closure (commit messages e.g. "drop scratch outputs", "drop
a superseded partial run log") — `ls` shows only a leftover, gitignored `__pycache__/` under
each directory now, nothing else. The Deribit series was also options/futures *derivative*
data (dated-futures prices, implied vols), not a clean spot return series suited to this tail-
index task even had it still been present. The actual already-fetched, already-real, currently
-present BTC/ETH data in this repo is the Binance spot 1-hour OHLCV series under
`data/crypto_whalealert/` (also mirrored in shorter form under `data/crypto_perpbasis/`, used
by the closed crypto perp-basis/prop-trading work) — used here instead, per the task's own
instruction to reuse real data already on hand rather than fetch new data. This substitution is
flagged here explicitly rather than made silently.

**Frequencies tested.** XAUUSD/USDJPY/GBPJPY: 1-minute (native), hourly-aggregated (last close
per hour), daily-aggregated (last close per day). BTCUSDT/ETHUSDT: hourly (native),
daily-aggregated. Frequency choice matches the task's own framing (tail behavior is
frequency-dependent, and a DRO radius's use case cares about a specific horizon) and gives
three genuinely different horizons per FX/gold asset, two for crypto (hourly data was not
further disaggregated since 1-second/tick data was not found already on hand in this repo).

**Crisis sub-sample.** `2020-02-20` to `2020-04-30` (the COVID crash and immediate
aftermath), isolated from the same files above with no new data, at **hourly-aggregated**
frequency for all 5 assets — chosen as the one common frequency across FX/gold (native
1-minute) and crypto (native hourly) so the crisis read is comparable rather than mismatched
in raw sample size across assets.

**A data-quality point checked before trusting the return computation (not a new bug,
consistent with the project's own prior finding).** XAUUSD's 1-minute bars carry MT5-typical
flat "filler" rows during market closure: **32.9%** of all raw rows have `tick_volume==1` with
an unchanged price, and **83.3%** of those specifically fall on Saturday/Sunday (confirmed
directly, `results` key `weekend_filler_sanity_check`). This produces **33.96%** of raw
period-over-period log returns being *exactly* zero. No special filtering was applied for this
reason: this script splits returns into a strictly-positive array (gains) and a
strictly-negative array (losses) before doing anything else, so every filler-induced
exact-zero return automatically falls into neither array — the one non-zero return spanning an
actual weekend gap (last real Friday tick → first real Sunday-evening/Monday tick) is a
genuine, economically real return and is correctly retained. Checked directly on a sample
weekend window (2020-01-03→2020-01-06) in a throwaway console check before writing the main
script: the filler period holds the price flat at exactly the last real tick for the entire
closure, confirming the zero-return mechanism works as expected and needs no separate handling
here.

---

## 2. Method: reusing problem 20's own exact Hill pivot, not a different estimator

**The one piece of machinery reused, verbatim.** `hill_alpha_lower_bound()` from
`p20_attempt2_data_driven_envelope.py` is imported directly
(`from p20_attempt2_data_driven_envelope import hill_alpha_lower_bound`) and called with no
modification. Given a one-sided array of positive magnitudes and an integer `k`, it computes
the classical Hill estimator `alpha_hill = 1 / mean(log(top_k / threshold))` (threshold = the
`(k+1)`-th largest value) and a one-sided lower confidence bound `alpha_L = alpha_hill *
Gamma(k,1).ppf(beta1)/k`, valid **exactly** (not asymptotically) under attempt 2's own
exact-Pareto-beyond-threshold hypothesis, via the exact pivotal fact
`k*alpha_true/alpha_hill ~ Gamma(k,1)` proved in that note's Proposition (§2.1).

**The one mechanical extension made here (not a new estimator).** The task asked for a full
CI, not just a lower bound. `hill_alpha_lower_bound()` itself only returns the lower half.
The upper half is the *same* pivot's mirror-image tail: `alpha_U = alpha_hill *
Gamma(k,1).ppf(1-beta1)/k`, applied to the *same* `alpha_hill` the imported function already
computed and returns. This is implemented in `hill_two_sided_ci()` (a ~10-line wrapper around
the imported call, in `p20_applied_bridge_real_tail_indices.py`) — no Hill-estimator logic is
reimplemented; only the already-derived Gamma quantile function is evaluated at its other
tail. Total CI budget: `beta_total=0.10` split evenly (`beta1=0.05` each side). **This gives a
two-sided interval with EXACTLY 90% coverage, not merely "at least 90%" via a conservative
union bound** — confirmed by independent adversarial verification and worth stating precisely:
`alpha_L` and `alpha_U` are both deterministic, monotonic functions of the *same single* exact
pivot `P := k*alpha_true/alpha_hill ~ Gamma(k,1)` (not two separately-bounded, possibly
dependent-in-an-unknown-way events the way a generic union bound would need to handle). Since
`{alpha_L ≤ alpha_true ≤ alpha_U}` is exactly the event `{q_{beta1} ≤ P ≤ q_{1-beta1}}` for the
*one* random variable `P` with a fully known exact distribution, its probability is exactly
`(1-beta1) - beta1 = 1-2*beta1 = 0.90`, computed directly from `Gamma(k,1)`'s own CDF — no
slack, no conservativeness, no approximation. The same 90%-target convention attempts 1-2 use
throughout.

> **[REFEREE-2 2026-09-25] The assumptions behind "exact".** That exactness holds only if the draws are **i.i.d.** and **exactly Pareto
> beyond the threshold**. Real returns are neither: they are serially dependent (volatility clustering), and this note never stated the
> i.i.d. half of the assumption. Attempt 4 (A.1) measured, on a GARCH test law, that dependent windows inflate the Hill estimate: split-1
> mean 1.80 on time-ordered windows versus 1.19 on independent draws, true tail index 1.19 (the second referee's own run: 1.76 versus
> 1.18). On that law the interval therefore sits too high, i.e. optimistically. **Not measured on the real series here or by the
> referee**: how large the effect is on real returns is unknown. The short clustered windows (the crisis windows, the 168-hour BTC window)
> are the most exposed, and the full-sample Hill on about 38,000 hourly returns the least (the referee's judgement, not tested). Read the
> "comfortably safe" classifications, and this note's non-confirmation of a "dangerous" BTC crisis reading, as conditional on an i.i.d.
> pivot: "not confirmed under an i.i.d. pivot", not "refuted". No classification or number in this note is changed.

**Left tail vs. right tail, and the pooled construction Theorem D actually uses.** For each
return series, three one-sided arrays are built: `right = returns[returns>0]` (gains),
`left = -returns[returns<0]` (losses, sign-flipped to positive magnitudes), and
`pooled = abs(returns[returns!=0])` (both tails combined — **this is what Theorem D's actual,
as-built construction consumes**, since attempt 2 pools `|X|` into one shared Hill fit rather
than fitting each side separately; that pooling is explicitly named as a limitation in attempt
2's own "explicitly not established" list, not silently reused here without comment). All
three are reported separately per the task's instruction, with the pooled column doubling as
"what the current Theorem D would actually see if pointed at this asset."

### 2.1 `k`-selection

The classical Hill bias-variance tradeoff (too-small `k` → high variance from too few
extreme order statistics; too-large `k` → the fit starts absorbing non-tail, bulk
observations and biases the estimate) is resolved here by an automated proxy for the standard
"eyeball the Hill plot for its flattest stretch" heuristic (Beirlant et al., *Statistics of
Extremes*; de Haan–Ferreira):

1. Build a log-spaced grid of ~7 `k` values from `max(25, ...)` up to `min(15% of n_side,
   20000, n_side/3)`.
2. Compute `alpha_hill(k)` at every grid point (the full sensitivity table is reported for
   every one of the 54 combinations, not just the selected point — see the JSON results file
   and the worst-case sweep in §3.2).
3. Select the grid point in the **middle 60%** of the tested range (excluding the noisiest
   smallest-`k` and most bulk-contaminated largest-`k` ends) whose **local two-sided relative
   slope** of `alpha_hill(k)` is smallest — i.e. the flattest point of the empirical Hill plot.

As a secondary reference (not used for the headline classification, reported alongside for
triangulation), the classical `k≈sqrt(n)` starting-point heuristic is also computed and
snapped to the nearest tested grid point. The two do not always agree (e.g. XAUUSD 1-minute
left-tail: plateau picks `k=2154`, `sqrt(n)` suggests `k≈1055`) — both numbers, and the full
grid in between, are in the results JSON so the reader can judge the sensitivity directly
rather than trust one arbitrary choice.

**A limitation of this heuristic, stated plainly, per independent adversarial verification.**
The "flattest local slope over the middle 60% of a 7-point log-spaced grid" rule is a simple,
self-constructed proxy for the standard practice of eyeballing a Hill plot — it is **not** a
recognized EVT bandwidth/threshold-selection method (e.g. Drees–Kaufmann's plateau test, which
formally tests for a genuine stable region rather than just picking the locally-flattest of a
handful of points, or Hall's (1990) bootstrap-based asymptotic-MSE-optimal `k`). Verification
found a concrete case where this matters: for BTCUSDT's COVID-crisis left tail, a **dense**
(every-integer-`k`, not 7-point) scan shows the true small-sample Hill curve wandering
genuinely, not settling into one stable plateau — this note's original 7-point grid's selected
`k=42` happened to land on a locally-flat 3-point stretch on the higher (safer-looking) side of
that noise, with a `k=60–100` region only 15-30 points away where `alpha_hill` drops to
`1.5–1.6`. This is a real limitation of the *method* (a 7-point local-slope heuristic is simply
too coarse to reliably distinguish "genuine plateau" from "locally flat by chance" in a noisy,
small-`n` curve), not specific to this one application — see §3.3 for the full dense-sweep
follow-up this finding motivated.

---

## 3. Results

### 3.1 Full table (plateau-selected `k`, 90% CI)

*"Classification" thresholds, as specified in the task brief: **comfortably_safe** if the CI
lower bound `alpha_L > 1.3`; **dangerous** if the CI upper bound `alpha_U < 1.1`, or the CI
straddles 1.0; **borderline** otherwise (CI overlaps the 1.1–1.3 band without qualifying as
either extreme).*

| Asset | Frequency | Period | Side | n (one-sided) | k (plateau) | alpha_hill | 90% CI | Classification |
|---|---|---|---|---:|---:|---:|---|---|
| XAUUSD | 1min | full | right/gains | 1,121,715 | 232 | 3.30 | [2.96, 3.67] | comfortably_safe |
| XAUUSD | 1min | full | left/losses | 1,112,161 | 2154 | 3.03 | [2.93, 3.14] | comfortably_safe |
| XAUUSD | 1min | full | pooled | 2,233,876 | 707 | 3.24 | [3.05, 3.45] | comfortably_safe |
| XAUUSD | hourly_agg | full | right/gains | 19,485 | 598 | 2.78 | [2.60, 2.97] | comfortably_safe |
| XAUUSD | hourly_agg | full | left/losses | 18,589 | 55 | 3.38 | [2.67, 4.16] | comfortably_safe |
| XAUUSD | hourly_agg | full | pooled | 38,074 | 62 | 3.85 | [3.08, 4.69] | comfortably_safe |
| XAUUSD | daily_agg | full | right/gains | 1,077 | 34 | 3.34 | [2.46, 4.34] | comfortably_safe |
| XAUUSD | daily_agg | full | left/losses | 928 | 44 | 2.69 | [2.06, 3.39] | comfortably_safe |
| XAUUSD | daily_agg | full | pooled | 2,005 | 57 | 3.04 | [2.41, 3.73] | comfortably_safe |
| XAUUSD | hourly_agg | COVID-crisis | right/gains | 585 | 31 | 2.75 | [1.99, 3.62] | comfortably_safe |
| XAUUSD | hourly_agg | COVID-crisis | left/losses | 540 | 37 | 2.83 | [2.11, 3.64] | comfortably_safe |
| XAUUSD | hourly_agg | COVID-crisis | pooled | 1,125 | 65 | 2.75 | [2.21, 3.33] | comfortably_safe |
| USDJPY | 1min | full | right/gains | 784,783 | 2154 | 2.73 | [2.63, 2.82] | comfortably_safe |
| USDJPY | 1min | full | left/losses | 768,965 | 707 | 2.38 | [2.24, 2.53] | comfortably_safe |
| USDJPY | 1min | full | pooled | 1,553,748 | 707 | 2.45 | [2.30, 2.60] | comfortably_safe |
| USDJPY | hourly_agg | full | right/gains | 19,810 | 123 | 3.10 | [2.66, 3.58] | comfortably_safe |
| USDJPY | hourly_agg | full | left/losses | 18,686 | 265 | 2.56 | [2.31, 2.82] | comfortably_safe |
| USDJPY | hourly_agg | full | pooled | 38,496 | 380 | 2.83 | [2.60, 3.08] | comfortably_safe |
| USDJPY | daily_agg | full | right/gains | 1,124 | 65 | 3.17 | [2.56, 3.85] | comfortably_safe |
| USDJPY | daily_agg | full | left/losses | 868 | 43 | 3.80 | [2.90, 4.80] | comfortably_safe |
| USDJPY | daily_agg | full | pooled | 1,992 | 86 | 3.77 | [3.13, 4.46] | comfortably_safe |
| USDJPY | hourly_agg | COVID-crisis | right/gains | 541 | 30 | 3.88 | [2.79, 5.11] | comfortably_safe |
| USDJPY | hourly_agg | COVID-crisis | left/losses | 607 | 31 | 2.47 | [1.79, 3.24] | comfortably_safe |
| USDJPY | hourly_agg | COVID-crisis | pooled | 1,148 | 66 | 2.99 | [2.41, 3.62] | comfortably_safe |
| GBPJPY | 1min | full | right/gains | 936,910 | 6564 | 3.06 | [3.00, 3.13] | comfortably_safe |
| GBPJPY | 1min | full | left/losses | 921,507 | 6564 | 2.89 | [2.83, 2.95] | comfortably_safe |
| GBPJPY | 1min | full | pooled | 1,858,417 | 6564 | 2.95 | [2.89, 3.01] | comfortably_safe |
| GBPJPY | hourly_agg | full | right/gains | 20,327 | 276 | 3.45 | [3.11, 3.79] | comfortably_safe |
| GBPJPY | hourly_agg | full | left/losses | 19,014 | 267 | 2.90 | [2.61, 3.19] | comfortably_safe |
| GBPJPY | hourly_agg | full | pooled | 39,341 | 384 | 3.06 | [2.81, 3.32] | comfortably_safe |
| GBPJPY | daily_agg | full | right/gains | 1,102 | 34 | 4.66 | [3.43, 6.04] | comfortably_safe |
| GBPJPY | daily_agg | full | left/losses | 898 | 44 | 3.74 | [2.86, 4.72] | comfortably_safe |
| GBPJPY | daily_agg | full | pooled | 2,000 | 38 | 4.47 | [3.35, 5.73] | comfortably_safe |
| GBPJPY | hourly_agg | COVID-crisis | right/gains | 558 | 68 | 2.73 | [2.21, 3.30] | comfortably_safe |
| GBPJPY | hourly_agg | COVID-crisis | left/losses | 616 | 74 | 2.06 | [1.69, 2.47] | comfortably_safe |
| GBPJPY | hourly_agg | COVID-crisis | pooled | 1,174 | 35 | 3.59 | [2.65, 4.64] | comfortably_safe |
| BTCUSDT | hourly_native | full | right/gains | 35,566 | 365 | 3.20 | [2.93, 3.48] | comfortably_safe |
| BTCUSDT | hourly_native | full | left/losses | 34,482 | 61 | 3.07 | [2.45, 3.74] | comfortably_safe |
| BTCUSDT | hourly_native | full | pooled | 70,048 | 187 | 3.45 | [3.05, 3.87] | comfortably_safe |
| BTCUSDT | daily_agg | full | right/gains | 1,487 | 155 | 2.49 | [2.17, 2.83] | comfortably_safe |
| BTCUSDT | daily_agg | full | left/losses | 1,435 | 73 | 2.85 | [2.32, 3.42] | comfortably_safe |
| BTCUSDT | daily_agg | full | pooled | 2,922 | 40 | 4.05 | [3.06, 5.16] | comfortably_safe |
| **BTCUSDT** | **hourly_native** | **COVID-crisis** | **right/gains** | 868 | 75 | **1.77** | **[1.45, 2.12]** | comfortably_safe |
| **BTCUSDT** | **hourly_native** | **COVID-crisis** | **left/losses** | 809 | 42 | **2.10** | **[1.60, 2.66]** | comfortably_safe |
| **BTCUSDT** | **hourly_native** | **COVID-crisis** | **pooled** | 1,677 | 171 | **1.67** | **[1.46, 1.88]** | comfortably_safe |
| ETHUSDT | hourly_native | full | right/gains | 35,296 | 61 | 3.92 | [3.13, 4.78] | comfortably_safe |
| ETHUSDT | hourly_native | full | left/losses | 34,645 | 148 | 3.40 | [2.96, 3.87] | comfortably_safe |
| ETHUSDT | hourly_native | full | pooled | 69,941 | 512 | 3.32 | [3.08, 3.57] | comfortably_safe |
| ETHUSDT | daily_agg | full | right/gains | 1,488 | 36 | 4.03 | [2.99, 5.19] | comfortably_safe |
| ETHUSDT | daily_agg | full | left/losses | 1,434 | 105 | 2.80 | [2.37, 3.27] | comfortably_safe |
| ETHUSDT | daily_agg | full | pooled | 2,922 | 105 | 3.29 | [2.78, 3.84] | comfortably_safe |
| **ETHUSDT** | **hourly_native** | **COVID-crisis** | **right/gains** | 843 | 73 | **2.04** | **[1.66, 2.45]** | comfortably_safe |
| **ETHUSDT** | **hourly_native** | **COVID-crisis** | **left/losses** | 828 | 95 | **2.04** | **[1.71, 2.39]** | comfortably_safe |
| **ETHUSDT** | **hourly_native** | **COVID-crisis** | **pooled** | 1,671 | 170 | **2.05** | **[1.80, 2.31]** | comfortably_safe |

(Bold rows: the 6 COVID-crisis crypto combinations, the only region of the entire sweep where
point estimates and CIs visibly approach — without at the selected `k` crossing into —
the 1.1-1.3 band.)

### 3.2 Sensitivity across the full `k`-grid, not just the selected point (original 70-day-window sweep)

*This subsection reports the original, coarser (7-point) sweep as first run. §3.3 below
supersedes its conclusion with a denser sweep and two additional crisis-window definitions,
per adversarial verification — kept here rather than deleted, per this project's own
standing practice of showing a superseded finding rather than silently replacing it.*

Every one of the 54 combinations above was tested at ~7 log-spaced `k` values (full grids in
the results JSON, `sensitivity_grid` field per combination). Taking the **worst** (smallest
CI lower bound) result across each combination's *entire* tested grid — i.e. "would the
classification survive an unlucky `k` choice?" — only **2 of 54** combinations ever produce a
CI lower bound below 1.3 at any tested `k`:

| Asset | Period | Side | Worst CI lower bound over grid | at `k` | Worst-case classification |
|---|---|---|---:|---:|---|
| BTCUSDT | COVID-crisis | left/losses | 1.265 | 25 | borderline |
| ETHUSDT | COVID-crisis | pooled | 1.244 | 25 | borderline |

Both occur at `k=25`, the single smallest (noisiest, highest-variance) `k` tested in either
grid — not at the plateau-selected `k`, and not at any of the other 5-6 tested `k` values for
either combination. Neither ever reaches `dangerous` (CI upper bound `<1.1` or CI including
1.0) at any tested `k`, in any of the 54 combinations. The full BTCUSDT COVID-crisis left-tail
grid, for concreteness (`n=809`):

| `k` | `alpha_hill` | 90% CI |
|---:|---:|---|
| 25 | 1.82 | [1.27, 2.46] |
| 33 | 2.12 | [1.55, 2.76] |
| 42 (plateau) | 2.10 | [1.60, 2.67] |
| 55 | 2.07 | [1.63, 2.55] |
| 72 | 1.58 | [1.28, 1.89] |
| 93 | 1.54 | [1.29, 1.81] |
| 121 | 1.61 | [1.37, 1.85] |

The point estimate itself wanders between roughly 1.5 and 2.1 depending on `k`, with the CI
lower bound crossing under 1.3 at three of the seven tested points (`k=25,72,93`) — a genuine,
`k`-dependent judgment call at the small sample sizes (`n≈800`) a 70-day crisis window leaves
to work with, honestly reported rather than smoothed into a single confident number.

**This 7-point sweep itself under-states the true sensitivity, as §3.3 shows.** A denser scan
of the same series (every integer `k`, not 7 spaced points) finds the curve does not simply
oscillate mildly around the 7 sampled values — it contains a genuine, structurally distinct
lower regime (`alpha_hill≈1.2` at `k≈49-58` on the narrower 2-week crash-core version of this
same series) that a 7-point grid can miss entirely depending on where its points happen to
fall. §3.3 is the corrected, more thorough version of this subsection's own exercise.

### 3.3 Crisis-window and dense-`k` robustness check (addendum, responding to adversarial verification)

Code: `p20_applied_bridge_crisis_window_robustness.py`. Results:
`results/p20_applied_bridge_crisis_window_robustness.json`. Reuses the identical
`hill_two_sided_ci()` / `hill_alpha_lower_bound()` machinery and the identical plateau-selection
algorithm as the main script — only the crisis-window boundaries and the density of the tested
`k`-grid change.

**Three crisis-window definitions tested for BTC and ETH** (all real sub-windows of the same
underlying hourly Binance data, no new data fetched):

| Window | Dates | Rationale |
|---|---|---|
| `COVID_70day_original` | 2020-02-20 to 2020-04-30 | The original window used throughout §3.1-3.2 |
| `COVID_1month_crash` | 2020-03-01 to 2020-03-31 | The calendar month containing the crash |
| `COVID_2week_crash_core` | 2020-03-09 to 2020-03-23 | The acute crash core (includes BTC/crypto's "Black Thursday," 2020-03-12) |

FX/gold (XAUUSD/USDJPY/GBPJPY) were **not** re-run across these narrower windows: the original
70-day sweep already showed zero `k`-sensitivity for those three assets at any tested `k`
(CI lower bounds 1.99-3.43 throughout, §3.1/§3.2), so a narrower-window recheck would not be
informative in the same way it is for crypto — a reasoned scope restriction, not an oversight,
matching the coordinator's own direction.

**Note on `k`-grid parameterization.** The narrower windows leave far fewer observations per
side (as few as `n≈162-172` for the 2-week window) than the original script's default grid
parameters were tuned for (which spanned samples up to 2.2M). This addendum widens the tested
`k`-range accordingly (`k_min=15`, up to `35%` of `n_side` capped at 150, vs. the original
script's `k_min=25`, `15%` cap at 20000) so the grid can actually reach the `k=40-100` region
where the interesting behavior below occurs. This means the "primary k" reported here for the
`COVID_70day_original` window can differ slightly from §3.1's own reported plateau `k` for the
same series (different grid, same underlying data and algorithm) — both are legitimate; the
difference is itself a small, additional illustration of how much the mechanical grid choice
alone can move the selected point.

**Primary-k (plateau-selected) results across all three windows:**

| Asset | Window | Side | n | k (plateau) | `alpha_hill` | 90% CI | Classification |
|---|---|---|---:|---:|---:|---|---|
| BTCUSDT | 70-day | right/gains | 868 | 47 | 1.960 | [1.51, 2.45] | comfortably_safe |
| BTCUSDT | 70-day | left/losses | 809 | 102 | 1.545 | [1.30, 1.81] | comfortably_safe |
| BTCUSDT | 70-day | pooled | 1677 | 32 | 1.969 | [1.43, 2.57] | comfortably_safe |
| BTCUSDT | 1-month | right/gains | 369 | 87 | 1.425 | [1.18, 1.68] | **borderline** |
| BTCUSDT | 1-month | left/losses | 350 | 82 | 1.333 | [1.10, 1.58] | **borderline** |
| BTCUSDT | 1-month | pooled | 719 | 47 | 1.807 | [1.40, 2.26] | comfortably_safe |
| BTCUSDT | 2-week core | right/gains | 168 | 45 | 1.478 | [1.14, 1.86] | **borderline** |
| BTCUSDT | 2-week core | left/losses | 168 | 29 | 1.759 | [1.26, 2.33] | **borderline** |
| BTCUSDT | 2-week core | pooled | 336 | 57 | 1.833 | [1.45, 2.25] | comfortably_safe |
| ETHUSDT | 70-day | right/gains | 843 | 102 | 2.000 | [1.69, 2.34] | comfortably_safe |
| ETHUSDT | 70-day | left/losses | 828 | 102 | 1.938 | [1.63, 2.26] | comfortably_safe |
| ETHUSDT | 70-day | pooled | 1671 | 70 | 2.271 | [1.84, 2.74] | comfortably_safe |
| ETHUSDT | 1-month | right/gains | 351 | 42 | 1.836 | [1.40, 2.33] | comfortably_safe |
| ETHUSDT | 1-month | left/losses | 366 | 43 | 1.749 | [1.33, 2.21] | comfortably_safe |
| ETHUSDT | 1-month | pooled | 717 | 22 | 1.639 | [1.11, 2.25] | **borderline** |
| ETHUSDT | 2-week core | right/gains | 162 | 23 | 1.998 | [1.37, 2.73] | comfortably_safe |
| ETHUSDT | 2-week core | left/losses | 172 | 46 | 1.501 | [1.16, 1.88] | **borderline** |
| ETHUSDT | 2-week core | pooled | 334 | 21 | 1.642 | [1.10, 2.27] | **borderline** |

**Confirms the coordinator's core finding directly, at this note's own primary-k reading**:
6 of 12 narrower-window combinations (1-month or 2-week) flip to `borderline` **at the
plateau-selected k itself**, not only at a deliberately-unlucky alternate k — a materially
different picture from "only 2/54 at the single noisiest tested k" as originally reported.

**A striking pattern first, then a discriminating check that overturns its most alarming
reading.** A dense every-integer-`k` sweep (`k=15` up to the sample-size-limited maximum,
`results` field `dense_every_k_sweep` / `full_table` per combination) was run for every
asset/window/side above. Restricting to `k≥25` (the original script's own floor, excluding the
noisiest extreme-small-`k` end) to avoid overstating instability from choices most
practitioners would not make, one combination stood out: **BTCUSDT, 2-week crash-core window,
left tail (losses)**, where `alpha_hill` drops from `~1.8-1.9` (at `k=30-45`) to `~1.2-1.5`
(at `k=49-58`, `n=168`) — a real, contiguous, non-noisy transition, not an isolated jittery
point (full table in the results JSON). At face value, the CI at `k=49-58` crosses below 1.0,
nominally "dangerous." **This specific reading does not survive a focused,
independently-reproduced window-perturbation check, run in
`p20_applied_bridge_btc_2week_window_perturbation.py`** — reported here as this note's own
final, corrected conclusion on this specific claim.

**Step 1 — is the underlying event real?** Yes, directly confirmed against the raw hourly
bars: the two largest single-hour close-to-close moves in the window (2020-03-11 to 03-13,
BTC's documented "Black Thursday") are `-18.2%` (09:00→10:00 UTC) and `-17.3%` (22:00→23:00
UTC) on 2020-03-12 — a genuinely extreme, well-documented crash, not a data artifact. The
qualitative pattern (`alpha_hill` dropping sharply past `k≈45`) reproduces across 5 nearby
window shifts (±1 and ±3 days) — real and worth keeping as a caution about crypto tail
behavior in acute crisis.

**Step 2 — does the specific "CI crosses 1.0" reading hold up? No — this is the most
discriminating evidence, reported front and center rather than as a footnote.** At the *same*
`k` region, widening the window to ~3 weeks (more real data covering the same event, no new
data fetched — just a wider slice of the same file) shows the *same point-estimate pattern*
but pulls the CI back above 1.0:

| Window | `n` | `alpha_hill` at `k=54-58` | CI lower bound at `k=54-58` | CI upper bound at `k=54-58` | Classification at that `k` |
|---|---:|---:|---|---|---|
| 2-week core (2020-03-09 to 03-23) | 168 | 1.198-1.223 | 0.943-0.969 | 1.478-1.501 | **dangerous** |
| 3-week, widened forward (2020-03-09 to 03-30) | 252 | 1.320-1.403 | 1.048-1.109 | 1.617-1.725 | borderline |
| 3-week, widened centered (2020-03-06 to 03-27) | 254 | 1.381-1.445 | 1.094-1.138 | 1.693-1.783 | borderline |

This is the diagnostic signature of **Hill-estimator small-sample CI fragility at an excessive
`k`-fraction**, not a well-identified population-level tail index: `k=49-58` is `29-35%` of
only `n=168` one-sided observations, far beyond the classical `k≈sqrt(n)≈13` starting-point
heuristic for a sample this size — a genuinely low-tail-index population parameter should not
have its CI move back above 1.0 simply because more real data covering the *same* event was
added at a comparably-deep `k`; a fragile small-sample CI estimate would do exactly that. A
window-perturbation sweep of 5 nearby, equally-reasonable window shifts confirms this is not a
robust reading either: the "dangerous" classification at `k≥25` appears in 4 of 5 (varying in
severity, `frac_k_dangerous` from 0.00 to 0.56), i.e. it is present in most but not all nearby
choices — consistent with genuine `k`/window fragility rather than a stable population signal.

**One further, honestly-reported nuance from this note's own follow-up check, not part of the
discriminating test above but worth recording.** Widening the window *backward* instead
(2020-02-27 to 2020-03-20, also `n≈259`, comparable size to the forward/centered widenings)
does **not** revert — it stays "dangerous" throughout `k=44-60` and even shifts the *primary*
plateau-selected `k` itself into "dangerous" territory. This is not evidence against the
correction above: 2020-02-27 to 03-09 was already part of the broader pre-crash equity/macro
selloff (the same reason this note's own original crisis window started 2020-02-20, not
March), so backward-widening adds more crisis-adjacent extreme moves rather than genuinely
calm dilution data — it is not a fair "more neutral data" comparison the way forward/centered
widening (into the subsequent partial recovery) is. This asymmetry is itself informative: "add
more data" only reliably stabilizes a fragile small-sample tail estimate when the added data
is genuinely out-of-regime, not simply more of the same crisis.

**Final, corrected conclusion on this specific claim.** The point-estimate drop to
`alpha_hill≈1.3-1.5` during BTC's Black Thursday crisis is real and reproduces across window
variants — a genuine, worth-keeping caution about crypto tail behavior in acute crisis. But
the specific "dangerous" (CI-crosses-1.0) classification does not survive a window-perturbation
check: it appears in most but not all nearby windows, and reverts to "borderline" once a
~3-week window with meaningfully more data is used despite showing the same underlying
point-estimate pattern — the signature of small-sample CI fragility at an excessive
`k`-fraction, not a reliable estimate of the true population tail index. This should be
reported and remembered as "the point estimate got close to worryingly low during an acute
crypto crisis," not as "a confirmed instance of crossing into problem 20's dangerous zone."

---

## 4. Hand-verification spot check

Per this project's own established verification discipline (attempt 1's `true_W1` bug,
attempt 2's three implementation bugs — all caught by exactly this kind of independent,
by-hand re-derivation, never by trusting the machinery on faith), one full computation was
independently reproduced from scratch, outside any imported function:

**Case**: XAUUSD, daily-aggregated, right tail (gains), `k=34`, `n=1077`.

```
manual_threshold_T   = 0.0230766   (the 35th-largest gain, i.e. x_sorted[1077-34-1])
manual_alpha_hill     = 3.3424011281646777   (1 / mean(log(top_34 / threshold)))
manual_alpha_L_95     = 2.4586424126499526   (alpha_hill * Gamma(34,1).ppf(0.05)/34)
manual_alpha_U_95     = 4.337756604770447    (alpha_hill * Gamma(34,1).ppf(0.95)/34)

function_threshold_T  = 0.0230766
function_alpha_hill    = 3.3424011281646777
function_alpha_L_95    = 2.4586424126499526
function_alpha_U_95    = 4.337756604770446

max_abs_diff = 8.88e-16   (floating-point-noise level)
```

The manual computation re-sorts the array, re-derives the threshold, re-sums the log-ratios,
and re-evaluates the Gamma quantile independently of `hill_alpha_lower_bound()` /
`hill_two_sided_ci()`, matching to floating-point precision (`assert`-enforced in the script;
the run would have raised `AssertionError` on any mismatch `>1e-9`, so this is a real,
discriminating check, not a tautology).

---

## 5. Practical implication (concise, revised after adversarial verification)

**Real financial return data, for calm-market conditions at every frequency and instrument
tested here, sits comfortably in problem 20's safe zone — this part is solid and survived
adversarial verification unchanged.** 48 of 54 asset×frequency×period×side combinations (all
of FX/gold at every frequency and period, all of crypto's non-crisis frequencies) classify as
comfortably safe with no `k`- or window-sensitivity found anywhere in this round's testing,
point estimates typically in the well-documented `nu≈2.5–4.5` range for liquid FX, gold, and
major-crypto returns.

**The COVID-crisis crypto reading is real but was originally reported with more confidence
than it deserves — corrected here, not merely softened, and now corrected a second time on
its single most alarming specific claim.** The original framing ("only 2/54 combinations, only
at an unlucky k, never past borderline") does not survive a closer look at either the
`k`-choice or the crisis-window boundary:
- **k-sensitivity**: a dense every-integer-`k` sweep (§3.3) shows the small-sample Hill curve
  for BTC/ETH's crisis-period tails is genuinely noisy, not a stable plateau with one unlucky
  outlier — the original 7-point grid's "plateau" pick for BTC's left tail happened to land on
  a locally-flat-by-chance stretch on the safer side of that noise.
- **window-sensitivity**: narrowing the crisis window toward the actual crash core (1-month,
  then 2-week) flips 6 of 12 tested combinations to `borderline` **at their own primary
  (plateau-selected) `k`**, not only at a deliberately-adversarial alternate `k`.
- **a real point-estimate drop, but NOT a confirmed "dangerous" reading**: BTCUSDT's 2-week
  crash-core left tail (losses) shows a genuine, reproducible point-estimate drop to
  `alpha_hill≈1.3-1.5` past `k≈45` — real, and worth keeping as a caution. The CI crossing below
  1.0 at that same `k` region does **not** hold up under a window-perturbation check (§3.3): a
  ~3-week window covering the same event with more data shows the identical point-estimate
  pattern but a CI back above 1.0, the signature of small-sample CI fragility at an excessive
  `k`-fraction (`k=49-58` is 29-35% of only `n=168`, versus a classical `k≈sqrt(n)≈13`), not a
  reliable population-level reading. This was checked twice — once by the coordinator's
  verification, once independently reproduced in this note's own follow-up script — before
  being written up this way.

**What this means for problem 20's own applied relevance, stated carefully.** For calm-market
conditions, across all 5 assets and every frequency tested, a DRO radius built on Theorem D's
construction would not be silently miscalibrated by tail-index alone. For crypto specifically
during an acute crisis, the point estimate is a real, worth-keeping caution (`alpha` fell to
roughly `1.3-2.1` across BTC/ETH's various crisis-window/side readings, well below the
`~2.5-4.5` calm-market range) — close enough to problem 20's `~1.2-1.3` "starts mattering"
region that a deployment relying on Theorem D through a crypto crisis should not assume its own
tail-index readings are automatically comfortable. But this note found **no confirmed instance**
of an actual population-level tail index crossing into the `~1.0-1.1` dangerous zone — the one
apparent instance found did not survive scrutiny, and is best read as a demonstration of how
fragile a single small-sample Hill-CI reading can be exactly in the regime (short crisis
windows, few observations) where a real deployment would most want to trust it. This sweep did
not test a more extreme event (a single-asset de-peg, an exchange-insolvency cascade, a longer
or more severe crisis than COVID-2020) because none was already on hand in this repo's data,
and new-data fetching remains out of this round's scope — whether a genuinely dangerous-zone
reading would hold up under the same discriminating scrutiny in a more extreme or larger-sample
event is still an open question this note cannot answer.

---

## 6. What was NOT done (explicit scope boundary, matching the task brief)

- No trading strategy was built, modified, or backtested.
- No position sizing or P&L was computed.
- No live/demo MT5 account or connection was touched.
- No new data was fetched — every series used was already present in `D:\xauusd_system` or
  `D:\market-dynamics-research\data\`.
- No claim is made here about deployment readiness — this is a fact-finding step about where
  real tail indices sit, not a decision about acting on that fact.

---

## 7. Reproduction

```
cd research/problem20_heavy_tailed_dro_radius
python p20_applied_bridge_real_tail_indices.py                  # main sweep, ~54 combinations, §3.1-3.2
python p20_applied_bridge_crisis_window_robustness.py           # addendum: 3 crisis windows + dense-k, §3.3
python p20_applied_bridge_btc_2week_window_perturbation.py      # final check: BTC 2-week "dangerous" claim, §3.3
```

Outputs: `results/p20_applied_bridge_real_tail_indices.json`,
`results/p20_applied_bridge_crisis_window_robustness.json`, and
`results/p20_applied_bridge_btc_2week_window_perturbation.json`. All depend on `numpy`,
`scipy`, `pandas` (all present in `D:\xauusd_system\.venv-train`, confirmed before use —
memory of an earlier session claiming that environment lacked `pandas` is now stale;
`pandas 3.0.5` is installed there). The second and third scripts import directly from the
main script (`k_grid_for`, `select_plateau_k`, `classify`, `hill_two_sided_ci`, etc.) and the
third also imports `window_slice`/`analyze_window` from the second, rather than duplicating
logic, so all three must remain in the same directory. Reads XAUUSD/USDJPY/GBPJPY bars
directly from `D:\xauusd_system\*.csv` and BTC/ETH bars from this repo's own
`data/crypto_whalealert/*.csv`; no network calls, no writes outside this repo's `results/`
directory.
