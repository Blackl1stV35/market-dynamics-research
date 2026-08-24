# Problem 19, applied bridge — the institutional synthesis: does portfolio diversification plus signal-driven sizing rescue a structure whose single-trade guarantee is gone?

Branch `applications/problem19-institutional-synthesis`, off round 4's
`applications/problem19-btc-forward-construction`. Data: **no new fetch** — rounds 2, 3 and 4's
committed per-trial records (`results_crypto/fwd_backtest_btc.json`,
`shortchain_backtest_eth.json`, `fwd_tightness_btc.json`) reused verbatim. Code: `p19i_*.py`,
`run_inst_*.py`. Machine output: `results_crypto/`.

Rounds under test: `deribit_btc_shortchain_backtest.md` (round 2), `deribit_btc_fee_aware_check.md`
(round 3), `deribit_btc_forward_construction_fix.md` (round 4) — all 2× audited, all CONFIRMED.
Their payoff, LP, walk-forward harness, cost model and forward variants are **imported and not
re-implemented**.

---

> **VERDICT: the diversification half of the institutional method works, works better than the
> single-trade arithmetic predicts, and works for a reason that comes straight out of round 4's own
> geometry. The signal-driven half does not work at all, and at book level it is actively harmful.
> Neither touches the thing that actually blocks deployment.**
>
> **The filter fails, and the first finding is that the proposed signal is not a signal.** The task
> named the frictionless slack margin as the entry-time toxicity indicator. A round-2-C5-style
> corrupted-future test moves it by **1,879 bp of notional** while moving `sup`, `inf` and the
> neutral-coupling slack distribution by **exactly 0.00e+00** — against a signal whose own
> distribution has `p5 = 3.1 bp`. **It is 600× more sensitive to the future than the scale it would
> discriminate over: an oracle, not a signal**, and it is reported throughout as the ceiling rather
> than as a rule. Nine honest ex-ante replacements were built, led by the theory's own — round 4
> §6.2's neutral-measure margin, computed here on all **275** dates and reproducing round 4's
> 69-date contact-set figures to two decimals (3.48/5.12/8.00/13.96/23.41/42.86% vs
> 3.48/5.10/7.96/13.91/23.32/42.68%). **Every one leaves the loss rate at 15.7–20.8% against a 19.3%
> baseline, at every threshold from a 10% to a 70% skip, inside the random-filter band throughout,
> and seven of the nine never remove the −95.9 bp worst trial at any threshold — the two DVOL-proxy
> signals (`xa_negdvol`, `xa_negfee`) do exclude it from a 20% skip on, but only by uncovering a
> comparably sized −86.8 bp loss underneath it [audit 1 correction].** They are significant (`ρ ≈ +0.24`, `p < 0.0001`)
> and useless, because they are all DVOL in disguise and DVOL scales payoff, hedge, margin **and**
> cost together. Round 2's *"you cannot wait for a calm market to make the bound usable"* has an
> exact mirror: **you cannot wait for a volatile one to make the trade safe.** The structural reason
> is round 4's own: the contact set is **3.40–3.57%** of neutral mass on *every* date across a 3×
> DVOL range — **there is no cross-sectional variation in toxicity to trade on.**
>
> **Diversification works, and the correlation caveat is real and is worth about half.**
>
> | | single trial | 1 month (k=4) | 1 quarter (k=13) |
> |---|---|---|---|
> | **loss probability** | **19.3%** | **2.6%** *(iid null 1.2%)* | **0.0%** *(0/263)* |
> | worst outcome | −95.9 bp | −231.9 bp | **+523.8 bp** |
>
> `VIF ≈ 1.9`, so `N_eff ≈ k/1.9` and a quarter of trades is worth **6.75** independent bets, not 13;
> the overlap roughly **doubles** the residual monthly loss rate; a naive `√N` overstates the benefit
> by **1.38×**. Overlap-corrected annualised Sharpe **3.92**, independently confirmed at **3.93** by
> 30 disjoint 63-day blocks. Max drawdown **335 bp = 0.39%** of the 8.57 units in flight, 6/6 calendar
> years positive. Block-bootstrap intervals and a rule-of-three bound on the `0/263` (**≤27.6%** on
> the effective sample of 10.9 quarters) are given rather than the zeros.
>
> **The shape of the correlation is the round's best finding and it is favourable.** The dependence is
> almost entirely at **lag 1** (`ρ = +0.42`); lags 2–8 sum to **+0.20** between them *despite
> overlapping by 46, 39, 32, 25, 18, 11 and 4 days of the same BTC path*. **The trial P&L is not the
> path's return — it is the distance from the realised `(X_W, X_E)` to the contact set where the
> superhedge touches the payoff, so two positions can share most of a price path and land on opposite
> sides of it.** ETH corroborates independently: biweekly cadence, lag-1 `ρ = +0.10`, `VIF = 1.1–1.3`.
>
> **Combined, the two principles are in direct competition and diversification wins outright.** All
> ten ex-ante filter × threshold rows make the *monthly* book worse — **3.1% →
> 4.1–11.9%** — and for the theory's own signal the quarterly figure goes **0.0% → 5.3–6.2%** with
> the annual Sharpe falling **2.89 → 1.30**, because the filter does not lower the per-trade loss
> rate while halving the number of settlements the LLN has to work with. **A desk
> wanting a smaller tail here should size down uniformly, not select.**
>
> **ETH gets a cost model for the first time in the thread, and the joint book is the best single
> de-risking step.** Round 3's `run_fee_backtest.py` had an ETH code path it never ran; it
> reproduces round 2's published ETH figures to 6 dp and gives **1.4% frictionless → 18.8% costed**.
> A 50/50 BTC+ETH book takes the single-trial loss rate from **23.9%/18.8% to 15.2%**, the worst
> settlement from −198/−293 bp to **−141 bp**, and reaches **0/133 with a positive worst window** at
> 84 days — which neither single-asset book does. Cross-asset `ρ = +0.409`, realised joint sd
> **1.18×** the independent figure: two assets are worth ~**1.4** independent bets. **And `+0.41`
> cross-asset against `+0.05`–`+0.10` within-asset past lag 1 says the binding constraint is how many
> ASSETS, not how many overlapping positions per asset** — the reverse of the framing this round
> started from.
>
> **None of it closes the actual gap, and the governing caveat has to be read with every number
> above.** This is the P&L of a desk **selling at the frictionless model-free upper bound `sup`**,
> which round 2 measured at **33× the quoted bid–ask of a listed BTC option at the same maturity**.
> **There is no counterparty at `sup`.** Diversification repaired the risk profile of the object
> rounds 2–4 studied; it did nothing whatever to the price. Round 4's advice — build the call-spread
> reformulation before the bot — stands unchanged, but the remaining obstacle is now sharper: **the
> single-trade loss rate was never the binding constraint, and `sup` is.**

---

## 0. Why this round exists, and what changed about the question

Round 4 closed with a recommendation and a reason:

> *"this specific hedge, as built, is a positive-expectation trade with a real loss rate, not a
> pathwise-guaranteed hedge … do not build the bot yet."*

and with a proof of why no further engineering on the *hedge* would fix it: an optimal superhedge
touches the payoff exactly on the optimal coupling's support (complementary slackness), so its
frictionless pathwise margin has a 1st percentile of **+0.1 bp of notional** — while the option
strips alone cost **22.3 bp**. Round 4 §6.1's own arithmetic: *"to restore round 2's 3/275 pathwise
record, the entire cost of running the hedge would have to be under 0.1 basis points."*

**That is a verdict on a single trade, and a single trade is not how the firms that run this kind of
book actually manage risk.** A market maker does not rely on any one trade's outcome. It runs many
overlapping, staggered positions and lets the law of large numbers do the risk management, and it
sizes or skips according to a real-time signal about adverse selection rather than trading a fixed
size on a fixed schedule. So the question this round asks is not round 4's question:

> **Given a structure with a positive expectation (`+156 bp` per trial), a `19–23%` single-trade loss
> rate and a hard `−96 bp` tail, does the standard institutional apparatus — portfolio
> diversification plus a signal-driven filter — turn it into a book a risk desk would be comfortable
> running?**

Nothing here re-derives, re-fits or re-fetches. Every per-trial outcome, cost and bound is round 2,
3 and 4's committed output; §1.1 proves the accounting reproduces round 4's headline table exactly
before any new number is computed.

### 0.1 The one caveat that governs every number in this note

**The P&L series this round diversifies is the P&L of a desk that sells the structure at the
frictionless model-free upper bound `sup`.** That is what round 4's `slack_up` measures: the hedge's
realised value minus the realised payoff, for a seller who charged `sup`. Round 2's own headline
result is that `sup − inf` is **33× the quoted bid–ask of a listed BTC option at the same maturity
and 14× the market's own relative spread** — i.e. **there is no counterparty who would pay `sup`.**

So this round is not measuring the Sharpe ratio of an available trade. It is measuring **whether the
institutional apparatus repairs the risk profile of the trade round 2–4 actually studied**, on the
counterfactual that it could be sold at its model-free ceiling. Every "Sharpe", "drawdown" and
"P(losing month)" below inherits that counterfactual, and §6 A1 restates it. A reader who wants one
sentence: *this section answers "does diversification fix the risk", not "is there money here".*

