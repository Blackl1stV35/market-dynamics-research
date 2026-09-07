# Provenance — CoinMetrics exchange-flow data (crypto_prop_trading, on-chain netflow candidate)

All files in this directory were pulled by
`../../applications/crypto_prop_trading/fetch_onchain_flows.py` from CoinMetrics'
**public, unauthenticated community API** at
`https://community-api.coinmetrics.io/v4/timeseries/asset-metrics`.
No API key, secret, token or account credential was used, and none is stored here.

**Pull timestamp: 2026-09-07T08:02:33Z.**

| file | request | content |
|---|---|---|
| `btc_flows.json` | `assets=btc&metrics=FlowInExNtv,FlowOutExNtv,SplyExNtv,FlowInExUSD,FlowOutExUSD,PriceUSD&frequency=1d&start_time=2015-01-01` | **4,267** daily rows, 2015-01-01 → 2026-09-06 |
| `eth_flows.json` | same, `assets=eth` | **4,057** daily rows, 2015-07-30 → 2026-09-06 |
| `fetch_meta.json` | — | row counts and spans at pull time |

Each stored row keeps CoinMetrics' `<metric>-status` and `<metric>-status-time` companion
fields **verbatim**. They are the only record of the data's vintage and they cannot be
reconstructed after the fact, which is the whole reason they are preserved.

## Metric definitions used

* `FlowInExNtv` / `FlowOutExNtv` — coins moving **onto** / **off** exchanges that day, native units.
* `SplyExNtv` — coin supply **held on** exchanges (a level, not a flow).
* `FlowInExUSD` / `FlowOutExUSD` — CoinMetrics' own USD conversion (cross-check only).
* `PriceUSD` — CoinMetrics reference price (cross-check only).

## What the pull established about day-stamping (verified, not assumed)

* A row stamped day `D` at 00:00 UTC is the aggregate over calendar day `D`, i.e. `[D 00:00, D+1 00:00)` UTC.
  Verified two independent ways:
  1. `SplyEx_D − SplyEx_{D−1} == FlowIn_D − FlowOut_D` — corr **+0.9959**, slope **+0.9986** for BTC
     (residual 1e-10 coins, floating-point exact); corr **+0.9994**, slope **+0.9996** for ETH once the
     top 1 % of residual days are trimmed. The *forward* difference correlates at only ~+0.07/+0.02.
  2. `PriceUSD_D` matches the Binance close at the **end** of calendar day `D` to a median **0.10 %**,
     versus 0.72 % for the day VWAP and 1.35 % for the day-start close.
* First publication is **~1–2 h after the day closes** (BTC median 2.02 h, p99 3.89 h;
  ETH median 1.04 h, p99 6.55 h), measured on rows that were never subsequently rewritten.

## DATA-VINTAGE WARNING — read before reusing these files

CoinMetrics tags every value `flash` (preliminary), `reviewed` or `revised`. On the community tier:

* **BTC: 100 % of all 4,267 rows are `flash`.** There is not one `reviewed`/`revised` BTC row in the
  whole history — `status=reviewed` and `status=revised` both return zero rows for BTC over all time.
* **ETH: `reviewed` (final) through 2022-05-29 (2,496 rows), `flash` for every day after** (1,561 rows).

Worse, the `-status-time` stamps show large **bulk rewrites of already-published history**:

* BTC: **70** bulk-rewrite events; **4,123 / 4,267 rows (96.6 %)** were rewritten at least once.
  The entire 2015–2026 series was rebuilt across **2026-04-01 … 2026-04-20**; the deepest single
  rewrite reached **4,110 days** back.
* ETH: **17** bulk-rewrite events; **2,762 / 4,057 rows (68.1 %)** rewritten at least once. The most
  recent (2026-05-07 … 05-09) reached **264 days** back — it rewrote data that had already been
  published for months.

**So the values in these files are largely NOT the values a trader would have seen at decision
time.** Backtesting on them is a genuine look-ahead exposure that is invisible in the price data.
The *magnitude* of the revisions cannot be measured from a single pull.

**This archive exists so that it can be.** A future session should re-pull the same request and
diff it against these files row by row; the difference is the revision distribution, and that is
the number this candidate could not obtain. Do not overwrite these files — write the new pull
beside them.

Direction of the bias: a revision can only make the archived signal cleaner or more complete than
the live one, so it **inflates** backtest results. A negative verdict computed on this data stands
a fortiori; a positive one cannot be promoted on this data alone.

## Known artifact in `SplyExNtv` (ETH)

Roughly 1–5 % of ETH days carry a large jump in the supply **level** with no matching flow — up to
**5.4 M ETH on 2025-02-19**. These are exchange-address coverage/re-classification changes, not
economic flows. They live in the supply series; the flow series is unaffected. Anyone building a
strategy on exchange **reserves** (the level) rather than **flows** would be trading CoinMetrics'
bookkeeping on those days.

## Not available on this tier (disclosed, not silently dropped)

* `frequency=1h` → "not available with supplied credentials". Daily is the only free frequency, so
  the papers' 1–6 **hour** horizons cannot be replicated, only a daily analogue tested.
* USDT / stablecoin exchange-flow metrics (Chi et al.'s Rule 2) are not served — **untested**, not null.
* Entity-clustered flows (Chainalysis/Nansen class) do not exist in any free source — out of scope.
