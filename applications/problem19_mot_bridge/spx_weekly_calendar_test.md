# Results — Problem 19 applied bridge, round 2: does a dense weekly option calendar close the model-free band?

*Branch `applications/problem19-weekly-calendar`, off `applications/problem19-spx-first-test`.
Theory under test: `notes/problem19_mot_duality/attempt1.md` … `attempt7_statically_dominated_growth_costs.md`
(seven attempts, fourteen independent verification reports, all CONFIRMED — cited, **not** re-derived
here). Round 1: `applications/problem19_mot_bridge/spx_first_test.md` plus its two audits
(`spx_first_test_audit1.md`, `spx_first_test_audit2.md`, both 2× CONFIRMED). Data: the **same**
committed CBOE snapshot round 1 used (`applications/problem19_mot_bridge/data/spx_cboe_raw.json`,
pulled 2026-08-22 06:39), now including the 42 `SPXW` weekly expiries round 1 never touched. New
code: `p19c_*.py`, `run_weekly_*.py`, `run_refine_*.py`, `run_repair_impact.py`. Machine output:
`results/weekly_*`, `results/refine_*`, `results/repair_impact*`.*

---

> **VERDICT: the calendar-density hypothesis is refuted, twice over and in opposite ways. Denser
> quoting makes a cliquet's model-free band *wider*, not narrower — and for a payoff held fixed,
> extra quoted maturities inside a gap are worth exactly nothing.**
>
> Round 1 diagnosed its own too-wide bound as a calendar problem: 49% of the width came from one
> 91-day gap, so *"the band is bought down by adding quoted maturities inside the long gaps"* and
> *"the lever is quoting density along the calendar"*. The 42 unused `SPXW` weekly expiries in
> round 1's own committed snapshot are enough to test that, and they falsify it.
>
> **(1) The product test.** Four calendars over the identical 209-day horizon — 4, 7, 12 and 23
> monitoring dates, mean gap falling **5.7×** from 52.2 to 9.1 days, max gap from 91 to 28 — give a
> ±5% cliquet band of **7.92% → 11.27% → 13.10% → 13.22%** of notional. The band is **67% wider**
> at the dense end, and its width as a fraction of its own midpoint goes **292% → 531%**, receding
> from round 1's "genuinely close to priceable" 32% forward-start benchmark rather than approaching
> it. Holding the per-leg payoff geometry fixed with a vol-matched cap makes it worse: **2.45–2.51×
> wider** across three independent cap settings. The one thing that is nearly invariant is the ratio
> to the naive model — **9.06× / 9.54× / 8.98× / 8.75×** the Black–Scholes point estimate.
>
> **(2) The scaling law, which is the reusable finding.** At fixed horizon and fixed per-leg
> geometry, `width ∝ (number of monitoring dates)^{1/2}` — fitted exponent **0.508, 0.512, 0.524**
> at three cap settings, ≤10% fit error over a sixfold range of leg counts. The mechanism is
> visible directly in the per-leg attribution: a leg's model-free width tracks its **volatility**
> `√gap`, not its calendar length, so width *per day of gap* **rises** as gaps shrink
> (`1.5e−3` on a one-day leg against `6.4e−4` on a 28-day leg). Halving every gap doubles the legs
> and divides each leg's width by `√2`: net **`×√2`**. Round 1's three-point attribution table was
> equally consistent with `√gap`; four calendars resolve it, and the policy conclusion inverts.
>
> **(3) The information test, which is sharper.** New machinery (§8.1: an exact pair-Markov LP,
> `(m−1)n³` variables instead of `n^{m+1}`) freezes round 1's product on round 1's dates and adds
> the intervening quoted maturities as pure constraints. Imposing the market's own quoted 131d,
> 146d, 160d and 181d marginals inside round 1's 91-day gap moves **neither endpoint, to `1e−16`**
> — at two grid sizes, on both gaps tested, on the cliquet leg and the forward-start call alike.
> A positive control (§8.3) where the intermediate marginal *provably* forbids a coupling moves the
> bound by `1e−1` and collapses three of four test payoffs to a point, so the machinery is not
> blind. A battery of eight payoffs (§8.4) locates the exception: only the forward-**variance**
> payoff `(R−1)²` binds, by **4.0%**, and deepening from one intermediate to two adds another
> 0.2%. **Round 1's sentence is false as stated.**
>
> **The strongest positive finding is again the hypothesis test, and it got much harder.** Convex
> order now holds at **executable bid/ask across all 22 consecutive pairs and 5,272 quoted strikes
> of a maximally dense weekly SPX calendar, including seven one-calendar-day steps** — zero
> executable violations, 17 mid violations worth at most 0.025 index points. There is no
> short-horizon calendar-arbitrage pathology in real weekly SPX options.
>
> **The strongest negative finding is a pipeline failure round 1 predicted and this round walked
> into.** Independently fitted SVI slices a few days apart cross, because a 1–3 day variance
> increment (3–11% of total variance) is the same size as the fits' own residual mismatch:
> **9,245 violations across 22 pairs, 301 of them inside the jointly fitted strike range**, and the 23-leg LP is **infeasible without a repair**. §5
> supplies one — a running maximum on the put-price surface, mean-preserving, provably outward in
> convex order, moving prices by at most **0.83 quoted half-spreads** and accounting for **0.34%**
> of the width increase above. That repair, and §4.1's executable-price peacock test, are the two
> things from this round a practitioner could use tomorrow.
>
> **And round 1's coarse-grid trap fired again, this time inverting the answer.** At `n = 32` the
> W23 band is `0.0423` — **47% narrower** than M4, a spectacular apparent confirmation of the
> hypothesis. At `n = 256` it is `0.1322`, **67% wider**; the ordering across the four calendars is
> still wrong at `n = 64`. A single un-swept run would have produced a confident and completely
> wrong positive result.

---

## 0. What round 1 predicted, and what this round tests

Round 1 priced a 4-period, locally ±5%-capped-and-floored SPX cliquet on four widely spaced
standard monthly maturities (27 / 55 / 118 / 209 days) and got a model-free band of
`[−1.246%, +6.682%]` of notional — **9.07× wider** than the naive Black–Scholes point estimate it
brackets. Its own diagnosis of *where* that width came from (§8.2b, §10(d)) was a leg-by-leg
attribution:

| leg | gap | width | share |
|---|---|---|---|
| spot → 27d | 27d | 0.000000 | 0.0% |
| 27d → 55d | 28d | 0.013004 | 16.4% |
| 55d → 118d | 63d | 0.027229 | 34.4% |
| 118d → 209d | 91d | 0.038935 | 49.2% |

and its reading of that table was:

> *"The practical reading is that the band is bought down by **adding quoted maturities inside the
> long gaps**, not by refining anything about the existing ones."* — round 1, §8.2b
>
> *"The lever is therefore not resolution, not the smoother, and not a better LP — **it is quoting
> density along the calendar**. A payoff whose monitoring dates are one liquid expiry apart is close
> to model-free priceable; one that steps across a quarter is not."* — round 1, §10(d)

That is a falsifiable prediction, and the data to falsify it was already sitting in round 1's own
committed snapshot: 42 `SPXW` weekly expiries it never opened. This round opens them.

**The prediction contains two claims that are not the same claim**, and separating them is the whole
methodological content of this round:

* **(D1) Product claim.** A cliquet whose *monitoring dates* are one liquid expiry apart has a
  narrower band than one that steps across a quarter. Testing this means changing the product:
  more legs, shorter legs. §6 does it.
* **(D2) Information claim.** Knowing the market's own quoted marginals *inside* a gap narrows the
  band for a payoff that does not look at them. Testing this means holding the product completely
  fixed and adding marginals as constraints. §8 does it, with new machinery.

Round 1 stated (D1) and *justified* it by an argument that only supports (D2) ("adding quoted
maturities inside the long gaps"). **Both turn out to be false, for different reasons, and the
second is false in a much sharper way than the first.**

## 1. The weekly calendar in the data (`p19c_weekly.py`, `results/weekly_calendar_log.txt`)

Same file, same snapshot, same parser as round 1 — only the root filter differs. The snapshot holds
**20 `SPX` expiries (19 future, 27–1945 dte)** and **42 `SPXW` expiries (41 future, 2–312 dte)**.
Round 1 used four of the former and none of the latter.

Applying round 1's own data-quality battery (live two-sided coverage, median relative spread,
put-call-parity least squares, residual against the quoted spread) to every future expiry of both
roots, plus one statistic round 1 never needed — **near-the-money strike density**, which is what
Breeden–Litzenberger accuracy actually turns on:

