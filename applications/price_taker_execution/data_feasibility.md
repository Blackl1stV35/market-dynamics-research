# Price-taker execution cost — stage 1: data feasibility

Branch `applications/price-taker-execution-cost`. Date 2026-08-05.

**Question for this stage:** is there real, usable data to model *time-varying* execution
cost for a small price-taker on at least one market central to this program — and if not
raw spread, then a defensible session/time-of-day spread model? Verify, do not assume.

**Answer: yes, decisively, for all three xauusd_system instruments (XAUUSD, USDJPY,
GBPJPY), over the exact 2020–2026 window the program already backtests, at 1-minute
resolution, free, from the source the program already uses — and it has never been
touched. Recommendation: PROCEED to stage 2.**

**And the first look at it already matters.** On a 10-day sample the flat assumed costs are
wrong in *both* directions against the program's own breakeven numbers: XAUUSD's real
spread is 2.71× breakeven where 1.94× was charged (assumption too cheap — and no hour of
the day is cheap enough to help), while USDJPY's is 1.06× in ordinary hours where 2.65× was
charged (assumption ~2.5× too expensive), with its cheapest hours at 0.71× — *below* cost.
GBPJPY is unchanged and stays rejected. So the single symbol this program independently
validated out-of-sample in 7 of 7 years is also the one whose rejection may be an artifact
of an assumed number. That is not a claim that USDJPY works — the broker offset (§4) or
commission (§6.2) can each reinstate the negative on their own — it is the reason stage 2
is worth running.

---

## 0. Why this is a different thread

The five prior applied threads (`crypto-regime-dichotomy`, `crypto-adverse-selection`,
`futures-execution-rigidity`, `horizon-structure-orderflow`,
`volatility-forecasting-rough-vol`) all tested the **signal** side: does theory X predict
returns. All five came back negative or non-implementable. One died explicitly at the cost
gate — horizon/order-flow's largest gross edge anywhere was 12.4 bp against ~20 bp
round-trip taker fees, and where its statistics were strongest the gross edge was 0.2–0.5
bp, "two orders below any realistic cost". (The others failed for other reasons:
crypto-regime's short rule lost 16.4% of notional per hold, where the verifier noted costs
were *irrelevant* to the failure; the futures thread confirmed its mapping but found the
P&L tail-driven and post-2014 flat.)

This thread tests the **cost** side, for a *price taker*: a small retail account sending
market orders that cross the spread, with no market impact of its own. That is neither the
market maker of the Kyle–Back/adverse-selection thread nor the large strategic trader of
the N-player-execution thread — it is the actual counterparty type the xauusd_system
account is.

---

## 1. What this program currently assumes about cost, and how thin it is

Every cost figure anywhere in this program is a flat, assumed, per-trade scalar:

`d:\xauusd_system\research\stage4_cost_adjusted.py:50`

```python
COST_SCENARIOS = {
    "XAUUSD": {"optimistic": 0.15,  "typical": 0.35,  "pessimistic": 0.612},
    "USDJPY": {"optimistic": 0.005, "typical": 0.015, "pessimistic": 0.030},
    "GBPJPY": {"optimistic": 0.010, "typical": 0.025, "pessimistic": 0.050},
}
```

applied at `stage4_cost_adjusted.py:141-142` as a constant subtraction:

```python
for name, cost in scenarios.items():
    pnl_c = pnl - cost
```

That flat table **is** the entire execution-cost model of this program, and Phase 2's
whole "stay paused indefinitely" verdict is a comparison of measured raw edge against it.
Four independent checks confirm the number has never been validated against a real quote:

1. **The bars are bid-only.** `download_dukascopy.py` fetches
   `BID_candles_min_1.bi5` exclusively; `bars_*.csv` has no ask, no spread column.
2. **The replay path hard-codes spread to zero.** The rust server's bar vector has 8
   fields and `main.rs:376` pushes `all_bars.push([open, high, low, close, vol, 0.0,
   session_ph, 0.0])` — index 5 is the spread slot.
3. **The one live execution measurement structurally cannot see the spread.**
   `research/exec_slippage_*.py` reconstructs the EA's reference price from the *requested
   SL/TP*, which the EA computed from the same side of the book the order then filled on.
   81 of the 83 live trades are sells, filled at bid, referenced to bid. Measured mean
   round-trip cost comes out at **−0.047 (XAUUSD, n=12), −0.0002 (USDJPY, n=4), −0.00001
   (GBPJPY, n=10)** — i.e. indistinguishable from zero and slightly *favourable*. This is
   a real and useful measurement of **slippage against the quote** (see §5), but it is
   not, and cannot be, a measurement of the spread.
