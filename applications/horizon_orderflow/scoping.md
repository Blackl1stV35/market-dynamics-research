# OP1 applied — stage-1 scoping: does the horizon-structure theory predict the real flip?

**Date:** 2026-08-04.
**Branch:** `applications/horizon-structure-orderflow`.
**Theory under test:** `notes/problem1_horizon_structure/attempt1.md` (fast layer,
eq. 4.1) and `attempt2_masking_lemma.md` (Theorem 1 / Theorem 6). Both are taken as
given and correct; nothing here re-derives or disputes their mathematics.
**Verdict: NO-GO.** Do not proceed to a fuller pre-registered test on this data class.

---

## 0. One-paragraph answer

Four years of genuine 1-minute signed taker order flow on BTCUSDT and ETHUSDT give a
clean, well-identified measurement of the order-flow memory *exponent*
(γ ≈ 0.5–0.6, squarely Lillo–Mike–Farmer) but **no identifiable measurement of the
order-flow memory *cutoff* τ_m** — the sign ACF is a power law from 1 minute to
~1 day with no exponential cutoff and then a flat pedestal, so τ_m is pinned only to
within a factor of ~10³. Since attempt1's eq. (4.1) gives h₁\* = τ_m·O(1), the
theory's predicted flip horizon is correspondingly indeterminate over 2–3 orders of
magnitude (BTC: 123 min … 262,651 min). Independently and more decisively, the
theory's fast layer **structurally forces momentum (A > 0) at the shortest horizons**,
whereas the measured A(ℓ) is **negative at every horizon from 1 to 1940 minutes in BTC**
and negative from 1 to 85 minutes in ETH — so the flip the formula describes (the
top of an initial momentum band) *does not exist in the data at all*. Both
pre-registered NO-GO triggers fire. The one genuinely positive finding is that
attempt1's own **Proposition 2 (the scale-free no-go) is empirically corroborated**:
real order flow is scale-free over the accessible range, and Proposition 2 then
correctly predicts that no horizon can be extracted from it.

---

## 1. What was actually tested, and a correction to the task framing

The task asked for "the first reversal-to-momentum flip". attempt1 §6 states the sign
sequence as

    momentum (ℓ < h₁*) → reversal (h₁* < ℓ < h₂*) → momentum (h₂* < ℓ < h₃*) → reversal

so **h₁\* is momentum→reversal**, not reversal→momentum. The reversal→momentum flip is
h₂\*, which attempt1's own table (§6) shows depends on τ_c, κ_f, τ_f — impact-truncation
and trend-follower parameters that are *not* measurable from order flow. h₁\* is the
only flip attempt1 derives from order-flow primitives alone, and by attempt2's
Theorem 6 it is the only one that is *unconditionally* safe from the masking pathology
(the fast layer has a single θ-crossing). So h₁\* is the right and only target, and it
is what was tested.

    h₁* = τ_m √((1−μ)/μ),  μ = (c_β z + z²)/(1 + 2c_β z + z²),
    z = (τ_G/τ_m)^β,  c_β = cos(πβ/2),  β = (1−γ)/2                    [attempt1 (4.1)]

A useful property, confirmed numerically here: (4.1) is **stiff in τ_G**. Over
τ_G/τ_m ∈ [2, 3000] and γ ∈ [0.45, 0.60], h₁\*/τ_m moves only over [0.32, 0.93] — a
factor 2.9 for a factor 1500 in τ_G. The theory's
real empirical content is therefore the sharp claim **"the first flip sits just below
the order-flow memory cutoff τ_m"**, and the test reduces almost entirely to measuring
τ_m and locating the flip.

Everything is in **minutes**. Crypto trades 24/7, so calendar minutes are trading
minutes and there is no session-clock ambiguity — one reason this data class was
attractive for the test.

---

## 2. Data

Binance spot klines, public keyless REST `GET /api/v3/klines`, `interval=1m`,
paginated at `limit=1000` (endpoint parameters re-verified against a live response,
field layout not assumed — see `fetch_klines.py`).

| | BTCUSDT | ETHUSDT |
|---|---|---|
| span | 2022-08-04 → 2026-08-04 | same |
| bars fetched | 2,103,761 | 2,103,761 |
| longest contiguous run used | 1,769,843 min (3.36 y) | 1,769,843 min (3.36 y) |
| gaps > 1 min | 1 (a single 81-min outage) | 1 |