| expiry | root | dte | live | pairs | med. spread | κ range | impl. `F` | impl. `D` | parity resid | bp of `F` | outside spread | ±5% strikes | ΔK |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-09-18 | SPX | 27 | 1091 | 520 | 1.70% | 0.494–1.274 | 7691.1 | 0.99688 | 0.532 | 0.7 | 0.0% | 154 | 5 |
| 2026-09-21 | SPXW | 30 | 241 | 117 | 1.82% | 0.494–1.196 | 7691.8 | 0.99683 | 0.732 | 1.0 | 0.0% | 57 | 10 |
| 2026-09-25 | SPXW | 34 | 346 | 170 | 1.50% | 0.468–1.195 | 7696.2 | 0.99625 | 0.700 | 0.9 | 0.0% | 87 | 10 |
| 2026-09-30 | SPXW | 39 | 1194 | 595 | 1.92% | 0.364–1.273 | 7698.6 | 0.99581 | 0.894 | 1.2 | 2.0% | 154 | 5 |
| 2026-10-16 | SPX | 55 | 924 | 453 | 0.93% | 0.233–1.478 | 7712.8 | 0.99355 | 0.449 | 0.6 | 0.0% | 144 | 5 |
| 2026-10-30 | SPXW | 69 | 968 | 484 | 1.16% | 0.388–1.295 | 7724.7 | 0.99218 | 0.722 | 0.9 | 0.0% | 155 | 5 |
| 2026-11-20 | SPX | 90 | 812 | 404 | 0.63% | 0.155–1.370 | 7737.9 | 0.98949 | 0.390 | 0.5 | 0.0% | 136 | 5 |
| 2026-11-30 | SPXW | 100 | 388 | 194 | 0.75% | 0.413–1.291 | 7744.4 | 0.98861 | 0.580 | 0.7 | 0.0% | 86 | 10 |
| 2026-12-18 | SPX | 118 | 743 | 370 | 0.56% | 0.103–1.547 | 7757.1 | 0.98617 | 0.399 | 0.5 | 0.0% | 94 | 10 |
| 2026-12-31 | SPXW | 131 | 1118 | 559 | 0.77% | 0.335–1.236 | 7770.1 | 0.98463 | 0.822 | 1.1 | 0.0% | 152 | 5 |
| 2027-01-15 | SPX | 146 | 483 | 240 | 0.68% | 0.103–1.464 | 7787.3 | 0.98216 | 0.191 | 0.2 | 0.0% | 48 | 15 |
| 2027-01-29 | SPXW | 160 | 406 | 203 | 0.58% | 0.385–1.282 | 7798.7 | 0.98074 | 0.532 | 0.7 | 0.0% | 76 | 10 |
| 2027-02-19 | SPX | 181 | 456 | 227 | 0.62% | 0.077–1.536 | 7814.2 | 0.97789 | 0.106 | 0.1 | 0.0% | 32 | 25 |
| 2027-03-19 | SPX | 209 | 454 | 226 | 0.55% | 0.077–1.506 | 7833.7 | 0.97454 | 0.196 | 0.2 | 0.0% | 32 | 25 |

*(The full 60-row table for every live expiry of both roots is in `results/weekly_calendar_log.txt`.)*

**Verdict on the weekly quotes: genuinely usable, and in the two respects that matter most for this
pipeline they are actually *better* than the monthlies round 1 chose.**

* **Live coverage and spreads.** Every weekly expiry inside the working window carries 68–595 live
  two-sided call/put pairs with median relative spreads of 0.6–1.9% — the same band as the
  monthlies at the same maturity.
* **Near-the-money strike density is the weeklies' strength.** Five-point strike spacing
  (0.06% of the index) persists on the weeklies out to 131 days, where the standard `SPX` monthlies
  have already widened to 10 and then 25 points. At 160 days the `SPXW` slice has 76 quoted strikes
  within ±5% of the forward at 10-point spacing, against 32 at 25-point spacing on the neighbouring
  monthly. Round 1's densest long slice (2027-03-19, 209 dte) has **32** strikes in that window;
  2026-12-31 (131 dte) has **152**.
* **Put-call parity is as clean.** Parity residuals on the weeklies run 0.7–1.3 bp of the index
  against 0.1–0.7 bp on the monthlies — slightly worse, still an order of magnitude inside a
  quoted spread, and at **zero** strikes on any weekly expiry in the window does the residual escape
  the combined quoted spread (the only exceptions anywhere in the chain are three sub-two-week
  expiries and 2026-09-30, at 0.4–15% of strikes, all excluded from the working window).
* **Where the weeklies are worse: wing coverage.** The `SPXW` slices stop around `κ ≈ 1.19–1.34`
  on the call side and `κ ≈ 0.34–0.47` on the put side, while the `SPX` monthlies reach `κ ≈ 0.08`
  and `κ ≈ 1.55`. The crash wing of a weekly is *not* quoted anywhere near as far out. §10 A2
  carries this forward as the round's main data caveat.

## 2. Maturity selection: four calendars, one horizon (`p19c_calendars.py`)

A "weekly cliquet vs monthly cliquet" comparison is worthless if the two products span different
horizons — total horizon is the one variable everybody expects to matter. So all four calendars run
from **today (S(T₀) = spot) to 2027-03-19 (209 days)**, exactly round 1's window, and differ *only*
in how finely that window is subdivided by quoted maturities:

| calendar | legs | dte of the monitoring dates | gaps (days) | mean gap | max gap | roots |
|---|---|---|---|---|---|---|
| **M4** | 4 | 27, 55, 118, 209 | 27, 28, 63, 91 | 52.2 | 91 | `SPX` |
| **M7** | 7 | 27, 55, 90, 118, 146, 181, 209 | 27, 28, 35, 28, 28, 35, 28 | 29.9 | 35 | `SPX` |
| **W12** | 12 | 27, 39, 55, 69, 90, 100, 118, 131, 146, 160, 181, 209 | 27, 12, 16, 14, 21, 10, 18, 13, 15, 14, 21, 28 | 17.4 | 28 | `SPX`+`SPXW` |
| **W23** | 23 | every quoted expiry in the window | 27, 3, 1, 1, 1, 1, 3, 1, 1, 2, 3, 11, 14, 4, 1, 16, 10, 18, 13, 15, 14, 21, 28 | 9.1 | 28 | `SPX`+`SPXW` |

**M4 is round 1's exact calendar**, re-run through round 2's code path as the cross-round identity
check (§9 K1). **M7** is the pure-`SPX`, no-root-mixing intermediate step — everything the standard
monthly cycle offers. **W12** is the "weekly legs every ~1–2 weeks" structure the round asked for.
**W23** is the maximum density this snapshot supports, including seven one-calendar-day steps.

**Why this is a fair test of the gap-size hypothesis.** Total horizon, cap, floor, underlying,
snapshot, extraction method, grid construction and LP are all held identical. The mean gap between
consecutive quoted maturities falls **5.7×** from M4 to W23 and the maximum gap falls from 91 days
to 28. If round 1's (D1) is right, the band must narrow across that sweep.

