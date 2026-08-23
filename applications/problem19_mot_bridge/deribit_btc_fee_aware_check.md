# Problem 19, applied bridge — the fee-aware re-check: does the short-chain result survive Deribit's real trading fees and funding?

Branch `applications/problem19-btc-fee-aware-costs`, off round 2's
`applications/problem19-btc-shortchain-2leg`. Data: round 1's committed Deribit pull
(`applications/problem19_mot_bridge/data_crypto/`, 2026-08-23, public + unauthenticated) reused
verbatim, plus a **fresh fetch of Deribit's own published fee schedule and funding specification**
(§1, fetched 2026-08-23, cited with URL and page-update date). Code: `p19g_*.py`,
`run_fee_*.py`. Machine output: `results_crypto/`.

Round under test: `deribit_btc_shortchain_backtest.md` (round 2, 2× audited, CONFIRMED) — its
payoff, its chain-decomposed LP, its 275-date BTC / 138-date ETH walk-forward harness and its
hedge construction are **imported and not re-implemented**.

---

> **VERDICT: [pending — filled in at the end of the round]**

---

## 0. Why this round exists

Round 2's own audit list closes with **A8: "No transaction costs, anywhere. Neither in the hedge
backtest nor in the spread comparison. The §3 comparison is a *price-uncertainty vs.
price-uncertainty* comparison, not a P&L one."**

That was an honest scoping call for a round whose question was *"how wide is the model-free band
against what the market charges?"*. It is not a defensible place to stop before any paper-trading
engineering, for three specific reasons that round 2's own numbers create:

1. Round 2's **§4.4 margin is thin in absolute terms.** The measure-free test passes at `0.60 σ`,
   and `sup − payoff = 0.128501 − 0.118822 = 0.009679` — **0.968% of notional**. Any cost bundle
   larger than ~1% of notional is larger than the entire margin of the sharpest result in the
   thread.
2. Round 2's **§4.5 mean superhedge slack is 1.75% of notional per 30-day leg.** That is the entire
   economic content of "the pathwise guarantee has value". Costs come straight off it.
3. Round 2's **§6 C1 / A7b records a dynamic leg running to `Δ ∈ [0, +72]` units of the forward**
   and flags it as "the one respect in which the forward-start structure is *worse* to deploy than
   the cliquet" — and then prices none of it.

So this round does exactly one thing: **put real, itemised, sourced Deribit costs on round 2's own
hedge, on round 2's own dates, and re-run the arithmetic.**

## 1. Deribit's real fee schedule and funding mechanics

*(fetched from Deribit's own published documentation — not recalled)*

### 1.1 Trading fees

Source: **<https://support.deribit.com/hc/en-us/articles/25944746248989-Fees>**, page's own
"Updated" stamp **17 August 2026**, retrieved 2026-08-23. Standard (non-VIP) tier, which is the
correct tier for any account that would be running a paper-trading validation of this structure:

| product | maker | taker | cap |
|---|---|---|---|
| **Options** (BTC/ETH inverse) | **3.0 bps** | **3.0 bps** | **12.5% of the option's premium** |
| **Perpetuals and futures** | **1.5 bps** | **3.5 bps** | — |
| Spot | 2 bps | 5 bps | — |
| Block trade, futures & perpetual | 2.5 bps (maker = taker) | | — |
| Block trade, options | 3.0 bps (maker = taker) | | 12.5% of premium |

Fees "are calculated as a percentage of **the underlying asset of the contract**" — so an option
fee is 3 bps of *spot × contracts*, **not** 3 bps of premium, which is the whole reason the cap
exists.

**The cap still applies, and it is the single most important line in the schedule for this
structure.** Verbatim: *"Fees on options trades or deliveries cannot exceed 12.5% of the option's
value."* Round 2's superhedge is replicated with a strike strip that is mostly deep OTM, where
3 bps of underlying is a large multiple of a cheap option's premium — so the cap binds on most of
the strip and is worth a large factor. §3 measures how large.

### 1.2 Delivery (settlement) fees

Also from the same page:

| product | delivery fee |
|---|---|
| BTC/ETH **options** | **1.5 bps** of underlying, *"can never be higher than 12.5% of the option's value"* |
| BTC/ETH **daily** options | **0%** (exempt) |
| BTC/ETH futures | 2.5 bps |
| BTC/ETH **weekly** futures | 0% (exempt) |
| Perpetuals | n/a (never deliver) |

This matters: round 2's static legs are **held to expiry** (they are the semi-static hedge's `φ` at
`W` and `ψ` at `E`), so every ITM option in the strip pays the delivery fee on top of the entry
fee. A round trip that is *entered* and then *delivered* costs `3.0 + 1.5 = 4.5 bps` of underlying,
each leg separately capped at 12.5% of premium.

### 1.3 Funding mechanics for the perpetual

Source: **<https://support.deribit.com/hc/en-us/articles/31424939178397-Funding-Specifications>**,
page's own "Updated" stamp **27 July 2026**, retrieved 2026-08-23. Verbatim mechanics:

* `Premium Rate = ((Mark Price − Deribit Index) / Deribit Index) × 100%`
* damper: `Uncapped Funding Rate = max(0.025%, Premium) + min(−0.025%, Premium)` — i.e. a premium
  inside `±0.025%` produces **zero** funding;
* cap: `Funding Rate = min(Max_Cap, max(Min_Cap, Uncapped))`, with **BTC `±0.5%`** and
  **ETH `±1.0%`** per 8 hours;
* **"the funding rate is expressed as an 8-hour interest rate, however funding is actually
  calculated and paid/received continuously"**, prorated by
  `Time Fraction = period / 8 hours`, with `Funding Payment = Funding Rate × Position Size ×
  Time Fraction`, accrued to realised session PnL continuously and moved to cash at the **08:00 UTC
  daily settlement**;
* **longs pay shorts when the rate is positive**;
* **"Deribit does not charge any fees on funding"** — funding is a pure transfer between longs and
  shorts, so there is no exchange rake to add on top.

So the correct model is *not* "three discrete payments a day". It is a continuous accrual whose
**hourly realisation is exactly the `interest_1h` field this project already has 48,026 records
of** — the same field round 1 used to build the forward curve. §4 uses those records directly
rather than any assumed rate.

*(Also confirmed on the fee page, and relevant: Deribit charges **nothing** for "holding positions
overnight (or for any other period)", leverage, API usage, or funding. So the entire holding cost
of the dynamic leg is the funding transfer itself.)*

## 2. What actually has to be paid — the cost model, stated before any number

*(section to be written)*

## 3. The static leg's option fees

*(section to be written)*

## 4. The dynamic leg — rebalancing fees and funding

*(section to be written)*

## 5. The walk-forward backtest, net of costs

*(section to be written)*

## 6. The bound itself, net of costs — and the industry benchmark revisited

*(section to be written)*

## 7. Honest audit

*(section to be written)*

## 8. Verdict

*(section to be written)*

## 9. Reproducing this

*(section to be written)*
