# data/crypto — raw data provenance

Fetched 2026-08-02 by `applications/crypto_regime/fetch_data.py`. All sources are
public and keyless (no API key, no auth) — verified working on that date.

| file | contents | source | range |
|---|---|---|---|
| `btc_1d.csv` | BTC/USD daily OHLCV (UTC days) | Binance spot `api/v3/klines` BTCUSDT (2017-08-17→); Coinbase Exchange `products/BTC-USD/candles` for 2015-07-20→2017-08-16 | 2015-07-20 .. 2026-08-02 (4032 rows) |
| `eth_1d.csv` | ETH/USD daily OHLCV (UTC days) | Binance ETHUSDT (2017-08-17→); Coinbase ETH-USD for 2016-06-01→2017-08-16 | 2016-06-01 .. 2026-08-02 (3715 rows) |
| `btc_funding.csv` | BTCUSDT USDT-M perpetual funding rates (8h cadence) | Binance `fapi/v1/fundingRate` | 2019-09-10 .. 2026-08-02 (7554 rows) |
| `eth_funding.csv` | ETHUSDT perpetual funding rates | same | 2019-11-27 .. 2026-08-02 (7320 rows) |
| `dgs3mo.csv` | 3-month US T-bill yield (daily, %), for the reference gross return R | FRED `fredgraph.csv?id=DGS3MO` | 2014-01-02 .. 2026-07-30 |

Notes / gotchas found while fetching:

- Binance `fundingRate` with an out-of-range `startTime` (e.g. 0) silently returns
  the **most recent** records, not the earliest — pagination must walk forward from a
  real listing-era timestamp with explicit `startTime`/`endTime` windows.
- Coinbase candles endpoint returns newest-first within each chunk and caps at 300
  candles/request; rows are deduped and sorted ascending before writing.
- The two OHLCV sources are different venues (Coinbase USD vs Binance USDT); the
  `source` column marks each row. The splice point (2017-08-17) predates every event
  analyzed except the early-2017 run-up, which sits entirely inside the Coinbase span.
- USDT/USD basis is ignored (typically <1%, but was several % briefly in 2017-2018).