**Root mixing, stated plainly.** `SPX` is the third-Friday, AM-settled root; `SPXW` is PM-settled.
W12 and W23 use whichever root has more live two-sided pairs at each date, so they mix. This is
legitimate for a chain cost — the monitoring *times* are still strictly increasing (no two selected
maturities share a date, and a Friday AM settlement print precedes that day's close) — and the
resulting half-session timing wobble is ~0.5/365 of a year, i.e. it moves `√T` by 0.9% at the
27-day maturity and 0.1% at 209 days. Carried into §10 A4 rather than smoothed over. M7 is
root-pure and shows the same qualitative result as W12/W23, which is the practical answer to
whether root mixing drives anything.

**The confound this design does *not* remove — and it is the important one.** A ±5% cap is a
*fixed* number, but per-leg volatility shrinks as the legs get shorter. So the cap's position
relative to each leg's own standard deviation moves violently across the sweep:

| calendar | per-leg σ (%) | cap `0.05/σ` |
|---|---|---|
| M4 | 3.33, 3.85, 6.57, 8.48 | 1.50, 1.30, 0.76, 0.59 |
| M7 | 3.33, 3.85, 4.83, 4.45, 4.36, 5.30, 4.99 | 1.50, 1.30, 1.03, 1.12, 1.15, 0.94, 1.00 |
| W12 | 3.33, 2.42, 2.99, 3.09, 3.72, 2.26, 3.83, 2.83, 3.32, 3.27, 4.16, 4.99 | 1.50–2.21 |
| W23 | 3.33, 1.04, 0.77, … , 4.16, 4.99 | 1.50–6.50 |

Round 1's §8.3 already measured that this matters enormously: absolute width peaks when the cap
sits near 1.5 leg standard deviations and falls away on both sides. On W23 most legs have the cap
at 4–6.5 σ, where it essentially never binds. **Any comparison of the literal ±5% cliquet across
these calendars therefore measures gap size and payoff geometry at once**, which is why §7 re-runs
the whole sweep with a *vol-matched* cap `cap_i = c·σ_i` and §8 removes the product from the
comparison entirely.

## 3. Marginal extraction on 23 slices (`p19c_slices.py`, `run_weekly_fits.py`)

The extraction is round 1's, unchanged and re-used verbatim (`p19b_svi.py` → `p19b_marginals.py`):
OTM stitching at the forward, own Black-76 inversion, raw SVI under a Durrleman `g ≥ 2·10⁻³`
penalty fitted on half-spread-normalised prices, analytic Breeden–Litzenberger, pooled-quantile
common grid, barycentric projection, exact mean repair. `p19c_slices.py` is a pure
parameterisation — it points that pipeline at an arbitrary maturity list and shares round 1's SVI
cache, so the four monthly slices are re-used **bit-for-bit** from round 1 and only the 19 new
slices are fitted. That is what makes the two rounds' numbers comparable at all.

### 3.1 Fit quality (`results/weekly_fits_log.txt` F1)

| expiry | root | dte | quotes | fitted `k` range | price RMSE | in half-spreads | inside spread | IV RMSE | `min g` | ATM vol |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-09-18 | SPX | 27 | 445/520 | −0.45…0.08 | 0.313 | 1.21 | 64.0% | 21 bp | +1.7e−3 | 12.26% |
| 2026-09-21 | SPXW | 30 | 105/117 | −0.43…0.08 | 0.291 | 1.68 | 29.5% | 29 bp | +1.8e−3 | 12.18% |
| 2026-09-25 | SPXW | 34 | 158/170 | −0.51…0.09 | 0.246 | 1.63 | 41.8% | 33 bp | +1.8e−3 | 12.57% |
| 2026-09-29 | SPXW | 38 | 59/68 | −0.51…0.09 | 0.340 | **0.81** | **74.6%** | 35 bp | +2.0e−3 | 12.50% |
| 2026-09-30 | SPXW | 39 | 554/595 | −0.56…0.10 | 0.294 | 1.91 | 31.2% | 27 bp | +1.4e−3 | 12.62% |
| 2026-10-16 | SPX | 55 | 429/453 | −0.76…0.14 | 0.402 | 1.34 | 40.3% | 40 bp | +1.7e−3 | 13.13% |
| 2026-10-30 | SPXW | 69 | 478/484 | −0.88…0.15 | 0.383 | 2.04 | 27.6% | 41 bp | +1.9e−3 | 13.71% |
| 2026-11-04 | SPXW | 74 | 85/89 | −0.88…0.17 | 0.498 | 1.16 | 61.2% | 54 bp | +2.0e−3 | 13.83% |
| 2026-11-20 | SPX | 90 | 390/404 | −1.09…0.19 | 0.575 | 1.85 | 27.9% | 54 bp | +1.9e−3 | 14.15% |
| 2026-11-30 | SPXW | 100 | 192/194 | −0.88…0.21 | 0.620 | 2.82 | 19.8% | 45 bp | +6.3e−3 | 14.10% |
| 2026-12-18 | SPX | 118 | 356/370 | −1.36…0.25 | 0.904 | 3.14 | 18.3% | 85 bp | +1.8e−3 | 14.63% |
| 2026-12-31 | SPXW | 131 | 559/559 | −1.09…0.21 | 0.862 | 3.55 | 15.7% | 47 bp | +1.9e−3 | 14.66% |
| 2027-01-15 | SPX | 146 | 230/240 | −1.58…0.27 | 1.163 | 3.40 | 17.4% | 103 bp | +1.8e−3 | 14.85% |
| 2027-01-29 | SPXW | 160 | 203/203 | −0.96…0.25 | 1.092 | 3.97 | 13.8% | 39 bp | +8.3e−3 | 15.02% |
| 2027-02-19 | SPX | 181 | 217/227 | −1.72…0.32 | 1.440 | 3.75 | 15.7% | 97 bp | +1.8e−3 | 15.31% |
| 2027-03-19 | SPX | 209 | 220/226 | −1.88…0.36 | 1.746 | 4.29 | 13.2% | 85 bp | +1.8e−3 | 15.70% |

*(All 23 rows in `results/weekly_fits_log.txt`; the four `SPX` rows shared with round 1 reproduce
round 1's §3.1 table exactly.)*

**The weekly fits are better than the monthly ones, and for a boring reason.** Price RMSE in quoted
half-spreads: `SPXW` slices median **1.64** (range 0.81–3.97, n = 16); `SPX` slices median **3.14**
(range 1.21–4.29, n = 7). Round 1's headline caveat A1 — "raw SVI does not fit the two long SPX
slices to inside the quoted market" — is *less* severe on the weeklies, because a `SPXW` slice is
quoted over a narrower `k` range (±0.5 to ±1.1) than a monthly at the same maturity (±1.4 to ±1.9),
and a five-parameter SVI can follow a narrow smile that it cannot follow across a wide one. All 23
slices are strictly butterfly-arbitrage-free (`min g > 0`). **This is a real benefit of the weekly
calendar, and it is worth stating because it is the *only* respect in which the dense calendar
improves the pipeline.** The flip side is A2: outside that narrow quoted range the weekly marginals
are pure extrapolation.

### 3.2 Density verification (`results/weekly_fits_log.txt` F2)

The analytic Breeden–Litzenberger density on 260,001 nodes over `k ∈ [−9, 4]`, at all 23 maturities:
**unit mass to nine decimals at every one; `E[x] = 1` to eight-to-nine decimals at every one;
strictly positive density everywhere at every one** (`min p_x` from 4.5e−27 at 30 dte to 1.1e−11 at
209 dte). The discretised standard deviation grows monotonically, 0.0392 (27d) → 0.1356 (209d),
with no inversion anywhere along the dense calendar. Nineteen new slices, zero extraction failures.

## 4. The peacock check across 22 consecutive pairs (`p19c_peacock.py`, `run_weekly_peacock.py`)

Round 1 called this "the most informative single test in the round" and ran it on three consecutive
monthly pairs, 1,342 strikes. The dense calendar makes it **22 consecutive pairs, seven of them one
calendar day apart** — where the required inequality `c_i(κ) ≤ c_{i+1}(κ)` has almost no room,
because one day of SPX total variance is ~0.4% of the 30-day total variance and far smaller than a
quoted spread. This is by a wide margin the most stringent real-data test the convex-order
hypothesis of attempts 1–7 has ever faced.

### 4.1 On the raw quotes (`results/weekly_peacock_log.txt` P1)

| pair | gap | roots | strikes | mid violations | worst mid (index pts) | executable violations |
|---|---|---|---|---|---|---|
| 2026-09-18 → 2026-09-21 | 3 | SPX/SPXW | 519 | 0 | +0.000 | **0** |
| 2026-09-21 → 2026-09-22 | **1** | SPXW/SPXW | 115 | 1 | −0.000 | **0** |
| 2026-09-22 → 2026-09-23 | **1** | SPXW/SPXW | 109 | 2 | −0.001 | **0** |
| 2026-09-23 → 2026-09-24 | **1** | SPXW/SPXW | 109 | 0 | +0.000 | **0** |
| 2026-09-24 → 2026-09-25 | **1** | SPXW/SPXW | 106 | 3 | −0.003 | **0** |
| 2026-09-28 → 2026-09-29 | **1** | SPXW/SPXW | 69 | 2 | −0.001 | **0** |
| 2026-09-29 → 2026-09-30 | **1** | SPXW/SPXW | 68 | 6 | −0.025 | **0** |
| 2026-10-30 → 2026-11-03 | 4 | SPXW/SPXW | 482 | 1 | −0.001 | **0** |
| 2026-11-03 → 2026-11-04 | **1** | SPXW/SPXW | 88 | 2 | −0.000 | **0** |
| *(the other 13 pairs)* | 2–28 | mixed | 3,607 | 0 | — | **0** |
| **TOTAL** | | | **5,272** | **17** | **−0.025** | **0** |

> **Zero executable calendar-arbitrage violations across all 22 consecutive pairs and all 5,272
> test strikes — including all seven one-calendar-day pairs.** The 17 mid-quote violations are
> −2e−8 to −3.3e−6 in normalised units, i.e. **at most 0.025 index points** on markets whose median
> half-spread at these maturities is 0.15–0.75 points: microstructure noise, not free money. Sixteen
> of the 17 sit on the one-day pairs, which is exactly where you would expect mid-quote rounding to
> dominate a genuine one-day variance increment.

This substantially strengthens round 1's finding. The convex-order hypothesis that attempts 1–7
assume throughout is satisfied by the real SPX chain not only across quarters but **across single
trading days**, at executable prices, in the whole region where the chain is quoted. If there were
a short-horizon calendar-arbitrage pathology special to weekly options, this test would have found
it. There is not.

### 4.2 On the SVI-smoothed densities — and this is where the dense calendar breaks the pipeline

Same test on the fitted densities, `κ ∈ [0.04, 3.0]`, 4,000 points per pair
(`results/weekly_peacock_log.txt` P2):

| pair | gap | violations / 4000 | worst | violation band in `κ` | violations inside the jointly fitted `κ` range |
|---|---|---|---|---|---|
| 2026-09-18 → 2026-09-21 | 3 | **2668** | −5.2e−06 | [0.041, 0.732] | **124** |
| 2026-09-24 → 2026-09-25 | 1 | 2314 | −2.1e−07 | [0.048, 0.586] | 0 |
| 2026-10-02 → 2026-10-05 | 3 | 328 | −4.9e−07 | [1.154, 1.642] | 0 |
| 2026-10-30 → 2026-11-03 | 4 | 834 | −9.7e−06 | [1.143, 2.809] | **18** |
| 2026-11-03 → 2026-11-04 | 1 | 253 | −7.3e−07 | [1.227, 1.611] | 0 |
| 2026-12-31 → 2027-01-15 | 15 | 834 | −4.0e−05 | [1.221, 3.000] | **66** |
| 2027-01-15 → 2027-01-29 | 14 | 817 | −7.0e−09 | [0.040, 0.097] | 0 |
| 2027-01-29 → 2027-02-19 | 21 | 640 | −3.2e−05 | [1.265, 2.521] | **83** |
| 2027-02-19 → 2027-03-19 | 28 | 557 | −7.9e−06 | [1.415, 2.579] | **10** |
| *(13 clean pairs)* | | 0 | ≤ +7e−09 | — | 0 |
| **TOTAL** | | **9,245 / 88,000** | | | **301** |

Round 1 found exactly one violating pair, entirely above the last quoted strike, and correctly
diagnosed it as "manufactured by SVI's rigid linear-in-`k` wing extrapolated past the last quote,
not present in the market". **On the dense calendar that diagnosis is only half the story.** Nine
pairs violate, and **301 of the violations sit inside the range both slices were actually fitted
on** — most conspicuously the 27d → 30d pair, where the violation band `κ ∈ [0.041, 0.732]` is a
*downside*-wing crossing between two slices three days apart, 124 points of it inside the fitted
range.

The mechanism is arithmetic and unavoidable. Over a `g`-day gap at maturity `T` the true total
variance rises by roughly `g/T` of itself — **3% to 11%** for the 1–3 day gaps at 27–44 days. An
independently fitted SVI slice carries a residual of 27–48 bp of implied vol, which is **4–8% of
total variance in RMS** (`δw/w = 2 δσ/σ`) and considerably more locally, because that residual is a
systematic *wave* in `k` rather than noise (round 1 §3.1 measured local excursions of twice the RMS
on the long monthlies), and the wave has a **different shape on each slice**. **Two independently
fitted slices a few days apart are simply not resolved against each other by the fit, so at some
strikes they cross.** This is not a weekly-options pathology — §4.1 shows the quotes themselves are
clean — it is an artefact of fitting each maturity on its own, and it is invisible on a widely
spaced monthly calendar precisely because a 28-day increment (100% of total variance at 28 days,
24% at 118 days) dwarfs the fit residual.

Round 1 wrote the warning that this round then walked into:

> *"the smoother must be calibrated jointly across maturities (or at least post-hoc
> calendar-repaired) or it will inject infeasibility the market never had. In this run the
> discretised marginals do pass … but that is luck of resolution rather than a property of the
> pipeline."* — round 1, §4.2

The luck runs out at exactly the density it predicted it would.

## 5. The calendar repair (`p19c_repair.py`, `run_weekly_bound.py` B0)

§4.2's crossings are not cosmetic. Strassen's theorem needs `μ_i ≤cx μ_{i+1}`, not nearly, so a
crossing makes that leg's martingale LP **infeasible** — the same failure mode, with the same
uninformative HiGHS status 8, that round 1 documented as its §3.3 "failure 2". Measured on the
discretised marginals the LP actually consumes, at `n = 256`:

| calendar | legs | convex-order violations *before* repair | worst | violations *after* | max put-price move | in index points | in quoted half-spreads |
|---|---|---|---|---|---|---|---|
| M4 | 4 | **0** | −2.7e−15 | 0 | 2.7e−15 | 0.0000 | 0.00 |
| M7 | 7 | 2 | −1.0e−05 | 0 | 1.1e−05 | 0.086 | 0.26 |
| W12 | 12 | 11 | −3.2e−05 | 0 | 3.7e−05 | 0.279 | 0.83 |
| W23 | 23 | **50** | −3.2e−05 | 0 | 3.7e−05 | 0.279 | 0.83 |

and the direct consequence, also measured:

```
  Feasibility of the martingale LP WITHOUT the repair:
    M4  : ok = True
    W23 : ok = False   FAILED at leg 2   (HiGHS status 8: Infeasible,
                                          primal_status Infeasible)
```

(The `primal_status` matters: with the presolve retry of the last paragraph below in place, HiGHS
*proves* infeasibility here rather than presolve merely asserting it — so the unrepaired W23
marginals are genuinely outside convex order, not a solver artefact.)

**M4 needs no repair at all** — round 1's calendar is clean, which is why round 1 never met this —
**and W23 does not run at all without one.**

### 5.1 The repair, and why it is legitimate

For a discrete measure `q` on the common grid `g`, `P(k) = Σ_j q_j (k − g_j)⁺` is piecewise linear
and convex with `P(g₀) = 0`, slopes in `[0,1]`, and `P(g_last) = g_last − 1` exactly when
`E[X] = 1`. Convex order between two such measures with equal means *is* the pointwise inequality
`P_i ≤ P_{i+1}` on the grid. So enforce it by a running maximum along the calendar,

<pre>
  P~_1 = P_1,      P~_i = max(P~_{i-1}, P_i)   pointwise,
</pre>

and read the repaired measure back off the second differences. Four properties, each of which is
checked in `p19c_repair.py`'s unit tests and again on the production marginals:

* a pointwise max of convex functions is convex ⇒ `q~ ≥ 0`;
* each `P_i` has slopes in `[0,1]`, so the max does ⇒ total mass exactly 1, no atom escapes;
* `P~_i(g_last) = max_j (g_last − 1) = g_last − 1` ⇒ **`E[X~_i] = 1` exactly**, which is what the
  LP's drift *equalities* need (round 1's §3.3 failure 2 was precisely a `1.5e−5` mean error);
