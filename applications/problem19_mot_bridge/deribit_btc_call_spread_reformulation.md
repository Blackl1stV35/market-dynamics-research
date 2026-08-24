# Problem 19, applied bridge — the call-spread reformulation: does a wider band with a thicker margin get closer to a price a real market would pay?

**Status: IN PROGRESS — skeleton committed first, sections filled in incrementally.**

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
4. **The `m`-matching problem, found and reported rather than avoided.** The listed spread's cap is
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

and the same decomposition on the historical panel is stronger still (275 dates, §3):

| | mean `sup` | mean `inf` | mean width |
|---|---|---|---|
| naked call | 0.177879 | 0.124446 | 0.053433 |
| call spread `m = 4` | 0.174613 | 0.099792 | 0.074820 |
| change | **−1.84%** | **−19.81%** | **+40.0%** |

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

## 4. THE KEY TEST — does the margin actually thicken?

## 5. THE DECISIVE QUESTION — the band against a real quoted call spread

## 6. The diversified-portfolio treatment

## 7. ETH and the joint book

## 8. Honest audit

## 9. Verdict

## 10. Reproducing this
