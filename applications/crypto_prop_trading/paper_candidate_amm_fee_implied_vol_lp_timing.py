#!/usr/bin/env python
"""AMM Fee-Implied Volatility vs Realized Volatility -- LP timing (full-rigor empirical test).

PAPER / RULE
    Bichuch & Feinstein, "The Price of Liquidity: Implied Volatility of Automated Market Maker Fees",
    arXiv:2509.23222 (submitted 2025-09-27).  LVR benchmark: Milionis, Moallemi, Roughgarden & Zhang --
    for a constant-product (v2 / full-range v3) pool the LVR rate is sigma^2/8 per unit of pool value per
    unit of time.  Setting the realised fee stream equal to that LVR rate and inverting gives a
    *fee-implied volatility*  sigma_imp = sqrt(8 f)  where f is the ANNUALISED fee rate earned per unit
    of pool value.  The rule tested here: be an LP only while sigma_imp exceeds the causally-measured
    realised volatility of the pair (i.e. only while the pool over-compensates the LP for the variance
    the LP actually bears); otherwise stand aside in the pool's stable leg.

    Everything is computed at each UTC day-open t_d from data with timestamp STRICTLY BEFORE t_d.

    (1) FEE LEG      f(p,d)   = [ sum_{k=d-W+1..d} pi_k ] * 365 / W          (pi_k = the fee income of
                                calendar day k per unit of pool value = sum_i fee_usd_i / (2 L_i sqrtP_i),
                                the exact per-unit-of-full-range-liquidity accrual)
    (2) IMPLIED VOL  sigma_imp(p,d) = sqrt(8 f(p,d))                          (annualised)
    (3) REALISED VOL sigma_real(p,d) = sqrt( sum of the W prior daily realised variances * 365 / W ),
                                each daily RV = sum of squared 1-minute log returns of the matching
                                Binance series (ETHUSDT / BTCUSDT / USDCUSDT / the ETH-quoted BTC cross)
    (4) SIGNAL       VRP(p,d) = sigma_imp/sigma_real - 1
    (5) POSITION     VRP > theta  ->  hold a FULL-RANGE LP position of `capital` for that day
                     else          ->  hold none and park in the pool's stable leg (0%; an Aave-credited
                                       variant is run and disclosed separately)
    (6) P&L          fee income + change in position value (embeds IL) - real measured Ethereum gas on
                     signal transitions only - real pool fee + exact single-tick price impact on the
                     entry/exit rebalancing swap.  OPTIMISTIC / TYPICAL (gate) / PESSIMISTIC; ZERO_COST
                     is a reconciliation diagnostic only, never a headline.

REUSED vs BUILT FRESH  (explicit, per the brief)
    REUSED verbatim from paper_candidate_concentrated_liquidity_optimal_range_lp.py (imported as `lp`):
        load_table / build_table, daily_inputs (pi, sigma2, mark, valid), POOLS, COST_SCENARIOS,
        _gas_tables + load_fee_history (the REAL measured-gasUsed + eth_feeHistory cost model),
        load_aave_daily, tick_sqrt / unit_amounts / snap_range / swap_impact, sharpe / pf /
        block_bootstrap / gate / fluke / by_year / excess_vs / yr_of, MIN_TICK / MAX_TICK / LN_TICK.
    PORTED (copy with documented deltas) : simulate_timing() below is a port of lp.simulate restricted
        to a full-range position (which can never go out of range, so the whole exit/re-mint machinery is
        dropped) plus ONE behavioural addition lp.simulate does not have: on a stand-aside the holdings
        are additionally swapped into the pool's stable leg ("park"), at real swap cost and gas.  The port
        is RECONCILED against lp.simulate in the bug harness: with hold == True on every day it must
        reproduce lp.simulate(TauReset(tau=None)) equity-for-equity.
    BUILT FRESH: the fee-implied-vol signal, the Binance 1-minute realised-vol leg, the placebo /
        control suite, the fee-tier rotation arm, the DVOL variance-premium distinctness check.
    NOT USED: problem7_statarb_*/cost_model.py (a CEX taker/maker model -- wrong venue, there is no CEX
        leg in this candidate).

Run:  python paper_candidate_amm_fee_implied_vol_lp_timing.py --run
      python paper_candidate_amm_fee_implied_vol_lp_timing.py --run --quick     (dev)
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
import paper_candidate_concentrated_liquidity_optimal_range_lp as lp  # noqa: E402  (REUSED, see docstring)

ROOT = lp.ROOT
DATA = lp.DATA
RES = HERE / "results_amm_fee_implied_vol_lp"
RES.mkdir(exist_ok=True)
DVOL_ETH = ROOT / "applications" / "problem19_mot_bridge" / "data_crypto" / "dvol_eth_daily.json"
DVOL_BTC = ROOT / "applications" / "problem19_mot_bridge" / "data_crypto" / "dvol_btc_daily.json"

_log_lines: list[str] = []


def log(s: str = "") -> None:
    s = str(s)
    print(s, flush=True)
    _log_lines.append(s)


# --------------------------------------------------------------------------- pools
# WBTC_USDC_030 is not in lp.POOLS (its table was built by the delta-hedged script with usd_leg="t1").
POOLS = {
    "USDC_WETH_005": dict(lp.POOLS["USDC_WETH_005"], stable_leg=0, ref=("ETHUSDT", None), park="stable",
                          role="PRIMARY (gate pool)"),
    "USDC_WETH_030": dict(lp.POOLS["USDC_WETH_030"], stable_leg=0, ref=("ETHUSDT", None), park="stable",
                          role="fee-tier rotation counterparty"),
    "WBTC_WETH_030": dict(lp.POOLS["WBTC_WETH_030"], stable_leg=1, ref=("BTCUSDT", "ETHUSDT"), park="bundle",
                          role="second pair (no stable leg -> beta-matched bundle park)"),
    "WBTC_USDC_030": dict(address="0x99ac8ca7087fa4a2a1fb6357269965a2014abc35", fee_ppm=3000, spacing=60, d0=8, d1=6,
                          t0="WBTC", t1="USDC", usd="t1", stable_leg=1, ref=("BTCUSDT", None), park="stable",
                          role="independent second asset"),
    "USDC_USDT_001": dict(lp.POOLS["USDC_USDT_001"], stable_leg=0, ref=("USDCUSDT", None), park="stable",
                          role="near-zero-vol NEGATIVE CONTROL"),
}
for _k, _v in POOLS.items():
    lp.POOLS.setdefault(_k, {}).update(_v)          # lp.load_table / lp.daily_inputs read lp.POOLS[key]

DAY = 86_400
PRIMARY = "USDC_WETH_005"
CAPITAL = 250_000.0                 # BRUTAL gate 10: the graded tier
CAP_TIERS = [10_000.0, 50_000.0, 250_000.0, 1_000_000.0, 5_000_000.0]
W_PRIMARY = 7
W_GRID = [7, 14, 30]
THETA_PRIMARY = 0.0
GATE_SCENARIO = "TYPICAL"
BOOT_L, BOOT_B, SEED = 30, 5000, 20260910
N_PLACEBO = 400


# --------------------------------------------------------------------------- Binance 1-minute realised variance
def _load_1m(sym: str) -> tuple[np.ndarray, np.ndarray]:
    z = np.load(DATA / f"binance_1m_full_{sym}.npz")
    return (z["open_ms"] // 1000).astype(np.int64), z["close"].astype(np.float64)


_RV_CACHE: dict = {}


def daily_rv(ref: tuple[str, str | None]) -> dict[int, float]:
    """UTC-day realised variance from Binance 1-minute closes.  The squared log return of bar k is assigned to the
    day containing bar k's OPEN; a bar opening at 23:59 closes exactly at the next day-open, so RV[day] is complete
    at (and not before) day+1's open -- which is exactly when the rule is allowed to use it (bug-class: look-ahead).
    ref=(sym, None) -> sym's own returns; ref=(a, b) -> the cross log(a/b) (the pool's true price process for
    WBTC/WETH)."""
    if ref in _RV_CACHE:
        return _RV_CACHE[ref]
    a, b = ref
    ta, ca = _load_1m(a)
    if b is None:
        t, lp_ = ta, np.log(ca)
    else:
        tb, cb = _load_1m(b)
        t, ia, ib = np.intersect1d(ta, tb, return_indices=True)
        lp_ = np.log(ca[ia]) - np.log(cb[ib])
    r2 = np.diff(lp_) ** 2
    dayb = (t[1:] // DAY) * DAY
    ok = np.isfinite(r2)
    d, inv = np.unique(dayb[ok], return_inverse=True)
    rv = np.bincount(inv, weights=r2[ok])
    out = dict(zip(d.tolist(), rv.tolist()))
    _RV_CACHE[ref] = out
    return out


# --------------------------------------------------------------------------- the signal
def build_signal(T: dict, D: dict, W: int, rv_source: str = "binance", shift: int = 0) -> dict:
    """sigma_imp, sigma_real and VRP on the pool's decision-day grid.  Returns arrays aligned to D['days'];
    entries that cannot be formed causally are NaN.

    shift=0 is the CAUSAL rule (window ends strictly at the day-open).  shift>0 deliberately slides the window
    `shift` days into the FUTURE and is used ONLY as a look-ahead sentinel: if the causal build were secretly
    peeking, the sentinel would not differ from it (see the bug-class section of the run)."""
    p = T["pool"]
    days = D["days"]; n = len(days)
    pi = np.asarray(D["pi"], float)                 # pi[k] = fee income of calendar day [days[k-1], days[k]) per unit pool value
    cs = np.concatenate([[0.0], np.cumsum(pi)])
    rv = daily_rv(p["ref"]) if rv_source == "binance" else None
    s2 = np.asarray(D["sigma2"], float)             # pool's own 1-minute RV (robustness source only)
    cs2 = np.concatenate([[0.0], np.cumsum(s2)])
    f = np.full(n, np.nan); sr = np.full(n, np.nan)
    for d in range(n):
        e = d + shift                               # window ends at day-index e (e == d is the causal rule)
        if d < W or e < W or e >= n or not D["valid"][d]:
            continue
        f[d] = (cs[e + 1] - cs[e + 1 - W]) * 365.0 / W          # pi[e-W+1..e] = [days[e-W], days[e])
        if rv_source == "binance":
            acc = 0.0; ok = True
            for k in range(1, W + 1):
                v = rv.get(int(days[e]) - k * DAY)
                if v is None:
                    ok = False; break
                acc += v
            if ok:
                sr[d] = math.sqrt(acc * 365.0 / W)
        else:
            sr[d] = math.sqrt(max(cs2[e + 1] - cs2[e + 1 - W], 0.0) * 365.0 / W)
    si = np.sqrt(np.clip(8.0 * f, 0.0, None))
    with np.errstate(invalid="ignore", divide="ignore"):
        vrp = si / sr - 1.0
    vrp[~np.isfinite(vrp)] = np.nan
    return dict(f=f, sigma_imp=si, sigma_real=sr, vrp=vrp, W=W, rv_source=rv_source)


def hold_from_vrp(vrp: np.ndarray, theta) -> tuple[np.ndarray, int]:
    """Boolean hold schedule + the first day on which a decision can be made.  theta may be a scalar or an
    already-causal per-day array."""
    ok = np.isfinite(vrp)
    d0 = int(np.argmax(ok)) if ok.any() else len(vrp)
    th = np.full(len(vrp), float(theta)) if np.isscalar(theta) else np.asarray(theta, float)
    hold = ok & np.isfinite(th) & (vrp > th)
    return hold, d0


def expanding_theta(vrp: np.ndarray, q: float = 50.0, min_n: int = 90) -> np.ndarray:
    """Causal expanding-window quantile of VRP: theta_d uses only VRP values from days strictly before d."""
    out = np.full(len(vrp), np.nan)
    buf: list[float] = []
    for d in range(len(vrp)):
        if len(buf) >= min_n:
            out[d] = float(np.percentile(buf, q))
        if np.isfinite(vrp[d]):
            buf.append(float(vrp[d]))
    return out


# --------------------------------------------------------------------------- simulator (PORT of lp.simulate)
def simulate_timing(T: dict, D: dict, hold: np.ndarray, d_start: int, sc_name: str, capital: float,
                    gasinfo: dict, fees: dict, park: str = "stable", aave: dict | None = None,
                    opts: dict | None = None) -> dict:
    """Swap-level simulation of the full-range LP timing rule under one cost scenario.

    PORT of lp.simulate.  Deltas, all deliberate and listed here:
      (i)   the position is always FULL RANGE, so it can never exit its range: lp.simulate's find_exit /
            on_exit / trigger machinery is dropped (pol.trigger would return all-False anyway).
      (ii)  a stand-aside additionally swaps the holdings into the pool's park leg ("stable": 100% of the
            stable token; "bundle": 50/50 by value, which keeps the LP's beta and isolates fee-vs-IL),
            paying the real pool fee + exact single-tick impact + the swap's gas.  lp.simulate's "no_lp"
            leaves the burned tokens as they are; that is the whole reason for the port.
      (iii) entries/exits are counted so the gas wall is a headline diagnostic.
      (iv)  optional Aave USDC credit on parked capital (disclosed variant, park="stable" only).
    Everything else -- gas model, fee accrual with the L_own/(L_active+L_own) dilution denominator, the
    half-open in-range test, mint/burn/rebalance mechanics, the 1-block execution lag, the bankruptcy
    guard -- is byte-for-byte the same logic, and the bug harness reconciles the two implementations.
    """
    opts = opts or {}
    sc = lp.COST_SCENARIOS[sc_name]
    p = T["pool"]; d0, d1 = p["d0"], p["d1"]; fee_tier = p["fee_ppm"] / 1e6; spacing = p["spacing"]
    ts = T["ts"]; blk = T["block"]; tick = T["tick"]; liq = T["liq"]; f0 = T["fee0"]; f1 = T["fee1"]
    sq = T["sqrtp"]; u0 = T["usd0"]; u1 = T["usd1"]
    N = len(ts)
    days = D["days"]; mark = D["mark"]; ndays = len(days)
    lat = sc["latency"]
    BANKRUPT_FRAC, SWAP_SKIP_FRAC = 0.005, 0.005
    stable = p["stable_leg"]
    # gas is paid in ETH: pools whose token1 is WETH carry the ETH price in usd1 by construction, the rest look it up
    if p["t1"] == "WETH":
        eth_usd_at = lambda j: float(u1[j])                                    # noqa: E731
    else:
        eth_usd_at = lambda j: fees["eth_price_lookup"](int(blk[j]))           # noqa: E731

    def gas_price_gwei(t):
        k = int(np.searchsorted(gasinfo["ts"], t, side="right") - 1); k = max(k, 0)
        base = gasinfo["base"][k]
        if sc["prio"] is None:
            return base if base > 0 else gasinfo["r25"][k]
        return base + gasinfo[f"r{sc['prio']}"][k]

    def gas_usd(t, legs, j):
        if sc["gas_pct"] is None:
            return 0.0
        ep = fees["epoch_for"](t)
        units = sum(fees["gas_units"][ep][leg][sc["gas_pct"]] for leg in legs)
        return units * gas_price_gwei(t) * 1e-9 * eth_usd_at(j)

    rebalance_only = bool(opts.get("rebalance_only", False))
    st = dict(h0=0.0, h1=0.0, fee0=0.0, fee1=0.0, cash=0.0, pos=None, il_real=0.0, bankrupt_day=None, synth=False)
    acc = dict(fees=0.0, gas=0.0, swapcost=0.0, n_rebal=0, n_entry=0, n_exit=0, share_w=0.0, share_fw=0.0,
               aave_credit=0.0)
    eq = np.full(ndays, np.nan); c_fees = np.zeros(ndays); c_gas = np.zeros(ndays); c_swap = np.zeros(ndays)
    c_il = np.zeros(ndays); c_aave = np.zeros(ndays)
    inpos = np.zeros(ndays, bool); nolp = np.zeros(ndays, bool); n_rebal = np.zeros(ndays, int)

    def holdings_value(j):
        v = (st["h0"] + st["fee0"]) * float(u0[j]) + (st["h1"] + st["fee1"]) * float(u1[j]) + st["cash"]
        if st["pos"] is not None:
            a0, a1 = lp.unit_amounts(st["pos"]["tl"], st["pos"]["th"], float(sq[j]))
            L = st["pos"]["L"]
            v += L * a0 / 10 ** d0 * float(u0[j]) + L * a1 / 10 ** d1 * float(u1[j])
        return v

    def il_open(j):
        if st["pos"] is None:
            return 0.0
        P = st["pos"]; a0, a1 = lp.unit_amounts(P["tl"], P["th"], float(sq[j]))
        vpos = P["L"] * a0 / 10 ** d0 * float(u0[j]) + P["L"] * a1 / 10 ** d1 * float(u1[j])
        vb = P["b0"] * float(u0[j]) + P["b1"] * float(u1[j])
        return vpos - vb

    def accrue(i, k):
        if st["pos"] is None or k < i:
            return
        P = st["pos"]; sl = slice(i, k + 1)
        tk = tick[sl]
        m = (tk >= P["tl"]) & (tk < P["th"])
        if not m.any():
            return
        L = P["L"]
        den = liq[sl].astype(np.float64) + L
        sh = np.where(m, L / den, 0.0)
        e0 = float(np.dot(f0[sl].astype(np.float64), sh)); e1 = float(np.dot(f1[sl].astype(np.float64), sh))
        st["fee0"] += e0; st["fee1"] += e1
        acc["fees"] += e0 * float(u0[k]) + e1 * float(u1[k])
        fw = f0[sl].astype(np.float64) * float(u0[k]) + f1[sl].astype(np.float64) * float(u1[k])
        acc["share_w"] += float(np.dot(fw, sh)); acc["share_fw"] += float(np.dot(fw, (sh > 0).astype(np.float64)))

    def burn(j):
        if st["pos"] is None:
            return
        P = st["pos"]; a0, a1 = lp.unit_amounts(P["tl"], P["th"], float(sq[j]))
        st["h0"] += P["L"] * a0 / 10 ** d0; st["h1"] += P["L"] * a1 / 10 ** d1
        st["il_real"] += il_open(j)
        st["h0"] += st["fee0"]; st["h1"] += st["fee1"]; st["fee0"] = st["fee1"] = 0.0
        st["pos"] = None

    def settle_cash(j):
        if st["cash"] >= 0:
            return
        U0, U1 = float(u0[j]), float(u1[j])
        owed = -st["cash"]
        if p["t1"] == "WETH" and st["h1"] * U1 >= owed:
            st["h1"] -= owed / U1
        elif st["h0"] * U0 >= owed:
            st["h0"] -= owed / U0
        elif st["h1"] * U1 >= owed:
            st["h1"] -= owed / U1
        else:
            V = st["h0"] * U0 + st["h1"] * U1
            f = max(0.0, 1.0 - owed / V) if V > 0 else 0.0
            st["h0"] *= f; st["h1"] *= f
        st["cash"] = 0.0

    def rebalance_to(j, w0, t, charge_gas=True):
        settle_cash(j)
        U0, U1 = float(u0[j]), float(u1[j])
        V = st["h0"] * U0 + st["h1"] * U1
        if V <= 0:
            return False
        x = st["h0"] * U0 - w0 * V
        X = abs(x)
        if X / V < SWAP_SKIP_FRAC:
            return False
        sell0 = x > 0
        imp = lp.swap_impact(X, sell0, float(sq[j]), float(liq[j]), U0, U1, d0, d1)
        cost = X * (fee_tier * sc["fee_mult"] + imp * sc["imp_mult"])
        g = gas_usd(t, ["pool_swap_tx"], j) if charge_gas else 0.0
        acc["swapcost"] += cost; acc["gas"] += g
        V2 = max(V - cost - g, 0.0)
        st["h0"] = w0 * V2 / U0; st["h1"] = (1.0 - w0) * V2 / U1
        return True

    def mint(j, tl, th, t, legs_gas):
        U0, U1 = float(u0[j]), float(u1[j]); s = float(sq[j])
        a0u, a1u = lp.unit_amounts(tl, th, s)
        a0h, a1h = a0u / 10 ** d0, a1u / 10 ** d1
        v_unit = a0h * U0 + a1h * U1
        g = gas_usd(t, legs_gas, j)
        acc["gas"] += g; st["cash"] -= g
        settle_cash(j)
        rebalance_to(j, a0h * U0 / v_unit, t)
        V = st["h0"] * U0 + st["h1"] * U1
        if V <= 0:
            st["pos"] = None; return
        L = min(st["h0"] / a0h if a0h > 0 else float("inf"), st["h1"] / a1h if a1h > 0 else float("inf"))
        if not np.isfinite(L) or L <= 0:
            st["pos"] = None; return
        st["pos"] = dict(L=L, tl=tl, th=th, c=int(tick[j]), b0=L * a0h, b1=L * a1h, mint_idx=j)
        st["h0"] -= L * a0h; st["h1"] -= L * a1h
        acc["n_rebal"] += 1

    def exec_idx(j):
        b = int(blk[j])
        target = np.int32(b + lat - 1) if lat < 2 else np.int32(b + lat)
        k = int(np.searchsorted(blk, target, side="right") - 1)
        return max(k, j)

    def full_range(j):
        return lp.snap_range(float(tick[j]), 1e9, 1e9, spacing)

    # ---- start
    j0 = int(mark[d_start])
    if j0 < 0:
        raise RuntimeError("no valid decision day")
    if stable == 0:
        st["h0"] = capital / float(u0[j0])
    else:
        st["h1"] = capital / float(u1[j0])
    eq[d_start] = holdings_value(j0)
    day_cost_base = dict(acc); last_il = 0.0
    k = exec_idx(j0)
    if hold[d_start]:
        if rebalance_only:
            rebalance_to(k, 0.5, int(ts[k])); st["synth"] = True; acc["n_entry"] += 1
        else:
            tl, th = full_range(k)
            mint(k, tl, th, int(ts[k]), ["mint_new_position"])
            acc["n_entry"] += 1
        i = k + 1
    else:
        nolp[d_start] = True
        i = j0 + 1
    for d in range(d_start, ndays - 1):
        day_end = int(mark[d + 1])
        accrue(i, day_end); i = max(i, day_end + 1)
        jm = day_end
        # Aave credit on parked stable capital for the day just ended (disclosed variant only)
        if aave is not None and st["pos"] is None and park == "stable":
            fac = aave.get(int(days[d]))
            if fac:
                hv = st["h0"] if stable == 0 else st["h1"]
                cr = hv * (fac - 1.0)
                if stable == 0:
                    st["h0"] += cr
                else:
                    st["h1"] += cr
                acc["aave_credit"] += cr * (float(u0[jm]) if stable == 0 else float(u1[jm]))
        eq[d + 1] = holdings_value(jm)
        il_now = st["il_real"] + il_open(jm)
        c_fees[d + 1] = acc["fees"] - day_cost_base["fees"]; c_gas[d + 1] = acc["gas"] - day_cost_base["gas"]
        c_swap[d + 1] = acc["swapcost"] - day_cost_base["swapcost"]
        c_aave[d + 1] = acc["aave_credit"] - day_cost_base["aave_credit"]
        n_rebal[d + 1] = acc["n_rebal"] - day_cost_base["n_rebal"]
        c_il[d + 1] = il_now - last_il; last_il = il_now
        inpos[d + 1] = st["pos"] is not None
        day_cost_base = dict(acc)
        if d + 1 >= ndays - 1:
            break
        # ---- decision at t_{d+1}
        if st["bankrupt_day"] is not None:
            nolp[d + 1] = True
            continue
        k = exec_idx(jm)
        if holdings_value(k) < BANKRUPT_FRAC * capital:
            st["pos"] = None; st["h0"] = st["h1"] = st["fee0"] = st["fee1"] = 0.0; st["cash"] = 0.0
            st["bankrupt_day"] = int(d + 1); nolp[d + 1] = True
            continue
        want = bool(hold[d + 1])
        have = (st["synth"] if rebalance_only else (st["pos"] is not None))
        if rebalance_only:
            # CONSTANT-MIX CONTROL: never actually an LP, but rebalance to 50/50 on exactly the days the rule
            # would have entered or exited.  Isolates the discrete-rebalancing (volatility-harvesting) premium
            # of a 50/50 bundle from anything the LP position itself contributes.
            if want != have:
                rebalance_to(k, 0.5, int(ts[k]))
                acc["n_entry" if want else "n_exit"] += 1
                st["synth"] = want
                i = k + 1
            if not want:
                nolp[d + 1] = True
            continue
        if want and not have:
            tl, th = full_range(k)
            mint(k, tl, th, int(ts[k]), ["mint_new_position"]); acc["n_entry"] += 1
            i = k + 1
        elif have and not want:
            accrue(i, k); burn(k)
            g = gas_usd(int(ts[k]), ["burn_collect"], k); acc["gas"] += g; st["cash"] -= g; settle_cash(k)
            rebalance_to(k, 1.0 if stable == 0 else 0.0, int(ts[k])) if park == "stable" else rebalance_to(k, 0.5, int(ts[k]))
            acc["n_exit"] += 1
            i = k + 1
        if not want:
            nolp[d + 1] = True
    # ---- assemble
    m = ~np.isnan(eq)
    idx = np.where(m)[0]
    dd = days[idx]; e = eq[idx]
    pnl = np.diff(e)
    base = e[:-1]
    ret = np.where(base > 0, pnl / np.where(base > 0, base, 1.0), 0.0)
    jlast = int(mark[idx[-1]])
    return dict(days=dd[1:], equity=e[1:], pnl=pnl, ret=ret, bankrupt_day=st["bankrupt_day"],
                fees=c_fees[idx][1:], gas=c_gas[idx][1:], swapcost=c_swap[idx][1:], il=c_il[idx][1:],
                aave=c_aave[idx][1:], inpos=inpos[idx][1:], nolp=nolp[idx][1:], n_rebal=n_rebal[idx][1:],
                final_equity=float(e[-1]), start_equity=float(e[0]), scenario=sc_name, capital=capital,
                n_entry=int(acc["n_entry"]), n_exit=int(acc["n_exit"]),
                n_transitions=int(acc["n_entry"] + acc["n_exit"]),
                fees_total=float(acc["fees"]), gas_total=float(acc["gas"]), swapcost_total=float(acc["swapcost"]),
                aave_total=float(acc["aave_credit"]), il_total=float(st["il_real"] + il_open(jlast)),
                fee_share_mean=float(acc["share_w"] / acc["share_fw"]) if acc["share_fw"] > 0 else float("nan"),
                exposure=float(inpos[idx][1:].mean()))


# --------------------------------------------------------------------------- grading helpers
def grade(res: dict, label: str, brutal: bool = True) -> dict:
    g = lp.gate(res["ret"], res["pnl"], L=BOOT_L)
    g["brutal_sharpe"] = bool(g["sharpe_lo"] > 0.5)
    g["brutal_pf"] = bool(g["pf_lo"] > 1.5)
    g["clears_brutal_margin"] = bool(g["brutal_sharpe"] and g["brutal_pf"])
    g["label"] = label
    log("  " + lp.fmt_gate(g, label) + ("  [BRUTAL PASS]" if g["clears_brutal_margin"] else "  [brutal FAIL]"))
    return g


def sharpe_diff_ci(res: dict, bench: dict, L: int = BOOT_L, B: int = BOOT_B, seed: int = SEED + 11) -> dict:
    """Block-bootstrap CI on the DIFFERENCE of annualised Sharpe between two arms, resampled on the SAME
    block indices so the pair stays aligned (gate 8(b) asks for a bootstrapped difference, not an eyeball)."""
    ia = {int(t): k for k, t in enumerate(res["days"])}
    ib = {int(t): k for k, t in enumerate(bench["days"])}
    common = sorted(set(ia) & set(ib))
    a = np.array([res["ret"][ia[t]] for t in common])
    b = np.array([bench["ret"][ib[t]] for t in common])
    n = a.size
    rng = np.random.default_rng(seed)
    nb = int(math.ceil(n / L)); d = np.empty(B)
    for k in range(B):
        starts = rng.integers(0, max(1, n - L + 1), size=nb)
        idx = (starts[:, None] + np.arange(L)[None, :]).ravel()[:n]
        d[k] = lp.sharpe(a[idx]) - lp.sharpe(b[idx])
    return dict(n=int(n), sharpe_a=float(lp.sharpe(a)), sharpe_b=float(lp.sharpe(b)),
                diff_point=float(lp.sharpe(a) - lp.sharpe(b)), diff_lo=float(lp._pct(d, 2.5)),
                diff_hi=float(lp._pct(d, 97.5)), beats=bool(lp._pct(d, 2.5) > 0))


def summarise(res: dict, label: str) -> str:
    yrs = res["final_equity"] / res["start_equity"]
    return (f"    {label:34s} equity {res['start_equity']:>11,.0f} -> {res['final_equity']:>11,.0f} ({(yrs - 1) * 100:+6.1f}%)  "
            f"exposure {res['exposure'] * 100:5.1f}%  transitions {res['n_transitions']:4d}  "
            f"fees {res['fees_total']:>10,.0f}  gas {res['gas_total']:>9,.0f}  swap {res['swapcost_total']:>9,.0f}  "
            f"IL {res['il_total']:>+10,.0f}")


# --------------------------------------------------------------------------- bug harness
def bug_harness(T: dict, D: dict, gasinfo: dict, fees: dict) -> dict:
    out: dict = {}
    # (A) sqrt(8f) inversion + annualisation unit check --------------------------------------------------
    sig = 0.60
    f_ann = sig ** 2 / 8.0                                   # LVR rate per YEAR at sigma = 60% annualised
    out["invert_roundtrip_err"] = abs(math.sqrt(8.0 * f_ann) - sig)
    # a constant daily pi must annualise to pi*365 for every W (a missing 365/W would scale sigma_imp by sqrt(365/W))
    pi_c = 1e-4
    for W in (7, 14, 30):
        f_hat = (pi_c * W) * 365.0 / W
        out[f"annualisation_W{W}_ok"] = bool(abs(f_hat - pi_c * 365) < 1e-15)
    out["missing_annualisation_would_scale_sigma_by_W7"] = math.sqrt(365.0 / 7.0)
    # (B) IL sign / magnitude against a hand-computed constant-product case ------------------------------
    #     full-range v2: V(P)/V(P0) = 2 sqrt(P/P0) / (1 + P/P0) x (bundle value) -- price halves -> -5.72% vs HODL
    s0 = 2.0e4; s1 = s0 / math.sqrt(2.0)                     # sqrt-price down by sqrt(2) == price halves
    tl, th = lp.snap_range(0.0, 1e9, 1e9, 10)
    a0_0, a1_0 = lp.unit_amounts(tl, th, s0)
    a0_1, a1_1 = lp.unit_amounts(tl, th, s1)
    P0 = 1.0 / (s0 * s0); P1 = 1.0 / (s1 * s1)               # token1 per token0 in raw units (scale cancels)
    v_lp = a0_1 + a1_1 * P1
    v_hodl = a0_0 + a1_0 * P1
    out["il_halved_price_pct"] = (v_lp / v_hodl - 1.0) * 100
    out["il_analytic_pct"] = (2 * math.sqrt(0.5) / 1.5 - 1.0) * 100
    out["il_sign_negative"] = bool(v_lp < v_hodl)
    out["il_matches_analytic"] = bool(abs(out["il_halved_price_pct"] - out["il_analytic_pct"]) < 1e-6)
    _ = P0
    # (C) full-range value identity V = 2 L sqrtP -------------------------------------------------------
    L = 1e18
    a0, a1 = lp.unit_amounts(tl, th, s0)
    out["fullrange_value_over_2LsqrtP"] = float((L * a0 * s0 * s0 + L * a1) / (2 * L * s0))
    # (D) UTC day bucketing of pi: recompute one day directly from the raw tape ---------------------------
    ts = T["ts"]; days = D["days"]
    dsel = int(len(days) * 0.6)
    a = int(np.searchsorted(ts, days[dsel - 1], side="left")); b = int(np.searchsorted(ts, days[dsel], side="left"))
    sl = slice(a, b)
    fee_usd = T["fee0"][sl].astype(np.float64) * T["usd0"][sl] + T["fee1"][sl].astype(np.float64) * T["usd1"][sl]
    S = 2.0 * T["liq"][sl].astype(np.float64) * T["sqrtp"][sl] / 10 ** T["pool"]["d1"] * T["usd1"][sl]
    ok = S > 0
    direct = float((fee_usd[ok] / S[ok]).sum())
    out["pi_direct_vs_engine"] = [direct, float(D["pi"][dsel])]
    out["pi_bucketing_ok"] = bool(abs(direct - float(D["pi"][dsel])) < 1e-12 + 1e-9 * abs(direct))
    out["pi_bucket_day"] = dt.datetime.fromtimestamp(int(days[dsel]), dt.timezone.utc).strftime("%Y-%m-%d")
    out["pi_bucket_first_ts_in_window"] = int(ts[a]); out["pi_bucket_last_ts_in_window"] = int(ts[b - 1])
    out["pi_bucket_window_strictly_before_dayopen"] = bool(int(ts[b - 1]) < int(days[dsel]))
    # (E) off-by-one: shifting the window one day forward must change the answer (guards a silent no-op) --
    a2 = int(np.searchsorted(ts, days[dsel], side="left")); b2 = int(np.searchsorted(ts, days[dsel + 1], side="left"))
    sl2 = slice(a2, b2)
    fu2 = T["fee0"][sl2].astype(np.float64) * T["usd0"][sl2] + T["fee1"][sl2].astype(np.float64) * T["usd1"][sl2]
    S2 = 2.0 * T["liq"][sl2].astype(np.float64) * T["sqrtp"][sl2] / 10 ** T["pool"]["d1"] * T["usd1"][sl2]
    ok2 = S2 > 0
    out["pi_next_day"] = float((fu2[ok2] / S2[ok2]).sum())
    out["pi_offbyone_distinguishable"] = bool(abs(out["pi_next_day"] - direct) > 1e-9)
    # (F) fee-sign / token-ordering: fee0 must be zero on swaps where token0 leaves the pool ---------------
    a0c = np.asarray(np.load(DATA / T["key"] / "amount0.npy", mmap_mode="r")[:200_000], float)
    fee0c = np.asarray(T["fee0"][:200_000], float); fee1c = np.asarray(T["fee1"][:200_000], float)
    out["fee0_nonzero_only_when_amount0_in"] = bool(np.all(fee0c[a0c <= 0] == 0.0))
    out["fee0_nonzero_whenever_amount0_in"] = bool(np.all(fee0c[a0c > 0] > 0.0))
    out["fee0_and_fee1_never_both_nonzero"] = bool(not np.any((fee0c > 0) & (fee1c > 0)))
    out["frac_swaps_token0_in"] = float((a0c > 0).mean())     # must be strictly between 0 and 1: both sides occur
    out["fee_all_nonnegative"] = bool(np.all(fee0c >= 0) and np.all(fee1c >= 0))
    # usd-leg convention: the pool's designated stable/USD leg must actually price at ~1 USD
    stab = T["pool"]["stable_leg"]
    ucol = np.asarray(T["usd0" if stab == 0 else "usd1"][:200_000], float)
    out["stable_leg_median_usd_price"] = float(np.median(ucol))
    out["stable_leg_prices_at_one"] = bool(0.9 < np.median(ucol) < 1.1) if T["pool"][f"t{stab}"] in ("USDC", "USDT") \
        else None
    # (G) gas formula sanity: 1 unit at 1 gwei with ETH = $2000 -> $2e-6 --------------------------------
    out["gas_formula_1unit_1gwei_2000usd"] = 1 * 1.0 * 1e-9 * 2000.0
    return out


def reconcile_port(T: dict, D: dict, gasinfo: dict, fees: dict) -> dict:
    """simulate_timing with hold==True everywhere MUST reproduce lp.simulate(TauReset(tau=None)) -- the
    independent, already-verified implementation of a static full-range LP."""
    ref = lp.simulate(T, D, lp.TauReset(None, T["pool"]["spacing"]), GATE_SCENARIO, CAPITAL, gasinfo, fees)
    d0 = int(np.argmax(D["valid"]))
    hold = np.ones(len(D["days"]), bool)
    mine = simulate_timing(T, D, hold, d0, GATE_SCENARIO, CAPITAL, gasinfo, fees, park="stable")
    n = min(len(ref["equity"]), len(mine["equity"]))
    rel = np.abs(mine["equity"][:n] - ref["equity"][:n]) / np.maximum(np.abs(ref["equity"][:n]), 1.0)
    return dict(n=int(n), max_rel_equity_diff=float(rel.max()), final_ref=float(ref["final_equity"]),
                final_port=float(mine["final_equity"]),
                fees_ref=float(ref["fees_total"]), fees_port=float(mine["fees_total"]),
                ok=bool(rel.max() < 1e-9))


def lookahead_assert(T: dict, D: dict, sig: dict, W: int) -> dict:
    """Hard assertion on the ACTUAL timestamps of every input that enters a day's decision -- swap tape and
    Binance 1-minute bars alike.  Both are checked against the day-open instant, and the swap tape is checked
    on the true tape (searchsorted) rather than on the engine's day bins, so a bug in the bins cannot hide."""
    ts = T["ts"]; days = D["days"]
    ref = T["pool"]["ref"]
    rv = daily_rv(ref)
    bar_t, _ = _load_1m(ref[0])
    worst_fee = -10 ** 18; worst_bar_open = -10 ** 18; worst_bar_close = -10 ** 18
    n = 0; n_empty = 0
    for d in range(len(days)):
        if not np.isfinite(sig["vrp"][d]):
            continue
        n += 1
        lo = int(days[d]) - W * DAY; hi = int(days[d])
        # cast the needle to the column dtype: a Python-int needle makes NumPy up-cast the whole 11.6M-element
        # int32 column on every call (the same trap documented in lp.simulate.exec_idx)
        a = int(np.searchsorted(ts, np.int32(lo), side="left")); b = int(np.searchsorted(ts, np.int32(hi), side="left"))
        if b > a:
            worst_fee = max(worst_fee, int(ts[b - 1]) - hi)          # must be < 0 (strictly before the day-open)
        else:
            n_empty += 1
        ba = int(np.searchsorted(bar_t, lo, side="left")); bb = int(np.searchsorted(bar_t, hi, side="left"))
        if bb > ba:
            worst_bar_open = max(worst_bar_open, int(bar_t[bb - 1]) - hi)        # must be < 0
            worst_bar_close = max(worst_bar_close, int(bar_t[bb - 1]) + 60 - hi)  # must be <= 0
    return dict(n_decisions=int(n), n_windows_with_no_swaps=int(n_empty),
                max_fee_swap_ts_minus_dayopen_s=int(worst_fee),
                max_rv_bar_open_minus_dayopen_s=int(worst_bar_open),
                max_rv_bar_close_minus_dayopen_s=int(worst_bar_close),
                fee_leg_strictly_causal=bool(worst_fee < 0),
                rv_leg_causal=bool(worst_bar_open < 0 and worst_bar_close <= 0),
                rv_days_used_per_decision=W, rv_series_days=len(rv))


