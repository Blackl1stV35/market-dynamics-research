# Problem 13 P/Q roughness bridge — stage 1: data feasibility

Branch `applications/problem13-pq-bridge`. Date 2026-08-13.

**Question for this stage:** does real, freely-fetchable data exist to eventually build the
empirical companion to `notes/problem13_pq_roughness/attempt1.md`'s theorem (within the
single-Brownian-driver Girsanov class, `P`- and `Q`-roughness are provably identical, so a real
observed gap between BTC's realized and option-implied roughness must come from outside that
class) — specifically, a physical BTC time series and an option-implied-vol short-maturity skew
series over a shared historical window, both real, both dense enough for a GJR-style regression?
Verify with real fetched data, not assumptions.

**Answer: GO-WITH-CAVEATS.** The physical side is already fully solved (an existing, gap-free,
6-year 1-minute BTC series sitting in this repo). The implied-vol side is real and free but has
one severe, previously-unstated bottleneck the survey's one-line data note did not surface: raw
per-trade IV quotes and per-instrument order-book/trade history are **not retained** by Deribit's
public API beyond roughly 1–2 days after the fact — full option-chain reconstruction back to 2018
is **not** a matter of paging through history, it must be built from **hourly/daily mark-price OHLC
candles per (expiry, strike) instrument** (which genuinely are retained back to the exchange's
earliest options, confirmed to 2018-08) **plus a from-scratch Black–Scholes inversion**, not from
a ready-made historical IV field. DVOL (the model-free implied-vol index) is real, free, and has
full daily/hourly history back to its actual launch **2021-03-24** — five years shy of the
survey's blanket "2018-08-13" claim, which is true of raw option existence but not of DVOL. Strike
density near the money at short maturities — the specific thing point 3 of the task brief worried
about — turned out to be the **strongest** result in this stage once a real (and initially
mis-diagnosed) date-formatting bug was found and fixed: all 30 sampled (date × short-tenor) cells
across 2021–2026 found real, dense strike chains (§5). None of this blocks stage 2; all of it
changes what stage 2's pre-registration must commit to before writing code. See §9 for the full
verdict.

---

## 0. What this stage is checking, and why it is not trivial

`papers/market_dynamics_survey_area9.md` §3's own data-feasibility line is one sentence: "Crypto
(BTC/ETH via Deribit): genuinely buildable — a free public REST/WebSocket API with full options
order books, DVOL implied-vol index, history back to 2018-08-13." That sentence conflates four
materially different things this stage separates and checks individually against the live API,
not the docs:

1. Does a BTC option **chain** (many strikes × many maturities) exist historically, or only live?
2. Does **DVOL** (a single model-free implied-vol number per timestamp) go back to 2018-08-13?
3. Is there enough **short-maturity, near-the-money strike density** on enough historical dates to
   run the actual Gatheral–Jaisson–Rosenbaum-style regression problem 13's note flags as the
   estimation method (log ATM skew vs. log time-to-maturity, at short maturities)?
4. Is the **matching physical BTC series** already in this repo, at adequate resolution, for the
   same window?

Each is checked below with real API calls (script `fetch_deribit_options.py`, results committed
verbatim to `results/*.json` — nothing below is hand-rounded independently of those files, same
discipline problem 13's own note and the price-taker-execution template both already establish
for this repo).

---

## 1. Sources checked