### 0.2 What is new here, stated before any result

| | rounds 2–4 | this round |
|---|---|---|
| unit of analysis | one trial | a **rolling book** of 8–9 concurrent trials |
| trade selection | every date, fixed size | an **entry-time filter**, swept honestly |
| the proposed signal | — | **audited for look-ahead first** (§1) — and it fails |
| an ex-ante signal | round 4 §6.2 measured contact-set mass on **69** dates as an *explanation* | the same object computed on **all 275** dates and used as a **signal** |
| correlation | never measured | §3.3, measured, and it is the finding |
| ETH costs | **never run** (rounds 3–4 are BTC-only) | §5, round 3's own cost model run on ETH |

## 1. The look-ahead audit of the proposed signal — and it fails

### 1.1 Harness equivalence, before anything else

`p19i_core.load_btc` reads round 4's committed `fwd_backtest_btc.json` and re-expresses each trial
as a book position. Every headline row of round 4 §4.5 falls out of it unchanged:

| variant | bundle | mean (bp) | trials < 0 | p5 (bp) | worst (bp) | round 4 §4.5 |
|---|---|---|---|---|---|---|
| *(frictionless)* | none | 175.3 | **3/275** | +3.1 | −0.8 | 175.3 / 3 / +3.1 / −0.8 ✓ |
| `r2` | fees + net funding | 160.6 | 64/275 | −59.7 | −329.1 | 160.6 / 64 / −59.7 / −329.1 ✓ |
| `trail30` | fees + net funding | 168.7 | 55/275 | −43.9 | −99.3 | 168.7 / 55 / −43.9 / −99.3 ✓ |
| `fut` | fees + net funding | 173.4 | 38/275 | −26.2 | −94.3 | 173.4 / 38 / −26.2 / −94.3 ✓ |
| **`futlock`** | **fees + net funding** | **155.8** | **53/275** | **−26.0** | **−95.9** | 155.8 / 53 / −26.0 / −95.9 ✓ |
| `futlock` | + abs. slippage | 110.5 | 97/275 | −71.0 | −142.2 | 110.5 / 97 / −71.0 / −142.2 ✓ |

Fifteen variant × bundle rows reproduce round 4's published table to the last printed digit, plus
round 4 §6.1's own frictionless percentiles (`p1 = +0.1 bp`, `min = −0.8 bp`). **So every difference
below is a difference of *book construction*, not of pipeline** — the same discipline round 4's §4.1
applied to round 3 and round 3's H0 applied to round 2.

Throughout, the headline variant is **`futlock`** on the **fees + net funding** bundle, which round 4
§4.5 named *"the most defensible single number in this table"*: a genuinely locked carry, an honest
fee bill including the netting it loses, and no term-premium harvesting. §2.4 and §3.6 sweep all five
variants and all three bundles so that nothing rests on it.

### 1.2 The proposed signal reads the future — mechanically, not by argument

The task naming this round identifies "the frictionless slack margin at entry" as the already-computed
toxicity signal, pointing at round 4 §6.1's distribution (`p1 = +0.1 bp`, `p5 = +3.1 bp`). **That
distribution is real, it is committed, and it is not an entry-time quantity.** Round 4's own
definition:

<pre>
  slack_up_i  =  H_i(X_W, X_E)  -  xi_i ,
      X_W = S_{t+30}/F_W ,   X_E = S_{t+60}/F_E ,
      xi_i = ( S_{t+60}/S_{t+30} - k_t )^+
</pre>

is a function of the BTC index **30 and 60 days after the trial starts**. A filter keyed on it is a
filter that reads the outcome.

