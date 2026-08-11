# Pre-registration — the hedge-ratio-error theorem on a **structurally pinned** `β₀`

*Branch `applications/problem7-statarb-pinnedpair`. Written and frozen 2026-08-11.*

*Written AFTER (i) a universe rule frozen before the first download, (ii) data acquisition and
QC, (iii) a screening pass on the chronologically first 40 % of each pair's common history,
(iv) a measured cost model, and (v) **the pre-freeze power check that round 3 prescribed** —
and BEFORE any quantity of any kind has been computed on any held-out subsample. No script
listed here indexes past the screening split; `powercheck*.py` and `statpower.py` touch no
real price at all.*

---

> ## THE HEADLINE, STATED FIRST — **NOT RUN**, decided pre-freeze, on simulation alone
>
> **Round 3's own prescription for round 4 was:** *"an instrument whose `β₀` is structurally
> pinned (dual listings, ETF vs sub-basket) yet still estimated"*, plus *"`Θ` large enough that
> exact Model M passes the anchor-local gate at ≥ 50 % in simulation PRE-FREEZE"*.
>
> **The instrument requirement is met, and met better than round 3 asked.** Two families of
> US-listed pairs were enumerated before any fetch (§2). In both, the log-price cointegrating
> vector is **exactly `(1, −1)` by charter or by the creation/redemption mechanism** — `β₀ = 1`,
> and it *cannot drift*. It is still estimated by the Engle–Granger trader. This eliminates, by
> construction, the confound that ended round 3 (`β₀` drift, which round 3's `Z_β` statistic was
> measured to have **no power** against), and it makes `ê = β̂ − β₀` **exact** rather than the
> attenuated nested-window proxy round 3 was forced to use.
>
> **The power requirement is NOT met, by any candidate, and the reason is a measured structural
> trade-off rather than bad luck.** §6 establishes two things:
>
> * **(A) The gate's pass probability on exact Model M is a function of `Θ = κT` alone.** It is
>   flat to Monte-Carlo error across a **64× change in the number of observations** spanning the
>   same calendar window (`n` = 126 → 8 064). The 50 % crossing is at **`Θ ≈ 13`**. *Sampling
>   faster cannot rescue a low-`Θ` instrument* — the gate-level counterpart of attempt 1 §8's
>   "span is not substitutable by frequency", and it kills the obvious repair in advance.
> * **(B) On this universe, `Θ` and Model-M fidelity are in direct conflict.** Fitting
>   `κ_h = κ_∞ + ln(1+r)/h` to each pair's `κ_h` ladder splits the spread into a genuine OU and
>   an i.i.d. closing-print noise share. **Every** liquid pair that reaches `Θ_∞ ≥ 13` over a
>   trader-realistic lookback does so with a noise share of **11.5 – 44 %** and a `κ_h`-ladder
>   flatness of **8 – 40** (round 3's instrument: **1.20**, which that round called the best
>   single-OU fidelity in the programme). **Every** liquid pair whose spread really is one OU
>   (noise share ≤ 3 %, flatness ≤ 3.3) — GOOG/GOOGL, HEI/HEI-A, EEM/IEMG, EFA/IEFA, NWS/NWSA,
>   FOX/FOXA — has a simulated gate pass rate of **0.016 – 0.42** at every feasible lookback.
>   Exactly one clean pair, Z/ZG, clears `Θ ≥ 13` (at a 1 008-day lookback, pass rate 1.000), and
>   one pair cannot form the panel of ≥ 3 that §9.4 requires.
>
> **A second, independent pre-freeze failure.** §7 measures the power of the *primary statistic
> itself* on exact Model M at the realised geometry. Pooled over an 8-pair panel it is
> **0.326** against the ≥ 0.80 this repo's own validation gates (V0c, V2′) require. The cause is
> measured: at `Θ = 2.5 – 21` the estimable first moment is only **4 – 23 %** of its asymptotic
> limit `χg₁/2`, and the panel's `|χ̂|` is **0.006 – 0.371** with the *large*-`χ` pairs being
> precisely the *slow* ones. Round 3's V0b measured the analogous attenuation for the second
> moment at 7–57 %; for the first moment it is worse.
>
> **Therefore the frozen §9.4 NOT-RUN clause fires before any held-out number exists, and no
> verdict of CONFIRMING, REFUTING or AMBIGUOUS is available or claimed.** Per the round-4
> brief, this is reported as a complete outcome rather than answered by lowering the bar. The
> bar was not lowered: `κ` was measured, and measured *noise-corrected*, which is the
> unfavourable direction (§5.2).
>
> **Data access, reported honestly** (§3). Yahoo Finance's keyless `v8/finance/chart` endpoint
> is reliable for US daily equity/ETF history and is what this round used; **Stooq is behind a
> JavaScript challenge and returns no CSV**. Six enumerated tickers do not resolve at all —
> **CUK (the Carnival plc leg, the last liquid US-listed DLC)**, CWEN-A, LGF-A, LGF-B, PARAA,
> STZ-B — so the single best structural candidate, a genuine dual-listed company quoted in one
> currency on one venue, **could not be obtained**. That is a data-access finding and it is not
> worked around.
>
> **What this round nevertheless establishes, independent of the theorem** (§10): the
> `Θ`-vs-fidelity frontier above; the frequency-invariance of the gate; the first-moment
> attenuation table; and a **first-order confound this instrument class introduces that the
> theory does not model** — errors-in-variables attenuation of `β̂` from closing-print noise in
> the `I(1)` regressor, which enters at `O(1/T)`, *the same order as Proposition 1's endogeneity
> bias* (§8, violation 5).

