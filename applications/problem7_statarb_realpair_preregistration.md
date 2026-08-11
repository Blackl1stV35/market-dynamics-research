# Pre-registration — testing the **hedge-ratio-error** theorem on genuine estimated-`β` pairs

*Branch `applications/problem7-statarb-realpair`. Written and frozen 2026-08-11.*

*Written AFTER (i) data acquisition and QC, (ii) an Engle–Granger screen of **all 1 596 unordered
pairs** of a frozen 57-symbol universe on a designated **screening subsample** (chronologically
first 40 %) only, (iii) a measured per-leg cost model, and (iv) validation of every statistical null
against synthetic Model-M ground truth — and **BEFORE** any quantity of any kind has been computed
on any held-out subsample. `fetch_spot.py`, `screen.py`, `screen2.py`, `form_panel*.py` and
`cost_model.py` compute no PnL and never index past the screening split;
`synthetic_validation*.py` touch no real price at all. Every gate, threshold and correction below
was fixed on that evidence, and **each correction is recorded in place rather than absorbed** (five
of them: C1–C5).*

**Why this round exists.** Both previous applied tests in this programme deliberately used a
**fixed, non-estimated** hedge ratio — 1:−1 contractual weights (NYMEX calendar spreads) and a
same-asset basis (crypto perp–spot) — *precisely so that hedge-ratio error could not confound
them*. The mechanism attempt 2 of the theory predicts, which dominates OP1's own two channels by
1.64–2× at every cost level and by up to 11× for correlated legs, has therefore **never been tested
on data**. This round tests it, and to do so the spread must be constructed from two assets with
`β` estimated by OLS/Engle–Granger. That is the one non-negotiable design constraint.

**Headline of the pre-registration stage, established before spending a backtest.** The frozen
gates admit **146 of 1 596 pairs** and a **panel of 6**, symbol-disjoint, spanning `χ²` from 0.003
to 0.256 (§3.5) — against test 2's 1 of 57. But the same screen shows the **rate (PnL) arm is
infeasible and it is declared NOT RUN in advance** (§3.6): these spreads complete 0.6–2.3 band
reversals per 28-day window against the 8 that this repo's own synthetic work says are needed, and
buying 8 would need `τ` = 96–384 days, which leaves too few independent windows. **The test is
carried entirely by moment statistics of the estimator** — which is not a fallback but the design's
central choice (§4), because those statistics are *specific, signed, parameter-free consequences of
the hedge-ratio theorem that are absent from OP1*, and they need none of the machinery (costs,
bands, ergodic rates, execution lags) that broke both prior tests.

---

## 0. What the two prior applied tests left behind

| prior defect | what is done here |
|---|---|
| **Test 1** (NYMEX calendar spreads): the **traded** series was not the **modelled** series — the PnL rule deleted the monthly roll increment, which carried 55–124 % of the measured reversion, so the traded stream had a unit root while the quoted level looked stationary | Both legs are **spot**: no expiry, no roll, no re-basing, continuously quoted on one venue in one numéraire. The residual log-vs-simple wedge is **measured**: `corr(u, Δx) = 0.9988–0.9995` on the panel (gate **G4**), against test 1's deleted increment |
| **Test 2** (crypto perp–spot basis): the traded **regime** was not the screened regime — `c = c̃/s` moved 1.32 → 3.72 → 10.9 between calibration and application | Three independent defences: **(a)** the primary tests **do not use `c` at all**; **(b)** measured `c` here is **0.010–0.022** (§3.4) against test 2's 1.32–4.86, and `𝒜_eff` varies by < 1 % across that whole range, so the same 3.7× regime move is immaterial by two orders of magnitude; **(c)** **anchor-local admissibility** (**G7**), recomputing every training-side gate at each anchor from data available there |
| **Test 2**: **one** instrument passed the screen, and the ≥ 3 minimum-panel rule then forbade any verdict | 1 596 candidate pairs screened instead of 57 instruments; **146 admissible, panel of 6**, stratified on the theorem's own signed covariate `χ` and symbol-disjoint |
| **Test 2**: 71–91 % of raw lag-1 reversion did not survive a one-bar execution lag (it was bid–ask bounce) | Measured here on the panel: `b_lag0/b_lag1 = 1.00–1.21`, i.e. **0–21 % lost to the lag**. The traded object is a multi-day cointegration residual, not microstructure |
| **Both**: naive nulls were anti-conservative or uninformative | Every null is a **matched Model-M simulation running the identical estimator**, never a closed form and never a resampling of levels. §8 shows the *obvious* `χ`-grading statistic to be uninformative by a factor of ~4 000, and the *obvious* 4-vs-2-channel comparison to be unidentified at this geometry; both were replaced before freezing (C4, C5) |

---

## 1. The theorem under test (given, not re-derived)

`notes/problem7_statistical_arbitrage/attempt2_hedgeratio.md` (adversarially verified 2026-08-10)
on top of `attempt1.md` (verified 2026-08-06). **Model M:**

```
dP^B_t = σ_B dW^B_t                                   (leg B: driftless I(1))
X_t   := P^A_t − β₀ P^B_t ,  dX = κ(μ − X)dt + σ dW ,  d⟨W,W^B⟩ = χ dt ,  |χ| < 1
```

The trader runs **Engle–Granger step 1** (OLS of `P^A` on `(1, P^B)`) over a training window of span
`T` at spacing `Δ`, fits the OU to the residual, and trades the frozen plug-in Bertram policy over
`[0, τ]`. With `Θ := κT`, `s := σ/√(2κ)`, `c := c̃/s`, `e := β̂ − β₀`:

```
 R = Π̃*(c̃)·[ 1 − 𝒜_eff/Θ ] + h.o.t. ,   𝒜_eff = 𝒜(c,κΔ) + ℬ(c,χ,κΔ) + 𝒞(c,χ,κΔ)·(τ/T)

 𝒜 = Q[ ¼Ψ′(c)² φ_s + φ_μ ]                       (OP1's own two channels: ŝ, μ̂)
 ℬ = Q[ 2φ_μ(1−χ²) + (2+g₁)χ² ]                    (β̂, static — NEW, same 1/T order)
 𝒞 = Q[ (1−χ²)g₁φ_μ + χ²g₃/4 ]/2 = Q·Γ₂/2          (β̂, dynamic — NEW, order τ/T²)
 g₁ = 10.758257848201532 ,  g₂ = 2 exactly ,  g₃ = 197.129138132965
```

