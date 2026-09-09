"""Non-Atomic Cross-Rollup DEX Price-Gap Arbitrage (WETH/USDC, inventory-based) -- full-rigor test.

CANDIDATE
---------
Angle:      Cross-chain / bridge price arbitrage (the one angle surveyed three times and never actually tested).
Mechanism:  The same pair (WETH/USDC) is priced by INDEPENDENT Uniswap v3 pools on Ethereum mainnet, Arbitrum One,
            Optimism and Base.  With inventory pre-positioned on both chains (Oz et al.'s "sequence-independent"
            execution), buy WETH on the chain where it is cheap and sell it on the chain where it is rich whenever
            the gap exceeds both legs' pool fees + price impact, both chains' gas + priority bid, and the amortised
            cost of periodically re-balancing inventory across a bridge.  NON-ATOMIC, cross-chain: no bundle can
            span two chains, so this does NOT contradict the repo's REFUTED atomic single-chain cyclic arbitrage.
Sources:    PRIMARY  Oz, Ferreira Torres, Schlegel, Mazorra, Gebele, Rezabek, Matthes, "Cross-Chain Arbitrage: The
            Next Frontier of MEV in Decentralized Finance", arXiv:2501.17335 (2025).  Abstract re-read live on
            2026-09-09 (arxiv.org/abs/2501.17335): 242,535 executed cross-chain arbitrages, USD 868.64M volume,
            9 chains, Sept 2023 - Aug 2024, 66.96% executed with pre-positioned inventory (median settlement 9 s vs
            242 s bridge-based), >50% of trades by five addresses.  Profit rule P = profit-leg payout - hedge-leg
            cost - total fees (gas + priority + bridging); trade iff P > 0.  (The survey's Delta/Lambda digits are
            NOT hard-coded anywhere here -- only the profit condition is used.)
            VENUES / WINDOW  Gogol, Messias, Miori, Tessone, Livshits, "Cross-Rollup MEV: Non-Atomic Arbitrage
            Across L2 Blockchains", arXiv:2406.02172 (2024), abstract re-read live 2026-09-09: >500,000 unexploited
            cross-rollup opportunities persisting 10-20 blocks on average, 0.03-0.05% of volume on Arbitrum/Base/
            Optimism.  10-20 blocks is used as the EMPIRICAL UPPER BOUND on how long an opportunity may be held open
            (rule 8), never as a licence to hold longer.

RULE (pre-registered; every deviation is disclosed inline and in the log)
------------------------------------------------------------------------
(1) PRICE   each pool's implied price is reconstructed CAUSALLY from its OWN most recent Swap event at or before the
            decision instant: P = USDC per WETH from sqrtPriceX96 (token order differs per chain -- read live from
            token0()/token1(), never assumed).  No third-party feed, no later event.
(2) CLOCK   chains are aligned on WALL-CLOCK seconds (event blockTimestamp), never on block numbers.  Optimism/Base
            block timestamps follow exact formulas (verified live in the OEV test), Arbitrum's are sequencer 1-s
            stamps, mainnet's are 12-s slots (ts = 11 mod 12 post-merge, verified on the on-disk column).
(3) GAP     g(t) = P_m(t) / P_n(t) - 1 for every unordered venue pair; direction = buy on the cheaper venue.
(4) SIZE    q(t) from the V3 ACTIVE-TICK liquidity in the event payload: the Wang et al. composed-CPMM optimum for
            the two-leg cycle USDC ->(cheap pool) WETH ->(rich pool) USDC (code reused from the cyclic-arb test),
            CAPPED by the strict in-cell liquidity of BOTH pools (the only assumption-free cap: the pool's current
            tick-spacing cell, where the event's `liquidity` field is exact) and by the inventory on each side.
            An EXPLICIT tick-crossing model (liquidity beyond the cell = L x rho, rho = that pool's own empirical
            median L_after/L_before at observed cell crossings) is used (a) at the FILL to price any part of q that
            the moved fill-state cell can no longer absorb, and (b) as a sensitivity that lets the SIGNAL size
            extend one cell beyond.  The gate uses the strict cap.
(5) P > 0   trade iff  P = USDC_out(rich leg) - USDC_in(cheap leg) - gas_m - gas_n - priority_m - priority_n > 0,
            evaluated at the SIGNAL state with the scenario's cost percentiles.  Pool fees and price impact are
            inside the leg outputs (fee on input, exact v3 tier per pool).
(6) EXEC    non-atomic: each leg lands on its own chain at t_sig + latency, latency >= 1 block of THAT chain
            (floor 1 s on Arbitrum): mainnet 12 s, Optimism/Base 2 s, Arbitrum 1 s (x2 under PESSIMISTIC).  The leg
            is priced at the pool state after every recorded swap in the block we land in (we are last in the
            block).  Each leg carries a min-out guard = signal-expected output x (1 - |g|/2); a leg whose realised
            output is worse REVERTS and pays revert_frac x its gas.  If exactly one leg filled, the residual delta is
            hedged on the Binance ETHUSDT perpetual at the fill-time mid of the two venues (taker 0.05% charged twice,
            open + close; the venue skew is left to the bridge re-balancing) -- one-legged risk is charged, never
            waived; a sensitivity unwinds the filled leg on the OTHER DEX one latency later instead.  If both legs
            reverted only the revert tax is paid.  P is evaluated at EVERY event inside an episode (the gap usually
            widens after the first fee-floor crossing) and the first event with P > 0 fires; then ONE TRADE PER
            EPISODE per pair: no re-entry until the gap has first fallen back below the fee floor (the record cannot
            contain our own price impact).  A sensitivity evaluates P only at each episode's first event.
(7) INVENT  50/50 USDC/WETH inventory on every venue (USD 50k + USD 50k per venue per pair, pre-registered).  When a
            venue's share of the pair's WETH leaves the pre-registered band [30%, 70%], inventory is re-balanced
            through a bridge: WETH one way, USDC the other, charged at a REAL DATED bridge fee (Across Protocol
            suggested-fees API, quoted live per route on the run date, cached with its timestamp) plus origin-chain
            gas, with a transit lock-out during which that inventory is unavailable.
            INVENTORY CARRY: the idle USDC half is charged the real Aave v3 USDC supply rate (DefiLlama series on
            disk), and the WETH half is delta-hedged with a Binance ETHUSDT perpetual short whose REAL funding
            history (data/crypto_perpbasis/ETHUSDT_funding.csv) is charged when it is a cost and NOT credited when
            it is income (the funding-carry stream is an already-rejected candidate and must not rescue this one).
            Both are charged in TYPICAL/PESSIMISTIC, disclosed separately, and a no-carry variant is reported.
(8) WINDOW  an opportunity is void once the gap closes; the guard + episode rule enforce it.
PRIMARY ARM (gate): portfolio of all 6 venue pairs, TYPICAL scenario.  Secondary: each pair, L2-only, L1-involving.

COST SCENARIOS (the cyclic-arb dict, reused verbatim in shape)
--------------------------------------------------------------
ZERO_COST   diagnostic only.
OPTIMISTIC  p25 gas, p25 priority, revert_frac 0 (unrealistic on L2s: a reverted L2 tx pays gas), latency 1, no carry.
TYPICAL     median gas, p50 priority, revert_frac 0.5, latency 1, carry charged            <- GATE
PESSIMISTIC p75 gas, p75 priority, revert_frac 1.0, latency 2, bridge fee x2, rho x0.5, carry charged.
L2 gas = REAL receipts of Swap transactions on each chain sampled inside every fetched day (gasUsed x
effectiveGasPrice + l1Fee for OP-stack; Arbitrum's gasUsed already includes the L1 component), priority = the
receipt's effectiveGasPrice - block baseFeePerGas.  Mainnet gas = measured pool_swap_tx units (data/uniswap_v3_lp/
gas_units_measured.json) x (baseFee + reward percentile) from real eth_feeHistory (fee_history_6h.json).

DATA (real, on disk / fetched here)
-----------------------------------
Mainnet leg: data/uniswap_v3_lp/USDC_WETH_005 (11,599,763 swaps 2021-05-05 .. 2026-09-08, fetched+verified by the
LP test).  L2 legs: fetched here from public RPCs into data/crosschain_dex_gap/<chain>/day_<YYYYMMDD>.npz.
SAMPLING DESIGN (pre-registered BEFORE any P&L was computed, forced by public-RPC throughput -- ~1-2 min per
chain-day for these very active pools): every STRIDE-th UTC day from SAMPLE_START, each day fetched in full (plus
a 30-min warm-up so the "own most recent swap" price exists at 00:00), every calendar year represented.  The
daily P&L series is the sampled-day sequence; the block bootstrap runs on that sequence (n ~ 357 days instead of
~1,070), which makes the CI WIDER, never narrower.  STRIDE was set to 3 from the measured fetch cost (35 s per
day for all three chains in parallel, 2025-03-12 test day) BEFORE any P&L existed.  Window: 2023-10-01 .. head (Base's native-USDC pool and the
Arbitrum native-USDC pool both post-date 2023-08; the 2021-2023 mainnet-vs-Arbitrum(USDC.e) extension is NOT run
-- disclosed scope reduction).

RIGOR GATE (identical to the sibling FX project's)
-------------------------------------------------
1 strictly causal; 2 full sampled span, real costs, no cost-free headline; 3 OOS by CALENDAR YEAR 2023..2026 (and
by quarter, reported); 4 95% moving-block bootstrap (L = 30 sampled days, B = 5000) on annualised Sharpe and daily
PF, CONFIRMED-eligible only if Sharpe CI low > 0 AND PF CI low > 1; 5 fluke: drop the best calendar year, gate 4
must still hold; 6 explicit bug-class checks ([BUG-CLASS CHECKS] in the log).

CODE REUSE (explicit)
---------------------
IMPORTED from paper_candidate_concentrated_liquidity_optimal_range_lp.py (lp): the statistics block (sharpe / pf /
  block_bootstrap / gate / fmt_gate / by_year / fluke / yr_of), load_pool (mainnet arrays), load_fee_history +
  GAS_EPOCHS (mainnet gas), the mainnet POOLS table.
IMPORTED from paper_candidate_dex_cross_pool_cyclic_arbitrage.py (cyc): the composed-CPMM cycle maths
  (compose / delta_star / bisect_delta / cycle_out / direct_out / leg_reserves / leg_input_cap / invert_stage /
  evaluate_cycle) and its COST_SCENARIOS shape.
COPIED (transport shape) from paper_candidate_crosschain_oracle_lead_liquidation_oev.py: the gzip JSON-RPC client,
  the OP-stack timestamp formulas, the L2 endpoint list, the resumable-scan pattern.
NOT reused: problem7_statarb_* (CEX stat-arb framing; nothing applicable to on-chain AMM legs).
BUILT FRESH: live factory/pool/token verification for the L2s, sampled-day multi-chain swap fetcher with split-half
  verification, L2 receipt gas sampler, Across bridge quoter, wall-clock alignment, non-atomic two-leg fill model
  with guards / one-legged unwind, inventory + bridge re-balancing engine, carry model, bug harness.

Run (order used 2026-09-09):
  python paper_candidate_crossrollup_nonatomic_dex_price_gap_arb.py --probe
  python paper_candidate_crossrollup_nonatomic_dex_price_gap_arb.py --quote-bridges
  python paper_candidate_crossrollup_nonatomic_dex_price_gap_arb.py --fetch [--chains arbitrum,optimism,base]
  python paper_candidate_crossrollup_nonatomic_dex_price_gap_arb.py --run

RUN NOTES (things learned while running, all disclosed; none changes a pre-registered rule)
  * DATA TRAP (bug-class i, found 2026-09-09 from the engine's own staleness diagnostic): arb1.arbitrum.io/rpc returns
    blockTimestamp "0x0" on some of its load-balanced nodes.  38 Arbitrum day files had ts = 0 for every swap, which made
    state_idx() return the END-of-day Arbitrum state for every decision instant (look-ahead) and dropped Arbitrum events
    from the decision grid.  Fixed: 0 is treated as missing (backfilled from headers), the Tenderly gateway (real
    timestamps for 2023 and 2025 blocks, probed) is queried first, every day file is validated (in-window, monotone) at
    fetch AND at load, and the 38 files were deleted and re-fetched.  The bad data had FLATTERED the result (a frozen
    Arbitrum price always "filled at expectation").
  * rho (empirical median L_after/L_before at tick-spacing-cell crossings) is 1.00 on every venue and year: liquidity only
    changes at INITIALISED ticks, which are far sparser than 10-tick cells.  So the strict in-cell cap is the binding
    assumption-free constraint and PESSIMISTIC's rho x 0.5 is a genuine stress, not a formality.
  * Across fees are quoted in a 1e18 = 100% field: the real fee is 0.0076-0.0101% per transfer (a first automated read
    mis-scaled it 10x to 0.076%; the outputAmount confirms 0.0076%).  Bridge cost is therefore NOT the binding cost.
  * Cost monotonicity across scenarios is NOT guaranteed on each scenario's own submitted set in a non-atomic model
    (cheaper costs submit more marginal trades that can then be one-legged); the bug-class-iii check is therefore run on a
    FIXED (TYPICAL-decided) trade set with identical latency / lock / bridge / rho, where it must be -- and is -- monotone.
  * GROSS CEILING = every episode executed at its BEST signal state on both legs, zero cost, instantaneous, strict in-cell
    size.  It is the assumption-free upper bound on what the mechanism can pay; everything below it is execution and cost.
  * rho is measured over the whole sampled day (a within-day look-ahead in principle); it is 1.00 for every venue and year,
    so no TYPICAL number depends on it, and PESSIMISTIC applies x0.5 regardless.  Disclosed rather than fixed.
  * mainnet.base.org returns "backend response too large" on dense 2025 days even at 1,000-block windows: the adaptive window
    now shrinks to 250 blocks and the split-half verification window halves on the same error (>= 100 blocks).
  * The min-P (USD 5 / 25) and size-fraction sensitivities are POST-HOC and are reported only to show whether any entry
    threshold rescues the rule; they are not the pre-registered rule (P > 0) and cannot promote the candidate.
  * "DIAGNOSTIC first-in-landing-block" is numerically identical to the same-block placebo -- correctly so: first in block
    k+1 IS the state after all of block k.  Both show that even winning every ordering race does not help.

RESULTS (final run 2026-09-09, results_crossrollup_nonatomic_gap_arb/run.log, results.json, results_sens_extra.json)
  Data: 358 sampled days 2023-10-01 .. 2026-09-06 (stride 3), all 4 venues: 2.11M mainnet swaps on those days (from the
  11.6M on disk) + 26.1M L2 swaps (Arbitrum 11.5M, Optimism 3.8M, Base 10.8M) fetched here, 12,888 real L2 swap receipts.  318,438 gap episodes; median persistence 4 s, p90 23 s (92% <= 30 s) -- far shorter than
  Gogol et al.'s 10-20 blocks; |gap| median 1.3 bp, p99 19 bp across all events.
  GATE (TYPICAL, portfolio of 6 pairs, USD 1.2M): NET -688,366 (trade -630,116, bridge -28,107, USDC carry -25,238,
  funding-cost -4,905); Sharpe -13.95 [-18.71, -11.95]; PF 0.000 [0.000, 0.000]; FAIL.  Fluke (ex 2023): Sharpe -14.32
  [-19.08, -12.22], PF 0.000; FAIL.  By year: 2023 -22.9k, 2024 -276.2k, 2025 -300.7k, 2026 -88.6k (all 12 quarters < 0).
  PESSIMISTIC -696.9k; OPTIMISTIC -645.4k; ZERO_COST -661.7k (execution, not cost, is the killer).
  100,743 trades: both-fill 26.6% (mean +USD 1.01), one-legged 72.6% (mean -8.98), both-revert 0.8%.  In every direction
  the leg on the venue that did NOT create the gap is ~10-18 bp worse than expected one block later: the gap is the
  lead of the faster venue, and the lagging venue catches up inside a single block.
  Every pair, sub-portfolio and sensitivity fails: no guard (-409k), guard = full gap (-534k), size 25/50%, P > 5 / 25,
  residual deltas netted free (-306k), netted + no guard (-409k), netted + no guard + P > 25 (-139k, PF 0.032
  [0.009, 0.069]), first-event-only (-558k), DEX unwind (-445k), latency 2 (-715k), one-spacing cap (-794k), no carry
  (-658k), same-block / first-in-next-block placebo (-543k).
  Assumption-free GROSS CEILING (best signal state per episode, zero cost, instantaneous): +86.7% p.a. -- the gaps exist;
  the executable upper bound (zero cost, same-second fill, no carry) is -467k = -39.7% p.a.  VERDICT: NOT confirmed.
"""
from __future__ import annotations

