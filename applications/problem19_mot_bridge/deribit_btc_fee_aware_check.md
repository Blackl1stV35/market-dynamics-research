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

> **VERDICT: the headline result survives real costs and is meaningfully weaker; the claim that
> does not survive is the one nobody had thought to doubt. Round 2's measure-free result goes from
> `0.60 σ` to `0.42 σ` on fees alone and `0.24 σ` under the harshest bundle — still inside, no longer
> comfortable. But the superhedge's *pathwise* guarantee, the whole selling point of the theory,
> goes from losing money on `3/275` trials to losing money on `64–96/275`. It is a
> positive-expectation trade with a one-in-three loss rate, not a hedge that dominates every path.**
>
> Deribit's real, fetched schedule (§1): options **3.0 bps of the underlying, maker and taker,
> capped at 12.5% of premium**; delivery **1.5 bps** under the same cap; perpetuals **1.5/3.5 bps**
> maker/taker; funding quoted as an 8-hour rate but **accrued continuously**, prorated by
> `period/8h`, cashed at the 08:00 UTC settlement, longs paying shorts, damper `±0.025%`, BTC cap
> `±0.5%` per 8h — and **no exchange fee on funding at all**.
>
> Applied to round 2's own hedge on round 2's own 275 dates, through a harness that reproduces every
> published uncosted figure **to 7–9 decimal places** before any cost is applied:
>
> | | mean | median | sd |
> |---|---|---|---|
> | option entry fees (capped) | 22.31 bp | 22.07 | 1.64 |
> | option delivery fees | 1.34 bp | 1.10 | 0.97 |
> | perpetual tickets (netted) | 5.75 bp | 5.65 | 2.79 |
> | **fees, subtotal** | **29.39 bp** | 29.05 | **3.23** |
> | funding, net of the carry round 2 already credited | **−14.68 bp** | −0.04 | **98.47** |
> | **total incremental cost** | **+14.71 bp** | **+27.81** | 98.28 |
>
> **The fees are a toll and the funding is a lottery ticket.** 29.4 bp with a standard deviation of
> 3.2 bp across five years and a 3.7× volatility range, three quarters of it the option strips —
> against a funding line whose **standard deviation (98.5 bp) is 6.7× its own mean and larger than
> the entire 96.8 bp margin** the measure-free result rests on. Net funding is *not* a drag; round
> 2's forwards slightly over-credit carry, so it is marginally favourable on average. It is noise,
> and the noise is the problem.
>
> **Three things the task expected to find are not there.** There is **no rebalancing to price** —
> the dual's `delta` depends on `X_W` alone, so the dynamic leg is opened once at `W`, held 30 days,
> closed at `E`: three perpetual tickets per trial, **zero** rebalances, already at the structural
> minimum. Round 2's `Δ = +72` **never trades** — across 275 dates the grid maximum of that same
> dual averages **714** and reaches **7,096**, while the realised position never exceeded **3.48**
> and the netted perpetual position never exceeded **2.69**. And the **gross** carry over the whole
> hedge's life is ~34 bp, not the 76 bp the dynamic leg alone suggests, because `psi`'s short forward
> leg finances most of it.
>
> **Two mechanical findings worth reusing.** Deribit's **12.5%-of-premium cap is what makes the
> superhedge's cost a well-defined number**: the uncapped fee *diverges* with grid refinement
> (21.5 → 29.9 bp, still climbing) while the capped fee is flat to ±2%, because a forward-start
> call's `phi` inherits the payoff's `1/S(T_1)`. And **netting matters by 3–5×** — the three forward
> legs are one Deribit perpetual position, and pricing them separately (as my own first cut did)
> overstated the ticket bill from 5.65 to 28.41 bp.
>
> **The lever is not the fee schedule and it is not the hedge.** Neither lever the brief proposed is
> available. What this round found instead is that **round 2's own forward construction** — one day's
> funding rate extrapolated over 60 days — carries a forecast-error standard deviation of
> **127.6 bp** per unit of position; a trailing 30-day mean cuts it to **86.2 bp** for one line of
> code, against an irreducible floor of **63 bp**. A maturity-matched **dated future** removes the
> accrual risk outright.
>
> **And one hypothesis of my own was tested and refuted, in the round's own §6.2.** I expected the
> `+72` to be a harmless tail that could be truncated. Capping the dual's position saves **exactly
> zero** basis points until the cap falls below the traded position, and breaks node-level domination
> by **−288 units of notional** the moment it binds — because the *payoff*, not the hedge, is
> unbounded as `S(T_1) → 0`. Capping the **payoff** instead (the forward-start call **spread** a desk
> would write anyway) cuts `Δ_max` **18×, from 71.8 to 3.94**, with domination still exact at
> `1e−16` and the fee unchanged — at the price of a **26% wider band** (3.323% → 4.180%, 33.2× →
> 41.8× the quoted spread). **The deployable version of this structure is further from quotable than
> the undeployable one**; model-free width and hedge boundedness are in direct conflict.
>
> **The industry benchmark survives a now-fairer test.** A bank's 1–8%-of-notional charge includes
> its hedging costs and round 2's 3.335% did not. Cost-widened, the band runs **3.34% → 4.19–5.64%**
> live and **3.98% → 4.51–5.48%** historically — still inside the range on every bundle, moving from
> its lower-middle toward its upper-middle, and from **33.4× to 42–56×** the market's own quoted
> vanilla spread.
>
> **What this means before any paper-trading engineering.** The check did its job: it found a real
> problem, and the problem is not the one it was looking for. Fees are affordable and funding is
> unbiased. What broke is the *character* of the edge — from "dominates on every path" to "wins on
> two paths in three" — and anything built on the first sentence would be built on a claim that is
> true in the model and false on the exchange.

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

### 2.1 The hedge is four traded objects, and the trade schedule is short

Round 2's semi-static superhedge, read off the LP dual, is

<pre>
  H(X_W, X_E)  =  phi(X_W)  +  psi(X_E)  +  delta(X_W) * (X_E - X_W),
</pre>

with `X_u = S_u / F_{t,u}` and `phi`, `psi`, `delta` piecewise-linear interpolants of node vectors on
the LP's common grid. On Deribit that is:

| when | what trades |
|---|---|
| `t` | a strip of **W-expiry** options replicating `phi`'s curvature; a strip of **E-expiry** options replicating `psi`'s curvature; a perpetual position for `phi`'s and `psi`'s **linear** parts |
| `W` | the `phi` strip **settles** (delivery fees on whatever is ITM); the perpetual position changes to `psi`'s linear part **plus** `delta(X_W)` |
| `E` | the `psi` strip settles; the perpetual position closes |

**Two structural facts fall out of this table before any number is computed, and both cut against
the framing the task started from.**

**(i) There is no rebalancing to price.** The dynamic leg is a *single buy-and-hold position*,
opened once at `W` and closed once at `E`. That is what "semi-static" means, and it is the whole
economic point of attempts 1–7's duality: the dual variable `delta` is a function of `X_W` alone, so
once `X_W` is observed the position is fixed until `E`. Across the whole trial the trader sends
**three** perpetual tickets (at `t`, at `W`, at `E`) and **zero** rebalances between `W` and `E`.
So the dynamic leg's exposure to *trading* fees is small and bounded by construction. Its exposure
to *funding* is not: it is 30 days of carry on a position whose size round 2 never measured on the
realised path.

**(ii) The three perpetual legs net.** `phi`'s linear part is long, `psi`'s is short, and the
dynamic leg is long; on Deribit they are one position in one instrument, so only the *net change* is
ever sent to the exchange. My own first cut of this cost model priced the three legs separately and
overstated the perpetual ticket bill by about **5×** on the live chain. That is corrected in
`p19g_costs.perp_tickets` and recorded here rather than tidied away. Funding and the carry credit
are **linear** in the position, so netting cannot change them — only the tickets.

