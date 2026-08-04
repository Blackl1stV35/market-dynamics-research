# Price-taker execution cost — stage 2: a time-varying cost model, and what it changes

Branch `applications/price-taker-execution-cost`. Date 2026-08-05.
Pre-registration: `PREREGISTRATION.md` (commit `3baf8de`) and
`PREREGISTRATION_ADDENDUM.md` (commit `196188f`) — both committed before any number
in this document existed.

---

## 0. Verdict

**A genuine time-varying execution-cost model was built and it does not rescue
anything — but that is no longer the interesting part of this stage.**

Building the cost model required decoding Dukascopy's `.bi5` candle record directly.
Doing so revealed that the record is `(time, OPEN, CLOSE, LOW, HIGH, volume)`, while
`d:\xauusd_system\download_dukascopy.py:39` declares it `(ms, open, high, low, close)`
and writes the CSV columns in that order. **Every `bars_*.csv` in the trading project
therefore carries the bar's close in its `high` column and the bar's high in its
`close` column.** This is verified two independent ways (§2), one of which uses only
the project's own committed files and no network access.

The consequence for the backtest is not cosmetic. A short's stop-loss is tested
against the column labelled `high`, which actually holds the *close* — so intrabar
spikes through the stop are invisible and shorts are systematically under-stopped.
A long's take-profit is tested against the same column and is systematically
under-filled. The book is 82 % short. Re-running the program's own trade simulation
with the columns un-swapped (and nothing else changed) shrinks the raw, pre-cost edge
by **9× to 27×** and flips the sign of the direction asymmetry the project previously
"fixed" by widening the buy-side stop.

| symbol | raw PF `as_is` | raw PF corrected | raw edge `as_is` | raw edge corrected | shrink |
|---|---|---|---|---|---|
| XAUUSD | 1.0897 | **1.0031** | 0.180034 | **0.006613** | 27.2× |
| USDJPY | 1.0926 | **1.0095** | 0.005664 | **0.000614** | 9.2× |
| GBPJPY | 1.0779 | **1.0029** | 0.006469 | **0.000256** | 25.3× |

*(`as_is` reproduces `stage4_cost_adjusted.py`: trade counts 639,528 / 337,377 /
357,584 against its 639,528 / 337,377 / 357,585 — see §6.8 for the one-trade GBPJPY
boundary difference, which predates this work — and breakeven costs
0.180034 / 0.005664 / 0.006469 against its published 0.180049 / 0.005664 / 0.006470.
Gate G-E1 confirms this simulator reproduces `research/fast_sim.py` at zero spread with
identical outcome vectors, identical `bars_held`, and a total-P&L difference of exactly
0.0.)*

So the honest answer to the stage-1 question — *is USDJPY's rejection an artefact of
an assumed cost number?* — is: **no. It is the apparent USDJPY edge that was the
artefact, not the cost.** Stage 1 measured USDJPY's real spread at 1.06× its breakeven
in ordinary hours and 0.71× in the cheapest hours, which put its rejection back in
play. Against the *corrected* breakeven the same measured spread is **12.9×**, and
**6.5×** even in the single cheapest hour of the day. There is no session, no order
type and no broker that closes a 6.5× gap.

**Verdict: NO CHANGE — stay paused, for a strictly stronger reason than before.**
The pre-registered gate G-D3 fires: the corrected reading removes essentially all of
the edge, so cost modelling is no longer the binding question for this signal engine.

### 0.1 Direct answers to the two questions asked

**(a) Does restricting to historically lower-cost sessions improve cost-adjusted
PF/Sharpe meaningfully?** No — and the *shape* of the answer is the informative part.
The best pre-registered session variant on the primary target (USDJPY, corrected
reading, spread + commission) lifts profit factor from 0.7994 to 0.8660 while
discarding 81 % of trades; the implementable rollover filter (S2) is worth +0.025 PF.
More tellingly, the variant that helps most is **S4, the London/NY overlap — the most
liquid and cheapest window — while S5, "avoid the thin Asian session", makes things
worse than trading everything.** If cost were binding, avoiding the expensive hours
would help. It does not. Whatever S4 is selecting, it is signal, not cost.

**(b) Does a realistic limit-order policy help enough to matter?** The mechanism is
real, was measured, and decomposes cleanly — but no. On USDJPY the spread capture
(+0.071 PF) is slightly *less* than the adverse selection it buys (−0.074 PF), for a
net −0.003 at a 59 % fill rate. On XAUUSD the capture does win (+0.110 vs −0.039, net
**+0.071 PF**) — the single largest favourable effect found anywhere in this stage —
and it moves profit factor from 0.8143 to 0.8853 while filling only 32 % of signals.
It needed +0.20.