import argparse
import datetime as dt
import gzip
import json
import math
import pathlib
import random
import sys
import threading
import time
import urllib.error
import urllib.request
import zlib
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paper_candidate_concentrated_liquidity_optimal_range_lp as lp          # noqa: E402  (reused, see docstring)
import paper_candidate_dex_cross_pool_cyclic_arbitrage as cyc                 # noqa: E402  (reused, see docstring)

ROOT = HERE.parents[1]
DATA = ROOT / "data" / "crosschain_dex_gap"
DATA.mkdir(parents=True, exist_ok=True)
MAINNET_DIR = ROOT / "data" / "uniswap_v3_lp" / "USDC_WETH_005"
FUNDING_CSV = ROOT / "data" / "crypto_perpbasis" / "ETHUSDT_funding.csv"
AAVE_JSON = ROOT / "data" / "defi_lending" / "defillama_aave_v3_usdc_eth_aa70268e.json"
ETH1M = ROOT / "data" / "crypto_lowcap" / "ETHUSDT_1m.npz"
RES = HERE / "results_crossrollup_nonatomic_gap_arb"
RES.mkdir(exist_ok=True)
_log_lines: list[str] = []
_log_lock = threading.Lock()


def log(s: str = "") -> None:
    s = str(s)
    with _log_lock:
        print(s, flush=True)
        _log_lines.append(s)


# =========================================================================== pre-registered constants
SAMPLE_START = dt.datetime(2023, 10, 1, tzinfo=dt.timezone.utc)
STRIDE_DAYS = 3                       # every 3rd UTC day (fixed before any P&L was computed, from the measured ~35 s/day fetch cost; see docstring)
WARMUP_S = 1800                       # 30 min before 00:00 so every pool has an "own most recent swap" at day start
INV_USDC = 50_000.0                   # per venue per pair
INV_WETH_USD = 50_000.0               # per venue per pair (WETH bought at the first sampled day's price)
BAND = (0.30, 0.70)                   # venue share of the pair's WETH outside this -> re-balance
TRANSIT_LOCK_S = {"OPTIMISTIC": 30, "TYPICAL": 60, "PESSIMISTIC": 300}
LAT_FLOOR_S = 1.0                     # Arbitrum: 0.25-s blocks but a 1-s submission floor
GUARD_FRAC = 0.5                      # min-out guard tolerance = |g| * GUARD_FRAC
RECEIPTS_PER_DAY = 12
BOOT_B, BOOT_L, SEED = lp.BOOT_B, lp.BOOT_L, lp.SEED
GATE_SCENARIO = "TYPICAL"
COST_SCENARIOS = {                    # shape reused from the cyclic-arb test; bridge_mult / rho_mult / carry are this test's additions
    "ZERO_COST":   dict(units=None,     prio=None, revert_frac=0.0, latency=1, bridge_mult=0.0, rho_mult=1.0, carry=False),
    "OPTIMISTIC":  dict(units="p25",    prio=25,   revert_frac=0.0, latency=1, bridge_mult=1.0, rho_mult=1.0, carry=False),
    "TYPICAL":     dict(units="median", prio=50,   revert_frac=0.5, latency=1, bridge_mult=1.0, rho_mult=1.0, carry=True),
    "PESSIMISTIC": dict(units="p75",    prio=75,   revert_frac=1.0, latency=2, bridge_mult=2.0, rho_mult=0.5, carry=True),
}
NON_GRADEABLE = {"ZERO_COST", "OPTIMISTIC"}
BINANCE_PERP_TAKER = 0.0005           # USDT-M futures Regular User taker 0.05% (Binance FAQ 360033544231, "Updated on 2026-05-01", read 2026-09-09)
DAY = 86_400
SWAP_TOPIC = lp.SWAP_TOPIC
Q96 = 2.0 ** 96
LN_TICK = math.log(1.0001)

# =========================================================================== chains (addresses RESOLVED LIVE by --probe, then verified)
# Factory addresses are the only things taken from documentation; every pool/token below is re-derived from the
# factory's getPool() and re-verified (token0/token1/fee/tickSpacing/symbol/name/decimals) by --probe, which writes
# chain_config_verified.json.  --fetch / --run REFUSE to start without that file (bug-class 5 discipline).
CHAINS = {
    "mainnet": dict(chain_id=1, block_time=12.0, pool_key="USDC_WETH_005", on_disk=True),
    "arbitrum": dict(chain_id=42161, block_time=0.2508, factory="0x1F98431c8aD98523631AE4a59f267346ea31F984",
                     weth="0x82aF49447D8a07e3bd95BD0d56f35241523fBab1", usdc="0xaf88d065e77c8cC2239327C5EDb3A432268e5831",
                     # tenderly first: it returns real blockTimestamps for 2023 and 2025 blocks (probe 2026-09-09); arb1 returns "0x0" on some nodes,
                     # publicnode 403s and blastapi 400s on eth_getLogs for this pool
                     # (arb1 dropped even as a fallback: its "0x0" timestamps would force a per-block header backfill of ~20k blocks/day)
                     urls=["https://arbitrum.gateway.tenderly.co"],
                     ts_formula=None, log_cap=10_000, window=40_000, min_window=1_000, max_window=400_000),
    "optimism": dict(chain_id=10, block_time=2.0, factory="0x1F98431c8aD98523631AE4a59f267346ea31F984",
                     weth="0x4200000000000000000000000000000000000006", usdc="0x0b2C639c533813f4Aa9D7837CAf62653d097Ff85",
                     urls=["https://optimism.gateway.tenderly.co", "https://mainnet.optimism.io", "https://optimism-rpc.publicnode.com"],   # tenderly 2.4x faster (probe)
                     ts_formula=(1686068903, 105235063), log_cap=None, window=10_000, min_window=250, max_window=10_000),
    "base": dict(chain_id=8453, block_time=2.0, factory="0x33128a8fC17869897dcE68Ed026d694621f6FDfD",
                 weth="0x4200000000000000000000000000000000000006", usdc="0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
                 urls=["https://mainnet.base.org", "https://base-rpc.publicnode.com", "https://base.gateway.tenderly.co", "https://base-mainnet.public.blastapi.io"],
                 ts_formula=(1686789347, 0), log_cap=None, window=10_000, min_window=250, max_window=10_000),   # mainnet.base.org: "backend response too large" on dense 2025 days at 1,000 blocks
}
L2S = ["arbitrum", "optimism", "base"]
VENUES = ["mainnet"] + L2S
PAIRS = [(a, b) for i, a in enumerate(VENUES) for b in VENUES[i + 1:]]
CFG_PATH = DATA / "chain_config_verified.json"
BRIDGE_PATH = DATA / "bridge_quotes_across.json"

_HEADERS = {"Content-Type": "application/json", "Accept-Encoding": "gzip, deflate",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) research-probe/1.0"}


# =========================================================================== JSON-RPC (transport shape reused from the OEV / LP tests)
def _post_json(url: str, payload, timeout: float = 120.0):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers=_HEADERS, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read(); status = resp.status; enc = resp.headers.get("Content-Encoding", "")
    except urllib.error.HTTPError as e:
        raw = e.read(); status = e.code; enc = e.headers.get("Content-Encoding", "") if e.headers else ""
    except Exception as e:  # noqa: BLE001
        return None, None, f"{type(e).__name__}: {e}"
    try:
        if enc == "gzip":
            raw = gzip.decompress(raw)
        elif enc == "deflate":
            raw = zlib.decompress(raw)
    except Exception as e:  # noqa: BLE001
        return status, None, f"decompress {type(e).__name__}: {e}"
    try:
        return status, json.loads(raw), None
    except json.JSONDecodeError:
        return status, None, raw[:300].decode(errors="replace")


class RpcError(RuntimeError):
    pass


class RangeError(RpcError):
    """Deterministic 'too many logs / range too large' -> the caller shrinks the window."""


_ep_state: dict = {}   # url -> (penalty_until_ts)


def _endpoints(chain: str) -> list[str]:
    now = time.time()
    urls = CHAINS[chain]["urls"]
    ok = [u for u in urls if _ep_state.get(u, 0) <= now]
    return ok or urls


def rpc(chain: str, method: str, params: list, retries: int = 6, timeout: float = 120.0, url: str | None = None):
    last = None
    for attempt in range(retries):
        for u in ([url] if url else _endpoints(chain)):
            st, body, raw = _post_json(u, {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}, timeout=timeout)
            if isinstance(body, dict) and "result" in body:
                return body["result"]
            last = body.get("error") if isinstance(body, dict) else raw
            msg = json.dumps(last) if last is not None else ""
            low = msg.lower()
            if any(k in low for k in ("exceeds limit", "too large", "limited to", "timed out", "maximum", "more than", "range")) and method == "eth_getLogs":
                raise RangeError(msg)
            if st == 429 or "429" in msg or "rate limit" in low or "too many" in low:
                _ep_state[u] = time.time() + 20.0 + 10.0 * attempt          # park this endpoint, rotate to the next
                continue
            if st in (403, 401) or "unauthorized" in low or "access key" in low:
                _ep_state[u] = time.time() + 3600.0
                continue
        time.sleep(1.5 * (attempt + 1))
    raise RpcError(f"{chain} {method} failed after {retries}: {str(last)[:300]}")


BATCH_MAX = 10   # mainnet.base.org rejects batches > 10 (measured in the OEV test)


def rpc_batch(chain: str, calls: list[tuple[str, list]], retries: int = 5) -> list:
    if len(calls) > BATCH_MAX:
        out = []
        for k in range(0, len(calls), BATCH_MAX):
            out += rpc_batch(chain, calls[k:k + BATCH_MAX], retries=retries)
        return out
    payload = [{"jsonrpc": "2.0", "id": i, "method": m, "params": p} for i, (m, p) in enumerate(calls)]
    last = None
    for attempt in range(retries):
        for u in _endpoints(chain):
            st, body, raw = _post_json(u, payload, timeout=180)
            if isinstance(body, list) and len(body) == len(calls) and all("result" in b for b in body):
                body.sort(key=lambda b: b["id"])
                return [b["result"] for b in body]
            last = raw if body is None else str(body)[:300]
            if st == 429 or (isinstance(body, dict) and "rate" in str(body).lower()):
                _ep_state[u] = time.time() + 20.0 + 10.0 * attempt
        time.sleep(2.0 * (attempt + 1))
    raise RpcError(f"{chain} batch failed: {last}")


def eth_call(chain: str, to: str, data: str, block="latest") -> str:
    return rpc(chain, "eth_call", [{"to": to, "data": data}, block if isinstance(block, str) else hex(block)])


def dec_str(hexs: str) -> str:
    b = bytes.fromhex(hexs[2:])
    if len(b) == 32:
        return b.rstrip(b"\x00").decode(errors="replace")
    off = int.from_bytes(b[0:32], "big"); ln = int.from_bytes(b[off:off + 32], "big")
    return b[off + 32:off + 32 + ln].decode(errors="replace")


def _pad(a: str) -> str:
    return a[2:].lower().rjust(64, "0")