### 2.2 The static strips are decomposed exactly, not approximately

`phi` is a piecewise-linear function on the grid, so its "second derivative" is a finite sum of point
masses at the interior nodes and the Carr–Madan decomposition is **exact**, not a quadrature:

<pre>
  phi(u) = phi(1) + s(1)(u - 1)
                 + sum_{x_j > 1} w_j (u - x_j)^+  +  sum_{x_j < 1} w_j (x_j - u)^+ ,
      w_j = (slope right of x_j) - (slope left of x_j).
</pre>

Checked numerically against the interpolant on random data at `max |strip − interp| = 8.1e−16`
relative to the function's scale (`8.1e−14` absolute). So the decomposition introduces **no**
replication error of its own; the only approximation left is round 2's own linear-vs-clipped
extension beyond the grid endpoints, which is immaterial because round 2 reports **0/275** dates
with the realised pair outside the grid.

The prices used for the 12.5%-of-premium cap are taken from **the LP's own discrete marginals** —
the same `q_W`, `q_E` the bound is computed from — rather than from a separate pricer. That is what
makes the cap internally consistent: it is 12.5% of the premium a market agreeing with the quoted
smile would charge.

### 2.3 The one accounting distinction that decides the whole round: gross vs. net funding

This is the piece that is easy to get wrong in either direction, so it is stated in full before any
number appears.

A trader running the dynamic leg on the perpetual **pays real funding** — the position is long, BTC
funding is positive on the great majority of days, and the position runs for 30 days. That cash is
real and rounds 1–2 never quantified it. Call it `funding_gross`.

But round 2's arithmetic is **not** ignoring carry. It normalises by the forwards
`F_{t,u} = S_t exp(carry_t · u)`, built from the perpetual funding rate observed *at `t`*, which is
exactly what makes the dynamic term `delta·(X_E − X_W)` a **fair, zero-cost forward trade**. Writing
`a = s_phi/F_W`, `b = s_psi/F_E`, `d = delta/F_E` and comparing the perpetual implementation with
round 2's own hedge P&L gives, exactly,

<pre>
  (perpetual P&L)  -  (round 2's hedge P&L)
      =  a S_t (e^{30 c} - 1)  +  b S_t (e^{60 c} - 1)  +  d S_W (e^{30 c} - 1)
         -  sum_j Q_j S_j f_j ,
</pre>

with `c = carry_t`, `Q_j` the net position on day `j` and `f_j` the realised funding that day. The
first three terms are the carry round 2 **already credited**; the last is what is actually paid. So

<pre>
  funding_net  =  funding_gross  -  carry_credit
</pre>

is the **carry-forecast error** — realised funding minus the funding the forward curve was built
from — and *that*, not the gross figure, is what is genuinely incremental to round 2's numbers.

> **Both are reported throughout, and neither alone is honest.** Quoting only `funding_gross` would
> overstate the damage by charging round 2 twice for carry it already priced. Quoting only
> `funding_net` would hide the size of the position being run and the fact that its mean is a
> forecast error with a large standard deviation rather than a small deterministic drag. The tables
> in §4 and §5 carry both columns, and the verdict in §8 is stated against both.

### 2.4 What is a fee, what is not

The task's brief is *fees and funding*. Execution slippage — crossing the bid–ask on the replicating
strip — is a real and probably larger cost, but it is **not a fee**, and it is the same measurement
round 2's §3 already uses for a different purpose. It is therefore computed and reported on a
**separate, clearly-labelled line**, bracketed by round 2 §3.2's two measured spread conventions on
the real 2026-10-30 chain (median absolute half-spread `5 bp of spot`; median relative half-spread
`1.27% of premium`), floored at half a Deribit tick. Every headline total is given **both with and
without** it. It is a modelled quantity, not a measured one, and §7 says so.

Margin funding is **not** charged: Deribit's fee page states explicitly that it charges nothing for
"holding positions overnight (or for any other period)", leverage, API usage, or funding. The
opportunity cost of posting margin against a `+72`-unit position is a real business cost and is
**out of scope**, flagged in §7.

## 3. The static leg's option fees, on the live 2026-08-23 chain

`run_fee_bound.py` → `results_crypto/fee_bound_btc_log.txt`, G2. The structure is round 2 §2's
exactly: BTC forward-start call, `k = 0.9341`, `2026-09-25 → 2026-10-30`, `n = 256`, band
`[+7.534%, +10.869%]`, width `3.335%` of notional.

| side | leg | strikes | contracts / notional | fwd units | **fee (bp)** | uncapped (bp) | % of strip capped |
|---|---|---|---|---|---|---|---|
| **superhedge** | `phi` (W) | 254 | 6.263 | +1.1141 | **10.29** | 18.71 | 6.3% |
| **superhedge** | `psi` (E) | 248 | 3.742 | −1.0799 | **9.75** | 11.14 | 1.2% |
| **superhedge** | *both* | | 10.004 | | **20.04** | 29.85 | |
| sub-hedge | `phi` (W) | 124 | 15.631 | −0.0845 | 41.82 | 46.71 | 6.3% |
| sub-hedge | `psi` (E) | 109 | 3.611 | +0.0845 | 10.67 | 10.75 | 1.2% |
| sub-hedge | *both* | | 19.242 | | **52.49** | 57.46 | |

**The superhedge's entire option-fee bill is 20 bp of notional.** Against a band of 333.5 bp that is
**6.0%** of the band's width — real, and an order of magnitude smaller than the thing it is being
compared against. The sub-hedge costs 2.6× more, because its `phi` needs **15.6 contracts** per unit
of notional against the superhedge's 6.3: the convexity asymmetry round 2 §4.5 found in the
*domination* behaviour shows up again here in the *replication cost*, same sign, different measure.

### 3.1 The 12.5%-of-premium cap is what makes the cost well-defined at all

The cap was flagged in §1.1 as the load-bearing line of the fee schedule. It is, but not for the
reason expected. Only **6.3%** of the `phi` strip and **1.2%** of the `psi` strip are capped — and
yet the cap removes **33%** of the fee (29.85 → 20.04 bp). A handful of deep-wing strikes carry a
third of the bill, because a forward-start call's `phi` inherits the payoff's `1/S(T_1)` and has
enormous curvature at the low end of the grid, exactly where the options are nearly worthless.

That has a consequence worth more than the number:

| `n` | contracts / notional | **capped fee (bp)** | uncapped fee (bp) |
|---|---|---|---|
| 48 | 7.210 | **19.75** | 21.51 |
| 96 | 8.260 | **20.51** | 24.65 |
| 192 | 9.419 | **20.16** | 28.10 |
| 256 | 10.004 | **20.04** | 29.85 |

> **The uncapped fee diverges with grid refinement and the capped fee does not.** Contracts and
> uncapped fee both grow ~39% from `n = 48` to `n = 256` and are still growing; the capped fee is
> flat to **±2%** across the same range. Every additional contract a finer grid demands sits in the
> deep wing where the cap binds, so it costs 12.5% of an almost-worthless option rather than 3 bps of
> a whole bitcoin.
>
> This matters beyond bookkeeping: **without the cap, "the cost of the superhedge" would not be a
> well-defined number** — it would be an artefact of how finely the LP's grid was drawn, and the
> honest answer would have been "unbounded". Deribit's cap is what makes the semi-static superhedge
> of a payoff with a `1/S` singularity a costable object. Round 2's `n = 96` grid, which every
> historical number in §5 uses, sits within 2.5% of the `n = 256` cost.

### 3.2 The delivery fee, and what a desk would actually do

A superhedge is held to expiry, so every strike that finishes ITM pays the 1.5 bp delivery fee
(same cap) on top. That is path-dependent and is therefore measured per date in §5 rather than here.
Closing the strip early instead would cost a further **3 bps** trading fee rather than 1.5, so
holding to delivery is the cheaper choice and is what is modelled.

Two reductions available to a real desk are **deliberately not taken**, and both make §5's totals
conservative: Deribit's **option-combo fee discount** (a combo containing both buy and sell legs has
the cheaper direction's fees zeroed — the strips contain both signs) and the **VIP tiers** (options
fall from 3.0 to 1.0 bps at VIP6). §5's H6 gives the tier sensitivity; the combo discount is not
modelled at all because the number of legs a Deribit combo accepts is far below the strip's size.

