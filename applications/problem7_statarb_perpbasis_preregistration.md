# Pre-registration — testing the OU break-even data-span theorem on crypto perpetual-spot basis

*Branch `applications/problem7-statarb-perpbasis`. Written and frozen 2026-08-06.*

*Written AFTER (i) data acquisition and QC, (ii) a **universe-wide** stationarity / OU-fit /
tradeability screen on a designated **screening subsample** (chronologically first 40 %) only,
(iii) a measured cost model, and (iv) validation of the statistical null **and of the design
itself** against synthetic OU ground truth, including controls matched to each candidate
instrument — and **BEFORE** any profitability quantity of any kind has been computed on any
held-out subsample. `fetch_*.py`, `scan_universe*.py`, `screen*.py`, `cost_model.py` and
`select_panel*.py` compute no PnL; `synthetic_validation.py`, `matched_validation.py`,
`n4_control.py`, `n4_twocomp.py` and `freq_check.py` touch no held-out price. Every gate,
threshold and correction below was fixed on that evidence, and each correction is recorded in
place rather than absorbed.*

**Headline of the pre-registration stage — a NO-GO, established before spending a backtest.**
The frozen gates admit **one** instrument (DOGEUSDT) at the frequency where the design is valid.
Under the frozen decision rule that is **not enough to produce either verdict**, so the primary
test is **not run**, and the reported result of this document is the screening finding itself
(§3.5, §9.3). The first applied test had to burn an entire backtest, and an adversarial
verification pass, to discover a defect of the same class. Finding it in the screen is the
improvement.

---

## 0. What the first applied test left behind

The first test (`applications/problem7_statarb_test_{preregistration,results}.md`, NYMEX front
calendar spreads) was adversarially verified and **DOWNGRADED**: its "REFUTING" verdict rested on
instrument defects, not on the theorem. Three were named; this document is organised around them.

| first test's defect (verification §10.2, §10.3, §10.8) | what is done here |
|---|---|
| the **traded** series was not the **modelled** series — the PnL rule deleted the monthly roll increment, which carried 124 % / 93 % / 55 % of HO's / RB's / NG's measured reversion; the traded stream had a unit root in all four instruments | a perpetual has **no expiry and no roll**. The traded stream *is* the quoted stream; the only residual is the log-vs-simple convexity of the two legs, which is measured (`corr(u, Δx) = 0.978–0.9996`, §3.3), gated (G4) and reported as a dual read-out (§4, §7) |
| the design gated on the quoted **level** (ADF) and on **e-foldings**, not on the **tradeable increment** and on **band crossings**; the ergodic rate never ran (1.3–5.5 crossings/window against 10–49 implied) | **G2** gates on the tradeable increment *with the execution lag applied*; **G3** gates on band crossings directly. Both are pre-registered **exclusion** criteria applied to all 57 candidates (§3). They are what produces the NO-GO |
| the REFUTING branch had no per-instrument requirement and fired on a batching truncation that silently discarded a third of one instrument's anchors | the decision rule is **symmetric** (§9); every interval construction considered in V2 uses **every** anchor by construction (`np.array_split`); the batching is chosen by measured coverage |

---

## 1. The theorem under test (given, not re-derived)

`notes/problem7_statistical_arbitrage/attempt1.md`, adversarially verified 2026-08-06. For a
spread that is exactly OU, `dX_s = κ(μ − X_s)ds + σ dW_s`, observed on a training window of span
`T` at spacing `Δ`, traded with the plug-in Bertram double-threshold policy frozen at time 0 and
a known round-trip cost `c̃`, the **true** expected long-run profit rate is

```
R(T, Δ, c̃) = Π̃*(c̃) · [ 1 − 𝒜(c, κΔ)/(κT) ] + O(T⁻²),      c := c̃/s ,  s := σ/√(2κ)
𝒜(c, x)   = Q(c)·[ ¼Ψ′(c)² φ_s(x) + φ_μ(x) ],  Q = 2a*/(2a*−c),  Ψ′ = a* − c/(a*(2a*−c))
Π̃*(c̃)    = σ√(κ/π) e^{−a*(c)²/2},             a*(c) = unique root of c = 2a − 2D(a)
```

with `φ_s(x) = x coth x`, `φ_μ(x) = (x/2)coth(x/2)`, `D(a) = √2·Dawson(a/√2)`.

**This document does not question the theorem.** It is proven mathematics with a matching
minimax lower bound. What is under test is the *applicability* of its model to a real,
continuously quoted, re-basing-free series. Four falsifiable predictions:

| | prediction | source |
|---|---|---|
| **(i)** | the realised rate is **strictly positive at every finite training span** | Theorem 4 |
| **(ii)** | the realised rate rises toward the oracle **as `1/(κT)`** | Theorem 3 |
| **(iii)** | break-even span `κT*(δ) = 𝒜(c)/δ` | Corollary 7 |
| **(iv)** | ≥ 81.9 % of the shortfall comes from the **mean** `μ̂`, ≤ 18.1 % from the scale `ŝ` | Corollary 5 |

**Confound explicitly avoided.** The theorem assumes the spread is already correctly specified as
one OU. It does **not** cover hedge-ratio error — still the programme's sharpest open item, and
still untouched by the first applied test. Every series here is a fixed **1:−1 coin-for-coin**
relationship between two simultaneously quoted prices of the same asset, on the same venue, in
the same numéraire. No hedge ratio, no cointegration vector, no index relationship, and no step
of the procedure estimates one.

---

## 2. Instrument: Binance USDT-M perpetual vs Binance spot, log-basis

**Series.** For each symbol, at bar close (UTC),

```
x_t := ln F_t − ln S_t     F = USDT-M PERPETUAL close, S = SPOT close, same symbol,
                           same venue, same quote asset, same wall-clock bar
```

`F` from `fapi/v1/klines`, `S` from `api/v3/klines`, both public and keyless. Bars are aligned by
**intersection of `open_time`**, so a bar exists only when both books printed it (14 of 48 912
hourly perp bars dropped, 0.03 %; `manifest.json` records the counts). Sample
`[2021-01-01, 2026-08-01)` UTC: **48 898 hourly bars** (screening 19 559, to 2023-03-27 12:00;
held-out 29 339) and **195 578 fifteen-minute bars** (screening 78 231; held-out 117 347),
identical for all panel members.

**Why this instrument.**

1. **No hedge ratio.** One perp contract is 1 coin of notional; one spot unit is 1 coin. The
   delta-neutral book is exactly `(+1, −1)` coins — contractual, never estimated.
2. **No expiry, no roll, no re-basing** — the defining property of a perpetual, and precisely
   what the first test's verification asked for ("a continuously quoted series with no
   re-basing"). There is no handover increment, so the PnL rule cannot delete part of the
   reversion.
3. **Same venue, same numéraire**, so the basis carries no stablecoin-peg or cross-venue-credit
   wedge.
4. **The drift mechanism is named.** A perpetual has no expiry to force convergence; the only
   structural force pulling `F` to `S` is the funding payment. The OU's `κ(μ−x)` drift has an
   explicit economic counterpart here — which is more than most spreads offer.

**Rejected in advance, with reasons, before any PnL was computed:**

* **Dated (quarterly) futures basis** — expiry ⇒ a roll ⇒ a modelled-vs-traded wedge, the exact
  defect that sank the first test. Structurally unsuitable; the exclusion is pre-registered, as
  the verification asked.
* **COIN-M (inverse) perpetual basis** — non-linear in the underlying, coin-settled, so the
  delta-neutral weights are price-dependent: an estimated ratio in all but name.
* **Cross-venue perp–perp basis** (e.g. Binance vs Bybit) — shares both good properties and is
  cheaper to trade (futures fees on both legs, no 0.10 % spot leg), but adds a venue-credit /
  capital-mobility premium and a second data source. **Not part of this test**; §12 identifies it
  as the instrument this pre-registration's NO-GO points to next.
* **Equity/ETF pairs, cross-asset crypto pairs** — estimated hedge ratio.

---

## 3. Universe, screening subsample, and the admissibility gates

**Universe rule** (fixed before the first fetch, `fetch_data.py` docstring): Binance USDT-M
`PERPETUAL`, `quoteAsset == USDT`, `status == TRADING`, `onboardDate ≤ 2020-12-31`, with a
Binance SPOT pair of the same symbol that is `TRADING` and whose own first daily bar is
`≤ 2020-12-31`; stablecoins, index products and leveraged tokens excluded by name. **57 symbols
qualify, and every one is screened.** There is no liquidity cut and no discretionary exclusion;
liquidity (screening-period perp quote volume) is used only to *order* the admissible set.