# =========================================================================== --probe: live pool resolution + verification
def probe() -> dict:
    """Resolve WETH/USDC 0.05% pools from each L2's factory, verify everything live, write chain_config_verified.json."""
    out = dict(probed_utc=dt.datetime.now(dt.timezone.utc).isoformat(), chains={})
    man = json.loads((MAINNET_DIR / "manifest.json").read_text())
    out["chains"]["mainnet"] = dict(pool=lp.POOLS["USDC_WETH_005"]["address"], token0=man["live_check"]["token0"], token1=man["live_check"]["token1"],
                                    fee=500, spacing=10, usdc_is_token0=True, d0=6, d1=18, live_check=man["live_check"], source="on-disk LP fetch manifest (verified live 2026-09-08)")
    for ch in L2S:
        C = CHAINS[ch]
        r = dict(chain_id_seen=int(rpc(ch, "eth_chainId", []), 16))
        assert r["chain_id_seen"] == C["chain_id"], f"{ch}: chainId {r['chain_id_seen']} != {C['chain_id']}"
        for tk in ("weth", "usdc"):
            a = C[tk]
            r[tk] = dict(addr=a.lower(), symbol=dec_str(eth_call(ch, a, "0x95d89b41")), name=dec_str(eth_call(ch, a, "0x06fdde03")), decimals=int(eth_call(ch, a, "0x313ce567"), 16))
        assert r["weth"]["symbol"] == "WETH" and r["weth"]["decimals"] == 18, r["weth"]
        assert r["usdc"]["symbol"] == "USDC" and r["usdc"]["decimals"] == 6 and r["usdc"]["name"] == "USD Coin", r["usdc"]   # native Circle USDC, not a bridged variant
        pool = "0x" + eth_call(ch, C["factory"], "0x1698ee82" + _pad(C["weth"]) + _pad(C["usdc"]) + hex(500)[2:].rjust(64, "0"))[-40:]
        assert int(pool, 16) != 0, f"{ch}: factory returned no 0.05% pool"
        t0 = "0x" + eth_call(ch, pool, "0x0dfe1681")[-40:]; t1 = "0x" + eth_call(ch, pool, "0xd21220a7")[-40:]
        fee = int(eth_call(ch, pool, "0xddca3f43"), 16); sp = int(eth_call(ch, pool, "0xd0c93a7c"), 16)
        liq = int(eth_call(ch, pool, "0x1a686502"), 16); s0 = eth_call(ch, pool, "0x3850c7bd")
        sqrtp = int(s0[2:66], 16) / Q96
        assert {t0, t1} == {C["weth"].lower(), C["usdc"].lower()} and fee == 500 and sp == 10, (ch, t0, t1, fee, sp)
        usdc0 = t0 == C["usdc"].lower()
        r.update(pool=pool, token0=t0, token1=t1, fee=fee, spacing=sp, usdc_is_token0=usdc0, d0=6 if usdc0 else 18, d1=18 if usdc0 else 6,
                 liquidity_now=liq, price_now_usdc_per_weth=price_from_sqrtp(sqrtp, usdc0), head=int(rpc(ch, "eth_blockNumber", []), 16))
        # first swap ever (pool age): binary search on getLogs presence would be expensive; instead record whether the
        # pool had swaps on the first sampled day at --fetch time (day files carry n).  Live head timestamp for the clock check:
        hb = rpc(ch, "eth_getBlockByNumber", [hex(r["head"]), False]); r["head_ts"] = int(hb["timestamp"], 16)
        if C["ts_formula"]:
            f = C["ts_formula"]; r["ts_formula_check"] = dict(formula=f[0] + 2 * (r["head"] - f[1]), header=r["head_ts"])
            assert abs(r["ts_formula_check"]["formula"] - r["head_ts"]) <= 2, r["ts_formula_check"]
        out["chains"][ch] = r
        log(f"[probe {ch}] pool {pool} token0 {t0[:10]} ({'USDC' if usdc0 else 'WETH'}) fee {fee} spacing {sp} L {liq:.3e} price {r['price_now_usdc_per_weth']:.2f} USDC/WETH head {r['head']} "
            f"usdc={r['usdc']['name']!r} weth={r['weth']['name']!r}")
    # cross-venue sanity: all four live prices within 1% of each other
    px = {ch: out["chains"][ch].get("price_now_usdc_per_weth") for ch in L2S}
    log(f"[probe] live prices {px}")
    assert max(px.values()) / min(px.values()) - 1 < 0.01, "live cross-chain prices disagree by > 1%: token order / decimals bug"
    CFG_PATH.write_text(json.dumps(out, indent=1))
    return out


def load_cfg() -> dict:
    if not CFG_PATH.exists():
        raise SystemExit("run --probe first (live pool verification is mandatory before fetch/run)")
    return json.loads(CFG_PATH.read_text())


def price_from_sqrtp(sqrtp, usdc_is_token0: bool):
    """USDC per WETH from sqrtPriceX96/2^96 (raw token1/token0 ratio = sqrtp^2)."""
    if usdc_is_token0:
        return 1e12 / (sqrtp * sqrtp)      # token1 = WETH(18) per token0 = USDC(6): P_raw = WETH_raw/USDC_raw -> USDC/WETH = 1e12 / P_raw
    return sqrtp * sqrtp * 1e12            # token1 = USDC(6) per token0 = WETH(18): USDC/WETH = P_raw * 1e12