## 4. The dynamic leg — rebalancing fees and funding

This is the piece the task flagged as "the more complex and more important", on the strength of round
2 §6 C1's `Δ ∈ [0, +72]`. Three separate things turn out to be true, and only the third is a real
problem.

### 4.1 The rebalancing frequency is zero, and that is structural

There is no rebalancing to price. The dual's `delta` depends on `X_W` alone, so the dynamic position
is **opened once at `W` and closed once at `E`** — a buy-and-hold forward position for the whole
30-day leg. Over a complete trial the trader sends:

| ticket | when | instrument |
|---|---|---|
| 1 | `t` | option strip, W expiry |
| 2 | `t` | option strip, E expiry |
| 3 | `t` | perpetual — net of `phi`'s and `psi`'s linear parts |
| 4 | `W` | perpetual — adjust to `psi`'s linear part **+** `delta(X_W)` |
| 5 | `W` | (the `phi` strip settles — delivery fee, no ticket) |
| 6 | `E` | perpetual — close |
| 7 | `E` | (the `psi` strip settles — delivery fee, no ticket) |

**Three perpetual tickets and zero rebalances.** Whatever else costs money here, "the rebalancing
cost of the dynamic hedge" is not a large line item, and it cannot be made smaller by rebalancing
less often — it is already at the minimum the structure allows.

### 4.2 The `+72` is a grid artefact; the position actually run is under one unit of notional

Round 2 §6 C1 and A7b report `Δ` running to `+72` and call it "the one respect in which the
forward-start structure is worse to deploy than the cliquet". Measuring the profile against the
marginal it lives under, and then netting it against the static legs' own forward positions, changes
that picture substantially (`fee_bound_btc_log.txt`, G1/G3, `n = 256`):

| | superhedge | sub-hedge |
|---|---|---|
| `Δ` min / max over the grid | 0.0000 / **71.978** | −0.0000 / 1.958 |
| `Δ` at the money (`x = 1`) | **1.893** | 0.920 |
| `E_μ1[ \|Δ\| ]` — mass-weighted | **2.011** | 0.943 |
| `Δ` at μ₁'s own 95th percentile | 1.222 | 0.746 |
| **net perpetual position, `t → T_1`** | **+0.039** | −0.000 |
| **net perpetual position, `T_1 → T_2`** | **+0.813** | +1.004 |

> **The dynamic leg's `+72` never trades.** Weighted by the marginal the LP itself prices under, the
> position is **2.0 units of notional**; and because `psi`'s linear part is **short 1.08 units** while
> `phi`'s is **long 1.11**, the whole programme nets inside one Deribit perpetual to **+0.81 units of
> notional from `T_1` to `T_2` and +0.04 before that**. A desk running this hedge carries less than
> one unit of forward exposure, not seventy-two.
>
> Round 2's warning is not wrong — the *dual function* really is unbounded as `S(T_1) → 0`, and a
> risk system really would refuse to sign off a position defined that way — but it is a statement
> about the **tail of the hedge specification**, not about the position on any path with mass. Two
> rounds of this thread have carried it as a deployment blocker without ever measuring it.
>
> **What it is *not* is a truncation problem, and I expected it to be.** §6.2 tested the obvious fix
> — cap the dual's position at `D` and keep everything else — and it fails badly. That is a real
> result and it points at a different fix.

The ticket consequence follows immediately. Netting the three legs into the one perpetual position
Deribit actually holds costs **5.65 bp** of notional (taker, all three tickets) on the live chain,
against **28.41 bp** if each leg is priced separately — a **5×** difference, and my own first cut of
this cost model made exactly that error. Funding and the carry credit are **linear** in the position
and so are untouched by the netting; only the tickets move.

### 4.3 The funding is the real number, and it needs the gross/net distinction of §2.3

On the live chain the put–call-parity-implied carry between the two maturities is **+4.212%
annualised** (`+1.153 bp/day`, `+40.4 bp` over the 35-day leg). Applied to the positions above:

| leg | units | days | **carry drag (bp of notional)** |
|---|---|---|---|
| dynamic `Δ(atm)` | +1.893 | 35 | **+75.95** |
| `phi`'s linear part | +1.114 | 33 | +42.31 |
| `psi`'s linear part | −1.080 | 68 | **−84.34** |
| **net programme** | | | **≈ +34** |

So the *gross* carry the whole hedge pays over its life is about **34 bp of notional**, not the
76 bp the dynamic leg alone suggests: `psi`'s short forward leg finances most of it. That is the
second place in this round where looking at the dynamic leg in isolation overstates the cost.

And 34 bp gross is **not** 34 bp of damage to round 2's arithmetic, for the reason set out in §2.3:
round 2's forward normalisation already credited the hedge with exactly this carry. What is
incremental is the **carry-forecast error** — realised funding over `[W, E]` minus the funding the
forward curve was built from at `t` — which cannot be evaluated on the live chain because `[W, E]`
has not happened yet. **It is measured historically, on five years of real Deribit `interest_1h`
records, in §5.**

## 5. The walk-forward backtest, net of costs

`run_fee_backtest.py` → `run_fee_report.py` → `results_crypto/fee_report_btc_log.txt`. Round 2's
275 weekly BTC dates, 2021-03-24 → 2026-06-24, `n = 96`, everything about the physics unchanged;
the only addition is that the hedge the dual produces is decomposed into the instruments a trader
would have to buy on Deribit and each is charged the real fee, with the funding leg driven by the
real per-day `interest_1h` sums.

### 5.0 Harness equivalence — before any costed number

`run_fee_backtest.py` re-implements round 2's per-date loop rather than calling
`p19f_shortchain.walk_forward`, because the costing needs the `phi`, `psi` and `delta` **vectors**
and `walk_forward` returns only scalars. That is a real risk of drift, so the uncosted numbers are
checked against round 2's published figures first (H1).

| | this round | round 2 §4 published | \|diff\| |
|---|---|---|---|
| dates | 275 | 275 | 0 |
| mean model-free `sup` | 0.128501 | 0.128501 | 8.1e−09 |
| mean model-free `inf` | 0.088731 | 0.088731 | 9.2e−09 |
| mean realised payoff | 0.118822 | 0.118822 | 3.6e−07 |
| mean superhedge slack | 0.017535 | 0.017535 | 3.9e−07 |
| mean band width | 0.039770 | 0.039770 | 1.7e−08 |

**Every uncosted figure reproduces round 2's published value to 7–9 decimal places.** So every
difference below is a difference of *costs*, not of pipeline.

### 5.1 The traded footprint, and what the realised dynamic position actually was

| per trial | count |
|---|---|
| option strips entered (`phi` at `t`, `psi` at `t`) | 2 |
| option strips delivered (at `W`, at `E`) | 2 |
| perpetual tickets (at `t`, `W`, `E`) | 3 |
| **dynamic-leg rebalances between `W` and `E`** | **0** |

