# Stage 2 pre-registration — price-taker execution cost

Branch `applications/price-taker-execution-cost`. Written **before** the 2020–2026
BID/ASK download was launched and **before** any stage-2 number was computed, per
`data_feasibility.md` §6.6 and this program's recorded lesson from the crypto thread
("pre-register the stratification, not just the statistic and the threshold").

Everything below — cost formulas, session definitions, order policies, thresholds,
and the negative controls — is fixed at this commit. Nothing may be added to the
variant lists afterwards; anything that is added later must be labelled exploratory
and cannot support the headline verdict.

---

## 1. What is being tested

Stage 1 established that the program's entire execution-cost model is three assumed
scalars (`stage4_cost_adjusted.py:50`), that real Dukascopy spread is available at
M1 for the exact backtest window, and that the assumed numbers are wrong in **both**
directions (XAUUSD too cheap, USDJPY ~2.5× too expensive).

Stage 2 asks the concrete question: **does replacing the flat scalar with a real,
time-varying, execution-mechanics-correct cost model change the cost-adjusted
verdict for the already-validated signal engine in `d:\xauusd_system`?**

Primary target **USDJPY** (the only symbol stage 1 put back in play, and
independently 7-of-7 OOS years). **XAUUSD and GBPJPY are pre-declared negative
controls**: stage 1 §5.1 predicts both stay rejected and that no session filter
rescues either. If the stage-2 machinery "rescues" a control, that is evidence the
machinery is wrong, not that the strategy works, and will be reported as such.

## 2. Data

* Dukascopy `BID_candles_min_1.bi5` **and** `ASK_candles_min_1.bi5`, M1, raw integer
  precision (divisor 1000), 2020-01-01 → 2026-07-08 (XAUUSD → 2026-06-23, the end of
  its bar file), symbols XAUUSD / USDJPY / GBPJPY.
* BID is re-downloaded rather than reused from `bars_*.csv` because
  `download_dukascopy.py:114` rounds those files to 2 decimals while true precision
  is 3; the USDJPY spread (~0.003–0.008) is *below* the CSV's 0.01 quantum, so
  `ask_csv − bid_csv` would be pure rounding noise.
* Signals: `signals_v08_{XAUUSD,USDJPY,GBPJPY}.csv`, `direction_bias` column,
  unchanged, exactly as `stage4_cost_adjusted.py` uses them.

**Pre-registered data integrity gates** (failing either stops stage 2):

* **G-D1** raw BID rounded to 2dp equals `bars_*.csv` close on ≥ 99.5 % of common minutes.
* **G-D2** measured spread is > 0 on ≥ 99.9 % of minutes with both sides present.

## 3. The execution-cost model

### 3.1 Execution mechanics (this replaces "subtract a scalar")

The program's simulator prices every trade on BID candles:
`pnl = dir*(exit − entry)` with `sl_px = entry − dir*sl`, `tp_px = entry + dir*tp`.
Real MT5 mechanics for a price taker are:

| | SHORT (dir = −1) | LONG (dir = +1) |
|---|---|---|
| market entry fills at | **bid** | **ask** |
| SL/TP levels set from | the fill price | the fill price |
| SL/TP triggered on | **ask** | **bid** |
| timeout exit fills at | **ask** | **bid** |

So the correct simulator is: entry at the own-side close; barriers scanned on the
*opposite* side's high/low; timeout at the opposite side's close; P&L measured
between the two actual fill prices. One spread is paid per round trip, but it is
**not** a flat subtraction — for barrier exits it appears as an effectively tighter
stop and an effectively farther target (both unfavourable), and only for timeout
exits is it a clean per-trade subtraction. Whether that is worth more or less than
one spread depends on the barrier geometry, which is exactly what a flat scalar
cannot see.

**S0 (primary cost model)** = this simulator, run on the real per-minute BID and ASK
series. The signal set, `MAX_HOLD = 80`, SL-wins-ties, drop-if-no-full-lookahead, and
the entry-at-signal-bar-close convention are all inherited unchanged.

**Equivalence gate G-E1** (must pass before any result is reported): with ASK forced
identical to BID (spread ≡ 0) the new simulator must reproduce
`research/fast_sim.simulate_trades_fast` on the same CSV bars/signals — identical
trade count, identical outcome vector, total P&L agreeing to < 1e-6 relative.

### 3.2 Cost tiers

Reported for every configuration, all three, always:

* **T0 — raw ECN spread, no commission.** Dukascopy quotes as-is. A lower bound; no
  retail account achieves it.
* **T1 — ECN spread + commission** (primary decision tier). Commission charged as an
  explicit per-trade price-unit amount, computed per trade from the entry price:
  * XAUUSD: $10 per lot round turn; 1 lot = 100 oz ⇒ **0.10 price units**.
  * USDJPY: $6 per lot round turn; 1 lot = 100 000 USD ⇒ **6 × price / 100 000**.
  * GBPJPY: $6 per lot round turn; 1 lot = 100 000 GBP, P&L in JPY ⇒
    **6 × USDJPY(t) / 100 000**, with USDJPY taken from its own minute bar
    (constant 140 fallback if that minute is missing).
