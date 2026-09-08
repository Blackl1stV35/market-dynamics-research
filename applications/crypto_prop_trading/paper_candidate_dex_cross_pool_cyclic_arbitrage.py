"""Cross-Pool / Cross-Fee-Tier Cyclic Arbitrage on Uniswap v3 (Ethereum mainnet) -- full-rigor test.

CANDIDATE
---------
Angle:      DEX-internal triangular / cross-pool arbitrage.  Atomic, zero-inventory, no directional
            exposure: one multi-hop transaction closes a price loop across two (or three) Uniswap v3
            pools whenever the round-trip gap exceeds the summed pool fees plus gas.
Sources:    PRIMARY  Wang, Chen, Wu, Zhou, Deng, Wattenhofer, "Cyclic Arbitrage in Decentralized
            Exchanges", arXiv:2105.02784 (WWW 2022): Theorem 1 profitability condition and the
            closed-form optimal input via the equivalent (composed) constant-product pool (Sec. 4).
            CROSS-CHECK  Zhang, Yan, Lin, Kraner, Tessone, arXiv:2406.16573: log-weight negative-cycle
            formulation, bisection sizing on the marginal condition d(out)/d(in) = 1.
            CAPTURE CONTROL ONLY  Qin, Zhou, Gervais, arXiv:2101.05511 (IEEE S&P 2022): heuristic
            detector for already-executed atomic arbitrage (same block, near log indices, opposite
            direction swaps in the two pools).

RULE (pre-registered by the candidate brief; deviations disclosed inline)
------------------------------------------------------------------------
STATE   per pool, the post-swap record (block, logIndex, sqrtP, L, tick) of every Swap event on disk.
        Pool state at block b := state after the last swap with block <= b.  P_k = 10^(d1-d0)/sqrtP_k^2.
SIGNAL  (Wang Thm 1) cycle profitable iff prod_k (1-f_k) * (marginal rate_k) > 1, evaluated as the
        Zhang et al. log-weight sum  sum_k [ln(1-f_k) +/- 2 ln sqrtP_k] > 0 (decimals cancel around any
        closed cycle).  Two-pool same-pair case: P_dear/P_cheap > 1/((1-f_A)(1-f_B)) = 1.003515 for
        5 bp vs 30 bp.  Three-pool triangle: the same product with three (1-f_k) terms.
SIZE    (Wang Sec. 4) each v3 pool's active range -> local CPMM virtual reserves x = L/sqrtP, y = L*sqrtP
        (raw units); the legs are composed into one equivalent pool (A, A') carrying the first leg's
        fee R:  A <- a_k A/(a_k + r_k A'),  A' <- r_k a_k' A'/(a_k + r_k A');  delta* = (sqrt(R A A') - A)/R.
        Every delta* is cross-checked against a bisection on d(out)/d(in) = 1 (Zhang et al.),
        tolerance 1e-6 relative, and the composed output against a direct leg-by-leg evaluation.
SIZE CAP (validity constraint, not in the paper) the input is capped so the implied price move in
        every leg is <= one tick spacing of that pool (10 / 60 / 1 ticks = 0.10% / 0.60% / 0.01%),
        so the constant-active-liquidity assumption holds; ALSO capped at the USD 100,000 capital
        base.  Binding rates and truncated gross profit are reported.  A stricter "stay inside the
        current tick-spacing cell" cap (the only cap needing NO assumption about which ticks are
        initialised) is run as a sensitivity.
EXECUTION / CAUSALITY  a signal computed from states at blocks <= b is executed at the earliest block
        strictly > b (b+1; b+2 under PESSIMISTIC); the realised fill is priced off the pool states at
        that later block (after every swap that landed in it -- we are last in the block), with the
        size re-optimised on-chain at the fill state (an atomic contract reads live reserves and
        reverts when unprofitable).  No same-block execution ever (asserted).
        ONE TRADE PER EPISODE: after a fill, no new entry until the signal has first fallen back below
        the fee floor (the historical record cannot contain our own trade's price impact, so re-firing
        on the same persistent gap would double count).  "Refresh" re-entry (both pools swapped since
        the fill) is reported as a sensitivity.
COST    net = cycle output - cycle input - gas;  gas_usd = units * (baseFee + priorityFee) * P_ETH.
        units = n_legs * pool_swap_tx(percentile, epoch) + ROUTER_OVERHEAD (data/uniswap_v3_lp/
        gas_units_measured.json, real receipts at 6 epochs); baseFee / reward percentiles interpolated
        from data/uniswap_v3_lp/fee_history_6h.json (real eth_feeHistory, 6-hourly, full span;
        pre-London base = 0 and the reward percentiles are real gasPrice percentiles).
        OPTIMISTIC   p25 units, r25 priority, no failed-attempt tax (private bundle), latency 1
        TYPICAL      median units, r50 priority, failed attempts (signal gone at the fill block) pay
                     50% of a full tx's gas (revert after the first leg's quote), latency 1  <- GATE
        PESSIMISTIC  p75 units, r75 priority, failed attempts pay the FULL tx gas, latency 2
        ZERO_COST    diagnostic only
        A trade is submitted only when the SIGNAL-block estimate of net > 0 under the scenario run.
P&L     capital base USD 100,000 (same as the LP test); DAILY series = sum of that day's net / capital.

RIGOR GATE (identical to the sibling FX project's)
-------------------------------------------------
1 strictly causal; 2 full real span 2021-05-05 .. 2026-09-08, real costs, no cost-free headline;
3 OOS by CALENDAR YEAR 2021..2026; 4 95% moving-block bootstrap (L = 30 d, B = 5000) on annualised
Sharpe and daily profit factor, CONFIRMED-eligible only if Sharpe CI low > 0 AND PF CI low > 1;
5 fluke: drop the best calendar year, gate 4 must still hold; 6 explicit bug-class checks
(see the [BUG-CLASS CHECKS] section of the log).

CODE REUSE (explicit)
---------------------
REUSED VERBATIM by import from paper_candidate_concentrated_liquidity_optimal_range_lp.py (same dir):
  the resumable verified eth_getLogs puller (fetch_pool / fetch_chunk / get_logs / decode_logs /
  consolidate, HARD 20,000-block chunk cap, split-half key-set verification, dual RPC endpoints),
  POOLS / TOKENS / SWAP_TOPIC, verify_pool_live() (bug-class 5: every NEW pool address below was first
  resolved live from the v3 factory getPool() and is re-verified against token0/token1/fee/tickSpacing
  before any fetch), load_pool(), load_fee_history(), GAS_EPOCHS, and the statistics block
  (sharpe / pf / block_bootstrap / gate / fmt_gate / by_year / fmt_years / fluke) so the numbers are
  directly comparable to the LP test.  NOT reused: problem7_statarb_*/cost_model.py (CEX fee models).
BUILT FRESH: cycle detector, v3 virtual-reserve composition, delta* sizer + bisection cross-check,
  tick-spacing / cell size caps, gas + priority-fee interpolator, episode logic, capture-rate control,
  the whole P&L engine and the bug harness.

Run (order used on 2026-09-08; outputs in results_dex_cyclic_arb/):
  python paper_candidate_dex_cross_pool_cyclic_arbitrage.py --fetch USDT_WETH_005,USDT_WETH_030,WBTC_USDC_030 --workers 3 --head 25929241
  python paper_candidate_dex_cross_pool_cyclic_arbitrage.py --run [--arms primary,triangle,usdt_tier,wbtc_triangle]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paper_candidate_concentrated_liquidity_optimal_range_lp as lp  # noqa: E402  (reused, see docstring)

ROOT = HERE.parents[1]
DATA = ROOT / "data" / "uniswap_v3_lp"
RES = HERE / "results_dex_cyclic_arb"
RES.mkdir(exist_ok=True)
_log_lines: list[str] = []


def log(s: str = "") -> None:
    s = str(s)
    print(s, flush=True)
    _log_lines.append(s)


# --------------------------------------------------------------------------- pools
# Addresses of the three NEW pools were resolved live on 2026-09-08 from UniswapV3Factory.getPool()
# (0x1F98431c8aD98523631AE4a59f267346ea31F984, selector 0x1698ee82) and are re-verified by
# lp.verify_pool_live() (token0/token1/fee/tickSpacing read from the pool contract) before fetching.
EXTRA_POOLS = {
    "USDT_WETH_005": dict(address="0x11b815efb8f581194ae79006d24e0d814b7697f6", fee_ppm=500, spacing=10,
                          d0=18, d1=6, t0="WETH", t1="USDT", usd="t1", role="triangle leg (secondary arm)"),
    "USDT_WETH_030": dict(address="0x4e68ccd3e89f51c3074ca5072bbac773960dfa36", fee_ppm=3000, spacing=60,
                          d0=18, d1=6, t0="WETH", t1="USDT", usd="t1", role="second cross-tier cycle (third arm)"),
    "WBTC_USDC_030": dict(address="0x99ac8ca7087fa4a2a1fb6357269965a2014abc35", fee_ppm=3000, spacing=60,
                          d0=8, d1=6, t0="WBTC", t1="USDC", usd="t1", role="WBTC triangle leg (fourth arm)"),
}
lp.POOLS.update(EXTRA_POOLS)
POOLS = lp.POOLS
PRICE_POOL = "USDC_WETH_005"          # ETH/USD for gas is always taken from this pool's own state

# A cycle = ordered list of (pool key, input side).  side 0: token0 in / token1 out; side 1: token1 in / token0 out.
# Every cycle starts and ends in a 6-decimal USD stablecoin, so the profit is in USD * 1e6 raw units.
ARMS = {
    "primary": dict(label="USDC/WETH 0.05% vs 0.30% cross-fee-tier cycle (PRIMARY, gate arm)",
                    cycles={"buy_in_030_sell_in_005": [("USDC_WETH_030", 0), ("USDC_WETH_005", 1)],
                            "buy_in_005_sell_in_030": [("USDC_WETH_005", 0), ("USDC_WETH_030", 1)]},
                    start_dec=6, gate=True),
    "triangle": dict(label="USDC -> WETH -> USDT -> USDC triangle (0.05% + 0.05% + 0.01%)",
                     cycles={"usdc_weth_usdt": [("USDC_WETH_005", 0), ("USDT_WETH_005", 0), ("USDC_USDT_001", 1)],
                             "usdc_usdt_weth": [("USDC_USDT_001", 0), ("USDT_WETH_005", 1), ("USDC_WETH_005", 1)]},
                     start_dec=6, gate=False),
    "usdt_tier": dict(label="USDT/WETH 0.05% vs 0.30% cross-fee-tier cycle (independent second pair)",
                      cycles={"buy_in_030_sell_in_005": [("USDT_WETH_030", 1), ("USDT_WETH_005", 0)],
                              "buy_in_005_sell_in_030": [("USDT_WETH_005", 1), ("USDT_WETH_030", 0)]},
                      start_dec=6, gate=False),
    "wbtc_triangle": dict(label="USDC -> WETH -> WBTC -> USDC triangle (0.05% + 0.30% + 0.30%)",
                          cycles={"usdc_weth_wbtc": [("USDC_WETH_005", 0), ("WBTC_WETH_030", 1), ("WBTC_USDC_030", 0)],
                                  "usdc_wbtc_weth": [("WBTC_USDC_030", 1), ("WBTC_WETH_030", 0), ("USDC_WETH_005", 1)]},
                          start_dec=6, gate=False),
}

# --------------------------------------------------------------------------- pre-registered constants
CAPITAL = 100_000.0
BOOT_B, BOOT_L, SEED = lp.BOOT_B, lp.BOOT_L, lp.SEED
ROUTER_OVERHEAD = 30_000              # explicit contract / router overhead on top of n_legs * pool_swap_tx
SPECIALIST_UNITS = dict(base=21_000, per_leg=90_000, overhead=20_000)   # sensitivity: optimised searcher contract
LOGIDX_WINDOW = 10                    # Qin-style atomic-pair heuristic: same block, |logIndex diff| <= this
COST_SCENARIOS = {
    "ZERO_COST":   dict(units=None,     prio=None, revert_frac=0.0, latency=1),
    "OPTIMISTIC":  dict(units="p25",    prio=25,   revert_frac=0.0, latency=1),
    "TYPICAL":     dict(units="median", prio=50,   revert_frac=0.5, latency=1),
    "PESSIMISTIC": dict(units="p75",    prio=75,   revert_frac=1.0, latency=2),
}
NON_GRADEABLE = {"ZERO_COST", "OPTIMISTIC"}
GATE_SCENARIO = "TYPICAL"
LN_TICK = math.log(1.0001)
DAY = 86_400


# --------------------------------------------------------------------------- pool state tables
def state_table(key: str) -> dict:
    """Per-block post-state of a pool: for every block with >= 1 swap, the state after its last swap."""
    P = lp.load_pool(key)
    blk = np.asarray(P["block"])
    n = len(blk)
    first = np.flatnonzero(np.r_[True, blk[1:] != blk[:-1]])
    last = np.r_[first[1:], n] - 1
    S = dict(key=key, pool=POOLS[key], n=n, ub=blk[first].astype(np.int64), amount0=P["amount0"], amount1=P["amount1"])   # blk/logidx loaded on demand (RAM)
    for c, dtp in (("sqrtp", np.float64), ("liq", np.float64), ("tick", np.int32), ("ts", np.int32)):
        col = np.load(DATA / key / f"{c}.npy", mmap_mode="r")
        S[c] = np.asarray(col[last]).astype(dtp)          # gather straight from the memmap: no full-column copy in RAM
        del col
    del blk, first, last
    S["r"] = 1.0 - POOLS[key]["fee_ppm"] / 1e6
    return S


def idx_at(S: dict, blocks: np.ndarray) -> np.ndarray:
    """Index into S's per-block state for the last swap with block <= each query block (-1 if none)."""
    return np.searchsorted(S["ub"], np.asarray(blocks, dtype=np.int64), side="right") - 1