| | mean | sd | p50 | p95 | max |
|---|---|---|---|---|---|
| strikes across the two strips | 186.4 | 1.30 | 187 | 188 | 188 |
| contracts per unit of notional | 8.757 | 0.520 | 8.576 | 9.700 | 11.93 |
| fraction of the strip fee-capped | 2.50% | 1.09% | 2.66% | 4.26% | 4.79% |
| **realised `Δ` at the realised `X_W`** | **1.295** | 0.776 | 1.301 | 2.571 | **3.479** |
| *grid maximum of `Δ` (never traded)* | *713.6* | *1275* | *98.2* | *3604* | *7096* |
| net perpetual position, `t → W` | 0.028 | 0.008 | 0.028 | 0.043 | 0.059 |
| **net perpetual position, `W → E`** | **0.879** | 0.583 | 0.812 | 2.010 | **2.690** |
| perpetual notional traded, whole trial | 1.642 | 0.797 | 1.616 | 2.912 | 3.658 |

> **Round 2's `+72` warning is, if anything, understated as a statement about the *specification* and
> badly overstated as a statement about the *position*.** Across 275 real dates the grid maximum of
> the dual's dynamic position averages **714** and reaches **7,096**; the position the trader would
> actually have carried never exceeded **3.48**, and after netting against `psi`'s short forward leg
> the perpetual position never exceeded **2.69** units of notional. The gap between the hedge's
> unbounded tail and its traded size is **three to four orders of magnitude**, on every single date.
>
> This does not make the tail harmless — §6.2 — but it does mean that "the dynamic leg is too big to
> deploy" was never a measurement.

### 5.2 The itemised cost

Superhedge, basis points of notional, 275 dates (`fee_report_btc_log.txt`, H2):

| item | **mean** | sd | **p50** | p95 | % of the fee subtotal |
|---|---|---|---|---|---|
| option entry fees (capped) | **22.31** | 1.64 | 22.07 | 25.03 | **75.9%** |
| option delivery fees | 1.34 | 0.97 | 1.10 | 3.29 | 4.6% |
| perpetual tickets (netted) | 5.75 | 2.79 | 5.65 | 10.19 | 19.6% |
| **FEES, subtotal** | **29.39** | **3.23** | **29.05** | 35.41 | **100%** |
| funding paid, **gross** | +23.98 | 49.32 | 14.66 | 106.77 | |
| … of which the dynamic leg alone | +50.93 | 82.65 | 23.14 | 212.20 | |
| carry **already credited** by round 2's forwards | +38.67 | 98.98 | 9.63 | 208.25 | |
| **funding, net (carry-forecast error)** | **−14.68** | **98.47** | −0.04 | 93.29 | |
| **TOTAL incremental cost** (fees + net funding) | **+14.71** | 98.28 | **+27.81** | 122.82 | |
| TOTAL cash cost (fees + gross funding) | +53.37 | 49.23 | +45.35 | 136.83 | |
| *option fees without the 12.5% cap* | *26.13* | | | | *cap saves 3.82 bp, 15%* |
| *perpetual tickets without netting* | *16.68* | | | | *netting saves 10.9 bp, 65%* |
| **not a fee** — slippage, relative half-spread | 15.51 | 3.95 | 14.52 | 22.38 | |
| **not a fee** — slippage, absolute half-spread | 43.55 | 2.81 | 42.73 | 48.45 | |

*(One reading note for anyone going to the raw log: `fee_report_btc_log.txt`'s H2 has its own
"% of total" column whose denominator is the **total incremental cost**, which is small and partly
cancelled by the negative funding line, so that column prints values above 100% and should be
ignored. The percentages above are of the **fee subtotal**, which is the meaningful denominator.)*

**Four readings, and the fourth is the one to carry forward.**

**(i) The fee bill is small, stable, and dominated by the option strips.** 29.4 bp of notional per
trial, standard deviation **3.2 bp** across five years and a 3.7× range of implied volatility.
Three quarters of it is the two option strips; a fifth is the three perpetual tickets; delivery is
4.6%. **This part of the answer is boring, and that is the useful thing about it** — it is a fixed,
predictable, order-30-bp toll.

**(ii) Gross funding is real cash and it is the largest single line.** +24.0 bp on the netted
programme (+50.9 bp on the dynamic leg alone, partly financed by `psi`'s short leg), paid on
204/275 dates, ranging from −146 bp to +271 bp.

**(iii) Net of the carry round 2 already credited, funding is not a cost at all — on average.**
`funding_net` has a mean of **−14.7 bp**, i.e. a small *benefit*: round 2's forward construction
slightly over-credits carry, so the hedge on average receives more than it pays.

**(iv) But the mean is the wrong statistic for that line, and the median says so.** `funding_net`
has a standard deviation of **98.5 bp** — **6.7× larger than its own mean** — with p5 at −167.9 bp
and p95 at +93.3 bp. The total incremental cost has a **mean of +14.7 bp and a median of +27.8 bp**:
the mean is dragged down by a minority of dates on which round 2's *one-day* carry extrapolation
(§6.3) happened to be wildly high, handing the hedge a large notional credit it never had to pay.
**The median trial pays about 28 bp; a typical trial's funding line is roughly ±1% of notional of
pure noise.** Every table below therefore reports mean and median side by side, and the verdict is
stated against the *median*, not the mean.

### 5.3 The measure-free check, redone — and which version of it is the honest one

There are two ways to put costs into round 2 §4.4's test and **they point in opposite directions**,
so the choice has to be argued rather than made silently.

* **Add the cost to the bound** — ask whether the realised mean payoff sits inside
  `[inf − TC_sub, sup + TC_super]`. This is a correct statement about *executable prices* (§6.1) and
  it makes the test **easier**: costs push the upper edge away from the payoff. Round 2's result was
  interesting precisely because it was *hard* — `sup` was only `1.08×` the realised mean — so
  loosening it is not a re-test of anything.
* **Add the cost to the payoff side** — ask whether `E^P[ξ] + E[TC] ≤ sup`, i.e. whether a desk that
  charged the **frictionless** model-free upper bound could have delivered the payoff *and* paid its
  costs. This makes the test **harder**, and it is the question a paper-trading decision actually
  turns on.

**The second is the one reported as the headline**, and the first is reported alongside in §6.1 as
the price statement it is. And one framing point that has to be stated before the numbers, because
it would otherwise be easy to overclaim in either direction:

> `E^P[ξ] ≤ sup` is a statement about the **law of ξ**. Transaction costs do not change that law.
> **The theorem is untouched, and round 2's `0.60 σ` stands as a test of it.** Nothing below is
> evidence for or against attempts 1–7. What is being tested below is the *trading* reading of the
> same inequality — a strictly harder question that round 2 never asked.

The margin that has to absorb the costs:

<pre>
  mean model-free upper bound   = +0.128501
  mean realised payoff          = +0.118822
  margin                        = +0.009679  =  96.8 bp of notional  =  7.5% of sup
</pre>

**So the whole question is whether the cost bundle is bigger or smaller than 96.8 basis points.**
It is smaller, in every bundle tested (`fee_report_btc_log.txt`, H3):

| cost bundle | mean cost | `E[ξ] + E[TC]` | **σ below `sup`** | inside? |
|---|---|---|---|---|
| none — round 2's own test of the theorem | 0.0 bp | 0.118822 | **0.60** | YES |
| **fees only** | **29.4 bp** | 0.121761 | **0.42** | YES |
| fees + net funding (carry-forecast error) | 14.7 bp | 0.120292 | 0.50 | YES |
| fees + net funding + relative slippage | 30.2 bp | 0.121843 | 0.41 | YES |
| fees + net funding + **absolute** slippage | 58.3 bp | 0.124647 | **0.24** | YES |
| fees + **gross** funding (all cash out the door) | 53.4 bp | 0.124159 | 0.27 | YES |

> ### The answer to the question this round exists to ask
>
> **The measure-free result survives realistic costs, and it is meaningfully weaker.** Round 2's
> `0.60 σ` becomes **`0.42 σ` on fees alone**, `0.41 σ` once execution slippage is modelled on the
> market's own relative spread, and **`0.24 σ` under the harshest bundle tested**. The realised mean
> payoff *plus* the full cost of hedging it stays inside the frictionless model-free upper bound on
> every bundle — a desk that had charged round 2's `sup` over 2021–2026 would have collected the
> payoff, paid every fee and every funding cash-flow, and still been ahead.
>
> **It is not wiped out, and it is no longer comfortable.** The cost bundles consume between
> **15% and 60%** of a margin that round 2 itself described as "not comfortable" at `0.60 σ`. On the
> harsh bundle the five-year average sits a quarter of a standard error inside a bound that a
> pathwise argument says can never be breached — which is *consistent* with the theorem and is not
> evidence for it.
>
> **The single most useful number to take away is the comparison of two spreads**, because it is
> what makes the fee finding boring and the funding finding not: the **fee** bill is 29.4 bp with a
> standard deviation of **3.2 bp**; the **funding** line is −14.7 bp with a standard deviation of
> **98.5 bp**. The fees are a toll. The funding is a lottery ticket, and it is bigger than the
> margin.

### 5.4 The superhedge's slack, net of costs — and this is where something does break

Round 2 §4.5's headline was that the superhedge leaves **+1.75% of notional per 30-day leg** of
slack on real paths, and that it dominates on essentially every date (3/275 continuum violations).
That is the entire economic content of "the guarantee is pathwise". Subtracting the costs of
actually running it (`fee_report_btc_log.txt`, H4):

| cost bundle | mean net slack | **dates < 0** | p5 |
|---|---|---|---|
| none — round 2's own figure | +175.3 bp | **3/275 (1.1%)** | +3.1 bp |
| **fees only** | +146.0 bp | **72/275 (26.2%)** | −25.9 bp |
| fees + net funding | +160.6 bp | 64/275 (23.3%) | −59.7 bp |
| fees + net funding + relative slippage | +145.1 bp | 74/275 (26.9%) | −78.1 bp |
| fees + net funding + **absolute** slippage | +117.1 bp | **93/275 (33.8%)** | −105.0 bp |
| fees + **gross** funding | +122.0 bp | 96/275 (34.9%) | −79.1 bp |

> ### The genuinely negative finding of this round
>
> **The mean survives and the pathwise character does not.** The average slack falls from 175 bp to
> **117–161 bp** — costs eat 8–33% of it and the hedge is still profitable on average. But the
> fraction of trials on which the hedge **loses money** goes from **1.1% to between 23% and 35%**.
>
> That is not a small revision to round 2's §4.5. Round 2's claim — inherited from attempts 1–7's
> pathwise duality and verified numerically — was that this hedge dominates the payoff **on every
> path**. Implemented on Deribit at the standard fee tier, **it dominates the payoff on roughly two
> paths in three.** A guarantee that holds 65–77% of the time is not a guarantee; it is a positive-
> expectation trade with a one-in-three drawdown rate, and it must be sized, margined and risk-
> managed as one.
>
> **The mechanism matters for what to do about it, and it is not the same for the two halves.**
> On *fees alone* the fraction jumps from 1.1% to 26.2% while the mean falls only 29 bp — because
> round 2's own slack distribution is heavily right-skewed (median far below mean: 3/275 violations
> but p5 of only +3.1 bp), so a flat 29 bp toll pushes a quarter of the distribution through zero
> **almost regardless of its size**. That part is structural and no fee tier fixes it: even VIP6's
> 10.7 bp bill would still convert a large share of the near-zero-slack dates into losses.
> Adding *funding* then widens the left tail from −25.9 bp to −79 / −105 bp at the 5th percentile —
> that part is the carry noise of §6.3, and it *is* addressable.