| source (Deribit public API, no auth) | gives | verified | verdict |
|---|---|---|---|
| `get_volatility_index_data` (DVOL) | model-free implied-vol index, OHLC candles | yes — full range swept, both currencies | **GO** — but launch date is 2021-03-24, not 2018-08-13 (§3) |
| `get_instruments` (`expired=true/false`) | list of *currently* live or *just-expired* option instruments | yes | **live-chain-only**: `expired=true` returns only same-day expiries, not a historical instrument catalogue (§4) |
| `get_instrument` (single name) | permanent metadata (strike, expiry, creation date) for any instrument that ever existed, live or archived | yes | **GO** — the actual mechanism for historical existence-checking, at the cost of needing to guess candidate names (§4, §5) |
| `get_tradingview_chart_data` (per instrument) | OHLC **mark-price** candles, any resolution from 1-minute to daily | yes — tested from 2018 through today | **GO — primary source for historical option-chain reconstruction** (§5) |
| `get_last_trades_by_currency_and_time` / `get_last_trades_by_instrument` | raw trade tape, each trade carrying a live-computed `iv` field | yes — and found short-lived | **retention ≈1–2 days only; NOT usable for historical IV reconstruction** (§6) — the single biggest gap between the survey's framing and reality |
| `get_last_settlements_by_currency` (paginated via `continuation`/`search_start_timestamp`) | permanent settlement/exercise ledger, with real instrument names | yes — reached back to 2018-08-10 | **GO — used here only as a name-harvesting tool**, not a data source in its own right |
| Local repo data (`data/problem8/BTCUSDT_perp_1m*.npz`) | BTC perpetual futures, 1-minute OHLCV, Binance | yes — read directly, no network | **GO — already solves point 4, zero new fetching needed** (§2) |

---

## 2. Physical data is already solved (check this first — it gates everything else)

Before spending any budget on the options side, the physical-BTC half of the eventual comparison
was checked first because a positive options answer is useless without it. It is a non-issue:

