# Problem 19, applied bridge — the call-spread reformulation: does a wider band with a thicker margin get closer to a price a real market would pay?

**Status: COMPLETE.**

**Branch:** `applications/problem19-btc-call-spread`, off `applications/problem19-institutional-synthesis`.
**Round:** 6 of the crypto applied bridge (round 1 crypto cliquet → round 2 short-chain 2-leg →
round 3 fee-aware costs → round 4 forward construction → round 5 institutional synthesis → **this**).

---

## 0. Why this round exists

Five rounds of this applied bridge have converged on one sentence, and each round has made it
sharper rather than softer:

> *the model-free bound is sound, and it is too wide to be a price.*

Round 5 (the institutional synthesis) changed what is left of the question. It proved that
**diversification solves the RISK problem completely** — a rolling book of overlapping trials has a
**0% loss rate at quarterly aggregation**, against 19.3% per single trial — and it stated in its own
governing caveat that it did **nothing whatever to the PRICE**. What it was measuring is still, in
its own words, *"the P&L of a desk selling at `sup`"*, and `sup` is the top of a band that round 2
measured at **33× the real quoted market spread**. A desk cannot sell at `sup`; nobody would pay it.

So exactly one lever remains untested, and it is the one round 5's own top recommendation names:

> **Round 5 §7, recommendation 1:** *"Run the call-spread reformulation (round 3 §6.2, still
> untested). It costs 26% of band width…"*

and round 4's verdict says why it is the *right* lever rather than just the next one:

> **Round 4 §8:** *"Round 3's §6.2 found that capping the **payoff** — trading the forward-start
> **call spread** — cuts `Δ_max` 18× while node-level domination stays exact, at the price of a 26%
> wider band. It priced that on the **live chain only, at one grid size**… \[and\] this round's
> complementary-slackness mechanism predicts the reverse of its own headline: a **wider** bound
> should have a **thicker** margin, because the superhedge stands further from its payoff — so the
> call spread should trade 26% of band width for a proportionally lower loss rate."*

**Two predictions, then, both made before this round ran, both falsifiable, and one of them is a
prediction *against* the structure's own headline.** Round 4 proved that a tighter price bound
structurally has a thinner pathwise margin (complementary slackness: the optimal superhedge *touches*
the payoff on the optimal coupling's support, so where the bound is tight the guarantee has no
economic room). The corollary is that trading band width for margin should work in reverse. This
round tests it, and then asks the only question that matters afterwards:

> **Does trading a wider band for a thicker margin get this structure's PRICE genuinely closer to
> something a real market would pay — or does it only improve a risk profile that diversification
> had already fixed?**

### 0.1 What is new here, stated before any result

1. **The call-spread payoff, backtested.** Round 3 §6.2 priced it on **one date, one grid**, and its
   own audit item B8b records that no walk-forward was ever run. This round runs the **full 275-date
   BTC** cost-adjusted walk-forward on it, with the naked call re-solved **in the same pass on
   byte-identical inputs**, so every difference is attributable to the cap and to nothing else.
2. **The complementary-slackness prediction, tested as a prediction.** The same neutral-measure
   diagnostic round 4 used to *predict* (not observe) the naked call's loss rate, run on the capped
   structure, with the naked column reproducing round 4's published table as a control.
3. **A genuinely apples-to-apples market benchmark, which did not exist before.** Round 2 compared a
   forward-start *call*'s band to a single listed *vanilla*'s bid–ask. This round trades a call
   *spread*, and **Deribit lists real vertical call spreads as their own instruments with their own
   order books** — `BTC-CS-25SEP26-78000_88000` was quoted **0.0342 / 0.0357** at the pull instant.
   That is a real quoted market for a real call spread, and it is the benchmark the verdict is
   written against.
4. **A grid correction run against this round's own negative finding.** The `n = 96` walk-forward
   produced a spectacular −1365 bp tail for the capped structure. §3.7 refines the offending trials
   and shows it is **mostly discretisation** — a call spread is concave at `k₂`, which is exactly the
   case round 2's own C6 said the linear continuum extension does not cover. The corrected numbers
   are the ones this note concludes from, and they are far less flattering to this round's headline.
5. **The `m`-matching problem, found and reported rather than avoided.** The listed spread's cap is
   **1.05 leg standard deviations** wide, not four — so the like-for-like row is *not* round 3's
   headline `m = 4`, and both are reported. This is the single biggest thing that could have been
   quietly used to flatter the result.

### 0.2 The one caveat that governs every number in this note

**Every caveat of rounds 1–5 is inherited unchanged**, because the data, the extraction, the LP, the
cost model, the forward construction and the 275 dates are all theirs. In particular: the historical
smile *shape* is frozen at 2026-08-23 and only its *level* is real (round 2 A4); the historical leg
is 30 days while the live one is 35; there is no historical option chain, so there are no intra-life
marks and no historical bid–ask (round 2 A3); and the market-spread comparison is against a **live**
book, not a contemporaneous one.

**And one caveat is specific to this round and is stated here rather than buried in §8.** A
forward-start call spread is **not a listed instrument on any exchange**. The listed
`BTC-CS-25SEP26-78000_88000` is a *fixed-strike* vertical at a single expiry; this note's structure
is a *forward-start* vertical whose strikes are set by an unknown `S(T_1)`. Comparing the two is the
same kind of comparison round 2 made — the closest real market for the closest real product family —
and it is a **lower bound** on the spread the exotic would actually face, for exactly round 2 §3.1's
reason. It is a *tighter* lower bound than round 2's, because the family now matches. It is not the
exotic's own quote, because no such quote exists in free data.

## 1. The call-spread payoff, exactly as round 3 §6.2 specified it

Not a reinvented version — round 3's own specification, and round **2's** own already-committed
implementation, `p19f_shortchain.fs_call_spread`, which has been in the repository since round 2 and
was used unchanged by round 3's `run_fee_spread.py`:

<pre>
def fs_call_spread(F, i_leg, k1, k2):
    """(R - k1)^+ - (R - k2)^+ : the capped call, i.e. the structure a desk
    would actually quote if it wanted bounded risk.  k1 &lt; k2."""
</pre>

with, in round 3 §6.2's own words, *"`run_fee_spread.py` prices it at `n = 192` with
`k₂ = k₁ + m·σ_leg`"*. So:

<pre>
  f_m(R)  =  (R - k1)^+  -  (R - k2)^+ ,     R = S(T_2) / S(T_1)

  k1      =  round 2's vol-matched strike, 0.934078 on the live chain
             (z = -0.5190 leg standard deviations, the SPX k = 0.98 mapped
             across by §2.4's normalisation -- UNCHANGED from round 2)
  k2      =  k1 + m * sigma_leg ,   sigma_leg = 12.699% on the live chain
  m = inf =  round 2's naked forward-start call, run in the same pass as the
             like-for-like control
</pre>

Three properties of this specification matter and all three are round 3's, not this round's:

* **`m` is dimensionless in the leg's own standard deviations**, which is the normalisation under
  which round 2 found SPX, BTC and ETH agree to 2% (`width/σ_leg` = 0.2577 / 0.2626 / 0.2586). So
  `m` transports across markets and across the 3.7× DVOL range of the historical sample without
  re-tuning, and the historical structure uses `k2_t = k_t + m·σ_t` with the *same* `m` at every
  date — exactly as the strike itself uses the same `z` at every date.
* **The payoff is bounded**, by `k2 − k1 = m·σ_leg`, which is the entire point: round 3 G6 proved
  that truncating the *hedge* breaks node-level domination by −288 units of notional on a region
  carrying 7.4e−4 of the mass, because *a naked forward-start call's payoff is itself unbounded as
  `S(T_1) → 0`*. Capping the payoff bounds the dual's dynamic position **by construction**.
* **Nothing else changes.** Same marginals, same grid, same DVOL calibration, same forwards, same
  cost model, same `k1`, same 275 dates.

## 2. Reproduction check — the ~26%-wider band

Before anything new, round 3 §6.2's own table is re-run, on the same grid (`n = 192`), from the same
committed chain, by the same committed script (`run_fee_spread.py btc 192`):

| `m` | `k₂` | width | width/mid | **`Δ` max** | `Δ` at the money | fee | node min slack | band ÷ vanilla spread |
|---|---|---|---|---|---|---|---|---|
| **∞** *(round 2's naked call)* | — | **3.3228%** | 0.361 | **71.823** | 1.8635 | 20.16 bp | −7.1e−15 | **33.2×** |
| **4.0** | 1.4420 | **4.1796%** | 0.481 | **3.944** | 1.3312 | 20.72 bp | −9.7e−16 | 41.8× |
| 3.0 | 1.3150 | 4.6760% | 0.555 | 3.537 | 1.2936 | 20.18 bp | −2.7e−15 | 46.8× |
| 2.0 | 1.1880 | 5.3834% | 0.672 | 2.908 | 1.1029 | 25.33 bp | −7.2e−16 | 53.8× |
| 1.5 | 1.1246 | 5.8785% | 0.771 | 2.292 | 0.7655 | 25.87 bp | −8.1e−16 | 58.8× |
| 1.0 | 1.0611 | 5.9983% | 0.912 | 1.254 | 0.2194 | 24.19 bp | −7.8e−15 | 60.0× |

**Reproduced to the last digit printed.** `3.3228% → 4.1796%` is **+25.8%**, which is round 3's
"+26%"; `Δ_max` `71.823 → 3.944` is **18.2×**, which is its "18×"; node-level domination stays at
`1e−15`. The machinery is the same machinery and the starting point is confirmed before anything is
built on it.

### 2.1 The grid-convergence sweep round 3 §6.2 never ran

Round 3 priced this at `n = 192` only. Round 2's headline naked band is quoted at `n = 256`, so that
is the grid the comparison has to be made on, and convergence has to be shown rather than assumed
(`run_spread_bound.py`):

| `m` | `n = 96` | `n = 128` | `n = 192` | `n = 256` | `w/σ_leg` at 256 | `Δ` max at 256 | node slack |
|---|---|---|---|---|---|---|---|
| **∞** *(naked)* | 3.2882% | 3.3032% | 3.3228% | **3.3351%** | 0.2626 | 71.978 | −1.7e−15 |
| **4.0** | 4.0863% | 4.1330% | 4.1796% | **4.2101%** | 0.3315 | **4.102** | −3.9e−15 |
| 3.0 | 4.5795% | 4.6256% | 4.6760% | 4.6900% | 0.3693 | 3.770 | −5.6e−15 |
| 2.0 | 5.3515% | 5.3676% | 5.3834% | 5.4028% | 0.4255 | 3.006 | −2.7e−15 |
| 1.5 | 5.8218% | 5.8511% | 5.8785% | 5.8884% | 0.4637 | 2.331 | −5.3e−16 |
| 1.0 | 5.9720% | 5.9851% | 5.9983% | 6.0031% | 0.4727 | 1.259 | −4.4e−14 |

The `n = 256` naked width **3.3351%** is round 2 §2's own published number to six decimals, so the
sweep is tied to the previous round exactly. Successive-grid changes are **+0.08% to +0.73%** at the
last refinement for every `m`, i.e. the numbers below are the converged numbers and not the grid.
On round 2's grid the capping cost is **+26.2%** of band width (3.3351% → 4.2101%) — the same 26% at
a different resolution.

### 2.2 Where the 26% actually comes from — and this is new, and it decides §4 before §4 is run

Round 3 reported the widening as a single number. Split it:

| | `sup` | `inf` | width |
|---|---|---|---|
| naked call, `n = 256` | 0.1086865 | 0.0753355 | 0.0333510 |
| call spread `m = 4`, `n = 256` | 0.1079655 | 0.0658643 | 0.0421012 |
| **change** | **−0.66%** | **−12.57%** | **+26.24%** |
| contribution to the widening | **−8.2%** | **+108.2%** | 100% |

and the same decomposition on the full historical panel is stronger still (all 275 dates, §3, R1):

| | mean `sup` | mean `inf` | mean width |
|---|---|---|---|
| naked call | 0.129720 | 0.090183 | 0.039537 |
| call spread `m = 4` | 0.127445 | 0.074969 | 0.052476 |
| change | **−1.75%** | **−16.87%** | **+32.7%** |
| contribution to the widening | **−17.6%** | **+117.6%** | 100% |

> **The band does not widen symmetrically. It widens almost entirely on the SUB-hedge side.**
> Capping the payoff barely moves `sup` — it moves it *down* by 0.7% on the live chain and 1.8%
> historically — and moves `inf` down by 12–20%. On the live chain the `sup` side contributes
> **−8%** of the widening: capping makes the *upper* bound marginally **tighter**, and every basis
> point of the extra width comes from the lower bound falling away.
>
> **This is decisive for §4, and it is worth stating before §4's numbers are seen.** Round 4's
> corollary — *a wider bound should have a thicker pathwise margin* — is a statement about the
> **superhedge**, because the pathwise margin under test is `H(X_W, X_E) − ξ`, where `H` is the
> **superhedge** read off the dual and its cost is **`sup`**. The sub-hedge does not enter it at all.
> A widening that lives entirely on the `inf` side therefore has **no mechanism** by which to thicken
> the superhedge's margin. Round 4's corollary conflated "the band" with "the superhedge"; the
> decomposition above says it should fail, and §4 measures whether it does.

## 3. The full cost-adjusted walk-forward, side by side with the naked call

### 3.1 Harness equivalence, before any result

`run_spread_backtest.py` re-solves the naked call **in the same pass** as the capped ones, on the
same marginals, the same grid and the same forwards, so the two payoffs cannot differ through the
harness. That claim is checked rather than asserted: the `naked` column must reproduce **round 4's
committed 275-date records**, which were produced by a different script (`run_fwd_backtest.py`).

| field | max abs. difference over 275 dates |
|---|---|
| `sup`, `inf`, `slack_up`, `XW`, `XE`, `payoff` (both variants) | **0.000e+00** |
| `sup_fees`, `sup_fund_net`, `sup_delta`, `sup_delta_max` (both variants) | **0.000e+00** |

**Bit-identical on every field, on all 275 dates, both forward variants.** Every difference reported
below is the cap and nothing else.

### 3.2 The band, historically

`run_spread_report.py` R1, 275 weekly dates, 2021-03-24 → 2026-06-24, `n = 96`, variant `futlock`:

| payoff | mean width | × naked | mean `w/mid` | p5 width | p95 width | mean `sup` | mean `inf` |
|---|---|---|---|---|---|---|---|
| **naked** | 3.9537% | 1.000× | 0.3614 | 2.5381% | 5.7441% | 0.129720 | 0.090183 |
| **`m = 4`** | 5.2476% | **1.327×** | 0.5126 | 3.1304% | 8.2508% | 0.127445 | 0.074969 |
| `m = 2` | 6.6530% | 1.683× | 0.7055 | 4.0598% | 10.2534% | 0.126892 | 0.060362 |

The historical widening (**+32.7%**) is larger than the live chain's (+26.2%), because the historical
DVOL sample is more volatile than August 2026 and a wider `σ_t` pushes `k₂` further out relative to
the payoff's own scale. The naked row reproduces round 2's published historical mean band (3.977% at
`r2`; 3.954% at `fut`/`futlock` — round 4 §4.6) exactly.

### 3.3 The frictionless margin — the distribution the whole guarantee lives in

`run_spread_report.py` R2, bp of notional:

| payoff | mean | median | p25 | p10 | p5 | **p1** | **min** |
|---|---|---|---|---|---|---|---|
| **naked** *(round 4 §6.1's own row)* | 175.4 | 119.5 | 28.3 | 7.5 | 4.1 | **+0.2** | **−0.2** |
| **`m = 4`** | 158.3 | 115.0 | 24.3 | 5.9 | **0.5** | **−470.2** | **−1315.5** |
| `m = 2` | 276.7 | 127.0 | 28.3 | 6.6 | 0.8 | −417.9 | −906.5 |

> **The capped structure's margin is not thicker. Its centre is the same and its left tail is
> catastrophically worse.** Median 115.0 against 119.5 bp; p10 5.9 against 7.5; p5 **0.5 against
> 4.1**. And below the 5th percentile the naked call's distribution stops at **−0.2 bp** — that is
> round 2's celebrated pathwise record, a superhedge that essentially never fails before costs —
> while the capped one runs to **−1315.5 bp**, i.e. **13% of notional lost on a frictionless trade
> the theory says cannot lose**.

### 3.4 The tolerance curve

R3 — how many of the 275 trials a flat toll of `t` bp pushes below zero:

| toll (bp) | 0 | 5 | 10 | 20 | **29** | 40 | 60 | 100 | 150 | 200 |
|---|---|---|---|---|---|---|---|---|---|---|
| **naked** | **1** (0.4%) | 19 (6.9%) | 31 (11.3%) | 53 (19.3%) | **71** (25.8%) | 81 | 95 | 128 | 152 | 181 |
| **`m = 4`** | **8** (2.9%) | 26 (9.5%) | 37 (13.5%) | 58 (21.1%) | **77** (28.0%) | 86 | 98 | 130 | 155 | 185 |
| `m = 2` | 9 (3.3%) | 24 (8.7%) | 35 (12.7%) | 54 (19.6%) | **70** (25.5%) | 83 | 94 | 124 | 149 | 181 |

**At a zero toll the capped structure already loses on 8 trials against the naked call's 1**, and at
round 3's measured 29 bp fee bill it is 77 against 71 — *worse*, not better, at every toll below
100 bp. Round 4's decisive framing — *"to restore round 2's record the entire cost would have to be
under 0.1 bp"* — becomes, for the capped structure, **"no toll restores it, because it fails at zero
toll."**

### 3.5 THE HEADLINE — slack net of real costs

R4, round 3's cost model unchanged, round 4's forwards, directly comparable to round 4 §4.5:

| payoff | variant | bundle | mean (bp) | **trials < 0** | % | p5 (bp) | p1 (bp) | **worst (bp)** |
|---|---|---|---|---|---|---|---|---|
| **naked** | `fut` | fees + funding | 173.4 | **38/275** | 13.8% | −26.2 | −65.8 | **−94.3** |
| **naked** | **`futlock`** | **fees + funding** | 155.8 | **53/275** | **19.3%** | −26.0 | −72.6 | **−95.9** |
| naked | `futlock` | fees only | 140.1 | 79/275 | 28.7% | −31.7 | −38.7 | −46.6 |
| naked | `futlock` | harshest | 110.5 | 97/275 | 35.3% | −71.0 | −116.6 | −142.2 |
| **`m = 4`** | `fut` | fees + funding | 155.5 | **46/275** | 16.7% | −45.2 | −487.5 | **−1331.7** |
| **`m = 4`** | **`futlock`** | **fees + funding** | 143.7 | **51/275** | **18.5%** | −27.6 | −526.4 | **−1365.2** |
| `m = 4` | `futlock` | fees only | 126.4 | 82/275 | 29.8% | −31.3 | −501.6 | −1348.3 |
| `m = 4` | `futlock` | harshest | 98.8 | 96/275 | 34.9% | −74.1 | −569.1 | −1407.4 |
| `m = 2` | `futlock` | fees + funding | 259.2 | 54/275 | 19.6% | −26.4 | −465.5 | −953.3 |
| `m = 2` | `futlock` | harshest | 210.9 | 100/275 | 36.4% | −73.9 | −513.0 | −1001.2 |

*(the naked `futlock` fees+funding row, 53/275 = 19.3%, is round 4's own published headline, reproduced
here bit-for-bit — see §3.1.)*

> ### The trade the cap appears to make at this grid — and §3.7 is REQUIRED reading before this is quoted
>
> **At `n = 96` the loss RATE barely moves and the loss TAIL explodes.**
>
> * **Count:** 53/275 (19.3%) → **51/275 (18.5%)** on the defensible `futlock` row. Two trials. On
>   a 275-trial sample that is **noise**, not a result — a binomial standard error on 19% of 275 is
>   ±2.4 percentage points, so an 0.8-point move is a third of one standard error.
> * **Tail:** worst case **−95.9 bp → −1365.2 bp**, a **14.2× deterioration**; 1st percentile
>   **−72.6 bp → −526.4 bp**, **7.2×**.
> * **Mean:** 155.8 → 143.7 bp, **−7.8%**.
>
> **The tail number is largely a grid artefact and §3.7 measures it out.** Writing this round up on
> the strength of a −1365 bp headline would have been the mirror image of the over-claiming this
> thread has spent five rounds refusing, so the offending trials were re-solved at finer grids before
> anything was concluded from them. **The corrected worst case is −371.3 bp**, and the corrected loss
> count is **48/275**. The honest version of this box is §3.7's, not this one.

### 3.6 The one thing the cap genuinely delivers, and it delivers it spectacularly

R6, the dual's maximum dynamic position over all 275 dates:

| payoff | mean `Δ_max` | median | p95 | **worst date** | mean contracts |
|---|---|---|---|---|---|
| **naked** | 717.12 | 98.05 | 3560.73 | **7081.11** | 8.758 |
| **`m = 4`** | **3.77** | 3.50 | 5.15 | **9.14** | 8.817 |
| `m = 2` | 2.81 | 2.74 | 3.42 | 5.58 | 9.514 |

Round 3 measured a live-chain 18× reduction and a historical grid maximum *averaging 714*. Both
reproduce (717.12 here), and **historically the cap is worth 190× on the mean and 775× on the worst
date, not 18×.** A position bounded by 9.14 units of notional across five years is a position a risk
system can sign off; one reaching 7,081 is not. **This is a real, large, correctly-claimed benefit
and it is the only one in this note.** It is also the benefit round 3 already knew about — nothing in
§§3–5 adds to it, and §§3.3–3.5 say what it costs.

### 3.7 THE GRID CORRECTION — most of §3.3–§3.6's tail is discretisation, not economics

**This subsection exists because §3.5's headline, taken at face value, would have been the most
striking negative result in six rounds — and it is mostly wrong.**

Round 2's C6 established that the safe continuum extension of a discrete MOT dual is
**curvature-dependent**: linear interpolation of the superhedge dominates a **convex** payoff between
nodes and need not dominate a **concave** one. A call spread is concave at `k₂`. `run_spread_c6.py`
re-runs round 2's own refinement test on 23 twelve-weekly dates:

| `n` | payoff | violations | worst realised slack | worst **node** slack |
|---|---|---|---|---|
| 48 | naked | **0/23** | +0.498 bp | −2.3e−09 bp |
| 48 | `m = 4` | 1/23 | **−749.30 bp** | −4.0e−11 bp |
| 48 | `m = 2` | 1/23 | −867.28 bp | −4.4e−11 bp |
| 96 | naked | 1/23 | **−0.019 bp** | −2.3e−09 bp |
| 96 | `m = 4` | 2/23 | **−378.14 bp** | −2.0e−05 bp |
| 96 | `m = 2` | 2/23 | −435.70 bp | −5.6e−11 bp |
| **192** | naked | 1/23 | **−0.013 bp** | −2.0e−04 bp |
| **192** | **`m = 4`** | 1/23 | **−0.013 bp** | −5.8e−11 bp |
| **192** | `m = 2` | 1/23 | **−0.013 bp** | −3.9e−10 bp |

**At `n = 192` the capped payoffs' extension error is identical to the naked call's own control
(−0.013 bp).** The catastrophes at `n = 48`–`96` are the interpolant dipping below the concave cap
between nodes, exactly as round 2's argument said they would be — and they refine away.

`run_spread_refine.py` then re-solves **every** trial in the 275-date panel whose `n = 96`
frictionless slack is negative, plus the worst 15, at `n = 192` and `n = 256`:

| date | `n = 96` | `n = 192` | `n = 256` |
|---|---|---|---|
| 2023-09-27 | −405.20 | **+42.06** | **+57.84** |
| 2023-10-04 | −350.47 | **+17.59** | **+18.16** |
| **2023-10-11** | **−1315.49** | **−600.07** | **−321.59** |
| 2023-10-18 | −415.14 | +10.31 | −0.10 |
| 2024-01-24 | −626.71 | −3.19 | **+14.89** |
| 2024-01-31 | −710.67 | −24.90 | **+47.07** |
| 2024-10-09 | −63.79 | +93.94 | +98.16 |

and the corrected 275-trial distribution (`run_spread_refine.py` C7b, `futlock`, fees + funding):

| payoff | | p1 (bp) | **min (bp)** | frictionless < 0 | **net loss** | **net worst (bp)** |
|---|---|---|---|---|---|---|
| naked | `n = 96` as run | +0.16 | −0.24 | 1/275 | 53/275 | −95.87 |
| **naked** | **corrected** | +0.17 | **−0.00** | **1/275** | **52/275** | **−97.59** |
| `m = 4` | `n = 96` as run | −470.15 | −1315.49 | 8/275 | 51/275 | −1365.25 |
| **`m = 4`** | **corrected** | **+0.05** | **−321.59** | **3/275** | **48/275** | **−371.35** |
| `m = 2` | `n = 96` as run | −417.94 | −906.45 | 9/275 | 54/275 | −953.34 |
| **`m = 2`** | **corrected** | **+0.19** | **−0.00** | **1/275** | **50/275** | **−95.91** |

> ### The corrected reading, which supersedes §3.5's box
>
> **Most of the capped structure's tail was the grid.** `m = 2`'s corrects away **completely** —
> worst case −95.91 bp against the naked call's −97.59 bp, i.e. **identical**. `m = 4`'s corrects
> from −1365 bp to **−371 bp**, driven by a *single* trial (2023-10-11) whose error is still falling
> roughly like `1/n` (−1315 → −600 → −322 across `n = 96, 192, 256`) and has not converged even at
> `n = 256`.
>
> **So the honest comparison, net of costs, is:** naked **52/275 (18.9%)**, `m = 4` **48/275
> (17.5%)**, `m = 2` **50/275 (18.2%)** — **all three the same to within noise** — with worst cases
> **−97.6 / −371.4 / −95.9 bp**.
>
> **What survives as a real cost of the cap is not a P&L tail. It is a NUMERICAL requirement, and it
> is a deployment fact rather than an artefact to be waved away.** At round 2's own historical grid
> the naked call's semi-static hedge dominates the realised payoff to within **0.01 bp** and the
> capped one misses by up to **13% of notional**. **The hedge a desk can actually trade is the
> interpolated one**, so "it converges at `n = 192`" means "you must solve, and hedge on, a grid at
> least twice as fine, and even then one trial in 275 is still hundreds of basis points out". Round 3
> §6.2's *"node-level domination stays exact"* is true and is measuring the wrong thing — the failure
> is **between** nodes, where a live hedge lives.

## 4. THE KEY TEST — does the margin actually thicken?

Round 4's mechanism is not a heuristic; it is a theorem about LP optimality plus one measurement.
Complementary slackness forces the optimal superhedge to **touch** the payoff on the optimal
coupling's support, so the pathwise margin is structurally thin wherever the physical measure charges
neighbourhoods of that contact set. Round 4 turned that into a **quantitative prediction** by
measuring how much mass a neutral, marginal-consistent reference measure (the independent coupling
`q_W ⊗ q_E`) puts within a given number of basis points of the contact set — and the prediction
matched the realised loss rate to two percentage points (23.32% predicted vs 25.5% measured).

**That diagnostic is a prediction, not a fit, so it can be run on the capped structure before its
backtest is read.** `run_spread_tightness.py`, `n = 96`, 69 dates spanning 2021-03-24 → 2026-06-24 —
the identical dates, grid and forward construction round 4 used, with the naked call re-run as a
control that must reproduce round 4's published row:

| payoff | mean band | mass at slack < 0.1 bp | < 1 bp | < 3 bp | < 10 bp | **< 29 bp** | < 100 bp |
|---|---|---|---|---|---|---|---|
| **naked** *(round 4's control)* | 4.020% | **3.48%** | 5.10% | 7.96% | 13.91% | **23.32%** | 42.68% |
| **call spread `m = 4`** | 5.308% | **3.48%** | 5.11% | 7.97% | 13.91% | **23.32%** | 42.69% |
| call spread `m = 2` | 6.709% | 3.49% | 5.08% | 7.95% | 13.85% | 23.19% | 42.21% |

**The naked row reproduces round 4's published table to every digit it printed** (3.48% / 5.10% /
7.96% / 13.91% / 23.32% / 42.68%), so the control is exact and the capped rows are measured by the
same instrument.

> ### The prediction is refuted, and refuted with unusual precision
>
> **The capped structure's neutral-measure mass near the contact set is *identical* to the naked
> call's — 23.32% against 23.32% at the 29 bp threshold, a ratio of 1.000×** — while its band is
> **1.32× wider**. Every threshold from 0.1 bp to 100 bp agrees to the second decimal, and the
> per-date ranges overlap almost completely (naked 17.63–28.81%, `m = 4` 17.58–28.85%).
>
> **So the LP's own geometry predicts no improvement whatever.** Round 4's corollary — *a wider bound
> should have a thicker margin* — is false here, and §2.2 said in advance why: the widening lives
> **entirely on the `inf` side**, and the margin under test belongs to the **`sup` side**. Capping
> the payoff moves `sup` down by 0.7–1.8%, which is not enough to move the contact-set geometry at
> all.
>
> **The invariance itself is the result worth carrying.** The `< 0.1 bp` column is `3.48%` for both
> payoffs across a 3× DVOL range and five years, and the `< 29 bp` column is `23.32%` for both. Round
> 4 already found this quantity was invariant to the market regime, the forward and the fee schedule;
> **it is now also invariant to the payoff's shape.** The size of the contact set is a property of
> the *constraint structure* — two marginals plus the martingale condition — and essentially nothing
> else. That is a sharper statement of round 4 §6.2 than round 4 could make.

### 4.1 And the realised margin is *worse*, not merely unchanged — the concavity cost

On the same 69 dates, the realised frictionless slack tells a second story that neither round 3 nor
round 5 anticipated:

| payoff | mean | p5 | **min** | frac < 29 bp | **frac < 0** |
|---|---|---|---|---|---|
| naked | 157.8 bp | +1.4 bp | **−0.0 bp** | 27.5% | **1.4%** |
| **call spread `m = 4`** | 137.5 bp | +0.1 bp | **−630.8 bp** | 30.4% | **5.8%** |
| call spread `m = 2` | 242.2 bp | +0.5 bp | −435.7 bp | 29.0% | 4.3% |

**Round 2's own C6 predicted this, in advance, and its argument is worth quoting because it names the
mechanism exactly:**

> *"if `H ≥ f` at the nodes and `f` is convex in each argument, the linear interpolant of `H`
> dominates the interpolant of `f`, which dominates `f`. A `min(cap, ·)` breaks that; `(R−k)⁺` does
> not."*

A forward-start call **spread** *is* a `min(cap, ·)`: convex up to `k₁`, **concave at `k₂`**. So
capping the payoff **reintroduces exactly the continuum-extension failure the naked forward-start
call was immune to** — the one structural advantage round 2 found the naked call had over round 1's
capped/floored cliquet. §8's `C6'` runs round 2's own grid-refinement test to say how much of this
is the grid and how much is real.

**This is a genuine, previously unrecorded cost of the reformulation** — but §3.7 measures how much
of it is economics and how much is the grid, and the answer is *mostly the grid*. The corrected
statement is the narrow one: **the capped payoff needs a grid at least twice as fine before its
hedge dominates between nodes, and even at `n = 256` one trial in 275 is still 322 bp short.** That
is a real numerical requirement on anyone who would trade it and it is invisible to round 3's own
node-level check, because the failure is *between* nodes. It is **not** a −1365 bp P&L tail, and
§3.7 is the version of this paragraph that should be quoted.

Round 3 sold the cap as buying *hedge boundedness* (`Δ_max` 71.8 → 3.94). It does buy that, and it
does it exactly as advertised (§3.6: 190× on the historical mean). It pays for it in 26–40% of band
width, which round 3 recorded, and in a finer grid requirement, which round 3 never tested because it
never ran a path.

## 5. THE DECISIVE QUESTION — the band against a real quoted call spread

This is the section the whole applied-bridge program has been converging toward. Round 5 solved the
risk problem and explicitly did not touch the price problem; §3 and §4 above say the reformulation
does not improve the margin. The remaining possibility — the one the task was set to test — is that
it improves the **price**: that the right benchmark for a call spread is a *call spread's* market,
that the exotic's band should be measured against a two-leg quote rather than a one-leg quote, and
that on that fairer comparison the gap closes.

**It is a real possibility, and it is testable, because Deribit lists real call spreads.**

### 5.1 The real listed market for a real call spread

`p19j_fetch_market.py` pulls Deribit's live **option-combo** book — multi-leg strategy instruments
with their own order books and their own quoted bid–ask (`run_spread_market.py` N1, pulled
**2026-08-24T02:44:43Z**, spot index 77,444.25):

| instrument | bid | ask | mid | spread / spot | spread / mid | legged / spot | combo ÷ legged |
|---|---|---|---|---|---|---|---|
| `BTC-PS-25SEP26-80000_75000` | 0.0322 | 0.0334 | 0.0328 | 0.1200% | 3.66% | 0.3500% | 0.34× |
| **`BTC-CS-25SEP26-78000_88000`** | **0.0342** | **0.0357** | **0.0350** | **0.1500%** | **4.29%** | 0.2000% | **0.75×** |
| `BTC-PS-25AUG26-75000_74500` | 0.0004 | 0.0009 | 0.0006 | 0.0500% | 76.92% | 0.0800% | 0.62× |
| `BTC-PS-27AUG26-74000_73500` | 0.0006 | 0.0011 | 0.0009 | 0.0500% | 58.82% | 0.0800% | 0.63× |
| `BTC-PS-27AUG26-73500_73000` | 0.0004 | 0.0009 | 0.0006 | 0.0500% | 76.92% | 0.0800% | 0.63× |

**`BTC-CS-25SEP26-78000_88000` is a genuine vertical call spread with a genuine two-sided market**,
32 days to expiry, struck at `K/F = 1.0021` and `1.1305`. Its quoted spread is **0.1500% of spot /
4.29% of its own premium**. Deribit quotes options in BTC on a 1-BTC contract, and round 1's
convention S1 established `price_USD = price_BTC × spot`, so the BTC-denominated quote **is** the
fraction-of-notional number with no conversion — the same units the model-free band is in.

Two facts from this table matter for the comparison and both cut against convenient readings:

* **The combo market is not two vanilla spreads wide.** `combo ÷ legged` is **0.34–0.75×**: the
  exchange's own strategy book is *tighter* than crossing both legs, and for the call spread it is
  **1.00× the median single vanilla's absolute spread** (N2). So the "a spread should be benchmarked
  against a wider quote" argument — the argument that would help this round's structure most — is
  **false on the real data**. A listed BTC call spread trades at the same absolute spread as a
  listed BTC vanilla.
* **The listed spread's cap is 1.05 σ wide, not 4 σ.** With the 25SEP26 ATM mark-IV at 41.4% and
  32 days to run, `σ_T = 12.24%` and `(K₂−K₁)/K₁ = 12.82%`, so `m_equiv = 1.05` (N3). **The
  like-for-like model-free row against this instrument is `m = 1`, not round 3's headline `m = 4`.**

### 5.2 A benchmark-drift warning, and it is larger than the effect being measured

Round 2 measured the 2026-10-30 chain's median quoted spread at **0.1000% of spot / 2.53% of
premium** on 2026-08-23. **One day later the same expiry's median is 0.1500% / 2.50%** (N4). The
denominator moved **1.50×** overnight — more than the entire effect this round is trying to detect.

**So a ratio computed against round 2's frozen 0.1000% is not comparable with one computed against
today's book, and every comparison used to draw a conclusion below is made at one instant, with the
naked call and the call spread sharing the same denominator.** Round 2's own 33.4× is reprinted for
continuity and is not used in any conclusion; the naked call's *same-instant* number is **22.2×**.

### 5.3 The decisive table

`run_spread_market.py` N5, band at `n = 256`, all denominators from the 2026-08-24 book:

| structure | band | `w/mid` | *(r2's frozen vanilla)* | **÷ vanilla (today)** | **÷ legged at own strikes** | **÷ listed call spread** | rel ÷ vanilla | **rel ÷ listed CS** |
|---|---|---|---|---|---|---|---|---|
| **naked call** *(round 2's)* | 3.3351% | 0.362 | *33.4×* | **22.2×** | **13.3×** | **22.2×** | 14.5× | **8.4×** |
| **call spread `m = 4`** | 4.2101% | 0.484 | *42.1×* | **28.1×** | **13.6×** | **28.1×** | 19.4× | **11.3×** |
| call spread `m = 3` | 4.6900% | 0.556 | *46.9×* | 31.3× | 13.4× | 31.3× | 22.2× | 13.0× |
| call spread `m = 2` | 5.4028% | 0.673 | *54.0×* | 36.0× | 15.4× | 36.0× | 26.9× | 15.7× |
| call spread `m = 1.5` | 5.8884% | 0.772 | *58.9×* | 39.3× | 14.7× | 39.3× | 30.9× | 18.0× |
| **call spread `m = 1`** *(matched cap)* | 6.0031% | 0.913 | *60.0×* | **40.0×** | **17.2×** | **40.0×** | 36.5× | **21.3×** |

*(`÷ vanilla (today)` and `÷ listed call spread` coincide because the listed spread's absolute
quoted spread equals the median vanilla's, 0.1500% of spot — §5.1's first bullet, not a rounding
artefact.)*

> ### The answer to the question this round exists to ask
>
> **No. The price gap does not close, and on the fairest available comparison it gets wider.**
>
> * **At round 3's headline cap `m = 4`:** the band goes from **22.2× to 28.1×** the same-instant
>   quoted spread of a real listed BTC call spread, and from **8.4× to 11.3×** its relative spread.
>   That is **26–35% worse**, not better — the band widened 26% and the benchmark did not move at
>   all, because a listed call spread trades at the same absolute spread as a listed vanilla.
> * **At the matched cap width the real market actually lists (`m ≈ 1`):** **40.0×** absolute and
>   **21.3×** relative — **1.8× and 2.5× worse** than the naked call it replaces, and worse than
>   round 2's own headline in every reading.
> * **On the single most generous benchmark that can be honestly constructed** — legging the two
>   vanillas at the structure's own strikes, which charges the exotic two crossings — the answer is
>   **13.3× → 13.6×**, i.e. **no change to within 2%**. The extra leg's quoted spread (6 bp of spot
>   at the `m = 4` upper strike) almost exactly pays for the 26% of extra band width. **The best case
>   for this reformulation is that it is neutral on price.**
>
> **The "a call spread deserves a call spread's benchmark" hypothesis was worth testing and it is
> refuted by the quotes.** It assumed a two-leg instrument's market is roughly twice a one-leg
> instrument's. On Deribit's real combo book it is **1.00×** for the call spread and **0.33–0.80×**
> for the put spreads: the exchange nets the legs internally and quotes the strategy *tighter* than
> the sum of its parts. There is no benchmark widening to harvest.

## 6. The diversified-portfolio treatment

Round 5's result was unambiguous and is the reason this round exists: a rolling book of overlapping
weekly entries takes the naked structure's 19.3% single-trial loss rate to **0.0% at quarterly
aggregation**, and it does so despite the trials being heavily correlated. Its own caveat was that
this fixed the *risk* and not the *price*.

`run_spread_portfolio.py` runs round 5's own machinery — its `loss_stats`, `autocorr`, `nw_se`,
`max_drawdown`, its rolling-window aggregation, its iid permutation null and its circular block
bootstrap, all imported from `p19i_core` — on the capped books. Variant `futlock`, bundle
fees + net funding, 275 trials, weekly cadence, 8.571 units of notional in flight:

**Q2 — loss probability by aggregation window** (iid null in brackets):

| `k` | ~calendar | **naked** | **`m = 4`** | `m = 2` |
|---|---|---|---|---|
| 1 | 1 week | 19.3% (19.3%) | 18.5% (18.5%) | 19.6% (19.6%) |
| 2 | 2 weeks | 9.1% (7.0%) | 10.6% (9.2%) | 10.9% (8.4%) |
| 4 | 1 month | 2.6% (1.2%) | 4.4% (6.7%) | 3.7% (4.7%) |
| 8 | 2 months | 0.4% (0.1%) | 3.4% (4.3%) | 1.5% (2.1%) |
| 9 | ~1 book | **0.0%** (0.0%) | **3.0%** (3.6%) | 1.5% (1.7%) |
| **13** | **1 quarter** | **0.0%** (0.0%) | **3.8%** (2.0%) | 0.8% (0.6%) |
| 26 | 6 months | 0.0% | 0.0% | 0.0% |
| 52 | 1 year | 0.0% | 0.0% | 0.0% |

**Q3 — book-level risk:**

| payoff | cumulative (bp) | **max drawdown (bp)** | DD ÷ mean trial | Sharpe (iid) | **Sharpe (NW)** | Sharpe (non-overlap) | years + |
|---|---|---|---|---|---|---|---|
| **naked** | 42,851.8 | **334.6** | 2.15 | 5.47 | **3.92** | 3.93 | 6/6 |
| **`m = 4`** | 39,526.1 | **2,746.1** | **19.11** | 4.26 | **3.33** | 3.72 | 6/6 |
| `m = 2` | 71,276.7 | 2,350.3 | 9.07 | 3.37 | 2.45 | 2.45 | 6/6 |

**Q4 — circular block bootstrap** (block = 2 position lives, 3,000 resamples), the interval every
number above should be read inside:

| payoff | quantity | point | p2.5 | p97.5 |
|---|---|---|---|---|
| naked | P(loss) over a quarter | **0.00%** | 0.00% | **0.00%** |
| **`m = 4`** | P(loss) over a quarter | **3.80%** | 0.00% | **12.93%** |
| naked | max drawdown (bp) | 334.6 | 66.7 | 334.6 |
| **`m = 4`** | max drawdown (bp) | **2,746.2** | 96.3 | **3,220.4** |
| naked | mean trial P&L (bp) | 155.8 | 123.0 | 191.4 |
| `m = 4` | mean trial P&L (bp) | 143.7 | 107.5 | 182.1 |

> ### At `n = 96` diversification appears to stop working — and §6.1 shows it does not
>
> On the books as run, the naked structure's quarterly loss probability is **0.0% (bootstrap CI
> 0.0–0.0%)** while the capped one's is **3.8% (CI 0.0–12.9%)**, and the max drawdown goes
> **334.6 → 2,746.1 bp**. Read alone, that says the cap destroys round 5's result.
>
> **It does not, and §3.7 already says why: the input to those numbers contains a −1365 bp trial that
> is mostly a grid artefact.** Aggregation genuinely cannot diversify away a tail worth nine and a
> half average trials — but that tail is not real. §6.1 recomputes everything on the corrected
> series, and it is §6.1's table that this note's verdict rests on.

### 6.1 The same statistics on the grid-corrected series

`run_spread_corr.py` re-runs round 5's machinery on §3.7's corrected P&L, with C7's re-solved trials
substituted in and everything else untouched:

| `k` | ~calendar | naked | **`m = 4`** | `m = 2` |
|---|---|---|---|---|
| 1 | 1 week | 18.91% | **17.45%** | 18.18% |
| 4 | 1 month | 2.21% | 2.21% | 1.10% |
| 8 | 2 months | 0.00% | 0.75% | 0.00% |
| 9 | ~1 book | 0.00% | **0.00%** | 0.00% |
| **13** | **1 quarter** | **0.00%** | **0.00%** | **0.00%** |
| 26 / 52 | 6 months / 1 year | 0.00% | 0.00% | 0.00% |

| payoff | cumulative (bp) | **max drawdown** | DD ÷ mean | Sharpe (iid) | **Sharpe (NW)** | Sharpe (non-overlap) |
|---|---|---|---|---|---|---|
| **naked** | 42,921.3 | **280.6 bp** | 1.80 | 5.48 | **3.93** | 3.93 |
| **`m = 4`** | 43,349.4 | **520.2 bp** | 3.30 | 5.49 | **3.98** | 4.00 |
| `m = 2` | 75,136.3 | **109.2 bp** | 0.40 | 3.64 | 2.47 | 2.32 |

Bootstrap (3,000 resamples, block = 2 position lives): quarterly loss probability **0.00%** for all
three, with 97.5th percentiles of **0.00% / 1.14% / 0.00%**; max drawdown 280.6 (CI 66.7–280.6),
520.2 (CI 51.2–526.2), 109.2 (CI 54.8–117.4).

> ### The corrected portfolio verdict — and it is a correction *against* this round's own negative finding
>
> **Round 5's result survives the reformulation intact.** Quarterly aggregation drives the loss
> probability to **0.00% for the capped structure too**, with a bootstrap upper bound of 1.14%
> against the naked call's 0.00%. The single-trial loss rate is **17.45% against 18.91%** —
> marginally *better*, and within noise. The Newey–West Sharpe is **3.98 against 3.93** — a dead
> heat. Only the max drawdown is meaningfully worse (**520 bp against 281 bp**, 1.85×), and that is
> the residue of the one trial (2023-10-11) whose extension error had not converged at `n = 256`.
>
> **So the reformulation is a WASH on risk, not a disaster.** §6's original box was wrong and is
> corrected here rather than quietly softened. Diversification solved the risk problem for the naked
> structure and it solves it for the capped one; the cap neither helps nor hurts materially once the
> discretisation is taken out.
>
> **Which leaves the price. That is the whole question, it is what §5 measures, and §5's numbers do
> not move at all under this correction** — they are live-chain `n = 256` bands against live quotes,
> with no historical panel and no continuum extension anywhere in them.

## 7. ETH — a second asset, and it says the same thing

Round 2 ran a 138-date **biweekly** ETH walk-forward and published its frictionless numbers; round 5
gave ETH a cost model for the first time. This round re-solves ETH end to end with both payoffs in
the same pass. ETH has no dated-futures archive, so it runs on round 2's own perpetual-carry forward
`r2` — which is exactly what round 5's own ETH treatment used, for the same reason (§8 A9), and
which `run_spread_backtest.py` now *enforces* by refusing to serve BTC futures to a non-BTC trial.

**Harness equivalence first:** the `naked` column must reproduce round 2's committed ETH records,
produced by a different script.

| field | max abs. difference over 138 dates | mean |
|---|---|---|
| `sup` | **0.000e+00** | 0.157562 |
| `inf` | **0.000e+00** | 0.108675 |
| `slack_up` | **0.000e+00** | 0.023381 |
| `payoff` | **0.000e+00** | 0.152684 |

**Bit-identical on all 138 dates.**

### 7.1 Every BTC finding reproduces on ETH

**All figures in this table are at `n = 96`, as run. The four tail rows (marked †) are corrected in
§7.5 and are mostly discretisation on ETH too — including in the naked control.**

| | naked | **`m = 4`** | change |
|---|---|---|---|
| mean band | 4.8887% | **6.7316%** | **+37.7%** |
| mean `sup` | 0.157562 | 0.154709 | **−1.81%** |
| mean `inf` | 0.108675 | 0.087393 | **−19.58%** |
| frictionless p1 † | −1.9 bp | −304.9 bp | *see §7.5* |
| frictionless min † | −326.2 bp | −1064.2 bp | *see §7.5* |
| net loss rate (fees + funding) † | 18.8% (26/138) | 20.3% (28/138) | *see §7.5* |
| net worst case † | −292.8 bp | −1085.3 bp | *see §7.5* |
| mean `Δ_max` | 1173.01 | **4.31** | **272× better** |
| worst-date `Δ_max` | 7311.59 | **12.69** | 576× better |

**§2.2's decomposition is the same to within 0.1 of a percentage point on a completely different
asset**: `sup` moves −1.81% on ETH against −1.75% on BTC, `inf` moves −19.58% against −16.87%. The
band widens on the sub-hedge side on both markets, which is why §4's prediction fails on both.

**And the measure-free check still holds on both payoffs** (R5): ETH's mean realised payoff 0.152684
sits inside `[0.087393, 0.154709]` for the capped structure, **0.13 σ** below the upper endpoint —
sharper than the naked call's 0.30 σ, because the cap lowers `sup` slightly while barely touching the
realised mean. It holds, more narrowly than before.

### 7.2 The ETH book

`run_spread_portfolio.py`, variant `r2`, fees + net funding, **biweekly** cadence (4.286 units in
flight, overlap lag 4 — the cadence is read from the record file rather than assumed, which is what
makes the annualisation right on both assets):

| `k` | ~calendar | naked | **`m = 4`** | `m = 2` |
|---|---|---|---|---|
| 1 | 2 weeks | 18.8% | 20.3% | 19.6% |
| 4 | ~1 book | 3.0% | 5.2% | 4.4% |
| **7** | **1 quarter** | **0.0%** | **1.5%** | 0.8% |
| 13 | 6 months | 0.0% | 0.0% | 0.0% |

| payoff | max drawdown | DD ÷ mean | Sharpe (NW) | Sharpe (non-overlap) | years + |
|---|---|---|---|---|---|
| naked | **359.0 bp** | 1.71 | **3.32** | 3.44 | 6/6 |
| **`m = 4`** | **1,100.3 bp** | 5.39 | **2.95** | 2.97 | 6/6 |
| `m = 2` | 1,025.4 bp | 2.55 | 2.04 | 2.03 | 6/6 |

Bootstrap: naked quarterly loss probability **0.00%** (CI 0.00–2.27%); `m = 4` **1.52%** (CI
0.00–8.33%); max drawdown 359 bp (CI 129–422) against 1,100 bp (CI 271–1,371).

> **ETH is a weaker version of the same story, and the direction is identical on every line.** The
> quarterly loss probability goes from 0.00% to 1.52% rather than to 3.80%; the drawdown multiplies
> by 3.1× rather than 8.2×; the Sharpe falls 11% rather than 15%. Nothing reverses sign. The
> attenuation is what a biweekly cadence should produce — fewer, less-overlapping trials per window
> — and it is not evidence of a different mechanism.

### 7.3 ETH's own listed call spreads — five of them, against BTC's one

The single weakest point in §5 is that the BTC combo book contains exactly **one** listed call spread
(§8 A5). **ETH's contains five**, and they corroborate the finding that decides §5:

| instrument | bid | ask | spread / spot | spread / mid | legged / spot | **combo ÷ legged** | **combo ÷ vanilla** | `m_equiv` | volume |
|---|---|---|---|---|---|---|---|---|---|
| `ETH-CS-28AUG26-2150_2350` | 0.0704 | 0.0713 | 0.0900% | 1.27% | 0.9000% | **0.10×** | **0.60×** | 1.28 | 1.0 |
| `ETH-CS-26AUG26-2340_2400` | 0.0167 | 0.0175 | 0.0800% | 4.68% | 0.7500% | **0.11×** | **0.53×** | 0.47 | **68.0** |
| `ETH-CS-25AUG26-2460_2500` | 0.0048 | 0.0054 | 0.0600% | 11.76% | 0.2000% | 0.30× | 0.60× | 0.41 | 2.0 |
| `ETH-CS-25DEC26-2500_2600` | 0.0153 | 0.0161 | 0.0800% | 5.10% | 0.4500% | 0.18× | **0.36×** | 0.12 | 0.0 |
| `ETH-CS-25JUN27-800_2500` | 0.4781 | 0.4877 | 0.9600% | 1.99% | 1.1500% | 0.83× | 2.26× | 4.13 | 0.0 |

**A listed ETH call spread trades at 0.06–0.09% of spot, which is 0.36–0.60× the median single
vanilla's spread at the same maturity, and 0.10–0.30× the cost of legging it.** So on ETH the
exchange's strategy book is not merely "not two vanillas wide" — it is **half of one vanilla wide**.
There is no benchmark widening for a two-leg exotic to harvest anywhere in this data. §5's central
premise is corroborated on a second asset, with five instruments instead of one, and more strongly.

*(The `25JUN27` row is a 305-day, 212%-wide structure — `K₁/F = 0.317`, effectively a synthetic
forward — and is the one row where the combo trades wider than a vanilla. It is not a comparable and
is excluded from the reading above; it is printed because excluding it silently would be the kind of
selection this note exists to avoid.)*

### 7.4 ETH's own decisive comparison — worse than BTC's, in the same direction

`run_spread_market.py eth`, band at `n = 256`, all denominators same-instant:

| structure | band | `w/mid` | **÷ vanilla (today)** | ÷ legged | **÷ listed CS** | rel ÷ vanilla | **rel ÷ listed CS** |
|---|---|---|---|---|---|---|---|
| **naked call** | 4.3472% | 0.370 | **29.0×** | 17.4× | **48.3×** | 17.8× | **29.1×** |
| **call spread `m = 4`** | 5.7924% | 0.528 | **38.6×** | 19.3× | **64.4×** | 25.4× | **41.6×** |
| **`m = 1.5`** *(matched cap, 1.28 σ)* | 7.8662% | 0.819 | **52.4×** | 19.7× | **87.4×** | 39.4× | **64.4×** |

> **On ETH the reformulation costs 33% against the listed-spread benchmark at `m = 4`
> (48.3× → 64.4×) and 81% at matched cap width (48.3× → 87.4×).** Both worse than BTC's 27% and 80%,
> in the same direction, on an asset whose combo market is *tighter* relative to its vanillas. **Two
> assets, six benchmarks, twelve rows: not one of them shows the price gap closing.**

### 7.5 ETH's grid correction — and here the wash is exact

§3.7's correction applies to ETH's `n = 96` books too, and `run_spread_refine.py eth` /
`run_spread_corr.py eth` run it. **ETH's *naked* structure turns out to carry a grid artefact of its
own** — trial 2024-02-07 has a frictionless slack of **−326.16 bp at `n = 96`** which corrects to
**+160.18 at `n = 192`** and **+331.17 at `n = 256`**. So the −326 bp figure in §7.1's naked column,
inherited from round 2's own historical grid, is itself mostly discretisation. Recording that
matters: it is a defect in **this round's control**, not only in the structure under test.

Corrected, 138 trials, variant `r2`, fees + net funding:

| payoff | net loss | net worst | single-trial loss rate | quarterly P(loss) | max drawdown | Sharpe (NW) |
|---|---|---|---|---|---|---|
| **naked** | **25/138** | **−271.9 bp** | **18.12%** | **0.00%** (CI 0–2.27%) | **358.9 bp** | **3.29** |
| **`m = 4`** | **25/138** | **−270.9 bp** | **18.12%** | **0.00%** (CI 0–2.27%) | **358.8 bp** | **3.23** |
| `m = 2` | 26/138 | −270.8 bp | 18.84% | 0.00% (CI 0–2.27%) | 358.8 bp | 2.07 |

> **On ETH, after the grid correction, the capped and naked structures are the same risk object to
> three significant figures** — identical loss counts (25/138 each), worst cases within 1 bp
> (−270.9 vs −271.9), drawdowns within 0.1 bp (358.8 vs 358.9), identical quarterly loss
> probabilities (0.00%), Sharpe 3.23 against 3.29. **The cap is a wash on risk, exactly as §6.1
> concluded on BTC, and here the wash is exact rather than approximate.**
>
> Which leaves ETH's §7.4 price table as the only thing separating the two structures — and it
> separates them **against** the capped one, by 33–81%.

## 8. Honest audit — everything that is wrong, weak, or unverified

**A1. Every caveat of rounds 1–5 is inherited unchanged**, because the data, the extraction, the LP,
the cost model, the forward construction and the 275 dates are all theirs. In particular: the
historical smile *shape* is frozen at 2026-08-23 and only its *level* is real (round 2 A4); the
historical leg is 30 days while the live one is 35; the 60-day slice is the 30-day one with total
variance doubled; there is no historical option chain, hence no intra-life marks and no historical
bid–ask (round 2 A3, round 5 §0.1); and Deribit's 2021–22 spreads were certainly wider than 2026's,
so the historical side of any spread comparison is indicative only.

**A2. THE BIGGEST ITEM IN THIS AUDIT, and it is not buried: most of §3's tail is DISCRETISATION,
not economics.** §3.7 measures it directly, §6.1 recomputes the portfolio statistics on the corrected
series, and both corrections run **against** this round's own negative finding.
The 275-date walk-forward runs at `n = 96` — round 2's own historical grid, chosen so this round's
naked column reproduces round 4's committed records bit-for-bit — and at that grid the *capped*
payoff's continuum extension is not safe. Anyone quoting §3.3's `−1315.5 bp` or §3.5's `−1365.2 bp`
without §8.1 attached is quoting a grid artefact.

**A3. The market benchmark moved 1.5× overnight, which is larger than the effect being measured.**
Round 2's 2026-08-23 median 30OCT26 spread was 0.1000% of spot; the same expiry on 2026-08-24 is
0.1500%. §5.2 handles this by making every conclusion at a single instant with a shared denominator,
and by printing round 2's frozen ratio in italics as "not used". But it is a warning about the whole
programme: **a "33×" and a "22×" measured a day apart on the same instrument are the same
measurement**, and rounds 2–5's spread multiples all carry that sensitivity.

**A4. The listed call spread is a fixed-strike vertical at one expiry; this round's structure is a
forward-start vertical across two.** They are not the same instrument and the comparison is round 2
§3.1's kind of comparison — the closest real market for the closest real product family, and a
**lower bound** on what the exotic would face. It is a *tighter* lower bound than round 2's, because
the family now matches (two legs against two legs); it is not the exotic's own quote, and no free
data contains one.

**A5. There is exactly ONE listed call spread in the entire BTC combo book.** `n = 1`. The four
other verticals are put spreads, and three of those are 0.5–3-day near-ATM structures whose relative
spreads (59–77% of premium) are useless as benchmarks. So §5's decisive denominator rests on a single
instrument, `BTC-CS-25SEP26-78000_88000`, with a quoted volume of 0.1 BTC. Its *absolute* spread
(0.1500% of spot) coincides with the median vanilla's, which is corroborating; its *relative* spread
(4.29%) rests on its own mid alone.

**A6. The `m`-matched row is `m = 1` because that is what the market lists, and this is the one
place where the choice of comparison changes the sign of nothing but the size of a lot.** At the cap
width round 3 headlined (`m = 4`) the deterioration is 22.2× → 28.1×; at the cap width the market
actually quotes (`m ≈ 1.05`) it is 22.2× → 40.0×. Both are reported. Neither is an improvement, so
the choice does not affect the verdict — but a reader taking one number away should take the one that
matches the instrument, which is the worse one.

**A7. The historical `m` grid is coarser than the live one.** The live chain is priced at
`m ∈ {4, 3, 2, 1.5, 1}`; the 275-date walk-forward runs only `m ∈ {4, 2}` plus the naked control,
because each extra cap costs two LP solves per date (≈ 12 minutes of the ≈ 45-minute run). `m = 1`,
which is the market-matched width, is therefore **priced but never backtested**. Since `m = 1` is
strictly worse than `m = 2` on every live-chain metric and `m = 2` is already no better than naked
historically, this is unlikely to hide a favourable case — but it is not measured, and it is recorded
as NOT DONE.

**A8. The LP dual is measurably less clean under the capped payoff.** `run_spread_tightness.py`
records a worst node-level slack of **−2.03e−05** for `m = 4` at `n = 96`, against **−2.27e−09** for
the naked call on the identical dates. That is 10,000× larger and it is not machine precision: the
call-spread payoff is flat above `k₂`, which makes the LP's optimal face higher-dimensional and its
dual correspondingly less determined. It clears at `n = 192` (`−5.8e−11`, `run_spread_c6.py`), so it
is a conditioning symptom of the same grid problem as A2, not an independent defect — but round 3
§6.2's claim that *"node-level domination stays exact at 1e−16"* was measured on the **live chain
only** and does not hold uniformly over the historical panel at `n = 96`.

**A9. ETH runs on round 2's `r2` forward, which carries round 4's one-day look-ahead.** The dated-
futures archive was pulled for BTC only, so `fut`/`futlock` do not exist for ETH; `run_spread_backtest.py`
now **refuses** to run them for a non-BTC currency rather than silently feeding BTC futures into an
ETH trial. Round 5's own ETH treatment made the same choice for the same reason, and round 4 measured
the peek as worth ~26 bp of funding-forecast dispersion **in the flattering direction**. ETH's
absolute numbers are therefore mildly optimistic. The *comparison* between payoffs is unaffected,
because both payoffs use the same forward.

**A10. `n = 288` and finer were not attempted on the full panel.** Round 2's own C6 needed `n = 288`
for its capped/floored cliquet and abandoned it on paging (7.3 GB laptop); the same wall is hit here.
§3.7 refines only the offending trials, which is enough to answer the question asked but is **not**
a full re-run of the walk-forward at a safe grid. A full `n = 192` 275-date sweep is the obvious
missing experiment and is recorded as NOT DONE.

**A11. The naked control shows 1/23 continuum violations in `C6'` at `n = 96` and `n = 192`, where
round 2 reported 0/14 at `n = 48`–`192`.** This is not a contradiction: `C6'` runs a *different*
subsample (23 twelve-weekly dates against round 2's 14) and the violation is **−0.019 bp and
−0.013 bp**, i.e. two hundredths of a basis point — round 2's own worst *positive* slack was
`+0.000229`, the same order. The honest statement is that the naked call's extension error is
**O(0.01 bp)** and the capped one's is **O(100 bp)** at the same grid, which is the comparison the
table exists to make.

**A12. The portfolio treatment inherits round 5's settlement accounting.** P&L is recognised at
settlement, there are no intra-life marks, and the book therefore cannot show a mark-to-market
drawdown. Round 5 §4 says what that costs; nothing here improves it. The quarterly loss
probabilities in §6 are settlement-window probabilities, not the probability a risk manager sees on
a screen.

**A13. A committed log carries a hard-coded denominator that is wrong for ETH.**
`results_crypto/spread_refine_eth_log.txt`'s C7b block prints its counts as `x/275` where the true
ETH sample is **138**. The counts themselves are correct (they are computed from the ETH record set,
and the JSON `spread_refine_eth.json` carries them unlabelled and right); only the printed
denominator is a leftover from the BTC run. The script was fixed after the fact and the ETH pass was
**not** re-run for a cosmetic label — 25 minutes of LP solving for a printed constant — so the
committed log retains the defect and this item is the record of it. §7.5's table states the correct
denominator.

**A14. Nothing in this round re-examines whether `sup` is the right price to sell at.** The entire
programme measures "the P&L of a desk selling at `sup`" (round 5 §0.1), and §5 measures how far
`sup − inf` is from a quotable width. Neither says what a desk should actually charge, because that
requires a model, which is the thing model-free pricing is trying to avoid. This is the structural
limit of the whole applied bridge and it is not a defect of this round.

## 9. Verdict

**The question this round was set:** *does trading a wider band for a thicker margin get this
structure's price genuinely closer to something a real market would pay, not just improve its risk
profile (which diversification already solved completely)?*

**The answer is no, on both halves, and the second half fails for a reason that was provable before
the data was seen.**

---

**On the price — no, and it moves the wrong way. This is the decisive result.** Measured at one
instant, against Deribit's own **real listed call spread** `BTC-CS-25SEP26-78000_88000` (bid 0.0342 /
ask 0.0357, a genuine two-sided market), the naked forward-start call's band is **22.2×** that quote
and the capped structure's is **28.1×** at round 3's headline `m = 4` — **27% worse**. At the cap
width the market actually lists (`m ≈ 1.05 σ`) it is **40.0×** — **80% worse**. On ETH, with five
listed call spreads instead of one, the same comparison gives **48.3× → 64.4×** at `m = 4` and
**87.4×** at matched cap width. **Two assets, six benchmarks, twelve rows, and not one shows the gap
closing.**

**The hypothesis that motivated the test was specific, reasonable, and is refuted by the quotes.** It
was that a two-leg exotic deserves a two-leg benchmark, and that a two-leg benchmark is roughly twice
as wide. **On real combo books it is not.** Deribit's listed BTC call spread trades at **1.00×** the
median single vanilla's absolute spread and **0.75×** the cost of legging it; ETH's five trade at
**0.36–0.60×** the vanilla and **0.10–0.30×** the legged cost. The exchange nets the legs internally
and quotes the strategy **tighter** than the sum of its parts. There is no benchmark widening to
harvest, so a 26% wider band is simply 26% further away. **The most generous honest benchmark that
can be built — legging both vanillas at the structure's own strikes — gives 13.3× → 13.6×, i.e. the
best available case for this reformulation is that it is *neutral* on price.**

---

**On the margin — no, and the LP's own geometry said so in advance.** Round 4's corollary was that a
wider bound should have a thicker pathwise margin. Run on the identical dates with the identical
diagnostic, **the capped structure's neutral-measure mass within 29 bp of the contact set is 23.32%,
against the naked call's 23.32% — a ratio of 1.000×** — at every threshold from 0.1 bp to 100 bp,
while the band is 1.32× wider. The naked column reproduces round 4's published table to every
printed digit, so the instrument is exact.

**And §2.2 explains it, from the bound itself, before any path is walked: the 26% widening is
entirely on the SUB-hedge side.** `sup` moves **−0.66%** (live chain) / **−1.75%** (275 dates) /
**−1.81%** (ETH); `inf` moves **−12.6% / −16.9% / −19.6%**. The pathwise margin belongs to the
**superhedge**, whose cost is `sup`. **Round 4's corollary conflated "the band" with "the
superhedge", and a widening that lives on the `inf` side has no mechanism by which to thicken the
`sup` side's margin.** That is a genuine correction to a previous round's reasoning, and it is
derivable from a two-row table.

---

**On the risk — a wash, and this round corrected its own first answer.** The `n = 96` books said the
cap destroys round 5's diversification result (quarterly loss 0.0% → 3.8%, max drawdown 335 → 2,746
bp). **That was mostly a grid artefact and this note says so rather than banking it.** A call spread
is concave at `k₂`, so linear interpolation of the superhedge need not dominate it between nodes —
round 2's own C6 argument, applied in the one direction round 2 never had to apply it. Refining the
offending trials to `n = 256` gives corrected figures of **naked 52/275 (18.9%) vs `m = 4` 48/275
(17.5%) vs `m = 2` 50/275 (18.2%)**, quarterly loss probability **0.00% for all three**, and
Newey–West Sharpe **3.93 vs 3.98 vs 2.47**. **Round 5's result survives; the cap neither helps nor
hurts it materially.**

**What survives as a real cost is narrower and it is a deployment fact, not a P&L number:** at round
2's own historical grid the naked call's semi-static hedge misses the realised payoff by at most
**0.01 bp** and the capped one by up to **13% of notional**; it needs at least `n = 192`, and even at
`n = 256` one trial in 275 is still **−322 bp** and still converging like `1/n`. Round 3 §6.2's
*"node-level domination stays exact"* is true and measures the wrong thing — **a live hedge lives
between the nodes.**

---

**What the cap genuinely delivers, stated as strongly as the evidence allows.** Round 3's claim was
correct and was in fact *understated*. Over 275 BTC dates the dual's maximum dynamic position falls
from a mean of **717** and a worst date of **7,081** to a mean of **3.77** and a worst date of
**9.14** — **190× on the mean, 775× on the worst date**, against round 3's live-chain 18×. ETH gives
272× and 576×. **A position bounded by nine units of notional across five years is something a risk
system can sign off; one reaching seven thousand is not.** If this structure is ever traded, it will
be traded capped — that much is settled.

---

### Is it deployable?

**No — and the reason is now isolated to a single number that no reformulation of the payoff can
touch.**

After six rounds the structure is: **risk-managed** (round 5, and §6.1 confirms the cap does not
break it), **hedgeable with a bounded position** (§3.6, this round's one real gain),
**pathwise-sound to machine precision at the nodes** (rounds 2–4), and **priced to within 22–28
market spreads**. The last item is the whole problem, and this round tested the only remaining lever
anyone had proposed for it.

**The levers tried, and what each was worth on the price:**

| lever | round | worth on the price |
|---|---|---|
| shorten the chain, 4 legs → 2 | 2 | **7×** (232× → 33× vs a vanilla) |
| shorten the leg, 35 d → 1 d | 2 §3.4 | ~2×, non-monotone, and the relative gain was a mirage |
| better forward construction | 4 | **0** (the band moves 0.6% across seven forwards) |
| diversify the book | 5 | **0** on price (it solved the risk instead) |
| **cap the payoff (this round)** | **6** | **−27% to −80%** — it moves the wrong way |

**And §2.2 says why the list is now exhausted from this direction.** Round 2's C3 established that
the *entire* band is the price of not knowing `S(T_1)`: move the identical contract one maturity
earlier, so it starts from a known spot, and the band is **exactly zero**. Every lever above either
reduces how long `S(T_1)` is unknown for (the calendar lever, worth `√T` and floored by the tick) or
changes the payoff written on it (this round, worth a widening). **Neither reduces the *quantity* of
missing information, which is what the band measures.**

### What, if anything, remains

Three things, ranked, and only the first is a genuine lever on the price:

1. **Quote more intermediate maturities — i.e. get the market to price `S(T_1)` better.** This is the
   only mechanism §2.2 and round 2's C3 leave standing, and round 2 §3.4 already measured what the
   *existing* calendar is worth: 2×, non-monotone, floored by the exchange's tick schedule. Going
   further requires an exchange listing denser expiries than any that exists, which is not a research
   programme this thread can run.
2. **Stop trying to make it a price and use it as a risk limit.** Round 2 already found the one
   number that crossed into usefulness — the band is **0.36×** the naive Black–Scholes point
   estimate, i.e. *"the ATM-vol price could be wrong by ±18% of itself and still be consistent with
   every quoted option"*. That is deployable **today**, needs none of rounds 3–6's machinery, and is
   what six rounds of work has actually produced. **This is the honest recommendation.**
3. **A structure whose model-free band is small relative to its own scale for a different reason** —
   not a shorter chain and not a capped payoff, but a payoff whose dependence on the unknown
   `S(T_1)` is weaker. Nothing in this thread has looked for one; but `width/σ_leg ≈ 0.26` has now
   proved invariant across three markets, two payoff families, a 35× range of leg length, a 3.7×
   range of volatility **and, as of §4, the payoff's own curvature**. That invariance is the
   strongest empirical regularity the whole programme has found, and it is precisely what makes
   candidate 3 look unpromising rather than untried.

### The one-line answer

**Trading a wider band for a thicker margin does not work, because the margin was never on the side
of the band that widened — and the price it buys is 27–80% further from what a real market quotes,
measured for the first time against a real market's real quote for a real call spread.**

## 10. Reproducing this

One new fetch: Deribit's live **option-combo** book, plus the vanilla chain and index re-pulled at
the same instant so the combo quotes and the leg quotes are simultaneous. Every endpoint is the same
**public, unauthenticated** JSON-RPC endpoint under `https://www.deribit.com/api/v2/public/` that
rounds 1–5 used. **No API key, secret, token or account credential is used, sent or stored**, and
the whole directory was scanned for credential-like patterns before push. Everything else reuses
rounds 1–5's committed data verbatim. `numpy` + `scipy` (HiGHS), no other dependency, no random
seeds except the portfolio bootstrap's fixed `20260824`.

<pre>
cd applications/problem19_mot_bridge

# 0. the one new fetch (~20 s, network).  Public endpoints only.
python p19j_fetch_market.py

# 1. the live-chain band + grid sweep, every cap width (~10 min)
python run_spread_bound.py btc 96,128,192,256 inf,4,3,2,1.5,1

# 2. round 3 section 6.2's own table, reproduced (~1 min) -- the check of
#    section 2.  This is round 3's committed script, unchanged.
python run_fee_spread.py btc 192

# 3. THE LONG ONE: the 275-date walk-forward, both payoffs re-solved in the
#    same pass.  ~45 min.  Run it in four contiguous chunks so a chunk
#    survives an interruption; the merge REFUSES a duplicate date.
for p in 0 1 2 3; do
  python run_spread_backtest.py btc 96 7 inf,4,2 fut,futlock $p 4
done
python run_spread_merge.py btc

# 4. every table in sections 3 and 8 (pure post-processing, seconds)
python run_spread_report.py btc "" fut,futlock

# 5. the complementary-slackness diagnostic of section 4 (~10 min).  Its
#    `naked` row must reproduce round 4's own run_fwd_tightness.py table.
python run_spread_tightness.py 96 28 inf,4,2

# 6. THE DECISIVE COMPARISON of section 5 (seconds; needs steps 0 and 1)
python run_spread_market.py btc inf,4,3,2,1.5,1

# 7. round 5's portfolio machinery on the new books (~2 min)
python run_spread_portfolio.py btc "" futlock fees_funding

# 8. the two grid checks that decide how section 3 is read (~25 min, ~35 min)
python run_spread_c6.py 84 48,96,192 inf,4,2
python run_spread_refine.py btc futlock 192,256 15
python run_spread_corr.py btc

# 9. ETH (~20 min) and its report.  ETH has no dated-futures archive, so it
#    runs on round 2's own perpetual-carry forward `r2`, which is what
#    round 5's own ETH treatment used -- see section 7's qualifier.
for p in 0 1; do python run_spread_backtest.py eth 96 14 inf,4,2 r2 $p 2; done
python run_spread_merge.py eth
python run_spread_report.py eth "" r2
python run_spread_portfolio.py eth "" r2 fees_funding
python run_spread_market.py eth inf,4,3,2,1.5,1
python run_spread_bound.py eth 96,128,192,256 inf,4,3,2,1.5,1
python run_spread_refine.py eth r2 192,256 12
python run_spread_corr.py eth
</pre>