Field 9, `takerBuyBaseAssetVolume`, is the aggressor-side volume known to the matching
engine, so

    q_t = (2·takerBuy_t − volume_t) / volume_t  ∈ [−1, 1]

is **genuine trade-direction data**, not a Lee–Ready or tick-rule proxy. This is the
measurement that did not exist anywhere in this program before now.

Preprocessing: returns r_t = Δ log(close) are **demeaned** (drift injects a spurious
+μ²ℓ² momentum term into A(ℓ)); flow is **diurnally deseasonalised** (minute-of-day
mean removed — crypto is 24/7 but taker imbalance has a deterministic Asia/US profile
which otherwise puts a 1440-min ripple and a constant pedestal into C_q). Returns are
*not* deseasonalised: the diurnal pattern there is in volatility, which does not enter
A(ℓ).

---

## 3. Pipeline validation first (so a NO-GO cannot be a bug)

`test_core.py` reproduces attempt2's Lemma 2 constants (∫N = 0.69314718075 vs ln 2,
relative error 2.8·10⁻¹⁰; ν₋ = 0.608180 at y = 1.4964; ν₊ = 1.817963 at y = 0.78174;
ν(0) = 0.821908 — all matching attempt2 §2 to the digits it quotes), and checks the
A(ℓ) identity against a direct product estimator.

`test_pipeline.py` runs the **whole measurement chain on synthetic data generated by
attempt1's own fast layer** (γ = 0.4, τ_m = 300, τ_G = 50, β = 0.3):

| route to the flip horizon | result (min) |
|---|---|
| C: truth spectrum | 606.8 |
| A: spectrum rebuilt from the *fitted* primitives | 566.1 |
| B: nonparametric \|T̂\|²Ŝ_qq | 706.7 |
| D: direct sample A(ℓ) of the simulated returns | 680.9 |
| **theory's own h₁\* — closed form (4.1)** | **398.5** (true params) / 341.4 (fitted) |
| **theory's own h₁\* — exact θ-root** | **420.3** (true) / 413.8 (fitted) |

Two things follow, both used below.

1. **The pipeline works**: four independent routes agree within ±17%, τ̂_m = 317 vs 300,
   γ̂ = 0.403 vs 0.400, and the additive decomposition A_data = A_flow + A_resid holds to
   2·10⁻¹⁴.
2. **The formula's intrinsic accuracy floor is ≈ 0.4 nats** (a factor ~1.5): (4.1)
   undershoots the true A-flip by 606.8/398.5 = 1.52 *even on data generated by the
   theory itself*. This is consistent with attempt1's own claimed 10–30% and attempt2
   §6's 0.1–0.4 nats. Any real-data comparison must be judged against this floor, not
   against zero.
3. τ_G was recovered as 196 vs a true 50 — a 4× error — yet h₁\* moved only 14%,
   confirming the stiffness argument of §1.

---

## 4. (a) The measured order-flow primitives

### γ — measured cleanly

| estimator | BTC | ETH |
|---|---|---|
| model-free log-log slope of C_q over lags 1–512 min | **0.575** | **0.620** |
| (F1) Matérn fit to Welch S_qq (+ white floor) | 0.571 | 0.484 |
| truncated-power-law ACF fit (+ floor) | 0.493 | 0.407 |
| sign-only flow, ACF fit | 0.603 | 0.563 |

γ ≈ 0.4–0.62, centred on ~0.55. This is a real result: the Lillo–Mike–Farmer
order-flow long-memory exponent, measured for the first time in this program on
genuine (non-proxy) crypto taker flow, and it lands where the equity literature puts
it. ρ_q(1) = 0.121 (BTC) / 0.101 (ETH); the ACF is a clean power law over roughly three
decades of lag.

### τ_m — NOT identified, and this is structural

| estimator | BTC τ_m (min) | ETH τ_m (min) |
|---|---|---|
| (F1) Matérn spectral fit + floor | **300,000** ← *at the fit's upper bound* | 14,744 |
| (F1) Matérn spectral, no floor | **300,000** ← *bound* | **300,000** ← *bound* |
| truncated power law + floor, lags ≤ 10⁴ | 348 | 318 |
| truncated power law, no floor | **300,000** ← *bound* | 4,510 |
| sign-only flow | 51,381 | 37,746 |