---

## 1. The theorem under test (given, not re-derived)

`notes/problem7_statistical_arbitrage/attempt2_hedgeratio.md` (adversarially verified
2026-08-10) on top of `attempt1.md` (verified 2026-08-06). **Model M:**

```
dP^B_t = σ_B dW^B_t                                   (leg B: driftless I(1))
X_t   := P^A_t − β₀ P^B_t ,  dX = κ(μ − X)dt + σ dW ,  d⟨W,W^B⟩ = χ dt ,  |χ| < 1
```

with `Θ := κT`, `s := σ/√(2κ)`, `c := c̃/s`, `e := β̂ − β₀`, and

```
 R = Π̃*(c̃)·[ 1 − 𝒜_eff/Θ ] ,   𝒜_eff = 𝒜(c,κΔ) + ℬ(c,χ,κΔ) + 𝒞(c,χ,κΔ)·(τ/T)
 g₁ = 10.758257848201532 ,  g₂ = 2 exactly ,  g₃ = 197.129138132965
 Prop 1:  e = σ/(κσ_B T)·𝐄 ,  𝐄 = [χΛ⁺/2 + √(1−χ²)√J ζ]/J ,  E[𝐄] = χ g₁/2
 Prop 2:  Γ₂ = E[𝐄²] = (1−χ²)g₁φ_μ + χ²g₃/4
```

**What a pinned `β₀` buys, and it is the whole point of the round.** In rounds 1–2 there was no
estimated hedge ratio at all. In round 3 `β₀` was unknown, so `e` had to be proxied by
`β̂_T − β̂_{T_L}` on nested windows, which (a) attenuated the effect under test by a measured
`Λ = 0.59–0.99`, (b) **differenced away the first moment**, and (c) left genuine `β₀` drift as an
inseparable alternative. Here `β₀ = 1` exactly, so `e` is exact, `Λ ≡ 1`, no `T_L` window is
needed anywhere, and **`E[e]` — Proposition 1's signed endogeneity bias — becomes directly
measurable for the first time in this programme.** That is why P1 below is a *first* moment.

---

## 2. Instrument and the structural pin

### 2.1 Family 1 — dual-class / DLC share pairs (`fetch_equities.py`, frozen before first fetch)

A candidate is an unordered pair `{A,B}` of US-exchange-listed equity securities with

* **(R1)** `A` and `B` are two share classes of **one issuer**, or the two legs of one
  dual-listed-company structure;
* **(R2)** both quoted in **USD on NYSE / NYSE American / NASDAQ**, same regular session, so the
  two closes are **simultaneous**;
* **(R3)** their per-share cash-flow entitlements stand in a **contractually fixed proportion**
  (equal dividends, a fixed dividend multiple, a fixed equalisation ratio, or a fixed conversion
  ratio).

**The economic mechanism, stated explicitly.** Two perpetual claims on the same issuer whose
per-share cash flows are in a fixed proportion `r` have log prices differing by `ln r` plus a
bounded quantity, so the log-price cointegrating vector is **exactly `(1,−1)`**: `β₀ = 1`, with
`r` absorbed into the OU mean `μ`. `r` is a term of the charter or of the equalisation
agreement, so `β₀` **cannot drift** — the failure mode round 3 died of is structurally excluded.
It is nonetheless **estimated**: the Engle–Granger trader regresses `P^A` on `(1,P^B)` and gets
`β̂ ≠ 1` (measured screening `β̂` on this universe: **0.552 – 1.045**), which is the
non-negotiable design constraint round 3 imposed.

**(R2) closes test 1's defect class by construction**: one venue, one currency, one session, no
expiry, no roll, no re-basing, no FX leg, no non-synchronous close.

24 pairs enumerated; **19 with both legs obtainable**; **18 screened** (UHAL/UHAL-B has 932
common days post-2010 and is skipped by the ≥ 1 500-day rule).

### 2.2 Family 2 — same-benchmark ETF pairs (`fetch_etfs.py`)

* **(R1′)** `A` and `B` track the **same published benchmark index**, or hold the same single
  physical commodity, so their creation/redemption baskets are the same portfolio;
* **(R2′)** both NYSE Arca/NASDAQ, USD, same session;
* **(R3′)** their NAVs therefore stand in a **fixed ratio** up to the deterministic difference of
  two contractual expense ratios (2–20 bp/yr), so the cointegrating vector is exactly `(1,−1)`
  with a known, deterministic, sub-basis-point-per-day trend.

(R3′) is a **stronger** pin than (R3): authorised-participant arbitrage enforces it mechanically
every day, whereas a dual-class premium is only bounded by the charter in the limit. 15 pairs enumerated, **14 screened** (QQQ/QQQM has 1 456
common days and is skipped).