4. **Phase 1 said so.** `phase1_statistical_audit.md` §(e): "No analysis in this batch
   models spread, commission, or slippage… This has not been ruled in or out."

So the premise of the task brief is confirmed exactly: the cost side of this program's
ledger is one assumed number per symbol, and the program's central negative conclusion
rests on it.

---

## 2. Sources checked

| source | gives | verified | verdict |
|---|---|---|---|
| Dukascopy `ASK_candles_min_1.bi5` | M1 ask candles, same path family as the BID candles this repo already downloads | yes — fetched live, all 3 symbols, both window edges | **GO — primary** |
| Dukascopy `{hh}h_ticks.bi5` | per-tick ask+bid+volumes | yes — 20-byte records decoded, 86–421 ticks/min | **GO — validator / stage-3 refinement** |
| MT5 / HF Markets broker feed | broker-matched spread | partially | see §4 — open item, one-line logging fix available |
| Binance UM futures `bookTicker` | real best bid/ask, crypto | yes — archive listed | limited: **2023-05-16 → 2024-03-30 only** |
| Binance **spot** `bookTicker` | — | yes | **does not exist** (spot daily has only aggTrades/klines/trades) |
| TrueFX | institutional-ECN tick bid/ask | web-checked only | registration required; FX only (no gold) — optional cross-check |

### 2.1 The primary source — verified, not assumed

`https://datafeed.dukascopy.com/datafeed/{SYM}/{Y}/{M-1:02d}/{D:02d}/ASK_candles_min_1.bi5`
exists at the identical path where the repo's own downloader already pulls `BID_…`.
Same LZMA container, same 24-byte `>IIIIIf` record, same seconds-from-midnight key — so
the ask series joins **row-for-row** onto the existing `bars_*.csv`, no resampling, no
alignment work, no new vendor.

Verified coverage (script `probe_dukascopy.py`, results `probe_results.json`):

* 10 sample days spanning 2020-03-17 → 2026-06-10, three symbols: **1440 bid records and
  1440 ask records on every single day, 1440 common minutes, zero non-positive spreads.**
* Window edges re-checked separately (`bxqun0hkb` probe, no retry logic): full 1440-record
  ASK files returned at `2020-01-02` for all three symbols, and at `2026-07-30` /
  `2026-08-03` for USDJPY and GBPJPY. XAUUSD's two 2026-edge requests returned **HTTP 503**
  on that pass — rate-limiting, not absence: the same probe's `2026-06-10` XAUUSD ASK file
  came back complete at 1440 records, and the repo's own XAUUSD bar series ends 2026-06-23
  anyway. Stage 2's downloader must carry retry-with-backoff (the repo's existing
  `download_dukascopy.py` already does) and pace itself; 503s cleared on every retry
  observed here.

### 2.2 Measured spread, by day (median / p95, native price units)

| day | XAUUSD med / p95 | USDJPY med / p95 | GBPJPY med / p95 |
|---|---|---|---|
| 2020-03-17 (COVID) | 0.407 / 0.914 | 0.0070 / 0.0180 | 0.0300 / 0.1030 |
| 2020-10-14 | 0.384 / 0.587 | 0.0030 / 0.0060 | 0.0150 / 0.0240 |
| 2021-06-16 (FOMC) | 0.344 / 0.534 | 0.0030 / 0.0070 | 0.0150 / 0.0230 |
| 2022-03-16 (FOMC) | 0.429 / 0.729 | 0.0040 / 0.0090 | 0.0170 / 0.0370 |
| 2022-10-12 | 0.357 / 0.434 | 0.0080 / 0.0140 | 0.0340 / 0.0570 |
| 2023-05-17 | 0.311 / 0.548 | 0.0060 / 0.0100 | 0.0200 / 0.0350 |
| 2024-08-05 (carry unwind) | 0.440 / 0.550 | 0.0150 / 0.0350 | 0.0390 / 0.0800 |
| 2025-05-14 | 0.800 / 0.970 | 0.0070 / 0.0140 | 0.0200 / 0.0450 |
| 2026-01-14 | 0.610 / 1.070 | 0.0030 / 0.0100 | 0.0150 / 0.0430 |
| 2026-06-10 | 0.610 / 0.860 | 0.0040 / 0.0090 | 0.0160 / 0.0320 |

