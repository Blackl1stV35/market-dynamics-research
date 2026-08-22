# Results — Problem 19 applied bridge, round 2: does a dense weekly option calendar close the model-free band?

*Branch `applications/problem19-weekly-calendar`, off `applications/problem19-spx-first-test`.
Theory under test: `notes/problem19_mot_duality/attempt1.md` … `attempt7_statically_dominated_growth_costs.md`
(seven attempts, fourteen independent verification reports, all CONFIRMED — cited, **not** re-derived
here). Round 1: `applications/problem19_mot_bridge/spx_first_test.md` plus its two audits
(`spx_first_test_audit1.md`, `spx_first_test_audit2.md`, both 2× CONFIRMED). Data: the **same**
committed CBOE snapshot round 1 used (`applications/problem19_mot_bridge/data/spx_cboe_raw.json`,
pulled 2026-08-22 06:39), now including the 42 `SPXW` weekly expiries round 1 never touched. New
code: `p19c_*.py`, `run_weekly_*.py`. Machine output: `results/weekly_*`.*

---

> **PLACEHOLDER — verdict**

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

## 3. Marginal extraction on 23 slices

*(placeholder)*

## 4. The peacock check across 22 consecutive pairs

*(placeholder)*

## 5. The calendar repair

*(placeholder)*

## 6. The headline: the band on four calendars

*(placeholder)*

## 7. Disentangling: legs vs gap vs payoff geometry

*(placeholder)*

## 8. The confound-free test: same product, more marginals

*(placeholder)*

## 9. Sanity checks

*(placeholder)*

## 10. Honest audit

*(placeholder)*

## 11. What this says about practical usability today

*(placeholder)*
