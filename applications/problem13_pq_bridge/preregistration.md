# Pre-registration — the physical-vs-implied BTC roughness gap

*Branch `applications/problem13-pq-bridge`. Written 2026-08-13, stage 2, immediately after stage
1's data-feasibility verdict (`applications/problem13_pq_bridge/data_feasibility.md`,
**GO-WITH-CAVEATS**) and BEFORE any fetch of a real option mark price, any Black–Scholes
inversion, any physical-side Hurst number, or any comparison of the two. Stage 1's own probes
(`fetch_deribit_options.py`) touched only meta-existence and coverage facts — does an instrument
exist, how many strikes are archived, how far back does DVOL go, how long does the trade tape
survive — never an implied-vol number, never a physical-roughness number, never anything that
could look like the answer to the question this document exists to freeze the test of. That
discipline continues here: nothing below was computed against real data before this file was
committed. `fetch_deribit_options.py`'s existing four probe functions are reused for instrument
discovery only; no new script in this commit touches a real price.*

**Why this round exists.** `notes/problem13_pq_roughness/attempt1.md` (branch
`attempts/problem13-pq-roughness-invariance`, adversarially verified 2026-08-13 — not merged into
this branch; cited here by branch and path, exactly as stage 1's own document already does)
proves, for the single-Brownian-driver Volterra-square-root rough-vol class, that **any**
equivalent (no-arbitrage-admissible) change of measure preserves the a.s. pathwise Hölder/scaling
exponent of the variance path exactly (Theorem 1, Theorem 2). It follows that a *real, measured*
gap between BTC's physical roughness `Ĥ_P` and its option-implied roughness `Ĥ_Q` cannot be "the
same pathwise object viewed under two equivalent measures of a coherent single-driver model" — it
must be evidence of one of a small number of things standing outside that class, or evidence of
nothing at all (a pure estimator artifact). This is exactly the applied role problem 7's rounds
played for the hedge-ratio theorem: the theorem is not on trial, its *applicability* to a
specific real instrument is. `papers/rough_volatility_survey.md` §3.1 already records the
literature's own version of this puzzle — realized-vol-based `Ĥ ≈ 0.1` (time series) against
Livieri–Mouti–Pallavicini–Rosenbaum's option-implied `Ĥ ≈ 0.3` — without adjudicating it; this
document freezes an independent, BTC-specific, fully-specified test of the same question before
running it.

---

## 0. What "peeking" has and has not happened

Stage 1 fetched and reported, and this document uses without re-deriving: DVOL's real launch
date (2021-03-24, not 2018), the trade-tape's real ~1–2 day retention wall, the real strike-name
convention (non-zero-padded day-of-month), real per-cell strike-density counts at 6 sample dates
(mean 15.4 confirmed instruments/cell, range 6–28), and the real coverage of the in-repo physical
BTC series. **None of these is a physical or implied roughness number, and none is a
physical-vs-implied comparison.** Nothing below has been run: no option mark price has been
inverted to an IV, no `gjr_hurst` call has touched real BTC data for this test, no gap number of
any kind exists yet. Running the pre-flight validations of §5 and the primary test of §6–§8 is
explicitly the next, separate step, out of scope for this commit.

---

## 1. The theorem under test (given, not re-derived) and the honest scope of what this can probe

**Theorem 1** (`attempt1.md` §3): for any `Q ~ P` on `F_T` — in particular any Novikov-admissible
Girsanov drift shift on the driving Brownian motion `W` alone, kernel untouched — and any
measurable pathwise roughness functional `Ĥ`, `P(Ĥ(V)=H*)=1 ⟹ Q(Ĥ(V)=H*)=1`.

**Theorem 2** (`attempt1.md` §6): within the model class the survey poses the question in
(`V` a strong solution of the Volterra-CIR SDE, `F_t = F_t^W`), *every* admissible no-arbitrage
measure change is such a Girsanov shift — so the entire admissible class preserves roughness,
not merely a bounded-drift subclass.

**This document does not question either theorem.** They are proven mathematics inside a
precisely stated model class. What is under test is whether **that model class is the right
description of BTC's real variance process** — i.e., whether a measured `Ĥ_Q − Ĥ_P` gap on real
BTC data is (a) genuinely zero within estimation noise, matching the theorem; (b) real, and
attributable to one of the specific mechanisms the theorem's own scope excludes; or (c) real, but
better explained as an artifact of the two sides being different, non-equivalent statistics of
different objects (the identification critique `attempt1.md` §8(a) already surveys — Cont–Das,
Fukasawa–Takabatake–Westphal).

**Three candidate explanations for a real, non-artifactual gap**, each falling outside Theorem
1/2's own stated scope for a distinct, precise reason:

| | mechanism | why it escapes Theorems 1–2 | source |
|---|---|---|---|
| **(B)** | a **latent, non-a.s.-deterministic Hurst** (e.g. a regime mixture): `H` is a random variable, not a model primitive, so its *law* — not its a.s. value — can shift between `P` and `Q` under a bounded reweighting of the regime probability, with every path keeping strictly positive probability under both measures | Theorem 1's hypothesis is `P(Ĥ(V)=H*)=1` for a **constant** `H*`; a regime-mixture model simply does not satisfy that hypothesis, so the theorem has nothing to say about it — demonstrated numerically in `attempt1.md` §7.6 (directionally and roughly in scale, honestly flagged as noisier than "exact") | `attempt1.md` §0, §6.3(i), §7.6 |
| **(C)** | an **SDE well-posedness failure**: if (RH) has no strong solution — problem 6's own open question P1, `notes/problem6_volterra_pathwise/attempt1.md`, ~55% probability assigned to failure there — then `V` is not `W`-measurable, and an equivalent reweighting of the *extra*, non-`W` randomness (e.g. which excursion a path takes after touching the positive-Lebesgue-measure zero set, Corollary B′) is not covered by Theorem 2's martingale-representation converse, which is specific to Brownian filtrations | Theorem 2's hypothesis is literally `F_t = F_t^W`; a strong-solution failure is the direct negation of that hypothesis | `attempt1.md` §6.3 |
| **(A)** | a **genuinely separate vol-of-vol driver**: a second Brownian motion `W'` (imperfectly spanned by `W`) driving an additional degree of freedom in the variance dynamics, with the market's price of that second risk unpinned by no-arbitrage alone (an incomplete-market situation) | Theorem 2's proof (§6.1) needs the FTAP's *equivalent-martingale-measure* half **plus** the martingale-representation-theorem converse, which requires a **Brownian filtration generated by the single driver actually doing the pricing** — a second, imperfectly-spanned driver breaks completeness, and the extra factor's risk premium is then a genuinely free parameter no-arbitrage does not pin down, reopening exactly the "more exotic measure change" question Theorem 2 closes only inside the single-driver class | **not literally in `attempt1.md`** — added here as the natural generalization of Theorem 2's own explicitly-scoped restriction (single Brownian driver); provenance stated honestly rather than over-cited |

`attempt1.md` §8(b) also already flags a **fourth, non-mechanism explanation that is not a gap at
all**: (D) `Ĥ_P` and `Ĥ_Q` are different, non-equivalent statistics of different objects
(realized-vol-based vs. option-skew-based), each independently known to carry its own
estimation bias (Cont–Das arXiv:2203.13820; Fukasawa–Takabatake–Westphal arXiv:1905.04852,
whose "`Ĥ≈0.1` regardless of the true `H`" finding `attempt1.md`'s own §7.1 reproduces a milder
version of). **This is the null this test's bias-correction machinery (§6) is built to rule
out before anything is called a genuine gap**, and §7's diagnostic controls are built to weigh
(A)/(B)/(C) against each other and against (D) as far as is honestly possible — §7.5 states
plainly which distinctions cannot be made cleanly.

---

## 2. Data sources, window, and the two structural choices (frozen)

### 2.1 Physical series — already in-repo, no new fetch

`data/problem8/BTCUSDT_perp_1m.npz` + `BTCUSDT_perp_1m_2019.npz` (Binance BTCUSDT perpetual
futures, 1-minute OHLCV). Coverage `2019-09-08 17:57 UTC → 2026-07-31 23:59 UTC`, 3,626,283 rows,
zero gaps `> 60s` in the 2020–2026 file, one immaterial gap in the 2019 file's first day
(stage 1 §2). Used **exactly as stage 1 found it** — no re-fetch, no re-QC.

### 2.2 Underlying-for-inversion series — Deribit `BTC-PERPETUAL`, deliberately different from 2.1

Stage 1 §8(4) flags the venue-basis choice as a design decision, not a data gap, and requires it
be made now. **Frozen: the series used to convert an option's BTC-denominated mark price to a
USD premium, and to serve as the forward `F` in the Black–Scholes inversion (§3.2), is Deribit's
own `BTC-PERPETUAL` chart data** (`get_tradingview_chart_data`, daily resolution, close price at
the 08:00 UTC bar — Deribit's own settlement convention), **not** the Binance series of §2.1.
Reason: Deribit settles its own options against its own index; using the same-venue perpetual for
the inversion avoids introducing a cross-venue basis into the one number (`F`) every inverted IV
depends on directly, while the *physical*-roughness series stays on Binance (denser, already
QC'd, and the object whose roughness is actually the physical-measure quantity of interest — the
choice of quoting venue for the inversion input should not contaminate that estimate). **QC
check, reported not gating**: Pearson correlation of daily log returns, Deribit `BTC-PERPETUAL`
vs. Binance `BTCUSDT`-perp, over the comparison window (§2.4) — expected `≥ 0.97`; a lower value
is disclosed, not silently absorbed, and would be grounds for an AMBIGUOUS read on §2.2's venue
choice (§9.3) but does not by itself block the primary test.

### 2.3 Implied-vol construction — mark-price OHLC + from-scratch Black–Scholes inversion, not DVOL and not the trade tape

Per stage 1 §4/§6/§9: the trade tape's per-trade `iv` field survives only ~1–2 days and cannot
supply a historical panel; DVOL supplies a single model-free number per timestamp, not a
per-strike skew, so it **cannot itself be the implied-roughness estimator input** — it is used
only as an independent cross-check (§5.3) and as a diagnostic-control input (§7.1). **The primary
implied-vol series is built from `get_tradingview_chart_data` mark-price OHLC candles per
(expiry, strike, C/P) instrument, daily resolution, converted to IV by Black–Scholes inversion**
(§3.2) — exactly stage 1's own recommended route, with its own explicit cross-validation
requirement (§5.3) honored as a blocking gate, not a formality.

### 2.4 Window and sampling frequency (frozen)

* **DVOL-anchored window**, per stage 1's own recommendation (its §9 window note): candidate
  as-of dates are the **1st UTC calendar day of every month from 2021-04-01 through 2026-07-01
  inclusive** (~64 candidates) — the first full month after DVOL's confirmed 2021-03-24 launch,
  through a date that leaves the final ~6 weeks before "today" (2026-08-13, stage 1's fetch date)
  unused, so no as-of date sits inside an incomplete or still-settling recent window.
* **Sampling time**: 08:00:00 UTC at each as-of date (Deribit's own daily settlement convention),
  used consistently for the option chain, the underlying (§2.2), and the physical-side window
  boundary (§4.3).
* **Admissibility of a candidate as-of date is decided by the gates of §3.5 and §4.3, not by hand**
  — this section fixes the *candidate* list and the sampling rule; which of the ~64 candidates
  actually enter the panel is a frozen, mechanical function of real strike/maturity/data
  availability, computed when the pipeline runs, not chosen now by inspection.

---

## 3. The implied-roughness estimator — exact procedure

**Design in one sentence**: at each admissible as-of date, fit the ATM implied-vol skew
separately at each of five short maturities by cross-sectional regression on log-moneyness, then
regress the log skew magnitude on log time-to-maturity across those five points; the slope plus
`1/2` is `Ĥ_Q` for that date — the GJR-style short-maturity skew-vs-maturity regression named in
`papers/rough_volatility_survey.md` and `attempt1.md` §13's own citation of
Gatheral–Jaisson–Rosenbaum arXiv:1410.3394 and Bayer–Friz–Gatheral, applied here for the first
time to a real chain instead of a model-posited one.

### 3.1 Instrument universe and strike-grid rule (frozen, reusing stage-1 code verbatim + one extension)

* **Tenors**: `τ ∈ {1, 2, 7, 14, 30}` calendar days — identical to stage 1's own probed set
  (§5), reused because stage 1 already confirmed real, dense instruments at every one of these
  five tenors across all six sampled years.
* **Candidate name generation**: Deribit's `BTC-{D[D]MMMYY}-{strike}-{C|P}` convention,
  **day-of-month not zero-padded**, exactly `fetch_deribit_options.py`'s already-fixed
  `fmt_deribit_date()` (stage 1 §5's naming-bug fix, reused not re-derived).
* **Strike grid**: `probe_option_chain_density()`'s existing 13-point relative-moneyness grid at
  two roundings ($100 and $1000), centered on the **spot at the as-of date** (Binance series,
  §2.1) — reused verbatim for `τ ∈ {1,2,7}`. **Extension, frozen now, for `τ ∈ {14,30}`**: two
  additional moneyness offsets `±0.40, ±0.50` are added to the grid for these two tenors only,
  directly addressing stage 1 §5's own flagged finding (the 2026-06-01 cell's 7d/14d/30d density
  was visibly lower because a flat-spot-centered grid undershoots where 30-day-later strikes
  actually were after a ~20% BTC move) — a grid extension, not a different rule, and applied
  identically at every as-of date regardless of what any individual date's price path turns out
  to have done.
* **Existence confirmation**: `get_instrument(name)` per stage 1 §4's mechanism; a name that
  returns `"instrument not found"` is discarded, never guessed twice.
* **Caching**: once an instrument name is confirmed real, its metadata never changes — cache
  every `get_instrument` response to disk keyed by name, so a 64-month panel never re-fetches
  metadata already resolved by an earlier as-of date's tenor-14/30 overlap. Rate limit `≤ 10`
  req/s with backoff (stage 1 measured no 429/503s at ~12 req/s; this stays under that with
  margin).

### 3.2 Black–Scholes inversion (frozen)

* **Convention**: coin-margined premium quoted by Deribit's own mark price is converted to a USD
  premium via `Premium_USD := mark_price_BTC × F_t`, `F_t :=` Deribit `BTC-PERPETUAL` daily close
  at the as-of date's 08:00 UTC bar (§2.2) — used as the forward directly (`r := 0`), the
  standard convention for BTC options on Deribit (no external interest-rate term; carry is
  already embedded in the perpetual's own funding-adjusted price).
* **Inversion**: Black-76 call/put formula, `F = F_t`, `K =` the instrument's strike, `τ =`
  calendar days to expiry `/365`, solved for `σ` by bisection on `σ ∈ [0.01, 5.00]` (1%–500%
  annualized), absolute USD-premium tolerance `1e-6`, max 100 iterations. A quote that fails to
  bracket a root in that range (violates a no-arbitrage bound, e.g. `Premium_USD` below intrinsic
  value or the bisection pins at a boundary) is **discarded from that (date, τ, strike) cell**,
  not clipped or imputed.
* **Reference price used for the mark**: the daily OHLC **close** at the as-of date's own daily
  bar (§2.4) — mark price, not a transaction print, exactly the modeling choice stage 1 §8(3)
  flags as needing to be stated explicitly rather than hidden. Stated here: this is a
  continuously-computed mark, not a crossed trade, and the resulting "implied vol" is one step
  removed from a literal traded quote.

### 3.3 Cross-sectional skew regression (Step 1, per as-of date `t`, per tenor `τ`)

`IV_i = c_0 + c_1 · k_i + ε_i`, OLS across all instruments `i` surviving §3.2 at `(t,τ)`,
`k_i := ln(K_i / F_t)` (log-moneyness). `ψ̂(t,τ) := c_1` (the ATM skew estimate). **Minimum
strike count**: `≥ 3` surviving strikes at `(t,τ)`, with at least one `k_i < 0` and one
`k_i > 0` (a one-sided cluster cannot identify a slope through the money) — else `(t,τ)` is
dropped, not imputed.

### 3.4 Term-structure regression (Step 2, per as-of date `t`) → `Ĥ_Q(t)`

`log|ψ̂(t,τ)| = a + b(t)·log(τ_yr) + ε`, OLS across the tenors surviving §3.3 at date `t`
(`τ_yr := τ_{days}/365`). **`Ĥ_Q(t) := 1/2 + b(t)`** — the standard small-maturity ATM-skew
power-law relationship `ψ(τ) ~ τ^{H−1/2}` (`attempt1.md` §13's own GJR/Bayer–Friz–Gatheral
citations), read here directly off the fitted slope, no further transform.

### 3.5 Per-date admissibility gate `G-IV` (frozen)

An as-of date `t` is **implied-side-admissible** iff:

1. `≥ 4` of the 5 candidate tenors survive §3.3's minimum-strike-count rule, **and**
2. Step 2's OLS fit has `R² ≥ 0.30`.

`R² ≥ 0.30` is a lenient, explicitly-arbitrary floor chosen now, before any real fit is seen,
because the regression already has at most 5 points and the design cannot afford a stringent
fit-quality bar without discarding most of the panel — disclosed as a judgment call, not derived
from any prior look at real data (none has occurred, §0).

---

## 4. The physical-roughness estimator — exact procedure, cited not reinvented

### 4.1 The estimator (cited precisely)

**`gjr_hurst(x, lags=range(1,31), q=2.0)`**, `applications/vol_forecasting/hyperrough.py`, branch
`applications/volatility-forecasting-rough-vol` (not merged into this branch; cited by branch +
path). Verbatim procedure, from that function's own docstring and body: for a series `x` (here,
log daily realized variance), `m(q,l) := mean|x_{t+l} − x_t|^q` at lags `l = 1..30`; OLS regression
of `log m(q,l)` on `log l`; `Ĥ := slope/q`. This is, in that repo's own words, "the standard
Gatheral–Jaisson–Rosenbaum pipeline on log RV," and its docstring states explicitly: **"This is
the estimator whose output the problem-2 note reconciles with alpha < 1/2"** —
`notes/problem2_hawkes_exponent_gap/attempt1.md`'s own reconciliation of the Hawkes
branching-ratio-to-criticality scaling limit `H = α − 1/2` with the empirically-observed apparent
roughness of realized volatility. It has already been run on four real series (XAUUSD, USDJPY,
GBPJPY, BTC via Garman–Klass-from-daily-OHLC) in `applications/vol_forecasting/scoping.md` §4,
returning `Ĥ = 0.084–0.211` — the first real-data corroboration this repo has of the reconciled
band, cited here as prior evidence, **not reused as this test's number**: this test builds its
own BTC panel from 1-minute data (§4.2), a materially denser input than the Garman–Klass-daily-OHLC
proxy that scoping run used (no intraday BTC history was in that repo's data store at the time it
ran; stage 1 confirms it now is).

### 4.2 Realized-variance construction (frozen)

`RV_t := Σ (1-minute log return)²` over all 1-minute bars falling in UTC calendar day `t`, from
the series of §2.1. Unlike the FX/gold series `vol_forecasting`'s own `build_rv.py` had to correct
for (MT5's padded-to-1440-bars sessions manufacturing phantom weekend days), BTC trades 24/7 —
**no session-shift or padding correction is needed**, and this is stated as a deliberate
divergence from that script's own logic, not an oversight. A day with `< 1000` non-degenerate
1-minute bars (out of 1440) is dropped as a data-quality exclusion, consistent with stage 1's
own "zero gaps `>60s`" finding making this rule near-vacuous over the comparison window.
`Ĥ_P` is computed on `log(RV_t)`, matching `gjr_hurst`'s own docstring convention (§4.1) and
`vol_forecasting`'s own log-RV convention.

### 4.3 Trailing-window matching rule and per-date gate `G-PHYS` (frozen)

At each implied-side-admissible as-of date `t` (§3.5), `Ĥ_P(t) := gjr_hurst(\text{log RV}_{[t-750d,\,t)})`
— a **trailing** 750-calendar-day window ending at `t` (not overlapping the option's own forward
maturity — deliberately a point-in-time physical estimate, the same information a trader or a
model calibrator would actually hold at `t`, and the natural physical-measure analogue of "the
a.s.-constant roughness Theorem 1 says should not depend on which equivalent measure or, if the
underlying constant really is time-invariant, on which historical window one draws it from").
**`G-PHYS`**: `t` is physical-side-admissible iff `≥ 730` valid daily `RV_t` observations exist in
`[t-750d, t)` (i.e. `≤ 20` dropped days tolerated in the trailing window). Combined with §2.4's
candidate window (first candidate 2021-04-01), this is satisfied for every candidate date with
room to spare (750 days before 2021-04-01 is 2019-03-13, before the physical series even starts
2019-09-08 — meaning the **very earliest** candidates may in fact fail `G-PHYS` and be dropped
mechanically by the gate, exactly the intended behavior: the gate, not a hand-picked start date,
decides admissibility).

**A whole-history, single-number `Ĥ_P` is also reported** (one `gjr_hurst` call on the entire
2019-2026 log-RV series) as a headline attribution number, comparable in *order of magnitude*
(not literally the same estimator input) to `vol_forecasting`'s own already-reported
`Ĥ = 0.084/0.119` for BTC (§4.1) — reported, cannot upgrade any verdict (§10).

### 4.4 Robustness arm — forward-realized window (non-primary, cannot upgrade verdict)

A companion `Ĥ_P^{fwd}(t)` computed on the **forward** window `[t, t+30d)` (what actually
realized after the as-of date, rather than what was known before it) is computed and reported
alongside the primary trailing-window number at every admissible date with a complete forward
window. This tests a different, related question — "does the option market's skew forecast
subsequently realized roughness" — which is not what Theorem 1/2 are about (they assert `Ĥ_P` is
a time-invariant structural constant of one coherent model, not that options forecast future
realized behavior) and is reported for context and comparison to the literature's more common
framing, never as a primary statistic.

---

## 5. Mandatory pre-flight validation — RUN FIRST, blocking, NOT YET RUN

Exactly the discipline `applications/problem7_statarb_realpair_preregistration.md` §8 established
(synthetic ground truth before real data) and `attempt1.md` §7.1 already applied to its own
dyadic estimator: **every estimator used above must be shown to recover a known answer on
synthetic data, and the inversion pipeline must be cross-validated against an independent real
signal, before either is trusted on the real BTC panel.** None of the following has been run.

### 5.1 `V-IV` — synthetic validation of the implied-side skew-regression estimator

Simulate a rough Bergomi (or rough Heston) model at known `H ∈ {0.05, 0.10, 0.15, 0.20, 0.30,
0.40}` (the same grid `attempt1.md` §7.1 used for its own estimator, reused for comparability),
generate a synthetic option chain at the exact tenor/strike grid of §3.1 by Monte Carlo option
pricing under the simulated model (or, if a closed-form small-maturity skew asymptotic is used
instead for tractability, that substitution is disclosed explicitly as a modeling choice, not
silently swapped in), run the **identical** §3.1–§3.4 pipeline, and report the recovered-`Ĥ_Q`
vs. true-`H` bias/RMSE table. **Must complete before §8's primary test uses any real skew
number.**

### 5.2 `V-P` — synthetic validation of `gjr_hurst` on a known-`H` synthetic RV series

Simulate a fractional/rough process at the same `H` grid, construct a synthetic daily-RV-like
series from it at the same aggregation convention as §4.2, run `gjr_hurst` unmodified, and report
the same bias/RMSE table for the physical side. `vol_forecasting`'s own scoping work never ran
this specific check (it validated the forecasting model's ACF fit, not `gjr_hurst`'s own bias on
a controlled ground truth) — this is new, mandatory, pre-flight work for this test specifically.

### 5.3 `V-DVOL` — cross-validation of the Black–Scholes inversion pipeline against DVOL

At every implied-side-admissible date `t` (§3.5), take Step 1's fitted **level** `c_0` (the ATM
IV intercept, §3.3) at the 30-day tenor and compare to Deribit's own DVOL daily close at `t`
(real, free, full daily history from 2021-03-24, stage 1 §3). **Gate**: Pearson correlation of
`{c_0(t,30d)}` vs `{DVOL(t)}` across all implied-side-admissible dates `≥ 0.80`, **and** median
absolute relative difference `≤ 25%`. **If either fails, the entire primary implied-side pipeline
is declared NOT RUN** (§9.4) — stage 1 §9 explicitly mandates this cross-check "before trusting
any derived skew number," and this pre-registration treats that mandate as binding, not
advisory.

### 5.4 `V-BOOT` — block-bootstrap coverage calibration

The primary gap statistic (§6) is computed on a block bootstrap over the monthly as-of-date
panel (serially correlated via overlapping 750-day trailing physical windows and persistent
market regimes). Before §8 runs: calibrate block length by a matched synthetic simulation of the
**whole pipeline** (a single-`H` ground-truth process feeding both a synthetic RV series and a
synthetic skew term structure with realistic serial dependence in the fitted parameters),
checking nominal-90% interval coverage against a grid of candidate block lengths
`{1, 2, 3, 4, 6}` months, **PASS** = coverage in `[0.85, 0.95]` — the identical discipline and
identical coverage band `problem7_statarb_realpair_preregistration.md`'s own `V6` gate used.
The block length is fixed by this calibration, not chosen after seeing real data.

**If any of `V-IV`, `V-P`, `V-DVOL`, `V-BOOT` fails its stated criterion, the primary test is
NOT RUN (§9.4) and the failure is written up with the same detail a positive validation would
get** — matching problem 7's own "a negative result is a result" discipline.

---

## 6. The gap statistic and its null

### 6.1 What exactly counts as "a real P/Q roughness gap"

> A real, non-artifactual P/Q roughness gap exists, for the purposes of this test, **iff** the
> bias-corrected mean paired gap between short-maturity-skew-implied `Ĥ_Q(t)` and
> trailing-window physical `Ĥ_P(t)`, across the frozen 2021-04–2026-07 monthly panel (subject to
> `G-IV`/`G-PHYS` admissibility), is (a) statistically distinguishable from zero under a
> calibrated block bootstrap, **and** (b) larger in magnitude than a floor set from each side's
> own independently-measured synthetic estimator bias (§5.1/§5.2) — **not** merely different
> because the two sides carry different, already-known estimation biases (`attempt1.md` §8(a)'s
> explanation (D)).

### 6.2 Primary and secondary statistics

* **Primary — `Gap_raw(t) := Ĥ_Q(t) − Ĥ_P(t)`**, paired at every doubly-admissible date `t`
  (`G-IV` and `G-PHYS` both pass). **`T_raw := ` block-bootstrap mean of `Gap_raw(t)`** (block
  length from `V-BOOT`, `5000` bootstrap replications, frozen).
* **`Gap_corr(t) := Gap_raw(t) − (\hat b_Q(H^*) − \hat b_P(H^*))`**, where `\hat b_Q(H^*)`,
  `\hat b_P(H^*)` are the §5.1/§5.2 synthetic bias-validation curves evaluated at `H^*`, the
  panel's own real-data central estimate (median of `Ĥ_P(t)` across admissible dates — the
  panel's own physical read, used as the nearest available anchor for "true `H`" since the true
  value is of course unobserved). **`T_corr :=` block-bootstrap mean of `Gap_corr(t)`** — the
  **primary** test statistic.
* **Secondary, cannot upgrade a verdict**: `median_t Gap_corr(t)` (robustness to outlier dates); a
  Newey–West HAC parametric `t`-test on `Gap_corr(t)` as a cross-check against the block
  bootstrap (reported, not primary — this repo's own recorded lesson from three independent
  findings of block-bootstrap-on-levels anti-conservatism, `problem7_statarb_realpair_preregistration.md`
  §5 item 7, is why the bootstrap and not the parametric test is primary here too).

### 6.3 Effect-size floor (rule frozen now; the number itself is set by §5's pre-flight run, not by this document)

```
floor := max( 0.05 ,  2 × max( RMSE_Q(H*) , RMSE_P(H*) ) )
```

`RMSE_Q(H*)`, `RMSE_P(H*)` are §5.1/§5.2's synthetic RMSEs evaluated at the panel's own `H*`
(§6.2). The absolute floor of `0.05` is fixed **now**, chosen because it is half of
`attempt1.md` §7.1's own worst-case single-point bias (`+0.047` at `H=0.05`) for a structurally
similar (though not identical) dyadic estimator, and roughly a quarter of the literature's own
headline `0.2`-scale gap — a deliberately conservative bar set before either RMSE number exists,
so it cannot be tuned to the eventual answer.

### 6.4 Significance thresholds (frozen)

* **Primary**: two-sided 95% block-bootstrap CI for `T_corr` excludes `0`, **and**
  `|T_corr| ≥ floor`.
* **Companion, reported always**: one-sided 90% CI (a lower-power secondary read, matching
  problem 7's own primary+secondary threshold convention) and the raw (non-bias-corrected) `T_raw`
  CI, both reported alongside `T_corr` in every branch of §9's decision rule, never substituted
  for it.

---

## 7. Pre-specified diagnostic controls for the three candidate explanations

**Framing, stated honestly before any control is described**: (A), (B), (C) and the null
explanation (D) are not a clean, mutually exclusive, fully-identified partition. The controls
below have genuinely unequal power — one is a reasonably sharp test, one is a real but only
moderately powered structural check, one is a weak indirect proxy that this document does not
pretend is more than that, and correctly attributing a real gap to exactly one mechanism is not
promised by any of them. §7.5 states this explicitly rather than after the fact.

### 7.1 Against (D), the null/estimator-artifact explanation — DVOL triangulation (moderate-to-good power)

**This is what §6's bias-correction machinery is already built to rule out**, plus one
independent triangulation: DVOL is itself a real, continuously observed **time series** — one
can ask what `gjr_hurst` returns when run on `log(DVOL_t²)` (DVOL is quoted as an annualized vol
level; squared and logged, it is on the same footing as `log RV_t`) over the same trailing
750-day windows as §4.3. **`Ĥ_{DVOL}(t)`** is a third read: DVOL is a `Q`-measure quantity (an
implied-vol index) but it is observed and estimated exactly like a `P`-measure realized-vol
series — if `Ĥ_{DVOL}(t)` sits close to `Ĥ_P(t)` while the skew-regression `Ĥ_Q(t)` is the
outlier, that is evidence the skew-regression estimator specifically (not "the `Q`-side" in
general) carries the anomaly, favoring (D). If `Ĥ_{DVOL}(t)` instead tracks `Ĥ_Q(t)`, that
undercuts (D) and favors a genuine `Q`-side phenomenon (some combination of A/B/C). Reported for
every admissible date, attribution-only, cannot itself upgrade §9's verdict but is **mandatory
supporting evidence for a CONFIRMING verdict** (§9.1).

### 7.2 Against/for (B), latent regime-switching Hurst — rolling physical-side regime-structure test (real, moderate-to-good power)

If `H` is genuinely a latent regime variable under `P` (mechanism B), the **rolling** physical
estimate `Ĥ_P(t)` (computed on rolling, not just the admissible-date-anchored, 750-day windows
across the *entire* 2019–2026 physical series — a much longer, denser series than the panel's own
~64 candidate dates) should show excess dispersion/clustering beyond what pure estimation noise
produces. **Frozen test**: fit a synthetic single-`H` (constant, no regime) matched-noise null via
Monte Carlo (same rolling-window machinery, ground-truth `H` fixed at the real data's own overall
median `Ĥ_P`), giving an expected noise floor for the *variance* and *lag-1 autocorrelation* of
rolling `Ĥ_P(t)`. Compare the real rolling series' measured variance/autocorrelation against that
floor (two-sided, `95%` band from `2000` synthetic replications). **Positive signature for (B)**:
real excess dispersion **and** `Gap_corr(t)` (§6.2) correlates with which physical regime is
realized at `t` (e.g. larger gaps when the trailing window sits in a lower-`Ĥ_P` regime) —
`Spearman ρ(Gap_corr(t), Ĥ_P(t))`, reported with its own bootstrap CI, sign and magnitude
predicted (loosely) by §0(B)'s regime-mixture mechanism: options pricing in a probability-weighted
average `H` should push `Ĥ_Q` toward the *other* regime specifically when the physical window is
sitting in one regime, i.e. a **negative** correlation between `Ĥ_P(t)` and `Gap_corr(t)`.

### 7.3 Against/for (A), a genuinely separate vol-of-vol driver — joint skew/curvature consistency check (weak-to-moderate power, explicitly limited)

A single-factor rough-vol model (one `H`, one vol-of-vol `ν`) constrains **both** the ATM skew
term structure (§3.4) **and** the ATM smile *curvature* term structure (the second derivative of
`IV(k)` in `k`, fit as an additional quadratic term `c_2 k_i^2` in §3.3's cross-sectional
regression at each `(t,τ)`, at no extra data cost) to be consistent with the same `(H,ν)` pair.
**Frozen diagnostic**: fit `(H,ν)` separately from the skew-only term structure (§3.4, as
already specified) and, independently, from the curvature term structure (an analogous
log-curvature-vs-log-maturity regression, same tenor set, same admissibility logic as `G-IV`
applied to the curvature series). Compare the two independently-fitted `H` values,
`Ĥ_Q^{skew}(t)` vs. `Ĥ_Q^{curv}(t)`, per admissible date. **Suggestive-only signature for (A)**:
the two disagree by more than the synthetic single-factor model's own §5.1 recovery noise (i.e.
a single-factor model, run through the identical pipeline on synthetic data, would still show
*some* skew/curvature disagreement from finite-sample noise — the comparison is against *that*
noise floor, not against zero). **Explicitly acknowledged limit**: this is at best suggestive.
Rough-vol models are already known (`attempt1.md` §8(a)'s own cited literature) to have real
identification difficulties even within a single factor; a skew/curvature disagreement is
consistent with a second driver but is equally consistent with plain estimation noise in a
higher-order (curvature) moment that is intrinsically noisier than a first-order (skew) one, and
this design has no independent way to separate those two readings. No BTC-specific
"vol-of-vol index" analogous to VVIX was confirmed available in stage 1 (not checked there) and
none is added here — this control uses only what stage 1 already confirmed exists.

### 7.4 Against/for (C), an SDE well-posedness failure — boundary-proximity proxy (explicitly near-powerless; included for honesty, not for identifying power)

`attempt1.md` §6.3 is explicit that mechanism (C), if it operates, manifests through
excursion-selection randomness near the model's zero-set boundary (Corollary B′,
`notes/problem6_volterra_pathwise/attempt1.md`) — a mechanism with no clean, direct empirical
fingerprint in observable market data that this design can construct. **The one weak, indirect
proxy offered**: flag the trailing-750-day windows (§4.3) whose realized daily variance spends an
above-median fraction of days in the bottom `5%` of its own trailing empirical distribution (an
approximate real-market analogue of "time spent near the zero-vol boundary"), and report whether
`Gap_corr(t)` is systematically larger at those dates versus the rest of the panel (a simple
two-sample comparison, Mann–Whitney, reported not gated). **Stated plainly: this cannot confirm
or refute (C).** A positive finding here is equally consistent with (B) (BTC's low-vol and
high-vol periods are themselves plausible latent-regime candidates, so a boundary-proximity
correlation and a regime-structure correlation are not separable by this design), and a null
finding does not rule out a boundary mechanism too subtle for a `5%`-tail proxy to catch. This
control is included specifically so that (C) is not silently dropped from the diagnostic set,
not because it is expected to move any verdict.

### 7.5 What this design honestly cannot do

* **(A) vs (B) vs (C) is not a clean partition.** A real regime-mixture in physical `H` (B) could
  simultaneously correlate with boundary-proximity (C's proxy, §7.4) and with a curvature/skew
  disagreement (A's proxy, §7.3) if, for instance, BTC's low-volatility regime is *also* the
  regime where the physical series spends more time near-zero — these three controls are not
  statistically independent of one another and a positive read on more than one does not mean
  more than one mechanism is really operating.
* **§7.3 and §7.4 are not designed to reach a confident attribution on their own** — at best they
  can be read as "the data leans toward A/B/C being plausible" or "no support for A/B/C beyond
  noise," never as "A/B/C is confirmed" or "(specific mechanism) is refuted." §9's decision rule
  (below) does not let any of §7.2–§7.4 upgrade a verdict from AMBIGUOUS to CONFIRMING —
  only §6's primary bias-corrected gap statistic, plus §7.1's DVOL triangulation as a required
  supporting check, can do that.
* **This design cannot distinguish "no real gap" (Theorem 1/2 correctly predict equality, both
  sides just have correlated noise that happens to net to a small `T_corr`) from "a real gap that
  this floor (§6.3) happens not to clear."** A REFUTING or AMBIGUOUS verdict is a statement about
  what this specific test found, at this specific power, not a claim that no gap could exist at a
  smaller magnitude or on a different instrument/window.

---

## 8. What is computed, end to end (summary of §§3–7 as one pipeline)

```
for each candidate as-of date t (§2.4, ~64 dates):
    fetch/confirm option instruments at 5 tenors (§3.1); invert IV (§3.2)
    fit skew psi_hat(t,tau) and curvature (§3.3, §7.3); fit Hhat_Q(t) (§3.4); apply G-IV (§3.5)
    compute Hhat_P(t) on trailing 750d Binance RV (§4.2-4.3); apply G-PHYS
    compute Hhat_DVOL(t) on trailing 750d DVOL (§7.1); compute forward-window Hhat_P^fwd(t) (§4.4)
doubly-admissible panel := dates passing both G-IV and G-PHYS
Gap_raw(t) := Hhat_Q(t) - Hhat_P(t) on the doubly-admissible panel
Gap_corr(t) := bias-corrected via V-IV / V-P (S5.1/5.2)
T_corr := block-bootstrap mean of Gap_corr  (PRIMARY, S6)
S7.1-7.4 diagnostic controls computed on the same panel
```

---

## 9. Decision rule (fixed now, before any real number of any kind exists)

### 9.1 CONFIRMING — a real, non-artifactual P/Q roughness gap — **all** of

1. **Primary**: `T_corr`'s 95% block-bootstrap CI excludes `0`, **and** `|T_corr| ≥ floor` (§6.3,
   §6.4).
2. **Companion checks agree in sign and are not contradicted**: `T_raw`'s CI also excludes `0`
   (the raw, non-bias-corrected gap is not manufactured purely by the correction step), and the
   secondary median statistic (§6.2) has the same sign as `T_corr`.
3. **§7.1's DVOL triangulation supports a genuine `Q`-side (or a genuinely distinguishable
   physical-side) phenomenon** — `Ĥ_{DVOL}(t)` does **not** sit indistinguishably close to
   `Ĥ_P(t)` while `Ĥ_Q(t)` is the outlier (which would instead point to (D), §7.1).
4. `V-DVOL` (§5.3) passes its stated criterion — the inversion pipeline is independently
   validated, not merely self-consistent.
5. `≥ 20` doubly-admissible as-of dates survive `G-IV`/`G-PHYS` (roughly a third of the ~64
   candidates) — a floor chosen now, before the real attrition is known, so that a CONFIRMING
   verdict cannot rest on a handful of dates.

A CONFIRMING verdict **does not by itself say which of (A)/(B)/(C) is responsible** — §7.2–§7.4's
reads are reported alongside it as the best available (and honestly limited, §7.5) attribution
evidence, never as an additional requirement for CONFIRMING itself.

### 9.2 REFUTING — no real gap beyond estimator artifact — **any** of

1. `|T_corr| < floor` (the bias-corrected gap does not clear the pre-registered floor at all), OR
2. `T_corr`'s 95% CI includes `0` while `T_raw`'s CI does not — i.e. the entire raw gap is
   attributable to the two sides' own independently-measured estimator biases (the textbook
   signature of explanation (D)), OR
3. §7.1's triangulation shows `Ĥ_{DVOL}(t)` statistically indistinguishable from `Ĥ_P(t)`
   (paired bootstrap CI for their mean difference includes `0`) while `Ĥ_Q(t)` remains the
   outlier **and** `V-IV`'s synthetic validation (§5.1) shows a bias at `H*` in the same
   direction and comparable magnitude to the real-data `Ĥ_Q(t) − Ĥ_{DVOL}(t)` difference —
   strong, specific evidence the skew-regression estimator itself is the source.

A REFUTING verdict is a statement about **this instrument, this window, this pipeline** — never a
claim that refutes Theorem 1/2 (proven mathematics, out of scope of any empirical result here) or
that no BTC roughness gap could be found by a different design.

### 9.3 AMBIGUOUS

Anything else, explicitly including: `T_corr` significant but `< 20` admissible dates; `T_corr`
and `T_raw` disagreeing in sign; §7.1's DVOL triangulation itself inconclusive (neither close to
`Ĥ_P` nor tracking `Ĥ_Q` clearly); §2.2's venue-basis QC check falling below its `0.97` soft
target (disclosed, not gating, but downgrades confidence); any §7.2–§7.4 control producing a
result that contradicts another without a way to adjudicate (per §7.5's own honest limits).

### 9.4 NOT RUN

* The **entire primary test** is NOT RUN if any of `V-IV`, `V-P`, `V-DVOL`, `V-BOOT` (§5) fails
  its stated criterion — most importantly `V-DVOL`: if the from-scratch Black–Scholes inversion
  pipeline cannot be shown to track DVOL at all, no downstream skew or `Ĥ_Q` number is reported as
  a primary result, full stop, matching stage 1's own explicit mandate.
* NOT RUN also if fewer than `4` doubly-admissible dates survive at all (too few to even attempt
  a block bootstrap) — a lower floor than §9.1's `20`, marking the point below which not even an
  AMBIGUOUS read is attempted.
* §4.4's forward-realized-window arm and every §10 robustness arm are, by construction, never
  primary and can be reported as NOT RUN individually (e.g. incomplete forward windows near the
  end of the sample) without affecting the primary verdict.

### 9.5 Mandatory in every branch

* Every §7 diagnostic control is computed and reported regardless of which of 9.1–9.4 is reached
  — including on a NOT RUN outcome, to the extent the pre-flight failure allows (e.g. `V-P`'s
  synthetic physical-side validation and the rolling-regime test of §7.2 do not depend on the
  implied side at all and can still be reported even if `V-DVOL` fails and blocks the primary).
* The admissible-date attrition table (`G-IV`/`G-PHYS` pass/fail counts, and *why* each dropped
  date failed) is reported in full, the same discipline
  `problem7_statarb_realpair_preregistration.md` §9.5 requires of its own screen.
* A negative or NOT RUN result is written up with the same detail a CONFIRMING one would receive.

---

## 10. Robustness arms (reported always; cannot upgrade any verdict)

1. `Ĥ_P` estimator arm: MLE/Whittle-based Hurst estimator on the same log-RV series, as a
   cross-check on `gjr_hurst`'s own log-log-slope method.
2. Tenor set arm: drop the `1`-day tenor (shortest, likely noisiest strike-density cell per
   stage 1 §5) and re-fit Step 2 (§3.4) on the remaining four.
3. Underlying-for-inversion arm: re-run §3.2 with Binance `BTCUSDT`-perp (§2.1) as `F_t` instead
   of Deribit `BTC-PERPETUAL`, to bound the venue-basis sensitivity flagged in §2.2.
4. Trailing-window arm: `Ĥ_P(t)` at window lengths `{365, 1095}` days instead of `750`, to bound
   sensitivity to the physical-window choice.
5. Weekly, not monthly, as-of-date sampling on a single representative year (chosen by the
   calendar year with the most `G-IV`-admissible monthly dates in the primary run) — a
   higher-frequency check on whether monthly sampling itself is hiding structure, bounded in
   scope to manage the API-call budget (stage 1 §8(5)).
6. `q ≠ 2` arm for `gjr_hurst` (`q ∈ {1, 3}`), matching the estimator's own exposed parameter.
7. ETH as a full parallel panel (stage 1 §7 confirms every mechanism used above is real and
   fetchable for ETH on the identical API, no new engineering) — a second, independent instrument
   using the identical frozen pipeline, reported as an out-of-sample replication check.

---

## 11. Multiplicity and resource discipline

**Multiplicity**: exactly one primary test statistic (`T_corr`, §6.2/§6.4). Every other number in
this document — `T_raw`, the median, the HAC cross-check, all of §7's diagnostic controls, all of
§10's robustness arms — is explicitly barred from upgrading a verdict (stated at each point above,
not just here) and is reported for attribution and honesty, not as an independent test that could
itself produce a CONFIRMING or REFUTING read.

**Resources**: this repo's own recorded standing practice
(`problem7_statarb_realpair_preregistration.md` §6.5) caps concurrent simulation memory and
multiprocessing pools; the same discipline applies here — §5's synthetic Monte Carlo validations
(`V-IV`, `V-P`, `V-BOOT`) are chunked and vectorized within a modest RAM budget, never an
unbounded pool. The real-data fetch stays within stage 1's own measured-safe rate (`≤ 10` req/s,
backoff, aggressive disk caching of every confirmed instrument name — §3.1), avoiding the
1,500-call-for-6-dates scale stage 1's own probe needed, multiplied by roughly ten (64 dates,
finer strike grid for two tenors) — a real, bounded, estimable cost, not an open-ended crawl.