# =========================================================================== sampled days
def sampled_days(head_ts: int | None = None) -> list[int]:
    t0 = int(SAMPLE_START.timestamp())
    tail = head_ts if head_ts else int(dt.datetime.now(dt.timezone.utc).timestamp())
    last_full = (tail // DAY) * DAY - DAY        # last complete UTC day
    return list(range(t0, last_full + 1, STRIDE_DAYS * DAY))


def day_tag(d: int) -> str:
    return dt.datetime.fromtimestamp(d, dt.timezone.utc).strftime("%Y%m%d")


def block_at_ts(chain: str, ts: int, cache: dict) -> int:
    """First block with timestamp >= ts.  OP-stack: exact formula.  Arbitrum: interpolation search on headers (cached anchors)."""
    C = CHAINS[chain]
    if C["ts_formula"]:
        f = C["ts_formula"]
        return max(0, f[1] + math.ceil((ts - f[0]) / 2))
    anchors = cache.setdefault("anchors", {})          # block -> ts
    if not anchors:
        head = int(rpc(chain, "eth_blockNumber", []), 16)
        for b in (head, max(1, head - 50_000_000), max(1, head - 200_000_000), 100_000_000, 150_000_000):
            anchors[b] = int(rpc(chain, "eth_getBlockByNumber", [hex(b), False])["timestamp"], 16)
    lo_b = max([b for b, t in anchors.items() if t < ts], default=None)
    hi_b = min([b for b, t in anchors.items() if t >= ts], default=None)
    if lo_b is None:
        lo_b = 1; anchors[1] = int(rpc(chain, "eth_getBlockByNumber", [hex(1), False])["timestamp"], 16)
    if hi_b is None:
        raise RpcError(f"{chain}: ts {ts} beyond head")
    for _ in range(60):
        if hi_b - lo_b <= 1:
            return hi_b
        tl, th = anchors[lo_b], anchors[hi_b]
        frac = (ts - tl) / max(th - tl, 1)
        mid = int(lo_b + frac * (hi_b - lo_b))
        mid = min(max(mid, lo_b + 1), hi_b - 1)
        if hi_b - lo_b < 64:
            mid = (lo_b + hi_b) // 2
        tm = int(rpc(chain, "eth_getBlockByNumber", [hex(mid), False])["timestamp"], 16)
        anchors[mid] = tm
        if tm >= ts:
            hi_b = mid
        else:
            lo_b = mid
    return hi_b


def decode_swaps(logs: list[dict], d0: int, d1: int) -> dict:
    n = len(logs)
    blk = np.empty(n, np.int64); li = np.empty(n, np.int32); ts = np.empty(n, np.int64)
    a0 = np.empty(n, np.float64); a1 = np.empty(n, np.float64); sp = np.empty(n, np.float64); L = np.empty(n, np.float64); tk = np.empty(n, np.int32)
    txh = []
    k = 0
    for lg in logs:
        if lg.get("removed"):
            continue
        d = bytes.fromhex(lg["data"][2:])
        if len(d) != 160:
            raise ValueError(f"unexpected Swap data length {len(d)} at {lg['transactionHash']}")
        blk[k] = int(lg["blockNumber"], 16); li[k] = int(lg["logIndex"], 16)
        # arb1.arbitrum.io/rpc returns blockTimestamp "0x0" on some of its load-balanced nodes (found 2026-09-09 after 38 day files
        # came back with ts = 0 -> an END-of-day state would have been used for every decision instant): 0 is treated as missing
        bt = int(lg["blockTimestamp"], 16) if lg.get("blockTimestamp") else 0
        ts[k] = bt if bt > 0 else -1
        a0[k] = int.from_bytes(d[0:32], "big", signed=True) / 10 ** d0
        a1[k] = int.from_bytes(d[32:64], "big", signed=True) / 10 ** d1
        sp[k] = int.from_bytes(d[64:96], "big", signed=False) / Q96
        L[k] = float(int.from_bytes(d[96:128], "big", signed=False))
        tk[k] = int.from_bytes(d[128:160], "big", signed=True)
        txh.append(lg["transactionHash"])
        k += 1
    return dict(block=blk[:k], logidx=li[:k], ts=ts[:k], amount0=a0[:k], amount1=a1[:k], sqrtp=sp[:k], liq=L[:k], tick=tk[:k], tx=np.array(txh, dtype="U66"))


def get_logs_range(chain: str, pool: str, a: int, b: int, stats: dict) -> list[dict]:
    """All Swap logs of `pool` in [a, b] with an adaptive window (shrinks on the provider's log/range cap)."""
    C = CHAINS[chain]
    win = stats.get("win", C["window"])
    out = []
    x = a
    while x <= b:
        y = min(x + win - 1, b)
        try:
            res = rpc(chain, "eth_getLogs", [{"address": pool, "topics": [SWAP_TOPIC], "fromBlock": hex(x), "toBlock": hex(y)}])
        except RangeError as e:
            if win <= C["min_window"]:
                raise
            win = max(C["min_window"], win // 2)
            stats["shrinks"] = stats.get("shrinks", 0) + 1
            continue
        out.extend(res)
        stats["calls"] = stats.get("calls", 0) + 1
        x = y + 1
        if C["log_cap"] and len(res) < 0.3 * C["log_cap"]:
            win = min(C["max_window"], int(win * 1.5))
        stats["win"] = win
    return out


def fetch_day(chain: str, d: int, cfg: dict, bcache: dict) -> dict:
    """Fetch one sampled UTC day (with warm-up) of Swap events for the chain's pool + a receipt sample; save npz + json."""
    C = CHAINS[chain]; K = cfg["chains"][chain]
    tag = day_tag(d)
    fp = DATA / chain / f"day_{tag}.npz"
    if fp.exists():
        return dict(skipped=True)
    (DATA / chain).mkdir(parents=True, exist_ok=True)
    t_a, t_b = d - WARMUP_S, d + DAY
    st = time.time()
    b_a = block_at_ts(chain, t_a, bcache); b_b = block_at_ts(chain, t_b, bcache) - 1
    stats = {}
    logs = get_logs_range(chain, K["pool"], b_a, b_b, stats)
    # split-half verification on ONE randomly chosen sub-window of the day (the LP test's discipline, budgeted)
    rng = random.Random(d + C["chain_id"])
    vw = min(C["min_window"] * 2, b_b - b_a + 1)
    while True:                                       # a dense day can make even the small verification window "too large": halve it (>= 100 blocks)
        va = rng.randint(b_a, max(b_a, b_b - vw + 1)); vb = min(va + vw - 1, b_b); vm = (va + vb) // 2
        try:
            v1 = rpc(chain, "eth_getLogs", [{"address": K["pool"], "topics": [SWAP_TOPIC], "fromBlock": hex(va), "toBlock": hex(vm)}])
            v2 = rpc(chain, "eth_getLogs", [{"address": K["pool"], "topics": [SWAP_TOPIC], "fromBlock": hex(vm + 1), "toBlock": hex(vb)}])
            break
        except RangeError:
            if vw <= 100:
                raise
            vw = max(100, vw // 2)
    kv = {(l["blockNumber"], l["logIndex"]) for l in v1} | {(l["blockNumber"], l["logIndex"]) for l in v2}
    kw = {(l["blockNumber"], l["logIndex"]) for l in logs if va <= int(l["blockNumber"], 16) <= vb}
    if kv != kw:
        raise RpcError(f"{chain} {tag}: split-half verification mismatch in [{va},{vb}]: whole {len(kw)} vs halves {len(kv)}")
    logs.sort(key=lambda l: (int(l["blockNumber"], 16), int(l["logIndex"], 16)))
    A = decode_swaps(logs, K["d0"], K["d1"])
    # de-duplicate (a provider can return an overlapping window twice on retry)
    key = A["block"].astype(np.int64) * 100_000 + A["logidx"]
    _, first = np.unique(key, return_index=True)
    first.sort()
    A = {k: v[first] for k, v in A.items()}
    if (A["ts"] < 0).any():
        miss = np.unique(A["block"][A["ts"] < 0]).tolist()
        if C["ts_formula"]:
            f = C["ts_formula"]
            A["ts"] = np.where(A["ts"] < 0, f[0] + 2 * (A["block"] - f[1]), A["ts"])
        else:
            tsm = {}
            for i in range(0, len(miss), BATCH_MAX):
                grp = miss[i:i + BATCH_MAX]
                for b, h in zip(grp, rpc_batch(chain, [("eth_getBlockByNumber", [hex(b), False]) for b in grp])):
                    tsm[b] = int(h["timestamp"], 16)
            A["ts"] = np.array([tsm.get(int(b), t) if t < 0 else t for b, t in zip(A["block"], A["ts"])], np.int64)
        stats["ts_backfilled_blocks"] = len(miss)
    # validity: every timestamp inside the requested window (+/- 2 min for the block-boundary search) and non-decreasing with block
    if len(A["ts"]) and not (bool((A["ts"] >= t_a - 120).all()) and bool((A["ts"] <= t_b + 120).all()) and bool((np.diff(A["ts"]) >= 0).all())):
        raise RpcError(f"{chain} {tag}: timestamps invalid (min {int(A['ts'].min())}, max {int(A['ts'].max())}, window [{t_a},{t_b}], monotone {bool((np.diff(A['ts']) >= 0).all())})")
    # ---- receipts of real Swap transactions in this day (gas realism), evenly spaced over the day
    n = len(A["block"])
    inday = np.flatnonzero(A["ts"] >= d)
    rec_rows = []
    if len(inday):
        pick = inday[np.linspace(0, len(inday) - 1, min(RECEIPTS_PER_DAY, len(inday))).astype(int)]
        hs = list(dict.fromkeys(A["tx"][pick].tolist()))
        recs = rpc_batch(chain, [("eth_getTransactionReceipt", [h]) for h in hs])
        blks = sorted({int(r["blockNumber"], 16) for r in recs if r})
        hdrs = dict(zip(blks, rpc_batch(chain, [("eth_getBlockByNumber", [hex(b), False]) for b in blks])))
        for h, r in zip(hs, recs):
            if not r:
                continue
            b = int(r["blockNumber"], 16); hd = hdrs[b]
            base = int(hd["baseFeePerGas"], 16) if hd.get("baseFeePerGas") else 0
            egp = int(r["effectiveGasPrice"], 16); gu = int(r["gasUsed"], 16)
            l1 = int(r["l1Fee"], 16) if r.get("l1Fee") else 0
            rec_rows.append(dict(tx=h, block=b, ts=int(hd["timestamp"], 16), status=int(r["status"], 16), gasUsed=gu, effectiveGasPrice=egp, baseFee=base,
                                 tip=max(egp - base, 0), l1Fee=l1, total_wei=gu * egp + l1, n_logs=len(r["logs"]), to=r.get("to")))
    meta = dict(chain=chain, day=d, tag=tag, t_a=t_a, t_b=t_b, block_a=b_a, block_b=b_b, n=int(n), n_in_day=int(len(inday)), stats=stats,
                fetched_utc=dt.datetime.now(dt.timezone.utc).isoformat(), secs=round(time.time() - st, 1), verify_window=[va, vb], verify_n=len(kw),
                receipts=rec_rows)
    np.savez(fp, **{k: v for k, v in A.items() if k != "tx"})
    (DATA / chain / f"day_{tag}.json").write_text(json.dumps(meta))
    return meta


def fetch(chains: list[str], days: list[int] | None = None, workers_per_chain: int = 1) -> None:
    cfg = load_cfg()
    days = days or sampled_days()
    log(f"[fetch] {len(days)} sampled days {day_tag(days[0])} .. {day_tag(days[-1])} (stride {STRIDE_DAYS} d), chains {chains}")

    def run_chain(ch):
        bc = {}
        done = 0; t0 = time.time()
        for d in days:
            for attempt in range(3):
                try:
                    m = fetch_day(ch, d, cfg, bc)
                    break
                except Exception as e:  # noqa: BLE001
                    log(f"  [{ch}] {day_tag(d)} attempt {attempt + 1} FAILED: {type(e).__name__}: {str(e)[:160]}")
                    time.sleep(10 * (attempt + 1))
            else:
                log(f"  [{ch}] {day_tag(d)} GIVEN UP after 3 attempts (will stay missing; re-run --fetch to retry)")
                continue
            done += 1
            if not m.get("skipped"):
                el = time.time() - t0
                log(f"  [{ch}] {day_tag(d)} n={m['n']:,} in-day {m['n_in_day']:,} calls {m['stats'].get('calls')} win {m['stats'].get('win')} shrinks {m['stats'].get('shrinks', 0)} "
                    f"receipts {len(m['receipts'])} {m['secs']}s | {done}/{len(days)} el {el/60:.1f} min")
        return ch

    with ThreadPoolExecutor(max_workers=len(chains)) as ex:
        futs = [ex.submit(run_chain, ch) for ch in chains]
        for f in as_completed(futs):
            log(f"[fetch] {f.result()} done")


# =========================================================================== --quote-bridges (Across suggested-fees API, live, dated)
ACROSS_API = "https://app.across.to/api/suggested-fees"
ACROSS_CHAIN_IDS = {"mainnet": 1, "arbitrum": 42161, "optimism": 10, "base": 8453}
MAINNET_TOKENS = {"weth": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2", "usdc": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"}


def quote_bridges() -> dict:
    """Across Protocol suggested-fees for every directed route x {WETH 10, USDC 25k}; cached with timestamps."""
    out = dict(quoted_utc=dt.datetime.now(dt.timezone.utc).isoformat(), api=ACROSS_API, routes={})
    for a in VENUES:
        for b in VENUES:
            if a == b:
                continue
            for tk, amt in (("weth", 10 * 10 ** 18), ("usdc", 25_000 * 10 ** 6)):
                ia = MAINNET_TOKENS[tk] if a == "mainnet" else CHAINS[a][tk]
                ob = MAINNET_TOKENS[tk] if b == "mainnet" else CHAINS[b][tk]
                url = f"{ACROSS_API}?inputToken={ia}&outputToken={ob}&originChainId={ACROSS_CHAIN_IDS[a]}&destinationChainId={ACROSS_CHAIN_IDS[b]}&amount={amt}"
                req = urllib.request.Request(url, headers={"User-Agent": _HEADERS["User-Agent"], "Accept": "application/json"})
                try:
                    with urllib.request.urlopen(req, timeout=60) as r:
                        j = json.loads(r.read())
                    pct = int(j["totalRelayFee"]["pct"]) / 1e18
                    out["routes"][f"{a}->{b}:{tk}"] = dict(fee_pct=pct, fill_sec=int(j.get("estimatedFillTimeSec", 0)), ts=int(j["timestamp"]),
                                                          max_instant=int(j["limits"]["maxDepositInstant"]) / (1e18 if tk == "weth" else 1e6), lp_pct=int(j["lpFee"]["pct"]) / 1e18,
                                                          capital_pct=int(j["relayerCapitalFee"]["pct"]) / 1e18, gas_pct=int(j["relayerGasFee"]["pct"]) / 1e18)
                    log(f"[bridge] {a:9s}->{b:9s} {tk}: {pct*100:.4f}% (capital {out['routes'][f'{a}->{b}:{tk}']['capital_pct']*100:.4f}% lp {out['routes'][f'{a}->{b}:{tk}']['lp_pct']*100:.4f}%) fill {out['routes'][f'{a}->{b}:{tk}']['fill_sec']} s "
                        f"instant cap {out['routes'][f'{a}->{b}:{tk}']['max_instant']:,.0f} {tk.upper()}")
                except Exception as e:  # noqa: BLE001
                    out["routes"][f"{a}->{b}:{tk}"] = dict(error=f"{type(e).__name__}: {str(e)[:120]}")
                    log(f"[bridge] {a}->{b} {tk}: ERROR {str(e)[:120]}")
                time.sleep(0.4)
    BRIDGE_PATH.write_text(json.dumps(out, indent=1))
    return out


# =========================================================================== ENGINE
# --------------------------------------------------------------------------- per-venue day state
def mainnet_slice(t_a: int, t_b: int, M: dict) -> dict:
    ts = M["ts"]
    i = int(np.searchsorted(ts, t_a, side="left")); j = int(np.searchsorted(ts, t_b, side="left"))
    return dict(ts=np.asarray(ts[i:j]).astype(np.int64), sqrtp=np.asarray(M["sqrtp"][i:j]).astype(np.float64), liq=np.asarray(M["liq"][i:j]).astype(np.float64),
                tick=np.asarray(M["tick"][i:j]).astype(np.int32), block=np.asarray(M["block"][i:j]).astype(np.int64))


def load_day(chain: str, d: int, cfg: dict, M: dict | None) -> dict | None:
    K = cfg["chains"][chain]
    if chain == "mainnet":
        A = mainnet_slice(d - WARMUP_S, d + DAY, M)
        A["receipts"] = []
    else:
        fp = DATA / chain / f"day_{day_tag(d)}.npz"
        if not fp.exists():
            return None
        z = np.load(fp)
        A = {k: z[k] for k in ("ts", "sqrtp", "liq", "tick", "block")}
        A["receipts"] = json.loads((DATA / chain / f"day_{day_tag(d)}.json").read_text())["receipts"]
    if len(A["ts"]) == 0 or not (A["ts"] < d).any():
        return None                                   # no "own most recent swap" at day start -> venue unusable that day
    # load-time guard (bug-class i): a day file with a zero / out-of-window / non-monotone timestamp would let a later state be
    # used for an earlier decision instant -- refuse it loudly rather than trade on it
    if not (bool((A["ts"] >= d - WARMUP_S - 120).all()) and bool((A["ts"] <= d + DAY + 120).all()) and bool((np.diff(A["ts"]) >= 0).all())):
        raise RuntimeError(f"{chain} {day_tag(d)}: invalid timestamps in day file (min {int(A['ts'].min())} max {int(A['ts'].max())})")
    A["price"] = price_from_sqrtp(A["sqrtp"], K["usdc_is_token0"])
    A["usdc0"] = bool(K["usdc_is_token0"])
    A["side_buy"] = 0 if A["usdc0"] else 1            # USDC in
    A["side_sell"] = 1 if A["usdc0"] else 0           # WETH in
    A["chain"] = chain
    return A


def land_time(chain: str, t: np.ndarray, lat: int) -> np.ndarray:
    """First block timestamp on `chain` at or after t + lat * block time (floor 1 s): our leg lands in that block, last."""
    C = CHAINS[chain]
    t = np.asarray(t, np.int64)
    if chain == "mainnet":
        tt = t + 12 * lat
        return tt + ((11 - tt) % 12)                  # post-merge slots: ts = 11 mod 12 (verified on the on-disk column)
    if C["ts_formula"]:
        f0 = C["ts_formula"][0]
        tt = t + 2 * lat
        return tt + ((f0 - tt) % 2)
    return t + int(math.ceil(lat * max(C["block_time"], LAT_FLOOR_S)))      # Arbitrum: 1-s sequencer stamps


def state_idx(A: dict, t: np.ndarray) -> np.ndarray:
    """Index of the venue's last swap with ts <= t (post-block state; we always act after the whole block)."""
    return np.searchsorted(A["ts"], np.asarray(t, np.int64), side="right") - 1


def leg(A: dict, idx: np.ndarray, side: int) -> dict:
    return dict(s=A["sqrtp"][idx], L=A["liq"][idx], tick=A["tick"][idx], side=side, r=0.9995, spacing=10)


# --------------------------------------------------------------------------- two-segment CPMM (explicit tick-crossing model)
def cell_edge_sqrt(lg: dict) -> np.ndarray:
    spacing = lg["spacing"]
    cell_lo = np.floor(lg["tick"] / spacing) * spacing
    edge_tick = cell_lo if lg["side"] == 0 else cell_lo + spacing
    return 1.0001 ** (edge_tick / 2.0)


def leg_out(lg: dict, x, rho: float) -> np.ndarray:
    """Output of a single v3 leg for raw input x: constant L inside the current tick-spacing cell (exact), then L*rho
    beyond the cell edge (the explicit crossing model; rho = the pool's own empirical median L_after/L_before)."""
    x = np.asarray(x, float)
    a, ap = cyc.leg_reserves(lg["s"], lg["L"], lg["side"])
    cap = cyc.leg_input_cap(lg, "cell")
    cap = np.where(np.isfinite(cap), np.maximum(cap, 0.0), 0.0)
    with np.errstate(divide="ignore", invalid="ignore"):
        x1 = np.minimum(x, cap)
        out1 = np.where(lg["L"] > 0, ap * lg["r"] * x1 / (a + lg["r"] * x1), 0.0)
        x2 = np.maximum(x - cap, 0.0)
        se = cell_edge_sqrt(lg)
        L2 = lg["L"] * rho
        a2, ap2 = cyc.leg_reserves(se, L2, lg["side"])
        out2 = np.where((x2 > 0) & (L2 > 0), ap2 * lg["r"] * x2 / (a2 + lg["r"] * x2), 0.0)
    return np.nan_to_num(out1 + out2, nan=0.0, posinf=0.0, neginf=0.0)


def leg_in_for_out(lg: dict, target, rho: float, iters: int = 70) -> np.ndarray:
    """Input needed for a target output under the same two-segment model (vectorised bisection; inf if unreachable)."""
    target = np.asarray(target, float)
    lo = np.zeros_like(target)
    hi = np.full_like(target, 1.0)
    for _ in range(80):                               # expand until the output covers the target (or give up)
        o = leg_out(lg, hi, rho)
        need = o < target
        if not need.any():
            break
        hi = np.where(need, hi * 4.0, hi)
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        o = leg_out(lg, mid, rho)
        lo = np.where(o < target, mid, lo)
        hi = np.where(o < target, hi, mid)
    x = 0.5 * (lo + hi)
    return np.where(leg_out(lg, x, rho) >= target * (1 - 1e-9), x, np.inf)


def empirical_rho(A: dict) -> float:
    """Median L_after/L_before over observed tick-spacing-cell crossings in this venue's day (explicit crossing model input)."""
    tk = A["tick"]; L = A["liq"]
    cell = np.floor_divide(tk, 10)
    cross = np.flatnonzero(cell[1:] != cell[:-1]) + 1
    ok = cross[(L[cross - 1] > 0) & (L[cross] > 0)]
    if len(ok) < 5:
        return 1.0
    return float(np.median(L[ok] / L[ok - 1]))


# --------------------------------------------------------------------------- costs
class GasModel:
    """Per-chain per-time gas + priority cost in USD at a percentile, STRICTLY CAUSAL:
    L2s: real Swap-tx receipts fetched inside the sampled days (gasUsed*baseFee + l1Fee = pure gas; gasUsed*tip = priority),
    percentile over receipts with ts <= t within the trailing 4 days (= previous sampled day + today so far).
    Mainnet: measured pool_swap_tx units (nearest epoch) x (baseFee + reward percentile) from the last feeHistory sample <= t."""

    def __init__(self, cfg: dict):
        self.rec = {ch: [] for ch in L2S}
        for ch in L2S:
            for fjs in sorted((DATA / ch).glob("day_*.json")):
                for r in json.loads(fjs.read_text())["receipts"]:
                    if r["status"] == 1:
                        self.rec[ch].append((r["ts"], r["gasUsed"] * r["baseFee"] + r["l1Fee"], r["gasUsed"] * r["tip"]))
            self.rec[ch] = np.array(sorted(self.rec[ch]), float).reshape(-1, 3)
        self.G = cyc.load_gas()
        self.fh = self.G["fh"]

    def l2(self, chain: str, t: np.ndarray, eth_usd: np.ndarray, sc: dict) -> tuple[np.ndarray, np.ndarray]:
        R = self.rec[chain]
        pct = {"p25": 25, "median": 50, "p75": 75}[sc["units"]]
        t = np.asarray(t, np.int64)
        hi = np.searchsorted(R[:, 0], t, side="right")            # receipts with ts <= t  (causal)
        lo = np.searchsorted(R[:, 0], t - 4 * DAY, side="left")    # ... within the trailing 4 days (= previous sampled day + today so far)
        gas = np.zeros(len(t)); prio = np.zeros(len(t))
        for (a, b) in set(zip(lo.tolist(), hi.tolist())):         # the percentile changes only when the receipt set changes (<= ~24 distinct sets per day)
            m = (lo == a) & (hi == b)
            if b > a:
                sel = R[a:b]
            elif b > 0:
                sel = R[:b]
            else:
                sel = R[:RECEIPTS_PER_DAY]                          # only the very first sampled day's first trades: earliest receipts
            gas[m] = np.percentile(sel[:, 1], pct); prio[m] = np.percentile(sel[:, 2], sc["prio"])
        return gas * 1e-18 * eth_usd, prio * 1e-18 * eth_usd

    def mainnet(self, t: np.ndarray, eth_usd: np.ndarray, sc: dict) -> tuple[np.ndarray, np.ndarray]:
        fh = self.fh
        j = np.clip(np.searchsorted(fh["ts"], t, side="right") - 1, 0, len(fh["ts"]) - 1)
        k = np.argmin(np.abs(np.asarray(t)[:, None] - self.G["ep_ts"][None, :]), axis=1)
        units = self.G["units"][sc["units"]][k] + cyc.ROUTER_OVERHEAD
        base = fh["base"][j]; rew = fh[f"r{sc['prio']}"][j]
        return units * base * 1e-9 * eth_usd, units * rew * 1e-9 * eth_usd

    def cost(self, chain: str, t: np.ndarray, eth_usd: np.ndarray, sc: dict) -> tuple[np.ndarray, np.ndarray]:
        if sc["units"] is None:
            return np.zeros(len(t)), np.zeros(len(t))
        return self.mainnet(t, eth_usd, sc) if chain == "mainnet" else self.l2(chain, t, eth_usd, sc)


def load_bridge() -> dict:
    if not BRIDGE_PATH.exists():
        raise SystemExit("run --quote-bridges first")
    return json.loads(BRIDGE_PATH.read_text())


def bridge_fee(B: dict, a: str, b: str, tk: str) -> tuple[float, int]:
    r = B["routes"].get(f"{a}->{b}:{tk}", {})
    if "fee_pct" not in r:
        rs = [v for k, v in B["routes"].items() if "fee_pct" in v and k.endswith(tk)]
        return max(v["fee_pct"] for v in rs), max(v["fill_sec"] for v in rs)     # missing route: worst quoted route
    return r["fee_pct"], r["fill_sec"]


def load_funding() -> np.ndarray:
    rows = []
    for line in FUNDING_CSV.read_text().splitlines()[1:]:
        p = line.split(",")
        rows.append((int(p[0]) // 1000, float(p[2])))
    return np.array(sorted(rows), float)


# --------------------------------------------------------------------------- pair engine for one day
def run_pair_day(A: dict, Bv: dict, d: int, inv: dict, sc: dict, gm: GasModel, BR: dict, opts: dict, diag: dict) -> dict:
    """Trade the (A, B) venue pair through one sampled day under scenario sc, updating the pair's inventory `inv`
    (USDC/WETH per venue + transit lock).  Signal sizing, costs, landing times, fills and guards are VECTORISED over
    the day's episode entries; only the path-dependent bookkeeping (inventory, transit lock, re-balancing) is sequential.
    Returns the day's trade net, bridge re-balance cost and counters."""
    rho = {A["chain"]: empirical_rho(A) * sc["rho_mult"], Bv["chain"]: empirical_rho(Bv) * sc["rho_mult"]}
    lat = 0 if opts.get("placebo_same_block") else sc["latency"]
    cap_mode = opts.get("cap_mode", "cell")
    out = dict(net=0.0, rebal=0.0, n_entries=0, n_submit=0, n_both=0, n_one=0, n_revert=0, n_rebal=0, gross_sig=0.0, gross_fill=0.0, gas=0.0, n_opp_events=0)
    # ---- decision instants: every event time on either venue inside the day; state = own last swap with ts <= t
    T = np.union1d(A["ts"][A["ts"] >= d], Bv["ts"][Bv["ts"] >= d])
    T = T[T < d + DAY]
    if len(T) == 0:
        return out
    iA = state_idx(A, T); iB = state_idx(Bv, T)
    PA = A["price"][iA]; PB = Bv["price"][iB]
    # Wang Thm-1 log excess (fees inside) for both directions: 0 = buy on A / sell on B, 1 = buy on B / sell on A
    lsA = np.log(A["sqrtp"][iA]); lsB = np.log(Bv["sqrtp"][iB])
    def sgn(side, ls): return 2.0 * ls if side == 0 else -2.0 * ls
    lf = 2.0 * math.log(0.9995)
    ex0 = lf + sgn(A["side_buy"], lsA) + sgn(Bv["side_sell"], lsB)
    ex1 = lf + sgn(Bv["side_buy"], lsB) + sgn(A["side_sell"], lsA)
    assert not ((ex0 > 0) & (ex1 > 0)).any(), "both directions profitable at once is impossible with fees"
    if opts.get("placebo_wrong_direction"):
        ex0, ex1 = ex1, ex0                           # deliberately trade AGAINST the gap (bug-class sign placebo)
    val = np.maximum(ex0, ex1); dirn = np.where(ex0 >= ex1, 0, 1)
    opp = val > 0
    dseq = np.where(opp, dirn, -1)
    prev = np.r_[-1, dseq[:-1]]
    entry = opp & (dseq != prev)                      # first event of each episode (an episode = a maximal run of one profitable direction)
    ep_id = np.cumsum(entry)                          # episode number of every event (0 before the first episode)
    gap = PA / PB - 1.0
    diag.setdefault("abs_gap_bp", []).append(np.abs(gap) * 1e4)
    ent = np.flatnonzero(entry)
    out["n_entries"] = int(len(ent)); out["n_opp_events"] = int(opp.sum())
    if len(ent) == 0:
        return out
    ends = np.r_[ent[1:], len(T)]
    for s_, e_ in zip(ent, ends):                     # episode persistence (seconds) diagnostic
        seg = dseq[s_:e_]; stop = np.flatnonzero(seg != seg[0]); j = s_ + (int(stop[0]) if len(stop) else len(seg))
        diag.setdefault("episode_s", []).append(int(T[min(j, len(T) - 1)] - T[s_]))
    # ---- rule (5): P is evaluated at EVERY event inside an episode (the gap usually widens after the first fee-floor crossing);
    #      the first event with P > 0 is submitted, then nothing more in that episode (rule 8: one trade per episode, void once closed)
    if opts.get("first_event_only"):
        cand = ent
    else:
        cand = np.flatnonzero(opp)
    n = len(cand)
    t_e = T[cand]; dir_e = dirn[cand]; gap_e = np.abs(gap[cand]); ep_e = ep_id[cand]
    d_in = np.zeros(n); q_sig = np.zeros(n); out2_sig = np.zeros(n); gross = np.zeros(n)
    tl_c = np.zeros(n, np.int64); tl_r = np.zeros(n, np.int64); q_fill = np.zeros(n); out2_fill = np.zeros(n)
    gas_c = np.zeros(n); gas_r = np.zeros(n); mid_fill = np.zeros(n); jc_all = np.zeros(n, int); jr_all = np.zeros(n, int)
    for c in (0, 1):
        m = dir_e == c
        if not m.any():
            continue
        cheap, rich = (A, Bv) if c == 0 else (Bv, A)
        ic = (iA if c == 0 else iB)[cand[m]]; ir = (iB if c == 0 else iA)[cand[m]]
        kc, kr = cheap["chain"], rich["chain"]
        legs = [leg(cheap, ic, cheap["side_buy"]), leg(rich, ir, rich["side_sell"])]
        E = cyc.evaluate_cycle(legs, cap_mode, inv["U"][kc] * 1e6)
        C = cyc.compose(legs)
        cap_w = cyc.invert_stage(C["stages"][0][0], C["stages"][0][1], C["R"], np.full(m.sum(), inv["W"][kr] * 1e18))   # WETH held on the rich venue
        dd = np.where(np.isfinite(cap_w), np.minimum(E["delta_exec"], cap_w), E["delta_exec"])
        dd = np.where(np.isfinite(dd) & (dd > 0), dd, 0.0)
        qs = leg_out(legs[0], dd, rho[kc]); o2 = leg_out(legs[1], qs, rho[kr])
        d_in[m] = dd; q_sig[m] = qs; out2_sig[m] = o2; gross[m] = (o2 - dd) / 1e6
        eth_c = cheap["price"][ic]; eth_r = rich["price"][ir]
        g1, p1 = gm.cost(kc, t_e[m], eth_c, sc); g2, p2 = gm.cost(kr, t_e[m], eth_r, sc)
        gas_c[m] = g1 + p1; gas_r[m] = g2 + p2
        # fills: each leg lands on its own chain one latency later, priced after every swap of the landing block (we are last)
        tc = land_time(kc, t_e[m], lat); tr = land_time(kr, t_e[m], lat)
        if opts.get("front_of_block"):                 # diagnostic: we are FIRST in the landing block (state before any of its swaps) -- not gradeable
            jc = np.searchsorted(cheap["ts"], tc, side="left") - 1; jr = np.searchsorted(rich["ts"], tr, side="left") - 1
            jc = np.maximum(jc, 0); jr = np.maximum(jr, 0)
        else:
            jc = state_idx(cheap, tc); jr = state_idx(rich, tr)
        q_fill[m] = leg_out(leg(cheap, jc, cheap["side_buy"]), dd, rho[kc])
        out2_fill[m] = leg_out(leg(rich, jr, rich["side_sell"]), qs, rho[kr])
        tl_c[m] = tc; tl_r[m] = tr; jc_all[m] = jc; jr_all[m] = jr
        mid_fill[m] = 0.5 * (cheap["price"][jc] + rich["price"][jr])
    # gross ceiling: per episode, the best signal-state gross over its events (zero cost, instantaneous) -- an upper bound
    gpos = np.maximum(gross, 0.0)
    if n:
        order = np.lexsort((-gpos, ep_e)); first = np.r_[True, ep_e[order][1:] != ep_e[order][:-1]]
        out["gross_sig"] = float(gpos[order][first].sum())
    if lat >= 1:
        assert bool((tl_c > t_e).all() and (tl_r > t_e).all()), "a leg would land at or before its signal time (bug-class i)"
    if opts.get("size_frac"):                          # sensitivity: trade a fraction of the optimum (leaves margin inside the gap)
        f_ = opts["size_frac"]
        for c in (0, 1):
            m = dir_e == c
            if not m.any():
                continue
            cheap, rich = (A, Bv) if c == 0 else (Bv, A)
            ic = (iA if c == 0 else iB)[cand[m]]; ir = (iB if c == 0 else iA)[cand[m]]
            d_in[m] *= f_
            q_sig[m] = leg_out(leg(cheap, ic, cheap["side_buy"]), d_in[m], rho[cheap["chain"]]); out2_sig[m] = leg_out(leg(rich, ir, rich["side_sell"]), q_sig[m], rho[rich["chain"]])
            gross[m] = (out2_sig[m] - d_in[m]) / 1e6
            q_fill[m] = leg_out(leg(cheap, jc_all[m], cheap["side_buy"]), d_in[m], rho[cheap["chain"]]); out2_fill[m] = leg_out(leg(rich, jr_all[m], rich["side_sell"]), q_sig[m], rho[rich["chain"]])
    if opts.get("decide_sc"):                          # bug-class iii check: decide submission with ANOTHER scenario's costs, charge this one's
        dsc = COST_SCENARIOS[opts["decide_sc"]]
        gd_c = np.zeros(n); gd_r = np.zeros(n)
        for c in (0, 1):
            m = dir_e == c
            if not m.any():
                continue
            cheap, rich = (A, Bv) if c == 0 else (Bv, A)
            ic = (iA if c == 0 else iB)[cand[m]]; ir = (iB if c == 0 else iA)[cand[m]]
            g1, p1 = gm.cost(cheap["chain"], t_e[m], cheap["price"][ic], dsc); g2, p2 = gm.cost(rich["chain"], t_e[m], rich["price"][ir], dsc)
            gd_c[m] = g1 + p1; gd_r[m] = g2 + p2
        P_sig = gross - gd_c - gd_r
    else:
        P_sig = gross - gas_c - gas_r
    submit = (d_in > 0) & (P_sig > 0)
    gf = opts.get("guard_frac", GUARD_FRAC)
    tol = gap_e * gf if np.isfinite(gf) else np.full(n, np.inf)
    ok1 = q_fill >= q_sig * (1.0 - tol); ok2 = out2_fill >= out2_sig * (1.0 - tol)
    rf = sc["revert_frac"]
    # ---- sequential bookkeeping over submitted entries (inventory, lock-out, unwinds, re-balancing)
    net_day = 0.0; rebal_day = 0.0
    traded_ep: set = set(); traded_idx: list = []
    policy = opts.get("one_leg_policy", "hedge_mid")
    min_p = opts.get("min_p", 0.0)
    pfm = opts.get("perp_fee_mult", 1.0)              # sensitivity: 0 = residual deltas netted across trades, no hedge fee charged
    for i in np.flatnonzero(submit):
        if int(ep_e[i]) in traded_ep:
            continue                                   # rule 8: one trade per episode
        t = int(t_e[i])
        if t < inv.get("lock_until", 0):
            diag["locked_out"] = diag.get("locked_out", 0) + 1
            continue
        cheap, rich = (A, Bv) if dir_e[i] == 0 else (Bv, A)
        kc, kr = cheap["chain"], rich["chain"]
        if d_in[i] / 1e6 > inv["U"][kc] or q_sig[i] / 1e18 > inv["W"][kr]:
            diag["no_inventory"] = diag.get("no_inventory", 0) + 1     # sizing used the opening inventory; the book has since moved
            continue
        if P_sig[i] <= min_p:
            continue                                   # sensitivity: require a minimum expected profit per trade
        out["n_submit"] += 1; traded_ep.add(int(ep_e[i])); traded_idx.append(int(i))
        dU_c = dU_r = dW_c = dW_r = 0.0
        if ok1[i] and ok2[i]:
            dU_c = -d_in[i] / 1e6; dW_c = q_fill[i] / 1e18; dU_r = out2_fill[i] / 1e6; dW_r = -q_sig[i] / 1e18
            cost = gas_c[i] + gas_r[i]; out["n_both"] += 1; out["gross_fill"] += (out2_fill[i] - d_in[i]) / 1e6
        elif ok1[i] and not ok2[i] and policy == "hedge_mid":   # bought on the cheap venue, sell leg reverted: hedge the extra WETH on the perp at the fill-time mid
            dU_c = -d_in[i] / 1e6; dW_c = q_fill[i] / 1e18            # (the residual dW is settled at mid below; perp taker fee charged for open AND close)
            cost = gas_c[i] + rf * gas_r[i] + pfm * 2 * BINANCE_PERP_TAKER * (q_fill[i] / 1e18) * float(mid_fill[i]); out["n_one"] += 1
        elif ok2[i] and not ok1[i] and policy == "hedge_mid":   # sold on the rich venue, buy leg reverted: hedge the missing WETH on the perp at the fill-time mid
            dU_r = out2_fill[i] / 1e6; dW_r = -q_sig[i] / 1e18
            cost = rf * gas_c[i] + gas_r[i] + pfm * 2 * BINANCE_PERP_TAKER * (q_sig[i] / 1e18) * float(mid_fill[i]); out["n_one"] += 1
        elif ok1[i] and not ok2[i]:                   # DEX-unwind policy (sensitivity): sell what we got on the rich venue one latency later, no guard
            t2 = int(land_time(kr, np.array([tl_r[i]]), max(lat, 1))[0]); j2 = int(state_idx(rich, np.array([t2]))[0])
            o2 = float(leg_out(leg(rich, np.array([j2]), rich["side_sell"]), q_fill[i], rho[kr])[0])
            g2, p2 = gm.cost(kr, np.array([t2]), np.array([float(rich["price"][j2])]), sc)
            dU_c = -d_in[i] / 1e6; dW_c = q_fill[i] / 1e18; dU_r = o2 / 1e6; dW_r = -q_fill[i] / 1e18
            cost = gas_c[i] + rf * gas_r[i] + float(g2[0] + p2[0]); out["n_one"] += 1
        elif ok2[i] and not ok1[i]:                   # DEX-unwind policy (sensitivity): buy q_sig back on the cheap venue one latency later, no guard
            t2 = int(land_time(kc, np.array([tl_c[i]]), max(lat, 1))[0]); j2 = int(state_idx(cheap, np.array([t2]))[0])
            lg2 = leg(cheap, np.array([j2]), cheap["side_buy"])
            x2 = float(leg_in_for_out(lg2, np.array([q_sig[i]]), rho[kc])[0])
            if not np.isfinite(x2) or x2 / 1e6 > inv["U"][kc]:
                x2 = min(inv["U"][kc] * 1e6, d_in[i] * 1.5)   # cannot source the full amount: buy what is affordable, the WETH shortfall is marked at mid below
            w2 = float(leg_out(lg2, x2, rho[kc])[0])
            g2, p2 = gm.cost(kc, np.array([t2]), np.array([float(cheap["price"][j2])]), sc)
            dU_r = out2_fill[i] / 1e6; dW_r = -q_sig[i] / 1e18; dU_c = -x2 / 1e6; dW_c = w2 / 1e18
            cost = rf * gas_c[i] + gas_r[i] + float(g2[0] + p2[0]); out["n_one"] += 1
        else:
            cost = rf * (gas_c[i] + gas_r[i]); out["n_revert"] += 1
        # WETH not exactly conserved when fill size != signal size: the residual is settled at the mid of the two fill states (disclosed)
        resid_w = dW_c + dW_r
        mid = float(mid_fill[i])
        net = dU_c + dU_r + resid_w * mid - cost
        inv["U"][kc] += dU_c + resid_w * mid; inv["U"][kr] += dU_r
        inv["W"][kc] += dW_c - resid_w; inv["W"][kr] += dW_r
        net_day += net; out["gas"] += cost
        diag.setdefault("net_by_outcome", {}).setdefault(("both" if ok1[i] and ok2[i] else "one_leg" if (ok1[i] or ok2[i]) else "both_revert"), []).append(net)
        # ---- re-balance through the bridge when the WETH share leaves the band (WETH one way, USDC the other)
        Wtot = inv["W"][kc] + inv["W"][kr]; Utot = inv["U"][kc] + inv["U"][kr]
        sh = inv["W"][kc] / Wtot if Wtot > 0 else 0.5
        if sh < BAND[0] or sh > BAND[1]:
            src_w, dst_w = (kc, kr) if sh > 0.5 else (kr, kc)
            dw = max(inv["W"][src_w] - Wtot / 2, 0.0); du = max(inv["U"][dst_w] - Utot / 2, 0.0)
            fw, tw = bridge_fee(BR, src_w, dst_w, "weth"); fu, tu = bridge_fee(BR, dst_w, src_w, "usdc")
            gw, pw = gm.cost(src_w, np.array([t]), np.array([mid]), sc); gu, pu = gm.cost(dst_w, np.array([t]), np.array([mid]), sc)
            c_br = sc["bridge_mult"] * (fw * dw * mid + fu * du) + float(gw[0] + pw[0] + gu[0] + pu[0])
            inv["W"][src_w] -= dw; inv["W"][dst_w] += dw * (1.0 - sc["bridge_mult"] * fw)
            inv["U"][dst_w] -= du; inv["U"][src_w] += du * (1.0 - sc["bridge_mult"] * fu)
            inv["lock_until"] = t + max(opts.get("lock_s", TRANSIT_LOCK_S.get(opts.get("scenario_name", "TYPICAL"), 60)), tw, tu)
            rebal_day += c_br; out["n_rebal"] += 1
    if traded_idx:                                     # per-TRADED-entry fill diagnostics (bug-class ii / competition): realised-vs-expected shortfall of each leg
        ti = np.array(traded_idx)
        with np.errstate(divide="ignore", invalid="ignore"):
            s1 = np.where(q_sig > 0, q_fill / q_sig - 1.0, 0.0)[ti]; s2 = np.where(out2_sig > 0, out2_fill / out2_sig - 1.0, 0.0)[ti]
        diag.setdefault("short1_bp", []).append(s1 * 1e4); diag.setdefault("short2_bp", []).append(s2 * 1e4)
        diag.setdefault("tol_bp", []).append(tol[ti] * 1e4); diag.setdefault("gap_sub_bp", []).append(gap_e[ti] * 1e4)
        diag.setdefault("gross_sub", []).append(gross[ti]); diag.setdefault("size_sub", []).append(d_in[ti] / 1e6)
        diag.setdefault("fail_code", []).append((np.where(ok1, 0, 1) + np.where(ok2, 0, 2))[ti])
        diag.setdefault("pair_dir", []).append(np.where(dir_e[ti] == 0, A["chain"] + ">" + Bv["chain"], Bv["chain"] + ">" + A["chain"]))
    out["net"] = net_day; out["rebal"] = rebal_day
    return out


# --------------------------------------------------------------------------- portfolio run over the sampled days
class DayStore:
    """On-demand per-day loader with a 2-entry cache: the laptop has ~1 GB free, and holding all sampled days for four venues
    (~5 MB per day) would need ~1.8 GB.  Every pass over the days re-reads the .npz files (a few seconds per pass)."""

    def __init__(self, days: list[int], cfg: dict, M: dict):
        self.days = days; self.cfg = cfg; self.M = M; self.cache: dict = {}

    def get(self, d: int) -> dict:
        if d in self.cache:
            return self.cache[d]
        V = {v: load_day(v, d, self.cfg, self.M) for v in VENUES}
        if len(self.cache) >= 2:
            self.cache.pop(next(iter(self.cache)))
        self.cache[d] = V
        return V

    def __getitem__(self, d: int) -> dict:
        return self.get(d)


def run_scenario(days: list[int], DAYS: dict, sc_name: str, gm: GasModel, BR: dict, aave: dict, fund: np.ndarray, opts: dict | None = None) -> dict:
    sc = dict(COST_SCENARIOS[sc_name]); opts = dict(opts or {}); opts["scenario_name"] = sc_name
    if opts.get("revert_frac") is not None: sc["revert_frac"] = opts["revert_frac"]
    if opts.get("latency") is not None: sc["latency"] = opts["latency"]
    if opts.get("carry") is not None: sc["carry"] = opts["carry"]
    if opts.get("prio_override") is not None: sc["prio"] = opts["prio_override"]
    if opts.get("bridge_mult") is not None: sc["bridge_mult"] = opts["bridge_mult"]
    if opts.get("rho_mult") is not None: sc["rho_mult"] = opts["rho_mult"]
    pairs = opts.get("pairs", PAIRS)
    inv = {}
    first_px = None
    n = len(days)
    pnl = np.zeros(n); trade_net = np.zeros(n); rebal = np.zeros(n); carry_usdc = np.zeros(n); carry_fund = np.zeros(n); ceiling = np.zeros(n)
    cnt = {k: 0 for k in ("n_entries", "n_submit", "n_both", "n_one", "n_revert", "n_rebal", "n_opp_events")}
    gross_sig = 0.0; gross_fill = 0.0; gas_tot = 0.0
    per_pair = {f"{a}-{b}": np.zeros(n) for a, b in pairs}
    diag = {}
    hedge_fee = 0.0
    for di, d in enumerate(days):
        V = DAYS[d]
        if first_px is None:
            first_px = float(np.median([V[v]["price"][state_idx(V[v], np.array([d]))[0]] for v in VENUES if V.get(v) is not None]))
            for a, b in pairs:
                inv[(a, b)] = dict(U={a: INV_USDC, b: INV_USDC}, W={a: INV_WETH_USD / first_px, b: INV_WETH_USD / first_px}, lock_until=0, last_dir=-1)
            hedge_fee = BINANCE_PERP_TAKER * INV_WETH_USD * 2 * len(pairs)          # one-time perp short on the WETH inventory
        day_tn = 0.0; day_rb = 0.0
        for a, b in pairs:
            if V.get(a) is None or V.get(b) is None:
                continue
            r = run_pair_day(V[a], V[b], d, inv[(a, b)], sc, gm, BR, opts, diag)
            for k in cnt:
                cnt[k] += r.get(k, 0)
            gross_sig += r["gross_sig"]; gross_fill += r["gross_fill"]; gas_tot += r["gas"]; ceiling[di] += r["gross_sig"]
            day_tn += r["net"]; day_rb += r["rebal"]
            per_pair[f"{a}-{b}"][di] = r["net"] - r["rebal"]
        # carry: USDC half at the Aave v3 USDC supply rate; WETH half's perp-short funding charged only when it is a cost
        Utot = sum(inv[p]["U"][v] for p in inv for v in p); Wtot = sum(inv[p]["W"][v] for p in inv for v in p)
        px_d = float(np.median([V[v]["price"][state_idx(V[v], np.array([d]))[0]] for v in VENUES if V.get(v) is not None]))
        f_aave = aave.get(int(d), aave[max(k for k in aave if k <= d)]) - 1.0
        cu = Utot * f_aave
        m = (fund[:, 0] >= d) & (fund[:, 0] < d + DAY)
        cf = float(np.sum(np.maximum(-fund[m, 1], 0.0)) * Wtot * px_d)
        if di == 0:
            cf += hedge_fee
        carry_usdc[di] = cu; carry_fund[di] = cf
        trade_net[di] = day_tn; rebal[di] = day_rb
        pnl[di] = day_tn - day_rb - ((cu + cf) if sc["carry"] else 0.0)
    capital = 2 * (INV_USDC + INV_WETH_USD) * len(pairs)
    res = dict(days=np.array(days, np.int64), ret=pnl / capital, pnl=pnl)
    return dict(res=res, capital=capital, trade_net=float(trade_net.sum()), rebal=float(rebal.sum()), carry_usdc=float(carry_usdc.sum()), carry_fund=float(carry_fund.sum()),
                net=float(pnl.sum()), gross_sig=gross_sig, gross_fill=gross_fill, gas=gas_tot, counts=cnt, per_pair=per_pair, diag=diag, ceiling=ceiling,
                inv_final={f"{a}-{b}": dict(U=inv[(a, b)]["U"], W=inv[(a, b)]["W"]) for a, b in pairs}, first_px=first_px,
                gate=lp.gate(res["ret"], res["pnl"], L=opts.get("L", 10)), fluke=lp.fluke(res, L=opts.get("L", 10)), by_year=lp.by_year(res), by_quarter=by_quarter(res),
                gradeable=sc_name not in NON_GRADEABLE)


def by_quarter(res: dict) -> dict:
    out = {}
    q = np.array([f"{dt.datetime.fromtimestamp(int(t), dt.timezone.utc).year}Q{(dt.datetime.fromtimestamp(int(t), dt.timezone.utc).month - 1) // 3 + 1}" for t in res["days"]])
    for k in sorted(set(q.tolist())):
        m = q == k
        out[k] = dict(n_days=int(m.sum()), net=float(res["pnl"][m].sum()), sharpe=lp.sharpe(res["ret"][m]), pf=lp.pf(res["pnl"][m]))
    return out


# --------------------------------------------------------------------------- bug harness (synthetic)
def bug_harness() -> dict:
    out = {}
    # two-segment CPMM: continuous at the cell edge, monotone, and equals the plain CPMM inside the cell
    lg = dict(s=np.array([2.0e4 * 1.0002]), L=np.array([2.0e19]), tick=np.array([198004]), side=0, r=0.9995, spacing=10)
    cap = float(cyc.leg_input_cap(lg, "cell")[0])
    o_in = float(leg_out(lg, cap * 0.999999, 1.0)[0]); o_edge = float(leg_out(lg, cap, 1.0)[0]); o_out = float(leg_out(lg, cap * 1.000001, 1.0)[0])
    a, ap = cyc.leg_reserves(lg["s"], lg["L"], 0)
    plain = float((ap * 0.9995 * cap * 0.5 / (a + 0.9995 * cap * 0.5))[0])
    out["two_segment_continuous_rel"] = float(max(abs(o_in / o_edge - 1), abs(o_out / o_edge - 1)))
    out["two_segment_equals_cpmm_inside_rel"] = float(abs(leg_out(lg, cap * 0.5, 1.0)[0] / plain - 1))
    xs = np.linspace(0, cap * 3, 50); os_ = leg_out(lg, xs, 0.5)
    out["two_segment_monotone"] = bool(np.all(np.diff(os_) >= 0))
    out["rho_half_gives_less_beyond_edge"] = bool(leg_out(lg, cap * 2, 0.5)[0] < leg_out(lg, cap * 2, 1.0)[0] and leg_out(lg, cap * 2, 0.5)[0] > o_edge)
    # inverse: input for a target output round-trips (inside and beyond the cell)
    for tgt_mult, key in ((0.5, "inverse_roundtrip_inside_rel"), (1.8, "inverse_roundtrip_beyond_rel")):
        tgt = leg_out(lg, cap * tgt_mult, 0.7)
        x = leg_in_for_out(lg, tgt, 0.7)
        out[key] = float(abs(x[0] / (cap * tgt_mult) - 1))
    # landing times: strictly after the signal, on the chain's own grid
    t = np.array([1_700_000_000, 1_700_000_007, 1_700_000_011])
    out["land_mainnet_mod12"] = [int(x % 12) for x in land_time("mainnet", t, 1)]; out["land_mainnet_gt_t"] = bool((land_time("mainnet", t, 1) > t).all())
    out["land_base_parity_ok"] = bool(((land_time("base", t, 1) - CHAINS["base"]["ts_formula"][0]) % 2 == 0).all()); out["land_base_gt_t"] = bool((land_time("base", t, 1) > t).all())
    out["land_arbitrum_lag_s"] = [int(x) for x in land_time("arbitrum", t, 1) - t]
    out["land_lat2_later_than_lat1"] = bool((land_time("mainnet", t, 2) > land_time("mainnet", t, 1)).all() and (land_time("base", t, 2) > land_time("base", t, 1)).all())
    # state index: all swaps with ts <= t are included (same-block swaps), none after
    A = dict(ts=np.array([10, 10, 12, 14, 14, 20]))
    out["state_idx_semantics"] = [int(x) for x in state_idx(A, np.array([9, 10, 11, 14, 19, 20, 25]))]   # expect [-1, 1, 1, 4, 4, 5, 5]
    # price decode: both token orders give the same USDC/WETH for the same economic price
    # USDC token0: raw P = WETH_raw/USDC_raw = (1/2500) * 1e18/1e6 = 1e12/2500;  WETH token0: raw P = USDC_raw/WETH_raw = 2500 * 1e6/1e18
    p_usdc0 = price_from_sqrtp(math.sqrt(1e12 / 2500.0), True); p_weth0 = price_from_sqrtp(math.sqrt(2500.0 / 1e12), False)
    out["price_decode_token_order_rel"] = float(abs(p_usdc0 / p_weth0 - 1)); out["price_decode_value"] = float(p_usdc0)
    # Wang log-excess: cheaper venue must be the buy venue in the profitable direction, whatever each pool's token order
    sA = math.sqrt(1e12 / 2500.0); sB = math.sqrt(2510.0 / 1e12)       # A: USDC token0 at 2500 (cheap); B: WETH token0 at 2510 (rich)
    exc = 2 * math.log(0.9995) + 2 * math.log(sA) + 2 * math.log(sB)   # buy on A (side 0 = USDC in -> +2 ln s), sell on B (side 0 = WETH in -> +2 ln s)
    out["log_excess_cheap_to_rich_positive"] = bool(exc > 0); out["log_excess_value"] = float(exc); out["log_excess_expected"] = float(math.log(2510 / 2500) + 2 * math.log(0.9995))
    out["log_excess_matches_expected_rel"] = float(abs(exc / out["log_excess_expected"] - 1))
    exc_rev = 2 * math.log(0.9995) - 2 * math.log(sB) - 2 * math.log(sA)   # the reverse cycle (buy on B side 1, sell on A side 1) must be unprofitable
    out["log_excess_reverse_negative"] = bool(exc_rev < 0)
    return out


# --------------------------------------------------------------------------- reporting helpers
def fmt_years(by: dict) -> str:
    return "\n".join(f"    {y}: n={v['n_days']:3d} sampled days  net {v['net']:>+11,.2f} ({v['ret_pct']:+7.3f}%)  Sharpe {v['sharpe']:+5.2f}  PF {v['pf']:6.3f}" for y, v in by.items())


def fmt_quarters(bq: dict) -> str:
    return "  ".join(f"{k}:{v['net']:+,.0f}" for k, v in bq.items())


def strip_private(d):
    return cyc.strip_private(d)


# --------------------------------------------------------------------------- run
def run_all() -> None:
    t_start = time.time()
    cfg = load_cfg(); BR = load_bridge()
    log(f"=== Non-atomic cross-rollup DEX price-gap arbitrage -- full-rigor test  {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M}Z ===")
    log("[PRE-REGISTRATION] " + json.dumps(dict(sample_start=SAMPLE_START.isoformat(), stride_days=STRIDE_DAYS, warmup_s=WARMUP_S, inv_usdc=INV_USDC, inv_weth_usd=INV_WETH_USD, band=BAND,
                                                transit_lock_s=TRANSIT_LOCK_S, lat_floor_s=LAT_FLOOR_S, guard_frac=GUARD_FRAC, cost_scenarios=COST_SCENARIOS, gate=GATE_SCENARIO,
                                                primary_arm="portfolio of all 6 venue pairs", boot_L_sampled_days=10, boot_B=BOOT_B, perp_taker=BINANCE_PERP_TAKER,
                                                in_episode_evaluation="every event, first P>0 fires, one trade per episode", one_leg_policy="hedge residual delta on the Binance perp at fill mid (2x taker)")))
    log("[BUG HARNESS] " + json.dumps(bug_harness()))
    log("[bridge] Across suggested-fees quoted " + BR["quoted_utc"] + ": " + ", ".join(f"{k} {v['fee_pct']*100:.4f}%/{v['fill_sec']}s" for k, v in BR["routes"].items() if "fee_pct" in v))
    # ---- data
    M = lp.load_pool("USDC_WETH_005")
    days_all = sampled_days()
    days = [d for d in days_all if all((DATA / ch / f"day_{day_tag(d)}.npz").exists() for ch in L2S)]
    log(f"[data] pre-registered sampled days {len(days_all)} ({day_tag(days_all[0])}..{day_tag(days_all[-1])}); on disk for all 3 L2s: {len(days)}; missing: {len(days_all) - len(days)}")
    DAYS = DayStore(days, cfg, M)
    usable = {v: 0 for v in VENUES}
    recon = {v: [] for v in VENUES}
    for d in days:
        V = DAYS[d]
        for v in VENUES:
            A = V[v]
            if A is not None:
                usable[v] += 1
                # bug-class v (decimals / fee convention): constant-L reconstruction of each swap's input must miss the real input by exactly the fee tier
                if v != "mainnet":
                    z = np.load(DATA / v / f"day_{day_tag(d)}.npz"); K = cfg["chains"][v]
                    sp, L, a0, a1, tk = z["sqrtp"], z["liq"], z["amount0"], z["amount1"], z["tick"]
                    if len(sp) > 10:
                        r1 = L[1:] * (sp[1:] - sp[:-1]) / 10 ** K["d1"]; r0 = L[1:] * (1 / sp[1:] - 1 / sp[:-1]) / 10 ** K["d0"]
                        with np.errstate(all="ignore"):
                            rel = np.where(a1[1:] > 0, np.abs(r1 / a1[1:] - 1), np.abs(r0 / a0[1:] - 1))
                        cross = np.floor_divide(tk, 10)[1:] != np.floor_divide(tk, 10)[:-1]
                        ok = np.isfinite(rel) & ~cross
                        if ok.sum() > 10:
                            recon[v].append(float(np.median(rel[ok])))
    log(f"[data] venue-days usable (has an own swap before 00:00): {usable}")
    for v in L2S:
        med = float(np.median(recon[v])) if recon[v] else float("nan")
        log(f"[bug-class v] {v}: fee-convention reconstruction median rel err over {len(recon[v])} days = {med:.6e} (fee 5.0e-4) -> {'OK' if abs(med - 5e-4) < 1e-6 else 'FAIL'}")
        assert abs(med - 5e-4) < 1e-6, f"fee convention / decimals check failed for {v}"
    # cross-venue price agreement (bug-class v, token order): median |gap| between venues at 00:00 of every sampled day
    gaps = []
    for d in days:
        V = DAYS[d]
        px = [float(V[v]["price"][state_idx(V[v], np.array([d]))[0]]) for v in VENUES if V.get(v) is not None]
        if len(px) >= 2:
            gaps.append(max(px) / min(px) - 1)
    log(f"[bug-class v] cross-venue max/min price at 00:00 over {len(gaps)} days: median {np.median(gaps)*1e4:.1f} bp, p95 {np.percentile(gaps, 95)*1e4:.1f} bp, max {max(gaps)*1e4:.1f} bp")
    assert np.median(gaps) < 0.01, "venues disagree by > 1% on a typical day: token-order / decimals bug"
    # per-venue state staleness and in-cell virtual reserve at 00:00 (a thin / stale pool shows a large but untradeable 'gap'), by year
    for v in VENUES:
        rows = {}
        for d in days:
            A = DAYS[d].get(v)
            if A is None:
                continue
            j = int(state_idx(A, np.array([d]))[0]); y = lp.yr_of(d)
            # virtual token1 reserve L*sqrtP in USD: token1 = WETH (usdc0) -> raw/1e18 * price; token1 = USDC (weth0) -> raw/1e6
            usd_liq = float(A["liq"][j] * A["sqrtp"][j] * (A["price"][j] / 1e18 if A["usdc0"] else 1e-6))
            rows.setdefault(y, []).append((d - int(A["ts"][j]), usd_liq, len(A["ts"]), empirical_rho(A)))
        log(f"  [state @00:00] {v:9s} " + "; ".join(f"{y}: staleness median {np.median([r[0] for r in rr]):.0f} s p90 {np.percentile([r[0] for r in rr], 90):.0f} s, virtual reserve median ${np.median([r[1] for r in rr]):,.0f}, "
                                                  f"swaps/day median {np.median([r[2] for r in rr]):,.0f}, rho median {np.median([r[3] for r in rr]):.2f}" for y, rr in sorted(rows.items())))
    gm = GasModel(cfg)
    log(f"[gas] L2 receipts on disk: " + ", ".join(f"{ch} {len(gm.rec[ch])}" for ch in L2S) + f"; mainnet feeHistory samples {len(gm.fh['ts'])}")
    for ch in L2S:
        R = gm.rec[ch]
        log(f"  {ch}: pure gas (gasUsed*baseFee+l1Fee) median {np.median(R[:,1])/1e18*1e6:.1f} uETH p75 {np.percentile(R[:,1],75)/1e18*1e6:.1f} uETH; priority (gasUsed*tip) median {np.median(R[:,2])/1e18*1e6:.2f} uETH p75 {np.percentile(R[:,2],75)/1e18*1e6:.2f} uETH")
    aave = lp.load_aave_daily(); fund = load_funding()
    results = dict(run_utc=dt.datetime.now(dt.timezone.utc).isoformat(), n_days=len(days), days=[day_tag(d) for d in days], usable=usable, scenarios={}, sensitivities={}, per_pair={})
    # ---- scenarios (portfolio, primary arm)
    R = {}
    for sc_name in COST_SCENARIOS:
        R[sc_name] = run_scenario(days, DAYS, sc_name, gm, BR, aave, fund)
        S = R[sc_name]; c = S["counts"]; g = S["gate"]; f = S["fluke"]
        log(f"\n[{sc_name:11s}] entries {c['n_entries']:6d} submitted {c['n_submit']:6d} both-fill {c['n_both']:6d} one-leg {c['n_one']:5d} both-revert {c['n_revert']:5d} rebalances {c['n_rebal']:4d} | "
            f"gross(signal, submitted+not) ${S['gross_sig']:,.2f} gross(both-fill) ${S['gross_fill']:,.2f} gas+prio ${S['gas']:,.2f} | trade net ${S['trade_net']:+,.2f} bridge ${S['rebal']:,.2f} "
            f"carry USDC ${S['carry_usdc']:,.2f} funding-cost ${S['carry_fund']:,.2f} | NET ${S['net']:+,.2f} on capital ${S['capital']:,.0f}")
        tag = "" if S["gradeable"] else " [NOT gradeable, diagnostic]"
        log("    " + lp.fmt_gate(g, f"portfolio {sc_name} full{tag}"))
        log("    " + lp.fmt_gate(f, f"portfolio {sc_name} fluke (ex {f.get('excluded_year')}){tag}"))
        log(fmt_years(S["by_year"]))
        log("    quarters: " + fmt_quarters(S["by_quarter"]))
        if S["diag"].get("episode_s"):
            e = np.array(S["diag"]["episode_s"]); ag = np.concatenate(S["diag"]["abs_gap_bp"])
            log(f"    episode persistence (s): median {np.median(e):.0f} p90 {np.percentile(e, 90):.0f} share <= 30 s {np.mean(e <= 30)*100:.0f}%; |gap| over all events: median {np.median(ag):.1f} bp p90 {np.percentile(ag, 90):.1f} bp p99 {np.percentile(ag, 99):.1f} bp; "
                f"locked-out entries {S['diag'].get('locked_out', 0)}, no-inventory entries {S['diag'].get('no_inventory', 0)}")
        results["scenarios"][sc_name] = strip_private({k: v for k, v in S.items() if k not in ("res", "per_pair", "diag")})
        results["scenarios"][sc_name]["per_pair_net"] = {k: float(v.sum()) for k, v in S["per_pair"].items()}
    nets = [R[s]["net"] for s in ("ZERO_COST", "OPTIMISTIC", "TYPICAL", "PESSIMISTIC")]
    mono = all(nets[i] >= nets[i + 1] - 1e-6 for i in range(3))
    log(f"\n[bug-class iii] cost monotonicity on each scenario's OWN submitted set ZERO_COST >= OPTIMISTIC >= TYPICAL >= PESSIMISTIC: {[round(x, 2) for x in nets]} -> {'OK' if mono else 'NOT monotone'}"
        " (not guaranteed in a NON-ATOMIC model: cheaper costs submit more marginal trades that can then be one-legged)")
    # the guaranteed check: same submitted set (decided with TYPICAL costs), same latency / transit lock / bridge multiplier / rho, no carry --
    # ONLY the charged gas+priority level and the revert tax differ, so the trade net must be monotone in the cost level
    fixed = {}
    for s in ("ZERO_COST", "OPTIMISTIC", "TYPICAL", "PESSIMISTIC"):
        fixed[s] = run_scenario(days, DAYS, s, gm, BR, aave, fund, dict(decide_sc="TYPICAL", latency=1, carry=False, lock_s=TRANSIT_LOCK_S["TYPICAL"], bridge_mult=1.0, rho_mult=1.0,
                                                                         revert_frac=COST_SCENARIOS[s]["revert_frac"]))["trade_net"]
    fnets = [fixed[s] for s in ("ZERO_COST", "OPTIMISTIC", "TYPICAL", "PESSIMISTIC")]
    fmono = all(fnets[i] >= fnets[i + 1] - 1e-6 for i in range(3))
    log(f"[bug-class iii] cost monotonicity on the SAME (TYPICAL-decided) trade set, same latency/lock/bridge/rho, trade net only: {[round(x, 2) for x in fnets]} -> {'OK' if fmono else 'VIOLATED'}")
    assert fmono, "cost monotonicity violated on a fixed trade set: a cost sign error"
    assert all(R[s]["carry_fund"] >= 0 and R[s]["carry_usdc"] >= 0 and R[s]["rebal"] >= 0 for s in R), "a carry / bridge cost came out negative (sign error)"
    # ---- fill diagnostics (TYPICAL): why do legs revert?  shortfall of each leg vs the guard tolerance, by outcome and by direction
    D = R[GATE_SCENARIO]["diag"]
    if D.get("fail_code"):
        fc = np.concatenate(D["fail_code"]); s1 = np.concatenate(D["short1_bp"]); s2 = np.concatenate(D["short2_bp"]); tl = np.concatenate(D["tol_bp"])
        gs = np.concatenate(D["gap_sub_bp"]); gr = np.concatenate(D["gross_sub"]); sz = np.concatenate(D["size_sub"]); pd_ = np.concatenate(D["pair_dir"])
        log(f"\n[fill diagnostics, {GATE_SCENARIO}] submitted {len(fc)}: outcome both-fill {np.mean(fc == 0)*100:.1f}%  buy-leg-only {np.mean(fc == 2)*100:.1f}%  sell-leg-only {np.mean(fc == 1)*100:.1f}%  both-revert {np.mean(fc == 3)*100:.1f}%")
        log(f"    signal |gap| median {np.median(gs):.1f} bp (p10 {np.percentile(gs, 10):.1f}, p90 {np.percentile(gs, 90):.1f}); guard tol median {np.median(tl):.1f} bp; size median ${np.median(sz):,.0f} p90 ${np.percentile(sz, 90):,.0f}; signal gross median ${np.median(gr):.2f} p90 ${np.percentile(gr, 90):.2f}")
        log(f"    buy-leg realised/expected -1: median {np.median(s1):+.1f} bp p10 {np.percentile(s1, 10):+.1f} p90 {np.percentile(s1, 90):+.1f} | sell-leg: median {np.median(s2):+.1f} bp p10 {np.percentile(s2, 10):+.1f} p90 {np.percentile(s2, 90):+.1f}")
        for k in sorted(set(pd_.tolist())):
            m = pd_ == k
            log(f"    {k:22s} n={m.sum():5d} both {np.mean(fc[m] == 0)*100:5.1f}% buy-only {np.mean(fc[m] == 2)*100:5.1f}% sell-only {np.mean(fc[m] == 1)*100:5.1f}% | buy-leg short median {np.median(s1[m]):+6.1f} bp  sell-leg short median {np.median(s2[m]):+6.1f} bp | |gap| med {np.median(gs[m]):.1f} bp tol med {np.median(tl[m]):.1f} bp")
        for k, v in D.get("net_by_outcome", {}).items():
            v = np.array(v); log(f"    net by outcome {k:12s}: n={len(v):5d} total ${v.sum():+,.2f} median ${np.median(v):+.2f} mean ${v.mean():+.2f}")
        results["fill_diagnostics"] = dict(n=int(len(fc)), share_both=float(np.mean(fc == 0)), share_buy_only=float(np.mean(fc == 2)), share_sell_only=float(np.mean(fc == 1)), share_both_revert=float(np.mean(fc == 3)),
                                           gap_bp_median=float(np.median(gs)), tol_bp_median=float(np.median(tl)), size_usd_median=float(np.median(sz)), gross_sig_median=float(np.median(gr)),
                                           buy_short_bp_median=float(np.median(s1)), sell_short_bp_median=float(np.median(s2)),
                                           net_by_outcome={k: dict(n=len(v), total=float(np.sum(v)), median=float(np.median(v))) for k, v in D.get("net_by_outcome", {}).items()})
    # ---- per-pair (TYPICAL) and sub-portfolios
    T = R[GATE_SCENARIO]
    log(f"\n[per pair, {GATE_SCENARIO}] daily net summed over sampled days:")
    for k, v in T["per_pair"].items():
        gk = lp.gate(v / (2 * (INV_USDC + INV_WETH_USD)), v, L=10)
        log("    " + lp.fmt_gate(gk, f"pair {k}") + f"  net ${v.sum():+,.2f}")
        results["per_pair"][k] = strip_private(gk)
    for label, prs in (("L2-only (3 pairs)", [p for p in PAIRS if "mainnet" not in p]), ("mainnet-involving (3 pairs)", [p for p in PAIRS if "mainnet" in p])):
        S = run_scenario(days, DAYS, GATE_SCENARIO, gm, BR, aave, fund, dict(pairs=prs))
        log("    " + lp.fmt_gate(S["gate"], f"{label}") + f"  net ${S['net']:+,.2f} (trade {S['trade_net']:+,.2f} bridge {S['rebal']:,.2f} carry {S['carry_usdc'] + S['carry_fund']:,.2f})")
        results["sensitivities"][label] = strip_private({k: v for k, v in S.items() if k not in ("res", "per_pair", "diag")})
    # ---- sensitivities (TYPICAL)
    log(f"\n[sensitivities, {GATE_SCENARIO}]")
    for label, o in [("no inventory carry at all", dict(carry=False)),
                     ("bootstrap block L = 30 sampled days", dict(L=30)),
                     ("signal size may extend one spacing (constant-L assumption)", dict(cap_mode="spacing")),
                     ("revert tax 0", dict(revert_frac=0.0)), ("revert tax 100%", dict(revert_frac=1.0)),
                     ("latency 2 blocks", dict(latency=2)),
                     ("evaluate P only at each episode's FIRST event (weaker reading of rule 5)", dict(first_event_only=True)),
                     ("one-legged fills unwound on the OTHER DEX one latency later (instead of perp-hedged at mid)", dict(one_leg_policy="dex_unwind")),
                     ("NO min-out guard (both legs always fill at the landing-block state)", dict(guard_frac=float("inf"))),
                     ("guard tolerance = full |gap|", dict(guard_frac=1.0)),
                     ("size = 50% of the optimum (margin inside the gap)", dict(size_frac=0.5)),
                     ("size = 25% of the optimum", dict(size_frac=0.25)),
                     ("size 50% AND no guard", dict(size_frac=0.5, guard_frac=float("inf"))),
                     ("require P > USD 5 per trade (post-hoc threshold, not the rule)", dict(min_p=5.0)),
                     ("require P > USD 25 per trade (post-hoc threshold, not the rule)", dict(min_p=25.0)),
                     ("require P > USD 25 AND no guard", dict(min_p=25.0, guard_frac=float("inf"))),
                     ("PLACEBO same-block fill (latency 0, NOT gradeable)", dict(placebo_same_block=True)),
                     ("DIAGNOSTIC first-in-landing-block fill (win every ordering race, NOT gradeable)", dict(front_of_block=True)),
                     ("DIAGNOSTIC first-in-landing-block + PESSIMISTIC p75 priority bid", dict(front_of_block=True, prio_override=75)),
                     ("PLACEBO wrong direction (trade against the gap)", dict(placebo_wrong_direction=True))]:
        S = run_scenario(days, DAYS, GATE_SCENARIO, gm, BR, aave, fund, o)
        g = S["gate"]; f = S["fluke"]; c = S["counts"]
        log(f"  {label:62s} submitted {c['n_submit']:6d} both-fill {c['n_both']:6d} one-leg {c['n_one']:5d} NET ${S['net']:>+11,.2f}  Sharpe {g['sharpe_point']:+.2f} [{g['sharpe_lo']:+.2f},{g['sharpe_hi']:+.2f}] "
            f"PF {g['pf_point']:.3f} [{g['pf_lo']:.3f},{g['pf_hi']:.3f}] {'PASS' if g['clears'] else 'FAIL'} | fluke ex{f.get('excluded_year')} {'PASS' if f['clears'] else 'FAIL'}")
        results["sensitivities"][label] = strip_private({k: v for k, v in S.items() if k not in ("res", "per_pair", "diag")})
    # ---- assumption-free upper bound: ZERO_COST + same-block fill + no carry = every signal-state gross captured in full
    UB = run_scenario(days, DAYS, "ZERO_COST", gm, BR, aave, fund, dict(placebo_same_block=True, carry=False))
    log(f"\n[UPPER BOUND, assumption-free: zero cost, same-block fill, strict in-cell size, no carry] NET ${UB['net']:+,.2f} over {len(days)} sampled days "
        f"(${UB['net'] / max(len(days), 1):,.2f} per sampled day on ${UB['capital']:,.0f} capital = {UB['net'] / max(len(days), 1) / UB['capital'] * 365 * 100:+.2f}% p.a.); "
        + lp.fmt_gate(UB["gate"], "upper bound"))
    results["upper_bound"] = strip_private({k: v for k, v in UB.items() if k not in ("res", "per_pair", "diag", "ceiling")})
    # the GROSS CEILING: every episode entry executed at its SIGNAL state on both legs, zero cost, instantaneous, strict in-cell size --
    # the sum of non-negative terms, so it cannot fail a gate; it is the amount that execution + costs must be measured against
    ce = T["ceiling"]; cap_ = T["capital"]
    ce_ann = ce.sum() / max(len(days), 1) / cap_ * 365 * 100
    log(f"[GROSS CEILING, signal-state execution, zero cost] ${ce.sum():,.2f} over {len(days)} sampled days = {ce_ann:+.2f}% p.a. on ${cap_:,.0f}; "
        f"of it: gas+priority {T['gas'] / max(ce.sum(), 1e-9) * 100:.0f}%, bridge {T['rebal'] / max(ce.sum(), 1e-9) * 100:.0f}%, carry {(T['carry_usdc'] + T['carry_fund']) / max(ce.sum(), 1e-9) * 100:.0f}%, "
        f"realised both-fill gross {T['gross_fill'] / max(ce.sum(), 1e-9) * 100:.0f}% -> the rest is lost to latency >= 1 block (gap gone / one-legged fills)")
    by_ce = {}
    for y in sorted(set(lp.yr_of(int(d)) for d in days)):
        m = np.array([lp.yr_of(int(d)) == y for d in days]); by_ce[y] = float(ce[m].sum() / max(m.sum(), 1) / cap_ * 365 * 100)
    log("    ceiling by year (% p.a.): " + ", ".join(f"{y}: {v:+.2f}%" for y, v in by_ce.items()))
    results["gross_ceiling"] = dict(total=float(ce.sum()), ann_pct=float(ce_ann), by_year_ann_pct=by_ce)
    # ---- bug-class i (causality) assertion summary: every leg lands strictly after its signal (asserted inside run_pair_day for lat >= 1)
    log("[bug-class i] every leg landing time > signal time asserted inside the engine for all gradeable scenarios (latency >= 1); gas percentiles use only receipts with ts <= t; "
        "feeHistory uses the last sample <= t; pool states use only swaps with ts <= t")
    # ---- daily series to CSV
    res = T["res"]
    with open(RES / f"daily_portfolio_{GATE_SCENARIO}.csv", "w") as f:
        f.write("day_utc,pnl_usd,ret\n")
        for d, p, r in zip(res["days"], res["pnl"], res["ret"]):
            f.write(f"{dt.datetime.fromtimestamp(int(d), dt.timezone.utc):%Y-%m-%d},{p:.4f},{r:.8f}\n")
    v = dict(clears_full=bool(T["gate"]["clears"]), clears_fluke=bool(T["fluke"]["clears"]), CONFIRMED=bool(T["gate"]["clears"] and T["fluke"]["clears"]),
             pessimistic_clears=bool(R["PESSIMISTIC"]["gate"]["clears"] and R["PESSIMISTIC"]["fluke"]["clears"]), upper_bound_positive=bool(UB["net"] > 0), upper_bound_clears=bool(UB["gate"]["clears"]))
    results["verdict"] = v
    log(f"\nVERDICT: TYPICAL full {'PASS' if v['clears_full'] else 'FAIL'}, fluke {'PASS' if v['clears_fluke'] else 'FAIL'} -> {'CONFIRMED-eligible' if v['CONFIRMED'] else 'NOT confirmed'}; "
        f"PESSIMISTIC {'PASS' if v['pessimistic_clears'] else 'FAIL'}; assumption-free upper bound {'positive' if v['upper_bound_positive'] else 'NON-POSITIVE'} and {'clears' if v['upper_bound_clears'] else 'does NOT clear'} the gate")
    log(f"[done] {time.time() - t_start:.0f} s")
    (RES / "results.json").write_text(json.dumps(strip_private(results), indent=1))
    (RES / "run.log").write_text("\n".join(_log_lines))



def run_extra_sens(spec: str) -> None:
    """Extra TYPICAL sensitivities on the full sample without re-running everything (same data path as run_all)."""
    def parse(v: str):
        if v.lower() in ("true", "false"):
            return v.lower() == "true"
        if v.lower() == "inf":
            return float("inf")
        try:
            return float(v)
        except ValueError:
            return v
    cfg = load_cfg(); BR = load_bridge(); M = lp.load_pool("USDC_WETH_005")
    days = [d for d in sampled_days() if all((DATA / ch / f"day_{day_tag(d)}.npz").exists() for ch in L2S)]
    DAYS = DayStore(days, cfg, M); gm = GasModel(cfg); aave = lp.load_aave_daily(); fund = load_funding()
    out_path = RES / "results_sens_extra.json"
    out = json.loads(out_path.read_text()) if out_path.exists() else {}
    log(f"[extra sens] {len(days)} sampled days")
    for item in spec.split(";"):
        label, _, kv = item.partition(":")
        o = {k: parse(v) for k, v in (x.split("=") for x in kv.split(",") if x)}
        S = run_scenario(days, DAYS, GATE_SCENARIO, gm, BR, aave, fund, o)
        g = S["gate"]; f = S["fluke"]; c = S["counts"]
        log(f"  {label:62s} {o} submitted {c['n_submit']:6d} both-fill {c['n_both']:6d} one-leg {c['n_one']:5d} NET ${S['net']:>+11,.2f}  Sharpe {g['sharpe_point']:+.2f} [{g['sharpe_lo']:+.2f},{g['sharpe_hi']:+.2f}] "
            f"PF {g['pf_point']:.3f} [{g['pf_lo']:.3f},{g['pf_hi']:.3f}] {'PASS' if g['clears'] else 'FAIL'} | fluke ex{f.get('excluded_year')} {'PASS' if f['clears'] else 'FAIL'} | by-year net " + " ".join(f"{y}:{v['net']:+,.0f}" for y, v in S["by_year"].items()))
        out[label] = strip_private({k: v for k, v in S.items() if k not in ("res", "per_pair", "diag", "ceiling")}); out[label]["opts"] = {k: (str(v) if isinstance(v, float) and math.isinf(v) else v) for k, v in o.items()}
        out_path.write_text(json.dumps(out, indent=1))
    (RES / "run_sens_extra.log").open("a").write(chr(10).join(_log_lines) + chr(10))


# =========================================================================== main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--quote-bridges", action="store_true")
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--chains", default=",".join(L2S))
    ap.add_argument("--days", default=None, help="comma-separated YYYYMMDD subset (test); default = all pre-registered sampled days")
    ap.add_argument("--reverse", action="store_true", help="fetch the sampled days from the last backwards (a second worker meets the first in the middle)")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--sens", default=None, help='extra TYPICAL sensitivities: "label:key=val,key=val;label2:key=val" (val: float | inf | true/false | text)')
    args = ap.parse_args()
    if args.sens:
        run_extra_sens(args.sens)
        return
    if args.probe:
        probe()
    if args.quote_bridges:
        quote_bridges()
    if args.fetch:
        days = None
        if args.days:
            days = [int(dt.datetime.strptime(x, "%Y%m%d").replace(tzinfo=dt.timezone.utc).timestamp()) for x in args.days.split(",")]
        if args.reverse:
            days = list(reversed(days or sampled_days()))
        fetch([c for c in args.chains.split(",") if c], days)
    if args.run:
        from_engine = globals().get("run_all")
        if from_engine is None:
            raise SystemExit("engine not yet present")
        from_engine()
    (RES / "fetch.log").open("a").write("\n".join(_log_lines) + "\n")


if __name__ == "__main__":
    main()
