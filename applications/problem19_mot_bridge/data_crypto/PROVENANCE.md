# Provenance — Deribit crypto data (problem 19 applied bridge, crypto round)

All files in this directory were pulled by `../p19e_fetch.py` from Deribit's **public,
unauthenticated** JSON-RPC endpoints under `https://www.deribit.com/api/v2/public/`.
No API key, secret, token or account credential was used, and none is stored here.

**Pull timestamp: 2026-08-23T02:09:00Z.**

| file | endpoint | content |
|---|---|---|
| `btc_book_summary_options.json` | `get_book_summary_by_currency(currency=BTC, kind=option)` | the entire live BTC option chain, one row per instrument (bid/ask/mark in **BTC**, `mark_iv`, `underlying_price` = the per-expiry future, `estimated_delivery_price` = spot index, OI, volume) |
| `eth_book_summary_options.json` | same, ETH | entire live ETH option chain |
| `btc_book_summary_futures.json`, `eth_book_summary_futures.json` | `get_book_summary_by_currency(kind=future)` | the futures curve, used as an independent cross-check on the parity-implied forwards |
| `btc_index.json`, `eth_index.json` | `get_index_price(index_name=btc_usd / eth_usd)` | spot index at pull time |
| `dvol_btc_daily.json`, `dvol_eth_daily.json` | `get_volatility_index_data(resolution=43200)` | **the full DVOL history**, 12-hour candles, `[timestamp_ms, open, high, low, close]`, 3,957 candles each spanning 2021-03-24 → 2026-08-23 (= 1,978 days ≈ 5.42 years). Paginated by walking the end timestamp backwards; the endpoint caps a single call at 1,000 candles. |
| `btc_perp_daily.json`, `eth_perp_daily.json` | `get_tradingview_chart_data(BTC-PERPETUAL, resolution=1D)` | 2,427 daily OHLC bars from 2020-01-01 |
| `btc_last_settlements.json` | `get_last_settlements_by_currency(type=settlement, count=100)` | recent settlement sample (index fixings) |

## Addendum — crypto round 4 (`deribit_btc_forward_construction_fix.md`)

One file was added by a **second, later pull**; everything above is untouched.

**Pull timestamp: 2026-08-23T15:43:42Z**, by `../p19h_fetch_futures.py`, from the same
**public, unauthenticated** base URL. No API key, secret, token or account credential was used,
and none is stored here.

| file | endpoint | content |
|---|---|---|
| `btc_dated_futures_daily.json` | `get_tradingview_chart_data(instrument_name=BTC-<D><MON><YY>, resolution=1D)` | daily OHLCV history of **294** dated BTC futures, 2021–2026, **14,145 bars**, volume > 0 only |

**Why the instrument names are guessed rather than listed.** `get_instruments(currency=BTC,
kind=future, expired=true)` returns only instruments that expired in the **last day** — probed on
2026-08-23 it returned exactly one row, `BTC-23AUG26`. But `get_tradingview_chart_data` serves the
full history of an expired dated future when the instrument is **named explicitly**. Deribit's BTC
futures are `BTC-<D><MON><YY>` (no leading zero on the day) expiring 08:00 UTC, and every one in
this period expires on a Friday, so the fetcher tries all 313 Fridays from 2021 to 2027 and keeps
the 294 that return traded bars.

**Post-expiry bars are dropped.** After its last trading day an instrument's daily bar repeats its
settlement price forever at **volume 0**; keeping those would manufacture a quoted price on days
the contract no longer traded, so only `volume > 0` bars are stored.

## Quoting convention (the thing that must not be got wrong)

Deribit BTC options have contract size 1 BTC and are **quoted in BTC**. The settled payoff of a
call is `(S_T − K)^+ / S_T` BTC, whose USD value at expiry is exactly `(S_T − K)^+` — an ordinary
USD vanilla. The premium, however, is paid in BTC **today**, so

>   `price_USD = price_BTC × spot index`   (NOT `× underlying_price`, the forward).

`p19e_deribit.py` does not take this on faith: it fits put–call parity under both conversions and
reports which one is consistent (S1 of the note).

## Addendum — crypto round 6 (`deribit_btc_call_spread_reformulation.md`)

Six files were added by a **third pull**; everything above is untouched.

**Pull timestamp: 2026-08-24T02:44:43Z**, by `../p19j_fetch_market.py`, from the same
**public, unauthenticated** base URL `https://www.deribit.com/api/v2/public/`. No API key,
secret, token or account credential was used, and none is stored here.

| file | endpoint | content |
|---|---|---|
| `btc_book_summary_option_combos.json`, `eth_book_summary_option_combos.json` | `get_book_summary_by_currency(currency=BTC/ETH, kind=option_combo)` | Deribit's live **listed option-combo** book — multi-leg strategy instruments (`CS` call spread, `PS` put spread, `STRG` strangle, `ICOND` iron condor, `CDIAG`/`CCAL`/`PCAL` diagonals and calendars) with their **own order books and their own quoted bid/ask**. 11 BTC combos, 10 ETH. This is what makes round 6's benchmark apples-to-apples: a model-free call-spread band can be compared against a **real call spread's real quoted spread** rather than against a single vanilla's. |
| `btc_book_summary_options_r6.json`, `eth_book_summary_options_r6.json` | `get_book_summary_by_currency(kind=option)` | the vanilla chains **re-pulled at the same instant** as the combos, so a combo quote and its own legs' quotes are simultaneous. 998 BTC and 888 ETH instruments. |
| `btc_index_r6.json`, `eth_index_r6.json` | `get_index_price` | spot index at that instant (BTC 77,444.25, ETH 2,445.99) |

**Why the chain was re-pulled rather than reused.** The round-1 chain is dated 2026-08-23T02:09:00Z
and the combos are 2026-08-24T02:44:43Z. Round 6 §5.2 measures the median quoted spread on the
2026-10-30 expiry moving **0.1000% → 0.1500% of spot in that one day** — a 1.5× move, larger than
the effect the round is measuring — so mixing the two pulls in one ratio would have been a real
defect. Every conclusion in round 6 §5 uses one pull for both numerator's benchmark and denominator.