---

## 12. Disclosures

* **Nothing beyond stage 1's meta-existence and coverage facts has been looked at.** No IV
  number, no `Ĥ_P`, `Ĥ_Q`, or `Ĥ_{DVOL}` number, no gap of any kind exists as of this commit
  (§0).
* **The candidate `H*` used in §6.2/§6.3's bias-correction is itself data-dependent** (the panel's
  own median `Ĥ_P(t)`) — this is disclosed as a mild departure from a fully closed-form
  pre-registration (the exact floor number is not knowable until `H*` and the §5 RMSEs are
  measured), mitigated by fixing the **rule** that produces the floor now, exactly the style
  `problem7_statarb_realpair_preregistration.md` used throughout for its own gates (C2, C3: a
  *measured*, not guessed, threshold, fixed by a pre-specified calibration procedure rather than
  a number chosen by inspection of the real comparison).
* **The `0.05` absolute floor and the `R² ≥ 0.30` fit-quality gate are genuinely arbitrary
  judgment calls**, disclosed as such rather than dressed up as principled — chosen for
  conservatism and leniency respectively, both fixed before any real fit exists.
* **Explanation (A) (a genuinely separate vol-of-vol driver) is not sourced verbatim from
  `attempt1.md`** — it is this document's own extension of Theorem 2's explicitly-scoped
  single-driver hypothesis, flagged plainly in §1's table rather than over-cited.