**The predictions this test is built around.** Each is a *contrast* between the 4-channel model and
the OP1-only (2-channel, `β` known) model — that contrast, not the theorem's truth, is what is
testable.

| | prediction (4-channel) | OP1-only says | source |
|---|---|---|---|
| **(i)** | `E[e²] = 2Γ₂s²/(σ_B²κT²)` — level **and** the `T^{−2}` rate | `e ≡ 0` | Props 1–2 |
| **(ii)** | `Γ₂ = (1−χ²)g₁φ_μ + χ²g₃/4` **grows with `χ²`** (×1.90 at `χ=0.5`, ×3.29 at `χ=0.8`) | — | Props 2, 6 |
| **(iii)** | **the tripling**: estimating `β` inflates the trader's location-error variance — `Θ·E[m̂²]/2 → 3 + g₁χ²` | `→ φ_μ ≈ 1` | Cor 4.1 / Thm 4 |
| **(iv)** | the traded spread acquires an **induced random-walk share** `≈ 2Γ₂κτ/Θ²`, growing in `τ` | zero at every `τ` | Thm 7's `𝒞`; attempt 2 §14 calls this "the single most directly testable prediction in this note" |
| **(v)** *(rate level — **NOT RUN**, §3.6)* | shortfall carries `ℬ, 𝒞` on top of `𝒜`; `ℬ/𝒜 ∈ [1.6372, 2]` at `χ=0` | `ℬ=𝒞=0` | Thm 7, Cor 8 |
| **(vi)** *(path level — **NOT RUN**, §3.6)* | cumulative PnL `∝ A√τ + B`, not linear; worst MtM grows as a power of `τ` | linear; `√log τ` | Thm 9 |