def swaps_in_block(S: dict, b: int) -> tuple[int, int]:
    """[lo, hi) index range of the pool's swaps in block b (blk column is int32: cast the needle, see the LP notes)."""
    nb = np.int32(b)
    return int(np.searchsorted(S["blk"], nb, side="left")), int(np.searchsorted(S["blk"], nb, side="right"))


# --------------------------------------------------------------------------- cycle maths (vectorised, raw units)
def leg_reserves(s, L, side):
    x = L / s
    y = L * s
    return (x, y) if side == 0 else (y, x)


def compose(legs: list[dict]) -> dict:
    """Wang et al. Sec. 4 equivalent pool for a path of CPMM legs with per-leg fee r_k (generalised to
    different fees per leg).  Returns the composed (A, A', R) after every leg (needed for the caps)."""
    stages = []
    A = Ap = R = None
    for k, lg in enumerate(legs):
        a, ap = leg_reserves(lg["s"], lg["L"], lg["side"])
        if k == 0:
            A, Ap, R = a.astype(float), ap.astype(float), lg["r"]
        else:
            den = a + lg["r"] * Ap
            A, Ap = a * A / den, ap * lg["r"] * Ap / den
        stages.append((A, Ap))
    return dict(A=A, Ap=Ap, R=R, stages=stages)


def cycle_out(A, Ap, R, d):
    with np.errstate(divide="ignore", invalid="ignore"):
        return Ap * R * d / (A + R * d)


def delta_star(A, Ap, R):
    return (np.sqrt(R * A * Ap) - A) / R


def bisect_delta(A, Ap, R, iters: int = 80):
    """Zhang et al. cross-check: root of d(out)/d(in) - 1 = A' R A / (A + R d)^2 - 1 by bisection."""
    lo = np.zeros_like(A)
    hi = np.sqrt(np.maximum(A * Ap * R, 0.0)) / R * 4.0 + 1.0
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        f = Ap * R * A / (A + R * mid) ** 2 - 1.0
        pos = f > 0
        lo = np.where(pos, mid, lo)
        hi = np.where(pos, hi, mid)
    return 0.5 * (lo + hi)


def direct_out(legs: list[dict], d):
    amt = d
    with np.errstate(divide="ignore", invalid="ignore"):
        for lg in legs:
            a, ap = leg_reserves(lg["s"], lg["L"], lg["side"])
            amt = ap * lg["r"] * amt / (a + lg["r"] * amt)
    return np.nan_to_num(amt, nan=0.0, posinf=0.0, neginf=0.0)


def leg_input_cap(lg: dict, mode: str):
    """Max input into this leg so that its pool's price (sqrtP^2) moves by <= cap fraction.
    mode 'spacing': one tick spacing; 'cell': to the edge of the current tick-spacing cell."""
    s, L, side, spacing = lg["s"], lg["L"], lg["side"], lg["spacing"]
    a, _ = leg_reserves(s, L, side)
    if mode == "spacing":
        cap = np.full_like(s, 1.0001 ** spacing - 1.0)
    else:
        t_exact = 2.0 * np.log(s) / LN_TICK
        cell_lo = np.floor(lg["tick"] / spacing) * spacing
        cell_hi = cell_lo + spacing
        cap = np.where(side == 0, 1.0 - 1.0001 ** (cell_lo - t_exact), 1.0001 ** (cell_hi - t_exact) - 1.0)
        cap = np.maximum(cap, 0.0)
    if side == 0:      # token0 in: sqrtP falls, sqrtP'^2/sqrtP^2 = (x/(x+r dx))^2
        return a * (1.0 / np.sqrt(1.0 - cap) - 1.0) / lg["r"]
    return a * (np.sqrt(1.0 + cap) - 1.0) / lg["r"]           # token1 in: sqrtP rises


def invert_stage(A, Ap, R, o):
    """Input d such that the composed output equals o (inf if unreachable)."""
    with np.errstate(divide="ignore", invalid="ignore"):
        d = np.where(o < Ap, o * A / (R * (Ap - o)), np.inf)
    return d


