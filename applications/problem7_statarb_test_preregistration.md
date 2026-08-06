# Pre-registration — testing the OU break-even data-span theorem on real data

*Branch `applications/problem7-statarb-test`. Written 2026-08-06.*

*Written AFTER (i) data acquisition and QC — reusing the verified EIA/NYMEX per-contract
settlement files from `applications/futures-execution-rigidity`
(`data/futures/eia_nymex/README.md`, `qc_report.json`), (ii) stationarity / OU-fit screening
on a designated **screening subsample** only (§3), and (iii) validation of the statistical
null against synthetic OU ground truth (§8) — and **BEFORE** any profitability quantity of any
kind has been computed on any subsample. `screen*.py` compute no PnL; `synthetic_validation.py`
touches no real data. Deviations forced by bugs or data problems will be disclosed in the
attempt write-up, not silently absorbed.*

---

## 1. The theorem under test (given, not re-derived)

`notes/problem7_statistical_arbitrage/attempt1.md`, adversarially verified 2026-08-06
(ROADMAP problem-7 row). For a spread that is exactly OU,
`dX_s = κ(μ − X_s)ds + σ dW_s`, observed on a training window of span `T` at spacing `Δ`,
with the plug-in Bertram double-threshold policy frozen at time 0 and a known round-trip cost
`c̃`, the **true** expected long-run profit rate is

```
R(T, Δ, c̃) = Π̃*(c̃) · [ 1 − 𝒜(c, κΔ)/(κT) ] + O(T⁻²),        c := c̃/s ,  s := σ/√(2κ)
𝒜(c, x)   = Q(c)·[ ¼Ψ′(c)² φ_s(x) + φ_μ(x) ],   Q = 2a*/(2a*−c),  Ψ′ = a* − c/(a*(2a*−c))
Π̃*(c̃)    = σ√(κ/π) e^{−a*(c)²/2},              a*(c) = unique root of c = 2a − 2D(a)
```

with `φ_s(x) = x coth x`, `φ_μ(x) = (x/2)coth(x/2)`, `D(a) = √2·Dawson(a/√2)`.

**This document does not question the theorem.** It is proven mathematics, independently
rebuilt and confirmed. What is under test is the *applicability* of its model to a real
series. Four falsifiable predictions:

| | prediction | source |
|---|---|---|
| **(i)** | the realised rate is **strictly positive at every finite training span** — parameter error alone cannot flip the sign | Theorem 4 |
| **(ii)** | the realised rate rises toward the oracle **as `1/(κT)`**, not as some other function of `T` | Theorem 3 |
| **(iii)** | break-even span `κT*(δ) = 𝒜(c)/δ`; at realistic costs `𝒜 ≈ 1`, so `κT* ≈ 1/δ` | Corollary 7 |
| **(iv)** | ≥ 81.9 % of the shortfall comes from the **mean** `μ̂`, ≤ 18.1 % from the scale `ŝ`, at every cost | Corollary 5 |

Prediction (iv) is the sharp one: it *inverts* the statistical-arbitrage survey's own
diagnosis (§1.1.5, "the binding constraint is that `κ` is estimable only at rate `T^{−1/2}`").

**Confound explicitly avoided.** The theorem assumes the spread is *already correctly
specified* as one OU process. It does **not** cover hedge-ratio (cointegration-vector) error,
which the verification pass flagged as "now the sharpest open item in the whole programme"
(`SYNTHESIS.md` next-step 5). Every series used below is a **fixed 1:−1 weighting of two
simultaneously quoted contracts on the same underlying** — there is no hedge ratio to estimate,
and no step of the procedure estimates one. Constructed cross-asset pairs are excluded by
design, not by convenience.

---

## 2. Instrument: the front calendar spread of four NYMEX energy futures

**Series.** `b_t := c2_t − c1_t`, the dollar spread between the second-nearest and
nearest-to-expiry official daily settlement prices, for **CL** (WTI crude), **HO** (NY Harbor
ULSD), **RB** (RBOB gasoline) and **NG** (Henry Hub natural gas). Data:
`data/futures/eia_nymex/{CL,HO,RB,NG}.csv` — EIA's public-domain republication of NYMEX/CME
official settlements, already spot-checked against famous public settlements (CL c1 =
−37.63 and c2 = +20.43 on 2020-04-20) and already validated as two genuinely separate
contract series by a last-trading-day handover regression (slope 1.000/0.883/1.027/0.860 at
computed LTDs vs ≈0 at control days). Coverage 1985/1994/2005/1994 → 2024-04-05.

**Why this and not a pairs-trading spread.**

1. **No hedge ratio.** The weights are exactly `(+1, −1)` on two contracts on one underlying,
   fixed by the contract, never estimated. This is the confound the brief names.
