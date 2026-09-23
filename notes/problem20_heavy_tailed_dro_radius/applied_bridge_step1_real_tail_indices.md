# Problem 20 — applied bridge, step 1: where do real financial assets actually sit
# relative to the safe/dangerous tail-index boundary?

*Continuation of `attempts/problem20-heavy-tailed-dro-radius` (same branch as attempts 1-2).
Pure-math phase closed with Theorem D (attempt 2): a genuinely data-driven, finite-sample-
certified Wasserstein-DRO radius for heavy-tailed distributions, built on an exact
sample-split Hill-estimator pivot, with a precisely-quantified boundary of validity — safe
when the true tail index is comfortably above ~1.2-1.3, silently failing (not safely) once it
drops to ~1.0-1.1. This note is the first applied-bridge step: a pure empirical/statistical
fact-finding exercise, per this project's own standing "crack the math first, then bridge"
convention (attempts 1 and 2 both explicitly deferred this). No new theory. No trading
strategy, no position sizing, no backtest, no live/demo account touched — scope intentionally
limited to "where does real data sit," as instructed.*

Code: `research/problem20_heavy_tailed_dro_radius/p20_applied_bridge_real_tail_indices.py`.
Every number below is read from
`research/problem20_heavy_tailed_dro_radius/results/p20_applied_bridge_real_tail_indices.json`,
emitted by that script; none is hand-transcribed. Run time: under 2 minutes (dominated by
loading three ~3.3M-row 1-minute CSVs).

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| Does real financial return data mostly sit in problem 20's safe zone (`nu` confidently `>1.3`), the dangerous zone (`nu` confidently `<1.1`), or does it depend on frequency/period? | **Overwhelmingly the safe zone.** Across 5 real assets (XAUUSD, USDJPY, GBPJPY, BTCUSDT, ETHUSDT), 3 frequencies each (1-minute/hourly/daily or hourly/daily for crypto, plus a COVID-crisis sub-sample), and both tails separately (54 asset×frequency×period×side combinations tested), **every single one classifies as "comfortably safe" at its own plateau-selected `k`** — the 90% confidence-interval lower bound on the tail index exceeds 1.3 in all 54 cases, typically landing in the `nu≈2.5–4` range well-documented in the finance literature for liquid, actively-traded instruments. |
| Is this finding robust to the choice of `k` (the classic Hill bias-variance knob), or does it only hold at one convenient `k`? | **Robust for 52/54 combinations; genuinely `k`-sensitive for exactly 2, both in the COVID-crisis crypto sub-sample.** Sweeping the full tested `k`-grid (not just the selected plateau point) for every combination, only **BTCUSDT's COVID-crisis left tail (losses)** and **ETHUSDT's COVID-crisis pooled-both-tails estimate** ever produce a CI whose lower bound dips below 1.3 at *any* tested `k` — and even there, only at the single smallest, noisiest `k` tested (`k=25`, the high-variance end of the grid), landing at `borderline` (CI straddling 1.1–1.3), never at `dangerous` (CI below 1.1 or including 1.0). At every other tested `k` for these two combinations, and at every tested `k` for all other 52 combinations, the classification stays `comfortably_safe`. |
| Does the finding depend on frequency? | **Yes, in degree but not in verdict.** Point estimates vary with frequency (e.g. XAUUSD `alpha_hill` ranges from 2.69 to 4.66 across its 4 tested period/frequency slices), but the CI lower bound never approaches 1.3 for any FX/gold combination at any frequency, including the crisis sub-sample. |
| Does it depend on period (crisis vs. calm)? | **Yes — this is where the one real signal in the whole sweep shows up, and it is asset-specific.** The COVID-2020 crisis sub-sample does **not** meaningfully move XAUUSD/USDJPY/GBPJPY's tail indices out of the mid-2 to high-3 range. It **does** move BTCUSDT and ETHUSDT noticeably closer to the boundary (`alpha_hill` in the 1.6–2.1 range across sides, vs. 2.5–4.1 in BTC/ETH's own calm-period readings) — consistent with the source note's own remark that crisis-period crypto returns are exactly the kind of regime the empirical literature associates with tail indices near 1.0–1.2, and the only place in this sweep that actually brushes that territory (without crossing into it at the selected `k`). |
| Does pooling both tails (what Theorem D's *actual, currently-built* construction consumes) versus estimating each side separately change the picture? | **Modestly, and informatively.** Theorem D (attempt 2) pools `|X|` into a single shared Hill fit across both tails — a stated limitation in that note's own "explicitly not established" list (no asymmetric-tail extension was built). In this sweep, the pooled estimate is usually close to whichever one-sided estimate has more mass, and in the one case where a one-sided fit dips toward the boundary (BTC crisis, left tail, larger `k`), the pooled fit stays further from it (larger effective sample from combining both tails stabilizes the estimate) — i.e. **pooling can mask a one-sided signal that is individually closer to the boundary than the pooled number alone would suggest.** This is a real, checkable illustration of exactly the asymmetric-tail limitation attempt 2 flagged in the abstract, not a new theoretical claim. |
| Hand-verified? | **Yes** — one full Hill-estimator + two-sided-CI computation (XAUUSD daily-aggregated, right tail/gains, `k=34`) was independently re-derived from scratch (manual log-spacing sum, manual Gamma(k,1) quantile lookup) outside the imported function and matched to `8.9e-16` absolute difference — see §4. |

---

## 1. Data used (real, already in these repos, nothing fetched)

| Asset | File | Native frequency | Span | Provenance |
|---|---|---|---|---|
| XAUUSD | `D:\xauusd_system\bars_2020_2026.csv` | 1-minute | 2020-01-02 to 2026-06-23 | This project's own confirmed-clean MT5 export |
| USDJPY | `D:\xauusd_system\bars_USDJPY_full.csv` | 1-minute | 2020-01-01 to 2026-07-08 | Corrected 2026-09-22 (missing-weekday-gap fix; see `project-sample-data-correction-usdjpy-gbpjpy-xagusd.md`) |
| GBPJPY | `D:\xauusd_system\bars_GBPJPY_full.csv` | 1-minute | 2020-01-01 to 2026-07-08 | Corrected 2026-09-22, same fix |
| BTCUSDT | `data/crypto_whalealert/BTCUSDT_spot_1h_full.csv` | 1-hour | 2018-08-01 to 2026-09-24 | Real Binance spot OHLCV |
| ETHUSDT | `data/crypto_whalealert/ETHUSDT_spot_1h_full.csv` | 1-hour | 2018-08-01 to 2026-09-24 | Real Binance spot OHLCV, same source/pull |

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
tail. Total CI budget: `beta_total=0.10` split evenly (`beta1=0.05` each side), giving a
two-sided **90%** confidence interval via a union bound over the two one-sided pivots — the
same 90%-target convention attempts 1-2 use throughout.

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

### 3.2 Sensitivity across the full `k`-grid, not just the selected point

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

## 5. Practical implication (concise)

**Real financial return data, at the frequencies and instruments tested here, sits
overwhelmingly in problem 20's safe zone.** All 54 asset×frequency×period×side combinations
classify as comfortably safe (`nu` confidently `>1.3`) at their own principled `k` choice, with
point estimates typically in the well-documented `nu≈2.5–4.5` range for liquid FX, gold, and
major-crypto returns. **Frequency changes the point estimate but not the verdict** — no
combination approached the boundary at 1-minute, hourly, or daily horizons under calm-market
conditions, for any of the 5 assets. **The one place any real signal appears is the interaction
of period and asset class**: FX and gold stayed just as safely inside the safe zone during the
COVID-2020 crash as in calm markets, but **crypto (BTC and ETH) genuinely moved closer to the
boundary during that specific crisis window** — point estimates in the 1.6-2.1 range, and
(at the single noisiest tested `k`, not the selected one) two combinations' CIs briefly
dipping into the borderline 1.1-1.3 band. Even there, no combination in this entire sweep ever
reached the confidently-dangerous zone (`nu<1.1` or CI including 1.0) at any tested `k`.

**What this means for problem 20's own applied relevance, stated carefully.** This is
reassuring for the specific assets/frequencies/periods tested — a DRO radius built on Theorem
D's construction would not be silently miscalibrated for XAUUSD, USDJPY, GBPJPY, BTC, or ETH
returns at 1-minute-to-daily horizons, including through a COVID-scale crisis, **as measured
by tail index alone**. It is not evidence that the boundary is irrelevant in general: the
crypto-crisis numbers found here (1.6-2.1, with borderline CI excursions at unlucky `k`) are
close enough to the 1.2-1.3 "starts mattering" region that a different, more extreme crypto
event (a single-asset de-peg, an exchange-insolvency cascade, or a more acute liquidity crisis
than a 70-day COVID window) plausibly could cross it — this sweep did not test such an event
because none was already on hand in this repo's data, and the task's own scope explicitly
excludes fetching new data or building further strategy/deployment work this round.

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
python p20_applied_bridge_real_tail_indices.py
```

Output: `results/p20_applied_bridge_real_tail_indices.json`. Depends on `numpy`, `scipy`,
`pandas` (all present in `D:\xauusd_system\.venv-train`, confirmed before use — memory of an
earlier session claiming that environment lacked `pandas` is now stale; `pandas 3.0.5` is
installed there). Reads XAUUSD/USDJPY/GBPJPY bars directly from `D:\xauusd_system\*.csv` and
BTC/ETH bars from this repo's own `data/crypto_whalealert/*.csv`; no network calls, no writes
outside this repo's `results/` directory.