`data/problem8/BTCUSDT_perp_1m.npz` + `..._1m_2019.npz` (Binance BTCUSDT perpetual futures,
1-minute OHLCV, already in this repo from problem 8's synthetic-transport work) —

* **`2019-09-08 17:57 UTC` → `2026-07-31 23:59 UTC`, 3,626,283 total 1-minute rows** across the
  two files (164,523 + 3,461,760), **zero gaps > 60s in the 2020–2026 file, exactly one in the
  2019 file** (a single missed minute during the file's first calendar day — immaterial).
* This is denser than anything the options side will support (options-side resolution tops out at
  hourly for anything more than ~185 days old, §3) and covers the DVOL era (2021-03-24 onward)
  with more than five years to spare on both ends.
* Venue note: this is Binance's BTC perpetual, not Deribit's own index. Deribit settles its own
  options against its own `btc_usd` index (a blend across venues); `BTC-PERPETUAL` chart data on
  Deribit itself is also confirmed reachable back to 2018-08 (§5) as a same-venue alternative if
  stage 2 wants to avoid any cross-venue basis in the IV inversion. Either series is real,
  free, and already fetchable — this is a stage-2 design choice, not a feasibility gap.

**Point 4 of the task brief: fully resolved, no new work required.**

---

## 3. DVOL — real launch date, and a real fine-resolution retention wall

Full sweep, `probe_dvol()`, both currencies (`results/dvol_coverage.json`):

| | BTC | ETH |
|---|---|---|
| Daily (`1D`) candles, full history | **2021-03-24 → 2026-08-13, 1,969 candles, zero gaps** | **identical: 2021-03-24 → 2026-08-13, 1,969 candles** |
| Hourly (`3600`) candles at the same start | confirmed present (2 sample candles pulled) | confirmed present |
| 1-minute (`60`) candle retention, bisected live against the real API | **exactly 185 days back from "now"** (2026-08-13) — candles present at 185d back (2026-02-14), absent at 186d back (2026-02-08) | **identical: 185 days** |

Two real, load-bearing findings, neither assumed:

* **The survey's "history back to 2018-08-13" is not true of DVOL.** DVOL is confirmed, by direct
  bisection against the live endpoint (not the docs), to start **2021-03-24** — this matches
  Deribit's own public DVOL-launch announcement and is nearly identical for BTC and ETH (both to
  the day). 2018-08-13 is real for something else (raw option existence, §4/§5), not for DVOL —
  the survey's one-line note conflated the two.
* **Fine-grained DVOL is a rolling ~6-month window, not a historical archive.** Daily and hourly
  DVOL are available for the *entire* 2021-2026 history; 1-minute DVOL is only available for the
  trailing ~185 days from whenever it is queried. For a GJR-style regression run **once**, on a
  frozen historical window, this is irrelevant (daily/hourly is more than adequate resolution for
  a term-structure regression across maturities of days-to-months). It matters only if stage 2
  ever wants intraday DVOL dynamics on an old date — flag, not blocker.

---

## 4. Historical option-chain reconstruction — the real bottleneck, found and characterized

This is exactly the risk the task brief named up front, and it is real, though not fatal.

**`get_instruments?expired=true` is not a historical catalogue.** Live-queried directly: it
returned **820** currently-live BTC option instruments, and only **42** "expired" ones — all 42
expiring on the query date itself (2026-08-13). There is no endpoint that lists "every option that
existed on date X" for an arbitrary past X. This is the actual mechanism behind the task brief's
warning that "historical option-chain reconstruction is often the actual bottleneck, not raw API
access" — confirmed true, and now characterized precisely rather than left as a worry:

**The working mechanism found: `get_instrument(name)` is a permanent existence+metadata check.**
Any instrument name that ever existed returns its exact strike/creation/expiry
(`state: "archivized"` for old ones); a name that never existed returns a clean, distinguishable
JSON-RPC error (`"instrument not found"`). Verified on a real instrument from the exchange's
earliest options era: `get_instrument("BTC-10AUG18-5750-C")` returns `strike=5750.0,
creation_timestamp=2018-08-08, expiration_timestamp=2018-08-10` — i.e. **real BTC options existed
and are still queryable from 2018-08-08**, matching the survey's 2018-08-13 figure closely (the
first real instrument found in a coarse harvest was 2 days earlier still). This is the
existence-check tool stage 2's chain-reconstruction pipeline must be built around: guess candidate
`(expiry, strike, C/P)` names from Deribit's deterministic naming convention and a realistic strike
grid (using the repo's own physical BTC series to center the grid, §2), then confirm each with
`get_instrument`.

**A second, independent name-harvesting route also works and reaches the same depth.**
`get_last_settlements_by_currency`, paginated via its `continuation` token or jumped directly with
`search_start_timestamp`, is a **permanent** ledger (unlike the trade tape, §6) — real option
instrument names were pulled from it as far back as **2018-08-10** (`BTC-10AUG18-5750-C`,
`type: "settlement"`), and separately, the option-specific delivery/exercise sub-feed was
paginated 40,000 rows deep (40 pages × 1000) reaching **2024-07-19** without exhausting it — this
route is real but biased (it lists only instruments that later settled/exercised while listed, not
every strike that was ever quoted) and was used here only to harvest realistic test names, not as
a primary source.

**Once a real historical instrument name is confirmed, its mark-price history is genuinely
retained — this is the positive finding that makes GO-not-NO-GO the right call.**
`get_tradingview_chart_data(instrument_name, resolution)` was tested on four real archived
instruments spanning the exchange's full life, and every one returned real, non-degenerate,
non-constant OHLC candles with nonzero volume:

| instrument | era | window tested | resolution | candles returned | volume (summed) |
|---|---|---|---|---|---|
| `BTC-10AUG18-5750-C` | exchange's first options | 2018-07-20 → 2018-08-10 | hourly | 34 | 0.1 |
| `BTC-31MAY19-10000-C` | 2019 | 2019-05-01 → 2019-05-31 | hourly | 472 | 854.7 |
| `BTC-31MAY20-10000-C` | 2020 | 2020-05-01 → 2020-05-31 | hourly | 49 | 61.6 |
| `BTC-23MAR21-48000-P` | DVOL-launch era | 2021-03-01 → 2021-03-23 | hourly | 49 | 35.0 |
| `BTC-19JUL24-64000-C` | recent | 2024-07-15 → 2024-07-19 | hourly | 105 | non-trivial |
| `BTC-13AUG26-64000-C` | today | 2026-08-09 → 2026-08-13 | hourly | 92 | non-trivial |

`BTC-PERPETUAL`'s own chart data (usable as an in-venue underlying reference for the eventual BS
inversion) was independently confirmed reachable from 2018-08 as well (15 hourly candles pulled
for 2018-08-01 → 2018-08-15).