Spread: **~10³×** for BTC, ~10²× for ETH. The reason is visible directly in the ACF:

    BTC ρ_q(k):  k=1 .121 | 10 .041 | 120 .0128 | 720 .0038 | 2880 .0037
                 | 11520 .00125 | 46080 .00111

i.e. a power law out to ~10³ min and then a **flat pedestal that does not decay out to
32 days**. There is no exponential cutoff in the data. (F1)'s Matérn form
S_u = c_u(τ_m⁻² + ω²)^{(γ−1)/2} is therefore misspecified: fits either run to the
parameter bound (no cutoff) or, once a constant floor is added to absorb the pedestal,
place τ_m at the *knee between the power law and the pedestal* (~200–350 min), which is
a different object. Nothing selects between these readings on statistical grounds.

**This is the empirical bite of attempt1's own Proposition 2.** Prop 2 says every flip
horizon must be proportional to a *dimensionful* cutoff, because γ and β are
dimensionless. The data says the accessible order-flow statistics are scale-free — the
exponent is sharp, the scale is absent. So the theory's premise for having no answer in
the scaling regime is *confirmed*, and the theory correctly predicts its own
inapplicability here. That is an internally consistent outcome, and it is not a
criticism of the mathematics; it is a statement about what order-flow data can supply.

### τ_G, β — not measurable at all

| | BTC | ETH |
|---|---|---|
| τ_G fit | 1,000,000 ← *at bound* | 1,000,000 ← *at bound* |
| β fit | 0.536 | 0.574 |
| fit rms (relative) | **0.665** | **0.668** |
| r–q coherence, median | 0.174 | 0.141 |
| r–q coherence, ω < 10⁻³ | 0.045 | 0.008 |
| share of return variance explained by flow | 22.3% | 18.7% |

The (F2) form T(ω) = G_∞(1 + (iωτ_G)^β) does not describe the empirical transfer
function T̂ = Ŝ_rq/Ŝ_qq: residuals are ~67% of |T|, and τ_G runs to the bound. Because
h₁\* is stiff in τ_G this does not by itself sink the test, but it does mean **one of the
two cutoffs the theory needs is unmeasured and the other is unidentified**.

### (F3), the imposed diffusivity balance, is violated

| | BTC | ETH |
|---|---|---|
| β measured | 0.536 | 0.574 |
| β implied by (F3), (1−γ)/2 | 0.215 | 0.258 |
| γ implied by measured β, 1 − 2β | **−0.073** | **−0.147** |

The measured β is ~2.4× the balance value, and the γ it implies is negative, i.e.
outside the admissible range γ ∈ (0,1) entirely. attempt1 flags (F3) as IMPOSED, not
derived (its §4.1 (F3), inherited as survey OP4). In this data it does not hold. The
consequence is worked out in §6 below and it matters.

---

## 5. (b) The theory's predicted flip horizon

Feeding the measured primitives into (4.1):

| symbol | τ_m source | τ_m | γ | τ_G | ordering | **h₁\* predicted** |
|---|---|---|---|---|---|---|
| BTC | spectral | 300,000 | 0.571 | 10⁶ | I | **262,651 min** (182 d) |
| BTC | ACF | 348 | 0.493 | 10⁶ | I | **123 min** |
| ETH | spectral | 14,744 | 0.484 | 10⁶ | I | **8,386 min** (5.8 d) |
| ETH | ACF | 318 | 0.407 | 10⁶ | I | **92 min** |

Sensitivity confirms the prediction is driven by τ_m and almost nothing else: for BTC,
τ_G ×10 or ÷10 moves h₁\* only from 203,766 to 338,698 (a factor 1.7 for a factor 100 in
τ_G), whereas τ_m ×2 moves it by ×2.16.

**The prediction is an interval spanning 2130× (BTC) and 91× (ETH).** That interval is
wider than the entire horizon range over which A(ℓ) can be measured with this sample.
Before any comparison with data, the theory has already failed to make a prediction.

---

## 6. (c) The actually-measured flip

A(ℓ) = Cov(p_{t+ℓ}−p_t, p_{t+2ℓ}−p_{t+ℓ}), exactly attempt1's Definition 1, by the
direct overlapping product estimator on demeaned returns, cross-checked against the
independent ACF route: flip locations agree to 0.25% at 2016 vs 2021, 0.1% at 86.9 vs
87.0, 0.03% at 704.8 vs 704.6, 0.07% at 1605 vs 1606, 0.06% at 2789 vs 2788, and 2.9%
/ 5.4% at the two longest (54,734 vs 53,170 and 58,518 vs 55,368, where only ~15
independent windows remain).