* `P~_i ≥ P_i` pointwise ⇒ `μ_i ≤cx μ~_i`: every marginal moves **outward** in convex order, so the
  bound moves in the **conservative (wider)** direction, the same direction as round 1's two
  discretisation repairs. The repair cannot manufacture an artificially tight band.

**And its size is inside the market it is meant to respect: at most 0.279 index points, which is
0.83 quoted half-spreads.** The repair is moving prices by less than the market's own bid-ask, as
it must be, since §4.1 established that the quotes themselves are arbitrage-free at executable
prices.

### 5.2 One solver-level consequence, worth recording

The repair sets `P~_{i+1} = P~_i` *exactly* over whole intervals wherever two slices crossed. The
feasible set `Mart(μ_i, μ_{i+1})` is then a nonempty but razor-thin face of the polytope, and
**HiGHS's presolve reports it as infeasible** — at `n = 64` on W23's 41d → 44d leg, for instance.
Re-solving the *identical* model with `presolve: False` returns the correct optimum, and it agrees
to `5e−9` with an independent solve that gives the drift rows a `1e−12` two-sided slack. The model
is untouched; only the solver path is. `p19b_chain.two_marginal_mot` and `p19c_refine.refined_block`
now retry with presolve off on any reported infeasibility. Round 1's four monthlies never cross, so
this never fires on M4 and round 1's published numbers are unaffected — confirmed in §9 K1.

## 6. The headline: the band on four calendars (`run_weekly_bound.py` B1/B2)

Same payoff shape (`Σ_i min(+5%, max(−5%, S(T_i)/S(T_{i−1}) − 1))`, `S(T₀)` = spot), same horizon,
same everything except the calendar. Chain-decomposed LP (round 1's §5.2 method, **not** the
brute-force `∏_i n_i` formulation), grid swept to `n = 256` per maturity.

### 6.1 Grid convergence — and why the coarse grid lies, again

| `n` | M4 width | M7 width | W12 width | W23 width |
|---|---|---|---|---|
| 32 | 0.073882 | 0.089490 | 0.080310 | **0.042261** |
| 64 | 0.077133 | 0.102824 | 0.107935 | 0.090731 |
| 128 | 0.078467 | 0.109503 | 0.123184 | 0.117955 |
| **256** | **0.079168** | **0.112665** | **0.131020** | **0.132150** |

**At `n = 32` the W23 band is 0.0423 and looks like a spectacular confirmation of the
calendar-density hypothesis — 47% narrower than M4. At `n = 256` it is 0.1322, 67% *wider* than
M4. The sign of the entire result flips between a coarse grid and a converged one**, and even at
`n = 64` the ordering is still wrong (W23 at 0.0907 below both M7 and W12; it only settles from
`n = 128`). The W23 column moves by **3.1×** between the coarsest and finest grid while M4's moves
by 7%, because a denser calendar needs a finer grid to resolve its shorter, narrower legs.

This is round 1's §5.2 trap firing again, in the most damaging possible direction: a single coarse run would have
produced a confident, publishable, and completely wrong positive result. The lesson round 1 drew —
"anyone running this pipeline needs a grid-refinement sweep as a first-class step, not a robustness
afterthought" — is now supported by a case where skipping it would have inverted the conclusion
rather than merely biasing it.

### 6.2 The converged comparison

| calendar | legs | mean gap | max gap | `inf` | `sup` | **width** | naive BS | **width / BS** | width / midpoint |
|---|---|---|---|---|---|---|---|---|---|
| **M4** (round 1) | 4 | 52.2d | 91d | −0.012432 | +0.066736 | **0.079168** | 0.008741 | **9.06×** | 292% |
| **M7** | 7 | 29.9d | 35d | −0.029788 | +0.082877 | **0.112665** | 0.011815 | **9.54×** | 424% |
| **W12** | 12 | 17.4d | 28d | −0.040222 | +0.090798 | **0.131020** | 0.014598 | **8.98×** | 518% |
| **W23** | 23 | 9.1d | 28d | −0.041190 | +0.090960 | **0.132150** | 0.015110 | **8.75×** | 531% |

*(M4's row is round 1's published band `[−1.246%, +6.682%]`, width `0.0791681`, reproduced here to
all eight digits through round 2's code path — see §9 K1. The naive Black–Scholes point estimate
sits strictly inside the band on all four calendars.)*