**The measured cost model is not uniformly harsher than the flat assumption — it is
more accurate, in both directions.** For USDJPY the real time-varying ECN spread is
*cheaper* than the assumed 0.015 flat (PF 0.9790 vs 0.8662 on the program's own
`as_is` data), which is exactly what stage 1 predicted; the assumption was wrong.
But commission (mean 0.0081 for USDJPY at 0.01 lots — larger than the spread itself)
puts it straight back, and the corrected columns remove the edge it was competing
against. Getting the cost right mattered; it just did not matter enough, because the
edge was not there.

---

## 1. The cost model

### 1.1 Execution mechanics: one spread, but not a flat subtraction

The program's entire cost model is `pnl_c = pnl - cost` with a per-symbol scalar
(`stage4_cost_adjusted.py:141`). That is wrong in *form*, not only in magnitude.
For a market order in MT5:

| | SHORT (dir = −1) | LONG (dir = +1) |
|---|---|---|
| entry fills at | **bid** | **ask** |
| SL/TP levels set from | the fill price | the fill price |
| SL/TP **triggered on** | **ask** | **bid** |
| timeout exit fills at | **ask** | **bid** |

A short's SL sits at `fill + sl_pips` and is triggered by the *ask*, which is one
spread above the bid the level was measured from — so the position starts one spread
closer to its stop and one spread further from its target. Only a *timeout* exit is a
clean per-trade subtraction of one spread; barrier exits pay the spread as a shifted
barrier, whose P&L cost depends on the barrier geometry and can be larger or smaller
than the spread itself. A scalar subtraction cannot represent that in principle.

`exec_sim.py` implements this by adding `is_sell · s(t)` to the entry price, to the
trigger series and to the timeout price, leaving every other rule of
`research/fast_sim.py` untouched. **Gate G-E1 passed for all three symbols**: with
`s ≡ 0` the new simulator returns identical trade counts, identical outcome vectors,
identical `bars_held` and a total-P&L difference of exactly 0.0 versus
`fast_sim.simulate_trades_fast`.

### 1.2 The spread series: `s(t) = L(month) · Φ(NY 5-minute bucket)`

Neither factor is assumed; both are measured Dukascopy quotes.

The original plan (a full per-minute BID+ASK pull, ~14,400 day-requests) proved
infeasible: the M1 endpoint served 15–35 s per successful request from this machine,
and returned `HTTP 503`/`WinError 10060` for 19 of 24 requests at any useful
concurrency. The addendum's substitute is used instead:

* **Φ — intraday shape**, from a deterministic stratified M1 BID+ASK day sample
  (seed `20260805`), each day normalised by its own mean spread before pooling so the
  2020→2026 level drift cannot leak into the shape. Mean 1 by construction, 288
  buckets of 5 minutes in **America/New_York** local time. Every 4th sample day is
  held out of the fit and used only for validation.
* **L — monthly level**, from the monthly *hourly*-candle endpoint
  (`{Y}/{M}/{SIDE}_candles_hour_1.bi5`, a whole month per ~2 s request), sampled
  quarterly across 2020–2026 and bias-corrected by
  `k = mean(M1 day spread) / median(hour-close spread)`. The **median** is used on the
  hourly side because exactly one of the 24 hour-closes lands on the rollover peak,
  giving that single minute 1/24 weight instead of ~1/1440 and inflating an hourly
  *mean* several-fold.

**The measured shape is the headline feature of the cost model** — and it confirms
stage 1's prediction that the structure is keyed on New York time, sharply:

| Φ by NY hour | 08 | 11 | 15 | 16 | **17** | 18 | 19 | 22 | peak bucket |
|---|---|---|---|---|---|---|---|---|---|
| USDJPY | 0.74 | 0.69 | 0.78 | 1.12 | **5.04** | 1.86 | 1.17 | 0.79 | 17:00 NY, 6.99× |
| XAUUSD | 0.92 | 0.89 | 0.88 | 0.98 | **2.03** | 1.50 | 1.41 | 0.90 | 17:00 NY, 2.03× |
| GBPJPY | 0.74 | 0.75 | 0.81 | 1.13 | **4.34** | 1.89 | 1.45 | 0.79 | 17:05 NY, 5.66× |

The level factor moves too, and by more than a flat number can express: USDJPY's
modelled mean spread runs 0.0044 (2020–21) → 0.0097 (2022) → 0.0083 (2023) → 0.0091
(2024) → 0.0071 (2026), i.e. a **2.2× swing across the backtest window** against a
single assumed 0.015.

USDJPY's single worst 5-minute bucket is **17:00–17:05 NY at 6.99× the daily mean**;
its cheapest hour is 11:00 NY at 0.69×, a **7.3× intraday range**. XAUUSD's range is
2.3×. Within the liquid day (03:00–16:00 NY) the variation is ~13 % for USDJPY and
~5 % for XAUUSD — i.e. *all* of the exploitable time-variation lives in the rollover,
exactly as stage 1 argued. With `MAX_HOLD = 80`, a signal firing in the 80 minutes
before 17:00 NY exits into that peak.