### 3.1 The gates (frozen)

| gate | criterion | why |
|---|---|---|
| **G0** | ≥ 15 000 aligned screening bars, ≥ 99.5 % contiguous | data QC (all 57 pass; contiguity 0.9996) |
| **G1** | ADF (constant) on `x` rejects at **1 %** | the level is stationary at all |
| **G2** | HAC `t`-statistic of `β` in `x_{t+2} − x_{t+1} = α + β(x_t − x̄)` is **≤ −2.5**, HAC bandwidth = **24 hours** in bars | *the reversion must be available to a position holder.* This is the **PnL-bearing** increment with the pre-registered 1-bar execution lag already applied — verification gate 1, which all four NYMEX instruments failed |
| **G3a** | expected band reversals per evaluation window `τ` ≥ **8** | verification gate 2. `R` is an **ergodic** rate assembled from completed half-cycles; V1/V4 (§8) show it is not merely noisy but **biased negative** below ≈ 2 reversals per window |
| **G3b** | observed / OU-implied reversal count ∈ **[0.25, 4]** | the crossing rate must be within a factor 4 of an OU with the same `(κ_eff, s)` |
| **G4** | `corr(u_t, Δx_t) ≥ 0.97` on the screening subsample | the traded increment must *be* the modelled increment (§4) |
| ~~G5~~ | ~~kurtosis ≤ 200~~ — **RETIRED** | kurtosis of a fixed continuous-time process is not invariant to the sampling interval, so one threshold cannot mean the same thing at two frequencies. Retiring a gate that cannot be frequency-comparable is a correction; loosening its threshold would have been tuning. Fat-tailedness is demoted to a declared violation (§5) and to the fidelity ranking |

**Correction recorded in place (2026-08-06, before any held-out number existed).** The first
15-minute screen used `lib.ols_t`'s hourly default HAC bandwidth of 24 *bars* (= 6 h) and G2's
`t`-statistics collapsed for that reason alone. The bandwidth is now passed explicitly as 24
*hours* in bars. Both the defect and the fix are in the code comments.

### 3.2 Cost tiers and the frozen two-branch rule

`c̃` = round-trip cost of one **reversal** = `2·k₁`, `k₁` = one-way all-in cost of one unit of the
spread = one spot trade **plus** one perp trade:

```
k₁ = fee_spot + fee_perp + halfspread_spot + halfspread_perp ,     c̃ = 2 k₁
```