## 6. The bound net of costs, the industry benchmark, and where the levers are

### 6.1 The cost-widened band — costs never tighten a model-free bound

A superhedge that costs `TC_super` to implement is only executable at `sup + TC_super`; a sub-hedge
only at `inf − TC_sub`. So the honest *tradeable* band is `[inf − TC_sub, sup + TC_super]`, and it
is strictly **wider** than the frictionless one. This is the correct answer to "should the bound
itself reflect financing costs" — yes, and doing so moves it in the unhelpful direction.

Historically, over the 275 dates (`fee_report_btc_log.txt`, H5, and the sub-hedge's own itemisation):

| bundle | `TC_super` | `TC_sub` | mean width | vs. frictionless |
|---|---|---|---|---|
| frictionless (round 2 §4.2) | — | — | **3.977%** | — |
| fees only | 29.4 bp | 37.1 bp | 4.642% | **×1.167** |
| fees + net funding | 14.7 bp | 38.6 bp | 4.510% | ×1.134 |
| fees + net funding + relative slippage | 30.2 bp | 49.7 bp | 4.776% | ×1.201 |
| fees + net funding + **absolute** slippage | 58.3 bp | 92.2 bp | **5.482%** | **×1.378** |

The sub-hedge is the dearer side on every bundle (fees 37.1 bp against 29.4), for §3's reason: its
`phi` needs more contracts. Note also that `TC_sub`'s funding line is `+1.5 bp` against the
superhedge's `−14.7 bp` — the sub-hedge's dynamic position is smaller and shorter, so it is far less
exposed to the carry-forecast noise. **The cost asymmetry between the two sides of the band is
real and it is a convexity effect, not an accident.**

And on the live 2026-08-23 chain at `n = 256` (`fee_bound_btc_log.txt`, G4/G5), where the frictionless
band is round 2 §2's headline `3.335%`:

| bundle | `TC_super` | `TC_sub` | executable band | width | vs. frictionless | ÷ median quoted spread |
|---|---|---|---|---|---|---|
| frictionless (round 2 §2) | — | — | `[+7.534%, +10.869%]` | **3.335%** | — | **33.4×** |
| fees only | 25.7 bp | 59.5 bp | `[+6.939%, +11.125%]` | 4.187% | ×1.255 | 41.9× |
| fees + relative slippage | 39.1 bp | 77.5 bp | `[+6.758%, +11.259%]` | 4.501% | ×1.350 | 45.0× |
| fees + **absolute** slippage | 75.4 bp | 155.2 bp | `[+5.981%, +11.623%]` | **5.642%** | ×1.692 | 56.4× |

> **Costs widen the model-free band by 13% to 69%, and every widened version is still inside the
> 1–8%-of-notional industry range.** Round 2's "33.4× the quoted bid–ask of a listed option at the
> same maturity" becomes **42–56×**. That conclusion — *too wide to quote* — was already the
> conclusion, and costs make it worse rather than changing it.
>
> The benchmark comparison, though, gets **fairer**, and this is worth stating because it cuts the
> other way. A bank's 1–8%-of-notional charge for a comparable exotic **includes that bank's own
> hedging costs**; round 2's 3.335% did not. Comparing the two was quietly biased in the theory's
> favour. Now both sides carry costs, and the answer is still **inside the range** — travelling from
> the lower-middle of it toward the upper-middle. **The benchmark verdict survives, and it survives
> a like-for-like version of the test it originally passed.**

### 6.2 The `+72` position — the obvious fix fails, and the reason points at the right one

**The hypothesis this subsection was written to confirm is false, and it is recorded rather than
replaced.** §4.2 establishes that the dual's `Δ` reaches `+72` on the live chain (and a grid maximum
averaging **714** historically) while the position ever actually carried never exceeds **3.48**. The
obvious inference — that the tail is an artefact and can simply be truncated — was tested in G6 by
capping the dual's dynamic position at `D` and recomputing node-level domination from scratch over
the entire grid (`fee_bound_btc_log.txt`, G6, `n = 256`):