### 1.3 Commission

Pre-registered tier T1 charges a round-turn ECN commission in price units, per trade,
from the entry bar: XAUUSD $10/lot ÷ 100 oz = **0.10**; USDJPY $6/lot ÷ 100 000 USD =
**6 · price / 100 000** (≈ 0.0066–0.0096 over the sample); GBPJPY **6 · USDJPY(t) /
100 000**. Note that for USDJPY the commission *alone* is 10–16× the corrected
breakeven edge.

---

## 2. The finding that reframes the stage: swapped `high`/`close` columns

### 2.1 Two independent proofs

**(A) Internal consistency, using only the project's own committed files, no network.**
For any genuine OHLC bar, `low ≤ close ≤ high`. Across all 7.7 M bars:

| file | bars | `close > high` | `close < low` | under (open, close, low, high) |
|---|---|---|---|---|
| `bars_2020_2026.csv` (XAUUSD) | 3,395,520 | **62.58 %** | 0.0000 % | **0.0000 % both ways** |
| `bars_USDJPY_full.csv` | 2,196,000 | **40.81 %** | 0.0000 % | **0.0000 % both ways** |
| `bars_GBPJPY_full.csv` | 2,113,920 | **50.10 %** | 0.0000 % | **0.0000 % both ways** |

`close < low` is *exactly* zero in 7.7 M rows while `close > high` occurs in 40–63 %
of them. That is the signature of a column whose contents are the bar's high being
labelled `close`, and it cannot arise from noise, revisions or rounding.

**(B) Direct field-by-field decode.** Re-decoding a cached raw `.bi5` day
(USDJPY 2022-07-14, 1440 minutes) and matching by timestamp:
`csv.high == raw_field_2` on **100.0 %** of minutes and `csv.close == raw_field_4` on
**100.0 %** of minutes, while the reverse pairing matches on only 30.7 % (the minutes
where close and high happen to coincide). Sample row `2022.07.14 00:04`: raw
`(137.67, 137.65, 137.65, 137.68)` = open 137.67, close 137.65, low 137.65, high
137.68 — written to CSV as `open=137.67, high=137.65, low=137.65, close=137.68`, a
"high" below its own "close".

Both artefacts are committed: `verify_ohlc_order.py` → `ohlc_order_verification.json`.

### 2.2 Why it matters so much for *this* backtest

| | uses column | actually contains | consequence |
|---|---|---|---|
| short SL test `high ≥ sl_px` | `high` | the bar's **close** | intrabar spikes through the stop invisible ⇒ **shorts under-stopped** |
| short TP test `low ≤ tp_px` | `low` | the low | correct |
| long SL test `low ≤ sl_px` | `low` | the low | correct |
| long TP test `high ≥ tp_px` | `high` | the bar's **close** | **longs under-filled on target** |
| entry price | `close` | the bar's **high** | shorts enter at the bar's high (favourable), longs enter at the high (unfavourable) |

Every channel biases in the same direction: **shorts flattered, longs penalised**, in a
book that is 82 % short. The measured effect is exactly that:

| | `as_is` buy SL | `as_is` sell SL | corrected buy SL | corrected sell SL |
|---|---|---|---|---|
| XAUUSD | 18.27 % | 15.97 % | 16.16 % | **20.33 %** |
| USDJPY | 18.48 % | 16.67 % | 16.43 % | **20.75 %** |
| GBPJPY | 16.15 % | 13.98 % | 14.34 % | **18.12 %** |

and the per-trade edge by direction flips sign in all three symbols:

| avg P&L per trade | `as_is` buy | `as_is` sell | corrected buy | corrected sell |
|---|---|---|---|---|
| XAUUSD | −0.00325 | **+0.22025** | **+0.12771** | −0.01996 |
| USDJPY | +0.00119 | **+0.00659** | **+0.00599** | −0.00050 |
| GBPJPY | −0.00661 | **+0.00908** | −0.00159 | +0.00062 |

This is a mechanical explanation for two of the trading project's standing findings.
The recorded "universal ~2× SL-hit-rate asymmetry (buy vs sell)", which was patched by
**widening the buy-side stop 1.4×**, is the artefact reading of this table — the
asymmetry runs the *other* way once the columns are un-swapped, so the patch pushed
the parameters further from reality, not closer. And the "structural short-only bias"
recorded as a separate open problem is what an optimiser does when shown a data set in
which shorts cannot be stopped out.

### 2.3 Scope of the correction, stated plainly

