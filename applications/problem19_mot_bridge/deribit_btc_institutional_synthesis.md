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

## 2. The adaptive filter sweep

## 3. The diversified rolling portfolio

## 4. Filter + portfolio combined

## 5. ETH and the joint book

## 6. Honest audit

## 7. Verdict

## 8. Reproducing this