| cap `D` | `P_μ1[Δ > D]` | **worst node slack** | `μ₁` mass where domination fails | ticket saving |
|---|---|---|---|---|
| ∞ (round 2's hedge) | 0 | **−1.7e−15** | 0 | — |
| 10.0 | 7.44e−04 | **−287.7** | 7.44e−04 | **0.00 bp** |
| 5.0 | 7.44e−04 | −312.1 | 7.44e−04 | 0.00 bp |
| 3.0 | 2.99e−02 | −321.9 | 2.99e−02 | 0.00 bp |
| 2.0 | 4.34e−01 | −326.8 | 4.34e−01 | 0.00 bp |
| 1.5 | 8.31e−01 | −329.2 | 8.31e−01 | 2.73 bp |

> **Truncation buys nothing and costs everything.** It saves **exactly zero basis points** until
> `D` falls below the at-the-money position itself (`Δ(1) = 1.89`), because the tickets are paid on
> the position actually traded and that position was never near the cap. And the moment the cap
> binds anywhere, node-level superhedge domination fails by **−288 units of notional**.
>
> **That is not a numerical artefact and the size of it is the clue.** A naked forward-start call's
> payoff `(S_E/S_W − k)⁺` is **itself unbounded** as `S_W → 0` — at the grid's lowest node the payoff
> is worth hundreds of times the notional. The `+72` is not the LP being clumsy; it is what
> dominating an unbounded payoff costs. **Round 2's A7b was right for a reason round 2 did not
> state: the problem is the payoff, not the hedge.**

Which means the productive reformulation is to cap the **payoff**, not the hedge — to trade the
forward-start **call spread** `(R − k₁)⁺ − (R − k₂)⁺`, which is what a desk writes anyway for
bounded risk, and which round 2's own `p19f_shortchain.fs_call_spread` already implements.
`run_fee_spread.py` prices it at `n = 192` with `k₂ = k₁ + m·σ_leg`:

| `m` | `k₂` | width | width/mid | **`Δ` max** | `Δ` at the money | fee | node min slack | band ÷ spread |
|---|---|---|---|---|---|---|---|---|
| **∞** *(round 2's naked call)* | — | **3.323%** | 0.361 | **71.82** | 1.864 | 20.16 bp | −7.1e−15 | **33.2×** |
| 4.0 | 1.4420 | 4.180% | 0.481 | **3.944** | 1.331 | 20.72 bp | −9.7e−16 | 41.8× |
| 3.0 | 1.3150 | 4.676% | 0.555 | 3.537 | 1.294 | 20.18 bp | −2.7e−15 | 46.8× |
| 2.0 | 1.1880 | 5.383% | 0.672 | 2.908 | 1.103 | 25.33 bp | −7.2e−16 | 53.8× |
| 1.5 | 1.1246 | 5.879% | 0.771 | 2.292 | 0.766 | 25.87 bp | −8.1e−16 | 58.8× |
| 1.0 | 1.0611 | 5.998% | 0.912 | **1.254** | 0.219 | 24.19 bp | −7.8e−15 | 60.0× |

> **Capping the payoff four leg-standard-deviations out of the money cuts the maximum dynamic
> position by 18× — from 71.8 to 3.94 — while node-level domination stays exact at `1e−16`.**
> Unlike truncating the hedge, this produces a structure that is *genuinely* a pathwise superhedge
> and that a risk system could sign off: the position is bounded by construction because the payoff
> is. The option fee is essentially unchanged (20.16 → 20.72 bp).
>
> **And it is not free, in the currency this thread cares about.** The model-free band widens from
> **3.323% to 4.180%** of notional (+26%), its relative width from 0.361 to 0.481, and its multiple
> of the market's own quoted spread from **33.2× to 41.8×**. Tighter caps are worse still: at
> `m = 1` the position is bounded by 1.25 and the band is 6.0% of notional, **60× the quoted
> spread**.
>
> **So the deployable version of this structure is further from quotable than the undeployable
> one.** That is a clean statement of the trade this theory offers and it has not appeared in any
> previous round: **model-free width and hedge boundedness are in direct conflict, and the exchange
> rate between them on real BTC quotes is roughly 26% of extra band width per 18× of position
> reduction.**

### 6.3 The productive lever is the forward construction, not the fee schedule

The task asked which lever is worth pulling if costs turn out to matter — rebalancing less often, or
reformulating the hedge to need a smaller dynamic position. **Neither is available, and neither is
the one that matters.**

* *Rebalance less often*: **not available.** §4.1 — the dynamic leg already trades exactly twice.
* *Smaller dynamic position*: **already small.** §4.2 — the netted position is `+0.81` units of
  notional, and §6.2 shows the `+72` tail costs essentially nothing to truncate away.
* *A better fee tier*: worth a bounded amount (H6), and it requires $100m–$3b of 30-day volume.

The lever that *is* worth pulling is one this round found by accident. Round 2 builds its forward
curve by taking **the perpetual funding rate observed on day `t` and extrapolating it over 60 days**.
Measured against what actually happened, over 1,942 overlapping 30-day windows of real Deribit
`interest_1h` data, that is a poor forecast — and most of the error is the estimator's, not the
market's:

| forecast of the realised `[W, E]` 30-day funding | mean error | **sd of error** | p5 | p95 |
|---|---|---|---|---|
| **round 2's own: `30 × carry_t` (one day, annualised)** | −4.71 bp | **127.62 bp** | −185.3 | +141.6 |
| `30 ×` trailing 7-day mean funding | −5.43 bp | 104.16 bp | −167.5 | +132.7 |
| `30 ×` trailing 14-day mean funding | −5.71 bp | 94.58 bp | −165.9 | +129.6 |
| `30 ×` trailing 30-day mean funding | −6.78 bp | **86.19 bp** | −162.2 | +122.0 |
| `30 ×` full-sample mean (in-sample, a floor) | −7.31 bp | 62.95 bp | −85.4 | +114.0 |
| *(for scale: realised 30-day funding itself)* | *mean +38.71 bp* | *sd 62.95 bp* | | |

> **Three readings, and the second is the actionable one.**
>
> **(i) The mean is not the problem.** Every estimator is within 7 bp of unbiased, and the sign is
> *favourable* — the hedge receives marginally more carry credit than it pays. Net funding is
> **not a cost on average**. Anyone expecting this check to find a systematic funding drag eating
> the edge should stop expecting that; the drag is already priced.
>
> **(ii) The dispersion is the problem, and a third of it is round 2's own estimator.** Replacing
> one day's funding rate with a trailing 30-day mean cuts the forecast-error standard deviation
> from **127.6 bp to 86.2 bp** — a 32% reduction, for free, by changing one line. The irreducible
> floor, the standard deviation of realised 30-day funding itself, is **63 bp**.
>
> **(iii) Even the floor is large relative to what the result rests on.** 63 bp of unhedgeable
> per-trial carry noise sits against a measure-free margin that §5 measures at under 100 bp. That
> is the real finding of this round and it is not a fee finding.
>
> **The instrument lever follows.** A **maturity-matched dated future** locks the carry at trade
> time and removes the accrual risk entirely — Deribit lists a real future at the live structure's
> own `2026-10-30` expiry — at the price of a 2.5 bp delivery fee and a wider quoted spread. That is
> the single highest-value change available, and §7 B5 records honestly that this repository holds
> **no historical dated-futures basis** with which to measure its residual error.

## 7. Honest audit — everything that is wrong, weak, or unverified

**B1. Every caveat of rounds 1 and 2 is inherited unchanged.** The SVI fit is ten times worse than
SPX's in absolute terms; the historical smile *shape* is frozen at 2026-08-23 and only the *level*
is real; the historical leg is 30 days while the live leg is 35; there is no historical bid–ask at
all. None of that is re-litigated here, and §5's cost figures inherit all of it — in particular the
**option prices used for the 12.5%-of-premium cap** on a 2021 date come from a 2021-DVOL-rescaled
2026 smile shape, not from a 2021 quote that does not exist.

**B2. The industry benchmark is taken as given, not re-derived.** The 1–8%-of-notional range for
comparable exotic path-dependent structured notes comes from the earlier benchmarking check, which
is **not a committed artefact in this repository**. §6 uses it as an external input and any error in
it propagates directly. Its use here is also only as a *sanity band*, never as a target.

**B3. Execution slippage is modelled, not measured.** The fee and funding numbers are real: the fee
rates are transcribed from Deribit's own page and the funding from Deribit's own `interest_1h`
records. The **slippage** line is not — it applies round 2 §3.2's two measured *median* spread
conventions from the 2026-10-30 chain uniformly to every strike in the strip and to every historical
date, floored at half a tick. Deep-wing strikes and 2021 dates would both trade worse than that.
It is reported on its own line for exactly this reason, and every headline is given with and without
it. **Read the slippage line as an order of magnitude, not a measurement.**

**B4. The strip is priced as if every grid node were a listed strike.** It is not: the real
2026-10-30 BTC chain carries 51 usable quotes, and the `n = 256` `phi` strip wants 254 breakpoints.
Two things make this less bad than it looks — §3.1 shows the *capped* fee is flat to ±2% across
`n = 48 … 256`, so the fee does not depend on the fiction; and a coarser real strip would introduce
**replication error**, which is a different cost this round does not price at all. What is *not*
established is that a 51-strike replication of `phi` still dominates. **That is a genuine gap and it
sits on the safe side of nothing.**

**B5. The dated-future alternative is argued, not measured.** §6.3's recommendation to move the
dynamic leg from the perpetual onto a maturity-matched dated future rests on the observation that a
dated future locks the carry at trade time. Deribit publishes no free historical dated-futures
basis, so the residual error of that alternative — the difference between the market's quoted
`[W, E]` basis at `W` and the carry round 2 extrapolated from `t` — **cannot be measured with the
data in this repository**. The estimator comparison in §6.3 uses the *perpetual funding series* as a
proxy for the basis and is explicitly a proxy.

**B6. The carry-credit algebra assumes the perpetual mark tracks the index.** §2.3's exact identity
prices the perpetual position's P&L as `q(S_E − S_W)` plus funding, i.e. it assumes the perpetual's
own mark-to-market equals the index move. Deribit's perpetual mark deviates from the index by
precisely the premium that *drives* the funding rate, so this double-counts nothing on average but
does ignore the entry/exit premium (bounded by the ±0.5%-per-8h funding cap, typically a few bps).
Not modelled.

**B7. Margin is not priced.** Deribit charges no financing fee, but a position of ~0.8 units of
notional plus a two-expiry option strip consumes portfolio margin, and the opportunity cost of that
collateral is a real business cost. Out of scope, and it moves in the direction of *more* cost.

**B8. Liquidation risk is not priced.** §1's schedule carries a liquidation fee of 1% for futures
and `MIN(0.01 BTC, 25% of option price)` for options, and fee discounts do **not** apply to it. A
hedge whose specification is unbounded as `S(T_1) → 0` (§4.2) is exactly the kind that gets
liquidated in a gap. §6.2's payoff cap is the mitigation.

**B8b. §6.2's call spread is priced on the live chain only, at `n = 192`, and is not backtested.**
The 18× reduction in `Δ_max` and the 26% band widening are single-date, single-grid measurements on
2026-08-23. No historical walk-forward of the spread structure was run, so **its costs, its slack
distribution and its own measure-free margin are unmeasured**. §6.2 establishes the trade-off
exists and its rough exchange rate; it does not establish that the spread version is deployable.
Recorded as the obvious next round.

**B9. Two reductions available to a real desk are deliberately not taken**, so §5's totals are
conservative in that direction: Deribit's **option-combo fee discount** (zero fees on the cheaper
direction of a two-sided combo — the strips are two-sided) and the **VIP tiers**. H6 gives the tier
sensitivity; the combo discount is not modelled because a Deribit combo accepts far fewer legs than
the strip has.

**B10. One error of my own was found and corrected mid-round and is recorded rather than tidied
away.** The first cut of this cost model priced the three perpetual legs separately, overstating the
ticket bill by **5×** on the live chain (28.41 bp against the correct netted 5.65 bp). `phi`'s long
linear part, `psi`'s short one and the dynamic leg are one Deribit position and only the net change
trades. Funding and the carry credit are linear in the position and were unaffected.

**B11. ETH is not run.** BTC only, 275 dates. The cost model is currency-agnostic and ETH's funding
cap is ±1.0% per 8h rather than BTC's ±0.5%, so ETH's funding noise would be *larger*, not smaller.
Recorded as NOT DONE.

**B12. The measure-free theorem is not being retested.** §5's H3 is explicit about this and it
bears repeating here: `E^P[ξ] ≤ sup` is a statement about the *law of ξ*, and transaction costs do
not change that law. Round 2's `0.60 σ` stands as a test of the theorem. What §5 tests is the
**trading** reading of the same inequality, which is a different and strictly harder question.

## 8. Verdict

**On the fees themselves — real, sourced, and smaller than expected.** Deribit's current schedule
(§1, fetched from its own pages, page-updated 2026-08-17 and 2026-07-27) charges **3.0 bps of the
underlying** on options, maker *and* taker, **capped at 12.5% of the option's premium**, plus
**1.5 bps at delivery** under the same cap; **1.5/3.5 bps maker/taker** on perpetuals and futures;
and **nothing at all** on funding, leverage, or holding a position. Applied to the hedge round 2's
own LP dual produces, on round 2's own 275 dates, the whole fee bill is **29.4 bp of notional per
trial with a standard deviation of 3.2 bp** — 75.9% option strips, 19.6% perpetual tickets, 4.6%
delivery. Against a model-free band of 398 bp that is **7.4%**, and against the measure-free test's
96.8 bp margin it is **30%**. **Fees are a toll, not a threat.**

Two mechanical findings fell out of costing them, and both are reusable. **The 12.5%-of-premium cap
is what makes the superhedge's cost a well-defined number at all**: the *uncapped* fee diverges as
the LP's grid is refined (21.5 → 29.9 bp from `n = 48` to `n = 256`, still climbing) because a
forward-start call's `phi` inherits the payoff's `1/S(T_1)` and keeps demanding more deep-wing
contracts, while the *capped* fee is flat to **±2%** across the same range. And **netting matters
by 3–5×**: `phi`'s long linear part, `psi`'s short one and the dynamic leg are one Deribit
perpetual position, and pricing them separately — as my own first cut did — overstates the ticket
bill from 5.75 bp to 16.68 bp historically and from 5.65 to 28.41 bp on the live chain.

**On the dynamic leg — the thing that was supposed to be the problem is not, and the thing that is
was not on the list.** There is **no rebalancing to price**: the dual's `delta` depends on `X_W`
alone, so the dynamic position is opened once at `W`, held for 30 days, and closed at `E` — three
perpetual tickets per trial and **zero** rebalances. And round 2's `Δ ∈ [0, +72]` alarm, carried
across two rounds as a deployment blocker, is a statement about the tail of the hedge
*specification*: across 275 real dates the grid maximum of that same dual averages **714** and
reaches **7,096**, while the `Δ` actually realised at the realised `X_W` never exceeded **3.48**,
and after netting the perpetual position never exceeded **2.69 units of notional**. Three to four
orders of magnitude, on every date.

What *is* a problem is the funding. **Gross funding is the largest single cash line** — +24.0 bp on
the netted programme, +50.9 bp on the dynamic leg alone, paid on 204/275 dates, ranging −146 to
+271 bp. Net of the carry round 2's own forward normalisation already credited, its **mean is
−14.7 bp**, i.e. marginally favourable — but its **standard deviation is 98.5 bp, 6.7× its own
mean**, and the median total cost (+27.8 bp) is nearly double the mean total cost (+14.7 bp) because
a minority of dates hand the hedge a large notional carry credit it never had to pay. **Funding is
not a drag on this trade. It is noise, and the noise is larger than the margin the whole result
rests on.**

**On the measure-free result — it survives, and it is meaningfully weaker.** The right cost-adjusted
version of round 2 §4.4 is the *hard* one (§5.3): not "is the payoff inside a cost-widened band"
(costs make that easier and it re-tests nothing) but "could a desk charging the **frictionless**
model-free upper bound have delivered the payoff *and* paid its costs". It could have, on every
bundle tested. Round 2's **`0.60 σ` becomes `0.42 σ` on fees alone**, `0.41 σ` with slippage on the
market's own relative spread, and **`0.24 σ` under the harshest bundle**. Costs consume **15–60%**
of a 96.8 bp margin round 2 already described as "not comfortable". **Not wiped out; not
comfortable either; and it should now be read as *consistent with the theorem* rather than as
support for it.**

And the theorem itself is untouched. `E^P[ξ] ≤ sup` is a statement about the law of `ξ`, and no fee
schedule changes that law. Nothing in this round is evidence for or against attempts 1–7.

**On the honest negative finding — the pathwise guarantee does not survive, and that is the result
that should change what happens next.** Round 2 §4.5: the superhedge dominates the realised payoff
on **272 of 275** dates and leaves +175 bp of slack. Once the hedge is actually paid for, the mean
slack falls only to **+117 to +161 bp** — still comfortably positive — but the number of trials on
which it **loses money** rises from **3/275 (1.1%) to between 64 and 96 out of 275 (23%–35%)**.

The mechanism splits cleanly and only half of it is fixable. Round 2's slack distribution is
heavily right-skewed — 3 violations but a 5th percentile of only **+3.1 bp** — so a flat ~29 bp fee
toll pushes a quarter of the distribution through zero **almost independently of the toll's size**;
even VIP6's 10.7 bp would do most of it. That part is structural. Funding then widens the left tail
from −25.9 bp to **−79 / −105 bp** at the 5th percentile, and that part is addressable.

> **What this means for a paper-trading bot, stated plainly.** The structure is a **positive-
> expectation trade with a one-in-three loss rate**, not a pathwise-dominating hedge. It must be
> sized, margined and monitored as a statistical edge. Any engineering built on the sentence "the
> superhedge dominates on every path" would be built on a claim that is true in the model and false
> on the exchange, and the failure mode — a third of trials losing, with a −105 bp 5th percentile —
> is exactly the kind that looks like bad luck for a long time.

**On the industry benchmark — the comparison is *fairer* now, and still passes.** The earlier
benchmarking check put the real-world charge for comparable exotic path-dependent structured notes
at **1–8% of notional**, and round 2's 3.335% frictionless band sat comfortably inside. That
comparison was quietly biased in the theory's favour: **a bank's 1–8% includes its hedging costs and
round 2's 3.335% did not.** Now both sides include them. The cost-widened band runs
**3.98% → 4.51–5.48%** historically and **3.34% → 4.19–5.64%** on the live chain — still inside the
range on every bundle, but travelling from the lower-middle of it toward the upper-middle, and the
ratio to the market's own quoted vanilla spread goes from round 2's **33.4× to 42–56×**. **The
benchmark verdict is unchanged and the margin on it is smaller.**

**On the productive lever — it is not the fee schedule, and it is not the hedge.** Neither lever the
brief proposed is available: the dynamic leg already trades the minimum number of times, and the
netted position is already under one unit of notional. The lever this round found instead is
**round 2's own forward construction**, which takes *one day's* perpetual funding rate and
extrapolates it over 60 days. Measured against 1,942 overlapping windows of real
`interest_1h` data, that estimator's forecast error has a standard deviation of **127.6 bp** per
unit of position; a **trailing 30-day mean** cuts it to **86.2 bp** for one line of code, and the
irreducible floor — the standard deviation of realised 30-day funding itself — is **63 bp**. Moving
the dynamic leg onto a **maturity-matched dated future**, which locks the carry at trade time, would
remove the accrual risk outright; §7 B5 records that this repository holds no historical
dated-futures basis with which to measure that alternative's residual error.

**What this round adds to the two before it.** Round 2's audit item A8 read, in full: *"No
transaction costs, anywhere."* That item is now closed, with real rates from Deribit's own pages and
real funding from Deribit's own records, on round 2's own dates, through a harness that reproduces
round 2's published figures to nine decimal places before any cost is applied. The headline result
survives. **The claim that did not survive is one nobody had thought to doubt** — that a hedge whose
whole selling point is that it dominates *pathwise* still does so once it is paid for. It does not,
and finding that here rather than in a live account is what this check was for.

## 9. Reproducing this

**No new market data was fetched.** Crypto round 1's committed pull (`data_crypto/`, with its
`PROVENANCE.md`) is reused verbatim — every Deribit endpoint behind it is public and
unauthenticated, and no API key, secret or token appears anywhere in this directory. The only new
network access in this round was **reading Deribit's two public documentation pages** cited in §1;
their content is transcribed into constants at the top of `p19g_costs.py` so that every number in
this note is reproducible offline. Everything runs on `numpy` + `scipy` (HiGHS), no random seeds.