* **This branch does not merge `attempts/problem13-pq-roughness-invariance` or
  `applications/volatility-forecasting-rough-vol`.** Both are cited by branch and exact path,
  following the precedent stage 1's own `data_feasibility.md` already set for the same theorem
  citation. If the pipeline scripts built from this pre-registration need to `import` code from
  either (e.g. reusing `gjr_hurst` directly rather than re-implementing it), that import — or the
  small, explicitly-scoped merge it would require — happens at run time, not in this commit.

---

## 13. What this can and cannot establish

* It **cannot** touch Theorem 1 or Theorem 2 (`attempt1.md` §3, §6) — proven mathematics inside a
  precisely stated model class, independent of any empirical result here.
* It **can** establish, for the first time on real BTC data with a pre-specified estimator,
  window, and bias-correction: whether a genuine, non-artifactual gap between short-maturity
  option-implied roughness and trailing physical roughness exists at the frozen effect-size floor
  — and, to the honestly-limited extent §7 allows, whether the weight of evidence leans toward
  the estimator-identification explanation (D) already flagged in `attempt1.md` §8(a), or toward
  one of the three mechanisms (A/B/C) that genuinely fall outside Theorems 1–2's scope.
* It **cannot** cleanly separate (A), (B) and (C) from one another (§7.5) — at best it can rule
  some in or out relative to each other's own noise floor, never confirm one to the exclusion of
  the others with the power this design has.