Only the *trade simulation* is corrected here. The signal files
`signals_v08_*.csv` were produced by the rust engine replaying the same mislabelled
CSVs — `rust_signal_server/src/main.rs:348,350` parses field 2 as `high` and field 4
as `close` positionally, and `main.rs:237-238` feeds those into every indicator. So
the features behind each signal were computed with `close := true high` and
`high := true close`. Re-deriving the signals is out of scope for this stage; the
residual bias from that channel is **not** corrected and its sign is unknown. What is
claimed is narrower and sufficient: *given the same signal timestamps, directions and
SL/TP distances*, the `corrected` column reading is what those trades would actually
have done in the market, and the `as_is` reading is what the program's backtests
reported.

---

## 3. Test A — does restricting to low-cost sessions help?

Six pre-registered variants, `America/New_York`, decided before any of these numbers
existed. Two notes on implementability that the pre-registration did not make:

* **S1 is not an implementable trading rule for a short.** It filters on the
  ask-crossing leg, which for a short is the *exit* bar — unknowable at entry. It is
  reported as a diagnostic upper bound only. S2 (the whole 80-minute window avoids the
  rollover) is the implementable version of the same idea, and S3–S5 are entry-hour
  rules and therefore implementable.
* Restricting hours removes trades as well as cost, so a filter can improve PF simply
  by discarding a loss-making hour. The pre-registered "meaningful" threshold
  (PF improvement ≥ 0.02 *and* crossing 1.0, or Sharpe improvement ≥ 0.5) exists to
  stop that from being read as an edge.

### 3.1 The model, applied — USDJPY

Fit quality first, since everything after it depends on it: shape from 40 M1 sample
days (30 fit / 10 held out), `k = 1.179`, level from 26 quarterly months (full
2020–2026 coverage, no gaps). On the **held-out** days the model's day-mean spread is
**+1.4 %** off the measured one and the per-minute correlation is **0.831**. Applied
across all 2.2 M bars it gives mean 0.007339, median 0.005647, p95 0.017808 — against
stage 1's independent 10-day measured mean of 0.00790. So the series is real and it is
not a fit artefact.

Two structural numbers worth stating before the tables:

* **Realised spread cost per trade = 0.007264**, against a mean modelled spread of
  0.007544 at the entry bar. So the barrier-shift mechanism of §1.1 costs ≈ 0.96 of
  one spread on average — stage 1's "one spread, not two" is confirmed *in the mean*,
  even though the mechanism is not a subtraction and the per-trade distribution is
  quite different.
* **Mean commission = 0.008100 — larger than the spread itself**, and 13× the
  corrected breakeven edge of 0.000614. For USDJPY at 0.01 lots the ECN commission,
  not the spread, is the dominant execution cost.

### 3.2 USDJPY session results

Profit factor; **bold** marks the best variant in each row.

| reading / tier | S0 all | S1 no-roll-cross | S2 no-roll-window | S3 liquid day | S4 NY/LDN overlap | S5 avoid Asia |
|---|---|---|---|---|---|---|
| trades kept | 100 % | 96.1 % | 92.9 % | 55.1 % | 18.6 % | 61.3 % |
| `as_is`, T0 | 0.9790 | 0.9938 | 1.0042 | 0.9873 | **1.0405** | 0.9550 |
| `as_is`, T1 | 0.8640 | 0.8791 | 0.8894 | 0.8772 | **0.9467** | 0.8441 |
| **corrected, T0** | 0.9032 | 0.9186 | 0.9287 | 0.9051 | **0.9501** | 0.8730 |
| **corrected, T1 (primary)** | 0.7994 | 0.8148 | 0.8248 | 0.8062 | **0.8660** | 0.7736 |

For reference the program's own flat "typical" cost gives PF 0.8662 (`as_is`) —
i.e. **the real, time-varying spread is materially *cheaper* than the flat assumption**
(T0 `as_is` PF 0.9790 vs 0.8662), exactly as stage 1 predicted. Modelling cost
properly *does* move the number, and it moves it in the strategy's favour. It still
does not reach 1.0, and once commission is charged it lands back where the flat
assumption had it.

**Reading the session results honestly:**

* The pre-registered gate is not approached anywhere. The primary cell (corrected, T1,
  S0) is **PF 0.7994, Sharpe −2.92, 0 of 7 years ≥ 1.0, bootstrap P(Sharpe ≤ 0) =
  1.0000**. F1, F2 and F3 all fail by wide margins.
* The single best cell in the whole table, `as_is` + T0 + S4 = **1.0405**, is the one
  a search would have found: it requires believing the swapped columns *and* paying no
  commission *and* keeping only 18.6 % of trades. Even then it fails F1 (needs ≥ 1.05
  at T1, actual 0.9467) and F2 (5 of 7 years, needs 6). It is reported because the
  pre-registration requires all variants to be shown, not because it means anything.
* The rollover filters behave exactly as the cost model predicts and are worth almost
  nothing: S2 (the implementable one) buys +0.025 PF for a 7 % reduction in trades.
  That is below the pre-registered "meaningful" threshold in the only sense that
  matters — it does not cross 1.0.