```
cd applications/problem19_mot_bridge

# 1. the live-chain costing: strip sizes, static fees, the Delta profile, the
#    netted perpetual programme, the cost-widened band, and the truncation check
python run_fee_bound.py btc 256          # -> fee_bound_btc_log.txt   (~8 min)

# 2. the 275-date walk-forward with costs attached.  Solves 2 LPs per date, so
#    it is the long one; writes RAW per-date records only.
python run_fee_backtest.py btc 96 7      # -> fee_backtest_btc_log.txt (~20 min)

# 3. every table in sections 5 and 6, as pure post-processing of step 2.  Kept
#    separate so a mistake in a table cannot silently re-run the physics.
python run_fee_report.py btc             # -> fee_report_btc_log.txt   (seconds)

# 4. the reformulation lever of section 6.2: the forward-start call SPREAD,
#    which caps the payoff rather than truncating the hedge.  n = 192, not 256,
#    purely on runtime (six strike pairs, two LPs each).
python run_fee_spread.py btc 192         # -> fee_spread_btc_log.txt   (~10 min)
```

**A note on this machine, because it cost real time.** The 275-date run pages heavily on a 7.3 GB
laptop and slows to ~10% of a core if anything else non-trivial is running; it was interrupted once
by exactly that and had to be re-serialised. Round 2's own A7a/A7f record the same class of problem
at `n = 288`/`n = 384`. **Run these one at a time.**

**Reused from rounds 1–2, imported and not copied**: `p19b_svi.py`, `p19b_marginals.py`,
`p19b_chain.py`, `p19e_deribit.py`, `p19e_slices.py`, `p19e_backtest.py` (including `nw_se`),
`p19e_hedge.py` (`calibrate_to_dvol`, `leg_hedge`, `hedge_value_at`, `scale_theta`), and
`p19f_shortchain.py` (`cached_marginals`, `discretise`, `fit_slices_cached`, `spread_stats`,
`two_leg_band`, `volmatched_strike`, and the `SPX_FS` constants that fix the vol-matched strike).
**New in this round**: `p19g_costs.py` and the three `run_fee_*.py` drivers.

**No file from rounds 1 or 2 was modified.** `run_fee_backtest.py` re-implements round 2's per-date
loop rather than calling `p19f_shortchain.walk_forward`, because the costing needs the hedge's
`phi`, `psi` and `delta` vectors and `walk_forward` returns only scalars. That duplication is a real
risk of drift, and it is why H0's **harness-equivalence check against round 2's published figures
runs first, before any costed number is reported** — exactly as round 2's own §4.1b did against
round 1.