# --------------------------------------------------------------------------- placebo / control suite
def block_shuffle(hold: np.ndarray, d0: int, L: int, rng) -> np.ndarray:
    """Circular moving-block resample of the hold schedule: preserves the exposure fraction and the
    autocorrelation/transition rate of the real signal, destroys its alignment with the market."""
    seg = hold[d0:]
    n = len(seg)
    nb = int(math.ceil(n / L))
    starts = rng.integers(0, n, size=nb)
    idx = (starts[:, None] + np.arange(L)[None, :]).ravel()[:n] % n
    out = np.zeros(len(hold), bool)
    out[d0:] = seg[idx]
    return out


def perm_shuffle(hold: np.ndarray, d0: int, rng) -> np.ndarray:
    seg = hold[d0:].copy()
    rng.shuffle(seg)
    out = np.zeros(len(hold), bool); out[d0:] = seg
    return out


def placebo_suite(T: dict, D: dict, hold: np.ndarray, d0: int, gasinfo: dict, fees: dict, park: str,
                  capital: float, n_draws: int, headline: dict, scenarios=("TYPICAL", "ZERO_COST")) -> dict:
    out: dict = {}
    for sc in scenarios:
        hl = headline[sc]
        for kind, fn in (("block_shuffle", block_shuffle), ("random_exposure_matched", perm_shuffle)):
            rng = np.random.default_rng(SEED + (1 if kind == "block_shuffle" else 2))
            nets, shs, pfs, trs = [], [], [], []
            for b in range(n_draws):
                h = fn(hold, d0, BOOT_L, rng) if kind == "block_shuffle" else fn(hold, d0, rng)
                r = simulate_timing(T, D, h, d0, sc, capital, gasinfo, fees, park=park)
                nets.append(r["final_equity"] - r["start_equity"]); shs.append(lp.sharpe(r["ret"]))
                pfs.append(lp.pf(r["pnl"])); trs.append(r["n_transitions"])
            nets = np.array(nets); shs = np.array(shs); pfs = np.array(pfs)
            real_net = hl["final_equity"] - hl["start_equity"]
            out[f"{sc}|{kind}"] = dict(
                n_draws=n_draws, real_net=float(real_net), placebo_net_median=float(np.median(nets)),
                placebo_net_mean=float(nets.mean()), placebo_net_p05=float(np.percentile(nets, 5)),
                placebo_net_p95=float(np.percentile(nets, 95)),
                frac_of_headline_surviving=float(np.median(nets) / real_net) if real_net != 0 else float("nan"),
                p_value_net=float((nets >= real_net).mean()),
                real_sharpe=float(lp.sharpe(hl["ret"])), placebo_sharpe_median=float(np.median(shs)),
                p_value_sharpe=float((shs >= lp.sharpe(hl["ret"])).mean()),
                real_pf=float(lp.pf(hl["pnl"])), placebo_pf_median=float(np.median(pfs)),
                p_value_pf=float((pfs >= lp.pf(hl["pnl"])).mean()),
                real_transitions=int(hl["n_transitions"]), placebo_transitions_median=float(np.median(trs)))
    return out