Normalised ρ(ℓ) = A(ℓ)/V(ℓ), full sample, at actual grid horizons:

**BTC** — negative at **every one of the 62 log-spaced horizons from ℓ = 1 to ℓ = 1940**:

    ℓ:      1      5     31    104    315   1059   1295   1940 | 2146   5887  32744
    ρ:  -.0026 -.0167 -.0140 -.0115 -.0079 -.0460 -.0526 -.0044| +.0064 +.0206 +.1356

**ETH** — negative at all 31 horizons from ℓ = 1 to ℓ = 85:

    ℓ:      1      5     31     94    211    639   1171   1585 | 1753   2626   29600
    ρ:  -.0172 -.0149 -.0080 +.0022 +.0169 +.0085 -.0350 -.0011| +.0069 +.0036 +.1365

Sign changes (full sample, direct estimator):

| | flips (ℓ, from, to) |
|---|---|
| BTC | 2016 (−→+), 54,734 (+→−) |
| ETH | 87 (−→+), 705 (+→−), 1605 (−→+), 2789 (+→−), 4325 (−→+), 58,518 (+→−) |

**The shortest-horizon sign is REVERSAL in both symbols.** The theory's fast layer
requires the opposite, structurally and in *both* orderings. From attempt1 §4.2, as
ω → ∞:

    θ_u → 2β − 2β(ωτ_m)^{−2},   θ_T → −2β + 2β c_β (ωτ_G)^{−β}
    ⟹  θ(ω) ≈ 2β c_β (ωτ_G)^{−β} − 2β (ωτ_m)^{−2} → 0⁺   since β < 2,

so the high-frequency band is a momentum band for *any* τ_m, τ_G, and by attempt2
Theorem 6 (single crossing ⟹ no masking) that first flip cannot be hidden in A. There
is therefore no escape via masking, via ordering, or via parameter choice.

Nor via "h₁\* is below one minute": h₁\*/τ_m ≥ 0.32 across the whole plausible range and
τ_m ≥ ~200 min on *every* estimator, so h₁\* ≳ 70 min. The initial momentum band should
be tens-to-hundreds of minutes wide and is simply not there. (An advocate would need
τ_m ≲ 3 min, which is flatly incompatible with a flow ACF still at ρ_q = 0.12 at lag 1
and following a power law out to ~10³ min.)

### Is the short-horizon reversal just microstructure noise?

Declared in advance as the main misspecification risk, and checked. Along the way this
turned up **an error in attempt1's (P1)**:

> attempt1 §2 (P1): "A(ℓ) is invariant under S_r → S_r + const: white noise —
> including microstructure news noise and **any i.i.d. pricing-error component** —
> contributes nothing to A at any horizon."

The parenthetical is wrong. An i.i.d. pricing error in the *log price* (the standard
microstructure-noise model) makes **returns** MA(1), not white, so S_r gains
2σ_ε²(1−cos ω), not a constant. Its effect on A is exact and easy to state: lag 1
enters A(ℓ) with weight ℓ − |1−ℓ| = **1 for every ℓ**, so i.i.d. price noise adds the
constant **−σ_ε² to A(ℓ) at every horizon**. It is a flat negative pedestal under A,
not a short-horizon-only effect, and it manufactures both a spurious short-horizon
reversal band and a spurious reversal→momentum flip where the true |A| outgrows σ_ε².
(P1) kills noise that is white *in returns*; i.i.d. error in *price* is not.

That gives an exactly noise-immune estimator: restrict the A-sum to lags ≥ 2. It
removes the entire i.i.d.-price-noise contribution while discarding only the genuine
C(1), whose weight is 1 out of a total ℓ². It can only push A *upward*, i.e. toward the
momentum the theory needs — so if the sign stays negative the refutation is airtight.

| | ρ(2) | ρ(5) | ρ(10) | first flip |
|---|---|---|---|---|
| BTC, all lags | −.0089 | −.0167 | −.0165 | 2021 (−→+) |
| BTC, **lags ≥ 2** | −.0076 | −.0162 | −.0163 | 2021 (−→+) |
| BTC, lags ≥ 6 | — | −.0045 | −.0103 | 2020 (−→+) |
| ETH, all lags | −.0084 | −.0149 | −.0067 | 87 (−→+) |
| ETH, **lags ≥ 2** | +.0004 (t = 0.06) | −.0114 | −.0049 | 86 (−→+) |