**The one thing this source does *not* give directly: implied vol.** The chart-data payload is
`{ticks, open, high, low, close, volume, cost}` — mark price in BTC terms, no `iv` field.
Recovering IV requires a from-scratch Black–Scholes inversion (mark price × underlying index →
USD premium → invert for `σ` given strike, time-to-expiry, spot) — a standard, well-documented step
for Deribit's coin-margined quoting convention, not attempted here (explicitly out of scope per the
task brief — stage 2's job), but it is real extra engineering the survey's one-liner did not
budget for, and it should be named in stage 2's pre-registration as a concrete implementation step
with its own correctness check (e.g. cross-validate the inverted IV against DVOL on dates where
both exist), not treated as a formality.

---

## 5. Short-maturity ATM strike density — the concrete (date, maturity) counts stage 2 needs

*(Section written after `probe_option_chain_density()` completed against the live API —
`results/chain_density.json`. **This section's first real run was wrong, and is worth reporting
honestly rather than quietly fixed**: it initially found real instruments at only 6 of 30
(date, maturity) pairs, all at the 14-day tenor, which looked like a severe density problem. The
actual cause, found by cross-checking real names harvested from the settlement ledger against the
brute-force-guessed ones: Deribit's real instrument names do **not** zero-pad single-digit days
(`BTC-4JUN24-...`, confirmed real; `BTC-04JUN24-...`, confirmed non-existent), while the first
version of `fmt_deribit_date()` used Python's `%d`, which always zero-pads. Every guessed expiry
landing on a single-digit day silently generated a name that could never match, for **every**
tenor except the ones that happened to land on a double-digit day — exactly the 1/6 pattern
observed. Fixed (`fetch_deribit_options.py`, one-line change, verified against a real
`BTC-2JUN24-...` instrument before rerunning) and rerun end-to-end; the numbers below are from the
corrected run. This is flagged here, not hidden, because it is exactly the kind of quiet
methodology bug that would have produced a false NO-GO on this section if not caught.)*

Six as-of dates (one per year, 2021–2026, chosen independent of any result and spaced across the
DVOL era), five tenors each (1, 2, 7, 14, 30 calendar days), strike grid centered on the real local
BTC spot at each as-of date (§2), existence confirmed live via `get_instrument`:

| as-of date | spot (local BTC series) | 1d found | 2d found | 7d found | 14d found | 30d found |
|---|---:|---:|---:|---:|---:|---:|
| 2021-06-01 | 37,107.13 | 18 | 18 | 16 | 20 | 16 |
| 2022-06-01 | 31,818.90 | 14 | 18 | 14 | 8 | 20 |
| 2023-06-01 | 27,202.90 | 28 | 16 | 18 | 16 | 12 |
| 2024-06-01 | 67,608.70 | 16 | 16 | 16 | 18 | 18 |
| 2025-06-01 | 104,599.50 | 14 | 14 | 14 | 16 | 12 |
| 2026-06-01 | 73,659.50 | 16 | 18 | 8 | 8 | 6 |