Two things are already visible and both are material:

* **XAUUSD's spread roughly doubled between 2020–2024 (median 0.31–0.44) and 2025–2026
  (0.61–0.80).** The flat 0.35 "typical" is a 2020–2023 number applied to a 2026 world.
* **USDJPY's real median spread in ordinary conditions is 0.003–0.008, versus the assumed
  0.015 "typical".** The program has been charging USDJPY roughly 2–4× its actual spread.

That is the "could change conclusions in either direction" case, concretely: XAUUSD's
costs have been *understated* in recent years, USDJPY's *overstated* throughout.

### 2.3 Can the cheap route replace the expensive one? — validated

The decisive methodological question for stage 2: M1 ASK candles cost ~7,200 HTTP requests
for 2020–2026 × 3 symbols (~5,200 of them returning data, the rest weekend 404s); hourly
tick files cost ~124,000. Are the candle-derived spreads good enough?

`probe_tick_vs_candle.py` reconstructs, for every minute of a full 24h day (2025-05-14),
the true **time-weighted** tick spread and compares it to `ask_close − bid_close`
(`tick_vs_candle.json`):

| symbol | minutes | candle mean | tick TW mean | bias | MAE | MAE / level | corr | ticks/min |
|---|---|---|---|---|---|---|---|---|
| XAUUSD | 1380 | 0.77866 | 0.77668 | **+0.25%** | 0.0491 | 6.3% | 0.820 | 190 |
| USDJPY | 1436 | 0.00866 | 0.00867 | **−0.13%** | 0.00122 | 14.1% | 0.982 | 109 |
| GBPJPY | 1435 | 0.03196 | 0.03218 | **−0.68%** | 0.00222 | 6.9% | 0.997 | 147 |

Per-**hour** aggregates — the level a session model actually consumes — agree to within
**±5.2% (XAUUSD), ±8.3% (USDJPY), −4.1%/+1.3% (GBPJPY)** on every one of the 24 hours.

**Conclusion: the M1-candle route is an essentially unbiased estimator of the minute's
true time-weighted spread, and is more than accurate enough for a session/hour-conditional
cost model.** Per-minute residual noise (6–14% of level) matters only if stage 2 wants
per-trade cost attribution rather than a conditional model; tick files remain available for
that, and the download budget is the only obstacle.

---

## 3. The time-variation is real, large, and keyed on New York time

Pooled hourly medians over the 10-day × 3-symbol sample (UTC hour):

| | quietest hour | rollover hour | ratio |
|---|---|---|---|
| XAUUSD | 13h: 0.377 | 21h: 0.890 | **2.36×** |
| USDJPY | 13h: 0.0040 | 21h: 0.0310 | **7.75×** |
| GBPJPY | 07h/13h: 0.0170 | 21h: 0.1120 | **6.59×** |

Two structural facts, both verified:

**(a) The spike is the 17:00 New York daily rollover, not a UTC-clock effect.** Comparing a
summer (EDT) and a winter (EST) day directly, the widest hour moves by exactly one hour:

| | 2025-07-16 (EDT) | 2025-01-15 (EST) |
|---|---|---|
| USDJPY widest hour | **21h UTC, median 0.087** | **22h UTC, median 0.055** |
| XAUUSD widest hour | **21h UTC, median 2.10** | **22h UTC, median 1.356** |

Normal-hour medians on those same days are ~0.005 (USDJPY) and ~0.66 (XAUUSD) — so the
rollover hour costs **17× / 3× normal**. Any session model built on UTC hours would smear
this across two hours and halve it. Stage 2 must key on America/New_York local time.

**(b) Within the liquid part of the day the variation is modest.** XAUUSD's hourly medians
run 0.377–0.44 across 00–20h UTC (a 17% band). So "trade only during the London/NY
overlap" is a *small* lever. The large, cheap, entirely unexploited lever is **"never cross
the rollover"** — and with `MAX_HOLD = 80` minutes, a signal firing in the 80 minutes
before 17:00 NY exits directly into the worst quote of the day, which a flat cost number is
structurally blind to.

---