* **The ordering of the session variants is itself evidence against a cost story.**
  S4 (the *most liquid, cheapest* four hours) is best and S5 (avoid the thin Asian
  session) is *worst* — worse than trading everything. If cost were the binding
  constraint, dropping the most expensive hours would help; it hurts. What S4 is
  actually selecting is a subset of the signal with a better gross edge, not a cheaper
  one.

### 3.3 How much cheaper would execution have to be?

The α-sweep multiplies the whole measured spread series by α and re-runs (commission
off, i.e. the most generous possible reading):

| α (fraction of the real ECN spread) | 0.00 | 0.05 | 0.10 | 0.25 | 0.50 | 1.00 |
|---|---|---|---|---|---|---|
| USDJPY PF, `as_is` | 1.0926 | 1.0865 | 1.0806 | 1.0631 | 1.0341 | 0.9790 |
| **USDJPY PF, corrected** | **1.0095** | **1.0041** | **0.9985** | 0.9824 | 0.9555 | 0.9032 |

Break-even sits at **α ≈ 0.09**: execution would have to cost roughly **one eleventh
of a real ECN spread, with zero commission**, for this signal to break even before any
risk adjustment. No order type, session, venue or broker offers that. This single row
is the cleanest statement of why the cost side is closed.

### 3.4 The negative controls

XAUUSD and GBPJPY were pre-declared to fail at every variant and tier, with the
explicit clause that a control *passing* would be read as a defect in the machinery.
Neither passes.

