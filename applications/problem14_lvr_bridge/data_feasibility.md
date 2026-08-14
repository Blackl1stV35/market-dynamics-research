# Problem 14 LVR capture-division bridge — stage 1: data feasibility

Branch `applications/problem14-lvr-bridge`. Date 2026-08-14.

**Question for this stage:** does real, freely-fetchable data exist to eventually test
`notes/problem14_lvr_capture_division/attempt1.md`'s corrected closed-form prediction for how
the LVR extraction rate divides between a DEX liquidity-provider/searcher and the block
proposer, as a function of the number of competing searchers `N` and the auction-affiliation
parameter `alpha`? Specifically: (1) Uniswap v3 pool/swap data, (2) MEV/searcher-auction data
for the same pool, (3) whether `N` and `alpha` are estimable from real data at all, and (4) a
real, quantified LVR-type event walking through both sides of the comparison. Verified with
real fetched data, not assumptions — every number below comes from a live API/RPC call made
in this stage, recorded verbatim in `results/*.json`, none hand-transcribed.

**Answer: GO-WITH-CAVEATS overall — real, sufficient, freely-fetchable pool data and
block/builder-level MEV data both confirmed; but point 3 (the single most important question)
comes back GO only for a builder-level proxy and effectively NO-GO for the theory's own
searcher-level `N`, and alpha has no empirical analogue at all.** Uniswap v3's official public
subgraph is dead-to-anonymous-access (paywalled behind a Graph-Network API key as of
2026-08-14 — a real, live-confirmed regression from the survey's framing), but the RPC-log
fallback the task brief allows works cleanly: 26,018 real Swap events fetched for the
USDC/WETH 0.05% pool's most recent 7-day window, and swap-level history confirmed reachable,
with real numbers, all the way back to the pool's first day (2021-05-05) through 2022, 2023,
2024 and today. EigenPhi's and zeromev.org's free MEV dashboards, both named by the survey, are
independently confirmed **not usable** today — EigenPhi's product site now redirects to a
Substack blog and its structured API is a paid, Google-OAuth-gated subscription; zeromev's data
API backend returns a dead-DNS Cloudflare error on every endpoint. Flashbots/MEV-Boost relay
data APIs, also named by the survey, **are** real, live, and free across all six major public
relays checked, and were tied concretely to a real on-chain event this stage found (§5) — but
they expose **builder-level** competition (a real, live-measured 48 distinct builders competed
for the exact slot behind that event), not **searcher-level** competition, which this stage
found no public source for anywhere. See §7 for the full verdict and exactly what stage 2's
pre-registration must commit to.

---

## 0. What this stage is checking, and why it is not trivial

`papers/market_dynamics_survey_area9.md` §4's one-line data note reads: "pool reserves and
swap events via The Graph's public Uniswap subgraphs or direct RPC event decoding (free, no
KYC); CEX reference prices already available; MEV/auction data via free public dashboards
(EigenPhi, zeromev.org) and documented Flashbots/MEV-Boost relay APIs." Like the two prior
stage-1 documents this one follows (`applications/price_taker_execution/data_feasibility.md`,
`applications/problem13_pq_bridge/data_feasibility.md`), that sentence bundles together several
materially different claims this stage checks individually against live endpoints, not docs or
memory:

1. Is The Graph's public Uniswap v3 subgraph actually reachable anonymously, or does 2026's
   Graph-Network migration (the hosted service was sunset industry-wide in 2024) mean it now
   requires an account and an API key? If it does, does the documented RPC-log fallback
   actually work, at what real per-call range limits, and how far back?
2. Are EigenPhi and zeromev.org still real, free, queryable MEV dashboards, or (as this project
   has now found twice before — Deribit's trade-tape retention wall in problem 13, the flat
   cost assumption in price-taker-execution) has the ground shifted under a one-line survey
   claim?
3. **The central question.** The theory needs, per opportunity, a real proxy for how many
   searchers competed (`N`) and how correlated their private valuations were (`alpha`). Does
   *any* free, public MEV data source expose this, even approximately?