## 4. Open item: Dukascopy is not the account's broker

Dukascopy is a genuine ECN feed and the natural *best-case retail* benchmark. The account
in question trades HF Markets (`HFMarketsGlobal-Demo`), whose commission-free retail
account types quote materially wider. Two things follow:

* For **XAUUSD and GBPJPY** the direction is safe: a wider broker spread only strengthens a
  negative verdict.
* For **USDJPY** it is decision-critical, because that is the symbol where the measured
  spread is at or below the strategy's own breakeven (§5), so the verdict could flip on the
  broker offset alone.

Broker-matched routes found on this machine, in order of cost:

1. **The live pipeline already carries the broker's spread and throws it away.**
   `mql5/XAUUSD_Meta.mq5:155` sends `(double)spread[i] * _Point * 10` as field 5 of every
   bar to the rust server, every minute, for every symbol. Nothing persists it:
   `logs/signals_live.csv` has 16 columns and none is spread. **Adding one column to that
   logger yields a broker-matched, per-minute spread series within weeks, for free.** This
   is the recommended fix regardless of what stage 2 concludes.
2. `MetaTrader5` Python package + a running terminal: `copy_rates_range()` returns a
   `spread` field per bar and `copy_ticks_range()` returns bid/ask. Terminal is installed
   (`C:\Program Files\MetaTrader 5`) but **not running**, and the package is **not
   installed**. Requires the user to start and log in the terminal; history depth is
   broker-limited. Stage-2 task, needs the user in the loop.
3. `bases\HFMarketsGlobal-Demo\ticks\XAUUSD\202605.tkc` (8.1 MB) + `202606.tkc` (2.4 MB),
   `USDJPY\202606.tkc` (0.13 MB). Real broker ticks, but ~6 weeks of coverage only and an
   undocumented binary format. Low priority.