BTC's short-horizon reversal is essentially untouched — it is genuine multi-lag mean
reversion, not a lag-1 pedestal (a pedestal would give A = const, i.e. |ρ| ∝ 1/ℓ,
decaying; instead |ρ| *grows* from ℓ = 1 to ℓ = 7). ETH's ℓ = 2 value becomes
statistically zero (t = 0.06), and ℓ = 5 onward stays negative. Neither shows the
required momentum band.

Chunk bootstrap (32 chunks of 45 d; 8 chunks of 154 d), lags ≥ 2: BTC sign at the
shortest horizon is negative with t = −2.02 (32 chunks) / −1.99 (8 chunks), and 62% /
88% of chunks negative. Per calendar year, BTC's A(ℓ) is negative at ℓ = 2 and ℓ = 5 in
**all four years**.

### The calibrated model does not produce the observed flips either

Building the model spectrum |T̂|²Ŝ_u from the *fitted real* primitives and computing its
A(ℓ) gives sign(A) = −1 at ℓ = 2, 5, 30, 300, 1000 for both symbols and both τ_m
readings — no flip at all. The reason is (F3)'s failure: the high-frequency limit of θ
is (1−γ) − 2β = **−0.644** (BTC) / **−0.632** (ETH) instead of 0⁺, so the calibrated
spectrum is monotone and, by attempt2's Corollary 3.3, has constant-sign A. The exact
θ-root routine returns `None` with the measured β, confirming no root exists.

So both readings fail, in opposite directions:

- **theory as specified** (with (F3) imposed): predicts momentum at short ℓ → data says
  reversal. Refuted.
- **model calibrated to the data** (β free, (F3) dropped): predicts monotone reversal
  and *no flip anywhere* → data has 2 (BTC) and 6 (ETH) flips. Refuted.

---

## 7. (d) Comparison, against the frozen decision rule

The pre-registered rule (frozen in `measure_real.py`'s header before the script was run
on real data):

> GO if the qualitative pattern is right (A > 0 below the flip, A < 0 above) **and**
> d := |ln(h₁\*_measured / h₁\*_predicted)| ≤ 1.0 for at least one symbol and ≤ 2.3 for
> both. MARGINAL if d ≤ 2.3 for both. **NO-GO if d > 2.3 for either, or the sign
> pattern is inverted, or no flip exists.**

**Trigger 1 — the sign pattern is inverted / the flip does not exist.** h₁\* is by
definition the top of the initial momentum band. In BTC that band does not exist
(ρ < 0 from ℓ = 1 to 1940); in ETH it does not exist either (ρ < 0 from ℓ = 1 to 85).
There is no measured h₁\* to compare. NO-GO.

**Trigger 2 — the numbers, if one insists on comparing to the first +→− flip anyway
(BTC 54,734 min, ETH 705 min):**

| symbol | τ_m source | h₁\* predicted | first +→− measured | **d (nats)** |
|---|---|---|---|---|
| BTC | spectral | 262,651 | 54,734 | 1.57 |
| BTC | ACF | 123 | 54,734 | **6.10** |
| ETH | spectral | 8,386 | 705 | 2.48 |
| ETH | ACF | 92 | 705 | 2.04 |

Even taking the *most favourable* τ_m per symbol — which is post-hoc cherry-picking,
and requires using a **different estimator for each symbol** (spectral for BTC, ACF for
ETH) — the best achievable is d = 1.57 and 2.04. Both miss the pre-registered GO bar of
1.0, and both are 4–5× the pipeline's own 0.4-nat accuracy floor established in §3.
Using either estimator *consistently* across symbols gives d ∈ {1.57, 2.48} or
{6.10, 2.04}. NO-GO.

**A near-coincidence that must be flagged so nobody later mistakes it for support:**
ETH's ACF-based prediction h₁\* = 92 min sits very close to ETH's measured first flip at
86–87 min — 0.06 nats apart. But **the sign direction is inverted**: the theory's h₁\* is
momentum→reversal, and the measured flip at 87 min is reversal→momentum. It is the
wrong flip, and BTC's corresponding prediction (123 min) has no feature near it at all.
This is a coincidence, not evidence.

---

## 8. Verdict and what would be needed instead

**NO-GO.** Do not spend a pre-registered confirmatory round on 1-minute crypto
order flow. Three independent reasons, any one sufficient:

1. **The theory's only order-flow-derived dimensional input is unmeasurable here.**
   τ_m is not identified to better than ~10³× because real order-flow sign memory is
   scale-free over the accessible range. h₁\* ∝ τ_m, so the prediction is not a
   prediction.
2. **The qualitative prediction is contradicted.** The fast layer forces momentum as
   ℓ → 0 for all parameters and both orderings, and attempt2's Theorem 6 forbids
   blaming masking. The data shows reversal, robustly (all four years, both symbols,
   surviving exact removal of the microstructure pedestal, t ≈ −2).
3. **(F3) fails by 2.4×**, and with (F3) dropped the calibrated model has a monotone
   spectrum and hence no flip at all (attempt2 Cor 3.3) — while the data has 2–6.

### Scope of the refutation — stated narrowly

What is refuted is **the fast layer (F1)–(F4) as a description of BTC/ETH at horizons
of 1 minute to ~40 days**. What is *not* touched: attempt1's Lemma 1, Proposition 2,
Proposition 4, the band-slope computations, or any of attempt2. In fact Proposition 2
is the part that comes out looking best — it predicted that scale-free order flow
yields no horizon, and that is exactly what the data delivered.

Crucially, **attempt1 itself predicted this outcome.** Its §9 says the M1-scale
empirical numbers "live at ℓ ≈ 5–160 minutes, inside this theory's sub-τ_m leakage
band, far below the daily-to-yearly flips the theory targets", and it explicitly
declined to claim that M1 data supported the theory. That judgement is vindicated
here: the theory's target regime (days to years, equities and indices, where the
"weekly reversal → 1–12m momentum → 3–5y reversal" sign sequence lives) remains
**untested**, and this NO-GO says nothing about it. What this round establishes is the
narrower and still useful fact that the one asset class where genuine signed order flow
is freely available at scale is *not* a viable venue for testing it — and why.

**Where a real test could live.** The theory needs a market where the order-flow sign
ACF exhibits a *visible* cutoff inside the sample. Lillo–Farmer measured the equity
sign ACF as a power law out to ~2 weeks, which means τ_m sits at or beyond weeks — so
the flip would be at weekly horizons and the test needs decades of single-name equity
tick data, not minutes of crypto. Even then, the more robust target is not the absolute
horizon but attempt1's falsifiable implication (iii): **across instruments, does the
first flip horizon rank-correlate with τ_m?** That comparative-static form is immune to
the O(1) prefactor and to the τ_G problem. It is the natural stage-2 — but it is
blocked here by failure (2), since the flip whose location one would rank does not
exist in this asset class.

**Incidental deliverables worth keeping** (independent of the verdict):

- The LMF order-flow memory exponent measured on genuine (non-proxy) crypto taker
  flow: γ ∈ [0.41, 0.62] across estimators, with the model-free log-log slope over
  lags 1–512 min giving 0.575 (BTC) and 0.620 (ETH).
- The exact statement and fix for attempt1 (P1)'s pricing-error error (§6), plus the
  microstructure-immune `min_lag` estimator in `core.A_from_acf`.
- A validated, reusable implementation of attempt1/attempt2's machinery
  (`core.py`) with the kernel constants reproduced to 10⁻¹⁰ and the end-to-end
  recovery test in `test_pipeline.py`.

---

## 9. Files

| file | what |
|---|---|
| `fetch_klines.py` | paginated Binance 1m fetch incl. `takerBuyBaseVolume` |
| `core.py` | A(ℓ), attempt2's positive kernel N and Theorem 4, (F1)/(F2)/θ/h₁\*, Welch spectra, primitive fits |
| `test_core.py` | convention + constant checks vs attempt2 Lemma 2 → `results/test_core_results.json` |
| `test_pipeline.py` | end-to-end recovery on theory-generated synthetic data → `results/test_pipeline_results.json` |
| `measure_real.py` | **pre-registration in the header**; primitives + A(ℓ) + bootstrap on real data → `results/real_results.json` |
| `noise_robust.py` | microstructure-immune A(ℓ) (lags ≥ k) → `results/noise_robust_results.json` |
| `robustness.py` | per-year sign stability + calibrated-model A(ℓ) → `results/robustness_results.json` |

Raw klines land in `data/crypto_m1/` (gitignored, ~100 MB); rerun `fetch_klines.py 4`
to regenerate.
