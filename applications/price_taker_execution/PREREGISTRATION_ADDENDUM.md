# Stage 2 pre-registration — addendum

Written **after** the pre-registration commit (`3baf8de`) and **before** any stage-2
P&L number was computed. Two things changed between writing the plan and being able
to execute it: a hard data-availability constraint, and a data-integrity discovery in
the underlying bar files. Both are recorded here *before* results so that neither can
be mistaken for a post-hoc adjustment. **No threshold in the original pre-registration
is modified.**

---

## A. Data-availability constraint → a modelled spread instead of a full M1 pull

The original plan was a full per-minute BID+ASK pull, ~14,400 day-requests. Measured
reality of the Dukascopy M1 endpoint from this machine, 2026-08-05:

* **15–35 s per successful request** (one-shot, no concurrency).
* At 24 concurrent requests, 5/24 succeeded, 19/24 died with `WinError 10060` after ~21 s.
* At 5 concurrent, 8/24 succeeded, the rest returned `HTTP 503` / `504`.

That is ~90 hours of wall time for the full pull — infeasible. Two substitutes were
found, and both are used:

1. **`{Y}/{M}/{SIDE}_candles_hour_1.bi5`** — a *whole month* of hourly candles in one
   ~2 s request. 78 months × 3 symbols × 2 sides ≈ 470 requests instead of 14,400.
   This gives the spread **level** across the entire 2020–2026 window, but samples
   only the last minute of each hour, which misplaces the 17:00-NY rollover spike
   (the widening straddles an hour boundary).
2. **A deterministic stratified M1 day sample** — 2 weekdays per calendar quarter,
   2020Q1–2026Q2 = 52 days per symbol, BID+ASK, seed `20260805`
   (`download_m1_sample.py`). This gives the intraday **shape**, including the
   rollover, at true minute resolution.

**Pre-registered spread model (fixed here, before any P&L is computed):**

```
s(sym, t) = L(sym, month(t)) · Φ(sym, nybucket(t))
```

* `Φ` — intraday shape, mean-1-normalised over the trading day, estimated by
  America/New_York 5-minute bucket (288 buckets) from the pooled M1 sample.
* `L` — calendar-month spread level, taken as the monthly mean of the hourly-file
  spread multiplied by a per-symbol bias correction
  `k(sym) = mean(M1 minute spread) / mean(hour-close spread)` measured on the sample
  days themselves.
* Minutes with no model coverage fall back to the symbol's month level (`Φ = 1`).
* **Primary** run uses this conditional mean. **Robustness** run multiplies it by a
  seeded draw from the empirical multiplicative-residual distribution (seed 42), to
  check that spread dispersion/spikes do not change the verdict.
* Diagnostics reported unconditionally: the model's out-of-sample fit on held-out
  sample days (13 of the 52, every 4th, held out before fitting), and the ratio of
  modelled to measured mean spread per NY hour.

Everything downstream — cost tiers T0/T1/T2, session variants S0–S5, limit-order
policy, gates F1–F4 — is unchanged.

## B. Data-integrity discovery: the bar files' `high` and `close` columns are swapped

While decoding the ASK feed it became clear that Dukascopy's `.bi5` candle record is

```
>IIIIIf  =  (seconds_from_period_start, OPEN, CLOSE, LOW, HIGH, volume)
```

whereas `d:\xauusd_system\download_dukascopy.py:39` declares it as
`(ms, open, high, low, close)` and writes the CSV columns in that order. The
consequence is that in every `bars_*.csv` in the program, the column labelled `high`
contains the bar's **close** and the column labelled `close` contains the bar's
**high** (`open` and `low` are correct).

This is verified two ways in `verify_ohlc_order.py` and its committed JSON output;
the internal-consistency test alone is decisive and uses only the program's own
files, with no network access. It is recorded here as a **data fact discovered before
any stage-2 P&L was computed**, not as a result.

**Pre-registered handling (fixed here):** every stage-2 configuration is run on
**both** bar readings and both are reported —

* `as_is` — columns taken at face value, i.e. exactly the series every existing
  backtest in the program consumed. This is the like-for-like comparison against
  `stage4_cost_adjusted.py`, and the *only* reading under which stage-2 numbers are
  comparable to the program's published ones.
* `corrected` — true High = the CSV `close` column, true Close = the CSV `high`
  column.

The `corrected` reading changes the *trade simulation* only. The signal files
(`signals_v08_*.csv`) were produced by the rust engine replaying the mislabelled
bars, so their features remain contaminated; re-deriving them is out of scope for
this stage and the residual bias from that channel is explicitly **not** claimed to
be corrected. Any conclusion drawn from the `corrected` reading must carry that
caveat.

**Gate G-D3 (new, pre-registered):** if the `corrected` reading removes the raw
(pre-cost) edge — full-sample raw profit factor falling to ≤ 1.00 — then the cost
question is moot for that symbol and stage 2 reports it as such rather than
continuing to tune costs against an artefactual edge. This gate is stated before the
number is known and cannot be moved afterwards.