**Regime of validity, respected rather than assumed away.** Theorem 7 is validated at `Θ ≳ 400` and
is an *upper bound on the loss* below that (attempt 2 §12 item 1); the leading-order dynamic term is
exact only for `λ := κτ/Θ² ≲ 3·10⁻⁴`. **The screen shows real pairs reach `Θ = 19–83`, not 400**
(§3.4). Therefore **no statistic below is compared to a closed-form constant.** Every acceptance
band comes from a **matched simulation of Model M at the pair's own `(κ, s, σ_B, χ, drift, T, T_L,
Δ, n_anchor)` running the identical estimator**. §8 shows this is not pedantry: at the real geometry
the estimable `Γ̂₂` is 7–57 % of its limit constant and the estimable `T^{−2}` slope is `−1.2`, so a
test against the closed form would reject a perfectly correct theorem.

**What this cannot do.** It cannot confirm or refute the theorem — Props 1–3, Thm 4, Cor 4.1,
Prop 5, Thm 9(a,c) are proven, several by up to seven independent routes. It tests whether **Model
M's hedge-ratio mechanism is the one operating in a real constructed pair**, at the predicted size,
with the predicted `χ`-signature.

---

## 2. Instrument and the two structural choices

### 2.1 Binance SPOT × SPOT cross-coin pairs, log prices

`P^A_t := ln(close^A_t)`, `P^B_t := ln(close^B_t)`, both USDT-quoted Binance spot, aligned by
intersection of `open_time`; `X̂_t = P^A_t − β̂P^B_t − μ̂` with `(β̂, μ̂)` from OLS of `P^A` on
`(1, P^B)` over `[e−T, e]`. **`β̂` is estimated: that is the point of the round.**

**Why this class.** (1) No expiry/roll/re-basing — test 1's defect cannot occur. (2) Both legs
continuously quoted, same venue, same numéraire, same bar. (3) **`c` is small and therefore
stable** (§3.4: 0.010–0.022 against test 2's 1.32–4.86). (4) **`χ` is heterogeneous and directly
measurable** (`χ̂ = corr(Δresidual, ΔP^B)`, panel range `χ² = 0.003 … 0.256`) — on a same-asset
basis `χ` is not identified at all, so prediction (ii) is testable here and nowhere in the previous
two rounds. (5) The repo's Binance infrastructure and free keyless history back to 2021.

**Rejected in advance, with reasons:** dated futures / calendar spreads (roll — test 1); perp–spot
and cross-venue perp–perp basis (**no estimated hedge ratio at all**, so they cannot test this
theorem — they were right for OP1 and are wrong here); ETF-vs-basket (contractual weights); FX
triangles (`β₀ ≡ 1` by no-arbitrage); equity pairs (no free continuous history of this length).

### 2.2 Structural choice 1 — `β` is FROZEN within an evaluation window, re-estimated ACROSS anchors

Rolling re-estimation *inside* the trading window is **outside the theorem**: attempt 2's open item
6 states that re-estimation "removes the `τ^{−1/2}` decay and converts the problem into a
stochastic-control one". Theorem 7 is a statement about a hedge ratio *frozen at time 0 and traded
for `τ`* — the `τ/T` argument of `𝒜_eff` **is** the frozen-ness. A rolling design would destroy the
object under test and could not distinguish the 4-channel model from OP1. **Therefore** `(β̂, μ̂, ŝ)`
are frozen at each anchor for the whole window — exactly Model M — while the *anchors* roll every
7 days. Regime stability is bought instead by **G6** (a theorem-calibrated stability screen) and
**G7** (anchor-local admissibility). Both choices are made now and cannot be revisited.

### 2.3 Structural choice 2 — anchor-local admissibility

Test 2 calibrated its gates once and traded an instrument that had left that regime. Here every
training-side gate is recomputed **at each anchor from the `T_max` bars immediately preceding it** —
data the trader would actually hold, so this is not look-ahead. Statistics use admissible anchors
only; the **admissible fraction per pair is a reported primary diagnostic**, and a pair below 50 %
is dropped by the frozen rule of §9.4 rather than by judgement.

---

## 3. Universe, screen, gates, panel

### 3.1 Universe rule (frozen before the first fetch, and **inherited**, not invented here)

Taken **verbatim** from test 2's frozen rule (`problem7_statarb_perpbasis_preregistration.md` §3):
Binance USDT-M `PERPETUAL`, `quoteAsset == USDT`, `status == TRADING`, `onboardDate ≤ 2020-12-31`,
with a Binance SPOT pair of the same symbol that is `TRADING` with first daily bar `≤ 2020-12-31`;
stablecoins, index products and leveraged tokens excluded by name. **57 symbols**; only the spot leg
is used. Re-using an already-frozen rule means the candidate set cannot have been chosen after
seeing anything about pair behaviour. **All `C(57,2) = 1 596` pairs are screened; no liquidity cut,
no discretionary exclusion.**

**Orientation.** Engle–Granger is not symmetric: both orientations are run on the screening
subsample and the one with the **more negative EG `t`** is frozen as `(A, B)`, so `B` is Model M's
`I(1)` regressor. Recorded per pair.

**Sample.** `[2021-01-01, 2026-08-01)` UTC, `Δ = 1 h`, **48 898 aligned bars**. **Screening: first
40 % (19 559 bars, to 2023-03-27). Held out: last 60 % (29 339 bars ≈ 1 222 days)**, not opened by
any script listed in the header.

### 3.2 The gates (frozen)

| gate | criterion | why |
|---|---|---|
| **G0** | ≥ 40 000 aligned bars, ≥ 99.5 % contiguous | data QC (all 57 symbols return 48 898 bars) |
| **G1** | Engle–Granger, screening subsample, MacKinnon `p ≤ 0.01` | the spread must be a genuine cointegrating residual |
| **G1b** | leg `B` is `I(1)`: ADF on `P^B` does **not** reject at 10 % | Model M's regressor is `I(1)`; a stationary regressor changes the limit law of `β̂` entirely |
| **G1c** | leg-`B` drift-to-noise over `T_max`, `\|μ̂_B\|√n/σ_B ≤ 1.5` | Model M's leg `B` is **driftless**. **V3 measures the damage: `Γ̂₂` is biased −14 % at 0.75, −37 % at 1.5, −81 % at 3.0.** Load-bearing; the residual bias is absorbed because every matched null simulates the pair's *measured* drift. Panel max is 0.37 |
| **G4** | `corr(u_t, Δx_t) ≥ 0.97` (traded vs modelled increment) | test 1's defect class. Panel: 0.9988–0.9995 |
| **G5** | `Θ@730d := κ̂_MLE·17 520 ≥ 12` | the `1/Θ` expansion must have somewhere to live. Deliberately **not** 400: unreachable on 5.6 years (§3.4), and the bands come from matched simulation at the pair's own `Θ` |
| **G6** | `Z_β ≤ 1.38` — the **standardised** block-to-block dispersion of `β̂`, `Z_β := sd(β̂_k)/sd_pred(Prop 1)`, threshold = the **measured** 95th percentile under exact Model M (**V5**) | regime stability, in the only units the theorem licenses (correction **C2**) |
| **G7** | **anchor-local**: at each anchor, on the preceding `T_max` bars — G1 at `p ≤ 0.05`, G1c, and `c` within 3× of its screening value | §2.3; reported as an admissible fraction per pair |
| **G8** | ≥ 12 non-overlapping evaluation windows in the held-out sample | test 2's binding constraint (4.7 windows) promoted to a gate. Design gives **42** |
| **G2, G3a, G3b** | inherited verbatim from test 2 (lagged-reversion HAC `t ≤ −2.5`; ≥ 8 reversals per `τ`; observed/implied ∈ [0.25,4]) | **rate arm only** — see §3.6 |

### 3.3 Cost model (measured, not assumed)

```
c̃ = 2·( k_A + |β̂|·k_B ) ,      k_leg = fee + half-spread
```

* **Fee**: Binance SPOT Regular User (VIP 0) 0.100 % maker **and** taker, 25 % BNB discount →
  **0.075 % per leg**. Both legs are spot, so maker and taker differ **only** by the half-spread and
  the maker tier is an exact lower bound needing no assumption about fills — unlike test 2, whose
  entire panel existed only at a maker tier with declared fill risk.
* **Half-spread**: Roll (1984) on 1-minute klines over 14 consecutive days **inside** the screening
  subsample (2022-01-21 → 2022-02-04), per leg, floored at half a tick (`cost_model.py`). Roll on
  1-minute bars upper-bounds the quoted half-spread, so the `×0.5` arm brackets it from below.
* **Tiers**: **T1** = fee + measured Roll half-spread (taker); **T2** = fee only (maker, exact lower
  bound; the `c` quoted in §3.5). Arms: `×0.5, ×2, ×4`, and today's quoted spread (measured in the
  held-out calendar period, therefore never primary).

**`c̃` enters the rate arm only.** Predictions (i)–(iv) do not use it. This is the single most
important structural difference from test 2 and it is deliberate.

### 3.4 Screening results (all 1 596 pairs; `results/screen_all_pairs.json`, `screen2.json`)

**Attrition.** `G1` (EG `p ≤ 0.01`) leaves **245**; `G1b` removes 21 more; `G5` removes 582 and
`G6` 400 of the full set; **146 of 1 596 pairs pass every moment-arm gate.**

**Distributions over the 245 cointegrated pairs:**

| quantity | q05 | median | q95 | reading |
|---|---|---|---|---|
| `s` (sd of the log spread) | 13.9 % | 26.8 % | 68.5 % | 1–2 orders of magnitude wider than test 2's 5–20 **bp** basis |
| `c = c̃/s` at T2 | 0.0031 | 0.0103 | 0.0192 | **against test 2's 1.32–4.86.** `Q(c) − 1 < 0.1 %` and `𝒜_eff` varies < 1 % across the whole range: **the cost-regime instability that killed test 2 cannot bind here** |
| half-life (AR(1) MLE) | 216 h | **487 h (20 d)** | 1 194 h | slow |
| `Θ@224 d` | 3.1 | 7.7 | 17.3 | **`Θ = 400` is unreachable**; `Θ@730 d` median 24.9 |
| `χ̂` | −0.42 | −0.14 | +0.49 | genuinely heterogeneous — prediction (ii) is identified |
| `Z_β` | 0.22 | **0.99** | 2.80 | the observed block dispersion of `β̂` is **what Proposition 1 predicts** |
| `κ_h` ladder flatness, `h = 1 … 720` bars | — | **1.20** | — | against test 2's 3.4–168: **the cross-coin cointegration residual is a far better single OU than the perp basis was** |
| `b_lag0/b_lag1` | — | **1.00–1.21** (panel) | — | against test 2's 3.4–10.6: only 0–21 % of the reversion is lost to a one-bar execution lag |

**Corrections recorded in place, all made on screening data with no held-out quantity in
existence.**

* **C1 — `κ_eff` at Bartlett bandwidth 168 h is bandwidth-capped, not measured.** Pass 1 inherited
  test 2's estimator and reported a half-life of 51–57 h for *every* one of 244 pairs — i.e.
  `2/168 h` — while the same pairs' observed band-crossing counts were **10× below** what an OU with
  that `κ` implies. A truncated LRV cannot see relaxation slower than its own bandwidth; the
  Bartlett estimate falls 0.0127 → 0.0037 → 0.0020 as the bandwidth goes 168 → 720 → 2160 h and has
  still not converged. **Replaced** by the exact Gaussian AR(1) MLE as primary, with the
  `κ_h = −ln ACF(h)/h` ladder as the declared two-timescale diagnostic (which is what shows the
  flatness of 1.20 above). This is a corrected estimator, not a loosened threshold.
* **C2 — the `β`-stability gate as first written was self-contradictory.** Pass 1 gated on raw block
  dispersion `≤ 25 %` of `|β̂|`; Proposition 1 predicts ≈ 22 % dispersion for a block of that length
  at the median pair, so the gate demanded **less dispersion than the theorem itself requires**, and
  1 pair of 1 596 survived. **Replaced** by the standardised `Z_β` whose null is *measured* (V5).
* **C3 — the `c`-stability gate was inherited from a regime where it mattered.** `max c/min c ≤ 2`
  was right for test 2 (`𝒜` is steep at `c ≈ 1–5`); at `c ≈ 0.01` a ratio gate measures something
  with no consequence. **Replaced** by a gate on the consequence: `max|𝒜_eff(c_k) − 𝒜_eff(c_full)|
  /𝒜_eff ≤ 10 %`, which every admissible pair passes by three orders of magnitude — the honest
  statement being that **this failure mode is quantitatively absent in this instrument class**.
* **C4 — the 4-vs-2-channel comparison had to become paired** (§8, V0b/V0c).
* **C5 — the `χ`-grading statistic had to be replaced** (§8, V2/V2′).

### 3.5 Panel (frozen rule: strata on `χ̂²` at 0.05/0.20, most-negative EG `t` within stratum, symbol-disjoint, ≤ 2 per stratum, ≤ 6 total)

Stratum populations among the 146 admissible: **85 / 55 / 6**.

| pair | EG `t` | EG `p` | `β̂` | `s` | HL (d) | `χ̂` | `χ̂²` | `Θ@730d` | `Z_β` | drift `t` | `corr(u,Δx)` | `c`@T2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IOST/KSM | −5.35 | <1e−4 | 0.630 | 21.1 % | 12.9 | −0.058 | 0.003 | 39.1 | 1.06 | 0.19 | 0.9993 | 0.0116 |
| AAVE/COMP | −5.81 | <1e−4 | 0.703 | 13.1 % | 8.6 | +0.086 | 0.007 | 58.7 | 0.97 | 0.33 | 0.9995 | 0.0195 |
| XLM/RSR | −6.05 | <1e−4 | 0.582 | 13.1 % | 8.3 | −0.237 | 0.056 | 61.2 | 0.41 | 0.37 | 0.9992 | 0.0181 |
| STORJ/BAT | −6.19 | <1e−4 | 1.037 | 14.2 % | 6.1 | −0.327 | 0.107 | 82.6 | 0.86 | 0.05 | 0.9993 | 0.0216 |
| AVAX/NEAR | −4.09 | 0.0054 | 1.017 | 27.2 % | 16.5 | −0.450 | 0.203 | 30.7 | 1.19 | 0.06 | 0.9995 | 0.0111 |
| ADA/XTZ | −4.27 | 0.0028 | 0.988 | 29.8 % | 26.3 | −0.506 | 0.256 | 19.2 | 0.39 | 0.16 | 0.9988 | 0.0100 |

`χ̂²` **range 0.253** against the ≥ 0.15 identification requirement of §9.1(4). Six pairs, twelve
distinct symbols, no symbol repeated.

### 3.6 The rate arm is declared NOT RUN, now, on screening evidence

| pair | `t`(lagged reversion) | reversals per `τ`=28 d | `τ` needed for 8 reversals |
|---|---|---|---|
| IOST/KSM | −3.45 | 0.86 | 261 d |
| AAVE/COMP | −5.51 | 1.55 | 145 d |
| XLM/RSR | −2.94 | 1.55 | 145 d |
| STORJ/BAT | −3.62 | 2.34 | 96 d |
| AVAX/NEAR | −3.14 | 0.58 | 384 d |
| ADA/XTZ | −3.12 | 0.62 | 362 d |

Every pair passes **G2** (the reversion is genuinely available to a position holder — indeed 0–21 %
is lost to the execution lag, against 71–91 % in test 2), and **every pair fails G3a by a factor of
3.4–13.8**. Buying 8 reversals requires `τ` = 96–384 days, which leaves 3–12 non-overlapping windows
and fails **G8**. This repo's own synthetic ground truth (test 2, V1/V4) shows that **below ≈ 2
reversals per window the pipeline returns a *negative* realised rate on data that is exactly an OU
obeying the theorem** — the regime test 1 unknowingly operated in.

> **Therefore predictions (v) and (vi) are NOT RUN.** No PnL number will be computed on held-out
> data, and no rate statistic can appear in any verdict. This is decided here, before the run, from
> screening data — which is the whole point of the exercise.

---

## 4. What is computed

**The primary read-outs are moment statistics of the estimator.** This is the design's central
choice: predictions (i)–(iv) need no cost, no band, no execution lag, no completed half-cycles and
no ergodic rate — the three machinery layers that broke tests 1 and 2 — while remaining specific,
signed, parameter-free consequences of the hedge-ratio theorem that are **exactly zero under OP1**.

At each admissible anchor `e` and each training span `T`:

```
β̂_T , μ̂_T   OLS of P^A on (1,P^B) over [e−T, e]                the trader's hedge ratio
β̂_L , μ̂_L   the same over [e−T_L, e], T_L = 1 800 d             the β₀ / μ proxy (V1)
ê = β̂_T − β̂_L                                                  the estimable hedge-ratio error
FULL arm     band centre  μ̂_T(β̂_T) + β̂_T P^B_e
OP1 arm      band centre  μ̂_T(β̂_L) + β̂_L P^B_e   — identical except β is not re-estimated
             on the short window, i.e. "as if β were known"