4. Concretely, for one real identified price-moving event in the fetched pool data: what
   real data would stage 2 actually need to compute both sides of the theory's comparison?

Everything below is produced by two runnable clients, `fetch_uniswap_pool.py` and
`fetch_mev_data.py`, both depending only on the Python standard library (no `web3.py`, no paid
SDK), with every result written verbatim to `results/*.json`.

---

## 1. Sources checked

| source | gives | verified live | verdict |
|---|---|---|---|
| The Graph legacy hosted service (`api.thegraph.com/subgraphs/name/...`) | Uniswap v3 pool/swap GraphQL | yes | **dead** — 301-redirects to `error.thegraph.com/apierror.json` (industry-wide hosted-service sunset), confirmed via `curl -IL` (§2.1) |
| The Graph decentralized-network gateway (`gateway.thegraph.com/api/subgraphs/id/...`) | same, current official route | yes | **paywalled** — live `auth error: missing authorization header`; requires a Subgraph Studio account + API key (§2.1) |
| The Graph Studio playground guess | same | yes | plain 404 (wrong slug guessed; Studio URLs aren't meant for anonymous production use regardless) (§2.1) |
| Direct RPC `eth_getLogs` (12 free public endpoints tried) | raw `Swap` event logs, per-transaction | yes — 4 kept as a working fallback chain, real per-call range limits measured live | **GO — primary route** (§2.2–§2.4) |
| Binance public `klines` (no auth) | ETHUSDT spot OHLC, 1-minute | yes | **GO** — used as the external reference price throughout (§2.3, §5) |
| EigenPhi (`eigenphi.io`, `api.eigenphi.io`, `eigenapi.io`) | MEV transaction classification (arb/sandwich/liquidation) | yes | **NO-GO for free/anonymous access** — product site now redirects to a Substack blog; structured API is a paid, Google-OAuth-gated subscription (§3.1) |
| zeromev.org (`data.zeromev.org`) | transaction-level MEV summaries | yes | **NO-GO** — data API backend dead (Cloudflare error 1016, "Origin DNS Error", pointing at an unreachable `api-zeromev.cow.fi` host); static info site still up (§3.2) |
| Flashbots/MEV-Boost relay data APIs (6 public relays) | per-slot bid traces, delivered payloads | yes — all 6 live, no auth | **GO for builder-level data; NOT searcher-level** (§3.3, §4) |

---

## 2. Uniswap v3 pool/swap data (task point 1)

Pool checked: **USDC/WETH 0.05% fee tier**, Ethereum mainnet,
`0x88e6a0c2ddd26feeb64f039a2c41296fcb3f5640` — one of the highest-volume pools on Uniswap v3
(~$97M TVL at the time of this check), chosen for exactly the reason the task brief suggests:
frequent enough real trading that LVR-relevant price-correcting events are common, not rare.

### 2.1 The subgraph route — tried first, confirmed dead-to-anonymous-access

Per the task brief's own instruction, the subgraph route was tried before the RPC fallback.
All three real, live checks (`probe_subgraph()`, `results/subgraph_probe.json`):

```
$ curl -sIL https://api.thegraph.com/subgraphs/name/uniswap/uniswap-v3
HTTP/1.1 301 Moved Permanently
Location: https://error.thegraph.com/apierror.json
Server: cloudflare
```

```
$ curl -s -X POST https://gateway.thegraph.com/api/subgraphs/id/5zvR82QoaXYFyDEKLZ9t6v9adgnptxYpKpSbxtgVENFV ...
{"errors":[{"message":"auth error: missing authorization header"}]}
```

The Graph's hosted service (the historically free, anonymous route most tutorials still cite)
was officially decommissioned **2024-06-12** (confirmed via `WebSearch` against The Graph's own
sunset announcement, not assumed); the current decentralized-network gateway requires a real Subgraph
Studio account and API key (The Graph's own published free tier is 100,000 queries/month —
plenty for this program's needs, but it is **not** anonymous or key-free, a genuine, material
change from the survey's "free, no KYC" framing). This is exactly the kind of thing this
project's prior two stage-1 documents also found (Deribit's trade-tape retention wall; the
untested flat cost assumption) — a one-line survey claim conflating "free" with "free and
requires no account," confirmed wrong by an actual live call, not assumed. **Falling back to
direct RPC log decoding, as the task brief explicitly allows.**

### 2.2 The RPC route — real per-provider range limits, measured live

A dozen free public Ethereum RPC endpoints were tried during this stage's exploration
(`cloudflare-eth.com`, `rpc.ankr.com`, `eth.llamarpc.com`, `eth.drpc.org`, `eth.merkle.io`,
`eth.meowrpc.com`, `eth-mainnet.public.blastapi.io`, `endpoints.omniatech.io`, Alchemy's public
demo key, plus the four below); most either failed outright, required a paid API key (Ankr),
timed out on `eth_getLogs` specifically even though `eth_blockNumber` worked (drpc.org), or
capped `eth_getLogs` at an impractically small real range (`blastapi.io`: 10 blocks). Four were
kept as a working fallback chain, and their real per-call `eth_getLogs` block-range limits (not
vendor-documented figures — measured live by actually sweeping ranges against each,
`probe_rpc_range_limits()`, `results/rpc_range_limits.json`) vary by more than 1,000x:

| endpoint | real measured max range / call | notes |
|---|---:|---|
| `gateway.tenderly.co/public/mainnet` | **≥50,000 blocks** (all ranges tried succeeded) | **primary — used for all bulk fetches below** |
| `rpc.mevblocker.io` | 10,000 blocks | explicit error message states the exact limit |
| `1rpc.io/eth` | 50 blocks | explicit error message states the exact limit |
| `ethereum.publicnode.com` | 50–99 blocks | beyond this, "Archive requests require a personal token" |

One live, real, non-cosmetic finding worth flagging: three of these four kept free RPC
providers sit behind Cloudflare bot protection that returns HTTP 403 "error code: 1010" for
Python's default `urllib` User-Agent string even though the identical request succeeds via
`curl` — a genuinely live-discovered quirk, fixed in
`fetch_uniswap_pool.py`/`fetch_mev_data.py` with a plain browser-like `User-Agent` header, not
a hypothetical concern.

### 2.3 Swap-event decoding verified independently, not trusted from memory

The `Swap` event topic
(`0xc42079f94a6350d7e6235f29174924f928cc2ac818eb64fed8004e115fbcca67`) was confirmed live, not
assumed: every one of the 16 real logs the pool emitted in a fresh 25-block sample window
shared this exact topic0, with the exact structural shape (3 topics, 160-byte/5-word data) the
`Swap(address,address,int256,int256,uint160,uint128,int24)` ABI predicts
(`identify_swap_topic()`, `results/swap_topic_identification.json`).

The hand-rolled decode (no `web3.py`) was then cross-checked against an independent, real
external price source — Binance's public spot API, free, no auth
(`cross_check_price_decode()`, `results/price_decode_cross_check.json`):

- Real swap decoded at block 25,749,740 (2026-08-14): pool-implied price **$1,884.23/ETH**.
- Binance ETHUSDT spot at the same minute: **$1,886.07** (close).
- **Relative error: 0.097%** — the small residual is a real cross-venue basis, not a decode
  bug; this is strong, independent confirmation the token-order (USDC=token0, 6dp;
  WETH=token1, 18dp), the `sqrtPriceX96` math, and the sign convention are all correct.

### 2.4 Real one-week swap count — the task's own requested number

Most recent 7-day window, blocks 25,699,375–25,749,775 (`probe_one_week_swaps()`,
`results/one_week_swap_count.json`):

- **26,018 real Swap events**, 2026-08-07 00:02:59 UTC → 2026-08-14 00:45:11 UTC
  (7.03 days) — **≈3,700 swaps/day, ≈154/hour**, comfortably frequent enough for LVR/arbitrage
  events to matter, exactly as the task brief hoped.
- Pool price ranged **$1,854.50 – $1,937.44/ETH** over the week (4.5% range) — real, ordinary
  volatility, not a quiet week.

### 2.5 Historical reach — confirmed real, back to the pool's first day

Per-transaction swap-level history (not a daily aggregate) is reachable via the same
`eth_getLogs` mechanism arbitrarily far back — logs are retained forever by any properly-synced
full node, unlike state, which is why this is a materially different (better) situation than
Deribit's genuine trade-tape retention wall found in problem 13's stage 1. Four real windows
tested (`probe_historical_reach()`, `results/historical_reach.json`), each a real 50,000-block
(~7-day) fetch:

| era | start block | swaps found in window | first real swap found |
|---|---:|---:|---|
| Uniswap v3 launch (~2021-05-04) | 12,369,621 | 6,920 | block 12,376,891, **2021-05-05 22:15:01 UTC** — the day after mainnet launch |
| 2022-06 | 14,892,194 | 43,755 | block 14,892,197 |
| 2023-06 | 17,370,000 | 26,694 | block 17,370,005 |
| 2024-06 | 19,945,000 | 44,670 | block 19,945,000 |

**Swap-level granularity is available continuously from the pool's actual first day of trading
(2021-05-05) through today (2026-08-14) — over five years, at full per-transaction resolution,
for free, no account.** This is the strongest single result in this stage, mirroring problem
13's own finding that the concrete worry named in the task brief (retention/reconstruction)
turned out to be the *least* binding constraint once actually tested.

---

## 3. MEV/searcher-auction data (task point 2)

### 3.1 EigenPhi — real, but no longer a free/anonymous route

`probe_eigenphi()`, `results/eigenphi_probe.json`. `eigenphi.io/mev/ethereum/txr` redirects
(HTTP 301, confirmed independently by both `curl` and a separate `WebFetch` check) to
`eigenphi.substack.com` — the original free MEV-explorer product appears to have been retired
or migrated to a Substack blog; querying the substack URL directly returns a 404 (not a live
data page). The current structured product, documented at `eigenapi.io` as an MCP tool server
("MEVScan"), requires signing in with Google and a paid subscription ($10/month base fee +
per-query-credit usage, confirmed from EigenPhi's own current documentation). **No free,
anonymous, structured EigenPhi endpoint was found anywhere in this stage.**

### 3.2 zeromev.org — data API backend is dead

`probe_zeromev()`, `results/zeromev_probe.json`. Every `data.zeromev.org` endpoint tried
(root, `/docs/`, `/v1/mevBlock`) returns Cloudflare error 1016 ("Origin DNS Error"), with the
full error page (captured via `curl`) naming the unreachable backend host explicitly:
`Origin DNS error | api-zeromev.cow.fi | Cloudflare` — consistent with the backend having been
moved, merged into, or decommissioned in favor of infrastructure now living under a different
domain (`cow.fi`, CoW Protocol) without a working redirect ever being put in place. The
project's static informational site (`info.zeromev.org`) is still reachable (HTTP 200), but the
actual queryable data service this stage needs is not. **NO-GO.**

### 3.3 Flashbots/MEV-Boost relay data APIs — real, live, and free

`probe_relays_recent()`, `results/relay_recent_probe.json`. Unlike the two dashboards above,
this route is exactly as advertised: **all six major public relays** — Flashbots, Ultra Sound,
bloXroute (max-profit), Agnostic, Aestus, Titan — answered real, unauthenticated GET requests
against the documented `relay/v1/data/bidtraces/*` spec
(`flashbots.github.io/relay-specs/`), live, in this stage:

- `proposer_payload_delivered` — one row per slot: the single **winning** bid (builder pubkey,
  proposer pubkey/fee-recipient, ETH value paid, `num_tx`, block number/hash). Real recent rows
  pulled from all 6 relays confirm this is live, current data (e.g. Flashbots relay, slot
  14,986,983, block 25,749,734, value 0.00251 ETH, 230 txs — a real block minted minutes before
  this check ran).
- `builder_blocks_received` — **every** bid a relay received for a slot, not just the winner,
  including repeated bids as builders improve their offers across the ~12-second auction
  window. This is genuine competition-intensity data, demonstrated concretely in §4/§5 below.

---

## 4. Is N (searcher count) or alpha estimable from real data? (task point 3 — the central question)

This is the question the task brief flagged as possibly the binding constraint, more so than
raw pool-data availability — and that is exactly what this stage finds.
`assess_searcher_level_gap()`, `results/searcher_level_gap_assessment.json`, grounded in the
two live relay pulls in §3.3 and §5.

**What real, free, unauthenticated data DOES expose (a genuine positive finding):**

- Per-slot **winning** block value, `num_tx`, gas used (`proposer_payload_delivered`, all 6
  relays).
- Per-slot **full bid history from every competing builder** who submitted to a given relay —
  concretely, for the real slot tied to §5's case study, this stage measured **12 to 32 distinct
  builders per single relay**, and a **union of 48 distinct builders across all six relays
  checked**, submitting a combined **23,278 individual bid records** for one real slot
  (`builder_blocks_received`, live counts: Flashbots 684 bids/12 builders, Ultra Sound
  3,109/32, bloXroute 9,783/25, Agnostic 542/13, Aestus 1,307/21, Titan 7,853/26). This is a
  real, live, fetchable, quantitative proxy for competition intensity at the **builder** level.

**What NO free public source found in this stage exposes:**

- **Individual searcher identity, bid amount, or bundle content submitted *to* a builder.**
  This is private order flow between a searcher and whichever builder(s) it routes to (or,
  optionally, Flashbots' separate MEV-Share protocol, which reveals partial transaction
  *hints* for opted-in flow — not competing bid amounts, and not historical/queryable in the
  same way).
- **How many searchers competed for, and lost, a given specific arbitrage opportunity.** A
  builder's single submitted bid is the *aggregate* result of however many searcher bundles
  that builder chose to include — it is not decomposable back into per-searcher contributions
  from anything public. The 48-builder, 23,278-bid figure above measures **builder-vs-builder**
  competition, not searcher-vs-searcher competition for the theory's own specific opportunity —
  a structurally different object, likely biased toward undercounting true searcher-level `N`
  (many searchers can, and in practice do, route the same or correlated opportunities through
  a handful of dominant builders, invisible individually in this data).
- **Any direct, per-opportunity measure of affiliation (`alpha`).** The theory's own `alpha`
  parametrizes how correlated competing searchers' private signals of an opportunity's value
  are. No public source exposes anything at the searcher level to measure this from at all.
  arXiv:2603.16333 (the paper `attempt1.md` itself extends) works around exactly this gap by
  *fitting* a Gaussian-copula correlation parameter to aggregate bid-value distributions from
  its own 2.2M-transaction proprietary/licensed dataset — not by observing individual searchers
  — and even that fit is a structural assumption, not a directly measured quantity.

**Verdict for this sub-question specifically: NO-GO for the theory's own searcher-level `N`;
GO only for a real but structurally different builder-level proxy; GO-WITH-SEVERE-CAVEATS (in
the task's own vocabulary) for the exercise as a whole, since `alpha` has essentially no
empirical grounding at all beyond a fitted, unverifiable assumption.** This matches the task's
own expectation going in — the pool-data side (§2) turned out to be the easy, well-solved half;
this is the real, binding constraint, and it is honestly reported here rather than glossed over.

---

## 5. A real, quantified candidate LVR event (task point 4)

`pick_lvr_case_study()` (`fetch_uniswap_pool.py`) and `tie_case_study_to_relays()`
(`fetch_mev_data.py`); full detail in `results/lvr_case_study.json` and
`results/case_study_relay_data.json`; the underlying raw swaps in
`results/one_week_swaps_sample.json`.

**The event, entirely real, all fields decoded from live on-chain logs.** Within the one-week
window (§2.4), block **25,733,451** (2026-08-11 18:09:23 UTC, slot **14,970,645**) contains a
real, textbook price-dislocation-and-correction cluster:

| block | log | tx (short) | action | pool price after |
|---:|---:|---|---|---:|
| 25,733,449 | 285 | `0xe0642...` | ordinary small trade | $1,862.87/ETH |
| **25,733,451** | 244 | `0x822e4...` | buys **1,322.75 WETH** for **$2,490,491 USDC** (sender=recipient, a contract) | **$1,896.51/ETH (+1.81%)** |
| 25,733,451 | 283 | `0xdad45...` | sells **1,322.7515 WETH** — the *exact same amount*, to 4 decimals — back for $2,495,057 USDC (sender=recipient) | $1,875.41/ETH |
| 25,733,451 | 312 | `0x2583f...` | sells 661.41 WETH for $1,235,765 USDC | $1,863.16/ETH — back near the pre-event level |

The middle two transactions' matching WETH amount to four decimal places is a strong signature
of a same-block round-trip (arbitrage or sandwich-style capital recycling) — real, identifiable
on-chain behavior, not a constructed example. Binance ETHUSDT spot at the same minute was
$1,863–1,865, i.e. close to the pool's *pre-* and *post-*cluster price, not its momentarily
dislocated $1,896.51 midpoint — consistent with this being the kind of transient
mispricing-then-correction sequence the LVR/arbitrage theory is about, though this stage does
not claim certainty about which specific address is "the arbitrageur" versus a large directional
taker; that classification is exactly the kind of judgment call stage 2's pre-registration needs
to make explicit and pre-commit to (§6.4).

**Tied concretely to real relay data for the exact same slot.** bloXroute's max-profit relay
delivered this exact block (the only one of the 6 relays checked that had it in
`proposer_payload_delivered`): builder `0x88a53e...`, value paid to the proposer **1.1101 ETH**
(≈$2,081 at the pool's own contemporaneous price), 224 transactions, gas used 30,524,972. Cross-
querying `builder_blocks_received` for slot 14,970,645 across all six relays found **48 distinct
competing builders** and **23,278 total bid records** for this one real slot (§4) — a real,
concrete instance of exactly the builder-vs-searcher-level distinction §4 describes in the
abstract.

**What stage 2 would need to actually compute both sides of the comparison, walked through
concretely against this real event:**

1. **Theoretical LVR extraction** (MMRZ's `ℓ(σ,P)`, `attempt1.md` §2): needs the pool's own
   realized volatility `σ` over the surrounding window — computable directly from this same
   swap-level price series, no new data source — plus confirmation of what the "true" external
   reference price was at the moment just before the dislocation (Binance ETHUSDT, fetched
   above, real and free, though a genuine venue-basis caveat applies exactly as problem 13's
   stage 1 flagged for BTC/Deribit-vs-Binance).
2. **Actual searcher/proposer split for the same event**: needs, at minimum, the winning
   bid value (real, obtained above — 1.1101 ETH) and, ideally, how many searchers actually
   competed for *this specific* opportunity and how correlated their signals were. The first
   half is real and available (§3.3); per §4, the second half is not available from any source
   checked in this stage. **This is the concrete, event-level face of §4's abstract finding**:
   stage 2 can compute a real total prize size and a real winning payment, but not the `N` and
   `alpha` the theory's own division formula is a function of, for this or any other single
   event.

---

## 6. Threats to validity, stated before stage 2 runs

1. **The builder-level `N` proxy's bias direction is asserted, not measured.** §4 argues
   builder-count likely undercounts true searcher-level competition; this stage did not, and
   could not, verify that direction against ground truth (searcher identities are exactly what
   is unobservable). Stage 2 must treat any builder-level `N` as an explicitly-flagged proxy
   with unknown bias, not a measurement of the theory's own `N`.
2. **`alpha` has no empirical grounding found here at all.** Any stage-2 use of `alpha` would
   have to be either (a) a fitted structural assumption in arXiv:2603.16333's own style
   (unverified against ground truth, same limitation their own paper has), or (b) treated as a
   free parameter swept over a plausible range rather than estimated — a materially weaker
   empirical claim than the pool-data side of this stage supports, and this must be stated
   plainly in stage 2's pre-registration, not softened.
3. **One pool, one week, checked in detail.** §2.4/§2.5 are real numbers for the USDC/WETH
   0.05% pool specifically; other fee tiers and pairs were not swept. This is very unlikely to
   be a problem for pool-data feasibility (this is one of the highest-volume pools that exists)
   but stage 2 should say explicitly which pool(s) it targets and why.
4. **The case-study event's true classification is a judgment call, not a proven fact.** §5
   identifies a real, plausible price-dislocation-and-correction cluster by its transaction
   pattern (matching WETH amounts, sender=recipient contracts); it is not a rigorous
   arbitrage-vs-large-taker classifier. Stage 2 needs a pre-registered, mechanical definition
   of "arbitrage-correcting trade" (e.g. a price-reversion-within-k-blocks rule) applied
   uniformly, not picked by eye per event, to avoid selection bias in which events get analyzed.
5. **Cross-relay coverage is real but partial.** Only 6 of the (more numerous, some smaller or
   regional) public relays were checked; a builder submitting only to an unchecked relay would
   be invisible to this pipeline, meaning even the builder-level `N` proxy in §4/§5 is itself a
   lower bound, not a census.
6. **Venue basis (Binance vs. the pool's own effective reference).** Identical caveat to
   problem 13's stage 1 (§4 there): the "external reference price" is a real, free, live series
   from a different venue than the pool itself trades against; stage 2 must pick one explicitly
   and say why, not switch after seeing results.
7. **Rate limits and call volume.** This stage's own probes issued on the order of several
   hundred RPC calls (the historical-reach and case-study relay pulls alone) without hitting a
   hard block, using `gateway.tenderly.co/public/mainnet`'s real ≥50,000-block range as the
   primary route; a full stage-2 build (many pools, many weeks) will need real wall-clock
   budgeting and should cache aggressively rather than re-querying, exactly as problem 13's
   stage 1 flagged for Deribit.
8. **Selection risk.** This program's own recorded lesson (crypto thread, price-taker thread,
   problem 13's own §8.6): pre-register the event-selection and estimator choices before
   looking at results. Stage 2 must commit its LVR-event definition, pool/window choice, and
   `N`-proxy construction before running any comparison, not after.

---

## 7. Recommendation

**GO-WITH-CAVEATS overall; the underlying point-3 sub-question is separately and specifically
GO-WITH-SEVERE-CAVEATS (bordering on NO-GO for the theory's literal `N`), reported plainly per
the task's own instruction rather than folded into a softer headline verdict:**

- **Pool/swap data (task point 1): GO, decisively.** The subgraph route is confirmed dead to
  anonymous access, but the RPC fallback works cleanly and is, if anything, *stronger* than a
  subgraph would have been: 26,018 real swaps/week, continuous per-transaction history
  confirmed real from the pool's actual first day (2021-05-05) to today, decode independently
  cross-checked to 0.097% against a real external price feed (§2).
- **Block/builder-level MEV data (part of task point 2): GO.** All six public MEV-Boost relays
  answer real, free, unauthenticated queries for both winning-bid and full-bid-history data,
  tied concretely to a real event in this stage (§3.3, §5).
- **EigenPhi and zeromev.org specifically (the rest of task point 2): NO-GO**, a real,
  live-confirmed correction to the survey's "free public dashboards" framing (§3.1, §3.2) —
  neither blocks stage 2 (relay data covers the same conceptual ground) but neither should be
  cited as available going forward.
- **Searcher-level `N` and affiliation `alpha` (task point 3): NO-GO for the theory's literal
  quantities; GO only for a real but structurally different, likely-biased builder-level proxy
  for `N`; no empirical route to `alpha` found at all.** This is the honest, binding constraint
  the task anticipated, reported plainly rather than forced into a positive story (§4).

**What stage 2's pre-registration must specify, referencing this document's real numbers:**

1. **Pool and window**: USDC/WETH 0.05% (`0x88e6a0c2ddd26feeb64f039a2c41296fcb3f5640`) unless
   explicitly widened; any window from 2021-05-05 onward is real and fetchable via
   `gateway.tenderly.co/public/mainnet` (or `rpc.mevblocker.io` as a documented fallback) at the
   measured range limits in §2.2.
2. **Arbitrage-event definition**: a mechanical, pre-committed rule (e.g. price-reversion within
   `k` blocks, a minimum jump threshold) applied uniformly across the fetch window — not a
   by-eye pick as §5's illustrative case study used, to avoid selection bias (§6.4).
3. **External reference price**: Binance ETHUSDT spot (free, real, confirmed to 0.097% agreement
   with the pool's own price in this stage) or another explicitly-chosen venue, stated and fixed
   in advance (§6.6).
4. **`N` proxy**: builder-level distinct-bidder count from `builder_blocks_received`, unioned
   across at minimum the six relays checked here, explicitly labeled as a proxy for (and likely
   a lower bound on, per §4's argued bias direction) the theory's true searcher-level `N` — not
   presented as a direct measurement.
5. **`alpha`**: must be either swept as a free parameter over a stated plausible range, or fit
   via arXiv:2603.16333's own copula methodology with its own limitations explicitly inherited
   and disclosed — not silently treated as known or directly estimated, since no data source
   found in this stage supports direct estimation (§4).
6. **Scope honesty**: stage 2 should present any resulting division-formula comparison as
   conditional on the `N`-proxy and `alpha`-assumption choices above, not as a clean test of the
   theory's literal parameters — exactly the distinction this document's §4 exists to make
   explicit before any code is written.

---

## Artifacts

* `applications/problem14_lvr_bridge/fetch_uniswap_pool.py` — subgraph probe, RPC client
  (multi-endpoint fallback with live-measured range limits), swap-topic identification, decode
  + Binance cross-check, one-week fetch, historical-reach probe, and the LVR case-study
  selector. Runnable standalone (`py fetch_uniswap_pool.py --probe {subgraph,topic,crosscheck,
  limits,week,history,lvr_case,all}`), standard library only.
* `applications/problem14_lvr_bridge/fetch_mev_data.py` — EigenPhi probe, zeromev probe,
  6-relay recent-bid probe, and the case-study-to-relay tie-in (`proposer_payload_delivered` +
  `builder_blocks_received` across all 6 relays, with the cross-relay builder-union count).
  Runnable standalone (`py fetch_mev_data.py --probe {eigenphi,zeromev,relays,case_study,gap,
  all}`), standard library only.
* `applications/problem14_lvr_bridge/results/*.json` — every number in this document, real and
  reproducible by rerunning the two scripts above. `one_week_swaps_compact.json` (~12MB, the
  full 26,018-swap decoded dump) is deliberately excluded from version control (`.gitignore`)
  as a large, fully-reproducible intermediate; `one_week_swaps_sample.json` keeps a small,
  committed, real slice (the case-study window plus the week's first/last 25 swaps) instead.

Reproduction: `py fetch_uniswap_pool.py --probe all` then `py fetch_mev_data.py --probe all`
(the latter's case-study step reads the former's `lvr_case_study.json`, so run
`fetch_uniswap_pool.py` first). Total wall time in this stage: a few minutes, dominated by the
one-week and historical-reach chunked `eth_getLogs` fetches.