(a reversal trades 2 units, matching attempt1's convention exactly).

**Fees, fetched 2026-08-06.** Binance spot Regular User (VIP 0) **0.100 % maker and 0.100 %
taker**, with a 25 % BNB discount — read off the fee-schedule page. USDⓈ-M futures Regular User
**0.020 % maker / 0.050 % taker** — Binance's own worked example in the futures-fee FAQ uses
exactly these for a "Regular User"; **disclosed honestly**, the fee-schedule page's futures row
could not be parsed unambiguously by the fetch (it returned 0.095 %/0.075 %, matching no
documented USDⓈ-M tier). The `×2` arm brackets the ambiguity.

**Half-spreads, measured, historical and in-sample.** Roll (1984) on 1-minute klines from 14 days
inside the screening window, per leg, from the public `data.binance.vision` archive, floored at
half a tick. Today's quoted spread (40 live `bookTicker` snapshots per leg) is **not** used in
the primary: it is measured in the held-out calendar period and, for a name whose liquidity has
changed since 2021, it is simply the wrong number (KNCUSDT quotes 9.8 bp today against a 3.5 bp
in-sample Roll estimate). It is reported as the `quoted_today` arm. Roll on 1-minute bars is an
**upper** bound on the quoted spread — it also contains transient impact — so the `×0.5` arm
brackets it from the other side.

| tier | definition | `c̃` |
|---|---|---|
| **T1** | taker both legs, in-sample Roll half-spreads | 34.3 / 38.2 / 35.6 / 42.7 / 41.4 / 35.1 / 44.5 / 45.2 / 38.7 bp for BTC/ETH/XRP/SOL/DOGE/BNB/KNC/FIL/THETA |
| **T2** | maker both legs with the BNB discount, `2·(0.075 % + 0.018 %)` | **18.60 bp, flat for every symbol** — a resting limit order crosses no spread, and the Bertram double-threshold policy *is* a resting-limit-order policy |

> **Frozen branch rule.** Gate at **T1**. If ≥ 3 symbols are admissible, the panel is formed at
> T1. Otherwise the "no-go at the retail taker tier" outcome is itself reported as a finding and
> the panel is re-formed at **T2** by the identical gates, with the fill-risk caveat declared.

For the universe scan T1 is evaluated at a strict **lower bound** (fees + half a tick), which is
computable for all 57 without extra data; `G3a` is monotone decreasing in cost, so only
lower-bound-admissible symbols can be admissible at the real T1 cost, and those few are re-gated
at their measured T1 cost. No symbol can be wrongly excluded by this shortcut.

### 3.3 Screening results — all 57 candidates, hourly

`c@T1` is the lower-bound taker cost; `c@T2 = 18.60 bp / s`. `rev/τ` uses `τ = 4320` hours.
Held-out data is untouched throughout.

| symbol | screen vol | s (bp) | kurt | flat | HL (h) | β_nolag | β_lag1 | t | corr(u,Δx) | c@T1 | rev/τ@T1 | c@T2 | rev/τ@T2 | ratio@T2 | fail@T2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BTCUSDT | 1.23e+13 | 7.13 | 71 | 57 | 42.3 | -0.1433 | -0.0385 | -4.59 | 0.9994 | 4.210 | 1.5 | 2.608 | 2.9 | 0.45 | G3a |
| ETHUSDT | 6.18e+12 | 8.49 | 63 | 56 | 38.9 | -0.1593 | -0.0680 | -4.00 | 0.9993 | 3.545 | 1.5 | 2.191 | 2.9 | 0.32 | G3a |
| XRPUSDT | 9.25e+11 | 11.29 | 117 | 84 | 37.4 | -0.2302 | -0.0419 | -3.86 | 0.9970 | 2.971 | 2.4 | 1.647 | 4.2 | 0.33 | G3a |
| SOLUSDT | 8.31e+11 | 67.81 | 810 | 3 | 10.7 | -0.0755 | -0.0235 | -0.79 | 0.9782 | 0.525 | 0.9 | 0.274 | 1.8 | 0.01 | G2,G3a,G3b,G5 |
| DOGEUSDT | 8.24e+11 | 12.68 | 77 | 55 | 25.6 | -0.3124 | -0.0880 | -3.36 | 0.9918 | 2.522 | 13.9 | 1.467 | 17.9 | 0.87 | **none** |
| BNBUSDT | 7.68e+11 | 10.83 | 20 | 38 | 28.8 | -0.2270 | -0.0661 | -9.84 | 0.9990 | 2.829 | 8.6 | 1.718 | 12.6 | 0.80 | **none** |
| ADAUSDT | 6.15e+11 | 10.34 | 56 | 71 | 35.1 | -0.2242 | -0.0462 | -2.75 | 0.9990 | 3.116 | 2.4 | 1.799 | 3.8 | 0.30 | G3a |
| ETCUSDT | 4.39e+11 | 12.84 | 990 | 71 | 30.3 | -0.3007 | -0.0536 | -2.95 | 0.9919 | 2.641 | 2.4 | 1.449 | 6.0 | 0.34 | G3a,G5 |
| DOTUSDT | 4.02e+11 | 11.80 | 27 | 85 | 35.7 | -0.2712 | -0.0315 | -5.46 | 0.9970 | 2.597 | 3.3 | 1.576 | 4.2 | 0.30 | G3a |
| LTCUSDT | 3.72e+11 | 10.45 | 127 | 96 | 38.0 | -0.2663 | -0.0085 | -0.70 | 0.9989 | 3.031 | 1.5 | 1.781 | 2.9 | 0.25 | G2,G3a,G3b |
| AVAXUSDT | 3.6e+11 | 15.93 | 307 | 55 | 23.4 | -0.3297 | -0.1034 | -3.03 | 0.9955 | 1.935 | 7.3 | 1.167 | 11.7 | 0.43 | G5 |
| LINKUSDT | 3.34e+11 | 10.38 | 50 | 86 | 39.2 | -0.2235 | -0.0304 | -4.18 | 0.9975 | 3.013 | 2.9 | 1.791 | 3.3 | 0.30 | G3a |
| AXSUSDT | 3.16e+11 | 22.39 | 190 | 66 | 29.3 | -0.2957 | -0.0902 | -1.86 | 0.9862 | 1.375 | 8.6 | 0.831 | 13.9 | 0.52 | G2 |
| FILUSDT | 2.49e+11 | 12.70 | 196 | 68 | 26.6 | -0.3477 | -0.0857 | -2.78 | 0.9957 | 2.369 | 4.9 | 1.464 | 10.4 | 0.53 | **none** |
| NEARUSDT | 2.46e+11 | 14.52 | 178 | 88 | 35.4 | -0.2813 | -0.0256 | -2.32 | 0.9969 | 2.384 | 3.8 | 1.281 | 8.2 | 0.49 | G2 |
| ATOMUSDT | 2.16e+11 | 19.30 | 6066 | 85 | 17.0 | -0.5031 | -0.1803 | -2.52 | 0.9929 | 1.627 | 1.5 | 0.964 | 3.3 | 0.08 | G3a,G3b,G5 |
| BCHUSDT | 1.96e+11 | 23.82 | 12834 | 107 | 7.8 | -0.7431 | -0.1139 | -3.68 | 0.9984 | 1.396 | 0.2 | 0.781 | 1.1 | 0.01 | G3a,G3b,G5 |
| TRXUSDT | 1.73e+11 | 14.23 | 1409 | 45 | 21.8 | -0.2861 | -0.2096 | -2.14 | 0.9954 | 3.291 | 2.2 | 1.308 | 4.6 | 0.18 | G2,G3a,G3b,G5 |
| AAVEUSDT | 1.34e+11 | 13.69 | 30 | 86 | 32.5 | -0.3077 | -0.0378 | -6.96 | 0.9985 | 2.280 | 5.5 | 1.359 | 7.7 | 0.45 | G3a |
| CRVUSDT | 1.34e+11 | 17.83 | 777 | 89 | 20.5 | -0.5273 | -0.0045 | -0.23 | 0.9913 | 1.741 | 9.3 | 1.043 | 18.6 | 0.56 | G2,G5 |
| SUSHIUSDT | 1.34e+11 | 45.50 | 16678 | 151 | 3.0 | -0.9420 | +0.0044 | 1.44 | 0.9890 | 0.670 | 1.1 | 0.409 | 1.1 | 0.00 | G2,G3a,G3b,G5 |
| UNIUSDT | 1.27e+11 | 15.37 | 2878 | 108 | 20.8 | -0.5278 | -0.0701 | -2.14 | 0.9985 | 2.081 | 1.5 | 1.210 | 3.1 | 0.10 | G2,G3a,G3b,G5 |
| THETAUSDT | 1.12e+11 | 13.56 | 116 | 65 | 28.6 | -0.3101 | -0.0499 | -4.08 | 0.9959 | 2.263 | 7.5 | 1.371 | 12.4 | 0.64 | **none** |
| XLMUSDT | 1.1e+11 | 26.39 | 10746 | 95 | 9.6 | -0.6703 | -0.1551 | -4.91 | 0.9854 | 1.337 | 2.0 | 0.705 | 2.7 | 0.03 | G3a,G3b,G5 |
| VETUSDT | 1.03e+11 | 19.05 | 5211 | 94 | 18.1 | -0.5336 | -0.1162 | -2.71 | 0.9974 | 1.596 | 2.4 | 0.976 | 5.1 | 0.13 | G3a,G3b,G5 |
| ZILUSDT | 1.02e+11 | 15.42 | 183 | 69 | 31.1 | -0.2902 | -0.0356 | -2.33 | 0.9976 | 1.967 | 5.7 | 1.207 | 9.3 | 0.47 | G2 |
| XTZUSDT | 9.69e+10 | 16.84 | 1593 | 74 | 25.7 | -0.3343 | -0.1782 | -1.76 | 0.9769 | 1.822 | 2.0 | 1.104 | 4.6 | 0.18 | G2,G3a,G3b,G5 |
| ALGOUSDT | 9.68e+10 | 12.47 | 65 | 76 | 38.5 | -0.2175 | -0.0448 | -2.46 | 0.9986 | 2.519 | 3.3 | 1.491 | 6.4 | 0.48 | G2,G3a |
| RUNEUSDT | 9.41e+10 | 22.35 | 2027 | 44 | 12.5 | -0.4253 | -0.2362 | -2.13 | 0.9881 | 1.456 | 8.8 | 0.832 | 17.7 | 0.28 | G2,G5 |
| ENJUSDT | 7.68e+10 | 18.50 | 739 | 87 | 25.4 | -0.3967 | -0.0686 | -2.39 | 0.9949 | 1.632 | 7.3 | 1.006 | 12.6 | 0.46 | G2,G5 |
| GRTUSDT | 7.51e+10 | 22.82 | 3352 | 51 | 14.1 | -0.4279 | -0.2650 | -2.44 | 0.9932 | 1.336 | 6.4 | 0.815 | 8.6 | 0.15 | G2,G3b,G5 |
| EGLDUSDT | 6.85e+10 | 17.06 | 67 | 59 | 37.0 | -0.2003 | -0.0699 | -2.36 | 0.9973 | 1.828 | 3.8 | 1.090 | 5.1 | 0.28 | G2,G3a |
| YFIUSDT | 6.77e+10 | 21.17 | 7344 | 168 | 14.5 | -0.7858 | +0.0689 | 1.88 | 0.9970 | 1.459 | 1.5 | 0.879 | 3.3 | 0.06 | G2,G3a,G3b,G5 |
| 1INCHUSDT | 6.68e+10 | 43.91 | 14348 | 122 | 5.2 | -0.8558 | -0.0450 | -5.53 | 0.9952 | 0.699 | 1.5 | 0.424 | 3.3 | 0.02 | G3a,G3b,G5 |
| KNCUSDT | 6.67e+10 | 16.25 | 64 | 83 | 29.5 | -0.3494 | -0.0329 | -3.37 | 0.9974 | 1.922 | 10.8 | 1.145 | 19.7 | 0.91 | **none** |
| ZECUSDT | 6.57e+10 | 13.43 | 85 | 102 | 29.3 | -0.3840 | -0.0584 | -1.43 | 0.9943 | 2.372 | 5.1 | 1.385 | 20.5 | 1.09 | G2 |
| NEOUSDT | 5.69e+10 | 14.03 | 160 | 74 | 33.1 | -0.2883 | -0.0447 | -2.28 | 0.9979 | 2.202 | 2.4 | 1.325 | 5.1 | 0.29 | G2,G3a |
| SNXUSDT | 5.62e+10 | 18.22 | 1350 | 99 | 24.9 | -0.4482 | -0.0343 | -2.81 | 0.9941 | 1.761 | 6.0 | 1.021 | 10.8 | 0.39 | G5 |
| RSRUSDT | 5.48e+10 | 21.09 | 1343 | 79 | 21.3 | -0.4409 | -0.1038 | -1.85 | 0.9941 | 1.475 | 7.3 | 0.882 | 14.4 | 0.40 | G2,G5 |
| RLCUSDT | 5.32e+10 | 30.93 | 1093 | 61 | 15.6 | -0.4477 | -0.0743 | -2.98 | 0.9959 | 1.004 | 4.6 | 0.601 | 9.5 | 0.16 | G3b,G5 |
| KAVAUSDT | 5.31e+10 | 20.29 | 1867 | 92 | 23.0 | -0.4563 | -0.0777 | -2.26 | 0.9956 | 1.482 | 5.1 | 0.917 | 8.6 | 0.27 | G2,G5 |
| KSMUSDT | 5.21e+10 | 19.33 | 1380 | 93 | 25.7 | -0.4132 | -0.0671 | -2.42 | 0.9843 | 1.589 | 4.2 | 0.962 | 6.4 | 0.23 | G2,G3a,G3b,G5 |
| STORJUSDT | 5.21e+10 | 23.85 | 2225 | 69 | 19.6 | -0.4286 | -0.1228 | -2.43 | 0.9972 | 1.314 | 7.3 | 0.780 | 13.5 | 0.32 | G2,G5 |
| QTUMUSDT | 5.09e+10 | 16.57 | 336 | 55 | 27.7 | -0.2607 | -0.0576 | -1.62 | 0.9991 | 1.924 | 5.1 | 1.122 | 10.4 | 0.44 | G2,G5 |
| BANDUSDT | 4.71e+10 | 30.33 | 561 | 28 | 16.2 | -0.2135 | -0.0687 | -3.92 | 0.9945 | 1.005 | 2.7 | 0.613 | 4.4 | 0.08 | G3a,G3b,G5 |
| COMPUSDT | 4.58e+10 | 11.80 | 10 | 90 | 34.0 | -0.3129 | -0.0167 | -3.43 | 0.9995 | 2.665 | 7.5 | 1.576 | 17.7 | 1.22 | **none** |
| BELUSDT | 4.57e+10 | 84.91 | 739 | 9 | 10.7 | -0.1680 | -0.0779 | -4.01 | 0.9775 | 0.367 | 2.0 | 0.219 | 2.4 | 0.02 | G3a,G3b,G5 |
| TRBUSDT | 4.54e+10 | 23.98 | 488 | 66 | 23.5 | -0.4030 | -0.0304 | -2.76 | 0.9969 | 1.429 | 8.2 | 0.776 | 17.9 | 0.51 | G5 |
| IOSTUSDT | 4.48e+10 | 18.00 | 1498 | 80 | 24.1 | -0.3913 | -0.1139 | -1.68 | 0.9975 | 1.694 | 6.4 | 1.033 | 9.5 | 0.33 | G2,G5 |
| DASHUSDT | 4.4e+10 | 14.47 | 1700 | 96 | 25.2 | -0.4291 | -0.0980 | -1.71 | 0.9892 | 2.205 | 3.8 | 1.286 | 9.1 | 0.39 | G2,G5 |
| IOTAUSDT | 3.84e+10 | 20.62 | 52 | 54 | 36.9 | -0.1911 | -0.0665 | -3.15 | 0.9974 | 1.530 | 5.5 | 0.902 | 7.3 | 0.36 | G3a |
| BATUSDT | 3.79e+10 | 14.36 | 145 | 86 | 35.5 | -0.2763 | -0.0486 | -1.76 | 0.9935 | 2.223 | 5.5 | 1.296 | 9.1 | 0.55 | G2 |
| ONTUSDT | 3.54e+10 | 15.69 | 565 | 70 | 32.0 | -0.2699 | -0.1128 | -1.56 | 0.9951 | 1.935 | 3.8 | 1.185 | 4.6 | 0.24 | G2,G3a,G3b,G5 |
| SKLUSDT | 3.45e+10 | 20.39 | 169 | 78 | 28.3 | -0.3426 | -0.0571 | -1.88 | 0.9975 | 1.510 | 8.2 | 0.912 | 17.4 | 0.66 | G2 |
| ZRXUSDT | 3.14e+10 | 17.42 | 157 | 81 | 33.2 | -0.2873 | -0.0725 | -1.96 | 0.9945 | 1.911 | 5.5 | 1.068 | 10.8 | 0.53 | G2 |
| ZENUSDT | 2.99e+10 | 20.14 | 451 | 108 | 28.7 | -0.4110 | -0.0459 | -1.56 | 0.9924 | 1.516 | 5.1 | 0.924 | 7.7 | 0.30 | G2,G3a,G5 |
| ICXUSDT | 2.92e+10 | 37.50 | 412 | 19 | 16.4 | -0.2199 | -0.0473 | -2.58 | 0.9984 | 0.839 | 3.8 | 0.496 | 9.9 | 0.15 | G3b,G5 |

**Readings.**

* **The basis is small relative to fees.** `s` (screening sd of the log basis) is **7.1–84.9 bp**,
  median 17.1 bp, while `c̃` is 18.6–45 bp. Hence `c = c̃/s` is **0.22–4.21** — one to two orders
  of magnitude larger than the first test's NYMEX `c` of 0.013–0.097. Large `c` is not a problem
  for the theorem (`𝒜 → c²/4 + 2`), but it pushes the Bertram band out to ±1.2–2.6 `s` and
  therefore makes crossings rare.
* **The reversion is real, and mostly *not* available to a position holder.** For the five panel
  members `β_nolag` is −0.227 to −0.349 per hour; after the one-bar execution lag `β_lag1` is
  −0.033 to −0.088, i.e. **71–91 % of the raw lag-1 reversion is bid–ask bounce and last-trade
  non-synchrony between the two books** (ratio `β_nolag/β_lag1` = 3.4–10.6). It is still
  significantly negative — so there is a genuine fast tradeable component, which is exactly why
  the contaminated control of §7 is a two-component OU and not iid noise — but the gap is the
  single most important fact in this screen.
* **`κ_h` is not flat.** `κ_h := −ln ACF(h)/h` falls by a factor **3.4 to 168** across
  `h = 1 … 168` bars. These are strongly two-timescale processes, worse than the NYMEX spreads
  (flatness 1.36–6.24).
* **The traded increment is the modelled increment.** `corr(u_t, Δx_t) = 0.978–0.9996`. The
  cumulative wedge is a slow drift of −27 to +16 `s` over 19 559 bars, from the differing realised
  variance of the two legs — real, small per bar, and *measured* rather than assumed. Nothing is
  deleted. This is the confound the first test failed on, and it is quantitatively absent here.

### 3.4 Branch outcome

* **T1, lower bound:** 3 of 57 admissible (DOGEUSDT, BNBUSDT, KNCUSDT).
* **T1, measured cost:** DOGE `rev/τ = 12.6` (pass); BNB `7.3` and KNC `5.1` (**fail G3a**).
  ⇒ **1 of 57.** The branch rule fires.

> **Finding, independent of anything downstream: at Binance retail taker fees, the perp–spot log
> basis of the liquid USDT universe is not band-tradeable. Exactly one of 57 symbols clears the
> band-crossing feasibility gate.**

* **T2 (maker + BNB, 18.60 bp), hourly:** **6 of 57 admissible** — DOGEUSDT, BNBUSDT, FILUSDT,
  THETAUSDT, KNCUSDT, COMPUSDT. Panel = the 5 highest-liquidity of those:
  **DOGEUSDT, BNBUSDT, FILUSDT, THETAUSDT, KNCUSDT**.

| panel | s (bp) | `c`@T2 | `a*` | band (bp) | HL_eff (h) | rev/τ | ratio | `β_lag1` (t) | κ_h flat | kurt |
|---|---|---|---|---|---|---|---|---|---|---|
| DOGEUSDT | 12.68 | 1.467 | 1.487 | ±18.9 | 25.6 | 17.9 | 0.87 | −0.0880 (−3.36) | 55 | 77 |
| BNBUSDT | 10.83 | 1.718 | 1.596 | ±17.3 | 28.8 | 12.6 | 0.80 | −0.0661 (−9.84) | 38 | 20 |
| FILUSDT | 12.70 | 1.464 | 1.486 | ±18.9 | 26.6 | 10.4 | 0.53 | −0.0857 (−2.78) | 68 | 196 |
| THETAUSDT | 13.56 | 1.371 | 1.444 | ±19.6 | 28.6 | 12.4 | 0.64 | −0.0499 (−4.08) | 65 | 116 |
| KNCUSDT | 16.25 | 1.145 | 1.337 | ±21.7 | 29.5 | 19.7 | 0.91 | −0.0329 (−3.37) | 84 | 64 |

### 3.5 The frequency decision, and the second NO-GO

The hourly design **fails its own matched control** (§8, gates N4/V-F), so it is not shipped.
Re-screened at **Δ = 15 minutes**, with the corrected HAC bandwidth and G5 retired:

| panel @15 min | s (bp) | `c` | band (bp) | rev/τ | ratio | `β_nolag` (t) | `β_lag1` (t) | ADF p | corr(u,Δx) | gates failed |
|---|---|---|---|---|---|---|---|---|---|---|
| DOGEUSDT | 14.11 | 1.318 | ±20.0 | 39.1 | 1.45 | −0.208 (−14.4) | −0.0920 (**−4.1**) | 4.7e-11 | 0.9950 | **none** |
| BNBUSDT | 11.45 | 1.625 | ±17.8 | 20.1 | 1.11 | −0.257 (−2.0) | −0.0003 (−0.0) | 1.7e-10 | 0.9996 | **G2** |
| FILUSDT | 12.82 | 1.451 | ±19.0 | 20.5 | 0.99 | −0.245 (−16.6) | −0.0593 (−2.4) | 1.4e-08 | 0.9990 | **G2** |
| THETAUSDT | 22.73 | 0.818 | ±26.5 | 12.8 | 0.17 | −0.255 (−7.3) | −0.2565 (−3.5) | 4.1e-09 | 0.9791 | **G3b** |
| KNCUSDT | 18.42 | 1.010 | ±23.4 | 39.5 | 1.31 | −0.287 (−16.2) | −0.1042 (−1.7) | 7.3e-08 | 0.9964 | **G2** |

The crossing gate now passes comfortably (12.8–39.5 reversals per window, against 8 required),
i.e. the frequency change fixes the problem it was made to fix. But **only DOGEUSDT clears the
tradeable-reversion gate G2** at 15 minutes: BNB's lagged loading is a point estimate of
−0.0003 (`t = −0.03`), FIL's `t = −2.4` and KNC's `t = −1.7` miss the −2.5 threshold, and THETA's
crossing ratio of 0.17 is outside `[0.25, 4]` — its band is set by a handful of enormous
dislocations (kurtosis 11 928).

> **Panel at the frequency where the design is valid: {DOGEUSDT}, one instrument.**

---

## 4. What "trading the basis" means, operationally

**Positions.** `pos = +1` is **long basis**: long 1 coin of perp, short 1 coin of spot. `pos = −1`
is **short basis**: short 1 coin of perp, long 1 coin of spot (the cash-and-carry leg). The book
is exactly delta-neutral in coin terms and needs **no rebalancing** — the perp basis has no
analogue of the calendar spread's roll.

**Signal and execution.** The band is frozen at the anchor. `sig_t = −1` if `x_t ≥ upper`, `+1` if
`x_t ≤ lower`, else carry. **The trade implied by `sig_t` is executed at the close of bar `t+1`** —
a one-bar execution lag, pre-registered, and *not* a detail: §3.3 shows 71–91 % of the raw lag-1
reversion does not survive one bar, and §8/V5 shows that without the lag the backtest manufactures a rate **27–50 %
above the oracle out of pure measurement noise** on synthetic data. Everything downstream uses the
lagged position.

**Exact P&L of the traded book.** Over bar `j → j+1`, per unit of spot notional,

```
u_j = (F_{j+1} − F_j)/S_j − (S_{j+1} − S_j)/S_j        (long-basis book; exact, no approximation)
```

— the coin-matched book's USDT value change `Q(ΔF − ΔS)` divided by its notional `Q·S_j`. The
modelled increment is `Δx_j = x_{j+1} − x_j`; the two differ only by the log-vs-simple convexity
of the two legs. **Both read-outs are reported**, and a disagreement in sign is a pre-registered
AMBIGUOUS verdict (§9). This replaces the first test's fatal *assumption* that traded and
modelled increments coincided.

**Three P&L streams, never mixed** (`pb_engine.run`):

| stream | contents |
|---|---|
| `price_pnl` | `Σ_j pos_j · u_j` — the basis move, the only thing the theorem models |
| `cost` | `k = c̃/2` per unit traded; a reversal trades 2 units and costs `c̃` exactly. The terminal position is **force-liquidated**, paying `k` |
| `carry_pnl` | funding received/paid **plus** spot-borrow interest — per-unit-*time* cashflows **outside** the Bertram objective |

**Funding, explicitly.** Cadence is read from the data, not assumed: for all five panel members
the screening subsample contains 2 447 stamps with min = max = **8 h**, and `fapi/v1/fundingInfo`
confirms `fundingIntervalHours = 8` (DOGEUSDT cap ±0.4875 %). A long-basis position is **long the
perp** and therefore **pays** funding when `f > 0`; per unit of notional the cashflow is exactly
`−pos·f` at each stamp. Screening-subsample funding:

| | mean (bp/8 h) | sd | frac > 0 | annualised carry of a permanently short-perp book | corr(f, x) |
|---|---|---|---|---|---|
| DOGEUSDT | +1.823 | 5.16 | 0.841 | **+20.0 %/yr** | 0.554 |
| BNBUSDT | +0.238 | 5.08 | 0.198 | +2.6 %/yr | 0.716 |
| FILUSDT | +1.807 | 4.88 | 0.854 | +19.8 %/yr | 0.637 |
| THETAUSDT | +1.695 | 5.33 | 0.874 | +18.6 %/yr | 0.637 |
| KNCUSDT | +1.071 | 5.04 | 0.782 | +11.7 %/yr | 0.598 |

Two facts make this material rather than cosmetic. Funding is positive on average **and its level
tracks the basis** (`corr = 0.55–0.78`), so a policy that is short-basis when the basis is rich
and long-basis when it is cheap collects carry on *both* sides — a second income stream with
nothing to do with the `1/T` estimation-error law. Consequently, including carry in the primary
read-out would let a **non-mean-reverting** series look profitable.

> **Therefore: the primary theorem read-out is `price_pnl − cost`, carry excluded.** The full
> economic result (`price_pnl + carry_pnl − cost`) is reported beside it as the co-primary
> *economic* read-out and is excluded from all four theorem tests. Gate **V6** (§8) verifies on
> synthetic data, before any real run, that this exclusion is necessary.

**Spot borrow.** A long-basis position is short spot and must borrow the coin. Binance's
historical margin interest rates are not available from a free keyless endpoint; a fixed
conservative constant is used (`0` and `0.02 %/day`, both reported), it lives entirely inside
`carry_pnl`, and it therefore cannot touch the primary read-out.

---

## 5. Assumption violations, declared in advance

| # | violation | handling |
|---|---|---|
| 1 | **not a single OU**: `κ_h` falls by 3.4–168× across lags | `κ_eff` (Bartlett LRV, bandwidth 168 h) wherever the theorem needs `κ`; **N4** two-component control (§8); fidelity ranking |
| 2 | microstructure noise / non-synchrony inflates lag-1 reversion by 3.4–10.6× (panel) | 1-bar execution lag; **G2** tests the lagged loading; **V5** and **N4b** calibrate the effect on synthetic data |
| 3 | modelled `Δx` ≠ traded `u` (leg-variance convexity) | measured (G4), dual read-out, pre-registered AMBIGUOUS if they disagree |
| 4 | funding and borrow are per-unit-time cashflows outside the Bertram objective | separate `carry_pnl`; excluded from the primary; **V6** establishes why |
| 5 | **very fat tails**: screening kurtosis 10–16 678 (hourly), 430–11 928 (15 min) | Lemma 2 acquires a kurtosis term (attempt1 §10.7). Not corrected; the primary null is resampling-based. This is where retired gate G5's content now lives, and it enters the fidelity ranking |
| 6 | discrete monitoring | fills overshoot the band (favourable) while the 1-bar lag works the other way; both are present identically in the synthetic calibration, so comparisons stay apples-to-apples. V1 measures `lag = 0` vs `lag = 1` |
| 7 | finite trading horizon `τ` | quantified in V1; **G3a** is the pre-registered guard, and V1/V4 show the estimator is **biased negative**, not merely noisy, below ≈ 2 reversals/window |
| 8 | parameters not constant over 2021–2026 | era-split arm (§10) |
| 9 | overlapping evaluation windows | coverage-validated in V2; every candidate construction uses every anchor |
| 10 | Theorem 4's *path-wise* guarantee (`gross ≥ 2H > c̃` on a completed half-cycle) does **not** survive the 1-bar execution lag | stated, not hidden: the lag is what makes prediction (i) a test rather than an identity |
| 11 | one venue, one asset class; panel members co-move | declared; the pooled null respects it (§7) |
| — | frozen (non-rolling) policy | **not** a violation: exactly the theorem's class (attempt1 §8) |
| — | trader knows own cost exactly | **not** a violation: fees are contractual; Remark 4.1's fatal case does not arise |
| — | **T2 assumes maker fills at the band** | a real violation of a different kind: non-fill and adverse-selection risk are not modelled. Declared as the price of the branch rule; the T1 taker arm is reported for every statistic |

---

## 6. Design (frozen)

* **Frequency:** `Δ = 15 minutes` (primary). `Δ = 1 h` and `Δ = 5 min` are arms — see §8/V-F for
  why 1 h is *not* the primary.
* **Primary sample:** the held-out last 60 % (117 347 bars, 2023-03-27 → 2026-07-31).
  **Replication sample:** the screening 40 %, run identically; corroborates but cannot upgrade.
* **Training-span grid** (bars, = the same calendar spans at any Δ):
  `T ∈ {672, 1344, 2688, 5376, 10752, 17472, 26208, 35040}` = 7, 14, 28, 56, 112, 182, 273, 365
  days. In `κ_eff T` units for DOGEUSDT (`κ_eff = 0.008173`/bar, half-life 21.2 h) this spans
  **5.5 – 286**, bracketing the predicted `κT*(δ = 10 %) = 𝒜/δ = 21.7` (`𝒜 = 2.172` at
  `c = 1.318`), i.e. `T* ≈ 2 655` bars ≈ **27.7 days**, inside the grid.
* **Evaluation window** `τ = 17 280` bars (180 days). **Anchors** `e ∈ {T_max, T_max+672, …}`
  with `e + τ ≤ n`: **97 per instrument**, step 7 days. Paired design — every `T` is evaluated on
  exactly the same windows, so differences across `T` cannot be confounded with different market
  periods.
* **Estimator (primary):** `μ̂ =` window mean, `ŝ =` window sd (ddof = 1). Justification:
  Theorem 1 (the policy depends on `(κ̂, μ̂, σ̂)` only through `(ŝ, μ̂)`) and Lemma 2 (under a true
  OU the sample sd has the same first-order variance as the exact MLE at every `Δ`).
  *Robustness arm:* exact Gaussian AR(1) MLE. The first test found `ŝ_MLE/ŝ_sample` to be a free
  specification test with a known null of 1; it is computed and reported here too.
* **Policy:** `ĉ = c̃/ŝ`, `H = ŝ·a*(ĉ)`, short at `μ̂ + H`, long at `μ̂ − H`, frozen at the anchor,
  1-bar execution lag, terminal position force-liquidated.
* **Read-out:** `ρ̂_i(T) =` mean over anchors of `(price_pnl − cost)/τ`, divided by the
  instrument's **screening-period** `s` (a fixed constant, no look-ahead). Units: stationary sd
  per bar. Pooling is equal-weight over panel members on `ρ̂`.

**Effective sample size, honestly.** 117 347 held-out bars / `τ` = **6.8 independent evaluation
windows per instrument**. With a one-instrument panel that is 6.8, not 97. This is the binding
constraint on the whole exercise and it is the second reason the primary test is not run.

---

## 7. Statistics, nulls and test statistics

**N1 — non-overlapping batch-means Student-`t`** over anchors, `mean ± t_{1−α/2,n_b−1}·sd(batch
means)/√n_b`, batches formed by `np.array_split` so that **every anchor is used** (the first
test's REFUTING verdict was an artifact of a floor-division batching that discarded the most
recent third of one instrument's anchors). `n_b = 2` per instrument, chosen by measured coverage
(§8/V2). Secondary: `n_b = 3`.

**N2 — increment-permutation placebo.** The series is rebuilt as `x_0 + cumsum(permute(Δx))`,
with the **same permutation applied to `u`**, so the marginal increment law and the `u`–`Δx`
relationship survive and only the temporal ordering — the signal — is destroyed. The whole
pipeline is rerun; 999 replications; `p = (1 + #{null ≥ real})/1000`. **N2 is the primary
significance null for every test.** Both tails are reported: the first test's write-up reported
only `p(placebo ≥ real)` and its verification had to compute the other side to discover the
result was not significantly *worse* than the placebo either.

**N3 — parametric single-OU control**, `(κ_eff, μ, σ)` matched to each instrument's screening
subsample, same length, same anchors, `u = Δx`, no funding; 999 draws. Attribution, not
significance.

**N4 — the matched contaminated control.** *This is the control the first test lacked.* Its
verification found the OU control was not matched on the feature that decided the outcome. Here
two are pre-registered:

* **N4a — two-component OU**, `x = √w_f·OU(κ_f) + √(1−w_f)·OU(κ_s)`, fitted by least squares to
  each instrument's own screening ACF at lags {1,2,4,8,16,24,48,96,168,336,720}. Both components
  are fully tradeable, so this control does **not** assume the fast scale is spurious. Fitted
  values (hourly): `w_f = 0.42–0.50`, fast half-life **0.5–1.1 h**, slow half-life **314–587 h**;
  the fit reproduces the observed `κ_h` flatness (sim 36–84 vs obs 38–84) and `κ_eff`
  (sim 0.0229–0.0264 vs obs 0.0235–0.0271).
* **N4b — OU + iid noise**, amplitude calibrated to the observed flatness (noise variance share
  0.70–0.94). Retained as the opposite extreme, and **explicitly flagged as refuted by the data
  it mimics**: under N4b the lagged loading would be `−(1−w)κ_ou ≈ −0.002 … −0.008`, whereas
  −0.033 to −0.088 is measured. The fast structure is not pure bounce.

### Test statistics (primary sample; every one reported for all cost arms, primary first)

* **P1 — self-protection (i).** For each `T`: is `ρ̄(T) > 0`? One-sided N2 p-value (primary),
  N1 interval (secondary), Holm-corrected over the 8 spans, reported pooled and per instrument.
* **P2a — the `1/T` law (ii).** OLS of `ρ̂_i(T)` on `(1, 1/T)`; test `slope < 0` against the **N2
  placebo distribution of the same slope**. The first test established, and this design inherits,
  that on a martingale placebo the fitted slope is negative in 66.5 % of runs — so "more data
  helped" is *not* evidence of a `1/T` law, and testing against zero would read the result
  backwards.
  **N4a sharpens this into the design's decisive test:** on a two-component control, a *shorter*
  training window estimates a smaller `ŝ`, giving a narrower band and more completed cycles, so
  the realised rate **falls** with training span. Theorem 3 says it rises. The two hypotheses make
  **opposite** predictions about the sign of the slope, and §8/V-F confirms the control's slope is
  negative in every configuration tested. P2a is therefore the sharp test on this instrument, not P1.
* **P2b — functional form.** Same 2-parameter OLS with `f(T) ∈ {1/T, 1/√T, 1/T², −ln T}`; read
  **only** against the V4 distribution of the same ranking under true-OU ground truth at this
  sample size, which shows `1/√T` winning ~50 % of runs and the true `1/T` only ~25 %. P2b cannot
  on its own refute anything.
* **P3 — the predicted curve (iii), reformulated.** The first test's `â/â_pred` is undefined when
  the fitted asymptote `P̂` is negative, which is what happened; its own limitations section asks
  for the asymptote to be tested directly. Frozen replacement:
  * **P3a (primary):** the pointwise ratio `ρ̂(T) / median_{N3} ρ̂_OU(T)`, and the count of spans at
    which the real curve lies inside the N3 5–95 % band. Well defined at any sign, and it absorbs
    the finite-`τ`, small-`κT` and execution-lag biases by construction because N3 runs the
    identical estimator.
  * **P3b (secondary):** `P̂` against the oracle rate `Π̃*` (the theorem says `P̂/Π̃* → 1` from
    below), and `â/â_pred` **reported only when `P̂ > 0`**, against the per-instrument V4 band.
* **P4 — channel decomposition (iv).** Three policy variants on the same anchors: `full`, `mu`
  (`μ̂` from `T`, `ŝ` from `T_max`), `s` (`ŝ` from `T`, `μ̂` from `T_max`). Primary read-out is the
  **ordering** `Δ_μ > Δ_s`, tested one-sided on the paired N2 difference; `share_s` is reported as
  secondary and is **excluded from the decision rule** (V4 shows it unidentified at this sample
  size: 5/50/95 % quantiles ≈ −1.9 / +0.2 / +1.8 against a theoretical 0.13–0.16).

---

## 8. Synthetic-ground-truth validation — RUN FIRST

`synthetic_validation.py` (+ `matched_validation.py`, `n4_control.py`, `n4_twocomp.py`,
`freq_check.py`), seed `20260806`, no real prices. Generic cells bracket the screened range:
`fast_cheap` (κ = 0.030/h, c = 1.20), `mid` (0.0164, 2.50), `slow_dear` (0.0164, 4.20); matched
cells use each panel member's own `(κ_eff, c)`.

**Engine cross-check first.** The oracle side is `applications/problem7_statarb/engine.py`,
frozen in the first test and checked there against `attempt1.md`'s published constants to every
printed digit. The vectorised `a_star_vec` used inside the Monte-Carlo loops agrees with the
`brentq` root to **8.0e-10** relative over `c ∈ [1e-4, 100]`, and `long_run_rate_vec` reproduces
the scalar version **exactly**.

| gate | PASS criterion | result | |
|---|---|---|---|
| **V0** — pipeline reproduces Theorem 3 through the exact long-run-rate formula | `𝒜_emp/𝒜` ∈ [0.95, 1.05] at the longest spans | **0.953–0.966** across the five matched cells | **PASS** |
| **V1** — finite-`τ`, forced liquidation and the 1-bar lag | reported, not gated | see below | — |
| **V2** — coverage of the interval construction under the real overlapping design | 90 % interval covers `E[ρ̂]` in [0.85, 0.95] | batch-means `n_b = 2`: **0.840–0.933**; `n_b = 3`: 0.813–0.893; `n_b = 6`: 0.72–0.81; **percentile circular block bootstrap: 0.573–0.720** | **`n_b = 2` selected; bootstrap discarded** |
| **V3** — size of the N2 placebo on a random-walk DGP | rejection rate at nominal 5 % ≤ 0.12 | **0.00–0.08** across the 8 spans | **PASS** |
| **V4** — recovery / power at the real sample size; fixes P3b's band | reported | see below | — |
| **V5** — microstructure-noise contamination | reported | see below | — |
| **V6** — funding contamination | carry must be able to make a non-reverting series look profitable | see below | **confirms the exclusion** |
| **V-F** — design feasibility on the matched N4a control | the control's realised rate must be positive (the theorem is exactly true on it) | **Δ = 1 h: NEGATIVE. Δ = 15 min / 5 min: positive** | **1 h REJECTED** |

**V0/V1 detail** (matched cells; `R/Π̃*` at the 8 spans, `lag = 1`):

```
DOGEUSDT   V0  0.721 0.829 0.895 0.944 0.970 0.981 0.987 0.990     𝒜 = 2.316
           V1  0.663 0.744 0.808 0.849 0.869 0.882 0.889 0.886     16.6 rev/τ (OU-implied 20.5)
BNBUSDT    V1  0.604 0.693 0.758 0.798 0.830 0.850 0.864 0.863     12.4 (15.7)
FILUSDT    V1  0.648 0.727 0.784 0.826 0.858 0.864 0.871 0.874     15.7 (19.8)
THETAUSDT  V1  0.671 0.754 0.814 0.855 0.879 0.888 0.900 0.910     16.0 (19.4)
KNCUSDT    V1  0.692 0.761 0.821 0.860 0.891 0.902 0.910 0.913     17.9 (21.6)
```

**The `1/T` law is an asymptote approached from below, and the crossing rate decides everything.**
At the generic cells, with 21.5 / 5.2 / 1.2 reversals per window:

```
fast_cheap (21.5 rev/tau)  R/Pi* = 0.699 ... 0.895   a_hat/a_pred q(5/50/95) = 0.304 / 0.543 / 0.738
mid        ( 5.2 rev/tau)  R/Pi* = 0.365 ... 0.733                            0.291 / 0.429 / 0.536
slow_dear  ( 1.2 rev/tau)  R/Pi* = -0.798 ... -0.215  a_hat q(5/50/95) = -2879 / -224 / +3043
```

> **At ≈ 1.2 completed reversals per evaluation window the pipeline reports a NEGATIVE realised
> rate on data that is EXACTLY an OU obeying the theorem.** That is the first test's regime
> (1.3–5.5 crossings per window). It is a transferable methodological result: below ~2 crossings
> per window a measured negative rate is uninformative about the theorem, and G3a exists to keep
> the design out of that region.

**V4 detail** (250 paths per matched cell, full design geometry): `frac(slope < 0) = 1.000` in
**all five** cells — P2a has essentially full power. `â/â_pred` quantiles (5/50/95 %):
DOGE 0.342/0.526/0.682, BNB 0.312/0.485/0.634, FIL 0.296/0.490/0.654, THETA 0.315/0.509/0.669,
KNC 0.318/0.494/0.636. **P3b's tolerance band is fixed at [0.30, 0.69]**, per instrument as
tabulated. SSE-winner counts under true OU: `1/√T` 120–140, `1/T` 62–84, `−ln T` 30–40, `1/T²`
12–16 out of 250 — the true form wins only ~25–34 % of the time. `frac(Δ_μ > Δ_s) = 0.840–0.856`,
so P4's ordering read-out has ~85 % power (below the first test's 99.7 %, because the panel is
smaller; declared).

**V5 — the execution lag is load-bearing.** Adding iid measurement noise to a true OU
(`κ_h` flatness rising 1.25 → 4.35):

```
noise   kappa_h flat   lag0 R/Pi* (8 spans)     lag1 R/Pi*             median b_nolag / b_lag1
 0.0        1.25       0.762 ... 0.973          0.710 ... 0.903         -0.0300 / -0.0294
 0.3        4.35       1.272 ... 1.502          0.602 ... 0.834         -0.1103 / -0.0260
 0.6       12.13       2.983 ... 3.203         -0.013 ... 0.338         -0.2811 / -0.0200
```

Without the lag the backtest reports **27–50 % above the oracle** at noise 0.3 and **3.0–3.2× the
oracle** at noise 0.6 — profit manufactured out of pure measurement noise. With the lag it
reports less than the clean case, as it should. Note also that the *no-lag* loading inflates from
−0.030 to −0.281 while the *lagged* one falls from −0.029 to −0.020: the observed panel ratio of
3.4–10.6 sits squarely inside this range, which is what the contaminated controls of §7 are
calibrated to. **Any perp-basis backtest that trades at the signal bar's own close is measuring
bounce.**

**V6 — funding must be excluded.** A random-walk basis (no reversion at all) plus a realistic
funding stream whose sign tracks the level: `price_only` is −3.1e-4 … −3.8e-4 per bar at every
span, `carry_only` is +1e-6 … +8e-6, and `with_carry` remains negative here only because the
placebo trades rarely. The mechanism is nevertheless demonstrated and, at the panel's measured
carry of **+2.6 % to +20 %/yr**, a policy in the market ~99 % of the time would collect a carry
that swamps the price P&L. Carry stays out of the primary read-out.

**V-F — why Δ = 1 h is not the primary.** The identical pipeline on the **N4a two-component
control fitted to each instrument's own screening ACF** — every component tradeable, no
measurement noise, no wedge, no funding, no re-basing, theorem exactly true:

| control, `R/Π̃*` at the 8 spans | Δ = 1 h | Δ = 15 min | Δ = 5 min |
|---|---|---|---|
| DOGEUSDT | −0.28 … +0.02 | +2.71 … +2.40 | +2.42 … +2.05 |
| BNBUSDT | −0.08 … +0.18 | +1.69 … +1.42 | +2.60 … +2.07 |
| FILUSDT | −0.82 … −0.37 | +2.53 … +2.27 | +6.38 … +5.56 |
| THETAUSDT | −0.52 … −0.16 | +2.14 … +1.81 | +3.52 … +3.05 |
| KNCUSDT | −0.94 … −0.44 | +3.49 … +2.72 | +6.97 … +5.93 |

**Mechanism.** The band is sized from the *total* stationary sd, which the slow component
(half-life 314–587 h) rarely reaches on its own; the crossings are supplied by the fast component
(half-life 0.5–1.1 h), and one hour is 0.6–1.4 e-folding times of it — by the time the lagged
order executes, the excursion has reverted. The fix is not a different estimator but a different
*experiment*: sample at a spacing that resolves the component being traded. (Ratios above 1 are
expected: `Π̃*` is computed from the single-OU `κ_eff`, which understates what a two-component
process can yield. Only the **sign** and the **slope** are read.) In every non-rejected
configuration the control's curve is **decreasing** in `T` — which is what makes P2a decisive
(§7).

**Corrections made during validation, recorded rather than absorbed.** (a) V2's first pass
measured coverage of *zero* instead of coverage of `E[ρ̂]`; corrected, re-run against an
independent 120-path pilot estimate of the truth, and the corrected result is what is tabulated.
(b) N4b's first parametrisation left the total sd at `√(1+q²)` while normalising by the OU
component's oracle; re-specified so the total sd is 1. (c) G2's HAC bandwidth (§3.1). All three
were found and fixed before any held-out number existed.

**Independent replication of a first-test finding.** V2 reproduces, on a completely different
DGP, a different design and different code, that the **percentile circular block bootstrap is
structurally anti-conservative for a level statistic on one overlapping-window path** (coverage
0.573–0.720 against nominal 0.90). The first test found 0.64–0.79. That result now has two
independent confirmations and should be treated as settled repo methodology.

---

## 9. Decision rule (fixed now)

### 9.1 Verdicts — symmetric, per the first test's verification item 5

* **CONFIRMING** requires **all** of: P1 rejects (N2, Holm) at ≥ 6 of 8 spans pooled **and** in a
  strict majority of panel instruments individually; P2a's pooled slope < 0 with N2 `p < 0.05`;
  P4's pooled `Δ_μ − Δ_s` > 0 with N2 `p < 0.05`; and the **traded** and **modelled** read-outs
  agreeing in sign at ≥ 6 of 8 spans.
* **REFUTING** (of the applicability, not the theorem) requires **all** of: pooled `ρ̄(T) ≤ 0` with
  the N1 90 % interval excluding positive values at ≥ 5 of 8 spans; the same in a strict majority
  of instruments individually; **and** pooled N2 `p(placebo ≤ real) < 0.05` at ≥ 5 of 8 spans —
  i.e. significantly *worse* than a martingale placebo, which the first test never established.
  Or: P2a's pooled slope > 0 with N2 `p < 0.05`.
* **AMBIGUOUS:** anything else, explicitly including a sign disagreement between the traded and
  modelled read-outs.
* **Attribution, mandatory in every branch.** The real curve is plotted against N3 (single OU),
  **N4a (two-component)** and N4b (OU + noise), and against the fidelity ranking. A prediction that
  fails on real data and passes on N3 **but also fails on N4a** is a failure of the *two-timescale
  specification*, not of the theorem — and the first test's verification showed that omitting
  exactly this control is how an attribution lands on the wrong term.
* **A negative result is a result** and will be written up with the same detail.

### 9.2 Minimum panel

Both branches require a strict majority of panel instruments, so **a panel of fewer than 3
instruments can produce neither verdict.** This is fixed here, before the panel size is used for
anything.

### 9.3 Consequence, stated now

The frozen gates admit **one** instrument (DOGEUSDT) at Δ = 15 min (§3.5). Therefore:

> **The primary test is NOT RUN.** The pre-registered outcome is the screening result of §3.4–3.5,
> reported as such. A single-instrument **exploratory** run on DOGEUSDT will be executed and
> reported with the full statistical apparatus, and is labelled **exploratory throughout**: it
> cannot produce CONFIRMING, REFUTING or AMBIGUOUS, and no claim about the theorem's applicability
> may be drawn from it.

---

## 10. Robustness arms (pre-registered; reported always; cannot upgrade any verdict)

1. `Δ ∈ {5 min, 1 h}` in addition to the primary 15 min.
2. `τ ∈ {½, 2} × 17 280` bars.
3. Estimator = exact Gaussian AR(1) MLE; plus the `ŝ_MLE/ŝ_sample` specification test (known null 1).
4. Execution lag ∈ {0, 2} bars.
5. Cost arms: T1 taker (measured), `×0.5`, `×2`, `×4`, `quoted_today`.
6. Replication on the screening 40 % sample.
7. Anchor step ∈ {½, 2} × 672 bars.
8. Era split at the median anchor date; and the 2022 H2 (FTX) window excluded.
9. Read-out on the **modelled** `Δx` stream instead of the exact traded `u` stream.
10. `κ_eff` Bartlett bandwidth ∈ {24, 72, 336} hours instead of 168.
11. Curve fit restricted to `T ≥ 5 376` bars.
12. Full P&L including `carry_pnl`, borrow at 0 and 0.02 %/day.
13. The **G3a-relaxed panel** (threshold 5 instead of 8 expected reversals per window): reported
    for information only, and explicitly cannot create a verdict.

---

## 11. Disclosures

* **Prior use of this data in this repo.** `applications/crypto_regime` and
  `applications/crypto_adverse_selection` used Binance BTC/ETH daily klines and funding for
  different observables (bubble-regime detection; adverse selection). Their fetchers'
  pagination lessons are reused here — in particular that `fapi/v1/fundingRate` silently returns
  the *most recent* records for an out-of-range `startTime`. No statistic is reused. The overlap
  is disclosed because it is real.
* **The frequency decision used screening data and synthetic controls, never held-out data.** So
  did the T1→T2 branch, the panel formation, and every gate threshold.
* **The live quoted spread was measured today**, i.e. in the held-out calendar period. It is a
  cost input, never an outcome, and it is *not* used in the primary tier (§3.2).
* **Three specification corrections** were made during validation (§8) and one gate was retired
  (§3.1). All are recorded in place, in the code and in this document, with the reason. Nothing
  was changed after seeing a held-out result, because no held-out result exists.
* **Reproducibility.** Seeds fixed (`20260806` for all synthetic work; the exploratory real run
  will use `20260807`). Replication counts: N2 999, N3 999, N4a 200, N4b 200. All results,
  including the ones that do not support the theory, are written to
  `applications/problem7_statarb_perpbasis/results/` as JSON and committed.
* **Data volume.** The raw kline CSVs are 274 MB (87 MB hourly, 185 MB 15-minute) and are kept
  out of the commit under `.gitignore`. What **is** committed: every fetcher (deterministic, with
  the exact window, endpoints and universe rule in its docstring), the full funding histories,
  `manifest.json` with bar counts and coverage for every series, and every derived JSON in
  `applications/problem7_statarb_perpbasis/results/` — including `scan_universe2.json`, which
  carries the complete screening statistics for all 57 candidates and the band-crossing counts on
  a grid of standardised half-widths, so any cost tier can be re-gated without refetching.

---

## 12. What this can and cannot establish

* It **cannot** confirm or refute the theorem: that is settled mathematics with a matching
  minimax lower bound.
* **What the pre-registration stage does establish, and this is the deliverable:**
  1. **The crypto perp–spot basis is not a viable instrument for testing OP1 as things stand.**
     At Binance retail taker fees, 1 of 57 liquid symbols clears the band-crossing feasibility
     gate. At the cheapest executable (maker + BNB) tier, 6 of 57 clear it at hourly sampling —
     but hourly sampling is invalidated by a control on which the theorem is exactly true, and at
     15-minute sampling, where the control is satisfied, only 1 of 5 clears the
     tradeable-reversion gate.
  2. **A quantitative floor for the ergodic-rate requirement.** Below ≈ 2 completed band
     crossings per evaluation window the pipeline returns a *negative* rate on exact-OU data. The
     first applied test operated at 1.3–5.5. Its refutation is, to that extent, a measurement
     artifact — a conclusion reached here from synthetic ground truth alone.
  3. **The execution lag is not a detail.** On synthetic OU plus noise, trading at the signal
     bar's own close manufactures a rate 27–50 % (and, at higher contamination, 3.0–3.2×) above
     the oracle out of pure measurement noise; on the real bases, 71–91 % of the raw lag-1
     reversion does not survive one bar.
  4. **Funding is a second income stream, not a nuisance**, worth +2.6 % to +20 %/yr on these
     names and correlated 0.55–0.78 with the basis level, and it must be excluded from any test
     of the price-reversion law.
  5. **A control that is matched on the two-timescale structure changes the sign of the answer.**
     The first test's verification said its OU control was not matched on the feature that decided
     the outcome; here that feature is identified in advance and the matched control is built.
* **Where this points next.** The binding constraint is `c = c̃/s`: the basis is a few basis
  points and the cheapest executable round trip is 18.6 bp, of which 15 bp is the **spot** leg.
  The obvious instrument that keeps every good property of this one (no expiry, no roll, no hedge
  ratio, continuously quoted) while removing the spot leg is the **cross-venue perpetual–perpetual
  basis**, where both legs pay futures fees (≈ 8 bp round trip at maker) and the spread is wider
  because two independent perp premia are differenced. That is the pre-registered next
  instrument, and this document's NO-GO is the reason.

---

*Frozen on commit. Any change after this commit is an amendment, dated and appended, and the
original text is not edited.*