2. **It is a single listed instrument, not a synthetic.** CME lists the nearby/second-month
   intra-commodity calendar spread for all four of these products, and it is **TAS-eligible**
   (Trading At Settlement) on CME Globex for exactly the c1/c2 pair
   ([NYMEX_COMEX_RA1306-4](https://www.cmegroup.com/tools-information/lookups/advisories/market-regulation/NYMEX_COMEX_RA1306-4.html)).
   That is decisive for the execution model in §5: "trade at the official daily settlement" is
   not an idealisation here, it is a listed order type on the exact instrument the data measures.
3. **Real, published costs** (§6) — tick sizes and exchange fees are contractual, not assumed.
4. Four instruments, so no single-series fluke, and no selection among them (§4).

**Rejected in advance, with reasons, before any PnL was computed:**

* **CL butterfly `c1 − 2c2 + c3`** (also hedge-ratio-free). Rejected: worst OU fit of all
  candidates (κ-horizon flatness 12.6, §3) and an ACF with a bump at lag 10 > lag 5 — the
  monthly roll cycle imprinted on the series. Not an OU.
* **`log(c2/c1)`** for all four. Rejected as *primary* only: it is undefined for CL in
  April 2020 (negative settlements) so it cannot be applied uniformly. Retained as a
  robustness arm for HO/RB/NG (§9), where its diagnostics are near-identical to the dollar
  spread's.
* **Equity/ETF pairs, crypto perpetual basis.** Rejected: both require an estimated hedge
  ratio or an estimated index relationship, i.e. the uncovered error source.

---

## 3. Is it actually mean-reverting? (screening subsample only)

**Screening subsample = the chronologically first 40 % of each instrument's rows.** The
held-out 60 % is the primary test sample (§4) and no diagnostic below was computed on it.
Scripts: `applications/problem7_statarb/screen.py`, `screen2.py`, `screen3.py`
(+ `screen*_results.json`). None computes any PnL.

| | CL | HO | RB | NG |
|---|---|---|---|---|
| screening window | 1985-01-02 … 2000-09-14 | 1994-02-02 … 2006-03-08 | 2005-10-03 … 2013-02-25 | 1994-01-13 … 2006-03-08 |
| n (screening / held-out) | 3943 / 5914 | 3024 / 4535 | 1858 / 2786 | 3036 / 4555 |
| **ADF (constant), p** | **9.4e-05** | **4.8e-05** | **5.3e-07** | **9.9e-08** |
| KPSS level p | >0.10 | 0.079 | 0.024 | 0.010 |
| stationary sd `s` ($) | 0.4975 | 0.02213 | 0.06783 | 0.2105 |
| `κ` from lag-1 (half-life, d) | 0.0992 (7.0) | 0.0496 (14.0) | 0.0423 (16.4) | 0.0663 (10.4) |
| `κ_eff` from LRV (half-life, d) | 0.0225 (30.9) | 0.0320 (21.7) | 0.0856 (8.1) | 0.0491 (14.1) |
| **κ-horizon flatness** `max_h κ_h / min_h κ_h` | 6.24 | 2.51 | **1.36** | 2.03 |
| R² of month-of-year dummies on level | **0.011** | 0.252 | 0.691 | 0.298 |
| R² of trading-day-of-month dummies | 0.002 | 0.004 | 0.018 | 0.008 |
| handover-day Δb: mean/`s` (t-stat) | 0.012 (0.15) | 0.104 (1.28) | 0.221 (1.82) | −0.079 (−1.49) |
| share of total Δb variance on handover days | 0.272 | 0.474 | 0.692 | 0.154 |

**Verdict: mean reversion is real, the OU specification is not exact, and the departures are
measured rather than assumed.**

* All four reject a unit root decisively on the screening subsample. This is a genuine
  stationarity check, not an assumption.
* `κ_h := −ln ACF(h)/h` is the sharpest OU test available (flat in `h` ⟺ single OU). It is
  flat for RB (1.36) and near-flat for NG (2.03) and HO (2.51); for CL it falls from 0.0998
  (h=1) to 0.0160 (h=63), a factor 6.2 — CL is a **two-timescale** process, not one OU.
* `κ_eff := 2s²/LRV` (Bartlett, bandwidth 250 d) is reported because it, not the lag-1 `κ`, is
  what the theorem's shortfall actually depends on: `Var(μ̂) = 2s²/(κT)` is a long-run-variance
  statement. **All theory-vs-data comparisons below use `κ_eff`**; `κ_lag1` is reported beside it.
* The monthly contract handover is a *mean-zero* jump (no t-stat significant at 5 %), and there
  is no within-month (time-to-expiry) cycle in the level (R² ≤ 0.018). So the handover is a
  Lévy-type innovation, **not** a drifting mean — which is what makes the PnL rule in §5 sound.
  It is, however, a large innovation: 15–69 % of the total change variance.
* Deterministic annual seasonality is negligible for CL (0.011) and material for HO/NG/RB
  (0.25/0.30/0.69). **It is deliberately not removed**: removing it would introduce twelve
  estimated nuisance parameters, i.e. exactly the class of uncovered "extra estimated
  structure" that the hedge-ratio warning is about. It is declared as a violation and enters
  the pre-registered fidelity ranking below.

**Pre-registered OU-fidelity ranking** (mean of the ranks on the four rows: κ-flatness,
`min(κ_eff/κ_1, κ_1/κ_eff)`, month-dummy R², handover variance share), fixed here:

> **NG (1.75) ≺ HO (2.50) ≺ CL (2.75) ≺ RB (3.00)** — NG most OU-faithful, RB least.

---

## 4. Samples, spans, windows (all fixed here)

* **Primary sample:** the held-out **last 60 %** of each instrument (CL 2000-09-15…2024-04-05;
  HO 2006-03-09…; RB 2013-02-26…; NG 2006-03-09…; all ending 2024-04-05).
* **Replication sample (secondary):** the screening 40 %, run identically. Reported alongside;
  it can corroborate but **cannot upgrade** the primary verdict.
* **No selection among instruments.** All four enter the primary test. Selecting the
  most-mean-reverting would import exactly the winner's-curse mechanism the theorem's part (d)
  is about; the fidelity ranking of §3 is used only for a secondary dose-response read-out.
* **Training-span grid** (trading days): `T ∈ {40, 63, 100, 160, 250, 400, 630, 1000}`
  (≈ log-spaced, factor 1.585). In `κ_eff T` units this spans ≈ 0.9–22 (CL) to ≈ 2–49 (NG),
  covering the region where `𝒜/(κT)` is O(1) down to where it is a few per cent.
* **Evaluation length** `τ = 504` trading days (2 years); `κ_eff τ ≈ 11–43`.
* **Paired design (important).** Evaluation anchors are `e ∈ {T_max, T_max+21, T_max+42, …}`
  with `e + τ ≤ end`. **Every `T` is evaluated on exactly the same evaluation windows**, only
  the training span differs (`train = x[e−T : e]`). Differences across `T` therefore cannot be
  confounded with different market periods, and the `T`-comparison is paired.
  Anchor counts: CL 211, HO 145, NG 146, RB 62 (**564 pooled**).

---

## 5. Estimation and trading procedure (exactly as it will be coded)

Implemented in `applications/problem7_statarb/engine.py`, already written, frozen with this
document, and used for the synthetic validation of §8. The real-data driver calls it as-is;
the only piece not yet in `engine.py` is the handover-pair exclusion inside the AR(1)
*robustness* arm (the primary estimator does not need it — see below).

**Estimator (primary): sample moments on the training window.**
`μ̂ = mean(x[e−T:e])`, `ŝ = sd(x[e−T:e], ddof=1)`. Justification: (a) Theorem 1 — the policy
depends on `(κ̂, μ̂, σ̂)` *only* through `(ŝ, μ̂)`; (b) Lemma 2 — under a true OU the sample sd
has the same first-order variance as the exact MLE at every `Δ`, so the theorem's constant is
unchanged; (c) it is immune to the monthly splice, which would otherwise contaminate the
innovation variance. `κ̂` is computed (for reporting and for `ĉ` diagnostics) from the lag-1
autocorrelation over **non-handover pairs only**.
*Robustness arm:* exact Gaussian AR(1) MLE (`fit_ou`), handover pairs dropped.

**Policy (frozen at the anchor, never re-estimated).** `ĉ = c̃/ŝ`; `H = ŝ·a*(ĉ)`;
enter/reverse **short** at `μ̂ + H`, **long** at `μ̂ − H`. Position rule on the evaluation
window: `pos_t = −1 if b_t ≥ upper; +1 if b_t ≤ lower; else pos_{t−1}`, starting flat.
By Theorem 4, `2H > c̃` for every realisation — the band can never close inside the cost.

**Execution.** At the official daily settlement of the day the band is breached (TAS,
§2). Cost `k = c̃/2` per unit traded, so a reversal (2 units) costs exactly `c̃`, matching
the theorem's per-half-cycle cost.

**Handover (primary rule).** Carry the position across the handover; **set `Δb` to zero on the
handover day** (a position holder rolls at market and books no jump); charge `k = c̃/2` for
the roll whenever a position is open. This is the economically correct accounting for a
constant-maturity spread and makes it impossible for a splice to enter PnL.
*Robustness arm:* force-liquidate at the last settlement before each handover and re-enter
from flat afterwards (strictly more conservative).

**Terminal position: FORCE-LIQUIDATED at the last settlement of the evaluation window,
paying `k`.** This is not a detail — it is what makes prediction (i) non-vacuous. Every
*completed* half-cycle is deterministically profitable for **any** price path whatever, since
both fills lie outside the band (`gross ≥ 2H > c̃`). Without marking the open position to
market, "realised rate > 0" would be an arithmetic identity, not a test. All the risk in a
finite-horizon run lives in the unfinished trade, and this rule prices it.

**Read-out.** `R̂_i(T) = mean over anchors of (PnL / τ)`, and the scale-free
`ρ̂_i(T) := R̂_i(T)/ŝ_i` with `ŝ_i` the *screening-period* sd (a fixed constant, no look-ahead),
in units of "stationary sd per trading day". Pooling across instruments is on `ρ̂`.

### Assumption violations, declared in advance

| # | violation | handling |
|---|---|---|
| 1 | not a single OU (κ_h not flat; §3) | use `κ_eff`; fidelity-ranked dose-response; parametric-bootstrap OU band (§7) |
| 2 | deterministic annual seasonality (HO/RB/NG) | **not corrected** (would add estimated nuisance structure); declared, enters fidelity rank |
| 3 | monthly contract handover: large mean-zero jump | zeroed in PnL + roll cost charged (primary); forced-liquidation arm |
| 4 | non-Gaussian, heteroskedastic increments | Lemma 2 acquires a kurtosis term (attempt1 §10.7). Not corrected; the null is resampling-based, not Gaussian |
| 5 | daily monitoring, not continuous | fills overshoot the band ⇒ realised gross ≥ 2H, a *favourable* bias, present identically in the synthetic calibration ⇒ comparison stays apples-to-apples |
| 6 | finite trading horizon `τ` | attempt1 §10.4, an acknowledged open item. Quantified on synthetic in §8/V1; the theorem's `R` is the `τ→∞` limit |
| 7 | price grid: EIA publishes HO/RB to 0.001 $/gal = 10 exchange ticks | folded into the cost model (§6) as the observable execution granularity |
| 8 | parameters not constant over 1985–2024 | era robustness arm (§9) |
| 9 | overlapping evaluation windows | coverage-validated in §8/V2 — the obvious block bootstrap **failed the gate** and was replaced (§8b) |
| 10 | no funding/collateral constraint | out of scope (survey §1.1.4, OP3); declared |
| — | frozen (non-rolling) policy | **not** a violation: it is exactly the theorem's class (attempt1 §8, §10.3) |
| — | trader knows own cost exactly | **not** a violation: `c̃` is contractual (§6); Remark 4.1's fatal case does not arise |

---

## 6. Cost model — published numbers, not assumptions

`c̃` = **round-trip cost of one complete trade, in spread price units** = `2k`, where `k` is
the one-way all-in cost per unit of spread:

```
k = g  +  2 · F / (contract size)
```

* `g` = **one exchange-observable price increment**, i.e. `max(contract tick, published price
  grid)`. CL tick $0.01/bbl and NG tick $0.001/MMBtu equal the EIA grid; HO/RB have a $0.0001/gal
  tick but EIA publishes to $0.001/gal, and a fill cannot be represented finer than the data,
  so `g = 0.001` for HO/RB. Grid occupancy verified in-data (100 % of CL settlements on a
  2-dp grid; 100 % of HO/RB/NG on a 3-dp grid).
* `F` = **$1.60 per contract**, the CME/NYMEX energy-products exchange fee effective
  1 Feb 2024 (raised from $1.50); two legs per spread, hence the factor 2. *Citation honesty:*
  the fee-change notice states the per-contract figure without saying "per side"; charging it
  on each side is the standard CME convention and is the conservative reading, but it is an
  inference and is flagged as such. It is a small term anyway — 24 % of `k` for CL, 7 % for
  HO/RB, 24 % for NG — and the `0.5×`/`2×`/`4×` cost arms bracket it comfortably.

| | CL | HO | RB | NG |
|---|---|---|---|---|
| tick (contract spec) | 0.01 $/bbl | 0.0001 $/gal | 0.0001 $/gal | 0.001 $/MMBtu |
| EIA published grid | 0.01 | 0.001 | 0.001 | 0.001 |
| contract size | 1 000 bbl | 42 000 gal | 42 000 gal | 10 000 MMBtu |
| `k` one-way | 0.01320 | 0.0010762 | 0.0010762 | 0.001320 |
| **`c̃` primary** | **0.02640** | **0.0021524** | **0.0021524** | **0.002640** |
| `c = c̃/s` (screening `s`) | 0.0531 | 0.0973 | 0.0317 | 0.0125 |
| `a*(c)` | 0.436 | 0.537 | 0.366 | 0.267 |
| `𝒜(c, κ_eff Δ)` | 1.087 | 1.134 | 1.061 | 1.032 |
| predicted `κT*(δ=10 %) = 𝒜/δ` | 10.9 | 11.3 | 10.6 | 10.3 |
| **predicted `T*(δ=10 %)` in days** | **484** | **355** | **124** | **210** |
| predicted `share_s` (P4 point prediction) | 0.020 | 0.030 | 0.014 | 0.008 |

**The predicted break-even spans (124–484 trading days) sit inside the pre-registered `T` grid
{40 … 1000}**, so the design brackets the quantity it is trying to measure — this was checked
before the grid was frozen and is the reason for that grid.

Broker commissions are excluded (they are counterparty-specific, not published) and are
covered by the cost sensitivity arm: `c̃ ∈ {0.5, 1, 2, 4} × c̃_primary`, all four pre-registered
and all four reported. The `4×` arm additionally moves `c` up to 0.05–0.39, away from the
`c ↓ 0` region where attempt1 §10.2 records that the `1/T` remainder is not uniform.

---

## 7. Statistics, nulls and decision rule

Let `ρ̂_i(T)` be as in §5, `ρ̄(T)` the equal-weight mean over the four instruments.

### Nulls

* **N1 — circular moving-block bootstrap over anchors.** Block = **24 anchors = 504 trading
  days = τ**, 4 000 replications; the statistic is recomputed on each. Used for all CIs and
  one-sided p-values. Its coverage is **validated in §8/V2**, against the naive
  i.i.d.-over-anchors bootstrap which is expected to fail (overlapping windows).
  **Blocks are drawn by calendar date and applied jointly to all four instruments** (each
  instrument contributes the anchors whose dates fall in the drawn blocks). CL, HO and RB are
  three points on one petroleum curve and NG co-moves with them; resampling each instrument
  independently would destroy that cross-sectional dependence and understate the pooled
  variance — precisely the anti-conservative-null failure this repo has hit before.
  **Honest limitation:** V2 validates the *within-instrument* block bootstrap on one synthetic
  series; it does not validate the cross-instrument alignment, because a synthetic four-market
  correlation structure would itself have to be assumed. The mitigation is structural, not
  statistical: the decision rule (§7) requires the result to hold in **≥ 3 of 4 instruments
  individually**, where only the validated within-instrument bootstrap is used.
* **N2 — increment-permutation placebo.** The instrument's *entire* series is rebuilt as
  `x_0 + cumsum(permute(Δx))` — same marginal increment law, mean reversion destroyed — and the
  **whole pipeline** (fit, band, backtest) is rerun on it. 999 replications;
  `p = (1 + #{null ≥ real})/1000`. This is the honest "no exploitable mean reversion" null and
  it is what Lemma 9 (`E[PnL] = −(c̃/2)E[units] < 0` for a martingale spread) predicts about.
  **Stratified**: handover-day increments are permuted only among handover positions and
  non-handover increments only among non-handover positions, so the null preserves the monthly
  jump structure (a nuisance) and destroys only the temporal ordering (the signal).
  Its **size is validated in §8/V3** on a random-walk DGP.
* **N3 — parametric OU bootstrap (attribution, not significance).** Simulate 999 OU paths per
  instrument with `(κ_eff, μ, σ)` matched to the screening subsample, same length, same
  handover calendar; run the identical pipeline. This gives the band the curve *would* occupy
  if the OU specification were exact. It is how a failure gets attributed to
  mis-specification rather than to the theorem.

### Test statistics (primary sample; each reported for all four cost arms, primary `c̃` first)

**Primary significance null is N2 for every test**; N1 supplies interval estimates and is
secondary. This follows from §8b: N2 needs no variance estimate and was size-validated (V3),
whereas the only level-interval construction that survived coverage validation has `n_b = 2`
batches per instrument and correspondingly little power.

* **P1 — self-protection (prediction i).** For each `T`: is `ρ̄(T) > 0`?
  One-sided N2 placebo p-value (primary) **and** the N1 interval (secondary). Holm correction
  over the 8 `T`s. Also reported per instrument.
* **P2 — the `1/T` law (prediction ii).**
  * **P2a (primary shape test):** OLS of `ρ̂_i(T)` on `(1, 1/T)` gives intercept `P̂` (the
    estimated asymptote) and slope `β̂`; `â := −β̂/P̂` is the fitted span constant in days.
    Test `β̂ < 0` (equivalently `â > 0`), one-sided against the **N2 placebo distribution of
    the same slope** (primary; §8b), with the N1 batch-means-`t` interval as secondary;
    pooled and per instrument.
  * **P2b (functional form):** the same 2-parameter OLS with `f(T) ∈ {1/T, 1/√T, 1/T², −ln T}`;
    report the SSE ranking and the SSE ratios. Read-out is calibrated against the §8/V4
    distribution of the same ranking under true OU ground truth at this sample size —
    **not** against a naive "1/T must win" rule. V4 shows that rule would be badly wrong: with
    the theory exactly true, `1/√T` wins 50 % of runs and `1/T` only 22 %. P2b therefore
    **cannot on its own refute anything**; it is reported as a descriptive comparison, and only
    a result *outside* the V4 envelope (e.g. `1/T²` winning, which happens in 2 % of true-OU
    runs) is treated as evidence.
* **P3 — the break-even constant (prediction iii).** Ratio `â / â_pred` with
  `â_pred = 𝒜(ĉ, κ_eff Δ)/κ_eff` in days, per instrument; pooled statistic = median of the
  four ratios. PASS if the N1 90 % CI for the pooled ratio intersects the tolerance band
  pre-registered in §8/V4. Flagged as **not independent of P2a** — it is the same constant.
  **The band must be calibrated, not theoretical**, and this is not a hedge: `𝒜/(κT)` is the
  *asymptote*, and §8/V0 shows the true shortfall is only ~46 % of it at `κT = 1.8`, ~76 % at
  `κT = 4.5`, ~99 % at `κT = 45`. A straight-line fit in `1/T` over a grid that includes small
  `T` therefore under-states `â` even when the theory is exactly true, and the finite-`τ`
  terminal-liquidation drag (§8/V1) biases it again. V4 runs the *identical* estimator on
  synthetic data where the answer is known, so the band absorbs both biases by construction.
  Sensitivity arm: the same fit restricted to `T ≥ 100`.
* **P4 — channel decomposition (prediction iv).** Three policy variants on the *same* anchors:
  `full` (both from span `T`), `mu` (`μ̂` from `T`, `ŝ` from `T_max`), `s` (`ŝ` from `T`, `μ̂`
  from `T_max`); reference = `full` at `T_max`. Shortfalls
  `Δ_μ(T) = R̂(ref) − R̂(mu, T)`, `Δ_s(T) = R̂(ref) − R̂(s, T)`, and
  `share_s(T) = Δ_s/(Δ_s + Δ_μ)`. Pre-designated read-out at `T = 100`, and averaged over
  `T ∈ {63, 100, 160}`. Theory: `share_s ≤ 0.181` at every cost; point predictions here are
  0.008–0.030 (§6), so `Δ_s` is small and its *ratio* will be noisy — possibly negative.
  **Primary read-out is therefore the ordering `Δ_μ > Δ_s`, tested one-sided on the paired
  bootstrap difference `Δ_μ − Δ_s`**, which is well behaved even when `Δ_s ≈ 0`. `share_s`
  and its CI are reported as the secondary, quantitative read-out. This is the prediction that
  inverts the survey's own diagnosis, so it is the one worth getting right.

### Decision rule (fixed now)

* **CONFIRMING:** P1 rejects (N2, Holm-corrected) at ≥ 6 of 8 `T`s pooled **and** in
  ≥ 3 of 4 instruments; **and** P2a's pooled slope is negative with N2 p < 0.05; **and** P4's
  pooled `Δ_μ − Δ_s` is positive with N2 p < 0.05. (`share_s` is *not* in the decision rule:
  §8/V4 shows it is unidentified at this sample size.)
* **REFUTING (of the applicability, not the theorem):** pooled `ρ̄(T) ≤ 0` with the N1 90 % CI
  excluding positive values at ≥ 5 of 8 `T`s, **or** P2a's pooled slope is positive with
  N2 p < 0.05 (rate *falls* with more training data — the opposite of the theorem, and V4
  shows the slope is negative in 400/400 true-OU runs, so this would be a real signal).
* **AMBIGUOUS:** anything else — including the expected-and-interesting case where P1 passes
  but P2a is indistinguishable from flat.
* **Attribution, mandatory in every branch.** Whatever the outcome, the real curve is plotted
  against the N3 parametric-OU band and against the §3 fidelity ranking. A prediction that
  fails on real data *and* succeeds on N3 synthetic data calibrated to the same instrument is
  a failure of the **OU specification**, not of the theorem. A prediction that fails on N3 too
  is a failure of the *test design* and invalidates that read-out. This split is what the
  whole design exists to make possible.
* **A negative result is a result** and will be written up as such, with the same detail.

---

## 8. Null and pipeline validation on synthetic ground truth — RUN FIRST

`applications/problem7_statarb/synthetic_validation.py` (+ `_results.json`, `.log`). Uses no
real data. DGP: OU with `κ = 0.045/day` (half-life 15.4 d, the screening range),
`σ = 1`, sample length 5 000 days, the same `T` grid, `τ = 504`, anchor step 21 — i.e. the
real design's geometry. Two cost levels `c ∈ {0.03, 0.12}` bracket the real `c` (0.013–0.097).

**Engine cross-check (before anything else).** `engine.py`'s oracle side was checked against the
constants published in `attempt1.md`, which were produced by different code:
`𝒜(1e-4) = 1.0012557` (attempt1 1.0012557), `𝒜(0.01) = 1.0275045` (1.02750),
`𝒜(20) = 102.0001044` (102.0001), `𝒜(50) = 627.0000026` (627.0000),
`𝒜(200) = 10002.0000000` (10002), `sup_c Ψ′ = 0.941569 at c = 3.038547` (identical),
`max_c 𝒜/Q = 1.221638` (identical), `max_c share_s = 0.1814` (18.1 %). Every quoted digit
agrees.

| gate | PASS criterion | result | |
|---|---|---|---|
| **V0** — pipeline reproduces Theorem 3 (exact long-run-rate formula, 20 000 independent training draws per cell) | `𝒜_emp/𝒜_theory ∈ [0.95, 1.05]` at `T = 1000` | **0.976** at both `c = 0.03` and `c = 0.12` | **PASS** |
| **V1** — finite-`τ` + terminal-liquidation bias | reported, not gated | see below | — |
| **V2** — coverage of the interval construction under the real overlapping design | 90 % CI covers the independent-window truth in **[0.85, 0.95]** | **0.725–0.775** (block 24); naive i.i.d. **0.255–0.630** | **FAIL → fixed, §8b** |
| **V3** — size of the increment-permutation placebo on a random-walk DGP | not anti-conservative: rejection rate at nominal 5 % **≤ 0.12** | **0.000–0.033** across the 8 spans (30 paths) | **PASS** |
| **V4** — recovery / power at the real sample size; **sets P3's band and P2b's read-out** | reported | see below | — |

**V0 / V1 detail** (`𝒜_emp/𝒜` and `R/Π̃*` at `T = 40, 63, 100, 160, 250, 400, 630, 1000`):

```
V0 (exact long-run rate)  c=0.03: 0.493 0.626 0.749 0.831 0.869 0.922 0.936 0.976
                          c=0.12: 0.482 0.617 0.738 0.824 0.867 0.922 0.944 0.976
V1 (tau=504 backtest)     c=0.03: 0.681 0.735 0.795 0.855 0.888 0.919 0.936 0.949
                          c=0.12: 0.663 0.717 0.782 0.842 0.876 0.908 0.927 0.942
```

The `1/T` law is an asymptote approached **from below**: at `κT = 1.8` the true shortfall is
only 48 % of `𝒜/(κT)`. The finite-`τ` backtest with forced terminal liquidation then costs a
further ~5 pp at large `T`. Together these halve the *measured* constant: on synthetic data
where the answer is known exactly, the fitted `â` is **12.2 d** (`c=0.03`) and **12.8 d**
(`c=0.12`) against `â_pred = 𝒜/κ =` 23.5 d and 25.7 d. **This is why P3's band is calibrated
rather than theoretical.**

**V4 detail** (`c = 0.12`, 400 independent 5 000-day paths, full real-design geometry):

* `â` quantiles (5/25/50/75/95 %) = **8.35, 11.07, 12.75, 14.26, 16.92 days**;
  `â_pred = 25.68 d`. Ratio `â/â_pred` quantiles (5/50/95 %) = **0.325 / 0.496 / 0.659**.
  ⇒ **the P3 tolerance band is fixed at [0.33, 0.66]**, and a real-data ratio near 0.5 is what
  "the theory holds" looks like through this estimator.
* `frac(slope < 0) = 1.000` (400/400). **P2a has essentially full power at this sample size** —
  so a non-negative slope on real data would be a real signal, not noise.
* SSE-winner counts among the four functional forms, **under true OU ground truth**:
  `1/√T` **202**, `−ln T` **100**, `1/T` **89**, `1/T²` **9**. So the true `1/T` form wins only
  **22 %** of the time and `1/√T` wins **half**. A rule of the form "`1/T` must win" would have
  rejected a true theory in 78 % of runs. P2b is therefore read **only** against this
  distribution, and "`1/√T` won on real data" is *not* evidence against the theorem.
* `share_s` quantiles (5/50/95 %) = **−0.841 / −0.012 / +0.215** against a theoretical 0.034.
  **`share_s` is unidentified at this sample size.** Recorded as a hard limitation: P4's
  quantitative read-out cannot discriminate 0.034 from 0.18, and only its *ordering* read-out
  (`Δ_μ > Δ_s`) carries information. The power of that ordering test is measured in §8b.

### 8b. Gate V2 failed — the fix, re-validated

`applications/problem7_statarb/synthetic_validation2.py` (+ `_results.json`, `.log`), run
before any real-data number. The round-1 diagnosis: with 167 anchors and a block of 24 the
bootstrap has only ~7 effective blocks, so the *variance estimate itself* is noisy, and a
percentile interval does not charge for that. Two families were compared at blocks
{12, 24, 48, 72, 96}: (a) the percentile circular-block bootstrap, (b) a **non-overlapping
batch-means Student-`t` interval** (`mean ± t_{0.95, n_b−1}·se(batch means)`), which does
charge for it.

Measured coverage of a nominal-90 % interval, 200 independent 5 000-day OU paths, at
`T = 40 … 1000` (MC s.e. ≈ 0.025):

```
                        percentile block bootstrap      batch-means Student-t
block 12  (n_b = 13)    0.785 … 0.655                   0.835 … 0.685
block 24  (n_b =  6)    0.780 … 0.715                   0.865 … 0.805
block 48  (n_b =  3)    0.780 … 0.710                   0.880 … 0.840
block 72  (n_b =  2)    0.740 … 0.690           **0.910 0.885 0.900 0.885 0.895 0.890 0.885 0.850**
block 96  (n_b =  1)    0.680 … 0.640                   undefined
```

**The percentile block bootstrap never reaches 0.85 at any block length** — it is
structurally anti-conservative for a level statistic on one overlapping-window path, because
it does not charge for the noise in its own variance estimate. It is **discarded**.

> **N1 is redefined, and this is the frozen definition:** the **non-overlapping batch-means
> Student-`t` interval**, `mean ± t_{1−α/2, n_b−1} · sd(batch means)/√n_b`, with
> **block = 72 anchors (1 512 trading days ≈ 6 years, `n_b = 2` per instrument)** — the only
> construction whose measured coverage lies in [0.85, 0.95] at **every** span (0.850–0.910).
> The **block = 48** variant (`n_b = 3`, coverage 0.840–0.880, i.e. 2–6 pp under-covering) is
> reported alongside as the higher-power secondary, with that under-coverage stated at the
> point of use. Both are used for *level* statistics.

**Two consequences, accepted in advance.**

1. `n_b = 2` per instrument is brutally few, so P1's level CIs will be wide. That is the price
   of validity, and it is the honest reading of what four overlapping-window energy-spread
   histories actually contain. Pooling four instruments gives 8 batches for the pooled
   statistic (fewer in effective terms, since CL/HO/RB share a curve).
2. **V2 validated a *level* statistic. P2a's slope and P4's `Δ_μ − Δ_s` are *paired contrasts*
   across `T` on the same anchors, a different and much better-behaved object whose interval
   was not separately coverage-validated.** For those, **the N2 increment-permutation placebo
   is the primary significance null** — it is assumption-free (it resamples the actual series
   through the entire pipeline) and needs no variance estimate at all. The batch-means-`t`
   interval is reported as secondary. The placebo's size was validated for the level statistic
   (V3); its size for the *slope* statistic will be computed from the same 999 permutations
   during the real-data run and reported next to the result, before the result is interpreted.

**V4b — power of P4's ordering read-out** (`Δ_μ > Δ_s` at `T = 100`, true OU, 300 paths, real
design geometry):

```
frac(Delta_mu > Delta_s) = 0.997   (299/300)
Delta_mu  5/50/95%  =  0.00476  /  0.01635  /  0.02787
Delta_s   5/50/95%  = -0.00559  / -0.00049  /  0.00418
```

**P4's ordering read-out has ~99.7 % power**, even though `share_s` itself is unidentified.
Under true OU the `μ̂` channel costs a clearly positive amount while the `ŝ` channel costs
essentially nothing (median `Δ_s = −0.0005`, i.e. indistinguishable from zero — as the theory's
3.4 % share predicts). **This makes P4 the sharpest of the four tests, and it is the one that
inverts the survey's own diagnosis.** A real-data finding of `Δ_s ≈ 0 < Δ_μ` is what
corroboration looks like; a finding of `Δ_s > Δ_μ` would be a clean refutation of Corollary 5
as applied here.

---

## 9. Robustness arms (pre-registered; reported always; cannot upgrade the primary verdict)

1. `τ ∈ {252, 756}` trading days.
2. Estimator = exact AR(1) MLE (handover pairs dropped) instead of sample moments.
3. Handover = forced liquidation before each roll instead of carry-and-zero.
4. Cost `c̃ ∈ {0.5, 2, 4} × c̃_primary`.
5. Replication on the screening 40 % sample.
6. Anchor step 5 and 63 trading days.
7. Era split at the median anchor date; and 2020 excluded (COVID; CL's negative settlements).
8. `log(c2/c1)` spread for HO/RB/NG.
9. `κ_eff` Bartlett bandwidth ∈ {63, 126, 500} instead of 250.
10. P2a/P3 curve fit restricted to `T ≥ 100` (drops the two spans where the `1/T` asymptote is
    furthest from the exact shortfall — see §8/V0).

---

## 10. Disclosures

* **Prior use of this data in this repo.** `applications/futures-execution-rigidity` round 2
  used the same four files, for a *different* observable: event-window sums of `Δb` around
  index-roll calendar phases (an N-player execution-game prediction). It found a roll-window
  push-then-revert effect concentrated in 1995–2012 and absent in 2014–2024. Nothing in that
  work examined the stationarity, the OU fit, the unconditional level distribution or the
  profitability of a band policy on `b`, and none of its statistics is reused here. The overlap
  is disclosed because it is real: this is the second question asked of one dataset, and the
  §3 screening/hold-out split does not protect against knowledge carried over from that thread.
  What *is* carried over and is load-bearing: the handover calendar and the `is_handover`
  flag, both independently validated there against the CME rulebook.
* **The design used screening-period `κ̂`.** The `T` grid and `τ` were chosen so that the
  predicted `T*(δ=10 %)` (§6) falls inside the grid; that calculation used screening-subsample
  estimates. It is disclosed rather than avoided — no profitability quantity entered it.
* **Reproducibility.** Seeds fixed (`20260806` for the synthetic validation; the real-data run
  will use `20260807`). Replication counts: N1 4 000, N2 999, N3 999. All results, including
  the ones that do not support the theory, are written to
  `applications/problem7_statarb/results/` as JSON and committed.
* **Multiplicity.** The primary verdict rests on the pooled statistic at the primary cost arm
  only, Holm-corrected across the 8 training spans. Instrument-level results, the other three
  cost arms and every item in §9 are secondary and cannot upgrade the verdict.

---

## 11. What this can and cannot establish

* It **cannot** confirm or refute the theorem: that is settled mathematics with a matching
  minimax lower bound. It tests whether a real, hedge-ratio-free, mean-reverting instrument
  behaves the way the theorem says an OU one must.
* A **CONFIRMING** outcome would be the first empirical corroboration of the
  `R = Π̃*[1 − 𝒜/(κT)]` law and — via P4 — the first real-data evidence that the binding
  estimation constraint in mean-reversion trading is the **long-run mean**, not the reversion
  speed, inverting the received diagnosis.
* A **REFUTING** outcome localises the failure: given Theorem 4 (estimation error on a
  correctly specified OU cannot flip the sign) and part (d) (a larger search universe helps),
  the surviving explanations are model **mis-specification**, a finite trading horizon, a
  hurdle rate, or under-estimating one's own cost. §5's cost model removes the last, §8/V1
  measures the third, and N3 + the fidelity ranking discriminate the first — which would push
  the programme straight at the hedge-ratio/mis-specification item that `SYNTHESIS.md` already
  names as the sharpest open question.
* Sample-size honesty: 564 pooled anchors drawn from 17 790 trading days across four
  correlated energy markets. The effective number of independent 2-year evaluation windows is
  roughly 35, not 560, which is why N1's block length equals `τ` and why its coverage is
  validated rather than assumed.

---

*Frozen on commit. Any change after this commit is an amendment, dated and appended, and the
original text is not edited.*
