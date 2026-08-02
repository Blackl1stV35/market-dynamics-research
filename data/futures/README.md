# data/futures — raw data provenance

Fetched 2026-08-02 by `applications/futures_execution/fetch_data.py`. Source: Yahoo
Finance v8 chart API (`query1.finance.yahoo.com/v8/finance/chart/{sym}`), keyless,
verified working on that date. Daily bars; dates are exchange-local session dates
(timestamp + gmtoffset from the API). Rows with null close dropped; deduped by date.

| file | contents | Yahoo symbol | range |
|---|---|---|---|
| `es_f.csv` | e-mini S&P 500 continuous front-month futures OHLCV (CME) | `ES=F` | 2000-09-18 .. 2026-07-31 (6531 rows) |
| `gspc.csv` | S&P 500 cash index OHLCV | `^GSPC` | 1970-01-02 .. 2026-07-31 (14266 rows) |
| `gc_f.csv` | COMEX gold continuous front-month futures OHLCV | `GC=F` | 2000-08-30 .. 2026-07-31 (6503 rows) |
| `gld.csv` | SPDR Gold Shares ETF OHLCV (spot-gold proxy, ~1/10 oz, ~0.40%/yr expense drag) | `GLD` | 2004-11-18 .. 2026-07-31 (5458 rows) |

Notes / gotchas found while fetching:

- `range=max` truncates on some symbols; explicit `period1=0&period2=<now>` returns full
  history.
- Yahoo purges **expired** individual futures contracts (e.g. `GCJ24.CMX` → Not Found;
  active ones like `GCZ26.CMX` work). Historical per-contract curve data (front AND
  second month simultaneously) is therefore NOT freely available; only continuous
  front-month splices. The continuous series switches to the next contract near each
  roll (vendor rule ≈ volume crossover), which injects a calendar-spread-sized jump into
  the series around every roll — the analysis must censor/handle this (see
  `applications/futures_execution/preregistration.md` §4).
- Stooq (`stooq.com/q/d/l/?s=gc.f`) was tried as an alternative/cross-check source and is
  behind a JavaScript proof-of-work anti-bot gate as of 2026-08-02; not used.
- `gc_f.csv` has 419 zero/missing-volume days (mostly early years); volume is only used
  as an event-size proxy and such events are dropped from the size regression.
- Futures daily "close" is the Globex electronic-session close (~17:00 ET); `^GSPC` and
  `GLD` close 16:00 ET. The ≤1h asynchronicity adds noise to the futures-minus-cash
  basis; it is symmetric between event and placebo windows by construction.

CORRECTION (2026-08-02, found by the post-test diagnostic
`applications/futures_execution/diagnose_splice.py` — original rows above kept as
fetched):

- `ES=F` is NOT rolled at the institutional roll (expiry−6 trading days); Yahoo tracks
  the expiring contract until its termination and switches AT the 3rd-Friday expiry:
  event-aligned mean volume collapses into offset −1 (~260–430k) and jumps back
  (~1.4–1.8M) at offset 0, where mean Δbasis spikes +18bp (pre-2016) / +31bp (2016+) —
  the calendar-spread splice jump. Offsets ≤ −1 are the old contract, ≥ 0 the new one.
- `GC=F` is NOT the active front month. It tracks the SPOT-MONTH contract including
  non-active delivery months: mid-month daily volume is ~2–1,200 contracts (the real
  active gold front trades ~10⁵/day), spiking only around month-end contract switches.
  Its closes are thin, stale prints; the series never tracks the contracts in which the
  gold roll actually occurs and is unfit for impact measurement.