> **DISCLOSURE ON ORDERING, recorded in place.** Family 1 was enumerated, fetched and screened
> first; family 2 was enumerated *after* family 1's screen had been read. It is not a post-hoc
> widening chosen to rescue a result — the round-4 brief named an ETF family as one of the three
> to evaluate — but the *order* was influenced by family 1's screen and that is disclosed here
> and in `fetch_etfs.py`'s own docstring. Family 2's enumeration was written before any ETF
> price series was downloaded and nothing has been added or removed since.

### 2.3 Rejected in advance, with reasons

| rejected | reason |
|---|---|
| **ADR vs home listing** (RIO.L/RIO, TSM/2330.TW, BABA/9988.HK) — the brief's own second suggestion | `β₀` *is* pinned by the ADR conversion ratio, but the two closes are **not simultaneous** (LSE 11:30 ET; TWSE/HKEX overnight) and an FX leg must be spliced in. Both re-open test 1's modelled-vs-traded wedge, which is the one defect class this programme has already paid for once. Excluded on (R2), as a **design choice, not a data finding** |
| **ETF vs index future** (SPY/ES, QQQ/NQ) | the future rolls quarterly — test 1's defect verbatim |
| **ETF vs its own disclosed basket** | the weights are **contractual**, so `β` is *not estimated at all*; that is precisely why rounds 1–2 could not test attempt 2 |
| **common vs preferred** (PBR/PBR-A) | the cash-flow proportion is not contractually fixed, so (R3) fails |

---

## 3. Data access — reported honestly, including what does not work

| source | status |
|---|---|
| **Yahoo Finance `query1.finance.yahoo.com/v8/finance/chart/{t}`** | **works, keyless, no rate-limit hit** at ~1 req/1.2 s over 72 tickers. Returns split-adjusted OHLCV **and** dividend-adjusted close, full history, regular session. This is what the round used |
| **Stooq** (`stooq.com/q/d/l/?s=…`) | **does not work.** Returns a 796-byte JavaScript browser-verification challenge, not CSV, for every symbol tried. Not worked around |
| **Yahoo `v1/finance/search`** | works; used only to confirm that non-resolving tickers genuinely have no series |

**Tickers that do not resolve** (reported, not replaced): **CUK** — the Carnival plc leg, i.e.
the last liquid **genuine DLC** on a US exchange and the single best structural candidate in the
brief; **CWEN-A**, **LGF-A**, **LGF-B**, **PARAA**, **STZ-B**. Two rows of the standing
enumeration (SNFCA, EQS) were single-class issuers listed in error; they are left visible in
`fetch_equities.py` and skipped rather than silently deleted.

---

## 4. Sample, split, and the disjointness rule round 3 violated

**Clock**: one **trading day** = one unit of time, `Δ = 1`. `Θ = κT` with `T` in trading days.

**Sample** `[2010-01-01, 2026-08-01)`, daily closes, intersected per pair.
**Screening = chronologically first 40 %. Held out = last 60 %**, opened by no script here.

**C1 (correction, recorded in place).** Pass 1 (`screen.py`) used each pair's whole history, so
the "first 40 %" of a 30-year series was 1980–2003 — costs measured **pre-decimalisation** and
applied to a 2016–2026 trading sample. That is test 2's *"the traded regime is not the screened
regime"* defect, caught **before** the fact rather than after. Fixed by the 2010 cap.

**C2 (correction).** Yahoo back-fills a junior class with the senior class's own history before
the classes existed: GOOG/GOOGL are bit-identical before 2014-04-03, which pass 1 read as a
spread of exactly zero with a half-life of 0.04 days. Frozen rule: the common sample starts at
the first index at which the two raw closes differ on **≥ 95 % of the following 60 trading
days**.

**C3 (correction).** Two gates added from prior rounds' post-mortems: a **liquidity** gate
(median dollar volume ≥ `$1e6` on **both** legs) and a **microstructure** gate (`κ_h` ladder
flatness and the one-bar execution-lag ratio) — test 2 lost 71–91 % of its reversion to a
one-bar lag, and round 3 required and got a flatness of 1.20.