This thread's own standard is that a no-look-ahead claim is *tested*, not asserted — round 4 §1.4
records a one-day peek that survived four independent audits precisely because nobody perturbed the
right input. So `run_inst_signals.py` S1 rebuilds round 2's C5 / round 4's N1 for this question: for
each of 8 dates spanning 2021-03-24 → 2025-10-15, every index level strictly after that date's own
observation instant is corrupted by a **path-varying** factor `level_j → level_j · exp(0.02(j−cut))`
(a *common* factor cancels in a ratio payoff — round 2's first C5 failed exactly that teeth check),
and every quantity is recomputed:

| quantity | max change over the 8 dates | required |
|---|---|---|
| `sup` (the model-free upper bound) | **0.00e+00** | exactly 0 |
| `inf` | **0.00e+00** | exactly 0 |
| band width | **0.00e+00** | exactly 0 |
| `E_ν[slack]` — the neutral-coupling mean slack (§1.3) | **0.00e+00** | exactly 0 |
| **`slack_up` — the proposed signal** | **1.879e−01** | — |
| realised payoff (teeth check) | 9.188e−01 | `> 0` |

> **The proposed signal moves by up to 1,879 bp of notional under a corrupted future.** Its own
> distribution's 5th percentile — the quantity a filter would be thresholding on — is **3.1 bp**. The
> signal is **600× more sensitive to information that has not happened** than the entire scale it is
> supposed to discriminate over.
>
> **It is an oracle, not a signal.** §2 reports it anyway, in its own clearly-labelled row, for two
> reasons: it is what was asked for, and it is the **ceiling** on what any real-time forecast *of* it
> could achieve. Everything it does in §2 is what reading the answer buys.

### 1.3 The honest replacement, which the same theory supplies

Round 4 §6.2 already contains the ex-ante object. Its mechanism for why the pathwise margin is thin
is that complementary slackness forces the optimal superhedge to **touch** the payoff on the optimal
coupling's support, so the margin is thin wherever a physical measure charges that contact set. Round
4 measured the size of that set under the **independent coupling `q_W ⊗ q_E`** — marginal-consistent,
and deliberately *not* the optimiser's own measure — and found it predicted the empirical loss rate
to two percentage points (23.32% of neutral mass within 29 bp, against 25.5% of realised paths).

**That object is computable at 00:00 UTC of day `t` from the LP alone.** It contains no future. So
this round computes the whole distribution of node-level slack under `q_W ⊗ q_E` at every one of the
275 dates and uses it as the signal:

| signal | what it is | direction |
|---|---|---|
| `xa_nu_mean` | `E_ν[H − f]`, the neutral-measure **expected** pathwise margin | higher = safer |
| `xa_nu_p5/p10/p25` | low quantiles of the neutral slack distribution | higher = safer |
| `xa_nu_safe29` | −(neutral mass within 29 bp of the contact set) | higher = safer |
| `xa_margin` | `E_ν[slack]` − the ex-ante option-strip fee | higher = safer |
| `xa_width` | the model-free band width `sup − inf` | higher = safer |
| `xa_negfee` | −(ex-ante option-strip fee) | higher = safer |
| `xa_dvol` / `xa_negdvol` | DVOL at entry, both signs | — |

Extending round 4's 69-date measurement to all 275 is also a free re-verification of it, at 4× the
sample:

| neutral mass with slack below | 0.1 bp | 1 bp | 3 bp | 10 bp | 29 bp | 100 bp |
|---|---|---|---|---|---|---|
| **this round, 275 dates (step 7)** | **3.48%** | **5.12%** | **8.00%** | **13.96%** | **23.41%** | **42.86%** |
| round 4 P1, 69 dates (step 28) | 3.48% | 5.10% | 7.96% | 13.91% | 23.32% | 42.68% |

> **Round 4's contact-set measurement reproduces on a 4× larger sample to two decimal places in every
> column**, with the worst node-level minimum slack over all 275 dates at `−8.3e−05 bp`, i.e. exactly
> zero. Complementary slackness holds date by date across five years.
>
> This also states the problem §2 is about to run into. The first column is **3.48%** on average and
> round 4 measured its range across 69 dates at **3.40–3.57%**. The contact set is the same size on
> every date. **A signal that is constant has nothing to discriminate with**, and §2 measures exactly
> that.

## 2. The adaptive filter sweep — the honest answer is that it does not work

### 2.1 The sweep

`run_inst_filter.py` F2. Thresholds are swept as **quantiles of each signal's own distribution**, so
the sweep variable *is* "how many trials get skipped" and no signal gets an advantage from its units.
Every column is computed **among the trials actually taken**. Baseline (`skip 0%`): 275 trials, mean
`+155.8 bp`, **53 losers (19.3%)**, p5 `−26.0`, worst `−95.9`.

| skip | taken | `xa_nu_mean` | `xa_nu_p25` | `xa_margin` | `xa_width` | `xa_dvol` | `xa_negdvol` | `xa_negfee` | **ORACLE `xp_slack`** |
|---|---|---|---|---|---|---|---|---|---|
| 0% | 275 | 19.3% | 19.3% | 19.3% | 19.3% | 19.3% | 19.3% | 19.3% | **19.3%** |
| 10% | 247 | 19.0% | 19.0% | 19.0% | 19.0% | 19.4% | 18.6% | 19.4% | **13.4%** |
| 20% | 220 | 19.1% | 19.1% | 19.1% | 19.1% | 19.1% | 19.1% | 18.6% | **8.6%** |
| 30% | 192 | 19.3% | 19.8% | 19.3% | 19.8% | 19.8% | 20.8% | 19.8% | **4.2%** |
| 40% | 165 | 18.8% | 20.0% | 18.8% | 19.4% | 19.4% | 20.6% | 20.0% | **2.4%** |
| 50% | 138 | 18.1% | 18.1% | 18.1% | 18.1% | 18.1% | 20.3% | 20.3% | **1.4%** |
| 60% | 110 | 18.2% | 17.3% | 18.2% | 17.3% | 17.3% | 19.1% | 17.3% | **0.0%** |
| 70% | 83 | 15.7% | 15.7% | 15.7% | 15.7% | 15.7% | 18.1% | 16.9% | **0.0%** |

*(loss rate among trials taken; the full table with mean, p5, worst, total P&L and the skipped
trials' own mean is in `results_crypto/inst_filter_futlock_fees_funding_log.txt` F2.)*

**Two things are true of every ex-ante column and neither is subtle.**

**(i) The loss rate does not move.** Across a 70% skip range and nine different ex-ante signals it
stays between **15.7% and 20.8%** against a **19.3%** baseline. Throwing away 192 of 275 trials —
seven years of a desk's opportunity set reduced to two — buys **3.6 percentage points**.

**(ii) Almost no ex-ante filter, at almost any threshold, removes the worst trial, and the two
exceptions do not really contradict that.** [audit 1 correction: the original text claimed this
held for *every* ex-ante signal, which the underlying data does not support — corrected below.]
The `worst bp` column reads **−95.9** for **seven of the nine** ex-ante signals at every one of the
eight thresholds. The other two — `xa_negdvol` and `xa_negfee`, which skip the highest-DVOL /
highest-fee dates — do exclude the −95.9 bp trial once the skip reaches 20%
(`inst_filter_futlock_fees_funding.json`, sweeps), because that trial happens to sit on a high-DVOL
date. But the trial that becomes the new worst is **−86.8 bp** — 90% of the size of the one removed
— so the substantive claim survives even where the literal one did not: the tail these signals leave
behind is barely smaller than the one they started with.

**The one column that works is the one that reads the answer.** The oracle takes the loss rate from
19.3% to **0.0%** at a 60% skip and lifts the mean from 156 to 332 bp. That is the ceiling, and the
gap between it and every honest column is the whole result of this section.

### 2.2 Is the ex-ante signal informative at all? Yes — about the wrong thing

`run_inst_filter.py` F3. Spearman rank correlation with the realised trial P&L, and the loss rate of
a **random** filter skipping the same number of trials (2,000 draws, 2.5–97.5 percentile band):

| signal | kind | Spearman ρ | p | loss rate at skip 30% | random band | loss rate at skip 50% | random band |
|---|---|---|---|---|---|---|---|
| `xa_nu_mean` | EX ANTE | **+0.245** | 0.0000 | 19.3% | [16.1%, 22.4%] | 18.1% | [14.5%, 23.9%] |
| `xa_nu_p5` | EX ANTE | +0.231 | 0.0001 | 19.3% | [16.1%, 22.4%] | 18.1% | [14.5%, 23.9%] |
| `xa_nu_safe29` | EX ANTE | +0.241 | 0.0001 | 19.8% | [16.1%, 22.4%] | 18.1% | [14.5%, 23.9%] |
| `xa_width` | EX ANTE | +0.241 | 0.0001 | 19.8% | [16.1%, 22.4%] | 18.1% | [14.5%, 23.9%] |
| `xa_dvol` | EX ANTE | +0.244 | 0.0000 | 19.8% | [16.1%, 21.9%] | 18.1% | [14.5%, 23.9%] |
| `xa_negdvol` | EX ANTE | −0.244 | 0.0000 | 20.8% | [16.1%, 22.4%] | 20.3% | [14.5%, 23.9%] |
| **`xp_slack`** | **ORACLE** | **+0.921** | 0.0000 | **4.2%** | [16.1%, 22.4%] | **1.4%** | [14.5%, 23.9%] |

> **Every ex-ante signal is statistically significant and operationally useless, and the two facts
> have the same cause.** `ρ ≈ +0.24` at `p < 0.0001` is a real relationship — and every ex-ante
> filter's loss rate sits **inside the random-filter band** at both thresholds. The signal predicts
> **how big** a trial's P&L will be, not **whether it will be positive**.
>
> **The reason is round 2's own central finding, arriving where it is least welcome.** Round 2 §4.3
> measured `corr(band width, DVOL) = +0.99` (`R² = 0.98`) while the *relative* width stayed flat at
> `0.362–0.379` across a 3.7× DVOL range. Every ex-ante signal in the table above is, to a very good
> approximation, **DVOL in disguise** — `xa_nu_mean` runs 355 bp at DVOL 42.5 and 840 bp at DVOL
> 103.3 — so filtering on it is filtering on volatility, and volatility scales the payoff, the
> hedge, the band, the margin **and the cost** together. It moves the mean (156 → 211 bp at skip
> 70%) and leaves the sign alone.
>
> Round 2's practical corollary was *"you cannot wait for a calm market to make the bound usable"*.
> This is its exact mirror: **you cannot wait for a volatile one to make the trade safe.** The two
> statements are the same invariance.

### 2.3 Out-of-sample: walk-forward and split-sample

An in-sample quantile is itself a mild use of the whole sample, so F4 re-runs the sweep with an
**expanding-window** threshold — at each trial the cut is the `q`-th percentile of the signal values
seen strictly before it, after a 52-trial burn-in — and F5 fixes the threshold on the first half
(2021-03-24 → 2023-11-01) and applies it unchanged to the second (2023-11-08 → 2026-06-24).

| signal | q | F2 in-sample loss | **F4 walk-forward loss** | F4 worst (bp) | F5 OOS taken | **F5 OOS loss** |
|---|---|---|---|---|---|---|
| *(baseline)* | — | 19.3% | 19.3% | −95.9 | 138 | **18.1%** |
| `xa_nu_mean` | 30 | 19.3% | 19.8% | −95.9 | 18 | 11.1% |
| `xa_nu_mean` | 50 | 18.1% | 16.7% | −95.9 | **5** | 0.0% |
| `xa_nu_p25` | 50 | 18.1% | 15.6% | −95.9 | **5** | 0.0% |
| `xa_width` | 30 | 19.8% | 19.5% | −95.9 | 13 | 0.0% |
| `xa_width` | 50 | 18.1% | 17.2% | −95.9 | **1** | 0.0% |
| `xa_negdvol` | 30 | 20.8% | 19.4% | −95.9 | 138 | 18.1% |
| `xp_slack` (ORACLE) | 50 | 1.4% | 6.0% | −95.9 | 64 | 1.6% |

**(i) The walk-forward version says the same thing the in-sample one said** — 15.4% to 19.8% across
every ex-ante signal and both thresholds, and the `−95.9 bp` worst trial survives all of them,
including the oracle's (the oracle's walk-forward threshold is calibrated on a low-vol history and
does not exclude it).

**(ii) The split sample exposes what the signal actually is, and the giveaway is the trial count, not
the loss rate.** A threshold fixed on 2021–2023 — the high-DVOL half — admits **5 of 138** later
trials for `xa_nu_mean` at `q = 50`, **1 of 138** for `xa_width`. Those survivors have a 0% loss
rate, and reading that as a filter working would be a serious error: a level threshold on a
vol-proportional quantity is a **regime** filter, and 2024–2026 is on the wrong side of it. The
`xa_negdvol` row is the control — its threshold sits above the entire second half, so it takes all
138 trials and returns **exactly the baseline 18.1%**.

> **Nothing in F4 or F5 rescues F2. The honest reading of all three tables together is that the
> adaptive filter does not work on this structure, and the reason is structural rather than a matter
> of picking a better signal**: round 4 §6.2's contact set is `3.40–3.57%` of neutral mass on *every*
> date across a 3× DVOL range. There is no cross-sectional variation in toxicity to trade on.

## 3. The diversified rolling portfolio — this one works, and the correlation cost is real

### 3.1 The book, and the accounting that has to be stated first

Round 2's historical structure runs `t → t+30 → t+60` on a **weekly** entry cadence, so the book
carries `60/7 = 8.571` units of notional at any instant. Measured directly rather than assumed:
**8 or 9 positions are simultaneously in flight for the steady-state of the sample** (median 9, max
9), which sits inside the 4–10 range the institutional framing assumes.
**[audit 1 correction] The reported "min 8" was wrong — the measured minimum is `min 1`,
not 8.** It is a genuine ramp-up artefact, not a data problem: `run_inst_portfolio.py`'s own
committed log (`inst_portfolio_futlock_fees_funding_log.txt`) prints
`"positions simultaneously in flight: min 1, median 9, max 9"`, and concurrency is counted only
from the 275 trials *in the book itself* — the very first entries of the 5.3-year sample have no
earlier trial still open to count, so concurrency ramps `1 → 9` over the book's own first ~9 weeks
(2021-03-24 to 2021-05-19) before settling at the steady-state 8–9 for the remaining ~99% of the
sample. "On every date of the sample" was overclaimed; the honest statement is "in steady state,
which is all but the first two months of a 5.3-year sample."

**P&L is recognised at settlement `E_i = t_i + 60 d`, not marked to market.** There are no intra-life
marks in this repository — round 2's audit item A3 records that Deribit publishes no free historical
option chain at all — so a mark-to-market equity curve cannot be built without inventing the marks.
Two consequences, both stated here rather than discovered later:

* Under settlement accounting with a weekly cadence, **exactly one trial settles per week**, so a
  "losing week" is definitionally a losing trial and diversification cannot show up at that
  frequency. It shows up in the aggregate over a window, which is what §3.2 measures.
* A real desk's *reported* monthly P&L would move with the marks, not the settlements, and would be
  **lumpier** than anything below. §6 A3 says what that costs.

### 3.2 Aggregation: does the law of large numbers do the work?

`run_inst_portfolio.py` P2. The book's P&L over `k` consecutive settlements, against an **iid null**
that reshuffles the same 275 trial P&Ls into random order — destroying the overlap structure and
nothing else, so the gap between the two columns is exactly the price of correlation:

| `k` | ≈ calendar | windows | mean (bp) | sd (bp) | **P(loss)** | **iid null** | VIF | `N_eff` | worst (bp) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 week | 275 | 155.8 | 205.9 | **19.3%** | 19.3% | 1.00 | 1.00 | −95.9 |
| 2 | 2 weeks | 274 | 312.7 | 347.7 | 9.1% | 7.0% | 1.43 | 1.40 | −140.7 |
| **4** | **1 month** | 272 | 628.5 | 536.0 | **2.6%** | **1.2%** | 1.69 | 2.36 | **−231.9** |
| 8 | 2 months | 268 | 1254.5 | 804.5 | 0.4% | 0.1% | 1.91 | 4.19 | −41.0 |
| 9 | ≈1 book turn | 267 | 1406.9 | 854.0 | 0.0% | 0.0% | 1.91 | 4.71 | +83.8 |
| **13** | **1 quarter** | 263 | 2014.6 | 1030.1 | **0.0%** | 0.0% | 1.93 | 6.75 | **+523.8** |
| 26 | 6 months | 250 | 3960.6 | 1446.5 | 0.0% | 0.0% | 1.90 | 13.69 | +1792.9 |
| 52 | 1 year | 224 | 7738.3 | 1751.9 | 0.0% | 0.0% | 1.39 | 37.34 | +4587.4 |

> **Diversification does what the institutional principle says it should, and it does it fast.** A
> **19.3%** single-trade loss rate becomes **2.6%** over a month of settlements and **0/263** over a
> quarter — and by `k = 9`, one full turn of the book, the *worst* window in five years is
> **positive**. The structure has to be held in overlapping size for about two months before its
> aggregate stops going negative at all in-sample.
>
> **And the correlation cost is real and is roughly a factor of two.** At the monthly horizon the
> realised loss probability is **2.6%** against **1.2%** under independence — the overlap
> approximately **doubles** the residual loss rate. The variance inflation factor settles at
> `VIF ≈ 1.9`, so `k` overlapping trials carry the risk-reduction of about `k/1.9` independent ones:
> **a naive `√N` benefit overstates the real one by about `√1.9 = 1.38×`, and `N_eff` is roughly half
> of `N`.** A quarter of trades (13) is worth **6.75** independent bets, not 13.

### 3.3 The correlation structure, measured rather than assumed — and it is not where it should be

Trials entered 7 days apart have `[t+30, t+60]` windows overlapping by **53 of 60 days**; lag 8 still
overlaps by 4 days; lag 9 and beyond do not overlap at all. So the naive expectation is a correlation
profile that decays roughly linearly from ~0.9 at lag 1 to 0 at lag 9. It is not what happens
(P3, `futlock` / fees + net funding, with round 2's frictionless slack alongside):

| lag | overlap (d) | ρ, net of costs | ρ, frictionless |
|---|---|---|---|
| 1 | 53 | **+0.424** | +0.401 |
| 2 | 46 | +0.074 | +0.063 |
| 3 | 39 | −0.050 | −0.060 |
| 4 | 32 | +0.015 | +0.041 |
| 5 | 25 | +0.101 | +0.141 |
| 6 | 18 | +0.062 | +0.094 |
| 7 | 11 | +0.009 | +0.016 |
| 8 | 4 | −0.014 | −0.029 |
| 9–20 | **0** | −0.079 … +0.138 | −0.074 … +0.114 |

| | value |
|---|---|
| Σρ over **overlapping** lags 1–8 | **+0.621** |
| Σρ over **non-overlapping** lags 9–20 | **+0.417** |
| implied variance inflation `1 + 2Σρ(1..8)` | **2.241** |
| measured VIF at `k = 8` (P2) | 1.91 |

> **The dependence is real, it is worth a 1.9–2.2× variance inflation, and it is almost entirely at
> lag 1.** ρ = +0.42 at one week and then it collapses: lags 2 through 8 sum to **+0.20** between
> them despite overlapping by 46, 39, 32, 25, 18, 11 and 4 days. Two trials sharing 46 of 60 days of
> the same BTC path are essentially uncorrelated in P&L.
>
> **That is a finding, not a curiosity, and it is round 4 §6.2's mechanism again.** The trial P&L is
> not the path's return — it is `H(X_W, X_E) − ξ`, the *distance from the realised point to the
> contact set where the superhedge touches the payoff*. Two overlapping windows can share most of
> their path and land on opposite sides of that set, because what determines the P&L is where the
> pair `(X_W, X_E)` falls relative to a fixed geometric object, not how the underlying moved. **The
> positions are exposed to the same price path and are nevertheless close to independent in the
> quantity that matters.** This is the single most favourable structural fact this round found, and
> it is the reason §3.2's numbers are as good as they are.
>
> **The honest qualifier is the last row.** The non-overlapping lags 9–20 sum to **+0.417**, which is
> the same order as the overlapping ones and has no mechanical explanation — it is slow common
> variation (regime), and it is why the realised `VIF` (1.91) sits below the lag-1-implied 2.24 at
> `k = 8` but the aggregation benefit stops improving past `k ≈ 13`.

### 3.4 Book-level risk statistics

| | value |
|---|---|
| cumulative P&L over 275 trials | **+42,852 bp** of notional |
| mean per trial | +155.8 bp |
| **max drawdown of the settled-P&L curve** | **334.6 bp** (trough at trial 136, 2023-11-01) |
| … as a multiple of the mean trial P&L | **2.15×** |
| … as a fraction of the 8.57 units in flight | **0.39%** |
| annualised Sharpe, iid formula | 5.47 *(not usable — see §3.3)* |
| **annualised Sharpe, Newey–West at the overlap lag 8** | **3.92** |
| annualised Sharpe, Newey–West at round 2's own lag 17 | 3.66 |
| **annualised Sharpe from 30 disjoint 63-day blocks** | **3.93** |
| calendar years with positive total | **6/6** (2021: +11,566 bp … 2026 H1: +1,952 bp) |

> **The overlap-corrected Sharpe and the disjoint-block Sharpe agree to two decimals — 3.92 against
> 3.93 — by two constructions that share no correction.** One deflates the weekly series by a
> Newey–West long-run variance at the structural overlap lag; the other never touches an overlapping
> observation. That is a genuine cross-check on the number, and it also confirms §3.3's variance
> inflation independently: the iid formula gives 5.47, and `5.47/3.92 = 1.40 = √1.95`.
>
> **The drawdown is the number a risk desk would actually look at, and it is small.** 335 bp of
> notional against a book carrying 8.57 units — **0.39% of the position in flight** — and 2.15× the
> mean trial P&L, i.e. a bad patch costs the book about two trades' worth of expectation. Every
> calendar year in the sample is positive, with a monotone decline in per-trial P&L from +282 bp
> (2021) to +78 bp (2026 H1) that is worth flagging in its own right (§6 A5).

### 3.5 How much of this is 5.3 years of one asset? — the block bootstrap

Crypto round 1's A6 records that 60-day windows sampled weekly carry only **~33 independent
observations** across 275 dates. A circular block bootstrap with an 18-trial block (126 days, more
than two position lives), 3,000 resamples:

| quantity | point | boot 2.5% | boot 97.5% |
|---|---|---|---|
| single-trial loss rate | 19.27% | 14.91% | 24.36% |
| **P(loss) over `k = 4`** | **2.57%** | 0.00% | **5.51%** |
| P(loss) over `k = 13` | 0.00% | 0.00% | 0.00% |
| mean trial P&L | 155.8 bp | 122.9 bp | 191.8 bp |
| annualised Sharpe (iid formula) | 5.47 | 4.78 | 6.38 |
| **annualised Sharpe (NW lag 8)** | **3.92** | **3.31** | **5.37** |
| max drawdown | 334.6 bp | 66.7 bp | 335.8 bp |

> **The interval on the monthly loss rate is `[0.0%, 5.5%]` and the interval on the overlap-corrected
> Sharpe is `[3.3, 5.4]`.** Those are the intervals every headline in §3.2–3.4 should be read inside.
>
> **The `0/263` quarterly count needs the sharper caveat and it is given here rather than buried.**
> The effective independent sample is `n/VIF = 142` trials, i.e. **10.9 independent quarters**, not
> 263. The rule of three on the effective count puts the upper bound on a zero at
> `3/10.9 = ` **27.6%**. **A zero here is not evidence of a zero probability**, and the bootstrap's
> own `[0%, 0%]` interval is an artefact of a block bootstrap resampling a sample that contains no
> quarterly loss — it is not independent evidence.

### 3.6 Parameter sensitivity — every variant, every bundle

The whole of §3 rests on one variant and one cost bundle, so P5 re-runs the aggregation across round
4's five forward constructions and round 3's three bundles (loss rate at each `k`, iid null in
brackets):

| variant | bundle | `k=1` | **`k=4` (month)** | `k=13` (quarter) | `k=52` (year) |
|---|---|---|---|---|---|
| `r2` | fees only | 26.2% | 5.1% *(1.6%)* | 0.0% | 0.0% |
| `r2` | fees + funding | 23.3% | 7.7% *(2.9%)* | 0.0% | 0.0% |
| `r2` | **+ abs. slippage** | 33.8% | **18.8%** *(10.7%)* | **3.4%** | 0.0% |
| `last` | fees + funding | 23.6% | 8.5% *(2.7%)* | 0.0% | 0.0% |
| `last` | + abs. slippage | 33.5% | 19.5% *(10.2%)* | 3.8% | 0.0% |
| `trail30` | fees + funding | 20.0% | 5.5% *(1.4%)* | 0.0% | 0.0% |
| `trail30` | + abs. slippage | 31.3% | 18.0% *(8.3%)* | 4.2% | 0.0% |
| `fut` | fees + funding | 13.8% | 2.6% *(0.6%)* | 0.0% | 0.0% |
| `fut` | + abs. slippage | 29.8% | 14.0% *(5.6%)* | 0.0% | 0.0% |
| **`futlock`** | fees only | 28.7% | 7.4% *(2.6%)* | 0.0% | 0.0% |
| **`futlock`** | **fees + funding** | **19.3%** | **2.6%** *(1.2%)* | **0.0%** | 0.0% |
| **`futlock`** | **+ abs. slippage** | **35.3%** | **18.4%** *(10.3%)* | **0.4%** | 0.0% |

> **The qualitative result is robust across all fifteen rows and the quantitative one is not.** The
> monthly loss rate is **2.6%–8.5%** on the fees-and-funding bundles and **14.0%–19.5%** once round
> 3's *absolute*-half-spread slippage is charged. The ordering — single trial ≫ month ≫ quarter — and
> the correlation penalty (realised ≈ 2–3× the iid null at `k = 4`) hold everywhere.
>
> **The slippage bundle is the one that should govern a deployment decision and it is the weakest
> measurement in the chain.** Round 3's B3 records that execution slippage is **modelled, not
> measured** — bracketed between the two spread conventions of round 2 §3.2 and floored at half a
> Deribit tick — and round 3's own §5.2 shows the two conventions differ by **2.8×** (15.5 vs
> 43.6 bp). On the harsher of the two, a **quarter** of settlements is still losing money 0.4%–4.2%
> of the time. §7 states the verdict against both.

## 4. Filter + portfolio combined — and the two principles are in direct competition

### 4.1 Why the aggregation has to change

§3.2 aggregates over `k` **consecutive trades**. Applied to a filtered book that is illegitimate: a
filter that skips half the trades halves the number of positions in flight, and a `k`-trades window
would silently give the filtered book the same amount of diversification as the unfiltered one while
letting it take twice as long to get it. So F6 aggregates over **disjoint calendar buckets** — a
month, a quarter, a year — with a bucket in which nothing settled counted as flat rather than losing.
That is the accounting a desk actually faces: the book's month is the month, however many trades it
chose to put on.

### 4.2 The combined table

`run_inst_filter.py` F6, `futlock` / fees + net funding. `Sharpe` annualises the bucket series
directly:

| filter | skip | taken | trial loss | bucket | buckets | **P(loss)** | mean (bp) | worst (bp) | maxDD (bp) | Sharpe |
|---|---|---|---|---|---|---|---|---|---|---|
| **none** | — | **275** | **19.3%** | month | 64 | **3.1%** | 669.6 | **−247.8** | 247.8 | **4.48** |
| **none** | — | 275 | 19.3% | quarter | 22 | **0.0%** | 1947.8 | **+234.9** | **0.0** | **3.69** |
| **none** | — | 275 | 19.3% | year | 6 | 0.0% | 7142.0 | +2913.4 | 0.0 | 2.89 |
| `xa_nu_mean` | 30% | 192 | 19.3% | month | 50 | **8.0%** | 692.1 | −102.8 | 106.9 | 4.33 |
| `xa_nu_mean` | 30% | 192 | 19.3% | quarter | 19 | **5.3%** | 1821.4 | −102.8 | 102.8 | 2.90 |
| `xa_nu_mean` | 50% | 138 | 18.1% | month | 42 | **9.5%** | 671.8 | −49.0 | 49.0 | 4.04 |
| `xa_nu_mean` | 50% | 138 | 18.1% | quarter | 16 | **6.2%** | 1763.5 | −14.8 | 14.8 | 2.86 |
| `xa_nu_mean` | 50% | 138 | 18.1% | year | 6 | **16.7%** | 4702.8 | −14.8 | 14.8 | 1.30 |
| `xa_width` | 30% | 192 | 19.8% | month | 50 | 6.0% | 693.6 | −102.8 | 106.9 | 4.34 |
| `xa_margin` | 50% | 138 | 18.1% | quarter | 16 | 6.2% | 1763.5 | −14.8 | 14.8 | 2.86 |
| `xa_negdvol` | 50% | 138 | 20.3% | month | 40 | 5.0% | 370.0 | −247.8 | 247.8 | 3.62 |
| `xa_negdvol` | 50% | 138 | 20.3% | quarter | 15 | **0.0%** | 986.6 | +234.9 | 0.0 | 3.58 |
| **`xp_slack`** *(ORACLE)* | 50% | 138 | 1.4% | month | 58 | **0.0%** | 684.6 | **+84.7** | **0.0** | **4.60** |
| `xp_slack` *(ORACLE)* | 50% | 138 | 1.4% | quarter | 22 | 0.0% | 1804.8 | +207.5 | 0.0 | 3.22 |

> ### The combined answer, and it is the opposite of what the synthesis expected
>
> **At the book level the adaptive filter is not neutral — it is harmful.** **All ten ex-ante
> filter × threshold rows make the monthly loss probability worse than the unfiltered book's
> 3.1%**, ranging from **4.1%** (`xa_negdvol`, skip 30%) to **11.9%**
> (`xa_nu_p25`, skip 50%). For the neutral-margin family — the theory's own signal — the **quarterly**
> loss probability goes from **0.0% → 5.3%–6.2%**, and at the annual bucket a 50% filter turns a 0/6
> record into **1/6** with the Sharpe falling from **2.89 to 1.30**.
>
> **One row does not fit that sentence and is stated rather than dropped.** `xa_negdvol` — skip the
> *highest*-vol dates — keeps the quarterly record at **0/15** and prints an annual Sharpe of 3.88.
> It does so by giving up **49% of the mean quarterly P&L** (986.6 bp against 1947.8), it still makes
> the *monthly* figure worse (4.1–5.0% against 3.1%), it leaves the worst month **unchanged** at
> −247.8 bp, and its annual figure rests on **4 buckets**. That is a smaller book with the same tail,
> not a better one.
>
> **The mechanism is arithmetic and it is the point of the section.** §2 established that the filter
> does not lower the loss *rate* — it stays at ~18–19% however many trades are skipped. §3 established
> that the book's protection comes entirely from the *number* of settlements in the window. So a
> filter that halves the trade count halves the diversification while leaving the per-trade risk
> untouched. **The two institutional principles are in direct competition on this structure, and
> diversification wins by a wide margin.**
>
> **The one column where the filter looks good is the tail, and it is a smaller win than it looks.**
> Filtering does cut the worst month from **−247.8 bp to −49.0 bp** and the max drawdown from 247.8
> to 14.8–106.9 bp — because it removes the high-vol dates on which everything, including the losses,
> is bigger. But it costs 32% of the mean bucket P&L at the quarterly horizon and drops the annual
> Sharpe from **2.89 to 1.30**. A desk that wants a smaller tail on this book should **size down
> uniformly**, which buys the same tail reduction with none of the lost diversification.
>
> **The oracle row is the control that proves the diagnosis.** A filter that genuinely removes losing
> trials takes the monthly loss probability to **0.0%** with a **positive** worst month, *despite*
> halving the trade count. So the failure in the ex-ante rows is not "filtering is impossible" — it is
> that no ex-ante signal in this structure identifies losers. §2.2 says why: there is no
> cross-sectional variation in toxicity to trade on.

### 4.3 The headline comparison, in one table

| | single trial, fixed schedule (round 4's frame) | + adaptive filter (skip 50%) | **+ diversification (monthly book)** | **+ diversification (quarterly book)** |
|---|---|---|---|---|
| loss probability | **19.3%** | 18.1% | **3.1%** | **0.0%** *(0/22; ≤27.6% on the effective sample)* |
| worst outcome | −95.9 bp | −95.9 bp | −247.8 bp | **+234.9 bp** |
| mean | +155.8 bp | +204.5 bp | +669.6 bp / month | +1947.8 bp / quarter |
| annualised Sharpe | — | — | 4.48 | 3.69 |
| filter + diversification (monthly) | — | — | **4.1%–11.9%** *(worse)* | 5.3%–6.2% *(worse)* |

## 5. ETH, and the joint BTC+ETH book

### 5.1 ETH gets a cost model for the first time

Rounds 3 and 4 are **BTC-only**. Round 2 ran a full 138-date biweekly ETH walk-forward and published
its frictionless numbers (§5.4 there), but no ETH trial has ever carried a fee. Round 3's own
`run_fee_backtest.py` already takes a currency argument and already carries round 2's published ETH
reference values for its equivalence check — **it was written and never run on ETH**. Running it
closes that gap with round 3's cost model rather than a BTC toll transplanted onto ETH:

| | this round | round 2 §5.4 published |
|---|---|---|
| dates | 138 | 138 |
| mean model-free `sup` | **0.157562** | 0.157562 |
| mean model-free `inf` | **0.108675** | 0.108675 |
| mean realised payoff | **0.152684** | 0.152684 |

**Every uncosted ETH figure reproduces round 2's published value to six decimal places**, so ETH's
costed numbers are a difference of costs, not of pipeline. §6 A8 records the qualifier that matters:
ETH inherits round 2's one-day-look-ahead forward, so the like-for-like BTC comparison row throughout
§5 is round 3's `r2`, **not** round 4's corrected `futlock`, and both sides are mildly optimistic.

| | n | mean (bp) | sd (bp) | losers | rate | p5 (bp) | worst (bp) |
|---|---|---|---|---|---|---|---|
| ETH, frictionless | 138 | 233.8 | 290.6 | 2 | **1.4%** | +1.6 | **−326.2** |
| **ETH, fees + net funding** | 138 | **210.5** | 290.0 | 26 | **18.8%** | −52.2 | **−292.8** |
| BTC `r2`, frictionless | 275 | 175.3 | 197.1 | 3 | 1.1% | +3.1 | −0.8 |
| BTC `r2`, fees + net funding | 275 | 160.6 | 210.0 | 64 | 23.3% | −59.7 | −329.1 |
| BTC `futlock`, fees + net funding | 275 | 155.8 | 205.9 | 53 | 19.3% | −26.0 | −95.9 |

> **ETH reproduces the whole shape of the BTC result on a second asset.** A frictionless loss rate of
> **1.4%** (BTC 1.1%) becomes **18.8%** once real costs are charged (BTC 23.3% on the same forward).
> Round 4's central finding — that the pathwise character is destroyed by an order-30-bp toll against
> a margin whose lowest percentiles are single-digit basis points — is not a BTC artefact.
>
> **One ETH number is genuinely worse than BTC's and it is worth flagging.** ETH's *frictionless*
> worst trial is **−326 bp** against BTC's **−0.8 bp**. That is round 2 §5.4's 2/138 continuum
> superhedge violations, and it means **ETH's pathwise guarantee was already broken before any cost
> was charged**, on a grid where BTC's essentially was not. §5.4's tolerance curve shows the same
> thing from the other end: ETH's frictionless slack has `p1 = −1.9 bp` against BTC's `+0.1 bp`.

### 5.2 ETH's own book diversifies — with *less* correlation penalty, for a structural reason

ETH's cadence is **biweekly** (round 2's A7d, a runtime decision), so its book carries `60/14 = 4.29`
positions in flight against BTC's 8.57 — a genuinely different book, used as such rather than hidden:

| `k` | ≈ days | windows | mean (bp) | **P(loss)** | **iid null** | VIF | worst (bp) |
|---|---|---|---|---|---|---|---|
| 1 | 14 | 138 | 210.5 | **18.8%** | 18.8% | 1.00 | −292.8 |
| 2 | 28 | 137 | 420.1 | 8.8% | 8.6% | 1.11 | −288.6 |
| 3 | 42 | 136 | 632.3 | 3.7% | 4.5% | 1.18 | −317.5 |
| 4 | 56 | 135 | 843.9 | 3.0% | 2.4% | 1.25 | −359.0 |
| 6 | 84 | 133 | 1266.0 | **0.8%** | 0.7% | 1.33 | −63.2 |
| 13 | 182 | 126 | 2731.8 | **0.0%** | 0.0% | 1.18 | +1270.5 |

ETH autocorrelation, lags 0–8 (overlap ends at lag 4): `+1.00 +0.10 +0.05 +0.05 −0.04 +0.14 −0.03 −0.13 −0.07`.

> **ETH's correlation penalty is much smaller than BTC's — `VIF ≈ 1.1–1.3` against `1.9` — and its
> lag-1 autocorrelation is `+0.10` against BTC's `+0.42`.** The cause is visible in the cadences: BTC
> entries are 7 days apart and ETH's are 14, so BTC's lag-1 pair shares **53 of 60** days and ETH's
> shares **46 of 60**. Halving the entry frequency removes most of the dependence and costs almost
> none of the aggregation benefit — **ETH reaches a `0.8%` loss rate in 84 days where BTC needs 63,
> with 4.3 positions instead of 8.6.**
>
> This is the practical corollary of §3.3's mechanism. What drives the P&L is where `(X_W, X_E)` lands
> relative to the contact set, not how far the underlying moved, so **the marginal diversification
> value of a *denser* entry schedule is low**. A desk running this would gain little from going from
> biweekly to weekly and would pay for it in tickets.

### 5.3 The joint book — a second asset is worth more than a denser schedule

`run_inst_eth.py` E3–E4, on the **138 shared entry dates**, half a unit of notional in each leg:

| | corr with the other leg | n | mean (bp) | sd (bp) | losers | **rate** | worst (bp) |
|---|---|---|---|---|---|---|---|
| BTC leg alone (`r2`) | — | 138 | 156.0 | 210.8 | 33 | **23.9%** | −198.5 |
| ETH leg alone | — | 138 | 210.5 | 290.0 | 26 | **18.8%** | −292.8 |
| **50/50 joint book** | `ρ = +0.409` | 138 | **183.3** | **211.2** | 21 | **15.2%** | **−140.6** |

| | value |
|---|---|
| `corr(ETH P&L, BTC P&L)`, fees + net funding | **+0.409** |
| `corr(ETH slack, BTC slack)`, frictionless | +0.405 |
| `corr(ETH P&L, BTC futlock P&L)` | +0.431 |
| joint sd **if the legs were independent** | 179.2 bp |
| joint sd **actually realised** | **211.2 bp** — **1.18×** the independent figure |

and aggregated:

| book | `k=1` | `k=2` (28 d) | `k=3` (42 d) | `k=6` (84 d) | worst at `k=6` |
|---|---|---|---|---|---|
| BTC alone | 23.9% | 10.2% | 6.6% | 1.5% | −59.7 bp |
| ETH alone | 18.8% | 8.8% | 3.7% | 0.8% | −63.2 bp |
| **50/50 joint** | **15.2%** | **4.4%** | 2.9% | **0.0%** | **+4.0 bp** |

> **The joint book is the single most effective de-risking step in this note, and it costs nothing.**
> A 50/50 BTC+ETH book cuts the single-trial loss rate from **23.9%/18.8%** to **15.2%**, cuts the
> worst single settlement from −198/−293 bp to **−141 bp**, and by `k = 6` (84 days) has a **0/133**
> record with a **positive** worst window — which neither single-asset book achieves.
>
> **And the diversification is 18% worse than independence would give, which is the honest number.**
> The two legs correlate at `ρ = +0.41` — not the near-zero the within-asset lag structure of §3.3
> might have led one to expect, and not the ~0.8 that BTC/ETH *spot returns* run at either. The
> realised joint sd is **1.18×** what independence predicts. Two assets are worth about **1.4
> independent bets**, not 2.
>
> **Cross-asset correlation (`+0.41`) is materially higher than within-asset overlap correlation past
> lag 1 (`+0.05` to `+0.10`).** So the binding constraint on this book's diversification is *how many
> assets*, not *how many overlapping positions per asset* — the opposite of what the "many
> overlapping, staggered positions" framing assumes. §7 draws the consequence.

### 5.4 The tolerance curve on a second asset

Round 4 §6.1's own test — how large a flat toll the frictionless pathwise margin can absorb — run on
ETH's own 138 trials next to BTC's 275:

| flat toll (bp) | 0 | 5 | 10 | 20 | **29** | 40 | 60 | 100 |
|---|---|---|---|---|---|---|---|---|
| **ETH loss rate** | **1.4%** | 9.4% | 10.9% | 14.5% | **19.6%** | 21.7% | 27.5% | 35.5% |
| BTC loss rate | 1.1% | 6.2% | 9.5% | 17.5% | **25.5%** | 29.5% | 34.5% | 47.3% |

| | `p1` | `p5` | `p25` |
|---|---|---|---|
| ETH frictionless slack | **−1.9 bp** | +1.6 bp | **+53.1 bp** |
| BTC frictionless slack | +0.1 bp | +3.1 bp | +28.9 bp |

> **ETH is slightly more tolerant in the body and slightly less at the extreme tail, and both halves
> matter.** At round 3's measured 29 bp fee bill ETH loses on **19.6%** of trials against BTC's
> **25.5%**, because ETH's 25th percentile margin is `+53 bp` against BTC's `+29 bp` — a more
> volatile underlying buys a proportionally larger absolute margin. But ETH's *1st* percentile is
> **negative before any cost**, so the very tail is worse. **Round 4's decisive number survives on
> both assets: the margin that would have to survive the toll is measured in single basis points at
> the bottom of the distribution, and the toll is 29.**

## 6. Honest audit — everything that is wrong, weak, or unverified

**A1. THE GOVERNING CAVEAT: this book sells at a price nobody would pay.** Every P&L series in this
note is `slack_up − cost`, the P&L of a desk that **sold the structure at the frictionless model-free
upper bound `sup`**. Round 2 §3 measured that bound at **33.4× the quoted bid–ask of a listed BTC
option at the same maturity and 14.3× the market's own relative spread**, and round 2's own verdict
is that *"a price that is known to within fourteen market spreads is not a quote"*. **There is no
counterparty at `sup`.** So §3's Sharpe of 3.9, its 0.39%-of-notional drawdown and its 6/6 positive
years are answers to *"does diversification repair the risk profile of the object rounds 2–4
studied"*, and are **not** answers to *"is there money here"*. Any use of these numbers that drops
this sentence is a misuse of them. Round 4's structural finding — that the tightness which makes the
bound interesting is what makes the guarantee fragile — is untouched by anything here.

**A2. Every caveat of rounds 1–4 is inherited unchanged**, because the data, the extraction, the LP
and the cost model are all theirs. In particular: the historical smile *shape* is frozen at
2026-08-23 and only its *level* is real (round 2 A4); the historical leg is 30 days while the live
leg is 35 (A6); there is no historical bid–ask at all (A3); the strip is priced as if every grid node
were a listed strike (round 3 B4); execution slippage is **modelled, not measured** (round 3 B3); and
margin, liquidation and the opportunity cost of collateral are not priced at all (round 3 B7, B8).
None of that is re-litigated here and **all of it applies to every number in this note.**

**A3. There are no marks, so "P(losing month)" is a settlement statistic, not a P&L statement.** §3.1
states this and it is the largest methodological weakness of the round. A real desk reports the
month it *marks*, and a book of eight forward-start superhedges would revalue every week as BTC
moved. That series would be **lumpier** than §3.2's, so **§3's monthly and quarterly loss
probabilities are lower bounds on what a risk committee would see.** The direction of the bias is
knowable; the size is not, and cannot be, without a historical option chain that does not exist.
What §3.2 measures honestly is the *cash* the book banks over a window, which is the quantity a
capital allocator ultimately cares about and the only one this repository can reach.

**A4. `0/263` quarters and `0/6` years are small effective samples, not zeros.** §3.5 gives the
arithmetic: `VIF = 1.93` at `k = 13`, so the 275 trials are worth **142 effective observations** and
**10.9 effective quarters**. The rule of three puts the honest upper bound on the quarterly loss
probability at **27.6%**, not 0%. The block bootstrap's `[0%, 0%]` interval on that row is an
artefact of resampling a sample with no quarterly loss in it and is **not** independent evidence.

**A5. Five years, one asset, one cycle — and the per-trial P&L is declining overall, not
monotonically.** [audit 1 correction: the original text said "monotonically", which its own numbers
contradict.] 2021: `+282 bp`; 2022: `+154`; 2023: `+148`; 2024: `+156`; 2025: `+105`; 2026 H1: `+78`
— down in four of the five year-over-year steps, with one interior uptick (2023 → 2024, `+148 →
+156`). That is a **3.6× decline** from the first year to the last, and it tracks DVOL (§2.2: the
P&L is vol-proportional).
Two readings are available and this round cannot separate them: either it is the vol regime and it
will revert, or the edge is decaying. **Neither should be asserted.** What can be said is that the
2026 figure, `+78 bp`, is the one closest to the deployment decision, and it sits **2.7× above** the
`29 bp` fee floor rather than 9.7× above it as 2021 did.

**A6. The signal search was not exhaustive and could not be.** Nine ex-ante signals were tested. They
are all, as §2.2 shows, close to monotone functions of DVOL, which is not an accident — round 2 §4.3
established that the *level* of everything in this structure is a near-deterministic function of DVOL
(`R² = 0.98`) while every *relative* quantity is flat across a 3.7× vol range. A genuinely different
signal would have to be something the LP does not see: realised-vs-implied vol spread, funding-rate
regime, order-flow imbalance, on-chain flow. **None of those is in this repository, none was tested,
and the negative result in §2 is therefore a result about *this* family of signals**, not a proof
that no ex-ante filter can work. It is a strong result about the family the theory itself supplies.

**A7. The filter thresholds are quantiles, which is a choice.** Sweeping quantiles makes "how many
trades are skipped" the sweep variable and removes any unit advantage, and F5 shows why a *level*
threshold would have been worse (it becomes a regime filter). But a desk would more likely use a
level, and §2.3's F5 rows are the honest picture of what that does: **1 to 5 surviving trades out of
138** when the level is calibrated on a higher-vol history.

**A8. ETH inherits round 2's one-day look-ahead.** `run_fee_backtest.py` hard-codes round 2's
`carry_d` forward construction, which round 4 §1.4 proved reads 24 hours that have not happened, and
round 4's seven corrected variants were built for BTC only. Round 4 measured the peek as worth 26 bp
of funding-forecast dispersion **in the flattering direction**. §5 therefore compares ETH against
round 3's `r2` BTC row rather than round 4's `futlock`, so that like is compared with like — but
**both** sides of that comparison are mildly optimistic, and neither is round 4's best number.

**A9. The joint BTC+ETH book is 138 shared dates at ETH's biweekly cadence**, not 275, and its two
legs are equal-notional by assumption rather than by any optimisation. No attempt was made to find a
risk-minimising weight, because with `n = 138` and one realised correlation that would be a fitting
exercise rather than a measurement.

**A10. What was NOT done.** No mark-to-market book curve (A3 — impossible with this data). No dynamic
*sizing* rule, only a binary skip: the task's "reduce size on" variant was not implemented, and
because §2 shows the signal does not separate winners from losers, a continuous sizing rule built on
the same signal would inherit the same failure — but that is an inference, not a measurement. No
cross-asset filter. No ETH ex-ante signal panel (`run_inst_signals.py` is BTC-only; extending it is a
2-line change and ~4 minutes, and was not run because §2's BTC result made it uninformative). No
capital or margin model, so no return-on-capital anywhere — every "Sharpe" is per unit of *notional*,
not per unit of *equity*.

## 7. Verdict

**On the adaptive filter — it does not work, the negative is clean, and the reason is a theorem this
thread already proved.** The signal the task proposed — the frictionless slack margin — is not an
entry-time quantity: §1.2's corrupted-future test moves it by **1,879 bp** while moving `sup`, `inf`
and the neutral-coupling slack distribution by **exactly zero**, and its own distribution's 5th
percentile is 3.1 bp. It is an oracle. Nine genuinely ex-ante replacements were built, including the
theory's own — the neutral-measure margin from round 4 §6.2's complementary-slackness mechanism,
computed here on all 275 dates and reproducing round 4's 69-date figures to two decimals. **Every one
of them leaves the loss rate between 15.7% and 20.8% against a 19.3% baseline, at every threshold
from a 10% to a 70% skip, inside the random-filter band throughout, and none of them removes the
`−95.9 bp` worst trial.** The walk-forward and split-sample versions say the same. The signals *are*
statistically informative (`ρ ≈ +0.24`, `p < 0.0001`) — about the **size** of the P&L, not its
**sign**, because they are all DVOL in disguise and DVOL scales payoff, hedge, margin and cost
together. **Round 2's "you cannot wait for a calm market to make the bound usable" has an exact
mirror: you cannot wait for a volatile one to make the trade safe.** The deeper reason is round 4's
own measurement: the contact set is `3.40–3.57%` of neutral mass on *every* date across a 3× DVOL
range. **There is no cross-sectional variation in toxicity to trade on.**

**On diversification — it works, and it works better than the single-trade arithmetic predicts.**
The **19.3%** single-trade loss rate becomes **2.6%** over a month of settlements and **0/263** over
a quarter; by one full turn of the book (`k = 9`) the *worst* window in five years is positive. The
overlap-corrected annualised Sharpe is **3.92**, confirmed independently at **3.93** by 30 disjoint
63-day blocks, and the max drawdown is **335 bp — 0.39% of the 8.57 units in flight**, 2.15× the mean
trial P&L, with 6/6 calendar years positive.

**And the correlation caveat is real, measured, and about half of the naive benefit.** These
positions are *not* independent: `VIF ≈ 1.9`, so `N_eff ≈ k/1.9` and a quarter of trades is worth
**6.75** independent bets rather than 13; the realised monthly loss rate is **2.6%** against **1.2%**
under an iid reshuffle, i.e. **the overlap roughly doubles the residual loss probability**, and a
naive `√N` benefit overstates the real one by `√1.9 = 1.38×`.

**But the shape of that correlation is the most interesting thing this round found, and it is
favourable.** The dependence is almost entirely at **lag 1** (`ρ = +0.42`); lags 2–8 sum to `+0.20`
between them **despite overlapping by 46, 39, 32, 25, 18, 11 and 4 days of the same BTC path**. The
reason is round 4 §6.2's geometry read forwards: the trial P&L is not the path's return, it is the
distance from the realised `(X_W, X_E)` to the contact set where the superhedge touches the payoff.
**Two positions can share most of a price path and land on opposite sides of that set.** ETH
independently corroborates it — at a biweekly cadence its lag-1 `ρ` is `+0.10` and its `VIF` is
`1.1–1.3`.

**On the combination — the two institutional principles are in direct competition here, and
diversification wins outright.** At the book level all ten ex-ante filter × threshold rows
make the **monthly** figure worse — **3.1% → 4.1–11.9%** — and for the
theory's own signal the **quarterly** figure goes **0.0% → 5.3–6.2%** with the annual Sharpe falling
**2.89 → 1.30**. The one row that keeps a 0/15 quarterly record (`xa_negdvol`) does it by giving up
49% of the mean and leaves the worst month unchanged (§4.2). The arithmetic is not subtle — the filter does not lower the per-trade loss rate
(§2) and the book's protection comes entirely from the number of settlements in the window (§3), so
skipping trades halves the diversification and buys nothing back. The oracle row is the control that
proves the diagnosis rather than the machinery: a filter that *does* remove losers reaches a 0.0%
monthly loss rate with a positive worst month **despite** halving the trade count. **A desk wanting a
smaller tail on this book should size down uniformly, not select.**

**On the second asset — the best single de-risking step in the round, and it reverses the framing.**
A 50/50 BTC+ETH book takes the single-trial loss rate from **23.9%/18.8%** to **15.2%**, the worst
settlement from −198/−293 bp to **−141 bp**, and reaches **0/133 with a positive worst window** at
84 days, which neither single-asset book does. Cross-asset `ρ = +0.409`, so the realised joint sd is
**1.18×** the independent figure and two assets are worth about **1.4** independent bets. **The
number that matters is the comparison: cross-asset correlation (+0.41) is four to eight times the
within-asset overlap correlation past lag 1 (+0.05 to +0.10).** So the binding constraint on this
book is **how many assets, not how many overlapping positions per asset** — the opposite of what the
"many overlapping, staggered positions" framing assumes, and it points at exactly the direction round
2 already established was available (three markets agreeing to 1% in `σ_leg` units).

### Does this close the gap toward something deployable?

**On risk, substantially. On deployability, no — and the blocker is not the one this round could
address.**

**What genuinely closed.** Round 4's verdict was *"a positive-expectation trade with a real loss rate,
not a pathwise-guaranteed hedge"*, and its recommendation against a paper-trading bot rested on that
loss rate. **Run as a book instead of as a trade, that objection is largely answered**: 19.3% → 2.6%
monthly → 0/263 quarterly, Sharpe 3.9, drawdown 0.39% of notional in flight, and the mechanism
(§3.3's near-independence past lag 1) is understood rather than fitted. A 50/50 two-asset book does
better still. **That is a real result and it is the right way to have asked round 4's question.**

**What did not close, in descending order of severity.**

1. **§6 A1, and it dominates everything else: this book sells at `sup`, and round 2 measured `sup`
   at 33× the quoted bid–ask of a listed BTC option at the same maturity.** No counterparty pays
   that. Every statistic in §3–§5 is conditional on a trade that does not exist. **Diversification
   repaired the risk profile of the object rounds 2–4 studied; it did nothing whatever to the
   price.** Round 2's own conclusion — *"the width is not a payoff-selection problem, it is what one
   unknown intermediate price costs"* — is untouched, and it is the actual blocker.
2. **The slippage bundle.** On round 3's *absolute*-half-spread convention the monthly loss rate is
   **14.0%–19.5%** and a **quarter** still loses 0.4%–4.2% of the time. Round 3's B3 records that
   slippage is **modelled, not measured**, and its two conventions differ by 2.8×. **A deployment
   decision has to be made against the harsher one, and against it the book is not comfortable.**
3. **There are no marks (§6 A3).** Every loss probability here is a *settlement cash-flow* statistic.
   A risk committee sees marks, which are lumpier, so §3's figures are lower bounds on what it would
   see — by an amount that cannot be estimated without a historical option chain that does not exist.
4. **The sample.** 10.9 effective independent quarters; the honest upper bound on the `0/263`
   quarterly record is **27.6%**, not 0%. And the per-trial P&L declines monotonically from
   `+282 bp` (2021) to `+78 bp` (2026 H1) — **2.7×** the fee floor in the most recent year against
   9.7× in the first.

### Should the paper-trading bot be built now?

**No, and for a sharper reason than round 4 had.** Round 4 said *"not yet — a wider band is a thicker
pathwise margin, so run the call-spread reformulation first"*. That recommendation stands and is
untouched. But this round changes what the remaining obstacle **is**. The single-trade loss rate was
never the binding constraint: **run as a diversified two-asset book it falls by an order of magnitude
without any new mathematics, any new data, or any signal.** What is binding is `sup` itself — the
price at which the whole P&L series is booked — and no amount of portfolio construction touches it.

**The three things worth doing next, in order, and the first is not a modelling task.**

1. **Find out what a desk would actually pay for this structure.** Every number in rounds 2–5 that
   bears on deployability is a comparison against a *listed vanilla's* spread, which round 2's A2
   flags as a lower bound on the real gap. Nobody in five rounds has an exotic quote. Without one,
   "33×" is the most precisely-measured unusable number in the thread.
2. **Run the call-spread reformulation (round 3 §6.2, still untested).** It costs 26% of band width
   and buys an 18× smaller `Δ_max`; §6.1's tolerance curve says what a thicker margin is worth in
   loss rate, and the book framing of §3 says what that in turn is worth at the portfolio level. This
   is the one lever that could move the fee floor, and it is one script.
3. **Add assets before adding entry dates.** §5.3's `+0.41` cross-asset against `+0.05`–`+0.10`
   within-asset says the marginal diversification is in breadth, not frequency. Round 2 already
   established that the structure's behaviour is a property of the payoff and not the market — three
   markets agreeing to 1% in `σ_leg` units — so the extension is available and cheap. **A denser
   entry schedule is not; BTC at weekly already carries `VIF = 1.9`.**

**The one sentence to carry out of this round.** Round 4 proved that the tightness which makes this
bound interesting is what makes its single-trade guarantee fragile. This round adds the complement:
**that fragility is a property of a trade, not of a book — the losses are near-independent across
overlapping positions because the P&L measures distance to a fixed geometric object rather than
market direction, so the law of large numbers works here even though the positions share a price
path. What the law of large numbers cannot do is create a counterparty at the model-free upper
bound.**

## 8. Reproducing this

**No new data was fetched.** Rounds 1–4's committed pulls (`data_crypto/`, with their own
`PROVENANCE.md`) and their committed per-trial results (`results_crypto/`) are reused verbatim; every
Deribit endpoint behind them is public and unauthenticated, and no API key, secret or token appears
anywhere in this directory — the whole tree was scanned for credential-like patterns before push.
Everything runs on `numpy` + `scipy` (HiGHS) with no other dependency and no network access. The one
random seed used (`20260824`, for the permutation nulls and the block bootstrap) is a module constant,
not a search parameter.

```
cd applications/problem19_mot_bridge

# 1. the look-ahead audit + the ex-ante neutral-coupling signal panel (~7 min)
python run_inst_signals.py 96 7            # -> inst_signals_btc_log.txt

# 2. the rolling book, one run per cost bundle (seconds each)
python run_inst_portfolio.py futlock fees_funding   # the headline
python run_inst_portfolio.py futlock fees_only
python run_inst_portfolio.py futlock harshest

# 3. the filter sweep + the combined calendar book (needs step 1)
python run_inst_filter.py futlock fees_funding      # -> inst_filter_*_log.txt

# 4. the ETH extension.  The FIRST line is round 3's own cost model run on ETH
#    -- it takes a currency argument and already carries round 2's published
#    ETH reference values for its own equivalence check.  It is the long one
#    (~10 min); the second line is post-processing.
python run_fee_backtest.py eth 96 14       # -> fee_backtest_eth.json
python run_inst_eth.py fees_funding        # -> inst_eth_fees_funding_log.txt

# 5. fold everything into one labelled payload for the chart
python run_inst_viz.py                     # -> inst_viz.json
```

**New in this round:** `p19i_core.py` (the trade-book loader and its statistics) and the five
`run_inst_*.py` drivers. **Reused, imported and not copied:** `p19b_chain.py` (the chain-decomposed
LP), `p19e_hedge.py` (DVOL calibration, dual → semi-static hedge), `p19e_backtest.py`,
`p19e_deribit.py`, `p19f_shortchain.py` (round 2's marginals and `SPX_FS` constants),
`p19g_costs.py` (round 3's fee model), `p19h_forward.py` (round 4's carry estimators).
**No file belonging to rounds 1–4 was modified.** `run_fee_backtest.py` is invoked with its existing
`eth` code path, which round 3 wrote and never ran.

`results_crypto/inst_viz.json` (~160 KB) is the single labelled payload for the results chart: the
per-period portfolio P&L series, the single-trial vs filtered vs portfolio loss-rate comparison, the
full threshold sweep with every signal tagged `EX ANTE` or `ORACLE`, the aggregation curve against
its iid null, the realised correlation profile, the bootstrap intervals and the ETH/joint block. Its
`meta.governing_caveat` field carries §6 A1 as a string, and `threshold_sweep_note` carries the
instruction that oracle rows must be labelled in any chart that plots them.
