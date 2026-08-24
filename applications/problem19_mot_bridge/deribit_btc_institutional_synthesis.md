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

*(verdict block — written last)*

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

**(ii) No ex-ante filter, at any threshold, removes the worst trial.** The `worst bp` column reads
**−95.9** for every ex-ante signal at every one of the eight thresholds. The trial that defines the
tail is one the signal cannot see coming.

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

## 3. The diversified rolling portfolio

## 4. Filter + portfolio combined

## 5. ETH and the joint book

## 6. Honest audit

## 7. Verdict

## 8. Reproducing this
