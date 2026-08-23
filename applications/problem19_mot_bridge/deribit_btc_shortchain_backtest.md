# Problem 19, applied bridge — the short-chain question: is a 2-leg BTC forward-start structure close to a tradeable price?

Branch `applications/problem19-btc-shortchain-2leg`, off crypto round 1's
`applications/problem19-deribit-btc-backtest`. Data: round 1's committed Deribit pull
(`applications/problem19_mot_bridge/data_crypto/`, 2026-08-23, public + unauthenticated) reused
verbatim — no new fetch. Code: `p19f_*.py`, `run_shortchain_*.py`. Machine output:
`results_crypto/`.

Theory under test: `notes/problem19_mot_duality/attempt1.md` … `attempt7_*.md` (seven attempts,
fourteen verification reports, all CONFIRMED — cited, **not** re-derived here), plus rounds 1–4 of
this bridge (`spx_first_test.md`, `spx_weekly_calendar_test.md`,
`spx_vix_variance_constraint_test.md`, `deribit_btc_bridge_and_backtest.md`, each 2× audited).

---

> **VERDICT: the short chain does everything the theory promises and it is still not a price. The
> 2-leg BTC forward-start band is 7× closer to tradeable than the 4-leg cliquet, agrees with SPX's
> and ETH's to within 1% once normalised, survives the sharpest measure-free test this thread has
> run — and is still 33× the bid–ask of a listed option at the same maturity. The one lever that
> could close that, calendar density, was measured for the first time and is worth 2×, not 30×.**
>
> Reusing crypto round 1's committed Deribit pull and its machinery unchanged, a **2-leg forward-start
> call** `(S(T_2)/S(T_1) − k)⁺` on `2026-09-25 → 2026-10-30` (33 d → 68 d, the like-for-like analogue
> of SPX round 1's own 27 d → 55 d leg) at the **vol-matched strike `k = 0.9341`** has a model-free
> band of **`[+7.534%, +10.869%]` of notional — a width of 3.335%, or 0.362× its own midpoint**,
> against the SPX precedent's **0.322×** and against crypto round 1's 4-leg BTC cliquet at
> **30.0×** its own naive point estimate. Measured in the leg's own standard deviations the three
> markets agree to **1%** (SPX 0.2577, ETH 0.2586, BTC 0.2626 `σ_leg`), and the historical mean over
> 275 weekly dates lands within **2%** of the live-chain value by a completely independent
> construction. **The tightening is real, large, and reproducible on every axis tested.**
>
> **And it is not enough, by a measured margin rather than a remembered one.** Against the real
> 2026-10-30 BTC chain — median quoted spread **0.100% of spot / 2.53% of premium** across 23 OTM
> strikes — the band is **33.4× the absolute spread** and **14.3× the relative one** (ETH: 34.8× and
> 18.2×). The 4-leg cliquet was 232×, so the short chain buys **7×** and leaves an order of
> magnitude. Both multiples are *lower* bounds on the true gap, since a desk quotes an exotic wider
> than a listed vanilla.
>
> **The lever that was supposed to close it was measured and does not.** SPX round 1 asserted, never
> having tested it, that monitoring dates "one liquid expiry apart" would be "close to model-free
> priceable". Deribit's daily expiries make that testable: across real quoted legs of **1, 1, 2, 7,
> 14 and 35 days**, `width/σ_leg` is constant to 15% and the band shrinks like `√T` from 3.32% to
> **0.68% of notional** — but the ratio to the quoted spread improves only **2×** (33.2× → 13.4×),
> non-monotonically, because the spread schedule is a step function that floors at 0.040% of spot.
> The apparent 4.6× relative-terms improvement is a **mirage**: `width/mid` actually *rises* at the
> short end; the whole gain is the market's own relative spread widening on cheap short-dated
> options. **No leg short enough exists on any real calendar.**
>
> **What did become a real test is the theory's one falsifiable prediction.** Because the semi-static
> superhedge dominates pathwise, the historical mean realised payoff must lie inside the mean band
> under the *physical* measure. Round 1's version of this test was weak by its own admission (a band
> 8.3× the realised mean). Here the upper bound is **1.08×** the realised mean and the five-year
> average sits **0.60 σ** below it — a five-year outcome 10% higher would have broken a theorem.
> **It holds.** Two structural results fell out along the way, neither visible from one round: the
> band's absolute width is a near-deterministic function of DVOL (`R² = 0.98`) while its *relative*
> width is flat across a 3.7× vol range — **you cannot wait for a calm market** — and the safe
> continuum extension of a discrete MOT dual is **curvature- and side-dependent** (for the convex
> forward-start payoff the superhedge extends safely, 3/275, and the sub-hedge does not, 110/275;
> round 1's capped/floored payoff shows the mirror image, 13 vs 6).
>
> Sanity checks all pass, three of them exactly: duality gap `2.8e−17`, the degenerate vanilla
> collapses to `1.0e−16` and reprices **8/8** quoted strikes inside the market, the supermartingale
> cone collapses onto the martingale cone to `2.8e−17`, and — the sharpest of them — **the identical
> contract moved one maturity earlier, so that it starts from today's known spot, has a band of
> exactly `0.00e+00`.** Every basis point of the 3.3% is the price of not knowing `S(T_1)`.
> Two defects were found and fixed in this round's own work and are recorded rather than tidied away:
> a strike-lookup rounding bug that silently found no vol-matched row, and a no-look-ahead test that
> **had no teeth** because a common multiplicative corruption cancels in a ratio payoff — it reported
> its own failure and was repaired with a path-varying one. Honest caveats in full at §7; the two
> that matter most are that a vanilla's bid–ask is not what a desk would charge for a forward-start
> call (so §3's multiples are lower bounds), and that §4.4's margin had to be checked against the
> frozen-shape approximation it inherits — **§4.6 measures that at 2.68% of the bound against a
> 6.93% margin, less than half round 1's 7.2%, with the realised mean inside the band under all
> three real smile shapes**, so the caveat was real and does not bite.

---

## 0. The question, and why it is the right one to ask now

Four rounds of this bridge have converged on the same sentence: *the theory is sound, the machinery
is exact, and the number it produces is too wide to trade on.* Round 1 (SPX) put a 4-period cliquet
inside a band **9.07× wider than the estimate it brackets**; crypto round 1 put the BTC analogue at
`[−9.6%, +12.0%]` of notional, **20.5% of its own vacuous ceiling**.

But both rounds also recorded, almost in passing, the lever that makes the width move. Round 1's
§8.3 priced the *same four SPX marginals* against a **single-period forward-start call** and got a
band **32% of its own midpoint** — against 292% for the four-period cliquet — and §8.2b explained
why: model-free width accumulates **per chain leg**, with the first leg (which starts from a *known*
spot) contributing exactly zero. Crypto round 1's §3.3 K4 saw the same qualitative pattern on BTC.

So the shortest possible chain — one forward-start period, two quoted maturities — is where this
theory has its best shot at a number a desk could use. This round asks that question directly, on
real Deribit data, over real history, and against what the market actually charges:

> **Is a 2-leg BTC forward-start structure genuinely closer to a practically usable price than the
> 4-leg cliquet was — close enough to compete with real bid-ask?**

### 0.1 What is actually new here, stated before any result

Two pieces of this were partly done in crypto round 1, and the increment should not be overstated:

| | round 1 | this round |
|---|---|---|
| a BTC forward-start call bound | §3.3 K4 — but on **leg 3** (68d→124d) at strikes 0.95/1.00/1.05, i.e. neither SPX's leg nor SPX's strike | the **like-for-like leg** (33d→68d, the analogue of SPX's 27d→55d) at the **vol-matched strike**, so the SPX 32% is a real comparison and not a horizon comparison in disguise |
| a 1-leg historical hedge backtest | §7 — but on the **capped/floored** cliquet leg | the **forward-start call**, which is the structure the SPX 32% refers to; round 1's capped/floored leg is run **alongside on the identical dates** so the two are directly comparable and this round's harness is tied to round 1's published figures |
| bound vs. real bid-ask | **not done** | §3 — the question this round exists to answer |
| the calendar-density lever | asserted by SPX round 1 §10(d), **never measured** (its shortest SPX leg was 28 days) | §3.4 — the same structure across real quoted legs of **1 to 35 days**, each against its own quoted spread |
| ETH | marginals + peacock only; no LP (round 1 A11) | §5, full bound + full backtest |
| no-look-ahead | asserted and carefully designed | §6 C5 — checked **mechanically**, by corrupting each date's own future and requiring bit-identical bounds |

Everything else — the Deribit pull, the convention-A conversion, the SVI/Breeden–Litzenberger
extraction, the chain-decomposed LP, the self-similar smile rescaling, the walk-forward panel — is
round 1's, **imported and not re-implemented**. The walk-forward per-date loop was *factored out* of
`run_crypto_hedge.py` into `p19f_shortchain.walk_forward` so that the backtest and the grid-
refinement check run byte-identical code rather than two copies that could drift.

## 1. The payoff, defined precisely

### 1.1 The structure

SPX round 1 §8.3's tightest structure — the one that produced the 32% headline — is a
**single-period forward-start call**:

<pre>
  xi  =  ( S(T_2) / S(T_1)  -  k )^+ ,        k = 0.98,
</pre>

with `T_1 = 2026-09-18` (27 d) and `T_2 = 2026-10-16` (55 d), i.e. exactly **leg 2** of that round's
four-maturity chain. It is a chain cost with a single nonzero leg, so it is inside the class
attempts 6–7 proved the theory handles best, and the chain decomposition prices it with one
two-marginal LP.

This round reproduces that structure on BTC, **unchanged in form**, on the closest available
Deribit maturities.

### 1.2 The two maturities, and why these

| leg | SPX (round 1 §8.3) | BTC (this round) |
|---|---|---|
| `T_1` | 2026-09-18, **27 d** | 2026-09-25, **33 d** |
| `T_2` | 2026-10-16, **55 d** | 2026-10-30, **68 d** |
| leg length | 28 d | **35 d** |

These are crypto round 1's own first two selected maturities (§2.1 there), chosen precisely to
mirror SPX's horizons, so reusing them keeps this round's comparison from being a horizon
comparison in disguise. Both carry **100% live two-sided quotes**; the fitted data
(`results_crypto/shortchain_bound_btc_log.txt`, B0) is

| # | expiry | dte | `T` (yr) | `F` | `D` | ATM iv | quotes used | parity RMS |
|---|---|---|---|---|---|---|---|---|
| 1 | 2026-09-25 | 33 | 0.0903 | 77,412.2 | 0.99585 | 40.07% | 44 | 3.33 bp |
| 2 | 2026-10-30 | 68 | 0.1862 | 77,725.3 | 0.99190 | 40.56% | 51 | 3.02 bp |

with spot **77,106.89** at the 2026-08-23 02:09 UTC pull. Everything is in forward-normalised units
`x_i = S(T_i)/F(T_i)`; `F` and `D` come from crypto round 1's own put–call-parity fit under the
empirically-settled **convention A** (`price_USD = price_BTC × spot`), so no external curve enters.

### 1.3 The strike, and why it cannot simply be 0.98

The ATM total-variance term structure gives a **leg forward vol of 41.02%** over the 35-day leg,
i.e. a leg standard deviation of

<pre>
  sigma_leg(BTC)  =  0.4102 * sqrt(35/365.25)  =  12.70% of notional,
</pre>

against SPX's `0.1391 · √(28/365) = ` **3.85%** — a ratio of **3.296×**. So SPX's `k = 0.98` sits
`z = (0.98−1)/0.0385 = ` **−0.519 leg standard deviations** below the money, whereas on BTC the same
number would be only −0.16 σ — very deep in the money, where a forward-start call is nearly a static
forward and the band would be tight *for the wrong reason*.

The like-for-like strike therefore holds `z` fixed, exactly as crypto round 1 held the cliquet's
cap fixed in vol units (`capVM = 5% × 2.835`):

<pre>
  k_VM  =  1 + z * sigma_leg(BTC)  =  1 - 0.5192 * 0.1270  =  0.9341.
</pre>

**Both are reported throughout** — the vol-matched `k = 0.9341` as the SPX-comparable number, and
the raw `k = 0.98` for readers who want the identical contract — together with a sweep over
`z ∈ [−2, +1]` so that nothing rests on one choice (§2.2).

### 1.4 The historical structure

The walk-forward backtest (§4) is constrained by what history exists: Deribit publishes **DVOL**, a
**30-day** log-contract volatility index, and no historical option chain. So the historical leg is
`[t+30 d, t+60 d]` — round 1's §7 structure, one 30-day forward-start period — rather than
33 d → 68 d. The strike is set **ex ante at each date** by the same rule,

<pre>
  k_t  =  1 + z * sigma_t ,     sigma_t = sqrt( ATM total variance of the DVOL_t-calibrated 30d slice ),
</pre>

with `z = −0.5192` frozen at SPX's own value. `DVOL_t` is the 00:00-UTC **open** of the day-`t`
candle, so `k_t` uses no information the trader would not have. §6 checks that mechanically rather
than asserting it.

## 2. The current-date bound

### 2.1 Grid convergence — read the sweep, never one grid

Round 2's standing warning applies unchanged: a single grid size returns a bound that *looks*
converged and is not, and the error is in the dangerous (too-narrow) direction. The chain-decomposed
LP (`p19b_chain.chain_bound`, imported unchanged; the brute-force path-space LP is never used) at
the vol-matched strike `k = 0.9341`:

| `n` | `sup` | `inf` | width | midpoint | width/mid | Δ`sup` | Δ`inf` |
|---|---|---|---|---|---|---|---|
| 32 | 0.10781524 | 0.07657750 | 0.03123774 | 0.09219637 | 0.339× | — | — |
| 64 | 0.10819400 | 0.07563719 | 0.03255681 | 0.09191559 | 0.354× | +3.79e−04 | −9.40e−04 |
| 128 | 0.10843928 | 0.07540751 | 0.03303177 | 0.09192340 | 0.359× | +2.45e−04 | −2.30e−04 |
| 192 | 0.10858182 | 0.07535428 | 0.03322754 | 0.09196805 | 0.361× | +1.43e−04 | −5.32e−05 |
| 256 | 0.10868654 | 0.07533553 | 0.03335101 | 0.09201103 | 0.362× | +1.05e−04 | −1.87e−05 |
| 320 | 0.10876836 | 0.07531894 | 0.03344942 | 0.09204365 | 0.363× | +8.18e−05 | −1.66e−05 |

Both endpoints are still creeping monotonically outward at the last step, so — exactly as in rounds
1 and 4 — the reported band is marginally **conservative**, i.e. slightly narrower than the true
continuum band. The remaining drift is of order `1e−4` against a width of `3.3e−2`, three orders of
magnitude smaller, so it changes nothing. Note also that the *relative* width `w/mid` is flat to
three decimals from `n = 128` on: the quantity this round is about is converged well before the
endpoints are.

### 2.2 The band across strikes

The strike is swept in **leg-σ units** so the comparison with SPX is a comparison of the same
contract, not of the same number. `BS` is round 1's naive benchmark — Black–Scholes with the leg's
forward vol taken from the **ATM** total-variance term structure — computed here in closed form
(under BS the leg return is independent of `S(T_1)`, so the forward-start call is exactly a Black-76
call on `F_2/F_1`) rather than by Monte Carlo.

| `k` | `z` | `sup` | `inf` | width | midpoint | width/mid | `BS` | width/`BS` |
|---|---|---|---|---|---|---|---|---|
| 0.7460 | −2.000 | 0.26918482 | 0.25919688 | 0.00998794 | 0.26419085 | 0.038× | 0.25837524 | 0.04× |
| 0.8730 | −1.000 | 0.15600909 | 0.13308623 | 0.02292286 | 0.14454766 | 0.159× | 0.13915882 | 0.16× |
| **0.9341** | **−0.519** | **0.10868658** | **0.07533558** | **0.03335100** | **0.09201108** | **0.362×** | 0.09176126 | **0.36×** |
| 0.9365 | −0.500 | 0.10698108 | 0.07316679 | 0.03381429 | 0.09007393 | 0.375× | 0.09008244 | 0.38× |
| 0.9800 | −0.157 | 0.07962039 | 0.03812215 | 0.04149825 | 0.05887127 | 0.705× | 0.06315531 | 0.66× |
| 1.0000 | +0.000 | 0.06924293 | 0.02534962 | 0.04389330 | 0.04729627 | 0.928× | 0.05277632 | 0.83× |
| 1.0635 | +0.500 | 0.04569082 | 0.00482736 | 0.04086346 | 0.02525909 | 1.618× | 0.02788207 | 1.47× |
| 1.1270 | +1.000 | 0.03283300 | 0.00113785 | 0.03169515 | 0.01698542 | 1.866× | 0.01331185 | 2.38× |

(The bold row is the vol-matched, SPX-comparable strike; `k = 0.9800` is SPX's own raw strike, which
on BTC is only `−0.157 σ`. The raw log prints `k = 1.0000` twice — the sweep's strike list contains
it both as `z = 0` and as an explicit at-the-money entry — and the two rows are bit-identical.)

Three readings.

**(i) The absolute width peaks near the money and the relative width does not.** `width` rises from
1.0% of notional at `z = −2` to 4.4% at the money and then falls again, exactly the non-monotone
shape round 1 §8.3 found for the cliquet cap — maximum model-free uncertainty sits where the payoff
is most sensitive to the conditional distribution. But `width/mid` is *monotone increasing* in the
strike, from 0.038× to 1.87×, because the midpoint collapses faster than the width does. **Which of
the two you look at decides whether "at the money" is the best or the worst place to price this
structure model-free, and the relative one is the one a quote lives in.**

**(ii) Using SPX's literal `k = 0.98` on BTC would have roughly doubled the answer** — 0.705× of
midpoint against 0.362× at the vol-matched strike. The strike normalisation of §1.3 is not
cosmetic; it is the difference between reporting that the 2-leg structure is twice as loose on BTC
as on SPX and reporting that it is 12% looser.

**(iii) Deep in the money the band is genuinely tight** — 0.038× of midpoint at `z = −2`, i.e. the
model-free price is pinned to ±2% of itself. That is not a useful product (it is a forward with a
small option attached) but it is the right sanity behaviour: as the payoff degenerates toward
something statically spanned, the band degenerates toward a point, continuously.

**One reading of this table needs stating before anyone treats it as a bug.** At deep strikes the
naive `BS` value falls **outside** the model-free band. That is not an inconsistency: the benchmark
is Black–Scholes calibrated to a *single* ATM vol, so it does **not** reproduce the quoted marginals
and is therefore **not** one of the models the LP takes a sup/inf over. BTC's smile puts 8.3 vol
points of wing premium into the log contract (round 1 §2.2), so every marginal-consistent model
prices a deep-out-of-the-money wing far above an ATM-lognormal — and by put–call parity a deep
*in*-the-money forward-start call is a forward plus exactly that wing. Round 1 §6.2 flagged the same
caveat ("a consistency observation rather than a theorem"); here the caveat actually bites, and the
band excluding the naive estimate is a *correct* statement about the naive estimate.

### 2.3 The three-way comparison — is the 2-leg structure meaningfully tighter?

The question this round was set: does the SPX precedent (a 2-leg band **32%** of its midpoint against
**292%** for the 4-leg cliquet) reproduce on BTC?

| structure | width | midpoint | width / midpoint | width / naive BS |
|---|---|---|---|---|
| SPX 2-leg fwd-start call, `k = 0.98` (round 1 §8.3) | 0.009927 | 0.030799 | **0.322×** | — |
| **BTC 2-leg fwd-start call, vol-matched `k = 0.9341`** | **0.033351** | **0.092011** | **0.362×** | **0.36×** |
| BTC 2-leg fwd-start call, SPX's raw `k = 0.98` | 0.041498 | 0.058871 | 0.705× | 0.66× |
| SPX 4-leg cliquet `±5%` (round 1 §5.3) | 0.079272 | 0.027179 | 2.917× | 9.07× |
| BTC 4-leg cliquet `±14.17%` (crypto round 1 §3.2) | 0.232150 | 0.004145 | 56.0×\* | 30.0× |

\* *near-zero midpoint; see the note at the end of §3.3 — the `width / naive BS` column is the
honest one for the cliquets.*

> **Yes, and by about the amount SPX predicted.** On BTC the 2-leg band is **0.362×** its own
> midpoint against SPX's **0.322×** for the same contract in leg-σ units — 12% looser, on a market
> with 3.3× the volatility, 30× fewer contracts and 5–30× looser parity. Against the naive
> Black–Scholes point estimate the improvement is the headline one: **0.36×** for the 2-leg
> structure against **30.0×** for the BTC 4-leg cliquet and **9.07×** for the SPX one — an **83×**
> reduction in relative model-free uncertainty from removing three chain legs.

*(the 1-leg capped/floored row, for continuity with round 1 §7, is in §2.5)*

### 2.4 The normalisation that makes SPX and BTC comparable

Crypto round 1's central methodological finding was that the informativeness of a model-free band is
governed almost entirely by **the ratio of the payoff's own scale to the underlying's volatility**,
and hardly at all by market structure. For a *cliquet* the natural normalisation is the vacuous
ceiling `8·cap`. A forward-start call has no such ceiling — it is unbounded above — so the analogous
normalisation is the **leg's own standard deviation**: how many `σ_leg` wide is the model-free band?

| | `σ_leg` | band width | width / `σ_leg` | width / midpoint |
|---|---|---|---|---|
| **SPX** 2-leg fwd-start, `k = 0.98` (`z = −0.519`) | 3.853% | 0.009927 | **0.2577** | 0.3223× |
| **BTC** 2-leg fwd-start, `k = 0.9341` (same `z`) | 12.699% | 0.033351 | **0.2626** | 0.3624× |
| ratio BTC / SPX | 3.296× | 3.360× | **1.019×** | 1.125× |

> **Measured in the only units that make the two contracts the same contract, the BTC model-free
> band is within 2% of the SPX one.** Crypto round 1 reached exactly this conclusion for the 4-leg
> cliquet using the vacuous-ceiling normalisation (20.5% BTC vs 19.8% SPX, a 4% difference). The
> present round reaches it for a completely different payoff, with a completely different
> normalisation, on a different leg — and lands 2% apart. Whatever governs the informativeness of a
> model-free band, it is **not** the market: it is the ratio of the payoff's scale to the
> underlying's volatility, and it transfers across a 30× difference in chain size, a 3.3× difference
> in volatility, and two entirely different product types.

### 2.5 The 1-leg capped/floored cliquet, for continuity with round 1 §7

Crypto round 1's historical hedge backtest priced a **one-leg** capped-and-floored cliquet at cap
`±14.17%`, and reported a mean historical band width of **6.389% of notional** at `n = 96` on
approximated marginals. Pricing the same product on the *current, real* chain over the same leg
gives a directly comparable number and ties this round's machinery to round 1's published figures.

| | `sup` | `inf` | width | % of its vacuous ceiling `2·cap` |
|---|---|---|---|---|
| BTC, current chain, `n = 256` | +0.02508582 | −0.02368698 | **0.04877279** (4.877% of notional) | **17.21%** |
| ETH, current chain, `n = 256` | +0.03360798 | −0.04028832 | 0.07389630 (7.390%) | 26.07% |
| BTC, round 1 §7.4 historical mean, `n = 96`, approximated marginals | +0.030278 | −0.033610 | 0.063888 (6.389%) | 22.54% |

The current-chain BTC number (4.88%) is 24% tighter than round 1's five-year historical mean (6.39%)
— unsurprising, since August 2026's DVOL of ~40 sits in the lowest quintile of the 2021–26 sample
(§4.3), and §4.3's regression says the width is almost a linear function of DVOL. Feeding the
current DVOL into that regression gives `0.004014 + 0.058138 × 0.40 = 0.0273` for the *forward-start*
band against §2's directly computed `0.0334` at 35 days versus the regression's 30-day leg — the two
are the same size, which is as much agreement as a 30-vs-35-day horizon difference allows.

**Ordering, on the current BTC chain, all against the same median quoted spread of 0.100% of spot:**

| structure | band width | ÷ quoted spread |
|---|---|---|
| **2-leg forward-start call (vol-matched)** | **3.335%** | **33.4×** |
| 1-leg capped/floored `±14.17%` | 4.877% | 48.8× |
| 4-leg cliquet `±14.17%` (crypto round 1) | 23.215% | 232.1× |

So the payoff ordering is monotone and the gaps are large: going from four cliquet legs to one buys
**4.8×**, and swapping the capped/floored payoff for a forward-start call at comparable moneyness
buys a further **1.5×**.

## 3. The comparison that this round exists to make: bound width vs. real bid–ask

### 3.1 Why this comparison, and what it can and cannot say

Rounds 1–4 all ended on some version of "too wide to trade", and all of them settled that by
comparing the band against a *remembered* dealer spread ("a dealer would quote this inside 50 bp").
That is a plausible number and it is not in the data. This round replaces it with a measurement.

Two comparisons are made, both from the same real quote file, both dimensionally clean:

* **absolute** — the band width, as a fraction of the underlying's notional, against the quoted
  bid–ask of the listed options at the *same maturity*, also as a fraction of spot. Both are
  fractions of the same underlying, so they compare without a units fudge.
* **relative** — the band width divided by the structure's own midpoint, against the market's own
  quoted **relative** spread `(ask−bid)/mid`. This is the sharper of the two: it asks *"to trade the
  nearest listed instrument the market charges X% of the premium; the theory says the price of this
  structure is unknown to within Y% of its premium"*, and `Y/X` is the number that decides whether
  a model-free bound could ever be a quote rather than a risk limit.

**The honest limitation, stated before the numbers** (and repeated in §7 A2): a vanilla's bid–ask is
*not* what a desk would charge for a forward-start call. Exotics quote wider — how much wider is not
observable in any free data. So both ratios are **lower bounds** on the spread the structure would
actually face, which is the conservative direction for the theory: a band that loses against a
vanilla spread loses by less than it would against a real exotic quote, and a band that wins against
a vanilla spread wins outright.

### 3.2 What the market actually charges

The real 2026-10-30 BTC chain, over the 23 OTM quotes with `κ = K/F ∈ [0.85, 1.15]`
(`shortchain_bound_btc_log.txt`, B4):

| | value |
|---|---|
| median quoted spread | **0.1000% of spot** (min 0.1000%, max 0.1500%) |
| median relative spread `(ask−bid)/mid` | **2.53% of premium** |
| nearest-ATM quote `K = 78,000 C`, `κ = 1.0035` | bid 5,204.7 / ask 5,281.8 |
| … its spread | 0.1000% of spot |
| … its premium | 6.80% of spot |
| … its relative spread | **1.5% of premium** |

For scale: Deribit's option tick is 0.0001 BTC ≈ \$7.71 at this spot, so a 0.1%-of-spot spread is
about **ten ticks** — a genuinely wide market by listed-equity-index standards (SPX's median
relative spread three months out was 0.70%, round 1 §1.2) and a genuinely tight one by crypto
standards.

### 3.3 The comparison

| | band width (% of notional) | ÷ median quoted spread |
|---|---|---|
| **BTC 2-leg forward-start call, vol-matched** | **3.335%** | **33.4×** |
| BTC 1-leg capped/floored `±14.17%` (round 1 §7 product, current chain) | 4.877% | **48.8×** |
| BTC 4-leg cliquet `±14.17%` (crypto round 1 §3.2) | 23.215% | **232×** |
| BTC 2-leg forward-start, **historical mean** over 275 dates (§4.2) | 3.977% | 39.8×\*\* |

\*\* *against **today's** spread — there is no historical bid–ask (§7 A3).*

and in the sharper, relative form:

| | width / own midpoint | ÷ market's own relative spread (2.53%) |
|---|---|---|
| **BTC 2-leg forward-start call, vol-matched** | **0.362** | **14.3×** |
| SPX 2-leg forward-start call (round 1 §8.3) | 0.322 | — (SPX spreads not in this pipeline) |
| BTC 4-leg cliquet | 56.0 *(near-zero midpoint — see below)* | — |

> ### The answer to the question this round exists to ask
>
> **The 2-leg structure is roughly seven times closer to tradeable than the 4-leg cliquet, and it is
> still off by more than an order of magnitude.** The model-free band on the vol-matched
> forward-start call is **33× the quoted bid–ask of a listed option at the same maturity**, and
> **14× the market's own relative spread**. Against the 4-leg cliquet's **232×**, that is a real,
> large, structural improvement — and it does not reach the target. A price that is "known to within
> 14 market spreads" is not a quote.
>
> Both numbers are **lower bounds** on the gap (§3.1): a desk would quote a forward-start call wider
> than it quotes a listed vanilla, so the true multiple against a real exotic quote is smaller than
> 14× — but the honest statement is that nobody knows by how much, because no free data prices a
> crypto forward-start call.
>
> The one thing that *did* become usable is the comparison with the naive model: the band is now
> **0.36× the naive Black–Scholes point estimate it brackets**, against **9.07×** for the SPX 4-leg
> cliquet and **30.0×** for the BTC one. As a *model-risk* statement — "the ATM-vol price could be
> wrong by ±18% of itself and still be consistent with every quoted option" — this is a number a
> risk desk could act on. As a *price*, it is not.

*(The `width / midpoint = 56.0` entry for the 4-leg cliquet is arithmetically correct and
economically meaningless: a symmetric capped-and-floored cliquet has a midpoint near zero
(`+0.41%`), so the ratio measures the midpoint's proximity to zero rather than the band's width.
This is why §2.4 normalises by `σ_leg` for calls and round 1 normalised by the vacuous ceiling for
cliquets, and why the absolute row above is the honest one for the cliquet comparison.)*

### 3.4 The one lever that could close the gap, tested rather than asserted

SPX round 1 §10(d) closed with a claim it never measured:

> *"The lever is not resolution, not the smoother, and not a better LP — **it is quoting density
> along the calendar**. A payoff whose monitoring dates are one liquid expiry apart is close to
> model-free priceable; one that steps across a quarter is not."*

That was an inference from a leg-attribution table. Round 1's four SPX maturities were 27 / 55 / 118
/ 209 days apart and nothing shorter was ever priced, so the claim was never tested at the short end.

**Deribit quotes daily BTC expiries, so it can be.** `run_shortchain_calendar.py` runs the identical
forward-start structure, at the identical moneyness in leg-σ units, across real quoted maturity
pairs whose leg length runs from **one day to thirty-five**, and puts each band next to *that pair's
own* real quoted bid–ask. The two effects pull opposite ways and only the quotes can settle which
wins:

* the **band** should shrink like `√(leg length)` — it is proportional to `σ_leg` at fixed
  moneyness-in-σ;
* the **quoted spread** should *not* shrink the same way — short-dated options are cheap, so their
  spreads are tight in absolute terms (0.040% of spot at 1–5 days against 0.100% at 68 days) and
  much *wider* in relative terms (11–19% of premium against 2.53%).

Six real quoted pairs, `n = 192` (`shortchain_calendar_btc_log.txt`, E1–E2):

| `T_1` → `T_2` | leg d | `σ_leg` | band width | width/mid | **width/`σ_leg`** | mkt spread | mkt rel. spread | **band ÷ spread** | **(w/mid) ÷ rel** |
|---|---|---|---|---|---|---|---|---|---|
| 2026-08-24 → 08-25 | 1 | 2.44% | 0.684% | 0.397 | **0.281** | 0.0400% | 12.92% | **17.1×** | **3.1×** |
| 2026-08-25 → 08-26 | 1 | 2.28% | 0.671% | 0.424 | **0.294** | 0.0500% | 13.33% | **13.4×** | **3.2×** |
| 2026-08-26 → 08-28 | 2 | 3.19% | 0.958% | 0.435 | **0.300** | 0.0400% | 11.32% | 23.9× | 3.8× |
| 2026-09-04 → 09-11 | 7 | 5.43% | 1.627% | 0.429 | **0.300** | 0.1000% | 8.70% | 16.3× | 4.9× |
| 2026-09-11 → 09-25 | 14 | 7.68% | 2.209% | 0.400 | **0.288** | 0.1000% | 4.44% | 22.1× | 9.0× |
| 2026-09-25 → 10-30 | 35 | 12.70% | 3.323% | 0.361 | **0.262** | 0.1000% | 2.53% | 33.2× | 14.3× |

**E3, the cross-check that this table is not measuring the fitter:** the last row's band computed
with the sweep's coarse multistart is `3.3228%` of notional / `w/mid = 0.3613`, against §2's
full-144-start fit at `n = 256` giving `3.3351%` / `0.3624` — agreement to **0.37% on the width and
0.30% on the relative width**. The coarse fitter is not driving anything here.

**(i) `width/σ_leg` is constant across a 35× range of leg length**, 0.262 to 0.300, on top of §2.4's
constancy across three markets and §4.3's constancy across a 3.7× range of volatility. Three
independent axes, one number.

**(ii) In absolute terms the lever is worth about 2×, and it is not even monotone.** `band ÷ quoted
spread` runs 33.2× at 35 days down to 13.4–17.1× at one day — a real improvement, and a factor of
two, not a factor of thirty. It is non-monotone (23.9× at 2 days, 16.3× at 7) because Deribit's
quoted spread is not a smooth function of maturity: it sits at 0.040–0.050% of spot out to five days
and steps to 0.100% from twelve days on. The band shrinks like `√T`; the spread schedule is a step
function; the ratio is the quotient of the two and inherits the step.

**(iii) In relative terms the lever looks much better — and that reading is misleading, which is the
most important sentence in this section.** `(width/mid) ÷ (market relative spread)` falls from
**14.3× to 3.1×**, a 4.6× improvement that would suggest the short end is nearly there. But read the
`width/mid` column: it does **not** fall — it *rises*, from 0.361 at 35 days to 0.397–0.435 at one
day. **The entire relative-terms improvement comes from the market's own relative spread widening
(2.53% → 12.92%), not from the model-free band tightening.** Short-dated crypto options are cheap,
so their spreads are a large fraction of their premium; comparing a model-free band against a
sloppier benchmark is not the same as the band getting better.

> ### What the calendar-density lever is actually worth
>
> **SPX round 1's conjecture is confirmed in direction and refuted in magnitude.** Quoting density
> along the calendar *is* the lever — the band does shrink like `√(leg length)`, exactly as the
> `σ_leg` normalisation predicts, and going from a 35-day leg to a 1-day leg on the densest option
> calendar that exists in crypto shrinks the model-free band from 3.3% of notional to **0.68%**.
>
> But round 1's "*close to model-free priceable*" does not survive the measurement. At the shortest
> leg quotable anywhere — one day, on daily expiries — the band is still **13–17× the quoted bid–ask
> of a listed option at that maturity**, and the honest relative comparison shows the band itself
> getting *relatively wider*, not narrower. **There is no leg short enough on any real calendar to
> make this structure quotable**, because the band falls like `√T` while the market's absolute spread
> falls slower and then stops falling altogether at the tick.

## 4. The walk-forward historical backtest

### 4.1 What is real and what is approximated — round 1's itemised list, unchanged

**275 weekly dates, 2021-03-24 → 2026-06-24.** At each date `t`, the 2-leg forward-start call on
`[W, E] = [t+30 d, t+60 d]` is priced with the LP, hedged with the LP's own dual, and then evaluated
on what actually happened. Round 1's §7 capped-and-floored leg (cap `±14.17%`) is run **on the
identical dates, in the same loop, off the same marginals**, so the two structures differ in nothing
but the payoff.

| input | status |
|---|---|
| `DVOL_t` — the 30-day log-contract volatility level | **REAL** (Deribit's published index, 00:00-UTC open) |
| `S_t`, `S_{t+30}`, `S_{t+60}` | **REAL** (Deribit index, from the funding archive) |
| the forwards `F_{t,t+30}`, `F_{t,t+60}` | **REAL** carry (perpetual funding observed *at* `t`, ex ante) |
| the strike `k_t` | **REAL and ex ante** — a function of `DVOL_t` alone |
| the realised payoff `ξ_t` | **REAL** — a function of the real path only |
| the *shape* of the historical smile | **APPROXIMATED**: the real 2026-08-23 33-day BTC SVI fit, self-similarly rescaled until its own log-contract vol equals the real `DVOL_t`. Level real at every date, standardised shape frozen at one date. |
| the *term structure* | **APPROXIMATED**: flat forward vol (60-day total variance = 2× the 30-day) |

The consequence is round 1's and is respected here: the hedge's **cost** inherits the approximation;
the hedge's **payoff on the realised path** does not.

### 4.1b The harness reproduces round 1 exactly — a check worth having

Before any new number: because `walk_forward` was *refactored* out of round 1's
`run_crypto_hedge.py`, the capped/floored leg it computes on the identical 275 dates must reproduce
round 1 §7's published figures. It does, to every digit round 1 printed:

| | round 1 §7 published | this round's refactored harness |
|---|---|---|
| dates | 275 | **275** |
| mean band width | 0.063888 | **0.063888** |
| mean model-free `sup` | +0.030278 | **+0.030278** |
| mean model-free `inf` | −0.033610 | **−0.033610** |
| mean realised payoff | +0.003644 | **+0.003644** |
| mean superhedge slack | +0.038234 | **+0.038234** |
| continuum violations at `n = 96` | 13/275 | **13/275** |
| `sup` / realised mean payoff | 8.31× | **8.31×** |

So every difference reported below is a difference of **payoff**, not of pipeline.

### 4.2 The historical distribution of the band

275 weekly dates, 2021-03-24 → 2026-06-24, `n = 96`
(`shortchain_backtest_btc_log.txt`, D2):

| | mean | sd | min | p25 | p75 | max |
|---|---|---|---|---|---|---|
| band **width** | **0.039770** | 0.010923 | 0.021557 | 0.031631 | 0.048211 | 0.076625 |
| `sup` | 0.128501 | 0.036020 | 0.073832 | 0.100524 | 0.152840 | 0.255120 |
| `inf` | 0.088731 | 0.026080 | 0.049511 | 0.069171 | 0.104631 | 0.184485 |
| **width / \|mid\|** | **0.368883** | 0.037990 | 0.213987 | 0.353902 | 0.388558 | 0.673676 |
| realised payoff | 0.118822 | 0.137138 | 0.000000 | 0.000000 | 0.177053 | 0.669061 |

The historical mean relative width, **0.3689**, sits within **2%** of the current-chain value
computed independently from live quotes in §2 (**0.3624** at `n = 256`, **0.3593** at `n = 96`). Two
completely different marginal constructions — a live SVI fit to today's chain, and 275 DVOL-
calibrated rescalings of a frozen shape across five years — land on the same relative band width.
That is the strongest internal-consistency check in this round, and it was not designed as one.

### 4.3 Does the band tighten in low-vol regimes? Yes — and the *relative* band does not move at all

| DVOL quintile | n | mean width | mean width/\|mid\| | mean `sup` | mean `inf` |
|---|---|---|---|---|---|
| 34.6 – 44.9 | 55 | **0.026714** | **0.364** | 0.086932 | 0.060218 |
| 44.9 – 53.6 | 55 | 0.033200 | 0.379 | 0.104588 | 0.071387 |
| 53.6 – 60.8 | 55 | 0.037142 | 0.362 | 0.122113 | 0.084971 |
| 60.8 – 80.0 | 55 | 0.045108 | 0.377 | 0.143269 | 0.098161 |
| 80.0 – 129.1 | 55 | **0.056685** | **0.363** | 0.185603 | 0.128918 |

`OLS: width = 0.004014 + 0.058138 · (DVOL/100)`, **R² = 0.9799**, `corr(width, DVOL) = +0.9899`.

> **The absolute band is almost a deterministic linear function of the implied-vol level** — it
> doubles from the lowest to the highest DVOL quintile and 98% of its five-year variance is explained
> by DVOL alone. **The relative band is flat**: `width/|mid|` is 0.364 / 0.379 / 0.362 / 0.377 /
> 0.363 across quintiles, a ±2% wobble with no trend, over a DVOL range of 34.6 to 129.1.
>
> This is §2.4's cross-market result appearing again along a completely different axis. Across three
> markets at one instant, and across a 3.7× range of implied volatility on one market over five
> years, the model-free band of this structure is **the same fraction of its own price**. The
> vol-scaling is not a coincidence of the 2026-08-23 snapshot; it is how the object behaves.
>
> The practical corollary is unwelcome: **you cannot wait for a calm market to make the bound
> usable.** Quiet regimes shrink the band and the price in exactly the same proportion.

### 4.4 The measure-free check

A pathwise superhedge dominates under **every** measure, so `E^P[ξ] ≤ cost` for the physical measure
too, and the historical average realised payoff **must** lie inside the average model-free band.
This is the one prediction in the whole backtest that the P/Q wedge (crypto round 1 §4.2) cannot
excuse, and the one that could genuinely have failed.

| | forward-start call (this round) | capped/floored leg (round 1's product) |
|---|---|---|
| mean model-free **upper** bound | +0.128501 | +0.030278 |
| mean **realised** payoff | **+0.118822** (NW se 0.016111) | +0.003644 (NW se 0.011876) |
| mean model-free **lower** bound | +0.088731 | −0.033610 |
| inside the band? | **yes** | yes |
| distance from `sup` | **0.60 σ** | 2.24 σ |
| distance from `inf` | 1.87 σ | 3.14 σ |
| `sup` / realised mean payoff | **1.08×** | 8.31× |

> **The prediction holds — and this time it was a real test.** Round 1 was careful to say that its
> own version was "not a strong test — a band 8.3× the realised mean is not hard to land inside".
> The forward-start structure removes that excuse: its upper bound is **1.08×** the realised mean
> payoff, and the realised mean sits **0.60 standard errors** below it. A five-year realised average
> that came in 10% higher would have breached a bound that a pathwise argument says can never be
> breached under *any* measure.
>
> It did not. **This is the sharpest confrontation between attempts 1–7 and realised market data
> anywhere in this five-round thread, and the theory survives it.** It is also, honestly, close
> enough that a different five years could plausibly have looked different: `0.60 σ` is not
> comfortable, and the right reading is "consistent with the theorem, and no longer trivially so",
> not "confirmed with room to spare".

Date-by-date, `ξ_t ≤ sup_t` on 176/275 and `ξ_t ≥ inf_t` on 134/275. **These counts are not a
prediction of anything** — the bounds constrain an *expectation*, and only the superhedge is
pathwise — and are reported only to forestall the misreading, exactly as round 1 did.

### 4.5 The hedge on the realised path — and a clean asymmetry the convexity explains

| | forward-start call | capped/floored leg |
|---|---|---|
| LP dual consistency, `max\|cost − value\|` | 2.50e−16 | 4.65e−16 |
| node-level **super**hedge domination, worst | −8.34e−09 | −1.33e−14 |
| node-level **sub**-hedge domination, worst | −1.35e−12 | −3.62e−14 |
| realised `(X_W, X_E)` outside the grid | 0/275 | 0/275 |
| continuum **super**hedge violations | **3/275** (worst −0.000082) | 13/275 (worst −0.081) |
| continuum **sub**-hedge violations | **110/275** | 6/275 |
| mean superhedge slack | +0.017535 | +0.038234 |
| … as a fraction of the mean band width | **0.441** | 0.598 |

Three things, and the middle one is the interesting one.

**(i) The superhedge behaves better than the cliquet's, as §6 C6 predicts.** 3 continuum violations
instead of 13, and the worst is `−8.2e−5` against `−8.1e−2` — a thousand times smaller. Convexity is
doing exactly what it should: a linear interpolant of a function that dominates a convex payoff at
the nodes still dominates it between them.

**(ii) The *sub*-hedge is dramatically worse — 110/275 — and this is not a defect, it is the same
theorem read backwards.** For a convex `f`, linear interpolation *over*-states `f` between nodes.
That is what protects the superhedge, and it is exactly what breaks the sub-hedge: a dual `H ≤ f` at
the nodes gives `interp(H) ≤ interp(f)`, but the sub-hedge needs `interp(H) ≤ f`, and `f ≤ interp(f)`
points the wrong way. Round 1's cliquet, whose payoff has a concave region, shows the mirror image
(6 sub-hedge violations against 13 superhedge ones).

> **The reusable rule, which neither round found on its own:** the safe continuum extension of a
> discrete MOT dual depends on the payoff's curvature and on *which side of the band* you are
> extending. For a convex payoff, interpolate the **super**hedge and refine the grid before trusting
> the **sub**-hedge; for a payoff with a concave region, the reverse. Round 1's "`n = 96` is enough
> to price this structure and not enough to hedge it" survives, with the sharper statement that
> *which* hedge it is not enough for is determined by the sign of the second derivative.

**(iii) Robustness is cheaper here, but not cheap.** The superhedge leaves **1.75% of notional per
30-day leg** of slack on real paths — 44% of the band's own width, against the cliquet's 60% — so a
desk selling at the model-free upper bound and running the theory's hedge would still have banked
1.75% of notional per leg on average over five years. That is the price of a guarantee that holds on
every path, and it is smaller than round 1's but the same order.

One honest wrinkle: the node-level superhedge slack for the forward-start call is `−8.3e−09`, not
`−1e−14`. That is the LP solver's own tolerance meeting a payoff whose dual has a dynamic range of
`Δ ∈ [0, +72]` (§6 C1), not a domination failure — but it is four orders of magnitude looser than
round 1's and is recorded rather than rounded away.

### 4.6 How much of §4.4 is the frozen smile shape? — the caveat that had to be measured

§4.4's margin is `(mean sup − mean payoff)/mean sup = (0.128501 − 0.118822)/0.128501 = ` **7.5%**.
Crypto round 1's H5 measured the frozen-shape approximation as worth **7.2%** on the upper endpoint
of *its* product. Those are the same size, so the sharpness of the test cannot be asserted — a
different smile shape could plausibly move the bound by more than the margin and put the realised
mean outside it. `run_shortchain_shape.py` is round 1's H5 for this payoff: the same walk-forward
with the standardised shape taken from two *other* real slices of the same chain (124-day and
215-day, visibly different SVI parameters), everything else identical, at `STEP = 28` including a
re-run base row so the three are strictly comparable.

| shape source | dte | ATM iv | its own log-contract vol | mean `sup` | mean `inf` | mean width | mean payoff | σ below `sup` |
|---|---|---|---|---|---|---|---|---|
| 2026-09-25 (base) | 33 | 40.07% | 48.36% | 0.129347 | 0.089143 | 0.040204 | 0.120384 | **0.60** |
| 2026-12-25 | 124 | 41.84% | 100.16% | 0.129617 | 0.089603 | 0.040015 | 0.120411 | 0.62 |
| 2027-03-26 | 215 | 42.23% | 129.94% | 0.132814 | 0.091934 | 0.040881 | 0.122020 | 0.72 |

| | value |
|---|---|
| spread of the mean upper bound across three real smile shapes | **2.68% of the base value** |
| the §4.4 margin `(sup − payoff)/sup` on this sample | **6.93%** |
| realised mean inside the band under **all** shapes | **True** |
| smallest margin across the three shapes | **0.60 σ** |

> **The caveat does not bite, and that itself is a finding.** Round 1 measured the frozen-shape
> approximation at **7.2%** on the upper endpoint of its capped/floored cliquet. For the
> forward-start call it is **2.68%** — less than half — while the margin that had to survive it is
> **6.93%**. The realised mean stays inside the band under all three real smile shapes, and the
> tightest of the three margins is the base case's own `0.60 σ`; the *other* two shapes are looser,
> not tighter. **§4.4's result is not an artefact of the frozen shape.**
>
> The reason the forward-start call is less shape-sensitive is worth stating, because it is the same
> mechanism as everything else in this note: at a vol-matched strike the structure's value is
> dominated by the *level* of the smile, which the DVOL calibration makes **real** at every date;
> the capped/floored cliquet's value depends on the distribution's shape inside the cap region,
> which the calibration does not pin down. The payoff that is cheapest to bound is also the payoff
> whose bound is least hostage to the round's main approximation.

*(Note: the run is at `STEP = 28`, not §4's weekly step — see §7 A7d. Its base row reproduces §4.4's
`0.60 σ` on its own smaller sample, which is what makes the three rows comparable to each other.)*

## 5. ETH — the same structure on a second crypto chain

Crypto round 1 pulled ETH's chain and its DVOL history, ran the marginal extraction and the peacock
check on both, and then stopped: its A11 records "**No ETH bound** — the LP was not run; it would be
a fifth column of §3's table with no new structure." That was a defensible scoping call for a
4-leg cliquet. It is not defensible here, because the whole question of this round is whether a
*number* is small enough to be useful, and one asset is one data point.

ETH is therefore run end to end: the same two maturities (Deribit's ETH calendar carries the same
expiry dates), the same vol-matched-strike rule computed from **ETH's own** forward vol, the same
LP, and the same walk-forward off **ETH's own** DVOL and index/carry history — at a biweekly step
(138 dates rather than BTC's 275 weekly), purely on runtime and flagged in §7 A7d.

### 5.1 The ETH structure

| # | expiry | dte | `T` (yr) | `F` | `D` | ATM iv | quotes used | parity RMS |
|---|---|---|---|---|---|---|---|---|
| 1 | 2026-09-25 | 33 | 0.0903 | 2,425.8 | 0.99777 | 54.00% | 36 | 2.82 bp |
| 2 | 2026-10-30 | 68 | 0.1862 | 2,432.1 | 0.99485 | 54.10% | 38 | 4.09 bp |

spot **2,420.32**. Leg forward vol **54.20%**, `σ_leg = ` **16.78%** of notional — `4.355×` SPX's
and `1.32×` BTC's — so the vol-matched strike at the same `z = −0.5192` is **`k_VM = 0.9129`**.

### 5.2 The ETH band, and the three-market normalisation

Grid convergence at the vol-matched strike (`shortchain_bound_eth_log.txt`, B1):

| `n` | `sup` | `inf` | width | midpoint | width/mid |
|---|---|---|---|---|---|
| 32 | 0.13864069 | 0.09746965 | 0.04117104 | 0.11805517 | 0.349× |
| 64 | 0.13900585 | 0.09622497 | 0.04278088 | 0.11761541 | 0.364× |
| 128 | 0.13920833 | 0.09598149 | 0.04322684 | 0.11759491 | 0.368× |
| 192 | 0.13930115 | 0.09590872 | 0.04339243 | 0.11760493 | 0.369× |
| **256** | **0.13936489** | **0.09589315** | **0.04347174** | **0.11762902** | **0.370×** |
| 320 | 0.13940773 | 0.09587156 | 0.04353617 | 0.11763965 | 0.370× |

and the comparison that matters, at `n = 256` on all three markets:

| | `σ_leg` | band width | **width / `σ_leg`** | width / midpoint |
|---|---|---|---|---|
| **SPX** (round 1 §8.3) | 3.853% | 0.009927 | **0.2577** | 0.322× |
| **BTC** (§2) | 12.699% | 0.033351 | **0.2626** | 0.362× |
| **ETH** (here) | 16.781% | 0.043472 | **0.2586** | 0.370× |
| spread across the three | 4.36× | 4.38× | **±1.0%** | ±7% |

> **Three markets, volatilities spanning 4.4×, chain sizes spanning 30×, and the model-free band of
> the identical contract is the same width to within 1% once measured in the leg's own standard
> deviations.** ETH sits *between* SPX and BTC on the `σ_leg` normalisation despite being the most
> volatile of the three. Whatever else is uncertain in this thread, the claim that the
> informativeness of a model-free band is a property of the payoff and not of the market now has
> three independent confirmations on real quotes, two of them out of sample relative to where the
> claim was made.

### 5.3 ETH's own practical comparison

The 2026-10-30 ETH chain, over the 14 OTM quotes with `κ ∈ [0.85, 1.15]`
(`shortchain_bound_eth_log.txt` B4, `shortchain_practical_eth_log.txt`):

| | ETH | BTC (§3) |
|---|---|---|
| median quoted spread | 0.1250% of spot | 0.1000% |
| median relative spread | **2.03% of premium** | 2.53% |
| ATM quote | `K = 2,450 C`, bid 215.4 / ask 219.0, premium 8.98% of spot | `K = 78,000 C`, premium 6.80% |
| model-free 2-leg band | **4.3472% of notional** | 3.3351% |
| **band ÷ median quoted spread** | **34.8×** | **33.4×** |
| **(width/mid) ÷ median relative spread** | **18.2×** | **14.3×** |
| 1-leg capped/floored `±14.17%` band | 7.390% (26.07% of its ceiling) | *(§2.5)* |
| … ÷ median quoted spread | 59.1× | *(§2.5)* |
| 4-leg cliquet ÷ median quoted spread (BTC's number, no ETH 4-leg exists) | 185.7× | 232× |

> **ETH says the same thing BTC says, slightly louder.** The 2-leg band is **34.8×** ETH's quoted
> vanilla spread and **18.2×** its own relative spread, against BTC's 33.4× and 14.3×. ETH's chain
> quotes a *tighter* relative market (2.03% against BTC's 2.53%) on a *more* volatile underlying, so
> the relative multiple is 27% worse there. Neither is close to one.
>
> The 4-leg reference row is BTC's — crypto round 1 A11 records that **no ETH 4-leg cliquet bound
> was ever computed**, and this round did not compute one either. The comparison in that row is
> therefore against a different asset's product and is marked as such.

### 5.4 The ETH walk-forward backtest

138 biweekly dates, 2021-03-24 → 2026-06-24, `n = 96` (§7 A7d explains the biweekly step):

| | ETH | BTC (§4) |
|---|---|---|
| dates | 138 | 275 |
| mean band width | 0.048887 | 0.039770 |
| mean **width / \|mid\|** | **0.369620** | 0.368883 |
| … against the **live-chain** value | **0.370** (§5.2) | 0.362 (§2.3) |
| `corr(width, DVOL)` | +0.9913 (`R² = 0.983`) | +0.9899 (`R² = 0.980`) |
| width/\|mid\| across DVOL quintiles | 0.368 / 0.370 / 0.378 / 0.364 / 0.367 | 0.364 / 0.379 / 0.362 / 0.377 / 0.363 |
| mean model-free `sup` | +0.157562 | +0.128501 |
| mean **realised payoff** | **+0.152684** (NW se 0.019324) | +0.118822 |
| mean model-free `inf` | +0.108675 | +0.088731 |
| inside the band? | **yes, 0.25 σ below `sup`** | yes, 0.60 σ |
| `sup` / realised mean | **1.03×** | 1.08× |
| continuum superhedge violations | 2/138 | 3/275 |
| continuum **sub**-hedge violations | 53/138 | 110/275 |
| mean slack ÷ mean band width | 0.478 | 0.441 |

> **ETH reproduces every structural finding and makes the measure-free test even sharper.** Its
> historical mean relative width `0.3696` agrees with its own live-chain value `0.370` to **0.1%**
> (BTC: 2%), through two completely different marginal constructions. Its band is a near-deterministic
> function of DVOL with the relative width flat across a 4.3× vol range. Its superhedge extends
> safely to the continuum (2/138) and its sub-hedge does not (53/138), the same curvature asymmetry.
>
> And its upper bound is **1.03×** the realised mean payoff, with the five-year average sitting
> **0.25 σ** below it. **On two assets independently, the sharpest version of the theory's one
> falsifiable prediction holds — and on ETH it holds by a quarter of a standard error.** That is a
> genuine pass and a genuinely narrow one; the right reading is that the prediction is now being
> tested rather than waved through, not that it has been confirmed with margin.
>
> The capped/floored control on ETH's own dates sits at 3.33 σ / 3.87 σ, i.e. exactly as slack as
> round 1's BTC version — confirming that the sharpening comes from the payoff, not from ETH.

*(the `1087×` and `2754×` relative entries printed for the cliquets in
`shortchain_practical_eth_log.txt` P2 are the near-zero-midpoint artefact of §3.3 and should be
ignored; the absolute rows are the meaningful ones for those products.)*

## 6. Sanity checks

`run_shortchain_checks.py` → `results_crypto/shortchain_checks_btc_log.txt`. Six checks, of which
two (C3, C5) are new to this round and four are rounds 1–4's, repeated because a new payoff on a new
leg is a new opportunity for the machinery to be wrong.

**C1 — LP duality gap and pathwise domination.** The chain-decomposed primal against the cost of
the semi-static hedge read off the LP's *own dual*, with the domination inequality recomputed from
scratch at every grid node rather than read off the objective.

| | `sup` side | `inf` side |
|---|---|---|
| chain-decomposed primal | 0.108686538895 | 0.075335528886 |
| cost of the semi-static hedge read off the dual | 0.108686538895 | 0.075335528886 |
| `\|primal − dual\|` | **2.78e−17** | **1.39e−17** |
| node-level domination, worst over all 256×256 nodes | **−1.72e−15** | −1.89e−14 |

Attempt 2's pathwise semi-static superhedging duality, confirmed to machine precision on a payoff
and a leg it has not previously met. **PASS.**

**One thing in C1 is a genuine deployment warning and is not a pass.** The dynamic leg runs over
`Δ ∈ [0, +71.98]` units of the forward, with 255 of 256 nodes carrying a nonzero position — against
`Δ ∈ [−1.47, +2.60]` for SPX round 1's cliquet (§7 there). The reason is structural, not numerical:
a forward-start call's payoff depends on `1/S(T_1)`, so at the low end of the `X_1` grid a small
move in `X_2` is enormously levered, and the superhedge has to carry that. The extreme values sit at
nodes with essentially no mass, but **anyone deploying this hedge would be running a position that
is unbounded as `S(T_1) → 0`**, which a capped/floored cliquet's hedge is not. That is a real
practical difference between the two structures and it cuts *against* the forward-start call, in the
opposite direction to everything else in this note.

**C2 — degenerate case A: a single quoted vanilla.** If the payoff is one quoted option at `T_2`,
the LP has nothing to be uncertain about — the payoff is its own static hedge — so `sup` and `inf`
must coincide and equal the option's price.

| `K` | `κ` | `\|sup − inf\|` | LP price (\$) | bid | ask | inside? | err / half-spread |
|---|---|---|---|---|---|---|---|
| 67,000 P | 0.8620 | 6.9e−18 | 1,628.0 | 1,580.7 | 1,657.8 | **YES** | +0.23 |
| 70,000 P | 0.9006 | 2.1e−17 | 2,328.4 | 2,274.7 | 2,351.8 | **YES** | +0.39 |
| 73,000 P | 0.9392 | 2.1e−17 | 3,282.1 | 3,238.5 | 3,315.6 | **YES** | +0.13 |
| 76,000 P | 0.9778 | 1.0e−16 | 4,524.3 | 4,510.8 | 4,587.9 | **YES** | −0.65 |
| 79,000 C | 1.0164 | 9.0e−17 | 4,803.2 | 4,780.6 | 4,857.7 | **YES** | −0.41 |
| 82,000 C | 1.0550 | 1.4e−17 | 3,660.3 | 3,624.0 | 3,701.1 | **YES** | −0.06 |
| 85,000 C | 1.0936 | 1.4e−17 | 2,775.0 | 2,737.3 | 2,814.4 | **YES** | −0.02 |
| 88,000 C | 1.1322 | 1.7e−17 | 2,105.1 | 2,043.3 | 2,159.0 | **YES** | +0.07 |

`max |sup − inf| = 1.04e−16`; **8/8 inside the quoted spread, RMSE 0.32 half-spreads.**

**The collapse is exact (`≤ 1.0e−16`) and the pipeline reprices every quoted strike inside the
market — 8/8, against round 1's 8/8 on BTC and 1/8 on SPX.** Round 1's split reading applies
verbatim: the *machinery* passes identically everywhere; the *pipeline* reproduces quoted prices
inside the market on BTC because BTC's market is wide, not because the fit is good (round 1 A1). The
same measurement in absolute terms is ~15 bp of spot, ten times SPX's. **PASS**, with round 1's
caveat attached.

**C3 — degenerate case B, and this one is new and specific to the 2-leg structure.** Take the
*identical* forward-start call and move it to **leg 1**, which starts from today's *known* spot. It
is then a plain vanilla on `S(T_1)`, fully determined by `μ_1`, with no model freedom at all — the
band must collapse to a point. The check is worth more here than the analogous one in rounds 1 and
4, because it isolates exactly what the 2-leg width *is*: the entire band comes from the single fact
that the strike is set by an unknown `S(T_1)`, and nothing else.

| | `sup` | `inf` | `\|gap\|` |
|---|---|---|---|
| the call on **leg 1** (known spot) | 0.090721304607 | 0.090721304607 | **0.00e+00** |
| the call on **leg 2** (unknown `S(T_1)`) | 0.108686538895 | 0.075335528886 | 0.033351 |

> **Exactly zero — not `1e−16`, zero.** Move the identical contract one maturity earlier, so that it
> starts from a price the market already knows, and every basis point of model-free uncertainty
> disappears. The 3.335%-of-notional band of §2 is *entirely* the price of not knowing `S(T_1)`;
> nothing about the 35-day horizon, the extraction, the grid or the LP contributes to it. **PASS**,
> and it is the sharpest statement in this note about what the number actually measures.

**C4 — the supermartingale cone must collapse onto the martingale cone**, since the extracted
marginals have exactly equal means (attempt 4's Theorem 6.1; observed in rounds 1 and 4).

| cone | `sup` | `inf` |
|---|---|---|
| `K = {0}` (martingale) | 0.108686538895 | 0.075335528886 |
| `K = R_-` (supermartingale) | 0.108686538895 | 0.075335528886 |
| difference | **2.78e−17** | **9.71e−17** |

Attempt 4's collapse theorem observed for the third time on real data, now on a third payoff class.
**PASS.**

**C5 — no look-ahead, checked mechanically rather than asserted, and this is new.** For each of a
handful of historical dates, the panel is rebuilt with **that date's own future** corrupted (every
index level strictly after that date's own `S_t` print scaled by a *path-varying* factor) and every
quantity recomputed. The bound, the
strike, and `S_t` must be **bit-identical**; the realised payoff must **change**, otherwise the test
has no teeth. The corruption has to be applied separately per date — a single global corruption
would also poison the `S_t` of every later date and the test would fail for the wrong reason.

**The first version of this test was wrong, and it caught itself.** It corrupted the future by a
**common multiplicative factor** (every level from `t` onward × 1.37) — which cancels *exactly* in a
ratio payoff `(S_E/S_W − k)⁺`. It duly reported `max |change in realised payoff| = 0.0000`, i.e. the
precise "no teeth" condition the test was written to detect. The fix is a **path-varying**
corruption, `level_j → level_j · exp(0.02·(j − cut))`, which moves `S_W` and `S_E` by different
amounts (a factor `e^{0.6}` apart over the 30-day gap). The test now lives in its own script,
`run_shortchain_c5.py`, and its log records both the defect and the repair.

Nine dates spanning 2021-03-24 → 2026-01-17, each with its own future corrupted
(`shortchain_c5_btc_log.txt`):

| | value | required |
|---|---|---|
| `max \|change in sup\|` | **0.00e+00** | exactly 0 |
| `max \|change in inf\|` | **0.00e+00** | exactly 0 |
| `max \|change in strike k_t\|` | **0.00e+00** | exactly 0 |
| `max \|change in S_t\|` | **0.00e+00** | exactly 0 |
| `max \|change in realised payoff\|` | **0.932683** | `> 0` (teeth) |

Bit-identical bounds, bit-identical strikes, and realised payoffs that move by up to 0.93 of
notional. **PASS.** Round 1's no-look-ahead discipline was correct; it had simply never been
executed against a deliberately corrupted future.

**C6 — grid refinement of the continuum extension of the hedge (round 1's H6).** Round 1 found
13/275 continuum superhedge violations at `n = 96` for the capped/floored leg, converging to zero at
`n = 288`, and traced them to the payoff's **concave** cap region: a linear interpolant that
dominates at two nodes can dip below a concave payoff between them, whereas in convex regions it
cannot. A forward-start call has **no concave region** — `(R−k)⁺` is convex in each argument
separately — so this is a genuine prediction, not a repeat: the forward-start structure should show
far fewer violations, or none, at every grid size.

14 dates (12-weekly subsample), superhedge only, both continuum extensions read off the **same** LP
solve:

| `n` | extension | fwd-start viol. | fs worst slack | fs mean slack | cap/floor viol. | cf worst | cf mean |
|---|---|---|---|---|---|---|---|
| 48 | linear interp | **0/14** | +0.000253 | +0.008123 | 1/14 | −0.000008 | +0.014641 |
| 48 | `Δ` pwc | 1/14 | −0.009861 | +0.007488 | 0/14 | +0.000976 | +0.014082 |
| 96 | linear interp | **0/14** | +0.000601 | +0.008902 | 0/14 | +0.000014 | +0.013385 |
| 96 | `Δ` pwc | 1/14 | −0.005973 | +0.008138 | 0/14 | +0.000171 | +0.012764 |
| 192 | linear interp | **0/14** | +0.000229 | +0.008940 | 0/14 | +0.000016 | +0.014024 |
| 192 | `Δ` pwc | 1/14 | −0.000563 | +0.008898 | 0/14 | +0.000096 | +0.013982 |

**`n = 288` was attempted and abandoned.** Round 1's H6 needed it because its capped/floored payoff
still showed violations at `n = 192`; at that grid size the LP's working set makes this 7.3 GB
laptop page heavily and the pass ran at ~20% of a core for over an hour without completing. It is
not needed here: the forward-start call has **zero** violations under the linear extension at every
size tested, and the capped/floored control has zero from `n = 96` on this 14-date subsample, so the
refinement question the table exists to answer is already answered. Recorded as NOT DONE (§7 A7f).

**The prediction holds, and the control flips sign.** With the natural linear-interpolation
extension the forward-start call's superhedge dominates the realised payoff on **every** date at
**every** grid size, including `n = 48` where round 1's capped/floored leg was already failing. That
is the convexity argument working: if `H ≥ f` at the nodes and `f` is convex in each argument, the
linear interpolant of `H` dominates the interpolant of `f`, which dominates `f`. A `min(cap, ·)`
breaks that; `(R−k)⁺` does not.

**But round 1's `Δ`-piecewise-constant control, which helped the cliquet marginally, actively hurts
here** — 1/14 violations at every grid size, worst `−0.0099`. The reason is §6 C1's: the
forward-start call's dynamic position ranges over `[0, +72]`, so freezing `Δ` at the left node of an
interval is a far cruder approximation than it is for a cliquet whose `Δ` lives in `[−1.5, +2.6]`.
**The practical rule that comes out of this is the opposite of round 1's**: for a forward-start
structure, interpolate the dynamic leg, do not step it.

## 7. Honest audit — everything that is wrong, weak, or unverified

**A1. Almost every caveat of crypto round 1 is inherited unchanged, because the data and the
extraction are the same.** In particular: the SVI fit is **ten times worse than SPX's in absolute
terms** ($10–12 on a $77k underlying = 13–15 bp of spot, against SPX's 1.4 bp) and looks better only
because Deribit's spreads are wide (round 1 A1); Deribit's chain is **30× smaller** than SPX's with
**5–30× looser** put–call parity (A2); and every historical marginal is an approximation itemised in
round 1 §7.1. None of that is re-litigated here.

**A2. The spread benchmark is a *vanilla* spread, and a forward-start call is not a vanilla.** A
desk would quote an exotic wider than it quotes a listed option — how much wider is not observable
in any free data. So §3's ratios are **lower bounds** on the spread the structure would actually
face. That is the conservative direction for the theory (if the band loses against a vanilla spread
it loses by less than it would against a real exotic quote), but it means §3 cannot say "the band is
`N`× a dealer's quote", only "`N`× what the market charges for the nearest listed instrument".

**A3. There is no historical bid–ask at all.** Deribit publishes no free historical option chain, so
§4's historical band widths are compared against **today's** quoted spreads. Crypto spreads in 2021
were certainly wider than in 2026. The historical comparison is therefore indicative, and the
current-date comparison in §3 is the one that is internally consistent.

**A4. The frozen smile *shape* is the one place 2026 information enters a 2021 date.** This is round
1's main approximation, restated. Round 1's H5 measured it at 7.2% on the upper endpoint and 4.4% on
the lower across three genuinely different real smile shapes; **§4.6 re-measures it for the
forward-start structure**, because §4.4's margin is the same size as round 1's measured shape
sensitivity and the sharpness of that test therefore cannot be asserted.

**A5. The vol-matched strike is one particular choice.** `z = −0.5192` is inherited from SPX's
`k = 0.98`, and the leg standard deviation is computed from the **ATM** total-variance term
structure — not from the log contract, which is 8.3 vol points higher on BTC (round 1 §2.2). A
log-contract-based `σ_leg` would move `k_VM` toward the money and widen the band in relative terms.
§2.2's strike sweep is given precisely so the whole curve is visible rather than one point on it.

**A6. The historical leg is 30 days, the current-date leg is 35 days.** DVOL is a 30-day index and
there is no other historical volatility observable, so the backtest cannot run the 33 d → 68 d
structure §2 prices. The two are close but not identical, and the §4 numbers should not be read as a
historical time series *of the §2 number*.

**A7a. `n = 384` was attempted and abandoned.** The grid sweep is capped at `n = 320`; an `n = 384`
point ran for ~15 minutes on this laptop without completing and was killed, exactly as round 1
abandoned its own `n = 400`. The strike sweep and every headline number therefore run at `n = 256`,
which the sweep shows is converged to `~1e−4` on the endpoints and to three decimals on the
*relative* width that this round's conclusions actually use.

**A7. Convergence is to ~`1e−4`, not machine precision, and the band is still creeping outward.**
Same as rounds 1 and 4 (A3 in both). The reported band is therefore marginally **conservative** —
too narrow, not too wide — which is the unsafe direction for a *bound* and the safe direction for
this round's conclusion, since the conclusion is about the band being too wide to trade.

**A7b. The forward-start superhedge's dynamic position is unbounded as `S(T_1) → 0`.** §6 C1
measures `Δ` running to **+72 units of the forward** at the lowest grid node, against `[−1.47,
+2.60]` for round 1's SPX cliquet. This is structural — the payoff carries a `1/S(T_1)` — and it is
the one respect in which the forward-start structure is *worse* to deploy than the cliquet, in the
opposite direction to every other comparison in this note. The extreme nodes carry negligible mass,
so the *cost* is barely affected; the *position* is not something a risk system would sign off.

**A7c. The calendar sweep's short-dated slices are the weakest extraction in the round.** The 1–5
day BTC expiries have 17–23 usable quotes and quoted *relative* spreads of 11–19%, against 2.5% at
68 days. The SVI fit's own error in half-spreads is reported alongside every row of §3.4 precisely
because those rows are the ones most likely to be extraction artefacts rather than market facts.

**A7d. The ETH backtest and the shape-sensitivity run are biweekly, not weekly.** `STEP = 14`
instead of 7, purely on runtime. 60-day windows overlap so heavily that 275 weekly dates carry only
~33 independent observations (crypto round 1 A6), so halving the sample costs little information —
but it is a smaller sample and it is not the sample §4's BTC numbers come from. The shape run
re-computes its own base row at the same step so its three rows are internally comparable.

**A7e. The calendar sweep uses a coarser SVI multistart than the rest of the round.** 24 starts /
1500 `nfev` instead of 144 / 4000, because the 1–5 day slices burn ~10 minutes each at the full
setting. It is applied **uniformly to every slice in the sweep**, and §3.4's E3 row cross-checks the
33 d → 68 d band against §2's full-multistart number. Crypto round 1's own numbers are untouched:
the parameters were added with defaults that reproduce the previous behaviour exactly. *(The
SVI-fit cache is read-modify-write, so two scripts running concurrently can clobber each other's
entries; it is a pure speed device keyed by currency, expiry, pull timestamp **and** fit setting, so
the only consequence is a refit, never a wrong fit.)*

**A7f. The C6 grid refinement stops at `n = 192`, and the subsample is 14 dates, not round 1's 46.**
`n = 288` was attempted and abandoned on paging (§6 C6). Round 1's H6 result — that its capped/
floored payoff's continuum violations converge to zero at `n = 288` — is *cited*, not reproduced
here. What is established here is narrower and sufficient for the claim made: the forward-start
call shows **zero** violations under the linear extension at `n = 48, 96, 192`, and the
`Δ`-piecewise-constant control shows one at every size.

**A8. No transaction costs, anywhere.** Neither in the hedge backtest nor in the spread comparison.
The §3 comparison is a *price-uncertainty vs. price-uncertainty* comparison, not a P&L one.

**A9. What was NOT done.** No method-B (SVI-free) marginal extraction, so round 1's §8.1
method-sensitivity check still has no crypto analogue. No ETH 4-leg cliquet reference (crypto round
1 A11 records that none was ever computed), so §5's ETH 2-leg-vs-4-leg comparison uses BTC's 4-leg
number and says so. No joint DVOL constraint — there are still no options on DVOL, which crypto
round 1 established is a market-structure fact and not a data-depth one.

## 8. Verdict

**On the payoff comparison — yes, the 2-leg structure is meaningfully tighter on BTC, and it is
tighter by exactly the amount SPX predicted.** At the vol-matched strike the BTC forward-start call's
model-free band is **0.362× its own midpoint**, against SPX's **0.322×** for the identical contract
in leg-σ units and against **30×** (BTC) / **9.07×** (SPX) for the corresponding 4-leg cliquets
measured against their own naive point estimates. Normalised by the leg's own standard deviation the
two markets agree to **2%** (0.2626 vs 0.2577 `σ_leg`). Crypto round 1 reached the same conclusion
for a cliquet with a different normalisation and landed 4% apart; this round reproduces it for a
different payoff, on a different leg, with a different normalisation. **The informativeness of a
model-free band is a property of the payoff's scale relative to the underlying's volatility, not of
the market.**

**On the practical question — no, and by more than an order of magnitude, but the gap is now
measured rather than remembered.** Rounds 1–4 all closed by comparing the band to a *recalled*
dealer spread. This round compares it to the quotes: the real 2026-10-30 BTC chain trades at a
**median 0.100% of spot / 2.53% of premium** across the 23 OTM strikes in `κ ∈ [0.85, 1.15]`. The
vol-matched 2-leg band is **33× that absolute spread and 14× that relative spread**, against
**232×** absolute for the 4-leg cliquet. So the short chain buys roughly a **7× improvement** and
still leaves the model-free price "known to within fourteen market spreads". Both multiples are
lower bounds on the real gap (§3.1) — a desk quotes an exotic wider than a listed vanilla — but
nothing in free data says how much wider, and a 14× gap is not closed by that adjustment.

The one number that *did* cross into usefulness is the model-risk one: the band is **0.36× the naive
Black–Scholes point estimate it brackets**, against 9.07× (SPX) and 30.0× (BTC) for the 4-leg
cliquets. "The ATM-vol price could be wrong by ±18% of itself and still be consistent with every
quoted option" is a sentence a risk desk can act on. "The price is somewhere in a 14-spread range"
is not a sentence a market maker can quote.

**On the historical backtest — the measure-free prediction survives a test that was, for the first
time, actually sharp.** Over 275 weekly dates and 5.3 years of real BTC outcomes the mean realised
payoff `+0.118822` sits inside the mean model-free band `[+0.088731, +0.128501]`, at **0.60 σ** below
the upper endpoint. Round 1 was explicit that its own version of this test was weak — "a band 8.3×
the realised mean is not hard to land inside". The forward-start structure's upper bound is
**1.08×** the realised mean, so a five-year average 10% higher would have breached a bound that a
pathwise argument says holds under *every* measure. It did not. That is the sharpest confrontation
between attempts 1–7 and realised data in five rounds — and `0.60 σ` is close enough that it should
be read as *"consistent, and no longer trivially so"*, not as confirmation with room to spare. The
obvious objection — that a `7%` margin cannot survive an approximation round 1 measured at `7.2%` —
was tested rather than argued: **§4.6 finds the forward-start structure's shape sensitivity is only
`2.68%`, and the realised mean stays inside the band under all three real smile shapes.**

The backtest also produced two structural results neither round found alone. **(a)** The band's
absolute width is almost a deterministic function of the implied-vol level (`R² = 0.98` on DVOL),
and its *relative* width is flat across a 3.7× DVOL range — so you cannot wait for a calm market to
make the bound usable. **(b)** The safe continuum extension of a discrete MOT dual is
curvature-dependent and side-dependent: for the convex forward-start payoff the **superhedge**
extends safely (3/275 violations, worst `−8e−5`) while the **sub-hedge** does not (110/275); round
1's capped/floored payoff, which has a concave region, shows the mirror image (13 vs 6). Round 1's
"`n = 96` is enough to price this and not enough to hedge it" survives with the sharper statement
that *which* hedge it is not enough for is set by the sign of the second derivative.

**On the calendar-density lever — SPX round 1's conjecture is confirmed in direction and refuted in
magnitude.** That round closed by asserting, without measuring, that "a payoff whose monitoring
dates are one liquid expiry apart is close to model-free priceable". Deribit's daily expiries make
it measurable. Across real quoted legs of **1, 1, 2, 7, 14 and 35 days**, `width/σ_leg` is constant
to within 15% (0.262–0.300) and the band does shrink like `√T`, from 3.32% of notional at 35 days to
**0.68% at one day**. But the ratio that matters improves only about **2×** (33.2× → 13.4–17.1× the
quoted spread), non-monotonically, because Deribit's spread schedule is a step function that stops
falling at 0.040% of spot. And the *relative* improvement (14.3× → 3.1×) is a mirage: `width/mid`
actually **rises** at the short end (0.361 → 0.397–0.435); the whole gain comes from the market's own
relative spread widening from 2.53% to 12.92% on cheap short-dated options. **There is no leg short
enough on any real calendar to make this structure quotable.**

**On ETH — a full second asset, and it says the same thing twice over.** Crypto round 1's A11
recorded that no ETH bound was ever computed; this round runs ETH end to end. Its 2-leg band is
**4.347% of notional / 0.370× its midpoint** (BTC 3.335% / 0.362×, SPX 0.322×), which in leg-σ units
is **0.2586** against SPX's 0.2577 and BTC's 0.2626 — **three markets, 1% apart**. Against ETH's own
quotes the band is **34.8× the absolute spread and 18.2× the relative one** (BTC 33.4× / 14.3×), so
the negative conclusion is not a BTC artefact. Its 138-date walk-forward reproduces every structural
finding — `corr(width, DVOL) = +0.991`, relative width flat across a 4.3× vol range, superhedge
extends safely (2/138) and sub-hedge does not (53/138) — and its historical mean relative width
`0.3696` matches its own live-chain value `0.370` to **0.1%**. Its measure-free test is the sharpest
in the round: `sup` is **1.03×** the realised mean and the five-year average sits **0.25 σ** below
it. It holds, narrowly, on both assets.

**What this round adds to the four before it.** Three things, and one of them is a correction of
emphasis rather than a new number.

1. **A measured spread, not a remembered one.** Every previous round in this thread closed by
   comparing the model-free band against a dealer spread quoted from memory ("inside 50 bp"). This
   round compares it against the actual quotes in the actual file, at the actual maturity, in two
   dimensionally-clean ways. The conclusion is the same conclusion — *too wide* — but it is now a
   measurement with a number attached and a stated direction of bias.
2. **The 2-leg lever is real and quantified, on two crypto assets.** SPX round 1 observed it in one
   line of a sensitivity table. Here it is the object of study: like-for-like leg, vol-matched
   strike, converged grid, two assets, 275 historical dates, and a `σ_leg` normalisation under which
   SPX, BTC and ETH agree to ~2%.
3. **`C3` isolates what the band actually is.** The identical contract moved one maturity earlier —
   so that it starts from today's known spot — has a band of **exactly zero**. Every basis point of
   the 3.3% is the price of not knowing `S(T_1)`. That is a sharper statement of the MOT literature's
   qualitative claim than anything in rounds 1–4, and it is what makes §3.4's calendar-density
   question the right next question rather than a fishing expedition.

**The correction of emphasis.** Rounds 1–4 kept concluding "the theory is sound and the number is
too wide", with the implication that a better-chosen payoff might fix it. This round chose the
best-behaved payoff the theory has — the shortest possible chain, at the best moneyness, on the
densest part of a real calendar — and the number improved by 7× and stayed a factor of 14 away.
**The width is not a payoff-selection problem. It is what one unknown intermediate price costs, and
the only thing that buys it down is knowing that price better — i.e. quoting closer together.**

## 9. Reproducing this

No new data was fetched. Crypto round 1's committed pull (`data_crypto/`, ~1.6 MB, with its
`PROVENANCE.md`) is reused verbatim; every Deribit endpoint behind it is **public and
unauthenticated**, and no API key, secret or token appears anywhere in this directory — the whole
tree was scanned for credential-like patterns before push. Everything runs on `numpy` + `scipy`
(HiGHS) with no other dependency, no network access, and no random seeds.

```
cd applications/problem19_mot_bridge

# 1. the current-date band, grid sweep, strike sweep, spread comparison
python run_shortchain_bound.py btc 256          # -> shortchain_bound_btc_log.txt
python run_shortchain_bound.py eth 256          # -> shortchain_bound_eth_log.txt

# 2. the walk-forward historical backtest (the long one).  ETH's third argument
#    (STEP=14, biweekly) is NOT optional -- omitting it silently reruns ETH at
#    STEP=7 (283 weekly dates) instead of the 138 biweekly dates section 5.4's
#    numbers are computed from (audit 1 caught this: the committed command line
#    here had dropped the argument even though section 5.4 and A7d correctly
#    describe what was actually run).
python run_shortchain_backtest.py btc 96        # -> shortchain_backtest_btc_log.txt
python run_shortchain_backtest.py eth 96 14     # -> shortchain_backtest_eth_log.txt

# 3. the practical-usability table (pure post-processing of 1 and 2)
python run_shortchain_practical.py btc          # -> shortchain_practical_btc_log.txt
python run_shortchain_practical.py eth          # -> shortchain_practical_eth_log.txt

# 4. the calendar-density sweep, 1-day to 35-day legs (section 3.4)
python run_shortchain_calendar.py btc 192       # -> shortchain_calendar_btc_log.txt

# 5. the frozen-shape sensitivity of the measure-free result (section 4.6)
python run_shortchain_shape.py btc 28           # -> shortchain_shape_btc_log.txt

# 6. the sanity checks C1-C4 and C6, and C5 separately (see section 6)
python run_shortchain_checks.py btc             # -> shortchain_checks_btc_log.txt
python run_shortchain_c5.py btc                 # -> shortchain_c5_btc_log.txt
```

The first `run_shortchain_bound.py` invocation fits the two SVI slices (a 144-start multistart,
1–2 minutes each) and caches the fitted `theta` in `results_crypto/shortchain_svi_cache.json`,
**keyed by the data pull's own timestamp** so that refreshing the data invalidates the cache
automatically. Later scripts reuse it.

Reused from rounds 1–4, **imported and not copied**: `p19b_svi.py` (Black-76, SVI, Durrleman,
analytic Breeden–Litzenberger), `p19b_marginals.py` (pooled-quantile grid, barycentric projection,
exact mean repair), `p19b_chain.py` (the chain-decomposed LP and the two-marginal
martingale/supermartingale MOT solver), `p19e_deribit.py` (chain loading, parity, convention A),
`p19e_slices.py` (Deribit slice building + SVI fit), `p19e_backtest.py` (DVOL/index/carry loading,
Newey–West), `p19e_hedge.py` (self-similar SVI rescaling, DVOL calibration, dual→semi-static-hedge
extraction). New in this round: `p19f_shortchain.py` and the seven `run_shortchain_*.py` drivers.

**One round-1 file was modified, and only in a way that cannot change round 1's numbers.**
`p19e_slices.py`'s SVI multistart grid and `max_nfev` were hard-coded; they are now parameters whose
**defaults reproduce the previous behaviour exactly** (`_STARTS_FULL`, `max_nfev = 4000`). The
coarser setting exists solely for §3.4's 1–5-day slices and is opted into explicitly there. The
harness-equivalence check in §4.1b — round 1's §7 figures reproduced to every published digit — is
the empirical confirmation that nothing drifted.

One structural change was made to round 1's code path, and it is a refactor rather than a
modification: round 1's per-date walk-forward loop (inline in `run_crypto_hedge.py`) was lifted into
`p19f_shortchain.walk_forward` so that the backtest (§4) and the grid-refinement check (§6, C6) run
**the same code** instead of two copies that could drift. Round 1's own scripts are untouched.