> **DISJOINTNESS (round 3's undisclosed defect, closed here).** Round 3's own verification found
> its training windows overlapped the screening subsample at 9–61 % of anchors depending on span.
> Here, **every** window used at **every** span — the training window `T`, the anchor-local gate
> window `T_max` — is required to satisfy `e − max(T, T_max) ≥` the held-out boundary. This is
> affordable *only because* `β₀` is known: no long `T_L` proxy window is needed anywhere, which
> also removes round 3's forced deviation D1 (`T_L` capping) and the attenuation `Λ`.

---

## 5. Screening results — the measured facts (`results/screen2.json`, `screen2_etf.json`)

### 5.1 Costs — **measured, not assumed**

`c̃ = 2(k_A + |β₀|k_B)`, `β₀ = 1`, `k_leg = half-spread + fees`:

* **Half-spread**, three estimators on screening data only: **Corwin–Schultz (2012)** two-day
  high/low, **Roll (1984)** on daily closes, **Abdi–Ranaldo (2017)** close-high-low. Tier **T1**
  (conservative) uses the max of the three, tier **T2** the min; both reported per leg.
* **Fees**: SEC Section 31 `$27.80` per `$1e6` of sales = **0.278 bp, sell side only**;
  FINRA TAF `$0.000166`/share; commission **0** at the US zero-commission retail tier.

Measured `c = c̃/s` at T1: **0.22 – 11.2** across the universe (family 2: 0.44 – 11.2; family 1:
0.22 – 7.35). **This is 20–1 000× round 3's `c = 0.010–0.022`**, and it is the honest number:
these spreads have a stationary sd of 0.12 – 11.6 % while both legs must be crossed. `c` enters
the rate arm and one sub-gate only; it does not enter P1–P4.

### 5.2 `κ`, measured honestly — the noise decomposition

An OU observed with i.i.d. measurement noise of variance share `r/(1+r)` has
`ACF(h) = (1/(1+r))e^{−κh}` for `h ≥ 1`, hence

```
κ_h := −ln ACF(h)/h = κ_∞ + ln(1+r)/h ,
```

so an OLS of the measured `κ_h` ladder (`h = 1,2,5,10,21,42,63`) on `1/h` returns **`κ_∞` as the
intercept and the noise share as the slope**. `results/kappa_inf.json`.

**The daily AR(1) MLE overstates `κ` by up to 80× on this universe.** Using it — or even `κ_h21`
— would be "assuming a favourable value", which the brief forbids. **`κ_∞` is the primary
throughout, and it is the unfavourable choice.**

### 5.3 The frontier (the central measured fact of this round)

`Θ_∞ = κ_∞·T`; liquidity in `$M`/day; "noise" = the i.i.d. share of the spread's variance.

| pair | family | HL_∞ (td) | noise % | flatness | lag1/lag0 | `$v_A` | `$v_B` | `Θ_∞@504` | `@1008` |
|---|---|---|---|---|---|---|---|---|---|
| MOG-A/MOG-B | dual | 1.0 | **77.0** | 81.6 | 0.064 | 6.3 | **0.01** | 360 | 721 |
| WSO/WSO-B | dual | 2.3 | **37.7** | 6.4 | 0.374 | 18.3 | **0.00** | 155 | 309 |
| HVT/HVT-A | dual | 3.0 | **62.5** | 24.2 | 0.125 | 1.3 | **0.00** | 115 | 231 |
| BIO/BIO-B | dual | 3.3 | **24.0** | 4.1 | 0.508 | **0.00** | 8.4 | 105 | 210 |
| BRK-A/BRK-B | dual | 5.2 | **43.9** | 8.3 | **0.052** | 401 | 3734 | 66.9 | 134 |
| IVV/VOO | etf | 11.6 | **41.0** | 27.1 | 0.290 | 591 | 150 | 30.2 | 60.4 |
| SPY/IVV | etf | 16.7 | **17.8** | 40.4 | 0.711 | 561 | 20583 | 21.0 | 41.9 |
| SPY/VOO | etf | 17.6 | **23.1** | 33.9 | 0.368 | 20024 | 150 | 19.9 | 39.7 |
| MDY/IJH | etf | 28.4 | **21.2** | 37.7 | 0.367 | 94 | 433 | 12.3 | 24.6 |
| VTI/SCHB | etf | 31.1 | **11.5** | 17.1 | 0.590 | 169 | 13.5 | 11.2 | 22.4 |
| **Z/ZG** | dual | 31.5 | **3.1** | 3.3 | 0.793 | 19.7 | 56.5 | 11.1 | 22.2 |
| VTI/ITOT | etf | 63.3 | 9.8 | 9.2 | 0.163 | 169 | 4.6 | 5.5 | 11.0 |
| FOX/FOXA | dual | 83.5 | 0.7 | 1.9 | **0.049** | 39.7 | 129 | 4.2 | 8.4 |
| **HEI/HEI-A** | dual | 85.0 | **0.4** | **1.47** | 0.644 | 7.3 | 1.5 | 4.1 | 8.2 |
| **EEM/IEMG** | etf | 105.9 | **0.6** | 2.07 | 0.778 | 2195 | 140 | 3.3 | 6.6 |
| NWS/NWSA | dual | 124.7 | 1.2 | 3.7 | 0.418 | 10.5 | 39.1 | 2.8 | 5.6 |
| **GOOG/GOOGL** | dual | 141.3 | **0.4** | 1.90 | 0.779 | 1386 | 1409 | 2.5 | 4.9 |
| **EFA/IEFA** | etf | 237.6 | **0.1** | 1.50 | 0.618 | 1113 | 64.4 | 1.5 | 2.9 |
| GLD/IAU | etf | 330.2 | 2.9 | 13.1 | 0.068 | 56.1 | 1248 | 1.1 | 2.1 |

(all 32 rows in `results/powercheck2.json`; 13 further rows omitted here for length.)

**Read the two bolded columns together.** Fidelity and `Θ` are in direct conflict on this
universe, monotonically. There is no liquid, Model-M-faithful, fast-reverting structurally
pinned pair.

### 5.4 The rate arm is declared NOT RUN in advance, on screening evidence

Observed band reversals per `τ = 63` trading days at the measured `a*(c)`: **0.00 – 2.57** across
all **32** screened pairs, against the **8** this repo's own synthetic ground truth (test 2, V1/V4) requires,
below which *the pipeline returns a negative realised rate on data that is exactly an OU obeying
the theorem*. Combined with `c = 0.22 – 11.2`, predictions **(v) and (vi) — the rate and path
arms — are NOT RUN**, decided here, before the run, from screening data. **No PnL number will be
computed.**

---

## 6. **THE PRE-FREEZE POWER CHECK** — round 3's prescribed new step

`powercheck.py`, `powercheck2.py`, seed **20260812**, explicit integer seed keys throughout
(round 3 used `hash()` on a `str` and its null draws were not reproducible). Self-check: the
prefix-sum windowed Dickey–Fuller reproduces `statsmodels.adfuller(maxlag=0, regression="c")`
to **2.6e−13**.

**The gate under test (frozen).** At each anchor, on the preceding `T_max` trading days:
(a) **ADF at the known `β₀`**, MacKinnon `p ≤ 0.05` — the structural pin's own dividend, strictly
more powerful than Engle–Granger on an estimated `β`; (b) leg-`B` drift-to-noise `≤ 2.0`
(threshold set so exact Model M passes this sub-gate at ≈ 95 %); (c) `c` within 3× of its
screening value.

### 6.1 (A) The calibration curve — and why frequency cannot help

Gate pass rate on **exact Model M**, 500 draws per cell, as a function of `Θ` and of the number
of observations `n` spanning the same calendar window:

| `Θ` | `n=126` | `n=504` | `n=2016` | `n=8064` |
|---|---|---|---|---|
| 2 | 0.062 | 0.062 | 0.060 | 0.074 |
| 6 | 0.152 | 0.160 | 0.130 | 0.128 |
| 10 | 0.312 | 0.332 | 0.342 | 0.328 |
| 12 | 0.434 | 0.398 | 0.438 | 0.452 |
| **13** | **0.508** | **0.490** | **0.502** | **0.536** |
| 14 | 0.584 | 0.542 | 0.586 | 0.618 |
| 16 | 0.672 | 0.678 | 0.688 | 0.656 |
| 20 | 0.796 | 0.844 | 0.868 | 0.844 |
| 25 | 0.946 | 0.960 | 0.976 | 0.976 |
| 30 | 0.990 | 0.994 | 0.996 | 0.994 |

**Two frozen readings.** (i) The 50 % crossing is at **`Θ ≈ 13`**; this is the round's operational
threshold. (ii) **The curve is flat across a 64× change in `n`.** Round 3 spent 48 898 hourly
bars per pair and its gate still passed at 4.4 % because its `Θ@730d` was ≈ 3. This table says
that was structural, not a sampling choice: **no amount of intraday data can rescue a low-`Θ`
instrument**, which is attempt 1 §8's "span is not substitutable by frequency" now established at
the level of the *gate*. It is also the pre-registered reason this round does not attempt an
intraday repair.

### 6.2 (B) Per-pair check, at `κ_∞`, over the real anchor geometry

Exact Model M at each pair's measured `(κ_∞, s, σ_B, χ̂)` with `β₀ = 1`, 120 replications,
identical anchor geometry (step 5 td), run only where the geometry yields ≥ 12 non-overlapping
evaluation windows (G8). Median admissible fraction:

| pair | noise % | `Θ_∞@504` → pass | `Θ_∞@1008` → pass | `Θ_∞@1512` → pass |
|---|---|---|---|---|
| BRK-A/BRK-B | 43.9 | 66.9 → **0.986** | 134 → 1.000 | 201 → 1.000 |
| IVV/VOO | 41.0 | 30.2 → **0.978** | 60.4 → 1.000 | 90.6 → 1.000 |
| SPY/IVV | 17.8 | 21.0 → **0.875** | 41.9 → 1.000 | 62.9 → 1.000 |
| SPY/VOO | 23.1 | 19.9 → **0.838** | 39.7 → 1.000 | 59.6 → 1.000 |
| MDY/IJH | 21.2 | 12.3 → 0.409 | 24.6 → **0.993** | 37.0 → 1.000 |
| VTI/SCHB | 11.5 | 11.2 → 0.360 | 22.4 → **0.979** | 33.7 → 1.000 |
| **Z/ZG** | **3.1** | 11.1 → 0.325 | 22.2 → **1.000** | 33.3 → (fails G8) |
| VTI/ITOT | 9.8 | 5.5 → 0.098 | 11.0 → 0.318 | 16.5 → 0.787 |
| FOX/FOXA | 0.7 | 4.2 → 0.044 | (fails G8) | (fails G8) |
| **HEI/HEI-A** | **0.4** | 4.1 → 0.066 | 8.2 → 0.184 | 12.3 → 0.424 |
| **EEM/IEMG** | **0.6** | 3.3 → 0.049 | 6.6 → 0.073 | 9.9 → 0.190 |
| NWS/NWSA | 1.2 | 2.8 → 0.040 | 5.6 → 0.070 | (fails G8) |
| **GOOG/GOOGL** | **0.4** | 2.5 → 0.038 | 4.9 → 0.055 | 7.4 → 0.071 |
| **EFA/IEFA** | **0.1** | 1.5 → 0.016 | 2.9 → 0.017 | 4.4 → 0.000 |
| AGG/BND | 0.6 | 1.1 → 0.010 | 2.2 → 0.021 | 3.3 → 0.013 |
| GLD/IAU | 2.9 | 1.1 → 0.008 | 2.1 → 0.014 | 3.2 → 0.008 |
| SLV/SIVR | 6.4 | 1.0 → 0.008 | 2.0 → 0.014 | 3.0 → 0.008 |

**The result, stated as a frozen finding.** Under a Model-M-fidelity requirement of
*noise share ≤ 10 % and lag1/lag0 ≥ 0.5* — set from prior rounds' post-mortems, and generous
against round 3's realised flatness of 1.20 — the pairs that clear are
{GOOG/GOOGL, HEI/HEI-A, EEM/IEMG, EFA/IEFA, Z/ZG}, of which **only Z/ZG reaches a ≥ 50 % gate
pass rate at any feasible lookback**, and only at `T_max = 1 008` where its 1 659-day held-out
sample yields 9.3 non-overlapping `τ = 63` windows (14.2 at `τ = 42`). **A panel of one.**
Relaxing fidelity to *noise ≤ 25 %* would admit SPY/IVV, SPY/VOO, MDY/IJH and VTI/SCHB and give
a symbol-disjoint panel of four — at ladder flatness **17–40**, i.e. an instrument *worse* on
this axis than test 1's rolled futures (1.36–6.23) and comparable to test 2's perp basis
(3.4–168), both of which failed. **That relaxation is the "lowering the bar" the brief forbids
and it is refused here, in advance, in writing.**

### 6.3 How much the choice of `κ` estimator was worth — i.e. proof the bar was not lowered

`results/powercheck.json` runs the identical gate on family 1 at **three** other defensible
"measured `κ`" definitions. Median pass rate at `T_max = 504`:

| pair | `κ_∞` (**used**) | `κ_h21` | daily AR(1) MLE | q10 of 252-day-block MLEs |
|---|---|---|---|---|
| GOOG/GOOGL | **0.038** | 0.041 | 0.077 | **0.635** |
| Z/ZG | **0.325** | 0.333 | **0.959** | **1.000** |
| NWS/NWSA | **0.040** | 0.057 | 0.200 | 0.378 |
| CENT/CENTA | — | 0.134 | 0.327 | 0.282 |
| HEI/HEI-A | **0.066** | 0.088 | 0.128 | 0.242 |

Every alternative is more favourable, two of them dramatically so: the block-MLE definition
alone would have turned GOOG/GOOGL from 0.038 into 0.635 and delivered a "passing" panel. It is
more upward-biased precisely because a 252-day AR(1) fit sees more of the noise component and
less of the OU. **The round used the least favourable of the four**, and this table is recorded
so that the choice is auditable rather than asserted.

---

## 7. Pre-freeze power of the PRIMARY STATISTIC — the second, independent failure

`statpower.py`. **P1**, the signed primary (see §8 for why it must be signed):

```
B̂ := mean over DISJOINT training windows of ( β̂_T − β₀ ) · κ̂ σ̂_B T / ŝ      → χ g₁/2
```

**OP1-only (`β` known): identically zero.** It is a *first* moment, hence **not trivially
non-negative** — round 3's P4 was, and its own verification found the sign test near-tautological
(99.5 % of the pooled value came from a per-anchor non-negative quadratic term). Exact Model M,
1 500 draws per pair, `T = 504`, disjoint windows only:

| pair | `Θ_∞` | `χ̂` | limit `χg₁/2` | simulated mean | sd | **attenuation** | `z` |
|---|---|---|---|---|---|---|---|
| SPY/IVV | 20.9 | −0.035 | −0.188 | −0.0297 | 0.380 | **0.158** | −0.078 |
| SPY/VOO | 19.9 | −0.056 | −0.301 | −0.0697 | 0.360 | 0.231 | −0.194 |
| VTI/SCHB | 11.2 | +0.018 | +0.097 | +0.0148 | 0.234 | 0.152 | +0.063 |
| MDY/IJH | 12.3 | −0.118 | −0.635 | −0.0939 | 0.257 | 0.148 | −0.366 |
| Z/ZG | 11.1 | −0.205 | −1.103 | −0.1513 | 0.273 | 0.137 | −0.554 |
| EEM/IEMG | 3.3 | +0.371 | +1.996 | +0.0869 | 0.073 | **0.044** | +1.197 |
| HEI/HEI-A | 4.1 | −0.202 | −1.087 | −0.0566 | 0.096 | 0.052 | −0.590 |
| GOOG/GOOGL | 2.5 | −0.006 | −0.032 | −0.0025 | 0.052 | 0.078 | −0.048 |

**Pooled `|z|` = 1.51; pooled power at two-sided 5 % = 0.326**, against the **≥ 0.80** this
repo's validation gates require (V0c reached 0.711–1.000; V2′ ≥ 0.95). Two measured causes, both
new numbers: the estimable first moment is only **4.4 – 23 %** of its asymptotic limit at
`Θ = 2.5 – 21` (round 3's V0b measured 7–57 % for the *second* moment; the first is worse), and
the panel's `|χ̂|` is largest exactly where `Θ` is smallest. **Even if §6 had passed, this
design would have been underpowered on the theorem's one signed prediction**, and that is
established before any held-out number exists.

---

## 8. Assumption violations, declared in advance

| # | violation | handling |
|---|---|---|
| 1 | leg `B` not driftless (family 2 carries a deterministic expense-ratio wedge of 2–20 bp/yr) | drift-to-noise gate at 2.0, threshold set from simulation; every matched null simulates the pair's **measured** drift |
| 2 | **`β₀` may drift** — round 3's design-killer | **structurally excluded** by (R3)/(R3′). This is the round's reason for existing |
| 3 | the spread is not exactly one OU | **measured, and it is the binding violation** (§5.2–5.3): i.i.d. noise share 0.1–77 % |
| 4 | fat tails | not corrected; reported as the real-vs-null gap, as in tests 2 and 3 |
| 5 | **errors-in-variables in the `I(1)` regressor — NEW, and first-order** | closing-print noise `v` of variance `ω²` in `P^B` biases cointegrating OLS by `≈ −β₀ω²g₁/(σ_B²T)`, i.e. **`O(1/T)` — the same order as Proposition 1's endogeneity bias `χg₁/2·σ/(κσ_B T)`**, and of fixed sign. It is therefore a *first-order confound for P1 specifically*, not a nuisance. At SPY/IVV-like parameters the ratio EIV/endogeneity is ≈ 0.13. A direct MC at `R = 4 000` could **not resolve either term** against the sampling dispersion of `β̂` — which is itself the §7 finding restated. Any future pinned-pair round **must** carry the measured `ω²` inside the null and must report the EIV term explicitly; the theory does not contain it |
| 6 | overlapping anchors | batch means with `n_b` from **measured** coverage (V6), never a block bootstrap (three independent findings of anti-conservatism in this repo) |
| 7 | panel members co-move | symbol-disjointness enforced at panel formation; `|corr(Δx_i,Δx_j)| ≤ 0.6` verified at run time |
| — | frozen (non-rolling) `β̂` within a window | **not** a violation: it is the theorem's own class |

---

## 9. Decision rule — **frozen now, before any held-out number exists**

**Statistics** (all `μ`-free, hence no `T_L` proxy window anywhere):

* **P1** — the signed endogeneity bias `B̂ → χg₁/2` (§7). Primary. Per pair against its own
  matched null's band; pooled as a `χ̂`-weighted slope through the origin.
* **P2** — the level `Ĝ₂ := mean(ê²)·σ̂_B²κ̂T²/(2ŝ²) → Γ₂`, against the matched null's 5–95 %.
* **P3** — the `T^{−2}` law: OLS slope of `ln mean(ê²)` on `ln T`, against the matched null.
* **P4** — the induced random-walk share `R̂W = ê²Var_t(P^B)/Var_t(x̂)` over `[e,e+τ]`.
  **OP1: exactly zero at every `τ`.**
* **P5** — the `χ`-grading of `Ĝ₂` across the panel.
* **(v),(vi)** — rate and path arms: **NOT RUN**, declared in §5.4.

**Nulls**, all matched Model-M simulations running the identical estimator over the identical
anchor geometry, **calibrated at HELD-OUT parameters** (round 3's verification found its nulls
were calibrated full-sample, with `κ_full` 1.4–3.9× `κ_heldout`, which invalidated its headline
"five of six inside the band"): **N1** matched; **N2** `χ = 0`; **N3** `β` known (the OP1-only
model, identically zero for P1 and P4 by construction); **N4** OU + measured i.i.d. noise
(violation 3) and EIV (violation 5); **N5** two-component control.

### 9.1 CONFIRMING — **all** of
1. **P1** pooled `B̂` of the sign of `χ̂` at one-sided 5 % against N2 (`χ = 0`), **and** in a
   strict majority of pairs individually (Holm), **and** the pooled magnitude inside N1's 5–95 %.
2. **P2** inside N1's 5–95 % in a strict majority of pairs.
3. **P3** inside N1's band and outside N5's.
4. **P5** `S` above V2′'s measured `q95`, with panel `χ̂²` range ≥ 0.15.
5. Panel ≥ 3 pairs **and** anchor-local admissible fraction ≥ 50 % in a strict majority.

### 9.2 REFUTING (of Model M's applicability, never of the theorem) — **any** of, ≥ 3 pairs agreeing
1. **P1 reversed** — pooled `B̂` of the opposite sign to `χ̂` with the one-sided 95 % interval
   excluding N1's predicted value.
2. **P2** outside N1's 1–99 % in the same direction in a strict majority.
3. **P4** inside N3's (zero) band at every `τ` while N1's band excludes it.
4. **P5** below N2's `q05` (the penalty *falls* with leg correlation).

### 9.3 AMBIGUOUS
Anything else.

### 9.4 NOT RUN
* **Already declared**: predictions **(v)** and **(vi)** (§5.4).
* The **whole primary** is NOT RUN if **any** of:
  1. **the pre-freeze power check of §6 does not deliver ≥ 3 symbol-disjoint pairs at a median
     gate pass rate ≥ 0.50 on exact Model M at `κ_∞`, under the frozen fidelity requirement
     (noise share ≤ 10 %, lag1/lag0 ≥ 0.5), with ≥ 12 non-overlapping evaluation windows each**;
  2. the pre-freeze power of the primary statistic (§7) is `< 0.80` pooled;
  3. fewer than 3 pairs survive panel formation;
  4. the matched null fails to reproduce the real **held-out anchor-local `κ̂`** distribution
     (round 3's verification correction (1), promoted here to a blocking gate);
  5. V6 (measured interval coverage in `[0.85, 0.95]`) fails.

> **EVALUATED MECHANICALLY, ON PRE-FREEZE EVIDENCE ONLY: clauses 1 and 2 both fire.**
> Clause 1: one qualifying pair (Z/ZG), not three. Clause 2: pooled power **0.326 < 0.80**.
> **VERDICT: NOT RUN.** Clauses 3–5 are not reached and no held-out quantity was computed.

### 9.5 Mandatory in every branch
Attribution against N3/N4/N5; the `c`-drift table; the admissible fraction per pair; the lag
ladder; **and a negative or not-run result is written up with the same detail as a positive one.**

---

## 10. What this round establishes anyway

1. **A structurally pinned `β₀` is achievable, cheap, and closes three of round 3's four
   defects at once** — no drift alternative, no proxy attenuation, no `T_L` window, and the
   first moment `E[e]` becomes observable. Any future test of attempt 2 should use such an
   instrument. The obstruction is *not* the pin.
2. **The gate's power is a function of `Θ` alone** (flat over 64× in `n`), with the 50 % crossing
   at `Θ ≈ 13`. This retires "sample faster" as a repair, for this gate, permanently.
3. **A measured `Θ`-vs-fidelity frontier on the entire US pinned-pair universe** (32 pairs, two
   families): fast reversion in these spreads *is* closing-print noise. The two candidate
   populations are disjoint and the boundary is sharp.
4. **The first-moment attenuation table** (§7): the estimable `E[B̂]` is 4–23 % of `χg₁/2` at
   `Θ = 2.5–21`. This is a new number and it is the tighter constraint than the second-moment
   one round 3 measured.
5. **A first-order confound the theory does not model** (§8, violation 5): EIV attenuation of
   `β̂` from regressor noise enters at `O(1/T)`, exactly Proposition 1's order.
6. **A negative structural fact about the instrument class.** Pinned pairs give a `β₀` that
   cannot drift and simultaneous closes — the two things rounds 1–3 lacked — but the *reason*
   their `β₀` is pinned (a hard arbitrage bound) is the same reason their spread is small
   relative to the noise floor of a closing print. That tension looks generic, not incidental.

## 11. What a round 5 would need — quantitative targets, from this round's own numbers

An instrument with (a) `β₀` structurally pinned **and** estimated; (b) `Θ_∞ ≥ 13` over a lookback
short enough to leave ≥ 12 non-overlapping evaluation windows; (c) i.i.d. noise share ≤ 10 % of
the spread's variance; (d) `|χ| ≳ 0.3` on ≥ 3 symbol-disjoint members, since §7 shows the signed
primary is unidentified below that at attainable `Θ`; (e) ≥ 3 such members. Two directions this
round could not take: a genuine **DLC** (CUK's series was unobtainable — a *paid* data source
would settle it), and **intraday** pinned pairs where `Θ` is bought with calendar span at a
horizon where the arbitrage is genuinely active — but note that §6.1 forbids buying `Θ` with
frequency alone, so this means longer *calendar* spans, not finer bars.

---

## 12. Reproducibility and artefacts

Seeds: `20260812` everywhere, as explicit integer `SeedSequence` keys
(`[SEED, stream_id, index, rep]`); **no `hash()` of a `str` anywhere**, which was round 3's
disclosed defect. Raw bars (72 tickers) are gitignored; manifests, screens, the `κ_∞`
decomposition, both power checks and this document are committed.

| file | what it is |
|---|---|
| `applications/problem7_statarb_pinnedpair/fetch_equities.py` | family-1 universe rule (frozen pre-fetch) + fetcher |
| `applications/problem7_statarb_pinnedpair/fetch_etfs.py` | family-2 universe rule + fetcher + ordering disclosure |
| `.../screen.py`, `.../screen2.py` | screening passes 1 and 2, corrections C1–C3 recorded in place |
| `.../kappa_decomp.py` (+ `results/kappa_inf.json`) | the `κ_h = κ_∞ + ln(1+r)/h` noise decomposition (§5.2) |
| `.../powercheck.py` (+ `results/powercheck.json`) | prefix-sum windowed DF (2.6e−13 vs statsmodels), exact Model-M simulator, gate; family-1 pass rates at the three *unfavourable-to-refuse* `κ` definitions of §6.3 |
| `.../powercheck2.py` | **the pre-freeze power check**: calibration curve (A) + per-pair (B) |
| `.../statpower.py` | pre-freeze power of the signed primary statistic |
| `.../results/*.json` | every number in this document, including the ones that end the round |

---

*Frozen on commit. Any change after this commit is an amendment, dated and appended, and the
original text is not edited.*