def evaluate_cycle(legs: list[dict], cap_mode: str, capital_raw: float) -> dict:
    """Vectorised: delta*, capped executable input, gross profit (raw start-token units) and cap diagnostics."""
    # a pool whose in-range liquidity is 0 at that state (price outside every position) cannot be traded through:
    # such a cycle has zero executable size and zero profit, whatever the quoted prices say
    dead = np.zeros(len(legs[0]["s"]), bool)
    for lg in legs:
        dead |= ~(lg["L"] > 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        C = compose(legs)
        A, Ap, R = C["A"], C["Ap"], C["R"]
        ds = delta_star(A, Ap, R)
        ds = np.where(dead | ~np.isfinite(ds), 0.0, np.maximum(ds, 0.0))
        caps = []
        for k, lg in enumerate(legs):
            cin = leg_input_cap(lg, cap_mode)
            if k == 0:
                caps.append(cin)
            else:
                Ak, Apk = C["stages"][k - 1]
                caps.append(invert_stage(Ak, Apk, R, cin))
        caps = np.stack(caps, axis=0)
        caps = np.where(np.isfinite(caps), caps, np.inf)
        cap_leg = caps.min(axis=0)
        cap_all = np.minimum(cap_leg, capital_raw)
        d_exec = np.minimum(ds, cap_all)
        gross_unc = np.where(ds > 0, cycle_out(A, Ap, R, ds) - ds, 0.0)
        gross = np.where(d_exec > 0, cycle_out(A, Ap, R, d_exec) - d_exec, 0.0)
    gross_unc = np.nan_to_num(gross_unc, nan=0.0, posinf=0.0, neginf=0.0)
    gross = np.nan_to_num(gross, nan=0.0, posinf=0.0, neginf=0.0)
    return dict(delta_star=ds, delta_exec=d_exec, gross=gross, gross_uncapped=gross_unc, A=A, Ap=Ap, R=R, dead=dead,
                cap_leg=cap_leg, bind_leg=(ds > cap_leg) & (cap_leg <= capital_raw), bind_capital=(ds > capital_raw) & (capital_raw < cap_leg),
                which_leg=caps.argmin(axis=0))


def legs_from_states(cycle: list[tuple[str, int]], ST: dict, idx: dict) -> list[dict]:
    out = []
    for key, side in cycle:
        S = ST[key]
        j = idx[key]
        out.append(dict(key=key, s=S["sqrtp"][j], L=S["liq"][j], tick=S["tick"][j], side=side, r=S["r"], spacing=S["pool"]["spacing"]))
    return out


# --------------------------------------------------------------------------- gas model (real feeHistory + measured units)
ARB_GAS_PATH = DATA / "arb_tx_gas_measured.json"


def load_gas() -> dict:
    fh = lp.load_fee_history()
    g = json.loads((DATA / "gas_units_measured.json").read_text())["epochs"]
    ep_ts = np.array(sorted(int(v.timestamp()) for v in lp.GAS_EPOCHS.values()))
    ep_keys = sorted(lp.GAS_EPOCHS, key=lambda k: lp.GAS_EPOCHS[k])
    units = {pct: np.array([g[k]["pool_swap_tx"][pct] for k in ep_keys], float) for pct in ("p25", "median", "p75")}
    out = dict(fh=fh, ep_ts=ep_ts, units=units, arb=None)
    if ARB_GAS_PATH.exists():                      # real atomic-arb transactions, measured by --measure-arb-gas (per calendar year)
        A = json.loads(ARB_GAS_PATH.read_text())["by_year"]
        yrs = sorted(int(y) for y in A if A[y]["n_tx"] > 0)
        out["arb"] = dict(years=np.array(yrs), gas_median=np.array([A[str(y)]["gasUsed_median"] for y in yrs], float),
                          gas_p75=np.array([A[str(y)]["gasUsed_p75"] for y in yrs], float),
                          prio_median=np.array([A[str(y)]["prio_gwei_median"] for y in yrs], float))
    return out


def _arb_row(G: dict, ts: np.ndarray) -> np.ndarray:
    yr = np.array([lp.yr_of(int(t)) for t in ts]) if len(ts) < 200_000 else (1970 + ts // (365.25 * DAY)).astype(int)
    return np.clip(np.searchsorted(G["arb"]["years"], yr, side="right") - 1, 0, len(G["arb"]["years"]) - 1)


def gas_units(G: dict, ts: np.ndarray, pct: str, n_legs: int, model: str = "measured") -> np.ndarray:
    if model == "specialist":
        return np.full(len(ts), SPECIALIST_UNITS["base"] + n_legs * SPECIALIST_UNITS["per_leg"] + SPECIALIST_UNITS["overhead"], float)
    if model in ("measured_arb", "measured_arb_units"):
        row = _arb_row(G, ts)
        return G["arb"]["gas_median" if pct != "p75" else "gas_p75"][row]
    k = np.argmin(np.abs(ts[:, None] - G["ep_ts"][None, :]), axis=1)       # nearest measured epoch (same rule as the LP test)
    return n_legs * G["units"][pct][k] + ROUTER_OVERHEAD


def gas_gwei(G: dict, ts: np.ndarray, prio: int, model: str = "measured") -> np.ndarray:
    fh = G["fh"]
    base = np.interp(ts, fh["ts"], fh["base"])
    if model == "measured_arb":                    # priority actually paid by real atomic-arb txs (per-year median)
        return base + G["arb"]["prio_median"][_arb_row(G, ts)]
    return base + np.interp(ts, fh["ts"], fh[f"r{prio}"])


def gas_usd(G: dict, ts: np.ndarray, eth_usd: np.ndarray, sc: dict, n_legs: int, model: str = "measured") -> np.ndarray:
    if sc["units"] is None:
        return np.zeros(len(ts))
    return gas_units(G, ts, sc["units"], n_legs, model) * gas_gwei(G, ts, sc["prio"], model) * 1e-9 * eth_usd


def measure_arb_gas(arm_key: str = "primary", per_year: int = 30) -> dict:
    """Bug-class iv / cost realism: in blocks where the capture control saw an atomic two-pool footprint, pull the
    real logs, identify the transactions that swapped in BOTH pools of the cycle (by transactionHash), and read
    their receipts: gasUsed and effectiveGasPrice (-> priority fee actually paid = effectiveGasPrice - baseFee).
    NOTE: post-merge searchers often pay the block builder by direct coinbase transfer, which a receipt cannot show,
    so the measured priority fee is a LOWER bound on the real bid; gasUsed is exact."""
    arm = ARMS[arm_key]
    keys = sorted({k for cyc in arm["cycles"].values() for k, _ in cyc})
    addrs = [POOLS[k]["address"] for k in keys]
    fh = lp.load_fee_history()
    if ARB_GAS_PATH.exists() and json.loads(ARB_GAS_PATH.read_text()).get("rows"):
        prev = json.loads(ARB_GAS_PATH.read_text())
        rows, chosen = prev["rows"], list(range(prev["n_blocks_sampled"]))
        log(f"[measure-arb-gas] re-summarising {len(rows)} receipts already on disk ({prev['measured_utc']})")
    else:
        blocks = np.load(RES / f"atomic_pair_blocks_{arm_key}.npy")
        raw = json.loads((DATA / "fee_history_6h.json").read_text())["samples"]
        fb = np.array(sorted(int(v["block"]) for v in raw.values())); ft = np.array(sorted(int(t) for t in raw))
        yr = np.array([lp.yr_of(int(t)) for t in np.interp(blocks, fb, ft)])
        rng = np.random.default_rng(SEED)
        chosen = []
        for y in sorted(set(yr.tolist())):
            cand = blocks[yr == y]
            chosen.extend(sorted(rng.choice(cand, size=min(per_year, len(cand)), replace=False).tolist()))
        log(f"[measure-arb-gas] {len(blocks):,} atomic-pair blocks on disk; sampling {len(chosen)} across years {sorted(set(yr.tolist()))}")
        txs = {}
        for i in range(0, len(chosen), 10):
            grp = chosen[i:i + 10]
            res = lp.rpc_batch([("eth_getLogs", [{"address": addrs, "topics": [lp.SWAP_TOPIC], "fromBlock": hex(b), "toBlock": hex(b)}]) for b in grp])
            for b, logs in zip(grp, res):
                per_tx = {}
                for lg in logs:
                    per_tx.setdefault(lg["transactionHash"], set()).add(lg["address"].lower())
                for h, touched in per_tx.items():
                    if all(a in touched for a in addrs):
                        txs[h] = dict(block=b, n_pools=len(touched))
        log(f"[measure-arb-gas] {len(txs)} transactions swapped in all {len(addrs)} pools of the cycle inside one tx")
        hs = list(txs)
        for i in range(0, len(hs), 20):
            grp = hs[i:i + 20]
            rec = lp.rpc_batch([("eth_getTransactionReceipt", [h]) for h in grp])
            for h, r in zip(grp, rec):
                txs[h].update(gasUsed=int(r["gasUsed"], 16), effectiveGasPrice_gwei=int(r["effectiveGasPrice"], 16) / 1e9, status=int(r["status"], 16),
                              n_logs=len(r["logs"]), to=r.get("to"))
        blks = sorted({v["block"] for v in txs.values()})
        base = {}
        for i in range(0, len(blks), 25):
            grp = blks[i:i + 25]
            res = lp.rpc_batch([("eth_getBlockByNumber", [hex(b), False]) for b in grp])
            for b, r in zip(grp, res):
                base[b] = (int(r["baseFeePerGas"], 16) / 1e9 if r.get("baseFeePerGas") else 0.0, int(r["timestamp"], 16))
        rows = []
        for h, v in txs.items():
            bf, t = base[v["block"]]
            rows.append(dict(tx=h, block=v["block"], ts=t, year=lp.yr_of(t), n_pools=v["n_pools"], gasUsed=v["gasUsed"], status=v["status"], n_logs=v["n_logs"], to=v["to"],
                             effectiveGasPrice_gwei=v["effectiveGasPrice_gwei"], baseFee_gwei=bf, prio_gwei=max(v["effectiveGasPrice_gwei"] - bf, 0.0),
                             r50_gwei_at_time=float(np.interp(t, fh["ts"], fh["r50"])), r75_gwei_at_time=float(np.interp(t, fh["ts"], fh["r75"]))))

    def summarise(rr):
        g = np.array([r["gasUsed"] for r in rr], float); p = np.array([r["prio_gwei"] for r in rr], float)
        r50 = np.array([r["r50_gwei_at_time"] for r in rr], float)
        if not len(rr):
            return dict(n_tx=0)
        return dict(n_tx=len(rr), gasUsed_p25=float(np.percentile(g, 25)), gasUsed_median=float(np.median(g)), gasUsed_p75=float(np.percentile(g, 75)),
                    prio_gwei_median=float(np.median(p)), prio_gwei_p75=float(np.percentile(p, 75)), r50_gwei_median_same_times=float(np.median(r50)),
                    prio_over_r50_median=float(np.median(p / np.maximum(r50, 1e-9))), share_zero_priority=float(np.mean(p < 0.05)),
                    n_logs_median=float(np.median([r["n_logs"] for r in rr])), distinct_contracts=len({r["to"] for r in rr}))
    # PURE two-hop arbitrage = exactly the cycle's footprint: 2 Swap + a handful of Transfer logs (<= 10 logs in the receipt).
    # Transactions with dozens of logs are batch solvers / multi-pool backruns that merely touch both pools: they are
    # reported separately and NOT used as the cost of a 2-hop cycle.
    PURE_MAX_LOGS = 10
    ok = [r for r in rows if r["status"] == 1]
    by_year = {str(y): summarise([r for r in ok if r["year"] == y and r["n_logs"] <= PURE_MAX_LOGS]) for y in sorted({r["year"] for r in ok})}
    by_year_all = {str(y): summarise([r for r in ok if r["year"] == y]) for y in sorted({r["year"] for r in ok})}
    out = dict(measured_utc=dt.datetime.now(dt.timezone.utc).isoformat(), arm=arm_key, pools=keys, n_blocks_sampled=len(chosen), n_tx=len(rows), pure_max_logs=PURE_MAX_LOGS,
               by_year=by_year, by_year_all_txs=by_year_all, rows=rows,
               note="by_year = PURE 2-hop atomic arbs (<= 10 receipt logs) and is what the 'measured_arb' gas models use; priority = effectiveGasPrice - baseFee "
                    "from the receipt -- post-merge (and 2021 Flashbots) coinbase-transfer bids are NOT visible here, so it is a LOWER bound on the real bid")
    ARB_GAS_PATH.write_text(json.dumps(out, indent=1))
    for tag, tab in (("PURE 2-hop (<=10 logs)", by_year), ("ALL txs touching both pools", by_year_all)):
        log(f"  [{tag}]")
        for y, v in tab.items():
            if v["n_tx"]:
                log(f"    {y}: n={v['n_tx']:3d} gasUsed p25/med/p75 {v['gasUsed_p25']:,.0f}/{v['gasUsed_median']:,.0f}/{v['gasUsed_p75']:,.0f}  logs med {v['n_logs_median']:.0f}  prio paid median {v['prio_gwei_median']:.2f} gwei "
                    f"(ordinary r50 at same times {v['r50_gwei_median_same_times']:.2f}); ~zero-priority (private channel) {v['share_zero_priority']*100:.0f}%  contracts {v['distinct_contracts']}")
    return out


# --------------------------------------------------------------------------- signal sequence for an arm
def build_signal(arm: dict, ST: dict) -> dict:
    keys = sorted({k for cyc in arm["cycles"].values() for k, _ in cyc})
    U = ST[keys[0]]["ub"]
    for k in keys[1:]:
        U = np.union1d(U, ST[k]["ub"])
    start = max(int(ST[k]["ub"][0]) for k in keys)
    U = U[U >= start]
    idx = {k: idx_at(ST[k], U) for k in keys}
    assert all((idx[k] >= 0).all() for k in keys)
    idx = {k: v.astype(np.int32) for k, v in idx.items()}
    names = list(arm["cycles"])
    logsum = np.zeros((len(names), len(U)))
    for c, name in enumerate(names):
        for key, side in arm["cycles"][name]:
            S = ST[key]
            ls = np.log(S["sqrtp"][idx[key]])
            logsum[c] += math.log(S["r"]) + (2.0 * ls if side == 0 else -2.0 * ls)
            del ls
    best = logsum.argmax(axis=0).astype(np.int8)
    val = logsum.max(axis=0)
    opp = val > 0
    assert not (logsum > 0).all(axis=0).any(), "both directions profitable at once is impossible with fees"
    del logsum
    dirn = np.where(opp, best, -1).astype(np.int8)
    prev = np.r_[np.int8(-1), dirn[:-1]]
    entry = opp & (dirn != prev)
    ts = np.zeros(len(U), np.int64)
    for k in keys:
        np.maximum(ts, ST[k]["ts"][idx[k]], out=ts)
    # episode persistence diagnostic: run lengths (state blocks) and block spans of each profitable episode
    e_idx = np.flatnonzero(entry)
    ends = np.r_[e_idx[1:], len(U)]
    run_len = []; span = []
    for s_, e_ in zip(e_idx, ends):
        seg = dirn[s_:e_]
        stop = np.flatnonzero(seg != seg[0])
        j = s_ + (int(stop[0]) if len(stop) else len(seg))
        run_len.append(j - s_); span.append(int(U[j - 1]) - int(U[s_]) + 1)
    persist = dict(n=len(run_len), state_blocks_median=float(np.median(run_len)) if run_len else 0.0, state_blocks_p90=float(np.percentile(run_len, 90)) if run_len else 0.0,
                   block_span_median=float(np.median(span)) if span else 0.0, block_span_p90=float(np.percentile(span, 90)) if span else 0.0,
                   share_single_block=float(np.mean(np.array(span) == 1)) if span else 0.0, share_span_gt_10=float(np.mean(np.array(span) > 10)) if span else 0.0)
    return dict(U=U, idx=idx, keys=keys, names=names, opp=opp, dirn=dirn, entry=entry, ts=ts, start_block=start, excess_log=val, persist=persist)


def refresh_entries(SIG: dict, ST: dict, lat: int) -> np.ndarray:
    """Alternative (looser) re-entry rule: inside a persistent episode, re-enter once EVERY pool of the cycle has
    swapped after our previous fill block (its recorded state is then no longer the one we traded against)."""
    U, keys, idx = SIG["U"], SIG["keys"], SIG["idx"]
    entry = SIG["entry"].copy()
    opp_idx = np.flatnonzero(SIG["opp"])
    last_fill = -1
    for i in opp_idx:
        b = int(U[i])
        if b <= last_fill:
            continue
        if SIG["entry"][i] or all(int(ST[k]["ub"][idx[k][i]]) > last_fill for k in keys):
            entry[i] = True
            last_fill = b + lat
    return entry


# --------------------------------------------------------------------------- engine
_SIG_CACHE: dict = {}


def run_arm(arm_key: str, ST: dict, G: dict, opts: dict | None = None) -> dict:
    arm = ARMS[arm_key]
    o = dict(cap_mode="spacing", size_at="fill", reentry="episode", same_block_placebo=False, gas_model="measured", revert_frac=None, latency=None)
    if opts:
        o.update(opts)
    if arm_key not in _SIG_CACHE:
        _SIG_CACHE[arm_key] = build_signal(arm, ST)
    SIG = _SIG_CACHE[arm_key]
    U, keys, names = SIG["U"], SIG["keys"], SIG["names"]
    capital_raw = CAPITAL * 10 ** arm["start_dec"]
    PP = ST[PRICE_POOL]
    entry_mask = SIG["entry"] if o["reentry"] == "episode" else refresh_entries(SIG, ST, COST_SCENARIOS[GATE_SCENARIO]["latency"])
    out = dict(arm=arm_key, label=arm["label"], opts=o, n_state_blocks=int(len(U)), n_opp_blocks=int(SIG["opp"].sum()),
               n_entries=int(entry_mask.sum()), start_block=int(SIG["start_block"]), end_block=int(U[-1]), persistence=SIG["persist"], scenarios={})
    ent = np.flatnonzero(entry_mask)
    sig_blocks = U[ent]
    sig_ts = SIG["ts"][ent]
    sig_dir = SIG["dirn"][ent]
    # ---- signal-state evaluation per direction
    sig_eval = {}
    for c, name in enumerate(names):
        m = sig_dir == c
        legs = legs_from_states(arm["cycles"][name], ST, {k: SIG["idx"][k][ent[m]] for k in keys})
        sig_eval[c] = (m, evaluate_cycle(legs, o["cap_mode"], capital_raw), legs)
    gross_sig = np.zeros(len(ent)); dstar_sig = np.zeros(len(ent)); dexec_sig = np.zeros(len(ent))
    gross_unc_sig = np.zeros(len(ent)); bind_leg = np.zeros(len(ent), bool); bind_cap = np.zeros(len(ent), bool); dead_sig = np.zeros(len(ent), bool)
    for c, (m, E, legs) in sig_eval.items():
        gross_sig[m] = E["gross"] / 10 ** arm["start_dec"]; dstar_sig[m] = E["delta_star"] / 10 ** arm["start_dec"]
        dexec_sig[m] = E["delta_exec"] / 10 ** arm["start_dec"]; gross_unc_sig[m] = E["gross_uncapped"] / 10 ** arm["start_dec"]
        bind_leg[m] = E["bind_leg"]; bind_cap[m] = E["bind_capital"]; dead_sig[m] = E["dead"]
    out["signal_stats"] = dict(n_zero_liquidity_states=int(dead_sig.sum()), gross_uncapped_sum=float(gross_unc_sig.sum()), gross_capped_sum=float(gross_sig.sum()),
                               truncated_by_caps=float((gross_unc_sig - gross_sig).sum()), cap_leg_binding_rate=float(bind_leg.mean()) if len(ent) else 0.0,
                               cap_capital_binding_rate=float(bind_cap.mean()) if len(ent) else 0.0,
                               delta_star_median_usd=float(np.median(dstar_sig)) if len(ent) else 0.0,
                               delta_exec_median_usd=float(np.median(dexec_sig)) if len(ent) else 0.0,
                               gross_median_usd=float(np.median(gross_sig)) if len(ent) else 0.0,
                               gross_p90_usd=float(np.percentile(gross_sig, 90)) if len(ent) else 0.0,
                               gross_max_usd=float(gross_sig.max()) if len(ent) else 0.0)
    eth_sig = 1e12 / PP["sqrtp"][idx_at(PP, sig_blocks)] ** 2
    n_legs = len(next(iter(arm["cycles"].values())))
    # ---- per scenario
    for sc_name, sc0 in COST_SCENARIOS.items():
        sc = dict(sc0)
        if o["revert_frac"] is not None:
            sc["revert_frac"] = o["revert_frac"]
        if o["latency"] is not None:
            sc["latency"] = o["latency"]
        lat = 0 if o["same_block_placebo"] else sc["latency"]
        g_sig = gas_usd(G, sig_ts, eth_sig, sc, n_legs, o["gas_model"])
        submit = gross_sig - g_sig > 0
        # fill state at signal block + latency
        fill_blocks = sig_blocks + lat
        fidx = {k: idx_at(ST[k], fill_blocks) for k in keys}
        fill_state_block = np.max(np.stack([ST[k]["ub"][fidx[k]] for k in keys]), axis=0)
        fill_ts = np.where(fill_state_block == fill_blocks, np.max(np.stack([ST[k]["ts"][fidx[k]] for k in keys]), axis=0), sig_ts + 12 * lat)
        eth_fill = 1e12 / PP["sqrtp"][idx_at(PP, fill_blocks)] ** 2
        gross_fill = np.zeros(len(ent)); dexec_fill = np.zeros(len(ent))
        for c, name in enumerate(names):
            m = sig_dir == c
            if not m.any():
                continue
            legs = legs_from_states(arm["cycles"][name], ST, {k: fidx[k][m] for k in keys})
            if o["size_at"] == "fill":
                E = evaluate_cycle(legs, o["cap_mode"], capital_raw)
                gross_fill[m] = E["gross"] / 10 ** arm["start_dec"]; dexec_fill[m] = E["delta_exec"] / 10 ** arm["start_dec"]
            else:                                   # non-atomic sizing: the signal-block size is pushed through the fill state
                d = dexec_sig[m] * 10 ** arm["start_dec"]
                gross_fill[m] = (direct_out(legs, d) - d) / 10 ** arm["start_dec"]; dexec_fill[m] = dexec_sig[m]
        g_fill = gas_usd(G, fill_ts, eth_fill, sc, n_legs, o["gas_model"])
        success = submit & (gross_fill - g_fill > 0)
        revert = submit & ~success
        net = np.where(success, gross_fill - g_fill, np.where(revert, -sc["revert_frac"] * g_fill, 0.0))
        # ---- daily aggregation
        day0 = (int(SIG["ts"][0]) // DAY + 1) * DAY
        day1 = (int(SIG["ts"][-1]) // DAY) * DAY
        days = np.arange(day0, day1 + 1, DAY, dtype=np.int64)
        di = np.searchsorted(days, fill_ts, side="right") - 1
        ok = (di >= 0) & (di < len(days)) & submit
        pnl = np.bincount(di[ok], weights=net[ok], minlength=len(days))
        n_tr = np.bincount(di[ok & success], minlength=len(days))
        res = dict(days=days, ret=pnl / CAPITAL, pnl=pnl, n_trades=n_tr)
        yrs = lp.by_year(res)
        for y in yrs:
            m = np.array([lp.yr_of(t) for t in days]) == y
            yrs[y]["n_trades"] = int(n_tr[m].sum())
        S = dict(n_submitted=int(submit.sum()), n_success=int(success.sum()), n_revert=int(revert.sum()),
                 gross_success=float(gross_fill[success].sum()), gas_success=float(g_fill[success].sum()),
                 revert_tax=float((sc["revert_frac"] * g_fill[revert]).sum()), net_total=float(net.sum()),
                 gross_signal_submitted=float(gross_sig[submit].sum()),
                 gas_median_usd=float(np.median(g_sig)) if len(ent) else 0.0,
                 closed_at_fill_rate=float(np.mean((gross_fill <= 0)[submit])) if submit.any() else float("nan"),
                 fill_gt_signal_block_all=bool((fill_blocks > sig_blocks).all()) if len(ent) else True,
                 by_year=yrs, gate=lp.gate(res["ret"], res["pnl"]), fluke=lp.fluke(res), gradeable=sc_name not in NON_GRADEABLE, n_days=int(len(days)),
                 # data-derived MEV-auction diagnostic: with private bundles (no revert cost) the share of gross that could be bid
                 # away to the block builder before the successful fills stop covering their own gas
                 breakeven_auction_share=float(1.0 - g_fill[success].sum() / gross_fill[success].sum()) if success.any() and gross_fill[success].sum() > 0 else float("nan"))
        # staleness of the pool states we fill against (blocks since that pool's last swap): a state that is hundreds of
        # blocks old can carry an outdated in-range L (mints/burns emit no Swap event) -- reported, bug-class diagnostic
        if success.any():
            S["fill_state_staleness_blocks"] = {k: dict(median=float(np.median((fill_blocks - ST[k]["ub"][fidx[k]])[success])),
                                                        p90=float(np.percentile((fill_blocks - ST[k]["ub"][fidx[k]])[success], 90)),
                                                        share_gt_100=float(np.mean((fill_blocks - ST[k]["ub"][fidx[k]])[success] > 100))) for k in keys}
        if sc_name == GATE_SCENARIO:
            S["_res"] = res
            S["_trades"] = dict(sig_blocks=sig_blocks, fill_blocks=fill_blocks, sig_dir=sig_dir, submit=submit, success=success,
                                gross_sig=gross_sig, gross_fill=gross_fill, net=net, g_sig=g_sig, g_fill=g_fill, dexec_sig=dexec_sig, dexec_fill=dexec_fill)
        out["scenarios"][sc_name] = S
    return out


# --------------------------------------------------------------------------- capture-rate control (Qin et al. heuristic, local form)
def capture_control(arm_key: str, ST: dict, SIG: dict, T: dict, max_lag: int = 2) -> dict:
    """For each episode entry: is there, in block b+1 (b+1..b+2), a same-block set of swaps -- one per pool of the
    arbitrage cycle, within LOGIDX_WINDOW log indices of each other -- each moving the cycle's input token INTO
    its pool (the exact footprint of an atomic router / searcher transaction taking this cycle)?  Also: was the
    gap already below the fee floor at the fill state (someone -- anyone -- closed it)?"""
    arm = ARMS[arm_key]
    keys = SIG["keys"]
    names = SIG["names"]
    ent = np.flatnonzero(SIG["entry"])
    sig_blocks = SIG["U"][ent]
    sig_dir = SIG["dirn"][ent]
    n = len(ent)
    for k in keys:                                   # per-swap block / logIndex columns, in RAM only for this pass
        ST[k]["blk"] = np.load(DATA / k / "block.npy", mmap_mode="r").astype(np.int32)
        ST[k]["logidx"] = np.load(DATA / k / "logidx.npy", mmap_mode="r")
    atomic = np.zeros((max_lag, n), bool)
    anyswap = np.zeros((max_lag, n), bool)
    for lag in range(1, max_lag + 1):
        for i in range(n):
            b = int(sig_blocks[i]) + lag
            cyc = arm["cycles"][names[sig_dir[i]]]
            found = []
            for key, side in cyc:
                S = ST[key]
                lo, hi = swaps_in_block(S, b)
                if hi > lo:
                    anyswap[lag - 1, i] = True
                amt = S["amount0"] if side == 0 else S["amount1"]
                cand = [int(S["logidx"][j]) for j in range(lo, hi) if amt[j] > 0]
                found.append(cand)
            if all(found):
                hit = False
                for l0 in found[0]:
                    if all(any(abs(l - l0) <= LOGIDX_WINDOW * (len(cyc) - 1) for l in cand) for cand in found[1:]):
                        hit = True; break
                atomic[lag - 1, i] = hit
    # gap closed at the fill state (lag 1 and cumulative to lag 2)
    closed = np.zeros((max_lag, n), bool)
    for lag in range(1, max_lag + 1):
        fidx = {k: idx_at(ST[k], sig_blocks + lag) for k in keys}
        val = np.full(n, -np.inf)
        for c, name in enumerate(names):
            m = sig_dir == c
            ls = np.zeros(m.sum())
            for key, side in arm["cycles"][name]:
                S = ST[key]
                lsp = np.log(S["sqrtp"][fidx[key][m]])
                ls += math.log(S["r"]) + (2.0 * lsp if side == 0 else -2.0 * lsp)
            val[m] = ls
        closed[lag - 1] = val <= 0
    out = dict(n_entries=int(n),
               atomic_pair_in_b1=float(atomic[0].mean()) if n else float("nan"),
               atomic_pair_in_b1_or_b2=float((atomic[0] | atomic[1]).mean()) if n and max_lag >= 2 else float("nan"),
               any_swap_in_b1=float(anyswap[0].mean()) if n else float("nan"),
               gap_closed_at_b1=float(closed[0].mean()) if n else float("nan"),
               gap_closed_by_b2=float((closed[0] | closed[1]).mean()) if n and max_lag >= 2 else float("nan"))
    # conditional on the TYPICAL-submitted set (the ones that would actually have been attempted)
    if T is not None:
        sub = T["submit"]
        if sub.any():
            out["submitted_n"] = int(sub.sum())
            out["submitted_atomic_pair_in_b1"] = float(atomic[0][sub].mean())
            out["submitted_gap_closed_at_b1"] = float(closed[0][sub].mean())
            out["submitted_success_rate"] = float(T["success"][sub].mean())
            # of the successes: how many had an atomic pair in b+1 anyway (a competitor took it, but not all of it)
            suc = T["success"]
            out["success_with_atomic_pair_in_b1"] = float(atomic[0][suc].mean()) if suc.any() else float("nan")
    out["_atomic_b1"] = atomic[0]
    out["_closed_b1"] = closed[0]
    for k in keys:
        ST[k].pop("blk", None); ST[k].pop("logidx", None)
    return out


# --------------------------------------------------------------------------- smoke tests / bug harness
def smoke_alignment(ST: dict) -> dict:
    """Reproduce the brief's pre-measured numbers: B-anchored (30 bp pool blocks) alignment with both states fresh
    within 2 blocks -> 767,695 obs; bimodal gap at +/-0.24%; 13,717 blocks beyond the 0.3515% floor."""
    A, B = ST["USDC_WETH_005"], ST["USDC_WETH_030"]
    base = B["ub"]
    jA = idx_at(A, base); jB = idx_at(B, base)
    ok = (jA >= 0) & (jB >= 0)
    lagA = base - A["ub"][np.clip(jA, 0, None)]; lagB = base - B["ub"][np.clip(jB, 0, None)]
    m = ok & (lagA <= 2) & (lagB <= 2)
    PA = 1e12 / A["sqrtp"][jA[m]] ** 2; PB = 1e12 / B["sqrtp"][jB[m]] ** 2
    gap_brief = PB / PA - 1.0                     # the brief's sign convention (its p25/p75/median/%positive reproduce under this one)
    ratio = np.maximum(PA, PB) / np.minimum(PA, PB)
    floor = 1.0 / (0.9995 * 0.997)
    return dict(n_aligned=int(m.sum()), gap_p25_pct=float(np.percentile(gap_brief, 25) * 100), gap_median_pct=float(np.median(gap_brief) * 100),
                gap_p75_pct=float(np.percentile(gap_brief, 75) * 100), gap_positive_share=float(np.mean(gap_brief > 0)),
                n_abs_gap_gt_floor=int(np.sum(np.abs(gap_brief) > floor - 1)), n_ratio_gt_floor=int(np.sum(ratio > floor)),
                n_gt_0p5pct=int(np.sum(np.abs(gap_brief) > 0.005)), n_gt_1pct=int(np.sum(np.abs(gap_brief) > 0.01)), floor_pct=float((floor - 1) * 100))


def smoke_reconstruction(key: str) -> dict:
    """Bug-classes (iii) fee convention and (v) decimals: constant-L reconstruction of each swap's INPUT amount from
    (sqrtP_prev, sqrtP_post, L_post) in HUMAN units must miss the real input by exactly the fee tier (fee is taken on
    the input before the constant-product step); tick-cell crossings are detected and excluded, not absorbed."""
    P = lp.load_pool(key)
    p = POOLS[key]
    N = len(P["block"])
    rel = np.empty(N - 1, np.float32); relo = np.empty(N - 1, np.float32); cross = np.empty(N - 1, bool)
    tick_mism = 0
    CH = 2_000_000
    for i in range(1, N, CH):                                   # chunked: the full columns never sit in RAM together
        j = min(i + CH, N)
        sl = slice(i - 1, j)
        sp = np.asarray(P["sqrtp"][sl]); L = np.asarray(P["liq"][sl]); a0 = np.asarray(P["amount0"][sl]); a1 = np.asarray(P["amount1"][sl]); tk = np.asarray(P["tick"][sl])
        r1 = L[1:] * (sp[1:] - sp[:-1]) / 10 ** p["d1"]; r0 = L[1:] * (1 / sp[1:] - 1 / sp[:-1]) / 10 ** p["d0"]
        inp1 = a1[1:] > 0
        with np.errstate(divide="ignore", invalid="ignore"):
            rel[i - 1:j - 1] = np.where(inp1, np.abs(r1 / a1[1:] - 1), np.abs(r0 / a0[1:] - 1))
            relo[i - 1:j - 1] = np.where(inp1, np.abs(r0 / a0[1:] - 1), np.abs(r1 / a1[1:] - 1))
        cell = np.floor_divide(tk, p["spacing"]); cross[i - 1:j - 1] = cell[1:] != cell[:-1]
        tick_mism += int(np.sum(np.floor(2 * np.log(sp[1:]) / LN_TICK).astype(np.int64) != tk[1:]))
    fin = np.isfinite(rel)
    fee = p["fee_ppm"] / 1e6
    out = dict(n=int(N), fee=fee,
               median_rel_err_all=float(np.median(rel[fin])), share_within_1e3_all=float(np.mean(rel[fin] < 1e-3)), p99_all=float(np.percentile(rel[fin], 99)),
               share_at_fee_1e5_all=float(np.mean(np.abs(rel[fin] - fee) < 1e-5)),
               cell_cross_share=float(cross.mean()),
               median_rel_err_nocross=float(np.median(rel[fin & ~cross])), p99_nocross=float(np.percentile(rel[fin & ~cross], 99)),
               share_within_1e3_nocross=float(np.mean(rel[fin & ~cross] < 1e-3)),
               share_at_fee_1e5_nocross=float(np.mean(np.abs(rel[fin & ~cross] - fee) < 1e-5)),
               output_side_median_rel_err_nocross=float(np.median(relo[np.isfinite(relo) & ~cross])),
               tick_identity_mismatch_share=float(tick_mism / max(N - 1, 1)))
    out["fee_convention_ok"] = bool(abs(out["median_rel_err_nocross"] - out["fee"]) < 1e-6)
    return out


def bug_harness() -> dict:
    """Unit checks on the cycle maths with synthetic reserves."""
    out = {}
    # pool 1: sqrtP^2 = raw token1/token0 is HIGHER -> more WETH per USDC -> WETH is CHEAPER there: buy WETH in pool 1
    # (side 0, USDC in) and sell it in pool 2 (side 1, WETH in) where sqrtP is lower (WETH dearer).  Gap 0.6% > floor.
    s1 = np.array([2.0e4 * 1.006]); L1 = np.array([2.0e19]); s2 = np.array([2.0e4]); L2 = np.array([3.0e18])
    legs = [dict(s=s1, L=L1, side=0, r=0.997, spacing=60, tick=np.array([198060])), dict(s=s2, L=L2, side=1, r=0.9995, spacing=10, tick=np.array([198000]))]
    out["synthetic_cycle_log_excess"] = float(math.log(0.997 * 0.9995) + 2 * math.log(s1[0]) - 2 * math.log(s2[0]))
    C = compose(legs)
    ds = delta_star(C["A"], C["Ap"], C["R"]); db = bisect_delta(C["A"], C["Ap"], C["R"])
    out["delta_star_vs_bisection_rel"] = float(abs(ds[0] / db[0] - 1))
    out["composed_vs_direct_rel"] = float(abs(cycle_out(C["A"], C["Ap"], C["R"], ds)[0] / direct_out(legs, ds)[0] - 1))
    # profit at delta* is a maximum: neighbours are lower
    p = lambda d: cycle_out(C["A"], C["Ap"], C["R"], d)[0] - d[0]
    out["delta_star_is_max"] = bool(p(ds) >= p(ds * 0.9) and p(ds) >= p(ds * 1.1))
    # no arbitrage when the product condition fails: delta* <= 0
    legs0 = [dict(s=s2 * 1.001, L=L1, side=0, r=0.997, spacing=60, tick=np.array([198010])), dict(s=s2, L=L2, side=1, r=0.9995, spacing=10, tick=np.array([198000]))]
    C0 = compose(legs0)
    out["no_arb_delta_star_nonpositive"] = bool(delta_star(C0["A"], C0["Ap"], C0["R"])[0] <= 0)
    # cap: pushing exactly the capped input through leg 1 moves sqrtP^2 by exactly one spacing
    lg = legs[0]; cin = leg_input_cap(lg, "spacing")
    x = L1 / s1; s_new = L1 / (x + lg["r"] * cin)
    out["spacing_cap_move_vs_target_rel"] = float(abs((1 - (s_new / s1) ** 2) / (1.0001 ** 60 - 1) - 1)[0])
    lg2 = legs[1]; cin2 = leg_input_cap(lg2, "spacing")
    y = L2 * s2; s_new2 = (y + lg2["r"] * cin2) / L2
    out["spacing_cap_move_vs_target_rel_leg2"] = float(abs(((s_new2 / s2) ** 2 - 1) / (1.0001 ** 10 - 1) - 1)[0])
    # inverse stage
    d = np.array([1e10]); o = cycle_out(C["stages"][0][0], C["stages"][0][1], C["R"], d)
    out["invert_stage_roundtrip_rel"] = float(abs(invert_stage(C["stages"][0][0], C["stages"][0][1], C["R"], o)[0] / d[0] - 1))
    return out


# --------------------------------------------------------------------------- reporting helpers
def fmt_years_arb(by: dict) -> str:
    return "\n".join(f"    {y}: n={v['n_days']:3d} trades {v.get('n_trades', 0):5d} net {v['net']:>+11,.2f} ({v['ret_pct']:+7.3f}%) Sharpe {v['sharpe']:+5.2f} PF {v['pf']:6.3f}"
                     for y, v in by.items())


def strip_private(d):
    if isinstance(d, dict):
        return {k: strip_private(v) for k, v in d.items() if not str(k).startswith("_")}
    if isinstance(d, list):
        return [strip_private(v) for v in d]
    if isinstance(d, (np.floating, np.integer, np.bool_)):
        return d.item()
    if isinstance(d, np.ndarray):
        return d.tolist()
    if isinstance(d, float) and (math.isnan(d) or math.isinf(d)):
        return None
    return d


def arm_available(arm_key: str) -> bool:
    return all((DATA / k / "block.npy").exists() for cyc in ARMS[arm_key]["cycles"].values() for k, _ in cyc)


# --------------------------------------------------------------------------- run
def run_all(arm_keys: list[str]) -> None:
    t0 = time.time()
    log(f"=== DEX cross-pool cyclic arbitrage -- full-rigor test  {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M}Z ===")
    log("[BUG HARNESS] " + json.dumps(bug_harness()))
    G = load_gas()
    log(f"[gas] feeHistory samples {len(G['fh']['ts'])} ({dt.datetime.fromtimestamp(int(G['fh']['ts'][0]), dt.timezone.utc):%Y-%m-%d} .. "
        f"{dt.datetime.fromtimestamp(int(G['fh']['ts'][-1]), dt.timezone.utc):%Y-%m-%d}); pool_swap_tx units by epoch p25/median/p75: "
        + ", ".join(f"{int(a)}/{int(b)}/{int(c)}" for a, b, c in zip(G['units']['p25'], G['units']['median'], G['units']['p75'])))
    results = dict(run_utc=dt.datetime.now(dt.timezone.utc).isoformat(), capital=CAPITAL, cost_scenarios=COST_SCENARIOS, router_overhead=ROUTER_OVERHEAD,
                   gate_scenario=GATE_SCENARIO, arms={}, smoke={}, recon={})
    needed = sorted({k for a in arm_keys if arm_available(a) for cyc in ARMS[a]["cycles"].values() for k, _ in cyc} | {PRICE_POOL})
    ST = {}

    def ensure_loaded(keys: list[str]) -> None:
        """RAM budget (~1 GB free on this laptop): keep only the pools the current arm needs (+ the ETH price pool)."""
        for k in list(ST):
            if k not in keys and k != PRICE_POOL:
                del ST[k]
        for k in keys:
            if k not in ST:
                ST[k] = state_table(k)
                log(f"[state] {k}: {ST[k]['n']:,} swaps, {len(ST[k]['ub']):,} state blocks {int(ST[k]['ub'][0])}..{int(ST[k]['ub'][-1])}")

    # ---- smoke tests (reproduce the brief's pre-measured inputs)
    if "USDC_WETH_005" in needed and "USDC_WETH_030" in needed:
        ensure_loaded(["USDC_WETH_005", "USDC_WETH_030"])
        sm = smoke_alignment(ST)
        results["smoke"]["alignment"] = sm
        log(f"[SMOKE 1-3] B-anchored lag<=2 alignment n={sm['n_aligned']:,} (brief: 767,695); gap p25 {sm['gap_p25_pct']:+.3f}% med {sm['gap_median_pct']:+.3f}% "
            f"p75 {sm['gap_p75_pct']:+.3f}% positive {sm['gap_positive_share']*100:.1f}% (brief: -0.243 / -0.018 / +0.241 / 49.0%); "
            f"|gap| > {sm['floor_pct']:.4f}%: {sm['n_abs_gap_gt_floor']:,} (ratio-form {sm['n_ratio_gt_floor']:,}; brief 13,717), > 0.5%: {sm['n_gt_0p5pct']:,} (4,621), > 1%: {sm['n_gt_1pct']:,} (1,094)")
    for k in needed:
        rc = smoke_reconstruction(k)
        results["recon"][k] = rc
        log(f"[SMOKE 4 / bug-class iii+v] {k}: input-side recon rel err median {rc['median_rel_err_all']:.4e} (fee {rc['fee']:.4e}), within 1e-3 {rc['share_within_1e3_all']*100:.1f}%, "
            f"|err-fee|<1e-5 {rc['share_at_fee_1e5_all']*100:.1f}%, p99 {rc['p99_all']:.2e}; cell-crossings {rc['cell_cross_share']*100:.1f}% EXCLUDED -> median {rc['median_rel_err_nocross']:.6e} p99 {rc['p99_nocross']:.2e} "
            f"|err-fee|<1e-5 {rc['share_at_fee_1e5_nocross']*100:.2f}%; "
            f"output-side median {rc['output_side_median_rel_err_nocross']:.1e}; tick identity mismatch {rc['tick_identity_mismatch_share']*100:.3f}%  fee_convention_ok={rc['fee_convention_ok']}")
        assert rc["fee_convention_ok"], f"fee convention / decimals check FAILED for {k}"
    # ---- arms
    for a in arm_keys:
        if not arm_available(a):
            log(f"\n[arm {a}] SKIPPED -- pool data not on disk: " + ", ".join(k for cyc in ARMS[a]['cycles'].values() for k, _ in cyc if not (DATA / k / 'block.npy').exists()))
            results["arms"][a] = dict(skipped=True)
            continue
        log(f"\n================ ARM {a}: {ARMS[a]['label']} ================")
        ensure_loaded(sorted({k for cyc in ARMS[a]["cycles"].values() for k, _ in cyc} | {PRICE_POOL}))
        _SIG_CACHE.clear()
        R = run_arm(a, ST, G)
        SIG = _SIG_CACHE[a]
        pe = R["persistence"]
        log(f"  state blocks {R['n_state_blocks']:,}, blocks with a profitable cycle (Wang Thm 1) {R['n_opp_blocks']:,}, episode entries {R['n_entries']:,}")
        log(f"  episode persistence: state-blocks median {pe['state_blocks_median']:.0f} p90 {pe['state_blocks_p90']:.0f}; block span median {pe['block_span_median']:.0f} p90 {pe['block_span_p90']:.0f}; "
            f"single-block episodes {pe['share_single_block']*100:.1f}%, span > 10 blocks {pe['share_span_gt_10']*100:.1f}%")
        ss = R["signal_stats"]
        log(f"  signal-state sizing: delta* median ${ss['delta_star_median_usd']:,.0f}, executable (capped) median ${ss['delta_exec_median_usd']:,.0f}; gross/opportunity median ${ss['gross_median_usd']:,.2f} "
            f"p90 ${ss['gross_p90_usd']:,.2f} max ${ss['gross_max_usd']:,.2f}; sum uncapped ${ss['gross_uncapped_sum']:,.0f} capped ${ss['gross_capped_sum']:,.0f} "
            f"(truncated ${ss['truncated_by_caps']:,.0f}); tick-spacing cap binds {ss['cap_leg_binding_rate']*100:.1f}%, capital cap binds {ss['cap_capital_binding_rate']*100:.1f}%; "
            f"entries with a zero-liquidity pool state (untradeable, gross forced to 0): {ss['n_zero_liquidity_states']}")
        for sc_name, S in R["scenarios"].items():
            log(f"  [{sc_name:11s}] submitted {S['n_submitted']:6d} success {S['n_success']:6d} revert {S['n_revert']:6d} | gross(success) ${S['gross_success']:>12,.2f} gas(success) ${S['gas_success']:>10,.2f} "
                f"revert tax ${S['revert_tax']:>10,.2f} | NET ${S['net_total']:>+12,.2f} | signal-est gross of submitted ${S['gross_signal_submitted']:,.2f} | gap gone at fill {S['closed_at_fill_rate']*100:.1f}% | median gas/attempt ${S['gas_median_usd']:.2f}")
            tag = "" if S["gradeable"] else " [NOT gradeable, diagnostic]"
            log("    " + lp.fmt_gate(S["gate"], f"{a} {sc_name} full{tag}"))
            log("    " + lp.fmt_gate(S["fluke"], f"{a} {sc_name} fluke (ex {S['fluke'].get('excluded_year')}){tag}"))
            log(f"    breakeven MEV-auction share (private bundle, no revert cost): {S['breakeven_auction_share']*100:.1f}% of gross could be bid away before successes stop covering gas")
            if S["gradeable"]:
                log(fmt_years_arb(S["by_year"]))
                if "fill_state_staleness_blocks" in S:
                    log("    fill-state staleness of successes (blocks since each pool's last swap): " + "; ".join(f"{k}: median {v['median']:.0f} p90 {v['p90']:.0f} >100 blocks {v['share_gt_100']*100:.0f}%" for k, v in S["fill_state_staleness_blocks"].items()))
        nets = [R["scenarios"][s]["net_total"] for s in ("ZERO_COST", "OPTIMISTIC", "TYPICAL", "PESSIMISTIC")]
        mono = all(nets[i] >= nets[i + 1] - 1e-9 for i in range(3))
        log(f"  [bug-class vii] cost monotonicity ZERO_COST >= OPTIMISTIC >= TYPICAL >= PESSIMISTIC: {[round(x, 2) for x in nets]} -> {'OK' if mono else 'VIOLATED'}")
        assert mono, "cost monotonicity violated"
        T = R["scenarios"][GATE_SCENARIO]["_trades"]
        assert bool((T["fill_blocks"] > T["sig_blocks"]).all()), "same-block execution detected"
        log(f"  [bug-class i] every fill block > its signal block: True (n={len(T['sig_blocks'])}, min lag {int((T['fill_blocks'] - T['sig_blocks']).min()) if len(T['sig_blocks']) else 'n/a'})")
        # delta* cross-checks on the real signal states
        keys = SIG["keys"]; ent = np.flatnonzero(SIG["entry"])
        xc = {}
        for c, name in enumerate(SIG["names"]):
            m = SIG["dirn"][ent] == c
            if not m.any():
                continue
            legs = legs_from_states(ARMS[a]["cycles"][name], ST, {k: SIG["idx"][k][ent[m]] for k in keys})
            C = compose(legs); ds = delta_star(C["A"], C["Ap"], C["R"]); db = bisect_delta(C["A"], C["Ap"], C["R"])
            pos = ds > 0
            # entries whose excess sits at the float64 noise floor (delta* below 1e-9 of the composed reserve) carry ~zero
            # profit and only test rounding, not the maths: excluded from the tolerance test, counted explicitly
            ok = ds > 1e-9 * C["A"]
            xc[name] = dict(n=int(ok.sum()), n_noise_floor_excluded=int((pos & ~ok).sum()),
                            max_rel_diff_bisection=float(np.max(np.abs(ds[ok] / db[ok] - 1))) if ok.any() else 0.0,
                            max_rel_diff_direct=float(np.max(np.abs(cycle_out(C["A"][ok], C["Ap"][ok], C["R"], ds[ok]) / direct_out([{**lg, "s": lg["s"][ok], "L": lg["L"][ok]} for lg in legs], ds[ok]) - 1))) if ok.any() else 0.0,
                            all_delta_star_positive=bool(pos.all()),
                            gross_usd_of_excluded=float(((cycle_out(C["A"], C["Ap"], C["R"], ds) - ds)[pos & ~ok]).sum() / 10 ** ARMS[a]["start_dec"]))
        R["delta_star_crosscheck"] = xc
        log(f"  [sizing cross-check] closed-form delta* vs Zhang bisection / composed vs direct leg-by-leg: {json.dumps(xc)}")
        assert all(v["max_rel_diff_bisection"] < 1e-6 and v["max_rel_diff_direct"] < 1e-9 for v in xc.values()), "sizing cross-check failed"
        # capture control
        cc = capture_control(a, ST, SIG, T)
        R["capture_control"] = cc
        np.save(RES / f"atomic_pair_blocks_{a}.npy", (T["sig_blocks"][cc["_atomic_b1"]] + 1).astype(np.int64))   # input to --measure-arb-gas
        log(f"  [bug-class iv, capture control] of {cc['n_entries']:,} gross opportunities: atomic router/searcher pair in b+1 {cc['atomic_pair_in_b1']*100:.1f}% (b+1 or b+2 {cc['atomic_pair_in_b1_or_b2']*100:.1f}%), "
            f"any swap in b+1 {cc['any_swap_in_b1']*100:.1f}%, gap gone at b+1 {cc['gap_closed_at_b1']*100:.1f}%, by b+2 {cc['gap_closed_by_b2']*100:.1f}%"
            + (f"; of the {cc['submitted_n']} TYPICAL-submitted: atomic pair in b+1 {cc['submitted_atomic_pair_in_b1']*100:.1f}%, gap gone {cc['submitted_gap_closed_at_b1']*100:.1f}%, success {cc['submitted_success_rate']*100:.1f}%" if "submitted_n" in cc else ""))
        # profit-size profile of the successes (is the residual real money or dust?)
        suc = T["success"]
        if suc.any():
            nets = T["net"][suc]
            log(f"  [residual profile] {suc.sum()} successful fills: net median ${np.median(nets):.2f} p90 ${np.percentile(nets, 90):.2f} max ${nets.max():.2f}; "
                f"executable size median ${np.median(T['dexec_fill'][suc]):,.0f}; top-10 fills = {np.sort(nets)[-10:].sum() / nets.sum() * 100:.0f}% of gross-success net")
        # ---- sensitivities (TYPICAL only), each a full re-run of the engine with one switch changed
        sens = {}
        for label, opts in [("strict cell cap (no uninitialised-tick assumption)", dict(cap_mode="cell")),
                            ("non-atomic sizing (size fixed at signal, pushed through fill)", dict(size_at="signal")),
                            ("revert tax 0% (private bundles)", dict(revert_frac=0.0)),
                            ("revert tax 100%", dict(revert_frac=1.0)),
                            ("latency 2 blocks", dict(latency=2)),
                            ("specialist gas model 21k + 90k/leg + 20k (ASSUMED units)", dict(gas_model="specialist")),
                            ("REAL pure 2-hop arb tx gasUsed (receipts, per-year median), r50 priority", dict(gas_model="measured_arb_units")),
                            ("REAL pure 2-hop arb gasUsed + receipt priority (LOWER bound on bid)", dict(gas_model="measured_arb")),
                            ("PLACEBO bug-class i: same-block fill = free top-of-block (NOT gradeable)", dict(same_block_placebo=True))]:
            if opts.get("gas_model", "").startswith("measured_arb") and G["arb"] is None:
                log(f"  [sens] {label:62s} SKIPPED (run --measure-arb-gas first)")
                continue
            RR = run_arm(a, ST, G, opts)
            S = RR["scenarios"][GATE_SCENARIO]
            g = S["gate"]
            f = S["fluke"]
            sens[label] = dict(opts=opts, n_submitted=S["n_submitted"], n_success=S["n_success"], net_total=S["net_total"], gate=strip_private(g), fluke=strip_private(f),
                               by_year=strip_private(S["by_year"]), pessimistic_net=RR["scenarios"]["PESSIMISTIC"]["net_total"], pessimistic_clears=bool(RR["scenarios"]["PESSIMISTIC"]["gate"]["clears"]))
            log(f"  [sens] {label:62s} submitted {S['n_submitted']:6d} success {S['n_success']:6d} NET ${S['net_total']:>+11,.2f}  Sharpe {g['sharpe_point']:+.2f} [{g['sharpe_lo']:+.2f},{g['sharpe_hi']:+.2f}] PF {g['pf_point']:.3f} [{g['pf_lo']:.3f},{g['pf_hi']:.3f}] {'PASS' if g['clears'] else 'FAIL'}"
                f" | fluke ex{f.get('excluded_year')} Sharpe [{f['sharpe_lo']:+.2f},{f['sharpe_hi']:+.2f}] PF [{f['pf_lo']:.2f},{f['pf_hi']:.2f}] {'PASS' if f['clears'] else 'FAIL'} | by-year net " + " ".join(f"{y}:{v['net']:+,.0f}" for y, v in S["by_year"].items()) + f" | PESSIMISTIC net ${RR['scenarios']['PESSIMISTIC']['net_total']:+,.0f}")
        RR = run_arm(a, ST, G, dict(reentry="refresh"))
        S = RR["scenarios"][GATE_SCENARIO]; g = S["gate"]
        sens["refresh re-entry rule (re-fire once every pool has swapped since our fill)"] = dict(opts=dict(reentry="refresh"), n_entries=RR["n_entries"], n_submitted=S["n_submitted"], n_success=S["n_success"], net_total=S["net_total"], gate=strip_private(g), fluke=strip_private(S["fluke"]))
        log(f"  [sens] {'refresh re-entry rule':62s} entries {RR['n_entries']:6d} submitted {S['n_submitted']:6d} success {S['n_success']:6d} NET ${S['net_total']:>+11,.2f}  Sharpe {g['sharpe_point']:+.2f} [{g['sharpe_lo']:+.2f},{g['sharpe_hi']:+.2f}] PF {g['pf_point']:.3f} [{g['pf_lo']:.3f},{g['pf_hi']:.3f}] {'PASS' if g['clears'] else 'FAIL'}")
        R["sensitivities"] = sens
        # daily series to CSV for the gate scenario
        res = R["scenarios"][GATE_SCENARIO]["_res"]
        with open(RES / f"daily_{a}_{GATE_SCENARIO}.csv", "w") as f:
            f.write("day_utc,pnl_usd,ret,n_trades\n")
            for d, p, r, n in zip(res["days"], res["pnl"], res["ret"], res["n_trades"]):
                f.write(f"{dt.datetime.fromtimestamp(int(d), dt.timezone.utc):%Y-%m-%d},{p:.4f},{r:.8f},{int(n)}\n")
        # verdict
        S = R["scenarios"][GATE_SCENARIO]
        R["verdict"] = dict(clears_full=bool(S["gate"]["clears"]), clears_fluke=bool(S["fluke"]["clears"]), CONFIRMED=bool(S["gate"]["clears"] and S["fluke"]["clears"]),
                            pessimistic_clears=bool(R["scenarios"]["PESSIMISTIC"]["gate"]["clears"] and R["scenarios"]["PESSIMISTIC"]["fluke"]["clears"]))
        log(f"  VERDICT {a}: TYPICAL full {'PASS' if R['verdict']['clears_full'] else 'FAIL'}, fluke {'PASS' if R['verdict']['clears_fluke'] else 'FAIL'} -> "
            f"{'CONFIRMED-eligible' if R['verdict']['CONFIRMED'] else 'NOT confirmed'}; PESSIMISTIC {'PASS' if R['verdict']['pessimistic_clears'] else 'FAIL'}")
        results["arms"][a] = strip_private(R)
        (RES / "results.json").write_text(json.dumps(strip_private(results), indent=1))
        (RES / "run.log").write_text("\n".join(_log_lines))
    log(f"\n[done] {time.time() - t0:.0f} s")
    (RES / "results.json").write_text(json.dumps(strip_private(results), indent=1))
    (RES / "run.log").write_text("\n".join(_log_lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", default=None, help="comma-separated pool keys to fetch (verified, chunked, resumable; reused puller)")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--head", type=int, default=25929241, help="fixed head block (same as the LP fetch)")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--arms", default="primary,triangle,usdt_tier,wbtc_triangle")
    ap.add_argument("--measure-arb-gas", action="store_true", help="receipts of real atomic two-pool arb txs (needs atomic_pair_blocks_primary.npy from a --run)")
    args = ap.parse_args()
    if args.measure_arb_gas:
        measure_arb_gas("primary")
        return
    if args.fetch:
        for k in [k for k in args.fetch.split(",") if k]:
            log(f"[fetch] {k} {POOLS[k]['address']}  live check: {lp.verify_pool_live(k)}")
            lp.fetch_pool(k, workers=args.workers, head=args.head)
        return
    if args.run:
        run_all([a for a in args.arms.split(",") if a])


if __name__ == "__main__":
    main()