reference    μ̂_L(β̂_L) + β̂_L P^B_e
m̂_full = FULL − reference ,   m̂_op1 = OP1 − reference           (both in units of ŝ_L)
```

**Primary statistics** (all *paired*: the two arms use the same anchors, the same data and the same
estimator, differing only in whether `β` is re-estimated on the short window):

* **`D_trip := Θ̂·mean(m̂_full² − m̂_op1²)/2`** — the excess location-error variance caused by
  estimating `β`. 4-channel: `> 0`, predicted value from the matched sim (asymptotically
  `2 + g₁χ²`). **OP1: exactly 0.** This is prediction (iii) in the only form the data supports (C4).
* **`Ĝ₂ := mean(ê²)·σ̂_B²·κ̂·T²/(2ŝ²)`** — prediction (i)'s level; and the OLS slope of
  `ln mean(ê²)` on `ln T` across the span grid — prediction (i)'s rate, and the discriminator
  against genuine `β₀` drift (§5, violation 2).
* **`R̂W`** — the induced random-walk share over `[e, e+τ]`,
  `Var_t(ê·(P^B_t − P^B_e))/Var_t(x̂_t)`, and its slope in `τ`. **OP1: zero at every `τ`.**
* **`S`** — the `χ`-grading statistic of §7 (prediction ii), plus the ratio
  `D_trip(high χ̂²)/D_trip(low χ̂²)` across the panel.

---

## 5. Assumption violations, declared in advance

| # | violation | handling |
|---|---|---|
| 1 | **leg `B` is not driftless** | **G1c** at drift-to-noise ≤ 1.5 (panel max 0.37); **V3** measures the bias (−14 %/−37 %/−81 % at 0.75/1.5/3.0); every matched null simulates the pair's **measured** drift so the bias is common to data and null. A trend term in the cointegrating regression is **not** used — it would change all five Brownian constants and is a different theorem |
| 2 | **`β₀` may genuinely drift**, contaminating `ê` with something that is not estimation error | the design's principal confound, **separated by its rate rather than assumed away**: the theorem gives `E[ê²] ∝ T^{−2}` (`−1.2` in estimable form at this geometry, V0b), a drifting `β₀` gives a flat floor. The screen already shows `Z_β` centred at 0.99, i.e. no detectable excess dispersion — **disclosed in §11 as evidence seen before freezing** |
| 3 | the spread is not exactly one OU | `κ_h` flatness is **1.20** here (test 2: 3.4–168), the best single-OU fidelity of any instrument in this programme; the two-component control **N4** is retained anyway |
| 4 | **`β₀` is unknown**, so `e` is measured on nested windows | **V1** measures the attenuation `Λ(T_L/T, χ)` exactly (0.99 at ratio 8 / `χ=0`, **0.91 at `χ=0.5`**, 0.75/0.59 at ratio 2) — the proxy is itself `χ`-dependent and *attenuates the effect being tested*. Hence: **nothing is compared to a closed form**, only to a matched sim carrying the identical proxy |
| 5 | `Θ = 19–83`, far below the `Θ ≳ 400` at which Theorem 7 is validated | acceptance bands from matched simulation at the pair's own `Θ`; **V0b/V0c** demonstrate that the 4-vs-2-channel contrast survives at this `Θ` **in paired form only**, which is why C4 was made |
| 6 | fat tails | not corrected; the Gaussian Model-M null's discrepancy is reported as the real-vs-N1 gap, as in test 2 |
| 7 | overlapping anchors | batch-means with `n_b` chosen by **measured** coverage (**V6**, blocking); never a block bootstrap on levels (three independent findings of anti-conservatism in this repo) |
| 8 | panel members co-move | symbol-disjointness enforced; `\|corr(Δx_i, Δx_j)\| ≤ 0.6` verified at run time; the pooled null preserves the measured cross-pair correlation |
| 9 | **`χ ≠ 0` theory is incomplete**, not merely unproved (attempt 2 §11.8): (H3) omits a channel linear in `e`, unfavourable, measured at up to `230σ` | prediction (ii) is therefore a test of a **lower bound** on the `χ` effect: a grading *stronger* than predicted is consistent with the theory as it stands; *weaker or reversed* is not |
| — | frozen (non-rolling) `β̂` within a window | **not** a violation: it is the theorem's own class (§2.2) |

---

## 6. Design (frozen)

**6.1 Frequency** `Δ = 1 h` primary; `4 h`, `1 d` as arms. (Test 2's frequency failure came from a
traded component reverting inside one bar; here the lag ladder measures 0–21 % loss, so the
opposite regime.)

**6.2 Spans.** `T ∈ {112, 224, 448, 730}` days (2 688 … 17 520 bars), giving `Θ = 3–83` across the
panel. `T_L = 1 800` days for the proxy, so `T_L/T ∈ {2.5, 4, 8, 16}` — the trade-off between `Θ`
and proxy quality is unavoidable on 5.6 years of data and is **carried by the matched sim at each
cell**, never assumed away. Evaluation window `τ = 28` days primary; `τ ∈ {7, 14, 56}` as arms
(prediction (iv) needs the `τ`-slope).

**6.3 Anchors.** Every 7 days with `e ≥` the held-out boundary and `e + τ ≤ n`: **≈ 170 anchors,
42 non-overlapping evaluation windows** per pair (test 2 had 4.7). Paired design: every `T` uses the
same anchors, so span differences cannot be confounded with market periods. Anchors are filtered by
**G7**. Training history for `β̂_L` may reach back into the screening subsample — past data, never
future.

**6.4 Estimators.** `μ̂, ŝ` = window mean and sd (Theorem 1 and Lemma 2; MLE as an arm); `κ̂` = exact
Gaussian AR(1) MLE (C1); `β̂` = Engle–Granger OLS (primary), **DOLS** with 4 leads/lags as a
pre-registered **Conjecture 11** arm (predicted static reduction ×3.13 at `χ=0.5`), labelled a
conjecture throughout and unable to upgrade any verdict.

**6.5 Resource ceiling.** 7.3 GB RAM, another project may run concurrently. All simulation is
vectorised and **chunked to ≤ 200 replications × 43 200 bars** (≈ 170 MB peak, measured); where
multiprocessing is used it is capped at **4 workers** with `maxtasksperchild=8`, never
`cpu_count()`; stored null arrays are **float32**, while every OLS on price *levels* stays float64
(demeaned log-price levels are large and float32 loses the regression). A previous round on this
repo hit an OOM crash from an unbounded pool on float64 arrays; the cap is the fix and it is frozen.

---

## 7. Nulls and test statistics

**Nulls** — all matched Model-M simulations running the identical estimator; none is a resampling
of real levels.

* **N1 — matched null:** Model M at the pair's measured `(κ̂, s, σ̂_B, χ̂, drift_B, T, T_L, τ, Δ)`.
  Supplies every acceptance band. 2 000 draws.
* **N2 — `χ`-blind null:** identical to N1 with `χ = 0` in the data generation, **the grading
  regressor held at its real measured values**. The null for prediction (ii). 2 000 draws.
* **N3 — `β`-known null:** identical to N1 but `β` is not re-estimated on the short window. **This
  is the OP1-only model** and supplies the OP1 arm of every 4-vs-2-channel contrast. 2 000 draws.
* **N4 — two-component control:** `x = √w·OU(κ_f) + √(1−w)·OU(κ_s)` fitted to each pair's own
  screening ACF, `β` estimated as usual. Attribution only, never significance. 400 draws.
* **N5 — `β₀`-drift null:** Model M with `β₀` a random walk calibrated to the pair's measured `Z_β`
  excess over V5's null median. The alternative for prediction (i)'s slope test. Built and
  calibrated by **V7** (blocking, §8).

**Test statistics** (per pair and pooled equal-weight; primary sample = held out):

* **P1 — the `T^{−2}` law.** OLS slope of `ln mean(ê²)` on `ln T`. Read against **N1's** slope
  distribution and against **N5's**. *(Not against `−2`: V0b measures the estimable slope under
  exact Model M at this geometry to be `−1.18 … −1.25`.)*
* **P2 — the level of `Γ₂`.** `Ĝ₂^real/median_{N1} Ĝ₂`, with N1's 5–95 % band. *(Not against `g₁`:
  V0b measures the estimable `Ĝ₂` to be 7–57 % of it at this geometry.)*
* **P3 — the `χ`-grading.** `R_i := Ĝ₂^real_i/median_{N2}Ĝ₂_i`,
  `ρ_i := Γ₂(χ̂_i, κ̂_iΔ)/Γ₂(0, κ̂_iΔ)`, `S := Σ(ρ_i−1)(R_i−1)/Σ(ρ_i−1)²` — a weighted LS slope
  through `(1,1)` **with the regressor fixed at its real measured values and only the response
  redrawn under the null**. Theorem: `S ≈ 1` attenuated by `Λ`; `χ`-blind: `S = 0`. Critical value
  **0.295** from V2′. Secondary, distribution-free: Spearman `ρ(R_i, χ̂_i²)`; and the panel ratio
  `D_trip(high χ̂²)/D_trip(low χ̂²)`, predicted **≈ 1.5–1.7** by V0c.
* **P4 — the paired tripling `D_trip`.** One-sided test of `D_trip > 0` against **N3** (which is
  identically zero by construction) using non-overlapping batch-means Student-`t` over anchors with
  `n_b` fixed by **V6**'s measured coverage, `np.array_split` so that **every anchor is used** (test
  1's REFUTING verdict was an artifact of a floor-division batching that discarded a third of one
  instrument's anchors). Magnitude read against **N1**'s band.
* **P5 — the induced random-walk share.** `R̂W` against N1's band; sign of its slope in `τ`
  (theorem: positive; OP1: zero at every `τ`).

Multiplicity: four pre-registered primary statistics on 6 pairs. Per-pair claims are Holm-corrected
within each statistic; pooled statistics are not corrected across statistics, and §9 requires
**conjunctions**, which is the conservative direction.

---

## 8. Synthetic ground-truth validation — RUN FIRST

`synthetic_validation{,2,3,4}.py`, `form_panel2.py`, seed `20260811`, **exact** bar transition of
Model M (no Euler sub-stepping), no real price anywhere. JSON committed under `results/`.

### 8.1 Gates that have run

| gate | PASS criterion | result | |
|---|---|---|---|
| **V0** — does the pipeline recover `Γ₂` on exact Model M? | ratio → 1 as `Θ` grows | `Θ=400`: **1.005** (`χ=0`), 0.926 (`χ=0.5`), 0.969 (`χ=0.8`); `Θ=100`: 0.959; `Θ=54`: 0.853 / 0.790 — reproducing attempt 2 §11.2's own ~2 % finite-`Θ` deficit at `Θ=400` and its growth as `Θ` falls | **PASS** |
| **V1** — the nested `β₀`-proxy attenuation `Λ` | measured, and `T_L/T` frozen from it | `χ=0`: **0.750 / 0.931 / 0.987** at `T_L/T` = 2/4/8. `χ=0.5`: **0.592 / 0.806 / 0.913**. The proxy is `χ`-dependent and *attenuates the effect under test* | **measured; forces "matched sim, never closed form"** |
| **V2** — size of the *obvious* `χ`-grading statistic (cross-pair OLS of `ln Γ̂₂` on `χ̂²`, both estimated from the same data) | centred on 0 with usable spread | under `χ=0` truth: mean **739**, sd **5 923**, 5–95 % **[−6 763, +8 523]** against a theorem effect size of **1.52**. It divides by the sampling noise of `χ̂²`, whose true cross-pair spread is zero under the null | **FAIL → statistic replaced (C5)** |
| **V2′** — the replacement `S` (§7, P3) | null centred on 0; power ≥ 0.80 | null (`χ=0`): mean **0.020**, sd 0.149, **q95 = 0.295**. Alternative (panel `χ` = 0…0.75): mean **0.812**, **q05 = 0.349 > 0.295** ⇒ **power ≥ 0.95** | **PASS** |
| **V3** — leg-`B` drift contamination | reported; sets G1c | `Γ̂₂` = 9.22 / 7.96 / 5.80 / 1.78 at drift-to-noise 0 / 0.75 / 1.5 / 3.0 (**−14 % / −37 % / −81 %**) | **PASS; G1c set at 1.5, panel max 0.37** |
| **V5** — null of the `Z_β` stability statistic | threshold = measured q95 | exact Model M: median **0.602**, q90 1.146, **q95 1.380**, q99 1.811 | **PASS; G6 = 1.38** |
| **V0b** — does the 4-vs-2-channel contrast survive at the geometry the screen delivers (`Θ = 1.9–24.9`, `T_L/T = 2.5–32`)? | marginal N1/N3 bands disjoint at 40 anchors | **NO** at `χ=0` (ratio 1.29–2.40, never disjoint); yes only at `χ=0.5, T ≥ 224 d`. Also: the estimable `T^{−2}` slope is **−1.18 … −1.25**, and estimable `Ĝ₂` is **7–57 %** of `Γ₂` | **FAIL as posed → C4: the comparison must be paired** |
| **V0c** — the same contrast in **paired** form (`D_trip`) | power ≥ 0.80 at `n_eff` = 40 or 240 | power at 40 anchors **0.711 / 0.887 / 0.949 / 0.970** (`χ=0`, `Θ`=3.8/7.6/15.3/24.9) and **0.919–0.971** (`χ=0.5`); at 240 (pooled panel) **1.000 in every cell**. `χ`-grading of `D_trip`: **1.52–1.70**, stable in `Θ`. Size null (arms identical by construction): **0 exactly** | **PASS — this is what makes the test runnable** |

**The decisive methodological finding of this stage.** Two of the eight gates *failed as posed* and
forced changes before freezing: the natural `χ`-grading statistic is uninformative by a factor of
~4 000 (V2), and the natural 4-vs-2-channel comparison is unidentified at real-data `Θ` unless it is
paired (V0b). Both would have produced a confident-looking null result on real data. Finding them in
simulation is the improvement this round contributes, in the same way that finding the
band-crossing floor in simulation was test 2's.

### 8.2 Gates that MUST run before the primary, and block it (§9.4)

* **V6 — interval coverage** of the batch-means construction under the *real* overlapping-anchor
  geometry; PASS = 90 % interval covers `E[·]` in `[0.85, 0.95]`; `n_b` selected by it. (Test 2
  measured `n_b = 2` at 0.840–0.933 and discarded the block bootstrap at 0.573–0.720.)
* **V7 — the `β₀`-drift null N5**, and PASS = N1's and N5's P1-slope bands are **disjoint** at the
  design's anchor count. If they are not, **P1 is declared unidentified** and cannot enter a
  verdict — estimation error and genuine `β₀` drift would then be inseparable at this sample size,
  which is itself a reportable finding.
* **V8 — the N4 two-component control** fitted to each panel pair's own screening ACF, and its
  `D_trip`; attribution only.

---

## 9. Decision rule (fixed now, before any held-out number exists)

### 9.1 CONFIRMING — **all** of

1. **P4** — pooled `D_trip > 0` at one-sided 5 % against N3, **and** in a strict majority of pairs
   individually (Holm), **and** the pooled magnitude inside N1's 5–95 % band.
2. **P2** — pooled `Ĝ₂^real/median_{N1}` inside N1's 5–95 % band, in a strict majority of pairs.
3. **P1** — the pooled slope inside **N1's** band and outside **N5's** (V7 having established the
   two are separable).
4. **P3** — `S > 0.295` (V2′'s measured 95th percentile), **and** the panel's `χ̂²` range ≥ 0.15
   (satisfied: 0.253), **and** the `D_trip` high-/low-`χ̂²` ratio > 1 .
5. Panel ≥ 3 pairs and anchor-local admissible fraction ≥ 50 % in a strict majority of pairs.

### 9.2 REFUTING (of Model M's applicability to real constructed pairs — never of the theorem) — **any** of, with ≥ 3 pairs individually agreeing

1. **P4 reversed** — pooled `D_trip ≤ 0` with the one-sided 95 % interval excluding N1's predicted
   value: estimating `β` does **not** inflate the trader's location error, i.e. the channel carrying
   1.64–2× of OP1's entire shortfall is absent in data.
2. **P2 outside** N1's 1–99 % band in the same direction for a strict majority of pairs.
3. **P3 reversed** — `S` below N2's 5th percentile: the penalty *falls* with leg correlation, the
   opposite of the theorem's signed prediction.
4. **P5 reversed** — `R̂W` inside N3's (zero) band at every `τ` while N1's band excludes it.

### 9.3 AMBIGUOUS

Anything else. Explicitly including: a P1 slope indistinguishable from N5's (`β₀` drift dominates —
a real and reportable finding, not a verdict); a P2/P4 split across pairs; an anchor-local
admissible fraction between 50 % and the majority threshold.

### 9.4 NOT RUN

* **Already declared:** predictions **(v) and (vi)**, the rate arm, on the screening evidence of
  §3.6.
* The **whole primary** is NOT RUN if: fewer than 3 pairs survive §3.5; or **V6, V7 or V8** fails
  its stated criterion; or the anchor-local admissible fraction is < 50 % for a majority of pairs.

### 9.5 Mandatory in every branch

* Attribution against **N3** (OP1-only), **N4** (two-component) and **N5** (`β₀` drift) as well as
  N1. A prediction that fails on real data, passes on N1 and also fails on N4 is a failure of the
  *two-timescale specification*, not of the hedge-ratio channel.
* The `c`-drift table (screening vs anchor-local vs final year) in the form of test 2's §7.6; the
  admissible fraction per pair; the lag ladder; and `Z_β` recomputed on the held-out sample.
* **A negative result is a result** and is written up with the same detail as a positive one.

---

## 10. Robustness arms (reported always; cannot upgrade any verdict)

1. `Δ ∈ {4 h, 1 d}`. 2. `τ ∈ {7, 14, 56}` d. 3. `T_L ∈ {900, 1 400}` d. 4. `κ̂` from the ACF ladder
at `h ∈ {24, 168, 720}` instead of the AR(1) MLE. 5. Replication on the screening 40 %. 6. Anchor
step `∈ {3.5, 14}` d. 7. Era split at the median anchor date. 8. Estimator = exact Gaussian AR(1)
MLE for `(μ̂, ŝ)`. 9. **DOLS** (Conjecture 11 arm). 10. Orientation flipped (`A ↔ B`) — a free
specification test. 11. Panel formed without `χ`-stratification (EG `t` order alone). 12. The
`G6`-relaxed panel at `Z_β ≤ 1.81` (V5's q99) — information only. 13. The 146-pair admissible set
pooled, equal-weight, as a low-power breadth check.

---

## 11. Disclosures

* **The universe rule pre-dates this test** and was frozen 2026-08-06 for test 2. G2, G3a, G3b, the
  coverage methodology, the execution-lag discipline and the "every anchor used" batching rule are
  inherited **verbatim** — the conservative direction, since they were frozen for a different
  instrument.
* **`Z_β` was measured on screening data before freezing and its median is 0.99** — i.e. the
  block-to-block dispersion of `β̂` already looks like what Proposition 1 predicts. This is a crude,
  in-sample, three-block version of what P2 tests out of sample, and it is **disclosed as evidence
  seen before freezing**: the held-out P2 is therefore not fully independent of it *in spirit*. What
  the held-out test adds and the screen does not touch: the `T`-scaling (P1), the paired location-
  error contrast (P4), the `χ`-grading (P3) and the induced random-walk share (P5).
* **Nothing after the screening split has been read.** The screen, the cost model, the panel
  formation and every validation gate use only the first 40 % (and, for the cost model, a 14-day
  window inside it). Today's quoted spread is measured in the held-out calendar period, is a cost
  input rather than an outcome, and is not used in any primary tier.
* **Five corrections were made during screening and validation** (C1–C5, §3.4 and §8) and are
  recorded in place with their reasons. Two of them (C4, C5) were forced by validation gates that
  **failed as posed**. Nothing was changed after seeing a held-out result, because no held-out
  result exists.
* **Reproducibility.** Seeds `20260811` for all synthetic work; the held-out run will use
  `20260812`. Draws: N1/N2/N3 2 000, N4/N5 400, V-gates as tabulated. Raw klines (33 MB) are
  gitignored; the fetcher, manifest, the complete 1 596-pair screening table, `screen2.json`, the
  cost model, the panel JSON and every validation JSON are committed.

---

## 12. What this can and cannot establish

* It **cannot** confirm or refute the theorem: Props 1–3, Thm 4, Cor 4.1, Prop 5 and Thm 9(a,c) are
  proven, and Theorem 7 rests on (H3), which is measured to ≤ 1.1 % at `χ = 0` and is known to be
  **incomplete at `χ ≠ 0`** (§5, violation 9).
* It **can** establish, for the first time in this programme, whether the **hedge-ratio channel
  exists in real data at the predicted size and with the predicted `χ`-signature** — i.e. whether
  Model M's account of *why an in-sample statistical-arbitrage edge decays out of sample* is the
  right account, or whether the decay is dominated by genuine `β₀` drift, which the theorem does not
  model and which prediction (i)'s rate test is built to separate.
* It **cannot** say anything about the rate-level or path-level predictions (v)–(vi): declared NOT
  RUN in §3.6 on screening evidence.
* **What the pre-registration stage already establishes, independent of anything downstream:**
  1. **Cross-coin spot pairs are a materially better instrument for this programme than either
     previous one** — `κ_h` flatness 1.20 (vs 3.4–168), execution-lag loss 0–21 % (vs 71–91 %),
     `corr(u, Δx) ≥ 0.9988`, `c = 0.010–0.022` (vs 1.32–4.86), 146 admissible pairs (vs 1).
  2. **And they are still not tradeable as a band strategy**: 0.6–2.3 reversals per 28-day window
     against the 8 required. The binding constraint has moved from cost (test 2) to **reversion
     speed**: a 6–26 day half-life against a 5.6-year sample gives `Θ = 19–83` where the theorem
     wants 400.
  3. **Two natural test statistics are unusable at this geometry** and were caught in simulation
     (V2, V0b) rather than on data.
* **Where a NOT-RUN or an AMBIGUOUS would point.** If `β₀` drift dominates at every span, the
  binding constraint is that cointegrating relations between crypto majors are not stable over the
  spans the theorem needs, and the next instrument class is one whose `β₀` is *structurally*
  pinned but still has to be estimated — a dual-listed share pair, or an ETF against a subset of its
  own basket — where drift in `β₀` is bounded by construction rather than by hope.

---

*Frozen on commit. Any change after this commit is an amendment, dated and appended, and the
original text is not edited.*