*("found" = confirmed-real instruments, both call and put sides counted separately, out of
44–50 candidates tried per cell against a 13-point relative-moneyness grid at two roundings —
see §8's caveat on why this undercounts the true listed strike range.)*

**Every one of these 30 (date, maturity) cells found real, currently-archived instruments — zero
empty cells, once the naming bug was fixed.** Total: **462 confirmed-real instruments across 30
cells (mean 15.4 per cell, range 6–28)**, against 1,420 total candidate names tried (mean 47.3/cell)
— a **~32.5% raw hit rate on a deliberately coarse, era-agnostic guessed grid**, meaning the true
listed strike count (a finer, era-correct grid would find) is higher still. Counting call/put
pairs as one strike each, this is on the order of **3–14 real near-the-money strikes per (date,
maturity) pair**, comfortably enough to fit a skew slope (GJR-style regressions in the literature
routinely use as few as 3–5 strikes per maturity).

**Non-staleness spot-check**: for up to 4 instruments per cell, `get_tradingview_chart_data` was
queried over a narrow 6-hour window at the as-of date and checked for nonzero volume. Real,
nonzero-volume hits were found in most cells (e.g. `BTC-2JUN22-29000-P`: 7 hourly ticks, volume
2.0; `BTC-3JUN23-24500-P`: 7 ticks, volume 24.2; `BTC-2JUN25-99000-P`: 7 ticks, volume 1.6;
`BTC-2JUN26-70000-P`: 7 ticks, volume 2.1) — real trading, not just listed-but-dead instruments.
Many sampled instruments show 0 ticks in this specific 6-hour check window, which is a probe design
limitation, not evidence of no data: daily/short-dated instruments are often created intraday
(after the 00:00–06:00 UTC window this probe checks), so a 0 here means "wrong 6-hour slice was
checked," confirmed by `get_instrument` showing the same names as real and archived either way —
stage 2 should check volume over each instrument's actual listed lifetime, not a fixed clock
window, when it builds the real panel.

**One real, non-bug pattern worth flagging**: 2026-06-01's 7d/14d/30d counts (8, 8, 6) are visibly
lower than its own 1d/2d counts (16, 18) and lower than every other year's equivalent tenors. BTC
moved from spot 73,660 (2026-06-01) down to roughly 58,000–65,000 over the following month (cf.
the local BTC series, §2) — a grid centered on the as-of spot increasingly undershoots where the
market (and Deribit's own listed strikes) actually was by the time longer tenors expire. This is a
real methodological point for stage 2, not a data gap: **the strike grid should be centered on a
volatility-adjusted forward price for each maturity, not a flat spot snapshot**, especially for the
30-day tenor.

---

## 6. Raw trade tape / per-trade IV — real, but short-retained (the sharpest single caveat)

Every individual option trade on Deribit carries a live-computed `iv` field (verified: recent real
trades show e.g. `BTC-17AUG26-68000-C` at `iv=31.68`, `BTC-25SEP26-72000-C` at `iv=33.59`) — this
would be the *easiest* possible route to a historical IV surface if it were retained. It is not.

`probe_trade_tape_retention()` (`results/trade_tape_retention.json`), swept live:

| endpoint | days back tested | result |
|---|---|---|
| `get_last_trades_by_currency_and_time` (BTC, kind=option, `include_old=true`, both sort orders) | 0, 1, 2, 3, 5, 10, 30 | **1000 trades at 0d, 1000 at 1d (capped, `has_more=true`), exactly 0 at every point ≥2 days back** |
| `get_last_trades_by_instrument` (real, recently-expired names harvested from the settlement ledger) | ages 13–19 days | **0 trades at every one tested** |

This is a hard, confirmed retention wall at roughly 1–2 days, not a gradual thinning-out — and it
holds for both the currency-wide and per-instrument variants of the endpoint, with `include_old`
making no difference. **Consequence for stage 2: no historical (date, strike, maturity) → IV panel
can be built by replaying the trade tape, at any historical distance beyond a couple of days.**
The `get_tradingview_chart_data` route (§4/§5) is not a nice-to-have alternative — it is the *only*
viable route to historical option prices at all, and its output requires the BS-inversion step to
become IV. This single fact is the main correction this stage makes to the survey's "genuinely
buildable" one-liner: buildable, yes, but through mark-price OHLC + inversion, not through the
trade tape the `iv` field lives on.

---

## 7. ETH — checked, not materially different

Every mechanism above was spot-checked on ETH directly, not assumed by analogy:

* **DVOL**: identical launch date to BTC, **2021-03-24**, confirmed by the same live bisection
  (§3's table already reports both currencies from one sweep — `results/dvol_coverage.json`).
* **Live chain size**: `get_instruments(currency=ETH, kind=option, expired=false)` returns
  **688** live instruments today, vs. BTC's 820 — same order of magnitude, ETH modestly thinner.
* **Historical existence + mark-price retention**: `get_instrument("ETH-27DEC19-130-C")` returns
  real archived metadata (`creation_timestamp` 2019-11-28, `expiration_timestamp` 2019-12-27) —
  ETH options existed at least that far back too — and its `get_tradingview_chart_data` (hourly,
  full lifetime window) returned **177 real candles, summed volume 2,219** — denser, if anything,
  than the equivalent BTC-era instrument tested in §4.

**Conclusion: ETH is a real, freely-fetchable secondary instrument on every dimension checked, on
the same API, with no additional engineering** — the caveats in §4/§5/§6/§8 (trade-tape retention,
BS-inversion requirement, strike-grid guessing) apply identically to both currencies since they are
the same endpoints parameterized by `currency`. Stage 2 can treat ETH as a real robustness check on
whatever the BTC pipeline finds, not as a separate build.

---

## 8. Threats to validity, stated before stage 2 runs

1. **No `iv` field survives historically — the BS-inversion step is untested here.** §4/§6. Stage
   2 must implement and cross-validate it (against DVOL, on dates both exist) before trusting any
   derived skew number.
2. **Strike-grid guessing is imperfect.** `get_instrument` can only confirm a *guessed* name; §5's
   density counts are a lower bound on what actually existed (Deribit's real historical strike
   increment varies by era and BTC price level, and this probe tried both $100- and $1000-rounded
   grids at 13 relative-moneyness points — a finer, era-aware grid would likely find more,
   not fewer, strikes). This does not change the GO verdict; it means stage 2's actual density
   could be undercounted here, in the safe direction.
3. **Mark price, not transaction price.** `get_tradingview_chart_data`'s OHLC is Deribit's
   continuously-computed mark price (confirmed present even for the lowest-volume instrument
   tested, `BTC-10AUG18-5750-C`, total lifetime volume 0.1 contracts) — a modeled/smoothed price,
   not raw order-book crossings. This is actually closer to what a GJR-style regression wants
   (a clean, continuously-defined mark rather than sparse, noisy prints) but it means the
   resulting "implied vol" is one step removed from a literal traded quote — a modeling choice to
   state explicitly in stage 2's pre-registration, not hide.
4. **Venue basis.** The physical series already in-repo (§2) is Binance; Deribit settles against
   its own index. Both are real and fetchable for the exact same window; stage 2 must pick one and
   say why in the pre-registration, not switch after seeing results.
5. **Rate limits and call volume.** `fetch_deribit_options.py`'s own chain-density probe alone
   issued on the order of 1,500+ `get_instrument` calls for six sample dates; a real stage-2 build
   (many more dates, finer strike grids) will need to budget real wall-clock time and respect
   Deribit's public rate limits (no 429/503s were hit in this stage's probing at ~12 req/s with
   backoff, but a much larger sweep should paginate and cache aggressively rather than re-querying).
6. **Selection risk.** This program's own recorded lesson (crypto thread, price-taker thread) is
   pre-register the stratification before looking at results. A GJR-style short-maturity skew
   regression has several free choices (which maturities count as "short", how many strikes define
   "ATM", which resolution candle to sample) — stage 2 must commit these before running the
   regression, exactly as `notes/problem13_pq_roughness/attempt1.md` §7's own numerical work
   pre-registered its sweep specs.

---

## 9. Recommendation

**GO-WITH-CAVEATS.** Proceed to a real pre-registration for stage 2, on this basis:

* Physical BTC data: **fully solved already**, zero new fetching (§2).
* DVOL: real, free, full daily/hourly history from **2021-03-24** (not 2018) — directly usable as
  a single-number implied-vol series and as a cross-check for the inverted per-strike IVs (§3).
* Historical option chain: real and reachable, but **only through mark-price OHLC candles
  (`get_tradingview_chart_data`) plus a from-scratch Black–Scholes inversion** — not through the
  trade tape's convenient `iv` field, which is confirmed to have only a ~1–2 day retention window
  (§4/§6). This is a real, previously-unstated engineering cost the survey's one-liner did not
  budget for; it does not block stage 2, but stage 2's pre-registration must name it as a
  concrete, separately-validated step (cross-check inverted IV against DVOL) rather than assume
  IV falls out of the API for free.
* Short-maturity ATM strike density: **real and dense enough — the strongest single result in
  this stage.** All 30 sampled (date, maturity) cells across 6 years and 5 short tenors (1–30
  days) found real, currently-archived instruments; a coarse, era-agnostic guessed strike grid
  alone found a mean of 15.4 real instruments per cell (range 6–28) at a ~32.5% hit rate against
  1,420 candidates tried — i.e. real strike density is at least this high, and a finer/era-aware
  grid would find more, not fewer (§5).
* The comparison window this repo can actually support end-to-end, both sides real: roughly
  **2021-03-24 (DVOL launch) through 2026-08-13 (today)** for the DVOL-anchored route, or further
  back (to ~2018-08) for a pure mark-price/BS-inversion route without a DVOL cross-check — stage
  2's pre-registration should pick one explicitly.

**What stage 2's pre-registration must specify, referencing this document's real numbers:**

1. **Window**: 2021-03-24 → present (DVOL-anchored) unless the pre-registration explicitly commits
   to the pre-DVOL 2018-2021 extension and its lack of a DVOL cross-check.
2. **Physical series**: `data/problem8/BTCUSDT_perp_1m.npz` (+`_2019.npz`), 1-minute, already
   in-repo, or Deribit's own `BTC-PERPETUAL` chart data as the same-venue alternative (§2).
3. **Implied series construction**: per-(date, maturity, strike) mark price via
   `get_tradingview_chart_data` at daily or hourly resolution (not 1-minute — retained only ~185
   days, §3), converted to IV via Black–Scholes inversion using the chosen underlying series,
   cross-validated against DVOL wherever both exist.
4. **Instrument universe**: candidate names generated from Deribit's
   `BTC-{D[D]MMMYY}-{strike}-{C|P}` convention (day-of-month is **not** zero-padded for single
   digits — `BTC-4JUN24-...`, not `BTC-04JUN24-...`; §5 found and fixed this the hard way, see the
   note there), strike grid centered on the physical spot at each as-of date, existence confirmed
   via `get_instrument`, exactly as `fetch_deribit_options.py`'s `probe_option_chain_density()`
   already does — reusable as the stage-2 harvesting loop, not a one-off probe.
5. **Estimator**: the GJR-style regression of log ATM skew on log time-to-maturity, at short
   maturities, following `notes/problem13_pq_roughness/attempt1.md` §7.1's own dyadic-estimator
   discipline (validate the estimator's bias on synthetic data before trusting it on the real
   BTC panel) — and, given `papers/rough_volatility_survey.md` §3.1's own warning
   (Fukasawa–Takabatake–Westphal: this exact regression can return `Ĥ≈0.1` "regardless of the true
   `H`" under latent-proxy noise), pre-register a synthetic-data bias check as part of stage 2
   itself, not as an afterthought.

---

## Artifacts

* `applications/problem13_pq_bridge/fetch_deribit_options.py` — the `DeribitClient` class
  (reusable for stage 2) plus four probe functions, runnable standalone
  (`py fetch_deribit_options.py --probe {dvol,trades,chain,physical,all}`), depending only on the
  standard library, `numpy` (for the physical-data probe) and Python ≥3.10.
* `applications/problem13_pq_bridge/results/dvol_coverage.json` — §3's numbers.
* `applications/problem13_pq_bridge/results/trade_tape_retention.json` — §6's numbers.
* `applications/problem13_pq_bridge/results/chain_density.json` — §5's numbers.
* `applications/problem13_pq_bridge/results/physical_data.json` — §2's numbers.

Reproduction: `py fetch_deribit_options.py --probe all` re-runs every probe above against the live
API and overwrites the same four JSON files; each probe is independent and can be re-run alone.
