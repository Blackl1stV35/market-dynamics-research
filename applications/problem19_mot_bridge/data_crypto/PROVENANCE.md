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

## Quoting convention (the thing that must not be got wrong)

Deribit BTC options have contract size 1 BTC and are **quoted in BTC**. The settled payoff of a
call is `(S_T − K)^+ / S_T` BTC, whose USD value at expiry is exactly `(S_T − K)^+` — an ordinary
USD vanilla. The premium, however, is paid in BTC **today**, so

>   `price_USD = price_BTC × spot index`   (NOT `× underlying_price`, the forward).

`p19e_deribit.py` does not take this on faith: it fits put–call parity under both conversions and
reports which one is consistent (S1 of the note).