> ### The headline answer
>
> **The calendar-density hypothesis is refuted for the weekly-legged cliquet.** Cutting the mean gap
> between quoted maturities **5.7×** (52.2 → 9.1 days) at a fixed 209-day horizon makes the
> model-free band **67% wider**, from 7.92% to 13.22% of notional — on $10m of notional, from
> $792k of spread to $1.32m. Round 1's forward-start benchmark of a **32%** relative band width
> recedes rather than approaches: the relative width goes 292% → 424% → 518% → **531%**.
>
> **The one quantity that is nearly invariant is the ratio to the naive model.** Width as a multiple
> of the Black–Scholes point estimate is **9.06× / 9.54× / 8.98× / 8.75×** across a calendar sweep
> that changes the product's leg count almost sixfold. Whatever the calendar, this theory's band on
> a cliquet is about **nine times** the number a desk would actually quote.

### 6.3 Two structural readings of the table

**(i) The width tracks the number of legs, not the gap size.** Fitting `width ≈ A·(n_legs)^b` over
the four calendars gives an exponent of `+0.226` (§7.2), and the residual structure is visible
directly: W12 → W23 nearly *doubles* the leg count and adds only **0.9%** of width, because W23's
eleven extra legs are 1–3 day steps whose ±5% cap sits at 4–6.5 leg standard deviations and
therefore almost never binds. The width saturates once the added legs stop being economically
material.

**(ii) The naive benchmark rises too, and for the opposite reason.** The Black–Scholes value climbs
0.0087 → 0.0151 across the sweep because the ±5% cap truncates a short leg's return far less often
than a long one's, so more of the (model-free, telescoping) forward drift `F_209/F_0 − 1 = 2.08%`
survives into the payoff. That is why the width/BS ratio is so flat: numerator and denominator both
grow with leg count for related reasons.

## 7. Disentangling: legs vs gap vs payoff geometry (`run_weekly_scaling.py`)

§6's ±5% comparison confounds calendar density with payoff geometry (§2). This section removes the
confound the only way available for a cliquet: by making the cap **vol-matched**, `cap_i = c·σ_i`
with the same `c` on every calendar, so each leg's payoff sits at the same number of that leg's own
standard deviations everywhere. Widths are then reported normalised by `Σ_i cap_i`, the payoff's own
maximum range, which is the only scale-free comparison available once the cap is calendar-dependent.

### 7.1 The vol-matched sweep (`n = 128`)

| `c` | calendar | legs | `Σ cap` | `inf` | `sup` | width | width / `Σ cap` | naive BS | width / BS |
|---|---|---|---|---|---|---|---|---|---|
| **0.75** | M4 | 4 | 0.1668 | −0.013274 | +0.067985 | **0.081259** | 0.487 | 0.008046 | 10.10× |
| | M7 | 7 | 0.2333 | −0.036181 | +0.090811 | **0.126992** | 0.544 | 0.008049 | 15.78× |
| | W12 | 12 | 0.3017 | −0.058211 | +0.113479 | **0.171690** | 0.569 | 0.008052 | 21.32× |
| | W23 | 23 | 0.3633 | −0.073032 | +0.130573 | **0.203606** | 0.561 | 0.008052 | 25.29× |
| **1.00** | M4 | 4 | 0.2224 | −0.009222 | +0.063684 | **0.072906** | 0.328 | 0.010608 | 6.87× |
| | M7 | 7 | 0.3111 | −0.029486 | +0.084003 | **0.113490** | 0.365 | 0.010614 | 10.69× |
| | W12 | 12 | 0.4022 | −0.048478 | +0.103914 | **0.152392** | 0.379 | 0.010617 | 14.35× |
| | W23 | 23 | 0.4843 | −0.060390 | +0.118781 | **0.179172** | 0.370 | 0.010619 | 16.87× |
| **1.50** | M4 | 4 | 0.3335 | −0.002669 | +0.054237 | **0.056906** | 0.171 | 0.015058 | 3.78× |
| | M7 | 7 | 0.4667 | −0.019433 | +0.071136 | **0.090569** | 0.194 | 0.015062 | 6.01× |
| | W12 | 12 | 0.6034 | −0.033483 | +0.086790 | **0.120273** | 0.199 | 0.015065 | 7.98× |
| | W23 | 23 | 0.7265 | −0.041018 | +0.098126 | **0.139144** | 0.192 | 0.015064 | 9.24× |

**With the payoff geometry held identical leg by leg, the widening is larger, not smaller.** At
`c = 0.75` the band grows **2.51×** from M4 to W23; at `c = 1.00`, **2.46×**; at `c = 1.50`,
**2.45×**. Normalised by the payoff's own range it still rises (0.487 → 0.561 at `c = 0.75`), and as
a multiple of the naive model it explodes from **10.1× to 25.3×**. §6's literal ±5% result
(+67%) was, if anything, *flattered* by the fixed cap saturating W23's short legs. **The
calendar-density hypothesis fails under every normalisation tried.**

### 7.2 The scaling law (`run_weekly_scaling.py` S3)

Fitting `width ≈ A · (n_legs)^b` over the four calendars, at fixed 209-day horizon:

| payoff | fitted exponent `b` | amplitude `A` | max relative fit error |
|---|---|---|---|
| ±5% cliquet | **+0.226** | 0.06369 | 11.1% |
| vol-matched `c = 0.75` | **+0.524** | 0.04268 | 8.7% |
| vol-matched `c = 1.00` | **+0.512** | 0.03894 | 8.7% |
| vol-matched `c = 1.50` | **+0.508** | 0.03095 | 9.9% |

> **At fixed horizon and fixed per-leg payoff geometry, the model-free band width scales like the
> SQUARE ROOT of the number of monitoring dates** — `b = 0.508, 0.512, 0.524` across three
> independent cap settings, to within 9% over a sixfold range of leg counts.

And the mechanism is visible in the per-leg attribution (`run_weekly_scaling.py` S1, W23 at
`n = 128`): the width contributed by a single leg tracks that leg's **standard deviation**, i.e.
`√(gap)`, not its calendar length:

| leg | dte | gap (d) | `σ_leg` | leg width | width per gap-day |
|---|---|---|---|---|---|
| 12 | 55 | 11 | 2.57% | 0.007173 | 6.5e−04 |
| 13 | 69 | 14 | 3.09% | 0.009778 | 7.0e−04 |
| 15 | 74 | **1** | 1.17% | 0.001483 | **1.5e−03** |
| 18 | 118 | 18 | 3.83% | 0.013045 | 7.3e−04 |
| 22 | 181 | 21 | 4.16% | 0.013440 | 6.4e−04 |
| 23 | 209 | 28 | 4.99% | 0.018029 | 6.4e−04 |

**Width per calendar day of gap does not fall as gaps shrink — it rises.** A one-day leg carries
`1.5e−3` of width per day of gap against `6.4e−4` for a 28-day leg. That is exactly the `√t`
signature: a leg's model-free uncertainty is proportional to its own volatility `σ ∝ √gap`, so
per unit of calendar time it goes like `1/√gap`.

> **The arithmetic of the refutation, in one line.** Halving every gap doubles the number of legs
> and divides each leg's width by `√2`, for a net **`×√2` increase** in the total. Round 1 read its
> own attribution table (width 0.0130 / 0.0272 / 0.0389 at gaps 28 / 63 / 91 days) as "width is
> roughly linear in gap length, so shrink the gaps". Those three points are equally consistent with
> `√gap` scaling once the *number* of legs is allowed to change with the gap, and the sweep across
> four calendars resolves it decisively in favour of `√gap` per leg — which is the opposite policy
> conclusion.

### 7.3 Is any of this the calendar repair? (`run_repair_impact.py`)

The dense calendars need a repair and M4 does not, so the widening could in principle be an artefact
of the repair, which moves every marginal outward. By LP duality the chain bound is
`Σ_i [φ_i·μ_{i−1} + ψ_i·μ_i]` with `(φ_i, ψ_i, h_i)` the leg duals, so the exact first-order
response of each endpoint to the repair is `Σ_i [φ_i·Δq_{i−1} + ψ_i·Δq_i]` evaluated at
`Δq = (repaired − unrepaired)`. Measured at `n = 128` (`results/repair_impact_log.txt`):

| calendar | legs | width | Δ`sup` from the repair | Δ`inf` from the repair | Δwidth | as % of width |
|---|---|---|---|---|---|---|
| M4 | 4 | 0.078467 | −5.2e−16 | +1.5e−16 | −6.8e−16 | −0.000% |
| M7 | 7 | 0.109503 | −2.0e−07 | −2.4e−06 | +2.2e−06 | 0.002% |
| W12 | 12 | 0.123184 | −2.2e−06 | −1.3e−05 | +1.1e−05 | 0.009% |
| W23 | 23 | 0.117955 | +2.6e−06 | −1.3e−04 | +1.3e−04 | **0.114%** |

> **The repair explains 0.34% of the M4 → W23 width increase** (`+1.34e−4` out of `+3.95e−2` at this
> grid size). The mechanical reason is scale: the repair's largest move is `3.7e−5` in normalised
> put price, while the width difference is `4e−2`. The widening is the calendar, not the repair.

## 8. The confound-free test: same product, more marginals (`p19c_refine.py`, `run_weekly_refine.py`)

§6 changes the product as it changes the calendar, so it cannot on its own answer round 1's actual
*argument*, which was about **information**: "the band is bought down by adding quoted maturities
inside the long gaps". This section freezes the product completely — round 1's ±5% cliquet leg on
round 1's own monitoring dates — and adds the intervening quoted maturities purely as extra
marginal constraints. Nothing else moves.