* **T2 — retail broker markup, reported as a breakeven quantity rather than an
  assumption.** The account's broker (HF Markets) is not Dukascopy and no audited
  HF spread table exists, so instead of inventing a markup this stage reports the
  **maximum constant markup `m` (added to every spread) at which the configuration
  still passes the gate**. `m ≤ 0` means the raw ECN feed itself is already too
  expensive.

## 4. Test A — session restriction

Six variants, fixed here, **America/New_York local time** (stage 1 verified the cost
structure is keyed on NY time, not UTC; DST handled by `zoneinfo`).

| id | rule |
|---|---|
| **S0** | `all` — no filter (baseline) |
| **S1** | drop trades whose ask-crossing leg (exit for a short, entry for a long) falls in [17:00, 18:00) NY |
| **S2** | drop trades whose whole [entry, entry+80 min] window intersects [17:00, 18:00) NY |
| **S3** | entry hour in [03:00, 16:00) NY ("liquid day": London open → before rollover) |
| **S4** | entry hour in [08:00, 12:00) NY (London/NY overlap) |
| **S5** | entry hour **not** in [18:00, 03:00) NY (avoid the thin Asian session) |

No other session definition may be used to support a conclusion.

**Meaningfulness threshold (pre-registered).** A session filter is "meaningful" only
if, relative to S0 at the same cost tier, it improves cost-adjusted profit factor by
**≥ 0.02 absolute AND carries PF across 1.0**, or improves annualised Sharpe by
**≥ 0.5**. Anything smaller is reported as *marginal* regardless of its sign.

## 5. Test B — limit-order (passive) entry

Entry only; exits stay SL/TP/timeout. At the signal bar `t` post a passive order at
the far touch instead of crossing:

* short: sell limit at `ask_close[t]`; long: buy limit at `bid_close[t]`.
* time-in-force `W ∈ {1, 3, 5, 10}` minutes — all four reported.
* **fill rule, primary (conservative):** filled at the first bar `u ∈ [t+1, t+W]`
  where the *opposite* side trades strictly through the level —
  `bid_high[u] > P` (short) / `ask_low[u] < P` (long).
* **fill rule, secondary (optimistic):** `≥` / `≤` (a touch fills).
* on fill: entry price = `P`; SL/TP recomputed from `P`; the 80-bar window starts at
  `u`; barriers and exits exactly as in §3.1.
* no fill within `W` ⇒ **the trade is skipped** (no chasing, no market fallback).

Reported for every `(W, fill rule)`: fill rate, and the raw (pre-cost) PF of the
*filled* subset versus all signals — that difference is the adverse-selection cost of
passivity and must be shown even when the net result is favourable.

## 6. Decision rule

**The verdict "stay paused" FLIPS for a symbol only if all four hold:**

* **F1** full-sample cost-adjusted profit factor **≥ 1.05** and mean per-trade P&L > 0, at tier **T1**;
* **F2** per-calendar-year cost-adjusted PF **≥ 1.0 in ≥ 6 of the 7 years** 2020–2026 (the Phase-2 gate, unchanged);
* **F3** moving-block bootstrap on the cost-adjusted daily P&L (block = 20, 5000 reps, seed 42 — identical to `stage4_cost_adjusted.py`) gives **P(annualised Sharpe ≤ 0) < 0.05**, tightened to **< 0.0083** (Bonferroni over the 6 session variants) whenever the claim rests on any variant other than S0;
* **F4** the configuration is one of the pre-registered variants above, and *all*
  variants are reported alongside it.

**PARTIAL** = F1 + F2 pass at **T0** but fail at **T1**: reported as "survives only on
a zero-commission ECN feed", explicitly **not** a green light and explicitly
contingent on the unresolved HF-Markets broker offset.

**NO CHANGE** otherwise. A finding that realistic costs make things *worse* is an
equally reportable outcome and will be stated as plainly as a positive one.

**Control clause.** XAUUSD and GBPJPY are predicted to fail F1 at every session
variant and every tier. A control passing is to be reported as a suspected defect in
the stage-2 machinery, and no positive conclusion may be drawn from the primary
target in the same run without first explaining the control.

## 7. Known limitations accepted in advance

1. Dukascopy ≠ HF Markets. T2's breakeven-markup formulation is the honest handling;
   it does not resolve the broker question, it quantifies how much room there is.
2. The M1-candle spread is a minute aggregate; stage 1 validated it against ticks
   (bias +0.25 % / −0.13 % / −0.68 %, per-hour agreement ±8.3 %).
3. Fill-at-the-quote for market orders is assumed, supported by the live journal's
   ≈ 0 measured slippage at 0.01 lots.
4. The limit-order fill model is a price-crossing proxy, not a queue-position model;
   it cannot see queue depth, so the conservative rule is the primary one.
5. Entry-at-signal-bar-close is inherited from the program and is optimistic; it is
   not changed here, so all comparisons are like-for-like.