# --------------------------------------------------------------------------- DVOL distinctness
def dvol_distinctness(T: dict, D: dict, sig: dict, res: dict, which: str = "eth") -> dict:
    """Correlate the AMM fee VRP signal (and the strategy's daily P&L) against the OPTION-market variance
    risk premium DVOL^2 - RV^2 on the same asset.  If the LP timing edge is the Deribit VRP in disguise,
    that must show up here."""
    out: dict = {}
    try:
        path = DVOL_ETH if which == "eth" else DVOL_BTC
        dv = json.loads(path.read_text())
        dmap = {int(row[0] // 1000): float(row[1]) for row in dv["data"]}       # day-open DVOL (index points)
        rv = daily_rv(T["pool"]["ref"])
        days = D["days"]; W = sig["W"]
        ovrp = np.full(len(days), np.nan)                                       # option VRP, same causal window
        for d in range(len(days)):
            t = int(days[d])
            dvl = dmap.get(t - DAY)
            if dvl is None:
                continue
            acc = 0.0; ok = True
            for k in range(1, W + 1):
                v = rv.get(t - k * DAY)
                if v is None:
                    ok = False; break
                acc += v
            if ok and acc > 0:
                ovrp[d] = (dvl / 100.0) / math.sqrt(acc * 365.0 / W) - 1.0      # same ratio form as the AMM VRP
        m = np.isfinite(ovrp) & np.isfinite(sig["vrp"])
        out["n_signal_overlap"] = int(m.sum())
        if m.sum() > 30:
            out["corr_amm_vrp_vs_option_vrp"] = float(np.corrcoef(sig["vrp"][m], ovrp[m])[0, 1])
            out["frac_sign_agreement"] = float((np.sign(sig["vrp"][m]) == np.sign(ovrp[m])).mean())
        # daily P&L of the strategy vs a daily short-variance P&L struck at DVOL
        dayix = {int(t): k for k, t in enumerate(days)}
        xs, ys = [], []
        for t, x in zip(res["days"], res["pnl"]):
            t = int(t)
            dvl = dmap.get(t - DAY); r2 = rv.get(t - DAY)
            if dvl is None or r2 is None:
                continue
            xs.append(x); ys.append((dvl / 100.0) ** 2 / 365.0 - r2)
        xs = np.array(xs); ys = np.array(ys)
        out["n_pnl_overlap"] = int(xs.size)
        if xs.size > 30:
            out["corr_pnl_vs_short_variance_swap"] = float(np.corrcoef(xs, ys)[0, 1])
        _ = dayix
    except Exception as e:  # noqa: BLE001
        out["error"] = f"{type(e).__name__}: {e}"
    return out


# --------------------------------------------------------------------------- run
def _fees_with_eth_lookup(prim: dict) -> dict:
    fees = lp._gas_tables()
    pb = prim["block"]; pu = prim["usd1"]; pts = prim["ts"]

    def eth_price_lookup(x: int) -> float:
        j = int(np.searchsorted(pts, np.int32(x), side="right") - 1) if x > 1_000_000_000 else \
            int(np.searchsorted(pb, np.int32(x), side="right") - 1)
        return float(pu[max(j, 0)])
    fees["eth_price_lookup"] = eth_price_lookup
    return fees


def rv_only_hold(T: dict, D: dict, W: int, min_n: int = 90) -> tuple[np.ndarray, int]:
    """Control (d): a pure volatility filter -- stand aside when sigma_real is above its own CAUSAL expanding
    median, ignoring pool fees entirely.  If the fee-implied leg adds nothing, this control matches the rule."""
    p = T["pool"]; rv = daily_rv(p["ref"]); days = D["days"]
    sr = np.full(len(days), np.nan)
    for d in range(len(days)):
        if d < W or not D["valid"][d]:
            continue
        acc = 0.0; ok = True
        for k in range(1, W + 1):
            v = rv.get(int(days[d]) - k * DAY)
            if v is None:
                ok = False; break
            acc += v
        if ok:
            sr[d] = math.sqrt(acc * 365.0 / W)
    thr = expanding_theta(sr, 50.0, min_n)
    hold = np.isfinite(sr) & np.isfinite(thr) & (sr < thr)
    d0 = int(np.argmax(np.isfinite(sr) & np.isfinite(thr)))
    return hold, d0


def run(quick: bool = False, out_suffix: str = "") -> None:
    t_start = time.time()
    n_draws = 40 if quick else N_PLACEBO
    B = 800 if quick else BOOT_B          # B for the paired excess / Sharpe-difference bootstraps
    log("=" * 124)
    log(f"AMM Fee-Implied Volatility vs Realised Volatility -- LP Timing   full-rigor run  "
        f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC")
    log("Paper: Bichuch & Feinstein, arXiv:2509.23222 (2025-09-27).  LVR rate sigma^2/8: Milionis, Moallemi, "
        "Roughgarden & Zhang.")
    log(f"Gate capital USD {CAPITAL:,.0f}; gate scenario {GATE_SCENARIO}; gate block-bootstrap L={BOOT_L} "
        f"B={lp.BOOT_B} seed={lp.SEED}; paired excess/Sharpe-difference bootstrap B={B} seed={SEED}; "
        f"placebo draws {n_draws}" + ("   [QUICK DEV RUN]" if quick else ""))
    log("COST BASIS (no CEX leg in this candidate, so Binance fee tiers are NOT the cost basis):")
    log("  gas units  : data/uniswap_v3_lp/gas_units_measured.json -- REAL gasUsed receipts sampled from mainnet "
        "blocks in 6 epochs (2021-10 .. 2026-09); OPTIMISTIC=min, TYPICAL=median, PESSIMISTIC=p75 per leg")
    log("  gas price  : data/uniswap_v3_lp/fee_history_6h.json -- REAL eth_feeHistory baseFeePerGas + reward "
        "percentiles sampled every 6h; TYPICAL = baseFee + p50 priority, PESSIMISTIC = baseFee + p75, "
        "OPTIMISTIC = baseFee only (pre-London falls back to the real p25 gasPrice)")
    log("  swap cost  : the pool's OWN fee tier on the rebalancing notional + the exact single-tick price impact "
        "computed from the pool's own active liquidity at that block (x2 under PESSIMISTIC)")
    log("=" * 124)

    gasinfo = lp.load_fee_history()
    prim = lp.load_table(PRIMARY)
    fees = _fees_with_eth_lookup(prim)
    aave = lp.load_aave_daily()
    results: dict = dict(run_utc=dt.datetime.now(dt.timezone.utc).isoformat(), capital=CAPITAL,
                         gate_scenario=GATE_SCENARIO, boot=dict(L=BOOT_L, B=B, seed=SEED), quick=quick)

    Tp = prim
    Dp = lp.daily_inputs(Tp)

    # ---------------------------------------------------------------- bug harness + port reconciliation
    log("\n" + "-" * 124 + "\n[BUG HARNESS]  (unit-level, plus a hard reconciliation of the ported simulator)")
    bh = bug_harness(Tp, Dp, gasinfo, fees)
    for k, v in bh.items():
        log(f"    {k:52s} {v}")
    rec = reconcile_port(Tp, Dp, gasinfo, fees)
    log(f"    PORT RECONCILIATION vs lp.simulate(TauReset(None)): n={rec['n']} max|rel equity diff|="
        f"{rec['max_rel_equity_diff']:.3e}  final {rec['final_port']:,.2f} vs {rec['final_ref']:,.2f}  "
        f"{'OK' if rec['ok'] else 'MISMATCH'}")
    results["bug_harness"] = bh; results["port_reconciliation"] = rec
    if not (bh["il_matches_analytic"] and bh["pi_bucketing_ok"] and bh["pi_offbyone_distinguishable"]
            and bh["fee0_nonzero_only_when_amount0_in"] and bh["fee_all_nonnegative"] and rec["ok"]):
        raise RuntimeError("bug harness / reconciliation FAILED -- refusing to grade")

    # ---------------------------------------------------------------- signal on the primary pool
    log("\n" + "-" * 124 + f"\n[SIGNAL]  {PRIMARY}  W={W_PRIMARY}d, Binance ETHUSDT 1-minute realised vol")
    sig = build_signal(Tp, Dp, W_PRIMARY)
    la = lookahead_assert(Tp, Dp, sig, W_PRIMARY)
    log(f"    look-ahead assertion: {la}")
    results["lookahead"] = la
    if not (la["fee_leg_strictly_causal"] and la["rv_leg_causal"]):
        raise RuntimeError("look-ahead assertion FAILED")
    fin = np.isfinite(sig["vrp"])
    log(f"    n decisions {int(fin.sum())}  "
        f"sigma_imp median {np.nanmedian(sig['sigma_imp']) * 100:.1f}%  "
        f"sigma_real median {np.nanmedian(sig['sigma_real']) * 100:.1f}%  "
        f"VRP median {np.nanmedian(sig['vrp']) * 100:+.1f}%  frac VRP>0 {float((sig['vrp'][fin] > 0).mean()):.3f}")
    log(f"    annualised fee rate f: median {np.nanmedian(sig['f']) * 100:.2f}%/yr  "
        f"p10 {np.nanpercentile(sig['f'], 10) * 100:.2f}%  p90 {np.nanpercentile(sig['f'], 90) * 100:.2f}%")
    results["signal_primary"] = dict(
        n=int(fin.sum()), sigma_imp_median=float(np.nanmedian(sig["sigma_imp"])),
        sigma_real_median=float(np.nanmedian(sig["sigma_real"])), vrp_median=float(np.nanmedian(sig["vrp"])),
        frac_positive=float((sig["vrp"][fin] > 0).mean()), f_median=float(np.nanmedian(sig["f"])))

    hold, d0 = hold_from_vrp(sig["vrp"], THETA_PRIMARY)
    log(f"    first decision day {dt.datetime.fromtimestamp(int(Dp['days'][d0]), dt.timezone.utc):%Y-%m-%d}, "
        f"last {dt.datetime.fromtimestamp(int(Dp['days'][-1]), dt.timezone.utc):%Y-%m-%d}")

    # ---------------------------------------------------------------- primary arm, all cost scenarios
    log("\n" + "-" * 124 + f"\n[PRIMARY ARM]  {PRIMARY}  full-range, theta=0, park in USDC at 0%, USD {CAPITAL:,.0f}")
    headline = {}
    for sc in ("OPTIMISTIC", "TYPICAL", "PESSIMISTIC", "ZERO_COST"):
        r = simulate_timing(Tp, Dp, hold, d0, sc, CAPITAL, gasinfo, fees, park="stable")
        headline[sc] = r
        log(summarise(r, sc))
    gate_res = headline[GATE_SCENARIO]
    log("")
    g_head = grade(gate_res, f"PRIMARY {GATE_SCENARIO} theta=0 W=7")
    fl = lp.fluke(gate_res, L=BOOT_L)
    fl["brutal_sharpe"] = bool(fl["sharpe_lo"] > 0.5); fl["brutal_pf"] = bool(fl["pf_lo"] > 1.5)
    fl["clears_brutal_margin"] = bool(fl["brutal_sharpe"] and fl["brutal_pf"])
    log("  " + lp.fmt_gate(fl, f"FLUKE (best year {fl.get('excluded_year')} excluded)")
        + ("  [BRUTAL PASS]" if fl["clears_brutal_margin"] else "  [brutal FAIL]"))
    byy = lp.by_year(gate_res)
    log("  OOS by calendar year (the data spans 2021-05 .. 2026-09, so calendar years are the natural split):")
    log(lp.fmt_years(byy))
    cost_mono = [headline[s]["final_equity"] for s in ("ZERO_COST", "OPTIMISTIC", "TYPICAL", "PESSIMISTIC")]
    log(f"  cost monotonicity ZERO>=OPT>=TYP>=PESS: {cost_mono} -> "
        f"{all(cost_mono[i] >= cost_mono[i + 1] - 1e-6 for i in range(3))}")
    results["primary"] = dict(
        gate=g_head, fluke=fl, by_year=byy,
        scenarios={s: {k: (float(v) if isinstance(v, (int, float, np.floating)) else v)
                       for k, v in headline[s].items()
                       if k in ("final_equity", "start_equity", "n_entry", "n_exit", "n_transitions", "fees_total",
                                "gas_total", "swapcost_total", "il_total", "exposure", "fee_share_mean")}
                   for s in headline},
        cost_monotonic=bool(all(cost_mono[i] >= cost_mono[i + 1] - 1e-6 for i in range(3))))

    # ---------------------------------------------------------------- GATE-8 controls + placebo (BEFORE any verdict)
    log("\n" + "-" * 124 + "\n[GATE 8 -- PLACEBO / CONSTRUCTION CONTROLS]  run BEFORE any clears_bar claim")
    ctrl: dict = {}
    always = np.ones(len(Dp["days"]), bool)
    r_always = simulate_timing(Tp, Dp, always, d0, GATE_SCENARIO, CAPITAL, gasinfo, fees, park="stable")
    log(summarise(r_always, "(b) always-LP (no timing)"))
    g_always = grade(r_always, "(b) always-LP control")
    ex = lp.excess_vs(gate_res, r_always, L=BOOT_L, B=B)
    sd = sharpe_diff_ci(gate_res, r_always, B=B)
    log(f"      timing MINUS always-LP: {ex['mean_ann_pct']:+.2f}%/yr CI [{ex['lo_ann_pct']:+.2f},{ex['hi_ann_pct']:+.2f}]  "
        f"beats={ex['beats']}")
    log(f"      bootstrapped SHARPE DIFFERENCE (gate 8b): {sd['diff_point']:+.3f} CI [{sd['diff_lo']:+.3f},"
        f"{sd['diff_hi']:+.3f}]  timing {sd['sharpe_a']:+.3f} vs always-LP {sd['sharpe_b']:+.3f}  beats={sd['beats']}")
    ctrl["always_lp"] = dict(gate=g_always, excess=ex, sharpe_diff=sd, summary=summarise(r_always, "always-LP"))

    h_rv, d0_rv = rv_only_hold(Tp, Dp, W_PRIMARY)
    d0_rv = max(d0_rv, d0)
    r_rv = simulate_timing(Tp, Dp, h_rv, d0_rv, GATE_SCENARIO, CAPITAL, gasinfo, fees, park="stable")
    log(summarise(r_rv, "(d) realised-vol-only filter"))
    g_rv = grade(r_rv, "(d) RV-only control (no fee leg)")
    ex_rv = lp.excess_vs(gate_res, r_rv, L=BOOT_L, B=B)
    sd_rv = sharpe_diff_ci(gate_res, r_rv, B=B)
    log(f"      timing MINUS RV-only: {ex_rv['mean_ann_pct']:+.2f}%/yr CI [{ex_rv['lo_ann_pct']:+.2f},{ex_rv['hi_ann_pct']:+.2f}]  "
        f"beats={ex_rv['beats']}    agreement of the two hold schedules: "
        f"{float((hold[d0_rv:] == h_rv[d0_rv:]).mean()):.3f}")
    log(f"      bootstrapped SHARPE DIFFERENCE vs RV-only (gate 8d): {sd_rv['diff_point']:+.3f} "
        f"CI [{sd_rv['diff_lo']:+.3f},{sd_rv['diff_hi']:+.3f}]  beats={sd_rv['beats']}")
    ctrl["rv_only"] = dict(gate=g_rv, excess=ex_rv, sharpe_diff=sd_rv,
                           schedule_agreement=float((hold[d0_rv:] == h_rv[d0_rv:]).mean()))

    log(f"  (a)+(c) placebo distributions, {n_draws} draws each, under TYPICAL and ZERO_COST costs "
        f"(ZERO_COST removes the transition-count confound):")
    pl = placebo_suite(Tp, Dp, hold, d0, gasinfo, fees, "stable", CAPITAL, n_draws, headline)
    for k, v in pl.items():
        log(f"      {k:38s} real net {v['real_net']:>+11,.0f}  placebo median {v['placebo_net_median']:>+11,.0f} "
            f"[p05 {v['placebo_net_p05']:>+11,.0f}, p95 {v['placebo_net_p95']:>+11,.0f}]  "
            f"surviving {v['frac_of_headline_surviving'] * 100:6.1f}%  p(net)={v['p_value_net']:.3f}  "
            f"p(Sharpe)={v['p_value_sharpe']:.3f}  p(PF)={v['p_value_pf']:.3f}  "
            f"transitions real {v['real_transitions']} vs placebo {v['placebo_transitions_median']:.0f}")
    ctrl["placebo"] = pl

    # (e) near-zero-vol negative control pool
    log("\n  (e) NEGATIVE CONTROL pool USDC/USDT 0.01% (the signal should produce nothing there):")
    Tn = lp.load_table("USDC_USDT_001"); Dn = lp.daily_inputs(Tn)
    sig_n = build_signal(Tn, Dn, W_PRIMARY)
    hn, dn = hold_from_vrp(sig_n["vrp"], THETA_PRIMARY)
    r_n = simulate_timing(Tn, Dn, hn, dn, GATE_SCENARIO, CAPITAL, gasinfo, fees, park="stable")
    fn = np.isfinite(sig_n["vrp"])
    log(f"      VRP median {np.nanmedian(sig_n['vrp']) * 100:+.1f}%  frac>0 {float((sig_n['vrp'][fn] > 0).mean()):.3f}  "
        f"sigma_imp median {np.nanmedian(sig_n['sigma_imp']) * 100:.1f}%  sigma_real median "
        f"{np.nanmedian(sig_n['sigma_real']) * 100:.1f}%")
    log(summarise(r_n, "negative control USDC/USDT"))
    g_n = grade(r_n, "(e) USDC/USDT 0.01% negative control")
    a_n = simulate_timing(Tn, Dn, np.ones(len(Dn["days"]), bool), dn, GATE_SCENARIO, CAPITAL, gasinfo, fees,
                          park="stable")
    log(summarise(a_n, "   ...its always-LP benchmark"))
    g_an = grade(a_n, "     always-LP in USDC/USDT (no timing)")
    sd_n = sharpe_diff_ci(r_n, a_n, B=B)
    log(f"      timed MINUS always-LP in the control pool: Sharpe diff {sd_n['diff_point']:+.3f} "
        f"CI [{sd_n['diff_lo']:+.3f},{sd_n['diff_hi']:+.3f}] beats={sd_n['beats']}")
    fl_n = lp.fluke(r_n, L=BOOT_L)
    log("  " + lp.fmt_gate(fl_n, f"     control-pool fluke (best year {fl_n.get('excluded_year')} excluded)"))
    ctrl["negative_control"] = dict(gate=g_n, always_lp_gate=g_an, sharpe_diff_vs_always=sd_n, fluke=fl_n,
                                    vrp_median=float(np.nanmedian(sig_n["vrp"])),
                                    frac_positive=float((sig_n["vrp"][fn] > 0).mean()),
                                    exposure=r_n["exposure"], il_total=r_n["il_total"],
                                    summary=summarise(r_n, "neg control"))

    # ---- (f) sentinels: a deliberate look-ahead and a deliberate sign inversion ------------------------
    log("\n  (f) SENTINELS (deliberately WRONG variants -- they must differ from the causal rule, otherwise the "
        "causal build is not actually causal / the signal carries no sign information):")
    sig_pk = build_signal(Tp, Dp, W_PRIMARY, shift=1)          # peeks at the decision day's own fees + RV
    h_pk, d_pk = hold_from_vrp(sig_pk["vrp"], THETA_PRIMARY)
    r_pk = simulate_timing(Tp, Dp, h_pk, max(d_pk, d0), GATE_SCENARIO, CAPITAL, gasinfo, fees, park="stable")
    agree_pk = float((h_pk[d0:] == hold[d0:]).mean())
    log(summarise(r_pk, "look-ahead sentinel (shift=+1d)"))
    g_pk = grade(r_pk, "look-ahead sentinel (shift=+1d) -- MUST NOT be the graded arm")
    log(f"      schedule agreement with the causal rule: {agree_pk:.3f} (1.000 would mean the causal build is "
        f"secretly peeking)")
    h_inv = np.zeros(len(hold), bool)
    fin_v = np.isfinite(sig["vrp"]); h_inv[fin_v] = sig["vrp"][fin_v] < THETA_PRIMARY
    r_inv = simulate_timing(Tp, Dp, h_inv, d0, GATE_SCENARIO, CAPITAL, gasinfo, fees, park="stable")
    log(summarise(r_inv, "sign-inverted rule (hold when VRP<0)"))
    g_inv = grade(r_inv, "sign-inverted rule (hold when VRP<0)")
    ctrl["sentinels"] = dict(lookahead_shift1=dict(gate=g_pk, schedule_agreement=agree_pk,
                                                   final_equity=r_pk["final_equity"]),
                             sign_inverted=dict(gate=g_inv, final_equity=r_inv["final_equity"],
                                                exposure=r_inv["exposure"]))
    results["gate8_controls"] = ctrl

    # ---------------------------------------------------------------- distinctness vs the option-market VRP
    log("\n" + "-" * 124 + "\n[DISTINCTNESS]  AMM fee VRP vs the Deribit DVOL option variance-risk premium")
    dv = dvol_distinctness(Tp, Dp, sig, gate_res, "eth")
    log(f"    {dv}")
    results["dvol_distinctness"] = dv

    # ---------------------------------------------------------------- robustness arms
    log("\n" + "-" * 124 + "\n[ROBUSTNESS]")
    rob: dict = {}
    for W in W_GRID:
        s = build_signal(Tp, Dp, W)
        h, dd = hold_from_vrp(s["vrp"], THETA_PRIMARY)
        r = simulate_timing(Tp, Dp, h, dd, GATE_SCENARIO, CAPITAL, gasinfo, fees, park="stable")
        log(summarise(r, f"W={W}d theta=0"))
        rob[f"W{W}"] = dict(gate=grade(r, f"W={W}d theta=0"), n_transitions=r["n_transitions"],
                            exposure=r["exposure"], final_equity=r["final_equity"])
    # causal expanding-median theta
    th = expanding_theta(sig["vrp"], 50.0)
    h_t, d_t = hold_from_vrp(sig["vrp"], th)
    d_t = max(d_t, d0)
    r_t = simulate_timing(Tp, Dp, h_t, d_t, GATE_SCENARIO, CAPITAL, gasinfo, fees, park="stable")
    log(summarise(r_t, "theta = causal expanding median"))
    rob["theta_expanding_median"] = dict(gate=grade(r_t, "theta = causal expanding median VRP"),
                                         exposure=r_t["exposure"], n_transitions=r_t["n_transitions"])
    # beta-matched park (isolates fee-vs-IL from the ETH beta)
    r_b = simulate_timing(Tp, Dp, hold, d0, GATE_SCENARIO, CAPITAL, gasinfo, fees, park="bundle")
    log(summarise(r_b, "park = 50/50 bundle (beta-matched)"))
    rob["park_bundle"] = dict(gate=grade(r_b, "park = 50/50 bundle (beta-matched)"), exposure=r_b["exposure"])
    r_b_always = simulate_timing(Tp, Dp, always, d0, GATE_SCENARIO, CAPITAL, gasinfo, fees, park="bundle")
    ex_b = lp.excess_vs(r_b, r_b_always, L=BOOT_L, B=B)
    log(f"      beta-matched timing MINUS always-LP: {ex_b['mean_ann_pct']:+.3f}%/yr "
        f"CI [{ex_b['lo_ann_pct']:+.3f},{ex_b['hi_ann_pct']:+.3f}] beats={ex_b['beats']}")
    rob["park_bundle_excess_vs_always"] = ex_b
    # Aave-credited parked capital
    r_a = simulate_timing(Tp, Dp, hold, d0, GATE_SCENARIO, CAPITAL, gasinfo, fees, park="stable", aave=aave)
    log(summarise(r_a, "parked capital credited at Aave USDC"))
    log(f"      total Aave credit on parked USDC: ${r_a['aave_total']:,.0f}")
    rob["aave_credited"] = dict(gate=grade(r_a, "parked USDC credited at the real Aave rate"),
                                aave_total=r_a["aave_total"])
    # pool-derived RV instead of Binance
    s_pool = build_signal(Tp, Dp, W_PRIMARY, rv_source="pool")
    h_p, d_p = hold_from_vrp(s_pool["vrp"], THETA_PRIMARY)
    r_p = simulate_timing(Tp, Dp, h_p, max(d_p, d0), GATE_SCENARIO, CAPITAL, gasinfo, fees, park="stable")
    log(summarise(r_p, "sigma_real from the pool's own 1m rate"))
    rob["rv_from_pool"] = dict(gate=grade(r_p, "sigma_real from the pool's own 1m tape"),
                               exposure=r_p["exposure"],
                               vrp_median=float(np.nanmedian(s_pool["vrp"])))
    results["robustness"] = rob

    # ---------------------------------------------------------------- capacity tiers
    log("\n" + "-" * 124 + "\n[CAPACITY]  gate arm at each capital tier (BRUTAL gate 10 requires >= $250k)")
    tiers: dict = {}
    for cap in CAP_TIERS:
        r = simulate_timing(Tp, Dp, hold, d0, GATE_SCENARIO, cap, gasinfo, fees, park="stable")
        g = grade(r, f"capital ${cap:,.0f}")
        tiers[f"{cap:.0f}"] = dict(gate=g, final_equity=r["final_equity"], fee_share_mean=r["fee_share_mean"],
                                   gas_total=r["gas_total"], swapcost_total=r["swapcost_total"],
                                   fees_total=r["fees_total"],
                                   net_pct=float((r["final_equity"] / r["start_equity"] - 1) * 100))
        log(f"      {summarise(r, f'${cap:,.0f}').strip()}   mean fee share {r['fee_share_mean'] * 100:.4f}% of pool fees")
    results["capacity"] = tiers

    # ---------------------------------------------------------------- other pools
    log("\n" + "-" * 124 + "\n[OTHER POOLS]  same rule, unchanged parameters")
    others: dict = {}
    for key in ("USDC_WETH_030", "WBTC_WETH_030", "WBTC_USDC_030"):
        Tk = prim if key == PRIMARY else lp.load_table(key)
        Dk = lp.daily_inputs(Tk)
        sk = build_signal(Tk, Dk, W_PRIMARY)
        hk, dk = hold_from_vrp(sk["vrp"], THETA_PRIMARY)
        park = POOLS[key]["park"]
        rk = simulate_timing(Tk, Dk, hk, dk, GATE_SCENARIO, CAPITAL, gasinfo, fees, park=park)
        fk = np.isfinite(sk["vrp"])
        log(f"  [{key}] park={park}  VRP median {np.nanmedian(sk['vrp']) * 100:+.1f}%  "
            f"frac>0 {float((sk['vrp'][fk] > 0).mean()):.3f}  f median {np.nanmedian(sk['f']) * 100:.2f}%/yr")
        log(summarise(rk, key))
        gk = grade(rk, f"{key} theta=0 W=7")
        ak = simulate_timing(Tk, Dk, np.ones(len(Dk["days"]), bool), dk, GATE_SCENARIO, CAPITAL, gasinfo, fees, park=park)
        exk = lp.excess_vs(rk, ak, L=BOOT_L, B=B)
        sdk = sharpe_diff_ci(rk, ak, B=B)
        log(f"      vs always-LP: {exk['mean_ann_pct']:+.2f}%/yr CI [{exk['lo_ann_pct']:+.2f},{exk['hi_ann_pct']:+.2f}] "
            f"beats={exk['beats']};  Sharpe diff {sdk['diff_point']:+.3f} CI [{sdk['diff_lo']:+.3f},{sdk['diff_hi']:+.3f}]")
        others[key] = dict(gate=gk, excess_vs_always=exk, sharpe_diff_vs_always=sdk,
                           vrp_median=float(np.nanmedian(sk["vrp"])),
                           exposure=rk["exposure"], n_transitions=rk["n_transitions"],
                           final_equity=rk["final_equity"])
    results["other_pools"] = others

    # ---------------------------------------------------------------- fee-tier rotation arm
    log("\n" + "-" * 124 + "\n[ROTATION ARM]  USDC/WETH 0.05% vs 0.30% -- hold whichever fee tier has the higher VRP")
    T5, D5 = Tp, Dp
    T30 = lp.load_table("USDC_WETH_030"); D30 = lp.daily_inputs(T30)
    s5 = build_signal(T5, D5, W_PRIMARY); s30 = build_signal(T30, D30, W_PRIMARY)
    # align the two day grids
    ix5 = {int(t): k for k, t in enumerate(D5["days"])}
    ix30 = {int(t): k for k, t in enumerate(D30["days"])}
    common = sorted(set(ix5) & set(ix30))
    h5 = np.zeros(len(D5["days"]), bool); h30 = np.zeros(len(D30["days"]), bool)
    n_both = 0
    for t in common:
        a, b = ix5[t], ix30[t]
        v5, v30 = s5["vrp"][a], s30["vrp"][b]
        if not (np.isfinite(v5) and np.isfinite(v30)):
            continue
        n_both += 1
        if max(v5, v30) <= THETA_PRIMARY:
            continue
        if v5 >= v30:
            h5[a] = True
        else:
            h30[b] = True
    d5 = int(np.argmax(np.isfinite(s5["vrp"]))); d30 = int(np.argmax(np.isfinite(s30["vrp"])))
    r5 = simulate_timing(T5, D5, h5, d5, GATE_SCENARIO, CAPITAL, gasinfo, fees, park="stable")
    r30 = simulate_timing(T30, D30, h30, d30, GATE_SCENARIO, CAPITAL, gasinfo, fees, park="stable")
    # combine: at most one leg is ever in the market, so the rotation portfolio's daily return is r5 + r30
    m5 = {int(t): k for k, t in enumerate(r5["days"])}
    m30 = {int(t): k for k, t in enumerate(r30["days"])}
    cd = sorted(set(m5) & set(m30))
    rr = np.array([r5["ret"][m5[t]] + r30["ret"][m30[t]] for t in cd])
    eqr = CAPITAL * np.cumprod(1 + rr)
    pnl_r = np.diff(np.concatenate([[CAPITAL], eqr]))
    _add = lambda k: np.array([r5[k][m5[t]] + r30[k][m30[t]] for t in cd])              # noqa: E731
    rot = dict(days=np.array(cd), ret=rr, pnl=pnl_r, equity=eqr, start_equity=CAPITAL,
               final_equity=float(eqr[-1]),
               fees=_add("fees"), gas=_add("gas"), swapcost=_add("swapcost"), il=_add("il"),
               n_rebal=_add("n_rebal").astype(int),
               inpos=np.array([bool(r5["inpos"][m5[t]] or r30["inpos"][m30[t]]) for t in cd]),
               nolp=np.array([not (r5["inpos"][m5[t]] or r30["inpos"][m30[t]]) for t in cd]),
               n_transitions=r5["n_transitions"] + r30["n_transitions"],
               exposure=float(((h5[list(ix5[t] for t in cd)]) | (h30[list(ix30[t] for t in cd)])).mean()),
               fees_total=r5["fees_total"] + r30["fees_total"], gas_total=r5["gas_total"] + r30["gas_total"],
               swapcost_total=r5["swapcost_total"] + r30["swapcost_total"], il_total=r5["il_total"] + r30["il_total"])
    log(f"    days where both tiers have a signal: {n_both};  5bp held {int(h5.sum())} d, 30bp held {int(h30.sum())} d")
    log(summarise(rot, "rotation 5bp/30bp"))
    log("    NOTE: the two legs are simulated separately and combined at the daily-return level.  At most one leg is "
        "ever in the market, so this is exact for returns; the only approximation is that each leg's absolute gas is "
        "charged against its own equity path rather than the combined one.")
    g_rot = grade(rot, "ROTATION 5bp/30bp theta=0")
    fl_rot = lp.fluke(rot, L=BOOT_L)
    log("  " + lp.fmt_gate(fl_rot, f"ROTATION fluke (best year {fl_rot.get('excluded_year')} excluded)"))
    log("  OOS by year:")
    log(lp.fmt_years(lp.by_year(rot)))
    results["rotation"] = dict(gate=g_rot, fluke=fl_rot, by_year=lp.by_year(rot),
                               n_days_5bp=int(h5.sum()), n_days_30bp=int(h30.sum()),
                               final_equity=rot["final_equity"], n_transitions=rot["n_transitions"],
                               leg5=dict(final_equity=r5["final_equity"], n_transitions=r5["n_transitions"]),
                               leg30=dict(final_equity=r30["final_equity"], n_transitions=r30["n_transitions"]))
    # rotation placebo
    rng = np.random.default_rng(SEED + 7)
    nets = []
    for b in range(min(n_draws, 200)):
        hh5 = block_shuffle(h5, d5, BOOT_L, rng); hh30 = block_shuffle(h30, d30, BOOT_L, rng)
        both = hh5[list(ix5[t] for t in cd)] & hh30[list(ix30[t] for t in cd)]
        _ = both
        q5 = simulate_timing(T5, D5, hh5, d5, GATE_SCENARIO, CAPITAL, gasinfo, fees, park="stable")
        q30 = simulate_timing(T30, D30, hh30, d30, GATE_SCENARIO, CAPITAL, gasinfo, fees, park="stable")
        n5 = {int(t): k for k, t in enumerate(q5["days"])}; n30 = {int(t): k for k, t in enumerate(q30["days"])}
        cc = sorted(set(n5) & set(n30))
        rrq = np.array([q5["ret"][n5[t]] + q30["ret"][n30[t]] for t in cc])
        nets.append(CAPITAL * (np.prod(1 + rrq) - 1))
    nets = np.array(nets)
    real_net_rot = rot["final_equity"] - CAPITAL
    log(f"    rotation block-shuffle placebo ({len(nets)} draws): real net {real_net_rot:+,.0f}  placebo median "
        f"{np.median(nets):+,.0f}  surviving {np.median(nets) / real_net_rot * 100 if real_net_rot else float('nan'):.1f}%  "
        f"p={float((nets >= real_net_rot).mean()):.3f}")
    results["rotation"]["placebo"] = dict(n_draws=int(len(nets)), real_net=float(real_net_rot),
                                          placebo_net_median=float(np.median(nets)),
                                          frac_surviving=float(np.median(nets) / real_net_rot) if real_net_rot else None,
                                          p_value=float((nets >= real_net_rot).mean()))

    # ---------------------------------------------------------------- verdict assembly
    log("\n" + "=" * 124 + "\n[VERDICT]")
    clears_std = bool(g_head["clears"] and fl["clears"])
    brutal = bool(g_head["clears_brutal_margin"] and fl["clears_brutal_margin"])
    # placebo read: the fraction of the headline net that survives the cost-neutral block shuffle
    key_pl = pl.get(f"{GATE_SCENARIO}|block_shuffle", {})
    key_pl_z = pl.get("ZERO_COST|block_shuffle", {})
    frac = key_pl.get("frac_of_headline_surviving", float("nan"))
    results["verdict"] = dict(
        clears_standard_gate_4_and_5=clears_std, brutal_margin_passed=brutal,
        placebo_frac_surviving_TYPICAL=frac,
        placebo_frac_surviving_ZERO_COST=key_pl_z.get("frac_of_headline_surviving"),
        placebo_p_value_net=key_pl.get("p_value_net"), placebo_p_value_sharpe=key_pl.get("p_value_sharpe"),
        beats_always_lp_mean=ctrl["always_lp"]["excess"]["beats"],
        beats_always_lp_sharpe=ctrl["always_lp"]["sharpe_diff"]["beats"],
        beats_rv_only_mean=ctrl["rv_only"]["excess"]["beats"],
        beats_rv_only_sharpe=ctrl["rv_only"]["sharpe_diff"]["beats"],
        negative_control_clears=ctrl["negative_control"]["gate"]["clears"],
        negative_control_always_lp_clears=ctrl["negative_control"]["always_lp_gate"]["clears"],
        negative_control_timing_beats_always=ctrl["negative_control"]["sharpe_diff_vs_always"]["beats"],
        lookahead_sentinel_schedule_agreement=ctrl["sentinels"]["lookahead_shift1"]["schedule_agreement"],
        sign_inverted_final_equity=ctrl["sentinels"]["sign_inverted"]["final_equity"],
        capacity_250k_cleared=bool(tiers["250000"]["gate"]["clears"] and tiers["250000"]["gate"]["clears_brutal_margin"]),
        is_capital_deployable_position=True,
        transitions=gate_res["n_transitions"], cumulative_gas=gate_res["gas_total"],
        cumulative_swapcost=gate_res["swapcost_total"],
        rotation_clears=bool(g_rot["clears"]))
    log(json.dumps(results["verdict"], indent=1, default=float))
    log(f"\nelapsed {time.time() - t_start:.0f}s")

    (RES / f"results{out_suffix}.json").write_text(json.dumps(results, indent=1, default=float))
    (RES / f"run{out_suffix}.log").write_text("\n".join(_log_lines), encoding="utf-8")
    log(f"\nwrote {RES / f'results{out_suffix}.json'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    if a.run:
        run(quick=a.quick, out_suffix=a.out)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