* It **cannot** generalize beyond BTC, this window (2021-04–2026-07), and this specific pipeline —
  a REFUTING or AMBIGUOUS verdict here does not close the question for ETH (§10 arm 7, reported
  but not primary), for a different window, or for a differently-specified estimator.
* **Where a REFUTING or NOT RUN would point.** If `V-DVOL` fails, the binding constraint is that
  a from-scratch Black–Scholes inversion of Deribit mark-price OHLC cannot be trusted at all on
  this exchange/instrument class, and the next step is a materially different implied-vol data
  source (a different exchange's retained historical IV field, if one exists) rather than a retry
  of the same pipeline. If `V-DVOL` passes but the primary is REFUTING via §9.2(2)/(3), the
  binding constraint is that the ~`0.2`-scale literature gap (Livieri et al.) is, on this specific
  BTC instrument and window, indistinguishable from the two sides' own already-documented
  estimator biases — pointing the next step toward a genuinely different, non-Girsanov-based
  identification strategy for `H` (e.g. a variance-swap-based or realized-vs-implied-quadratic-
  variation approach less exposed to the skew-regression's own known fragility) rather than a
  finer sweep of this same design's free parameters.

---

## 14. Reproduction

```
# not yet implemented — this section records the intended entry points, frozen now
applications/problem13_pq_bridge/fetch_deribit_options.py   # DeribitClient, reused for instrument harvesting (S3.1)
applications/problem13_pq_bridge/build_implied_panel.py     # S3: chain fetch -> BS inversion -> skew/curvature regressions  [TO BE WRITTEN]
applications/problem13_pq_bridge/build_physical_panel.py    # S4: RV construction, gjr_hurst, trailing/forward windows  [TO BE WRITTEN]
applications/problem13_pq_bridge/synthetic_validation.py    # S5: V-IV, V-P, V-BOOT  [TO BE WRITTEN, RUNS FIRST]
applications/problem13_pq_bridge/gap_test.py                # S6-S9: the primary statistic, controls, decision rule  [TO BE WRITTEN]
```

None of these scripts exists yet. Writing and running them — starting with §5's blocking
validations, never with §6-§9's primary test — is the next, separate step this document
deliberately stops short of.

---

*Frozen on commit. Any change after this commit is an amendment, dated and appended, and the
original text is not edited.*

---

## Amendment 1 — 2026-08-13, ~16:00 UTC: V-BOOT's block bootstrap replaced by V-BOOT2 (Newey-West HAC, overlap-tied bandwidth) — V-BOOT2 also FAILS; primary test remains NOT RUN

*Appended per this document's own frozen closing line immediately above ("Any change after this
commit is an amendment, dated and appended, and the original text is not edited"). Nothing above
this heading is edited by what follows. This amendment supersedes, for every purpose downstream
of this point, this document's own references to `V-BOOT` (§5.4, §6.2, §9.4, §11) with `V-BOOT2`
as defined below; `V-BOOT`'s own run and its FAIL verdict stand, unmodified, as the historical
record that motivated this amendment.*

### A0. What triggered this amendment, and the peeking discipline restated

`V-BOOT` (§5.4) was run exactly as pre-registered — a matched synthetic simulation of the whole
pipeline, a single-`H0` ground-truth process feeding both a synthetic RV series (real, genuinely
overlapping trailing-750-day `gjr_hurst` windows) and a synthetic skew term structure with
realistic serial dependence — and recorded in `results/synthetic_validation_results.json`
(`generated_utc: 2026-08-13T15:39:14Z`). It found **coverage 0.414–0.534 at every one of the five
candidate block lengths `{1,2,3,4,6}` months**, against the pre-registered `[0.85, 0.95]` target
band — FAIL at all five, `any_block_length_passes: false`. Per §5's own rule ("If any of `V-IV`,
`V-P`, `V-DVOL`, `V-BOOT` fails its stated criterion, the primary test is NOT RUN"), the primary
test (§6–§9) is, and as of this amendment remains, **NOT RUN** — recorded verbatim in that file's
own `overall_gate.primary_test_status`.

This amendment is written in direct response to that failure — unlike the original document
above, which was frozen strictly before any validation number existed (§0), this text is written
with `V-BOOT`'s own synthetic coverage numbers already known. That is disclosed plainly rather
than hidden. What remains true, and is the discipline that actually matters for this document's
integrity: **no real Deribit option price, no real BTC implied vol, no real `Ĥ_P`, `Ĥ_Q`, or
`Ĥ_DVOL` number, and no real P/Q gap of any kind has been computed at any point before or during
this amendment.** `V-BOOT`'s failure is a synthetic-only calibration fact about a proposed
*inference procedure* — it says nothing about BTC. Revising the CI-construction method in
response to that synthetic diagnostic, before any real data is touched, is exactly the use §5
itself anticipates for a failed pre-flight gate ("the failure is written up with the same detail
a positive validation would get"); the alternative paths not taken here are (a) quietly loosening
the `[0.85, 0.95]` band until something passes, and (b) declaring the whole test dead without
attempting the standard literature fix for this exact overlap shape. Neither is done. This
amendment attempts the literature fix in good faith (§A3–A5) and reports the result honestly,
whichever way it lands — and, as it turns out (§A6), it lands on FAIL too.

### A1. Root cause (diagnosis, not new — stated precisely once here)

`V-BOOT`'s failure is not a block-length tuning problem. The physical-roughness estimator's
trailing window is, by §4.3's own frozen design, 750 calendar days — at the panel's monthly
sampling (§2.4, ~30.44 days/month), that is `ceil(750/30.44) = 25` months of shared underlying
realized-variance data between the two most-overlapping adjacent as-of dates. Any two monthly
`Ĥ_P(t)` observations less than 25 months apart share real, non-trivial raw data; the ~64-month
panel therefore contains **at most `64/25 ≈ 2.5`, i.e. roughly 2–3, effectively independent
25-month blocks** — not the ~64 the raw monthly count suggests. A block bootstrap resamples
*blocks* of the panel to approximate the sampling distribution of the mean; with only 2–3
effectively independent blocks to draw from, no choice of block length can make that
approximation behave like a large-`n` resampling scheme is supposed to — this is why *every*
candidate length in `{1,2,3,4,6}` months failed at essentially the same order of magnitude
(0.41–0.53): the binding constraint is the panel's information content, not the block-length
knob.

### A2. Scope — what this amendment does and does not touch

**Untouched, in full:** §§1–4 (the theorem under test, data sources, the implied-roughness
estimator §3, the physical-roughness estimator §4 including the 750-day trailing window itself),
§6.1 (what counts as a real gap), §6.2's `Gap_raw`/`Gap_corr` *definitions*, §6.3 (the effect-size
floor rule), §7 (diagnostic controls), §9.1–§9.3's CONFIRMING/REFUTING/AMBIGUOUS logical
structure, §10 (robustness arms), §11's multiplicity discipline (still exactly one primary
statistic), §12–§13. In particular: **this amendment does not shrink the panel, shorten the
750-day physical window, or change the monthly sampling frequency** — the task that produced this
amendment was explicit that none of that is in scope, and nothing here does it.

**Amended:** only the *method by which the gap statistic's sampling uncertainty is quantified* —
§5.4's `V-BOOT` gate (replaced by `V-BOOT2`, §A5 below) and §6.2/§6.4's CI-construction step for
`T_raw`/`T_corr` (block bootstrap → Newey-West HAC, §A3–A4, held in reserve per §A7 since V-BOOT2
itself fails). The point-estimate definitions themselves (`Gap_raw(t)`, `Gap_corr(t)`, and their
sample means) are unchanged; only how the interval around the mean would be built changes.

### A3. The replacement estimator (exact, cited)

**Newey & West (1987) Bartlett-kernel HAC (heteroskedasticity-and-autocorrelation-consistent)
long-run-variance estimator**, applied to the (bias-corrected or raw) gap series' sample mean, in
place of the block bootstrap.

Given a demeaned series `e_t = Gap(t) - mean(Gap)`, `t=1..n`:

```
gamma_0   := (1/n) * sum_t e_t^2
gamma_j   := (1/n) * sum_{t=j+1}^n e_t * e_{t-j}          (j = 1..L)
S_hat     := gamma_0 + 2 * sum_{j=1}^L  w_j * gamma_j,     w_j := 1 - j/(L+1)
Var(mean) := S_hat / n
```

(Newey & West 1987, *Econometrica* 55(3), 703–708, eqs. 2.4–2.5.) A two-sided CI for the mean is
then `mean ± z * sqrt(Var(mean))`.

**Why Newey–West's tapered (Bartlett) kernel and not the raw Hansen & Hodrick (1980) rectangular
kernel**, even though the *truncation length* itself (§A4) is chosen by Hansen–Hodrick's own
logic: Hansen & Hodrick (1980, *Journal of Political Economy* 88(5), 829–853) established the
template for exactly this problem shape — overlapping-horizon return regressions whose induced
error series is, by construction, MA(`q`−1) where `q` is the overlap length — and truncate their
variance estimator's lag sum at exactly `q`−1 with **equal (rectangular) weights**. That
rectangular-kernel estimator is well known not to guarantee a positive-semi-definite variance
estimate in finite samples; Newey & West (1987) introduce the linear (Bartlett) taper
specifically to guarantee `S_hat ≥ 0` for *any* sample — their own stated motivation. That
guarantee is not a minor refinement here: the chosen truncation lag (`L=24`, §A4) is 24/64 = 37.5%
of the panel length, deep in the regime where an untapered estimator is most exposed to a
non-positive-semi-definite (i.e. nonsensical) variance estimate. Newey–West's kernel is used;
Hansen–Hodrick's *truncation logic* is used to fix the bandwidth (§A4) — the two papers are
combined for the reason each is individually strongest at.

### A4. The bandwidth/lag-truncation rule (fixed here, before any coverage number in this
amendment's own new validation existed)

```
L := ceil(750 / 30.44) - 1 = 25 - 1 = 24   (months)
```

Tied directly to §4.3's own frozen 750-day trailing-window length at §2.4's own frozen monthly
sampling rate — i.e. to a **known, mechanical fact about this pipeline's design**, not to a
generic HAC growth-rate rule (e.g. Newey & West's own `floor(4*(T/100)^(2/9))`) and not
(primarily) to a rule estimated from the gap series itself. This mirrors Hansen & Hodrick's own
reasoning precisely: their truncation lag is fixed by the *known* overlap horizon of their return
regression, not estimated, because the overlap horizon is a design fact, not a nuisance
parameter. The analogous design fact here is the physical estimator's trailing-window length,
frozen since §4.3 and unrelated to anything this amendment introduces.

**Reported secondary, non-primary, cannot override A4's fixed rule** (matching this whole
document's own primary/secondary convention, §6.2/§11): the Andrews (1991) AR(1) plug-in
automatic bandwidth for a Bartlett kernel (restated for the scalar case in Newey & West 1994,
*Review of Economic Studies* 61(4), 631–653) — `L_Andrews := round(1.1447 * (alpha_hat(1) * n)^(1/3))`,
`alpha_hat(1) := 4*rho_hat^2 / [(1-rho_hat)^2 * (1+rho_hat)^2]`, `rho_hat` the OLS AR(1)
coefficient of the demeaned gap series on its own lag — computed mechanically per replicate, never
chosen by inspection. This is the "stated data-driven rule applied mechanically" alternative that
was also worth attempting; both are calibrated in §A5 for a fully honest comparison, with A4's
fixed overlap-tied rule as the sole primary criterion.

### A5. `V-BOOT2` — the new synthetic validation, replacing `V-BOOT`'s role

Implemented in `applications/problem13_pq_bridge/vboot2_validation.py`; results in
`applications/problem13_pq_bridge/results/vboot2_results.json`.

**Same DGP as `V-BOOT`, reused verbatim (not re-derived, not made easier):** the physical-side
generator (`_vboot_physical_side`) and implied-side generator (`_vboot_implied_side`) are imported
directly from `synthetic_validation.py` and called unmodified — the identical single-`H0=0.15`
ground truth, the identical genuinely-overlapping trailing-750-day `gjr_hurst` windows on the
physical side, the identical persistent 6-month-moving-average "regime" proxy on the implied side,
the identical 64-month panel length. **Same coverage target as `V-BOOT`:** nominal-90% two-sided
interval, PASS band `[0.85, 0.95]` — unchanged from §5.4's own frozen band, since the replacement
must clear the *same* bar, not a relaxed one.

**What changed in the calibration loop:** instead of resampling each simulated 64-month gap panel
in contiguous blocks (`V-BOOT`), each replicate's CI is now built directly from §A3/A4's
closed-form Newey-West formula (`L=24`, primary) and, separately, from the Andrews-plug-in
bandwidth (secondary). Coverage is the fraction of replicates whose CI contains the DGP's true
mean gap (itself measured directly from `N_CALIB=300` fresh panels, exactly `V-BOOT`'s own
convention, since a single-`H0` world's true `E[Gap]` is `bias_Q(H0) - bias_P(H0) ≠ 0` in general,
not assumed zero). `OUTER_REPS=1500` (3× `V-BOOT`'s own 500) — affordable because no inner
resampling loop is needed, giving a tighter estimate of the coverage rate itself (binomial SE
≈ 0.013 at a true coverage near 0.5–0.6, versus `V-BOOT`'s own ≈0.022 at 500 reps).

### A6. Result — honest, and it is a FAIL

Run recorded 2026-08-13T15:59:42Z, `applications/problem13_pq_bridge/results/vboot2_results.json`,
`elapsed_seconds: 493.7`, `master_seed: 20260813` (same seed convention as `synthetic_validation.py`,
disjoint RNG-stream offsets).

* `true_mean_gap_this_DGP = 0.0028476` (`V-BOOT`'s own independent run measured `0.0022395` —
  same order of magnitude, different RNG stream and rep count; consistent, sanity-check passes).
* **Primary (Newey-West, `L=24`, overlap-tied fixed bandwidth): coverage = `0.6187`** (1500 outer
  reps), target `[0.85, 0.95]` — **FAIL**. Mean CI width `0.0265`.
* **Secondary (Andrews 1991 AR(1) plug-in bandwidth, data-driven): coverage = `0.5160`** — also
  **FAIL**, and worse than the primary fixed rule. Mean bandwidth actually selected by the plug-in
  was only `3.1` months (range `1`–`11`) — far short of the mechanically-known `24`-month overlap,
  because Andrews' AR(1) plug-in fits its own persistence estimate from the same noisy 64-point
  gap panel it is trying to correct for, and at this sample size that estimate is itself too
  unstable to recover anything close to the true overlap-induced dependence length. This is a
  genuinely informative negative result in its own right: it is direct evidence *against* using a
  data-driven bandwidth rule in this exact regime, and *for* the decision (§A4) to fix the
  bandwidth from the known mechanical overlap instead of estimating it — the fixed rule at least
  outperforms the data-driven one (`0.6187` vs `0.5160`), even though neither clears the bar.
* Both numbers are a real improvement over `V-BOOT`'s own worst-performing block lengths
  (`0.41`–`0.45` at 1–2 months) but land in the same failing region as `V-BOOT`'s
  best-performing one (`0.534` at 6 months) — i.e. switching the entire *method family*, from
  resampling to closed-form asymptotic HAC theory, moved the needle only modestly and not
  anywhere near the `[0.85, 0.95]` target.

**Verdict: `V-BOOT2` FAILS its stated criterion**, at both the primary overlap-tied bandwidth and
the secondary data-driven cross-check.

### A7. Consequence for the decision rule (§9.4's `V-BOOT` reference superseded by `V-BOOT2`, still failing)

Per §5's own rule, now read with `V-BOOT2` substituted for `V-BOOT` (§A0 of this amendment), the
primary test (§6–§9) **remains NOT RUN**. This is a materially stronger negative finding than
`V-BOOT`'s failure alone: two structurally different CI-construction philosophies — resampling
(block bootstrap, `V-BOOT`) and closed-form asymptotic HAC theory tied to the exact known overlap
(Newey-West/Hansen-Hodrick, `V-BOOT2`) — now **both independently fail** to achieve nominal
coverage on the same overlap structure, at comparable magnitude (`0.41`–`0.53` vs `0.52`–`0.62`).
That convergence is itself evidence for §A1's diagnosis (a genuine information-content limit, not
a method artifact): it is no longer plausible that a *different* inference technique within this
same broad family — resampling or closed-form long-run-variance — would rescue this panel at its
current design. Sections §3–§4 (the estimators and the physical window itself) remain fully valid
and untouched (§A2) — what this means is that *this specific panel, at this specific resolution
(750-day physical window, 64-month panel, monthly sampling), cannot support a calibrated
confidence interval for the gap statistic's mean by either method attempted so far (`V-BOOT`,
`V-BOOT2`).*

Since `V-BOOT2` fails, §6.4's CI-construction step is **not** unblocked by this amendment; it
remains specified only in the abstract (§A3, for the record, in case a future amendment finds a
way to make it clear its own bar) and is not usable on real data until some *further* amendment
either (a) finds and validates a different inference method that does clear `[0.85, 0.95]` on
this exact overlap structure, or (b) changes the panel design itself (out of scope for this
amendment, §A2) in a way a subsequent, separately-dated amendment would have to justify on its
own terms.

**Genuinely different next steps, NOT attempted by this amendment and explicitly out of its
scope:**

1. A coarser panel with materially less window overlap (e.g. quarterly or semi-annual sampling,
   trading panel length for effectively-independent-block count) — this would touch §2.4's frozen
   sampling frequency, which this amendment was explicitly not permitted to change.
2. **Fixed-`b` asymptotics** (Kiefer & Vogelsang 2005, *Econometric Theory* 21(6), 1130–1164),
   which replace the standard Gaussian/chi-squared HAC reference distribution with one calibrated
   to the bandwidth-to-sample-size ratio `b = L/n` itself, and are specifically designed for the
   regime where `b` is non-negligible — exactly this panel's regime (`b = 24/64 = 0.375`). This is
   a real, literature-standard candidate for a future amendment; it was not attempted here because
   it was not the tool this amendment's own instructions named, and because it changes the
   *reference distribution* for the significance test (§6.4) in a way that itself deserves its own
   pre-registered, dated treatment rather than being folded silently into this one.
3. Accepting that this window/panel design cannot support inference on the primary gap statistic
   at all under either method tried, and that the P/Q roughness-gap question for BTC on this
   instrument needs either a fundamentally shorter physical-side estimation window (which would
   itself need its own synthetic re-validation of `gjr_hurst`'s bias/RMSE at that shorter window,
   since §5.2's `V-P` was only validated at 750 days) or a non-overlapping panel design from the
   start.

None of these is decided by this amendment. This amendment's own scope ends at: attempt the
standard literature fix in good faith, calibrate it honestly on the real overlap structure, and
report the result — done, and the result is FAIL.

### A8. Reproduction (addendum to §14)

```
applications/problem13_pq_bridge/vboot2_validation.py   # this amendment: V-BOOT2, Newey-West HAC
                                                          # coverage calibration, overlap-tied
                                                          # bandwidth (A3-A5); results ->
                                                          # applications/problem13_pq_bridge/results/vboot2_results.json
```

---

*This amendment frozen on its own commit. Any further change is a subsequent, separately dated
amendment, appended below this one — neither this amendment nor the original text above it is
edited by a future one.*