4. MT5 journal logs (24 days, `%APPDATA%\MetaQuotes\Terminal\D0E…\logs\`) carry fills, not
   quotes. Already fully exploited by `exec_slippage_parse.py`.

A published-figure fallback exists — advertised minima of "from 1.2 pips" (Premium,
commission-free) and "from 0.0 pips + ~$3/side/lot FX, ~$10/lot gold" (Zero), taken from
broker and review pages, not from an audited spread table. Marketing minima are not a
session model and should be used only as a one-sided sanity bound.

---

## 5. What the measured spread already implies (stage-1 arithmetic)

`stage4_cost_adjusted.py` reports each symbol's exact breakeven round-trip cost — the raw
mean per-trade edge, the number the cost must beat:

| symbol | n trades | raw PF | **breakeven cost** | assumed "typical" |
|---|---|---|---|---|
| XAUUSD | 639,528 | 1.0897 | **0.180049** | 0.35 (1.94× breakeven) |
| USDJPY | 337,377 | 1.0926 | **0.005664** | 0.015 (2.65× breakeven) |
| GBPJPY | 357,585 | 1.0779 | **0.006470** | 0.025 (3.86× breakeven) |

**These are directly comparable to one spread, not two.** Because `bars_*.csv` are bid
candles and the backtest computes `pnl = dir * (exit_bid − entry_bid)`, the true cost is
exactly one crossing, charged on the ask-crossing leg:

* sell: real P&L `= bid_entry − ask_exit = pnl_backtest − spread(exit)`
* buy:  real P&L `= bid_exit − ask_entry = pnl_backtest − spread(entry)`

so `cost = spread` at *one* timestamp — the exit for a short, the entry for a long. The
book is short-dominated on both paths: counted directly off the signal files,
`direction_bias` is **82.0% sell (XAUUSD, 525,450 / 640,526), 83.0% (USDJPY), 83.4%
(GBPJPY)**, and the live journal is 81 sells / 2 buys. So for ~82% of trades the charge
falls at the **exit**, i.e. with `MAX_HOLD = 80`, on the spread up to 80 minutes *after*
the signal — a conditional distribution nothing in this program has ever looked at, and one
that a flat number cannot represent even in principle.

### 5.1 Measured spread against breakeven (10-day × 3-symbol sample)

Pooling the sample by hour and weighting equally by minute:

| symbol | measured mean spread, all hours | ordinary hours (00–20 UTC) | cheapest hour (median) | breakeven | **measured / breakeven** | assumed / breakeven |
|---|---|---|---|---|---|---|
| XAUUSD | 0.4884 | 0.4615 | 0.377 | 0.18005 | **2.71×** (ordinary 2.56×, best hour 2.09×) | 1.94× |
| USDJPY | 0.00790 | 0.00599 | 0.0040 | 0.005664 | **1.40×** (ordinary **1.06×**, best hour **0.71×**) | 2.65× |
| GBPJPY | 0.02819 | 0.02182 | 0.0170 | 0.006470 | **4.36×** (ordinary 3.37×, best hour 2.63×) | 3.86× |

Read three ways, and all three matter:

* **XAUUSD's assumed cost was too LOW.** Real spread is 2.71× breakeven against the
  assumed 1.94×. Phase 2's XAUUSD-only redesign fails *harder* than it concluded, and
  since even the single cheapest hour of the day is 2.09× breakeven, **no time-of-day
  choice can rescue it** — that lever is closed before stage 2 begins. (This also bears on
  Phase 2's one passing year: the 2026 "pass" was diagnosed as a fixed-cost-vs-rising-price
  artifact; the measured 2025–2026 spread is ~0.61–0.80, i.e. 1.7–2.3× the 0.35 charged.)
* **USDJPY's assumed cost was ~2.5× too HIGH.** Real ordinary-hours spread is 1.06× its
  breakeven, and the cheapest hours sit at **0.71×** — below cost. USDJPY's negative
  verdict is therefore *in play*: it may be an artifact of the assumed number. This is not
  a claim that USDJPY works — §6.1/§6.2 (broker offset, commission) can each reinstate the
  negative on their own — it is a claim that the question is now open and cheaply
  resolvable, on the symbol this program separately validated OOS in 7 of 7 years.
* **GBPJPY changes little and stays rejected** (4.36× vs assumed 3.86×).

Three limits on this table, stated plainly: it is 10 sample days, not the 1,700-day series;
it weights the clock uniformly whereas the strategy's trades are not uniform in time (stage
2 must sample the spread at the actual ask-crossing timestamps); and spread is not the whole
cost (§6.2). `probe_breakeven_clock.py` / `breakeven_clock.json` / `spread_sample.npz`
extend the same computation to 28 days with a New-York-hour breakdown and per-minute
below-breakeven fractions.

---

## 6. Threats to validity, stated before stage 2 runs

1. **Broker mismatch** (§4) — the single largest one. Decision-critical for USDJPY only.
2. **Dukascopy raw spread excludes commission.** An ECN account paying ~$3/side/lot adds
   ~0.2–0.3 pips to FX and ~$0.10/oz-equivalent to gold. Stage 2 must model
   `cost = spread + commission`, not spread alone, and must state which account type it is
   pricing.
3. **Fill-at-the-quote.** The model assumes a market order fills at the top of book. This
   program's own live journal supports that at 0.01 lots: measured slippage against the
   reconstructed same-side reference is ≈ 0 and slightly favourable (§1.3). That is a real
   validation of the *price-taker, no-impact* assumption at this size — and it is why the
   impact machinery from the earlier execution threads is the wrong tool here.
4. **The limit-order branch of the brief is not answered by spread data.** Capturing the
   spread instead of paying it requires a fill-probability model (adverse selection: your
   passive order fills preferentially when the market is about to move against you). Tick
   data supports estimating this; the M1 candles do not. Treat it as stage 3, and do not
   let stage 2 quietly assume free spread capture.
5. **Sample size.** Every number in §2.2, §3 and §5.1 comes from a **10-day** sample
   (plus the two DST comparison days and one full tick day), not the ~1,700-day series.
   `probe_breakeven_clock.py` extends it to 28 days. These are for a GO/NO-GO on
   feasibility; none of them is a conclusion about the strategy.
6. **Selection risk.** With a per-minute cost series in hand it becomes trivially easy to
   search over session filters until something passes. This program's own recorded lesson
   from the crypto thread is *pre-register the stratification, not just the statistic and
   the threshold*. Stage 2 must commit its session definitions, its cost formula and its
   decision rule in a separate, earlier commit than any result.

---

## 7. By-products for the xauusd_system project (independent of this thread's outcome)

Found while verifying sources; each is a code-level fact, not an inference:

1. **Live/replay train–serve skew on the spread channel.** The EA sends real broker spread
   as bar field 5 (`XAUUSD_Meta.mq5:155`); replay hard-codes `0.0` (`main.rs:376`); and
   `scatter.rs:74` feeds that field straight into the model as
   `x[i][5] = bars[i][5];  // reserved (always 0.0)`. The comment is true of replay and
   false of live. The scatter features the actor was trained on therefore differ from the
   ones it is served in production by a nonzero constant-ish channel. Magnitude and
   downstream effect are **not** measured here — this is a code-reading finding that the
   xauusd_system project should verify by running both paths.
2. **`signals_live.csv` should log the spread field** (§4.1) — one column, and it converts
   the live account into a broker-matched data collector.
3. **Cost is one spread, not two** (§5). Any future cost audit that charges a "round trip"
   as two crossings on bid bars is double-counting.
4. **SL/TP barrier side.** MT5 triggers a *sell* position's SL/TP on the **ask**, while the
   backtest tests bid highs/lows. For shorts this makes modelled stops fire late and
   modelled targets fire early — a second, separate spread-driven bias in the barrier
   logic, distinct from the crossing cost. Note this is the *wrong direction* to explain
   the buy/sell SL-hit-rate asymmetry the project already patched (memory: "asymmetric SL
   fix"), so no claim is made there; it is an independent modelling error.

---

## 8. Recommendation

**PROCEED to stage 2**, using Dukascopy M1 ASK candles as the primary spread source
(validated against tick data in §2.3). **Primary target: USDJPY** — the one symbol whose
verdict §5.1 puts back in play, and independently the one with 7-of-7 OOS years. XAUUSD and
GBPJPY are run alongside as pre-committed negative controls: §5.1 already predicts both
stay rejected and that no session filter rescues either, so if the stage-2 machinery
"rescues" them that is evidence the machinery is overfitting, not that the strategy works.
Shape:

1. Commit a pre-registration (§6.6) — session definitions in America/New_York time, the
   cost formula `cost = spread(ask-crossing leg) + commission`, the decision rule, and the
   thresholds — in its own commit, before downloading the ask series.
2. Download 2020–2026 ASK M1 for the three symbols (~7,200 requests, ~45–60 min with
   polite pacing and retry-on-503). Verify row-for-row alignment against the existing
   `bars_*.csv`.
3. Replace the flat `cost` in `stage4_cost_adjusted.py:141` with a per-trade lookup at the
   ask-crossing leg's timestamp (exit for the ~82% shorts, entry for the longs), plus an
   explicit commission term, and re-run the Phase 2 gate — per calendar year, as this
   project's discipline requires.
4. Resolve the broker offset before drawing any USDJPY conclusion — at minimum by landing
   the one-column `signals_live.csv` fix (§4.1) so a broker-matched series starts
   accumulating, and ideally by an `MetaTrader5.copy_rates_range()` pull with the user
   present.
5. Report the honest result in **both** directions: a symbol whose costs were overstated is
   as reportable as one whose costs were understated, and neither is a green light to
   resume trading on its own.

The reason to proceed is not that a positive result is expected. It is that this program's
central conclusion — "stay paused indefinitely" — currently rests on three assumed scalars,
and a 40-minute download from a source the repo already uses replaces all three with
measured, minute-resolution, session-conditional reality. That is an unusually cheap way to
find out whether the program's own headline is right for the right reason.

---

## Artifacts

* `applications/price_taker_execution/probe_dukascopy.py` → `probe_results.json`
  (coverage + per-day + per-UTC-hour spread, 10 days × 3 symbols, plus tick spot-checks)
* `applications/price_taker_execution/probe_tick_vs_candle.py` → `tick_vs_candle.json`
  (full-day tick vs candle validation)
* `applications/price_taker_execution/probe_breakeven_clock.py` → `breakeven_clock.json`,
  `spread_sample.npz` (28 days × 3 symbols per-minute spread series, NY-hour breakdown,
  breakeven comparison). **This one extends §5.1 from 10 to 28 days and was still running
  against a rate-limiting endpoint when this document was committed** — the script and its
  frozen day list are committed; the outputs land separately. Nothing in §5.1 depends on
  it: §5.1's numbers are computed from `probe_results.json`, which is committed.

Reproduction: all three scripts are standalone, depend only on the standard library
(`probe_breakeven_clock.py` additionally on numpy), and hard-code their sample dates, so
each re-run hits exactly the same files.
