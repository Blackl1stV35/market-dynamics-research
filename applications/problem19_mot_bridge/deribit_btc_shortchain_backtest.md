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

> **VERDICT: (placeholder — filled in at the end)**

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
| ETH | marginals + peacock only; no LP | §5, full bound + full backtest |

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

*(to be written)*

## 3. The comparison that this round exists to make: bound width vs. real bid–ask

*(to be written)*

## 4. The walk-forward historical backtest

*(to be written)*

## 5. ETH

*(to be written)*

## 6. Sanity checks

*(to be written)*

## 7. Honest audit

*(to be written)*

## 8. Verdict

*(to be written)*

## 9. Reproducing this

*(to be written)*