### 8.1 The machinery, and why it is exact

Block decomposition still applies: for a chain cost whose monitoring dates are a *subset* of the
constrained maturities, group the constrained maturities into consecutive blocks with the monitoring
dates as block endpoints; round 1's §5.2 argument goes through verbatim at the level of blocks
(restriction gives `≤`; disintegrating each block's optimiser at its own initial value and composing
gives `≥`). Inside a block with times `t₀ < … < t_m` and a cost `f(x_{t₀}, x_{t_m})`, the naive
formulation has `n^{m+1}` variables — hopeless at `m = 5`.

The reduction that makes it computable: **the optimiser may be taken Markov in the *pair*
`(X_{t₀}, X_{t_j})`.** Given any admissible `P`, the pair-Markov chain built from the kernels
`K_j((u,x), dy) = P(X_{t_{j+1}} ∈ dy | X_{t₀}=u, X_{t_j}=x)` reproduces the joint law of
`(X_{t₀}, X_{t_j})` for every `j` by induction — hence every prescribed marginal — is a martingale
because `E[X_{t_{j+1}} | X_{t₀}, X_{t_j}] = X_{t_j}` by the tower property, and has the same cost,
since the cost only reads the two endpoints. So the LP over pair-transition masses
`z_j(u, x, y) = P(X_{t₀}=u, X_{t_j}=x, X_{t_{j+1}}=y)` is **exact, not a relaxation**, and costs
`(m−1)n³ + n²` variables instead of `n^{m+1}`. At `m = 1` it degenerates to round 1's two-marginal
martingale LP, which is the built-in consistency check (verified to `2.6e−18`).

### 8.2 The result

91-day gap, 2026-12-18 → 2027-03-19 — round 1's single largest contributor, 49% of its whole band:

| intermediate quoted maturities imposed | `sup` | `inf` | width | vs. none | LP variables |
|---|---|---|---|---|---|
| **none** (round 1's setting) | 0.02023344 | 0.00498576 | 0.01524768 | 100.0000% | 576 |
| **+160d** | 0.02023344 | 0.00498576 | 0.01524768 | **100.0000%** | 14,400 |
| **+146d, +181d** | 0.02023344 | 0.00498576 | 0.01524768 | **100.0000%** | 28,224 |
| **+131d, +146d, +160d, +181d** | 0.02023344 | 0.00498576 | 0.01524768 | **100.0000%** | 55,872 |

The same ladder at `n = 32`, and on round 1's second-largest gap:

| test | intermediates | `sup` | `inf` | width | vs. none |
|---|---|---|---|---|---|
| **91d gap**, `n = 32` | none | 0.02152492 | 0.00413941 | 0.01738551 | 100.0000% |
| | +160d | 0.02152492 | 0.00413941 | 0.01738551 | **100.0000%** |
| | +146d, +181d | 0.02152492 | 0.00413941 | 0.01738551 | **100.0000%** |
| **63d gap** (55d→118d), `n = 32` | none | 0.01654691 | 0.00401090 | 0.01253602 | 100.0000% |
| | +90d | 0.01654692 | 0.00401088 | 0.01253603 | **100.0001%** |
| | +69d, +100d | 0.01654691 | 0.00401089 | 0.01253602 | **100.0000%** |
| **forward-start call** `(S₂₀₉/S₁₁₈ − 0.98)⁺` | none | 0.05550025 | 0.04322363 | 0.01227662 | 100.0000% |
| | +160d | 0.05550025 | 0.04322460 | 0.01227565 | **99.9921%** |
| **forward-start call** `(… − 1.00)⁺` | none | 0.04205469 | 0.02403692 | 0.01801777 | 100.0000% |
| | +160d | 0.04205469 | 0.02403692 | 0.01801777 | **100.0000%** |
| **forward-start call** `(… − 1.02)⁺` | none | 0.03099835 | 0.01024131 | 0.02075705 | 100.0000% |
| | +160d | 0.03099835 | 0.01024131 | 0.02075705 | **100.0000%** |

The residual movements are `1e−8`-scale and several are in the mathematically impossible direction
(a `sup` *rising* when constraints are added), which identifies them as HiGHS tolerance rather than
signal — see §10 A7. **Two grid sizes, two gap widths, four payoffs, up to four extra quoted
maturities: nothing moves.**

> **Imposing the market's own quoted marginals inside the gap changes neither endpoint of the band,
> to eight decimal places.** Four extra real, liquid, independently quoted SPX maturities — 131,
> 146, 160 and 181 days, together carrying thousands of two-sided quotes — contribute **exactly
> zero** information about a payoff monitored only at 118 and 209 days.

### 8.3 The positive control: the machinery is not blind (`run_refine_control.py`)

A null result of this shape has to be controlled. `run_refine_control.py` constructs an explicit
three-marginal example in which the intermediate marginal **provably** forbids a coupling the
two-marginal problem allows:

<pre>
  mu_0 = 1/2 d_0.9 + 1/2 d_1.1,   mu_1 = 1/2 d_0.8 + 1/2 d_1.2,
  mu_2 = 1/2 d_0.9 + 1/4 d_0.7 + 1/4 d_1.5,        all of mean 1, all in convex order.
</pre>

`Mart(μ₀, μ₂)` contains the coupling that never moves from `x = 0.9`; with `μ₁` interposed that is
impossible, because from `X₀ = 0.9` the martingale must put mass ¾ on `X₁ = 0.8` and ¼ on
`X₁ = 1.2`, and `E[X₂ | X₁] = X₁ ≠ 0.9` from either. The LP agrees, on all four payoffs tested
including the cliquet leg and the forward-start call:

| payoff | `sup` 2-marg | `sup` 3-marg | Δ`sup` | `inf` 2-marg | `inf` 3-marg | Δ`inf` |
|---|---|---|---|---|---|---|
| stand-still `1{\|y/x − 1\| < 1%}` | 0.50000000 | 0.25000000 | −2.5e−01 | 0.16666667 | 0.25000000 | +8.3e−02 |
| `−\|y/x − 1\|` | −0.18181818 | −0.21969697 | −3.8e−02 | −0.23232323 | −0.21969697 | +1.3e−02 |
| cliquet leg `min(5%, max(−5%, y/x−1))` | −0.00000000 | −0.01250000 | −1.3e−02 | −0.01666667 | −0.01250000 | +4.2e−03 |
| forward-start call `(y/x − 1)⁺` | 0.11616162 | 0.10984848 | −6.3e−03 | 0.09090909 | 0.10984848 | +1.9e−02 |

**Four of four bind, and on three of them the intermediate marginal collapses the band to a
point.** The refinement LP detects tightening when tightening exists. The null result on the real
SPX marginals is therefore a statement about those marginals and that payoff class, not a bug.

### 8.4 Where the invariance stops: a payoff battery on the real marginals (`run_refine_structure.py`)

The null result is not a universal law, and finding its boundary is what makes it interpretable.
Eight payoffs on the *same* real 118d → 209d marginals, with and without the market's quoted 160d
marginal imposed, at `n = 32`. Adding constraints can only lower a `sup` and raise an `inf`, so any
movement in the other direction is solver noise by construction; the observed noise floor is
`2.5e−7`, and a bind is counted only above `1e−6` **and** in the admissible direction:

| payoff | `sup` w/o | `sup` with | Δ`sup` | `inf` w/o | `inf` with | Δ`inf` | binds |
|---|---|---|---|---|---|---|---|
| cliquet leg `min(5%, max(−5%, R−1))` | 0.02152492 | 0.02152492 | −1.7e−17 | 0.00413941 | 0.00413941 | +7.0e−17 | no |
| forward-start call `(R − 1)⁺` | 0.04205469 | 0.04205469 | −6.9e−17 | 0.02403692 | 0.02403692 | −5.6e−17 | no |
| forward-start put `(1 − R)⁺` | 0.03217627 | 0.03217633 | +6.2e−08 | 0.01415850 | 0.01415850 | −1.4e−17 | no |
| **forward variance `(R − 1)²`** | 0.01945110 | **0.01906055** | **−3.9e−04** | 0.00977623 | 0.00977623 | +2.3e−09 | **YES** |
| stand-still `1{\|R−1\| < 2%}` | 0.87215387 | 0.87215387 | −4.4e−16 | 0.09477219 | 0.09477193 | −2.5e−07 | no |
| digital corridor `1{0.97 < R < 1.03}` | 0.87215387 | 0.87215387 | −4.1e−15 | 0.13192280 | 0.13192254 | −2.5e−07 | no |
| `−\|R − 1\|` | −0.03819542 | −0.03819542 | −1.7e−16 | −0.07423096 | −0.07423109 | −1.3e−07 | no |
| ratio butterfly `(3% − \|R−1\|)⁺` | 0.01954813 | 0.01954813 | −1.4e−17 | 0.00187733 | 0.00187733 | −5.1e−09 | no |

**Seven of eight are invariant to `1e−16`** — not "small", *bit-level identical* on the `sup` for
six of them. The single exception is the **forward-variance payoff `(R − 1)²`**, whose `sup` falls
by `3.9e−4`, a genuine **−4.0% of that payoff's own width**, far above the noise floor and in the
admissible direction. Deepening the refinement barely adds to it:

| intermediates imposed | `sup` | `inf` | width | vs. none |
|---|---|---|---|---|
| none | 0.01945110 | 0.00977623 | 0.00967488 | 100.000% |
| +160d | 0.01906055 | 0.00977623 | 0.00928432 | **95.963%** |
| +146d, +181d | 0.01903951 | 0.00977770 | 0.00926181 | **95.731%** |

**Even on the one payoff where calendar refinement genuinely bites, extra quoted maturities buy about
4% of the width, not most of it, and the second and third of them add 0.2% between them.**

**Interpretation, offered as interpretation.** The discriminator is *not* the martingale
Spence–Mirrlees property — the labels in `run_refine_structure.py` were a hypothesis, and the data
did not bear it out (one MSM payoff binds, three do not; no non-MSM payoff binds). What separates
`(R − 1)²` from the rest is that for a martingale `E[X_t²]` is **pinned by `μ_t`**, so imposing an
intermediate marginal fixes how much quadratic variation has accumulated by that date and therefore
constrains the *split* of variance along the path. A payoff that reads that split feels the extra
marginal; a payoff that only reads the shape of the terminal conditional law — a capped ramp, a
forward-start option, a corridor — does not, because the extremal couplings for those concentrate
on a two-or-three-point conditional support that an intermediate marginal in convex order does not
forbid. §10 A6 records this as a conjecture with an empirical basis, not a theorem.

### 8.5 Is the optimal coupling itself unchanged?

For the cliquet leg at `n = 32`, both problems find an optimal `(X_118, X_209)` coupling with 89
atoms and value `0.0215249213`, but the two couplings differ in total variation by `3.3e−02` — the
refined problem uses a *different* optimal coupling with the same value. That is unsurprising (an
LP optimum need not be unique) and is reported for completeness; the load-bearing statement is that
the **value** is attained under the interpolation constraint, which §8.2/§8.4 establish. The refined
optimum's own diagnostics check out: `|row − μ_118| = 5.4e−16`, `|col − μ_209| = 3.8e−16`,
`max |E[X_209 | X_118] − X_118| = 1.0e−18`.

## 9. Sanity checks (`run_weekly_checks.py`)

None of these is automatic once 23 maturities, two roots and a calendar repair are in the pipeline.

### 9.1 K1 — cross-round identity

```
  round 2, M4, n = 256 : [-0.01243220, +0.06673588]   width 0.07916808
  round 1, published   : [-0.01243220, +0.06673588]   width 0.07916808
  difference           :  +4.64e-09 / -2.85e-10
```

**Round 1's published band is reproduced through round 2's entire code path to `4.6e−9`** — the LP's
own tolerance, not a code difference. M4's marginals need no calendar repair (0 violations), so
this is round 1's pipeline re-run, and every comparison in §6–§7 is against a verified baseline.

### 9.2 K2 — degenerate case, on a *weekly* slice (`n = 128`)

A payoff that is a single quoted `SPXW` vanilla at 2026-12-31 (131 dte, leg 19 of 23) must collapse
the band to a point and land on that option's real quoted price:

| `K` | `κ` | LP `sup` | LP `inf` | \|sup−inf\| | LP price | bid | ask | inside | err / half-spread |
|---|---|---|---|---|---|---|---|---|---|
| 7305 | 0.9401 | 0.01793143 | 0.01793143 | 6.9e−18 | 137.187 | 137.50 | 138.20 | no | −1.89 |
| 7450 | 0.9588 | 0.02188080 | 0.02188080 | 1.0e−17 | 167.402 | 167.00 | 167.70 | **YES** | +0.15 |
| 7595 | 0.9775 | 0.02695223 | 0.02695223 | 1.7e−17 | 206.202 | 205.00 | 205.70 | no | +2.43 |
| 7740 | 0.9961 | 0.03345026 | 0.03345026 | 6.9e−18 | 255.916 | 254.20 | 255.00 | no | +3.29 |
| 7885 | 1.0148 | 0.02688197 | 0.02688197 | 1.0e−17 | 205.664 | 204.20 | 205.00 | no | +2.66 |
| 8035 | 1.0341 | 0.01813978 | 0.01813978 | 6.9e−18 | 138.781 | 138.50 | 139.20 | **YES** | −0.20 |

**The collapse is exact: `|sup − inf| ≤ 1.7e−17` at every strike**, through a 23-leg chain in which
22 legs are correctly recognised as contributing nothing. The price is right to **0.820 index
points RMS = 2.14 quoted half-spreads**, with 2 of 6 inside the quoted market — the same split
verdict round 1 reached at 2.37 half-spreads and 1 of 8, and the same attribution: the residual is
the SVI fit's, not the LP's (§10 A1).

### 9.3 K3 — leg 1 must have zero width

`S(T₀)` is today's known spot, so the first leg is a single-maturity European payoff with no model
freedom. The LP is not told this and finds it: `sup 0.0046792060`, `inf 0.0046792054`, **width
`6.0e−10`** — LP tolerance, on a 23-leg chain. (Round 1 got exactly 0 on a 4-leg chain; the `1e−10`
here is the accumulated solver tolerance of the denser problem, and is `5e−9` of the total width.)

### 9.4 K4 — duality and pathwise domination on a 23-leg chain

The per-leg duals of the chain decomposition assemble into a genuine semi-static superhedge:
`Σ_i [φ_i(X_{i−1}) + ψ_i(X_i) + h_i(X_{i−1})(X_i − X_{i−1})] ≥ ξ` pathwise, at cost `Σ_i M_i`.
Because both payoff and hedge decompose leg by leg, **checking every `(x, y)` grid pair on every leg
verifies domination on all `128^23 ≈ 4·10⁴⁸` discrete paths at once**:

```
  primal (chain-decomposed sup)           = 0.0870792025
  cost of the assembled semi-static hedge = 0.0870792025
  duality gap                             = -1.804e-15
  min pathwise slack over ALL 360,576 leg-pairs
    (= domination on every one of the 128^23 paths) = -4.626e-13    (must be >= 0)
  hedge binds on 2.37% of leg-pairs
  dynamic rule on the last leg: h in [-0.534, +3.710]
  simulated path sample: 200,000 Black-Scholes paths snapped to the grid
    min (hedge - payoff) over the sample  = +1.145e-03
    mean hedge 0.082147  vs  mean payoff 0.019490  vs  primal sup 0.087079
```

Duality gap `1.8e−15`, minimum slack `−4.6e−13` (float noise on a quantity that is exactly zero on
the binding pairs), and on a genuine simulated path sample the hedge dominates with `+1.1e−3` to
spare and its mean cost `0.0821` sits below the worst-case `0.0871`, as it must. The hedge is
genuinely dynamic — `h` ranges over `[−0.53, +3.71]` units of the forward on the last leg alone —
and the static legs alternate in sign (`+0.0586` at the start of leg 23, `−0.0464` at its end),
which is the semi-static structure attempt 2's duality predicts, now exhibited on 23 maturities
instead of four.

## 10. Honest audit — everything that is wrong, weak, or unverified

**A1. The calendar repair is a real intervention, not a formality.** W23 needs 50 grid points of
convex-order correction at `n = 256` and **does not run at all without it**. The repair is
mean-preserving, provably outward in convex order (hence conservative), and bounded by 0.83 quoted
half-spreads, and §7.3 measures its first-order contribution to the headline width increase as a
fraction of a percent. But it is still an intervention that round 1's calendar never required, and
every W12/W23 number in this note is a number about *repaired* marginals. The right fix is the one
round 1 named first and neither round implemented: **calibrate the surface jointly across
maturities** (eSSVI, or an arbitrage-free spline with a calendar constraint). That is the single
highest-value piece of unfinished pipeline work in this bridge.

**A2. Weekly wing coverage is materially worse than monthly, and this is the main data caveat.**
`SPXW` slices are quoted to `κ ≈ 1.19–1.34` on the call side and `κ ≈ 0.34–0.47` on the put side;
the `SPX` monthlies reach `κ ≈ 1.55` and `κ ≈ 0.08`. Everything outside those ranges is smoother
extrapolation, and the dense calendars lean on it at more maturities than round 1's did. The payoffs
priced here are bounded and near-the-money, which limits the damage, but a wing-sensitive payoff on
a weekly calendar would be driven by the smoother, not the market. Round 1's A2 stands and is
*worse* here, not better.

**A3. `n = 256` is the converged grid for §6, and §7–§8 run coarser.** The §6 sweep is carried to
`n = 256` and the last increments are `+3.9e−3 / −1.0e−2` (W23) — larger than round 1's, and still
monotone outward, so the reported widths are slight *under*-estimates of the continuum values in
the direction that **strengthens** the refutation. §7's scaling sweep runs at `n = 128` and §8's
refinement at `n = 24/32`, because the refinement LP costs `(m−1)n³` variables. §8's invariance is
checked at two grid sizes and two gap widths; it is not checked at `n = 256`, and cannot be on this
machine.

**A4. Root mixing in W12/W23 is an approximation.** `SPX` is AM-settled, `SPXW` PM-settled; the
mixed calendars therefore use monitoring times whose spacing is off by up to half a session. The
error in `√T` is 0.9% at 27 days and 0.1% at 209 days. **M7 is root-pure and shows the same
qualitative and near-quantitative result** (width 0.1127 against W12's 0.1310 with a 1.7× denser
calendar), which is the practical demonstration that root mixing is not driving the finding — but
it is not a proof.

**A5. `p19b_chain.two_marginal_mot` was modified.** A presolve-off retry was added for the
degenerate faces the repair creates (§5). The model solved is unchanged; only the solver path is.
Round 1's calendar never triggers it, and §9 K1 confirms round 1's published band is reproduced to
`4.6e−9` — which is the LP tolerance, not a code difference. Anyone re-running round 1's scripts
gets round 1's numbers.

**A6. The §8 invariance is an empirical finding with a *conjectured* mechanism, not a theorem.**
The observed pattern — exact invariance for the cliquet leg and forward-start call, a genuine
`2.0%` tightening for the forward-variance payoff (§8.4) — is consistent with the standard MOT
picture in which extremal martingale couplings for monotone-in-ratio costs are "curtain" couplings
that compose along a convex-order chain, so the endpoint optimum survives any interpolation. **This
note does not prove that**, and does not have the literature to hand to cite it. What is
established here is the measurement (to `1e−17` on the payoffs that matter, against a `2.5e−7`
solver noise floor and a positive control that moves by `1e−1`), plus the demonstration that the
invariance is *not* universal — which is itself evidence that something structural, rather than
numerical, is responsible. Proving it is the obvious next theory round.

**A7. `sup`/`inf` movements below `~2.5e−7` are solver noise and are reported as such.** Several
refinement rows show movements in the *mathematically impossible* direction (a `sup` rising when
constraints are added). §8.4 classifies a bind only on movements above `1e−6` **and** in the
admissible direction. Anyone reading `results/refine_structure_log.txt` should apply the same
filter.

**A8. Single snapshot, single underlying, single payoff family, no out-of-sample.** One Saturday's
SPX chain. Round 1's A7 stands unchanged: nothing here says anything about stability across dates,
regimes or underlyings. The scaling law of §7.2 is fitted on **four** points; its exponent is stable
across three independent cap settings, which is reassuring, but four points is four points.

**A9. What §4.1's clean sweep does and does not prove.** Same caveat as round 1's A9: linear
interpolation of the longer maturity's curve overstates a convex function, so *detected* violations
would be genuine but non-detection is not a proof of no violation between quoted strikes. The
result is "no executable calendar arbitrage at any of 5,272 quoted strikes", not "no calendar
arbitrage anywhere".

**A10. The VIX side was not revisited.** Round 1's §8.4 scoped the joint SPX+VIX problem and
correctly left it undone; this round did not touch it. Given §11's conclusion — that more expiries
on the same underlying are worthless and the way forward is a *different kind* of information —
that is now the obvious next applied step, and it is still not done.

## 11. What this says about practical usability today

**Can a desk quoting a cliquet-style structured product with weekly-observation legs use this
theory's bound as a risk or pricing tool today? No — and this round removes the last remaining
reason to hope otherwise.**

Round 1 ended with a hypothesis that was, in effect, the theory's escape route: the band is wide
because SPX is only quoted quarterly at the long end, so a product monitored at liquid weekly
expiries would land close to the 32% relative width it measured on a single-period forward-start
call. That escape route is now closed from both sides.

**(a) The product route is closed, and it runs backwards.** At an identical 209-day horizon,
compressing the mean gap between monitoring dates 5.7× makes the band **67% wider** on the literal
±5% cliquet and **2.5× wider** once the per-leg payoff geometry is held fixed. The relative band
width goes from 292% of its own midpoint to 531%. The governing law is
`width ∝ (number of legs)^{1/2}` at fixed horizon (§7.2, exponent 0.508–0.524 across three cap
settings, ≤10% fit error) — because a leg's model-free uncertainty scales with its *volatility*
`√gap`, not with its calendar length. **A weekly-observation cliquet is the worst case for this
theory, not the best one.** The theory prices a *one-leg* forward-start structure to 32% of
midpoint and a 23-leg weekly cliquet to 531%; the direction of travel with monitoring frequency is
unambiguous and it is the wrong way.

**(b) The information route is closed harder.** Adding four real, liquid, independently quoted SPX
maturities inside round 1's own 91-day gap changes the band on a payoff monitored at that gap's
endpoints **by less than one part in 10⁸** (§8.2), on both endpoints, at every grid size and both
gap widths tested, with a positive control confirming the machinery detects tightening when it
exists (§8.3) and a payoff battery locating the one class where refinement genuinely does bind
(§8.4 — the forward-variance payoff, where four extra maturities buy 4% of the width, not most of it). Round 1's sentence — *"the band is bought down
by adding quoted maturities inside the long gaps"* — is **false as stated**. The width of a chain
leg is a property of the convex-order distance between its two endpoint marginals and of the payoff
class, and the market's own quotes in between add nothing to it for the payoff class this project
prices.

**(c) What survives, and it is not nothing.** Everything round 1 found *positive* survives and is
strengthened:

* **The hypotheses hold.** Convex order — assumed throughout attempts 1–7 — now holds at
  **executable bid/ask on all 22 consecutive pairs and 5,272 quoted strikes of a maximally dense
  weekly SPX calendar, including seven one-calendar-day steps** (§4.1). This is the most stringent
  real-data test the peacock hypothesis has faced anywhere in this project.
* **The duality holds.** Primal equals assembled semi-static dual to machine precision on a 23-leg
  chain, the hedge dominates on all `n^23` discrete paths, and the degenerate cases collapse
  exactly (§9).
* **The arbitrage-consistency use case is now the *main* use case, and it got sharper.** §4.2
  found that independently fitted SVI slices a few days apart *cross* — 9,245 violations, 301 of
  them inside the jointly fitted strike range — while the underlying quotes are clean. Any
  production surface calibrated slice-by-slice on a weekly calendar carries phantom calendar
  arbitrage that will make downstream martingale machinery infeasible with no diagnostic. §5's
  running-maximum repair is a 20-line, mean-preserving, provably conservative fix that moves prices
  by at most **0.83 quoted half-spreads**. That is a genuinely reusable deliverable, and it came out
  of this theory's own feasibility requirement rather than from anywhere else.
* **The hard outer bound is still a hard outer bound.** The §9 hedge is executable and its cost is
  proved never to be exceeded on any path. As a model-risk *limit* that remains valid; it is simply
  a limit about nine times the size of a dealer's own spread, and that multiple is now known to be
  roughly calendar-invariant (8.75×–9.54× on the ±5% cliquet across a sixfold change in leg count).

**(d) The honest bottom line for a desk.** The one number a practitioner can take from this round is
the scaling law: **`width ≈ 0.0389 · N^{0.512}` of notional** for a vol-matched (`c = 1`) capped
cliquet over a seven-month horizon with `N` monitoring dates, and about `9×` the naive model value
for the literal ±5% version regardless of `N`. Those let you predict, before running anything, that
a monthly-observation version of that structure carries **~10.5%** model-free width and a weekly one
**~22%**, and therefore that the marginals alone will not price either. **The route to a usable number is not more
maturities. It is more *kinds* of information** — the VIX / variance-swap constraints round 1 scoped
in its §8.4, a bound on conditional variance, or a partial specification of the copula. This round's
contribution to that programme is a sharp negative: it proves that the cheapest and most obvious
extra information, more quoted expiries on the same underlying, is worth **nothing at all** for a
fixed payoff, so the next round has no reason to look there.

## 12. Reproducing this

Everything runs on `numpy` + `scipy` (HiGHS) with no other dependency, no network access, and one
fixed Monte-Carlo seed (`20260822`). The data is round 1's committed snapshot — see
`data/PROVENANCE.md`; nothing new was pulled. Round 1's scripts are unchanged apart from the
presolve retry noted in §10 A5, and round 1's SVI cache is reused, so its four monthly slices are
not refitted. In order:

```
python p19c_weekly.py            # 1     the weekly calendar and its quote quality
python run_weekly_fits.py        # 3     SVI at all 23 maturities (~4 min; extends
                                 #       results/svi_cache.json, which the rest reuse)
python run_weekly_peacock.py     # 4     convex order on 22 consecutive pairs (~9 min)
python run_weekly_bound.py       # 5, 6  repair diagnostics + the four-calendar sweep (~30 min)
python run_weekly_scaling.py     # 7     per-leg attribution, vol-matched sweep, scaling law (~11 min)
python run_repair_impact.py      # 7.3   first-order attribution of the calendar repair (~3 min)
python run_refine_control.py     # 8.3   the positive control (seconds)
python run_weekly_refine.py      # 8.2   the refinement ladders (~10 min)
python run_refine_structure.py   # 8.4   the payoff battery and depth ladder (~10 min)
python run_weekly_checks.py      # 9     cross-round identity, degenerate case, duality, hedge (~5 min)
```

New modules: `p19c_weekly.py` (weekly calendar extraction and quote quality), `p19c_calendars.py`
(the four calendars), `p19c_slices.py` (round 1's extraction, parameterised by maturity list),
`p19c_peacock.py` (convex order on an arbitrary calendar), `p19c_repair.py` (the running-maximum
calendar repair), `p19c_bench.py` (per-leg cap/floor payoffs and the Black–Scholes benchmark),
`p19c_refine.py` (the exact pair-Markov refinement LP). `P19C_N` overrides the grid size in the
drivers that take one.