**XAUUSD** (spread model: 26 sample days, held-out day-mean bias +4.4 %, per-minute
correlation 0.670 — a weaker fit than USDJPY's, worth stating; 27 quarterly months;
modelled spread mean 0.5070 against stage 1's measured 0.4884):

| reading / tier | S0 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| `as_is`, T0 | 0.8710 | 0.8881 | 0.9153 | **1.0368** | 0.8908 |
| `as_is`, T1 | 0.8313 | 0.8494 | 0.8791 | **1.0059** | 0.8529 |
| **corrected, T0** | 0.8021 | 0.8203 | 0.8385 | **0.9522** | 0.8138 |
| **corrected, T1 (primary)** | 0.7665 | 0.7854 | 0.8062 | **0.9243** | 0.7801 |

α-sweep, corrected: 1.0031 → 0.9918 at α = 0.05, i.e. break-even below **3 %** of a
real ECN spread. The primary cell is PF 0.7665, Sharpe −3.57, 0/7 years, bootstrap
P(Sharpe ≤ 0) = 1.0000.

**GBPJPY** (25 sample days, held-out bias +6.4 %, per-minute correlation 0.843, 25
quarterly months; modelled spread mean 0.02730 against stage 1's measured 0.02819):

| reading / tier | S0 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| `as_is`, T0 | 0.8046 | 0.8673 | 0.8668 | **0.9199** | 0.7860 |
| `as_is`, T1 | 0.7214 | 0.7790 | 0.7836 | **0.8423** | 0.7085 |
| **corrected, T0** | 0.7472 | 0.8060 | 0.8049 | **0.8513** | 0.7292 |
| **corrected, T1 (primary)** | 0.6717 | 0.7258 | 0.7293 | **0.7809** | 0.6589 |

Nothing anywhere near 1.0 on any reading, tier or session; α-sweep break-even below
2 % of a real ECN spread (corrected: 1.0029 at α = 0, 0.9880 at α = 0.05). GBPJPY was
already rejected and stays rejected, now by a much larger margin. Its passive-entry results mirror XAUUSD's (W=1 lifts T0 PF from
0.7724 to 0.8382 at a 35.1 % fill rate: capture +0.132, selection −0.066, net +0.066 —
the capture-beats-selection regime again, and again far too small; those runs used the
earlier fit, §6.7).

The `as_is` + S4 cells (1.0368 / 1.0059) are the closest anything comes to the gate,
and they fail F1 (needs ≥ 1.05 at **T1**; actual 1.0059) and F2 (3 of 7 years) — so
the control clause is not triggered. But the *pattern* is informative and it recurs on
both symbols: **the London/NY-overlap window improves things on every reading and
every tier, while "avoid the thin Asian session" makes things worse.** If execution
cost were the binding constraint, dropping the expensive hours would be what helps.
It is not what helps. S4 is selecting a better *signal*, not a cheaper *execution* —
which is a finding about the signal side, and one that this stage deliberately did not
set out to test and does not have the pre-registration to claim.

---

## 4. Test B — does a passive limit entry help?

The policy posts at the far touch (a short offers at the ask, a long bids at the bid),
with time in force W ∈ {1, 3, 5, 10} minutes, and skips the trade if it does not fill.
The arithmetic is favourable in principle: a short that *enters* passively at the ask
and *exits* by crossing the ask pays ask-to-ask, i.e. **zero net spread**. What it
pays instead is adverse selection — a resting offer is lifted preferentially when the
market is about to keep rising — plus the missed trades. This is measured directly by
re-pricing the filled subset as if it had been a market order and comparing to the
market-order result on the whole book.

**USDJPY, corrected reading. Market-order reference on the same 337,377 signals:
T0 PF 0.9032, T1 PF 0.7994.**

| policy | fill rate | mean delay | PF T0 | PF T1 | market-order PF *on the filled subset* | adverse-selection gap |
|---|---|---|---|---|---|---|
| W=1 strict | 59.0 % | 1.00 min | **0.9005** | 0.8083 | 0.8294 | **−0.0738** |
| W=3 strict | 73.0 % | 1.26 min | 0.8959 | 0.8005 | 0.8205 | −0.0827 |
| W=5 strict | 78.1 % | 1.46 min | 0.8939 | 0.7976 | 0.8165 | −0.0868 |
| W=10 strict | 83.5 % | 1.86 min | 0.8917 | 0.7944 | 0.8116 | −0.0916 |

(The optimistic "touch" fill rule reproduces the strict rule to four decimals: at 3-dp
price precision a spread is at least one quantum wide, so a level that is touched has
almost always been traded through.)

**Answer: no — and the reason is measured, not asserted.** The decomposition at W=1 is
clean:

* spread capture is real and worth **+0.071 PF** (0.9005 passive vs 0.8294 market, on
  the *identical* filled trades);
* adverse selection costs **−0.074 PF** (0.8294 market-on-filled vs 0.9032
  market-on-all — the trades that fill passively are systematically worse trades);
* net **−0.003 PF**, and it gets monotonically worse as the time-in-force lengthens
  (−0.074 → −0.092 from W=1 to W=10) because a longer resting order selects harder.

That is the textbook price-taker/market-maker trade-off appearing quantitatively in
this account's own signal set: **the spread is not free money lying on the table; it
is compensation for the option you write when you rest an order**, and here the option
is worth marginally more than the spread. A passive policy would also change the
strategy's character — 41 % of signals never fill at W=1 — for a net PF change of
−0.003.

**XAUUSD is the one place where the passive lever genuinely pays — and it is still
nowhere near enough.** Market-order reference T0 PF 0.8143; passive W=1 gives
**0.8853**, a net **+0.071 PF**, because on the wide-spread instrument the capture
(+0.110) exceeds the selection cost (−0.039). (These control runs used the earlier
spread fit — §6.7 — so their reference 0.8143 differs slightly from §3.4's final
0.8021; every comparison inside the table is against that same reference.)

| policy | fill rate | PF T0 | PF T1 | market-order PF on filled subset | capture | adverse selection | net |
|---|---|---|---|---|---|---|---|
| W=1 | 32.1 % | **0.8853** | 0.8597 | 0.7756 | +0.110 | −0.039 | **+0.071** |
| W=3 | 51.2 % | 0.8547 | 0.8254 | 0.7312 | +0.124 | −0.083 | +0.040 |
| W=5 | 59.4 % | 0.8457 | 0.8149 | 0.7171 | +0.129 | −0.097 | +0.031 |
| W=10 | 69.2 % | 0.8349 | 0.8027 | 0.7004 | +0.135 | −0.114 | +0.021 |

So the lever is real, it behaves exactly as microstructure theory says it should
(capture grows slowly with time-in-force, selection grows faster, net decays), and it
is worth **at most +0.07 profit factor on a number that needs +0.19 to reach 1.0** —
while discarding two thirds of the signals. The honest summary of Test B is: *the
mechanism is confirmed and quantified; the magnitude is an order too small.*

(Trade counts in Test B are 10 lower than elsewhere — the fill search needs
`MAX_HOLD + max W` bars of look-ahead rather than `MAX_HOLD`.)

---

## 5. Exploratory (not pre-registered): the long side

Under the corrected reading the *sign* of the per-direction edge flips (§2.2), so
"trade only the long side" is the obvious next question. It is also exactly the cut
this program's own discipline says to distrust — a post-hoc subgroup, and specifically
the subgroup whose stop was already widened 1.4× in response to the artefact this
stage identifies. It is computed anyway, against the same gates, because suppressing
the one cut that might survive would be the dishonest option
(`exploratory_longonly.py`).

**USDJPY, per-direction, cost-adjusted:**

| | n | T0 PF | T0 Sharpe | T0 years ≥ 1 | T1 PF | T1 Sharpe |
|---|---|---|---|---|---|---|
| `as_is` long only | 57,911 | 0.9149 | −0.75 | 1/7 | 0.8123 | −1.78 |
| `as_is` short only | 279,466 | 0.9938 | −0.06 | 2/7 | 0.8758 | −1.39 |
| **corrected long only** | 57,911 | **0.9843** | −0.13 | 2/7 | **0.8726** | −1.14 |
| **corrected short only** | 279,466 | 0.8868 | −1.28 | 0/7 | 0.7847 | −2.64 |

The corrected long side is the best subgroup anywhere in this stage and it still
does not reach 1.0 even at T0 (no commission), with bootstrap P(Sharpe ≤ 0) = 0.68.
Adding the pre-registered session filters on top (best: S4, T1 PF 0.9565) does not
close it either. **Nothing survives.** The exploratory cut is reported as a null, not
as a lead.

On XAUUSD the same cut is worse still — corrected long-only T0 PF 0.8594, T1 0.8228,
0/7 years, bootstrap P(Sharpe ≤ 0) = 1.0000 — and note that the direction flip does
*not* mean "the long side works": under the corrected reading XAUUSD's per-trade long
edge (+0.1277) is genuinely positive but is 3.6× smaller than the spread it must pay
(0.461). Both sides lose; the longs merely lose less. On GBPJPY the corrected split is
essentially flat (long T0 0.7650, short T0 0.7704) and both are hopeless.

**Best cell per symbol at the primary tier (corrected, T1) across every pre-registered
cut computed in this stage:** USDJPY 0.8660 (S4), XAUUSD 0.9243 (S4), GBPJPY 0.7809
(S4). The gate needs 1.05. Nothing in this stage produces a number that would change a
decision.

---

## 6. Threats to validity

1. **The signal files remain contaminated** (§2.3). The corrected simulation fixes the
   trade mechanics, not the features. The direction of the residual bias is unknown,
   so "corrected raw PF ≈ 1.00" is an estimate of what these *particular* signals
   would have earned, not of what a correctly-trained engine would earn.
2. **The spread level is quarterly, not monthly.** The Dukascopy M1 endpoint's rate
   limiting forced the level series onto four months per year (Feb/May/Aug/Nov), with
   nearest-month lookup in between. This matters at the ~10 % level for a quantity
   that is 6–110× the edge; it cannot change any verdict here.
3. **Φ is estimated from 40 (USDJPY) / 26 (XAUUSD) / 25 (GBPJPY) sample days**, with every 4th held
   out for validation. It is a conditional *mean* shape: per-minute spread dispersion
   and news spikes are averaged, which slightly *understates* cost, since a spike that
   trips a barrier is not recoverable by averaging.
4. **Dukascopy is an ECN, the account's broker is HF Markets.** Every spread here is
   therefore a best-case retail quote, and the direction of the error is to make the
   strategy look *better* than it would at the actual broker.
5. **The limit-order fill model is a price-crossing proxy**, not a queue-position
   model. It cannot see depth or queue priority, which is why the strict
   (trade-through) rule is the primary one and the optimistic (touch) rule is reported
   only as a bound.
6. **Entry-at-signal-bar-close is inherited unchanged** from the program and is
   optimistic. All comparisons here are like-for-like, so it cannot explain a
   difference between configurations.
7. **The controls' Test-B and exploratory numbers were computed on a slightly earlier
   spread fit** than their §3.4 session tables: the last quarterly hourly months for
   XAUUSD and GBPJPY landed while those runs were in flight, and §3.4 was regenerated
   afterwards. Each result JSON embeds the fit it used, so the difference is auditable;
   its direction is *favourable to the strategy* (the earlier XAUUSD fit under-charged
   the true spread by 9.2 % on held-out days, the final one over-charges by 4.4 %), so
   the Test-B control numbers are if anything slightly optimistic and nothing in the
   verdict depends on it. USDJPY — the primary target — is internally consistent: its
   cost, limit-order and exploratory runs all used the final 26-month fit.
8. **`as_is` GBPJPY trade count is 357,584 here versus 357,585** in
   `stage4_cost_adjusted_results.json` — a one-trade boundary difference between
   `fast_sim`'s array path and stage 4's streaming path, present before this work
   (gate G-E1 shows this simulator matches `fast_sim` exactly).

---

## 7. By-products for the xauusd_system project

Ordered by how much they change what that project believes. Items 1–3 are verified
here; 4–7 were surfaced in stage 1 and are unchanged.

1. **`download_dukascopy.py:39` mislabels the `.bi5` record.** `RECORD_FMT` is
   documented as `ms, open, high, low, close, vol` and is actually
   `seconds, open, close, low, high, vol`. The fix is a two-line change to the unpack
   and the CSV write; the consequence is that **every bar file must be regenerated**,
   every backtest re-run, and the actor retrained. §2.
2. **The buy-side stop widening (commit `8ff0d12`) was compensating for this bug.**
   The SL-hit-rate asymmetry it targeted reverses sign under the corrected columns,
   so the 1.4× buy-side widening should be reverted together with the data fix, not
   kept alongside it. §2.2.
3. **The replay engine inherits the swap positionally.** `main.rs:348,350` read
   fields 2 and 4 as `high`/`close`, and `main.rs:237-238` feed them to every
   indicator — so every replayed feature used `close := true high`. Live MT5 sends
   real OHLC, so this is also a live/replay train–serve skew on the *price* channel,
   not merely a backtest bias.
4. Live/replay skew on the **spread** channel: the EA sends real broker spread as bar
   field 5 (`XAUUSD_Meta.mq5:155`), replay hard-codes `0.0` (`main.rs:376`), and
   `scatter.rs:74` feeds it to the model with the comment "always 0.0" — true of
   replay, false of live.
5. `logs/signals_live.csv` discards that spread field. One extra column turns the
   live account into a broker-matched spread collector, which is the only route to
   resolving the Dukascopy-vs-HF-Markets question.
6. Cost is **one** spread per round trip, not two, because the bars are bid candles.
7. MT5 triggers a short's SL/TP on the **ask**; any bid-only barrier test is
   optimistic for shorts by construction. `exec_sim.py` implements the correct side.

---

## 8. What this changes about implementability

**For this thread:** the cost side is closed. It was worth opening — the flat
assumptions really were wrong, in both directions, and the corrected cost model moves
USDJPY's `as_is` profit factor from 0.8662 to 0.9790 — but the levers the brief asked
about are quantified and both are an order of magnitude too small: the best
implementable session filter is worth +0.025 PF, the best passive-entry policy +0.071
PF, against a shortfall of 0.13–0.33. And the α-sweep closes the question in general
rather than variant by variant: **execution would have to cost under a tenth of a real
ECN spread with zero commission**, which is not a thing a retail price taker can buy.

**For the trading project:** the actionable item is not a cost change, it is a data
fix. `download_dukascopy.py` must be corrected and **every bar file regenerated**,
after which every backtest, the actor training, and the buy-side stop widening all
need re-running from scratch. Until that happens, no number produced by that project —
including the "stay paused" analysis itself, and including this document's `as_is`
column — is measuring what it claims to measure. The correct order is: fix the
downloader → regenerate bars → re-run the replay to regenerate signals → retrain →
re-run Phase 1/Phase 2 → *then* apply this stage's cost model, which is drop-in
(`exec_sim.simulate(bars, sigs, spread=model.spread_for_keys(bar_keys), commission=…)`).

**Does the fix create hope?** It should not be read that way. The corrected reading is
what the *simulation* would have done; the signals themselves were generated from the
same corrupted series (§2.3), so a clean rebuild could land anywhere. What can be said
is narrow and worth saying: the specific reason this program has been giving for
"stay paused" — that measured edge is the same order as realistic cost — survives, but
the measured edge in that comparison was 9–27× too large, so the true gap is far wider
than believed, and the conclusion is much more robust than the reasoning that produced
it.

**Recommended stage 3 (if any):** none on the cost side. The one genuinely open
question this stage surfaced is on the signal side and is not this thread's to answer:
the London/NY-overlap window (S4) improves every symbol on every reading and every
tier, which a cost story cannot explain. That is a pre-registerable hypothesis for
someone else, on freshly regenerated data.

---

## 9. Artifacts and reproduction

| file | what |
|---|---|
| `PREREGISTRATION.md`, `PREREGISTRATION_ADDENDUM.md` | the plan, committed before any result |
| `verify_ohlc_order.py` → `ohlc_order_verification.json` | the two proofs of §2.1 (part A needs no network) |
| `exec_sim.py` | execution-realistic simulator + gate G-E1 against `research/fast_sim.py` |
| `baseline_ohlc.py` → `baseline_ohlc_{SYM}.json` | §2.2 / §0 tables (as_is vs corrected) |
| `download_hourly_months.py` | monthly hourly BID/ASK candles → spread level |
| `download_m1_sample.py` | stratified M1 BID/ASK day sample → spread shape |
| `spread_model.py` → `spread_model_fit.json` | the `L · Φ` model and its held-out validation |
| `cost_model_test.py` → `cost_model_results_{SYM}.json` | tiers T0/T1, session variants S0–S5, α-sweep |
| `limit_order_test.py` → `limit_order_results_{SYM}_{reading}.json` | Test B |
| `summarise.py` | regenerates every table in this document from those JSONs |

Raw market data lands in `data/price_taker/` and is git-ignored (regenerable by the
two downloader scripts; the sample-day list is seeded and hard-coded, so a re-run
fetches exactly the same files).

Order of execution: `verify_ohlc_order.py` → `exec_sim.py` (gate G-E1) →
`baseline_ohlc.py` → downloaders → `spread_model.py` → `cost_model_test.py` →
`limit_order_test.py` → `summarise.py`.
