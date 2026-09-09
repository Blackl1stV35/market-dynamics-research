#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Paper candidate: Kinked-Curve Kink-Proximity Rate Anticipation
(Aave v3 / SparkLend / Compound v3, Ethereum mainnet; USDC, USDT, DAI books = USD headline;
 WETH book and a Fluid/Euler short-span variant = pre-registered SECONDARY).

Source
------
* Bastankhah, Nadkarni, Wang & Viswanath (2024/25), "AgileRate: Bringing Adaptivity and Robustness to
  DeFi Lending Markets", arXiv:2410.13105, Theorem 3.2: a static two-slope (kinked) curve deviates
  persistently from the market-clearing rate, with a bound in slope1 / slope2 / kink.  The candidate's
  reading: a pool sitting past its kink earns a mechanically fragile high rate (slope2/slope1 is 20-60x),
  which a single repayment collapses -- so rotate on the deployed curve's GEOMETRY (level AND local slope
  at the observed utilisation), not on a trailing average of realised rates.

Pre-registered rule (nothing tuned on the data; every constant fixed before any result was seen)
-----------------------------------------------------------------------------------------------
  Daily grid = the existing 23:00-UTC block grid (data/defi_nvenue).  DECISION_LAG = 1: the position held
  over period d = [block_d, block_{d+1}) is decided from the state at block_{d-1} (identical to the confirmed
  rotation candidate and the n-venue candidate).
  (1) u_t^v = OBSERVED on-chain utilisation (panel column u = B/S from the DataProvider / Comet totals at
      the block) and the AS-OF-DATE deployed curve (Aave-family [kink, base, slope1, slope2] + rf from the
      strategy contract live at that block; Comet kink/s_lo/s_hi/s_base).  No inversion of apyBase.
  (2) r_v(u) = contract-exact supply rate  = u * borrow_curve_v(u) * (1 - rf_v)   (Aave/Spark; Comet: its own
      supply curve),  s_v(u) = d r_v / du at u (right on the segment containing u; slope jumps at the kink).
  (3) score_v(t) = r_v(u_t) - LAMBDA * s_v(u_t) * sigma_v(t),  sigma_v(t) = trailing SIGMA_WIN=30-day std of
      the daily change in u (data <= t only, at least SIGMA_MIN_OBS=10 observations), LAMBDA = 1.0.
  (4) target = argmax_v score_v(t) over the venues of the SAME-TOKEN book; rotate at t+1 only if
      (score_target - score_held) * H_HOLD/365 * capital  >  the rotation's gas (real measured units x the
      decision day's real base fee), H_HOLD = 30 -- the same tau construction as the confirmed candidate.
      Same-token books only: a cross-stablecoin rotation needs a DEX swap leg whose cost is NOT in this
      project's measured cost model, and the n-venue candidate whose tiers/scenarios this one inherits is
      per-book too.  A cost-FREE cross-stable version is reported as an upper-bound diagnostic only.
  (5) GRADING -- the headline is EXCESS, never absolute.  Graded series (daily USD, summed over the three USD
      books at the same tier / scenario / accrual / self-impact grading):
        G_i   = KINK net - SPOT(K=1) net   <- PRE-REGISTERED PRIMARY CONTROL: spot rotation on r_v(u_t) with NO
                slope term; isolates whether curve geometry does the work rather than merely dropping the
                trailing-mean smoothing.  clears_bar is computed from G_i ONLY (enforced in code, asserted).
        G_ii  = KINK net - REACTIVE(K=7 trailing mean of the observed rate, H=30) net  (confirmed base rule)
        G_iii = KINK net - best static single venue (ex post, per book) net
        G_iv  = KINK net - equal weight over live venues net
      If G_ii clears but G_i does not, the verdict is 'smoothing removal, not curve mechanics' (coded).
  (6) Cost scenarios = the n-venue script's (units_q 0.25/0.50/0.75 x basefee day/day/p90_30d x tip 0/1/2
      gwei), all from real measured receipts + real 23:00 UTC base fees; capital tiers 50k/250k/1M/5M/25M USD
      PER BOOK; headline = typical, $1M, with the $50k row reported alongside (the n-venue result was strongly
      negative at $50k and positive only at >= $1M).
  (7) Span 2023-02-06 .. 2026-09-07 (1310 grid days), OOS by calendar year (4 buckets) for the core, by
      calendar quarter for the Fluid/Euler short-span variant; 95% moving-block bootstrap (L=30, B=5000) CI on
      annualised Sharpe and PF; fluke = drop the best year (quarter for the variant), gate 4 must still hold.

Realised accrual and self-impact grading (inherited from the n-venue candidate, applied to EVERY arm)
-----------------------------------------------------------------------------------------------------
  Period-d return of a venue = growth of its own supply index between the 23:00 UTC blocks of d and d+1
  (Aave/Spark getReserveNormalizedIncome; Comet baseSupplyIndex with Comet's linear accrual; Fluid
  supplyExchangePrice; Euler convertToAssets).  A position x is graded at realised * s(B/(S+x)) / s(B/S)
  with the start-of-period on-chain curve (own-deposit self-impact; the contract's own deterministic curve).
  Both are reported without the haircut and with the snapshot-rate proxy as variants.

Reused vs built fresh (disclosed)
---------------------------------
  * IMPORTED (by file path, side-effect-free on import) from paper_candidate_n_venue_lending_allocation_self_impact.py:
    kinked(), piecewise_points(), curve_eval(), supply_eval(), row_curve(), VState (haircut cross-check),
    gas_unit_quantiles() / units_for() / gas_table() / venue_gas_keys(), eth_price_2300utc(), token_prices_usd(),
    COST_SCENARIOS, TIERS, VENUES, clean().  Its bug check A already validated these evaluators against
    DefiLlama apyBase.  Its build_panel() is NOT re-run (the panel is on disk; no RPC in this script).
  * IMPORTED from paper_candidate_defi_cross_protocol_stablecoin_rate_rotation.py: sharpe_pf(), block_bootstrap(),
    gate4() (called with this script's SEED), and COST_SCENARIOS (asserted to carry the same units_q / basefee /
    tip triplets as the n-venue's; its per-scenario `capital` coupling is NOT used -- tiers are a separate axis
    here as in the n-venue candidate).  Its build_costs() / run_rotation() are 2-venue DeFiLlama-column
    specific and are NOT imported; their tau construction, decision-lag convention and bug-check battery
    (lookahead_injection, lag_comparison -1/0/1/2, cost_sign, excess_identity) are re-implemented verbatim in
    spirit against this engine.  by_year()/fluke_check() are re-implemented period-generic (year | quarter).
  * Curve fallback, disclosed: SparkLend DAI's 2023 DSR strategy (306 of its 1259 days) exposes getBaseRate() only,
    so its curve is the n-venue fallback (flat borrow curve at the observed borrow rate: supply = u*rb*(1-rf), slope
    (1-rf)*rb, no kink).  Checked on the panel before the run: median |rel err| 0.04% vs on-chain r_obs, and
    corr(d r_obs, d u) = +0.59 on those days, so the u-dependence is real; a zero-slope alternative was rejected.
  * Built fresh: the Panel container, the contract-exact slope s_v(u), sigma_v, the score, the rotation engine
    (single-venue, n venues, cap / freeze / available-liquidity feasibility), all grading arms, diagnostics
    and bug checks.  Nothing from problem7_statarb_* (CEX taker-fee cost model; not applicable to gas + venue
    rate).

Prior the reader must know: the closely related Morpho AdaptiveCurveIRM forward-projection candidate FAILED
this exact grading (excess-vs-reactive Sharpe CI [-0.51, 3.18]).  A negative here is consistent; a strongly
POSITIVE result is the case to check hardest.

Usage:  python paper_candidate_aave_kinked_curve_kink_anticipation.py [--quick]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------- paths
ROOT = Path("D:/market-dynamics-research")
APP = ROOT / "applications" / "crypto_prop_trading"
DATA = ROOT / "data" / "defi_nvenue"
DEFI = ROOT / "data" / "defi_lending"
OUT = APP / "results_aave_kinked_curve_kink_anticipation"
OUT.mkdir(parents=True, exist_ok=True)
LOG_PATH = OUT / "aave_kinked_curve_kink_anticipation_log.txt"
RES_PATH = OUT / "aave_kinked_curve_kink_anticipation_results.json"
PANEL_CSV = DATA / "daily_panel_onchain.csv"
GRID_CSV = DATA / "eth_daily_2300utc_grid.csv"

_log_lines: list[str] = []


def log(msg: str = ""):
    print(msg)
    sys.stdout.flush()
    _log_lines.append(msg)


# --------------------------------------------------------------------------- sibling imports (by path; no RPC on import)
def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


nv = _load("nv_lending_reuse", APP / "paper_candidate_n_venue_lending_allocation_self_impact.py")
base = _load("base_rotation_reuse", APP / "paper_candidate_defi_cross_protocol_stablecoin_rate_rotation.py")
nv.log = log          # any log line emitted inside reused nv helpers lands in THIS run's log
base.log = log

# --------------------------------------------------------------------------- PRE-REGISTRATION (frozen before any run)
DECISION_LAG = 1
LAMBDA = 1.0
SIGMA_WIN = 30
SIGMA_MIN_OBS = 10
H_HOLD = 30                       # days; rotate iff (d score) * H_HOLD/365 * capital > gas
K_REACT = 7                       # control (ii): confirmed base rule's trailing-mean window
H_REACT = 30                      # control (ii): its tau horizon (== H_HOLD; same tau construction)
TIERS = list(nv.TIERS)            # [50k, 250k, 1M, 5M, 25M] USD per book
HEADLINE_TIER = 1_000_000.0
ALONGSIDE_TIER = 50_000.0
HEADLINE_SCENARIO = "typical"
COST_SCENARIOS = nv.COST_SCENARIOS
PRIMARY_KEY = "G_i_kink_minus_spot_k1"          # the ONLY series clears_bar may be derived from
USD_BOOKS = {"USDC": ["aave_v3_USDC", "compound_v3_USDC"],
             "USDT": ["aave_v3_USDT", "sparklend_USDT", "compound_v3_USDT"],
             "DAI": ["aave_v3_DAI", "sparklend_DAI"]}
WETH_BOOKS = {"WETH": ["aave_v3_WETH", "sparklend_WETH", "compound_v3_WETH"]}
SHORT_BOOKS = {"USDC": ["aave_v3_USDC", "compound_v3_USDC", "fluid_USDC", "euler_v2_USDC"],
               "USDT": ["aave_v3_USDT", "sparklend_USDT", "compound_v3_USDT", "fluid_USDT"]}
PPY = 365.0
BOOT_B = 5000
BOOT_L = 30
BOOT_L_SENS = (10, 60)
SEED = 20260909
PREREG = dict(DECISION_LAG=DECISION_LAG, LAMBDA=LAMBDA, SIGMA_WIN=SIGMA_WIN, SIGMA_MIN_OBS=SIGMA_MIN_OBS, H_HOLD=H_HOLD,
              K_REACT=K_REACT, H_REACT=H_REACT, TIERS=TIERS, HEADLINE_TIER=HEADLINE_TIER, ALONGSIDE_TIER=ALONGSIDE_TIER,
              HEADLINE_SCENARIO=HEADLINE_SCENARIO, PRIMARY_GRADED_SERIES=PRIMARY_KEY, PRIMARY_CONTROL="spot_k1 (r_v(u_t), no slope term)",
              USD_BOOKS=USD_BOOKS, SECONDARY_BOOKS=WETH_BOOKS, SHORT_VARIANT_BOOKS=SHORT_BOOKS, BOOT_L=BOOT_L, BOOT_B=BOOT_B, SEED=SEED,
              OOS="calendar year (core); calendar quarter (short-span variant)",
              GRADING="realised supply-index growth block_d -> block_{d+1}; own-deposit curve self-impact haircut on every arm",
              cost_scenarios=COST_SCENARIOS)
VMETA = {v["key"]: v for v in nv.VENUES}
SIG_POLICIES = ("kink", "spot", "spot_obs", "react", "oracle")

# the base script's scenarios must carry the SAME real-cost triplets (pre-registration cross-check)
for _sc in COST_SCENARIOS:
    for _f in ("units_q", "basefee", "tip_gwei"):
        assert base.COST_SCENARIOS[_sc][_f] == COST_SCENARIOS[_sc][_f], (_sc, _f)


# =========================================================================== data
def load_grid() -> pd.DataFrame:
    g = pd.read_csv(GRID_CSV)
    g["date"] = pd.to_datetime(g["date"], utc=True)
    g = g[g["lag_s"].abs() <= 120].drop_duplicates("date").set_index("date").sort_index()
    return g


def load_panel() -> pd.DataFrame:
    p = pd.read_csv(PANEL_CSV, low_memory=False)
    p["date"] = pd.to_datetime(p["date"], utc=True)
    p["ok_bool"] = p["ok"].map(lambda x: str(x) == "True")
    p["frozen_bool"] = p["frozen"].map(lambda x: str(x) == "True")
    return p


def supply_slope(ctype: str, segs: list, fee: float, u: float) -> float:
    """d supply_rate / du at u, on the segment containing u (same first-match convention as nv.curve_eval,
    end segments extrapolated).  ctype A: (1-fee)(a + 2 b u); ctype B (Comet supply curve): b."""
    seg = None
    for (lo, hi, a, b) in segs:
        if lo - 1e-12 <= u <= hi + 1e-12:
            seg = (a, b)
            break
    if seg is None:
        lo, hi, a, b = segs[0] if u < segs[0][0] else segs[-1]
        seg = (a, b)
    a, b = seg
    return (1.0 - fee) * (a + 2.0 * b * u) if ctype == "A" else b


class Panel:
    """Daily arrays for one book (list of venue keys) on the grid.  Everything at row d is the state observed
    at block_d; ret[d] is the realised index growth over [block_d, block_{d+1})."""

    def __init__(self, df: pd.DataFrame, grid: pd.DataFrame, keys: list[str], prices: pd.DataFrame):
        self.keys = list(keys)
        self.dates = grid.index
        n, m = len(self.dates), len(keys)
        self.n, self.m = n, m
        self.token = [VMETA[k]["token"] for k in keys]
        self.kind = [VMETA[k]["kind"] for k in keys]
        self.gas_keys = [nv.venue_gas_keys(VMETA[k]) for k in keys]
        P = df.set_index(["date", "venue"]).sort_index()
        f = lambda: np.full((n, m), np.nan)  # noqa: E731
        self.ok = np.zeros((n, m), dtype=bool)
        self.frozen = np.zeros((n, m), dtype=bool)
        (self.u_raw, self.S, self.B, self.avail, self.index, self.r_obs, self.r_borrow, self.fee, self.cap, self.price,
         self.last_update, self.liq_index_stored, self.stale) = (f() for _ in range(13))
        self.ctype = np.empty((n, m), dtype=object)
        self.segs = np.empty((n, m), dtype=object)
        self.csrc = np.empty((n, m), dtype=object)
        self.curve_id = np.empty((n, m), dtype=object)
        for j, k in enumerate(keys):
            sub = P.xs(k, level="venue").reindex(self.dates)
            self.ok[:, j] = sub["ok_bool"].fillna(False).astype(bool).to_numpy()
            self.frozen[:, j] = sub["frozen_bool"].fillna(False).astype(bool).to_numpy()
            for col, arr in (("u", self.u_raw), ("S", self.S), ("B", self.B), ("avail", self.avail), ("index", self.index),
                             ("r_obs", self.r_obs), ("r_borrow", self.r_borrow), ("rf", self.fee), ("cap", self.cap),
                             ("last_update", self.last_update), ("liq_index_stored", self.liq_index_stored), ("stale_s", self.stale)):
                arr[:, j] = pd.to_numeric(sub[col], errors="coerce").to_numpy()
            self.price[:, j] = prices[self.token[j]].reindex(self.dates).to_numpy()
            for d, rec in enumerate(sub.to_dict("records")):
                if self.ok[d, j]:
                    rec["kind"] = self.kind[j]
                    ct, sg, src = nv.row_curve(rec)
                    self.ctype[d, j], self.segs[d, j], self.csrc[d, j] = ct, sg, src
                    # identity of the curve GEOMETRY only (a curve re-deployed unchanged under a new strategy version is the same curve)
                    self.curve_id[d, j] = (ct, tuple((round(lo, 10), round(hi, 10), round(a, 12), round(b, 12)) for lo, hi, a, b in sg))
        self.fee = np.nan_to_num(self.fee, nan=0.0)
        self.exists = self.ok & np.isfinite(self.S) & (self.S > 0) & np.isfinite(self.r_obs) & np.isfinite(self.index) & np.isfinite(self.u_raw)
        # (c) rows with ok == False are MISSING: u is NaN there, never 0
        self.u = np.where(self.exists, self.u_raw, np.nan)
        # realised period return (index growth block_d -> block_{d+1}); NaN unless the venue exists on both blocks
        self.ret = np.full((n, m), np.nan)
        with np.errstate(invalid="ignore", divide="ignore"):
            self.ret[:-1] = self.index[1:] / self.index[:-1] - 1.0
        both = self.exists & np.r_[self.exists[1:], np.zeros((1, m), dtype=bool)]
        self.ret[~both] = np.nan
        # contract-exact rate and slope at the observed u with the AS-OF-DATE curve
        self.r_curve, self.slope = f(), f()
        for j in range(m):
            for d in range(n):
                if not self.exists[d, j]:
                    continue
                # SparkLend's 2023 DAI DSR strategy (306 days, 2023-03-29..2024-01-28; getBaseRate() only, no readable
                # kink) is the n-venue fallback: a FLAT borrow curve at the observed borrow rate, supply = u*rb*(1-rf),
                # slope (1-rf)*rb.  Verified on the panel: median |rel err| 0.04% vs on-chain r_obs and corr(d r_obs, d u)
                # = +0.59 on those days, i.e. the supply rate does move with u; no kink term exists there by construction.
                self.r_curve[d, j] = float(nv.supply_eval(self.ctype[d, j], self.segs[d, j], self.fee[d, j], np.array([self.u[d, j]]))[0])
                self.slope[d, j] = supply_slope(self.ctype[d, j], self.segs[d, j], self.fee[d, j], float(self.u[d, j]))
        # sigma: trailing SIGMA_WIN-day std of the daily change in u, data <= t only, >= SIGMA_MIN_OBS observations
        self.sigma = f()
        self.du = f()
        for j in range(m):
            s = pd.Series(self.u[:, j])
            du = s.diff()
            self.du[:, j] = du.to_numpy()
            self.sigma[:, j] = du.rolling(SIGMA_WIN, min_periods=SIGMA_MIN_OBS).std(ddof=1).to_numpy()
        self._hc: dict = {}

    # ---- helpers
    def cap_ok(self, d: int, x: np.ndarray) -> np.ndarray:
        cap = self.cap[d]
        room = np.where(np.isfinite(cap) & (cap > 0), cap - self.S[d], np.inf)
        return room >= x - 1e-9

    def leg_gas(self, gas: dict, d: int, j: int, side: str) -> float:
        wk, sk = self.gas_keys[j]
        return float(gas[wk if side == "w" else sk][d])

    def haircut(self, d: int, j: int, x: float) -> float:
        """rate after depositing x / rate before, on the start-of-period on-chain curve (== nv.VState.haircut)."""
        key = (d, j, round(float(x), 6))
        h = self._hc.get(key)
        if h is not None:
            return h
        S, B, fee = self.S[d, j], self.B[d, j], self.fee[d, j]
        if not (S > 0 and B > 0) or self.ctype[d, j] is None:
            h = 1.0
        else:
            s0 = float(nv.supply_eval(self.ctype[d, j], self.segs[d, j], fee, np.array([B / S]))[0])
            s1 = float(nv.supply_eval(self.ctype[d, j], self.segs[d, j], fee, np.array([B / (S + x)]))[0])
            h = s1 / s0 if s0 > 1e-12 else 1.0
        self._hc[key] = h
        return h


# =========================================================================== engine
class Run:
    __slots__ = ("pnl", "gas", "gross", "reb", "pos", "first", "nrot", "held")

    def __init__(self, n: int, m: int):
        self.pnl, self.gas, self.gross = np.zeros(n), np.zeros(n), np.zeros(n)
        self.reb = np.zeros(n, dtype=bool)
        self.pos = np.zeros((n, m))
        self.held = np.full(n, -1, dtype=int)
        self.first = -1
        self.nrot = 0


def signal_matrix(P: Panel, policy: str, lam: float = LAMBDA, k_react: int = K_REACT, rate_src: str = "curve") -> np.ndarray:
    if policy == "kink":
        r = P.r_curve if rate_src == "curve" else P.r_obs
        return r - lam * P.slope * P.sigma
    if policy == "spot":
        return P.r_curve.copy()
    if policy == "spot_obs":
        return P.r_obs.copy()
    if policy == "react":
        S = np.full((P.n, P.m), np.nan)
        for j in range(P.m):
            x = pd.Series(np.where(P.exists[:, j], P.r_obs[:, j], np.nan))
            S[:, j] = x.rolling(k_react, min_periods=k_react).mean().to_numpy()      # live on all K days, else NaN
        return S
    if policy == "oracle":
        return P.ret * PPY                       # realised NEXT-period return; used with lag 0 => perfect foresight (diagnostic)
    raise ValueError(policy)


def book_start(P: Panel, lag: int = DECISION_LAG) -> int:
    """First period d such that at the decision block d-lag BOTH the kink score and the reactive signal are finite
    for at least one existing venue -- so every arm starts on the same day (no head start for anyone)."""
    K = signal_matrix(P, "kink")
    Rc = signal_matrix(P, "react")
    for d in range(lag, P.n):
        dd = d - lag
        ok_k = (P.exists[dd] & np.isfinite(K[dd])).any()
        ok_r = (P.exists[dd] & np.isfinite(Rc[dd])).any()
        if ok_k and ok_r:
            return d
    return P.n


def run_policy(P: Panel, xi_usd: float, gas: dict, policy: str, *, lam: float = LAMBDA, h_hold: float = H_HOLD,
               lag: int = DECISION_LAG, start: int = 0, grade: str = "index", impact: str = "curve", gas_on: bool = True,
               inject: tuple | None = None, k_react: int = K_REACT, sig: np.ndarray | None = None, rate_src: str = "curve") -> Run:
    """policy: kink | spot | spot_obs | react | oracle | equal | static:<key>.
    Decision for period d uses the block of day d-lag; execution at block_d priced with day-d gas; the position earns
    period d graded with day-d state (realised index growth x self-impact haircut x day-d token price)."""
    n, m = P.n, P.m
    if policy == "oracle":
        lag = 0
    R = Run(n, m)
    SIG = None
    if policy in SIG_POLICIES:
        SIG = sig.copy() if sig is not None else signal_matrix(P, policy, lam, k_react, rate_src)
        if inject is not None:
            j_inj, d_inj, add = inject
            SIG[d_inj:, j_inj] = SIG[d_inj:, j_inj] + add
    approved = np.zeros(m, dtype=bool)
    x_cur = np.zeros(m)
    cur = -1
    xi_tok = None
    for d in range(n):
        R.pos[d] = x_cur
        R.held[d] = cur
        dd = d - lag
        if dd < 0 or dd >= n or d < start:
            continue
        live = P.exists[dd]
        if xi_tok is None:
            if not live.any() or not np.isfinite(P.price[dd][live]).all():
                continue
            xi_tok = xi_usd / P.price[dd]                      # token units per venue (identical within a same-token book)
            R.first = d
        px = P.price[dd]
        elig = live & ~P.frozen[dd] & P.cap_ok(dd, xi_tok)
        target = None                                          # int (single venue) or array (equal weight)
        if SIG is not None:
            s = np.where(elig & np.isfinite(SIG[dd]), SIG[dd], -np.inf)
            if cur < 0:
                if s.max() > -np.inf:
                    target = int(np.argmax(s))
            else:
                s_cur = float(SIG[dd, cur]) if (live[cur] and np.isfinite(SIG[dd, cur])) else -np.inf
                b = int(np.argmax(s))
                if s[b] > -np.inf and b != cur and s[b] > s_cur and x_cur[cur] <= P.avail[dd, cur] + 1e-9:
                    g_est = P.leg_gas(gas, dd, cur, "w") + P.leg_gas(gas, dd, b, "s") + (0.0 if approved[b] else float(gas["approve"][dd]))
                    tau = g_est / (x_cur[cur] * px[cur]) * PPY / h_hold          # APR-fraction hurdle, day-dd information only
                    if s[b] - s_cur > tau:
                        target = b
        elif policy == "equal":
            idx = np.where(elig)[0]
            held = set(np.where(x_cur > 0)[0].tolist())
            if len(idx) and set(idx.tolist()) != held:
                cand = np.zeros(m)
                usd = xi_usd if cur < 0 and x_cur.sum() == 0 else float((x_cur * px).sum())
                cand[idx] = usd / len(idx) / px[idx]
                feasible = all(x_cur[j] - cand[j] <= P.avail[dd, j] + 1e-9 for j in range(m) if cand[j] < x_cur[j])
                if feasible:
                    target = cand
        elif policy.startswith("static:"):
            j = P.keys.index(policy.split(":", 1)[1])
            if live[j] and x_cur[j] == 0 and x_cur.sum() == 0:
                target = j
        # ---------------- execute at block_d, day-d gas
        if target is not None:
            if isinstance(target, (int, np.integer)):
                new_x = np.zeros(m)
                new_x[target] = xi_tok[target] if cur < 0 else x_cur[cur] * px[cur] / px[target]
            else:
                new_x = np.asarray(target, dtype=float)
            legs = [(j, "w") for j in range(m) if new_x[j] < x_cur[j] - 1e-12] + [(j, "s") for j in range(m) if new_x[j] > x_cur[j] + 1e-12]
            g = 0.0
            for j, side in legs:
                g += P.leg_gas(gas, d, j, side)
                if side == "s" and not approved[j]:
                    g += float(gas["approve"][d])
                    approved[j] = True
            if legs:
                R.gas[d] = g if gas_on else 0.0
                R.reb[d] = True
                R.nrot += 1
                x_cur = new_x
                cur = int(np.argmax(x_cur)) if isinstance(target, (int, np.integer)) else -1
        R.pos[d] = x_cur
        R.held[d] = cur
        # ---------------- grade period d with day-d state
        tok = 0.0
        for j in np.where(x_cur > 0)[0]:
            if not P.exists[d, j]:
                continue
            if grade == "index":
                b0 = P.ret[d, j]
            else:
                b0 = P.r_obs[d, j] / PPY
            if not np.isfinite(b0):
                continue
            hc = P.haircut(d, j, x_cur[j]) if impact == "curve" else 1.0
            pj = P.price[d, j] if np.isfinite(P.price[d, j]) else px[j]
            tok += x_cur[j] * b0 * hc * pj
        R.gross[d] = tok
        R.pnl[d] = tok - R.gas[d]
    return R


def combine(runs: dict, panels: dict) -> tuple[np.ndarray, np.ndarray]:
    n = next(iter(panels.values())).n
    tot = np.zeros(n)
    live = np.zeros(n, dtype=bool)
    for tok, R in runs.items():
        tot += R.pnl
        if R.first >= 0:
            live[R.first:] = True
    live[-1] = False
    return tot, live


# =========================================================================== statistics (pattern of the confirmed script, reused fns)
sharpe_pf = base.sharpe_pf
gate4 = base.gate4


def boot(r: np.ndarray, L: int):
    return base.block_bootstrap(r, L, BOOT_B, SEED)


def summarise(r: np.ndarray, label: str, L: int = BOOT_L, quiet: bool = False) -> dict:
    sh, pf, ann = sharpe_pf(r)
    sl, shh, pl, ph = boot(r, L)
    out = dict(label=label, periods=int(r.size), sharpe=sh, sharpe_ci=[sl, shh], pf=pf, pf_ci=[pl, ph], ann_pnl_usd=ann,
               total_pnl_usd=float(r.sum()), block_len=L, gate4=gate4(sl, pl))
    if not quiet:
        log(f"  {label:62s} Sh {sh:+7.3f} CI[{sl:+7.3f},{shh:+7.3f}]  PF {pf:6.3f} CI[{pl:5.3f},{ph:6.3f}]  "
            f"ann ${ann:+10.0f}  total ${r.sum():+10.0f}  gate4={'PASS' if out['gate4'] else 'FAIL'}")
    return out


def period_labels(idx: pd.DatetimeIndex, kind: str) -> np.ndarray:
    if kind == "year":
        return idx.year.to_numpy().astype(str)
    return np.array([f"{d.year}Q{(d.month - 1) // 3 + 1}" for d in idx])


def by_period(idx: pd.DatetimeIndex, r: np.ndarray, kind: str) -> dict:
    lab = period_labels(idx, kind)
    out = {}
    for y in sorted(set(lab.tolist())):
        i = lab == y
        sh, pf, ann = sharpe_pf(r[i])
        out[y] = dict(days=int(i.sum()), sharpe=sh, pf=pf, total_pnl_usd=float(r[i].sum()))
    return out


def fluke_check(idx: pd.DatetimeIndex, r: np.ndarray, kind: str, L: int = BOOT_L) -> dict:
    yb = by_period(idx, r, kind)
    lab = period_labels(idx, kind)
    best = max(yb, key=lambda y: (yb[y]["sharpe"] if np.isfinite(yb[y]["sharpe"]) else -9e9))
    keep = lab != best
    rr = r[keep]
    sh, pf, ann = sharpe_pf(rr)
    sl, shh, pl, ph = boot(rr, L)
    return dict(best_period=str(best), days=int(keep.sum()), sharpe=sh, sharpe_ci=[sl, shh], pf=pf, pf_ci=[pl, ph], gate4_after_drop=gate4(sl, pl))


def full_stats(idx: pd.DatetimeIndex, r: np.ndarray, label: str, kind: str, quiet: bool = False, sens: bool = True) -> dict:
    S = summarise(r, label, quiet=quiet)
    S["by_period"] = by_period(idx, r, kind)
    S["fluke"] = fluke_check(idx, r, kind)
    S["boot_L_sens"] = {}
    if sens:
        for L in BOOT_L_SENS:
            sl, shh, pl, ph = boot(r, L)
            S["boot_L_sens"][L] = dict(sharpe_ci=[sl, shh], pf_ci=[pl, ph], gate4=gate4(sl, pl))
    S["clears"] = bool(S["gate4"] and S["fluke"]["gate4_after_drop"])
    if not quiet:
        f = S["fluke"]
        log(f"    OOS by {kind}: " + "; ".join(f"{y}: Sh {v['sharpe']:+.2f} PF {v['pf']:.2f} ${v['total_pnl_usd']:+,.0f}" for y, v in S["by_period"].items()))
        log(f"    fluke (drop best {kind} {f['best_period']}): Sh {f['sharpe']:+.3f} CI[{f['sharpe_ci'][0]:+.3f},{f['sharpe_ci'][1]:+.3f}]  "
            f"PF {f['pf']:.3f} CI[{f['pf_ci'][0]:.3f},{f['pf_ci'][1]:.3f}] -> {'PASS' if f['gate4_after_drop'] else 'FAIL'}"
            + ("; " + "  ".join(f"L={L}: {'PASS' if v['gate4'] else 'FAIL'}" for L, v in S["boot_L_sens"].items()) if S["boot_L_sens"] else ""))
    return S


# =========================================================================== one full grading pass for a set of books
POLS = ("kink", "spot", "react", "equal")


def grade_books(panels: dict, starts: dict, tier: float, gas: dict, kind: str, label: str, quiet: bool, sens: bool = True,
                extra_pols: tuple = (), **kw) -> tuple[dict, dict]:
    R = {}
    for tok, P in panels.items():
        R[tok] = {p: run_policy(P, tier, gas, p, start=starts[tok], **kw) for p in POLS + extra_pols}
        R[tok]["static"] = {k: run_policy(P, tier, gas, f"static:{k}", start=starts[tok], **kw) for k in P.keys}
    comb = {}
    for p in POLS + extra_pols:
        comb[p], live = combine({t: R[t][p] for t in panels}, panels)
    stat_best = {}
    for tok in panels:
        st = {k: R[tok]["static"][k].pnl for k in panels[tok].keys}
        bestk = max(st, key=lambda k: st[k][live].sum())
        stat_best[tok] = (bestk, st[bestk])
    comb["static_best"] = sum(v[1] for v in stat_best.values())
    idx = next(iter(panels.values())).dates
    yrs = live.sum() / PPY
    ann = {p: float(comb[p][live].sum() / yrs / (tier * len(panels)) * 100) for p in comb}
    G = {"G_i_kink_minus_spot_k1": comb["kink"] - comb["spot"],
         "G_ii_kink_minus_react7": comb["kink"] - comb["react"],
         "G_iii_kink_minus_static_best": comb["kink"] - comb["static_best"],
         "G_iv_kink_minus_equal": comb["kink"] - comb["equal"]}
    S = {}
    for gk, series in G.items():
        S[gk] = full_stats(idx[live], series[live], f"{label}: {gk}", kind, quiet=quiet, sens=sens)
    # the control's own standing (so the reader can see whether the K=1 spot rule itself has an edge)
    S["control_spot_minus_react7"] = summarise((comb["spot"] - comb["react"])[live], f"{label}: control SPOT(K=1) minus REACT(K=7)", quiet=quiet)
    S["control_spot_minus_static_best"] = summarise((comb["spot"] - comb["static_best"])[live], f"{label}: control SPOT(K=1) minus best static", quiet=quiet)
    S["control_react7_minus_static_best"] = summarise((comb["react"] - comb["static_best"])[live], f"{label}: REACT(K=7) minus best static", quiet=True)
    S["ann_pct"] = ann
    S["live_days"] = int(live.sum())
    S["rotations"] = {p: int(sum(R[t][p].nrot for t in panels)) for p in POLS + extra_pols}
    S["total_gas_usd"] = {p: float(sum(R[t][p].gas.sum() for t in panels)) for p in POLS + extra_pols}
    S["static_best_venue"] = {t: v[0] for t, v in stat_best.items()}
    S["per_book_net_usd"] = {t: {p: float(R[t][p].pnl[live].sum()) for p in POLS} for t in panels}
    # agreement between the kink and spot arms
    agree = {}
    for t, P in panels.items():
        hk, hs = R[t]["kink"].held, R[t]["spot"].held
        lv = (hk >= 0) & (hs >= 0)
        agree[t] = dict(days=int(lv.sum()), same_venue_frac=float((hk[lv] == hs[lv]).mean()) if lv.any() else None)
    S["kink_vs_spot_same_venue"] = agree
    if not quiet:
        log(f"    ann NET return on capital: " + "  ".join(f"{p} {ann[p]:+.3f}%" for p in ("kink", "spot", "react", "equal", "static_best"))
            + f";  rotations {S['rotations']};  gas $ {({p: round(v) for p, v in S['total_gas_usd'].items()})}")
        log(f"    best static venue per book {S['static_best_venue']};  kink & spot in the same venue: "
            + ", ".join(f"{t} {v['same_venue_frac']:.3f}" for t, v in agree.items() if v['same_venue_frac'] is not None))
    return S, R


# =========================================================================== MAIN
def main(args):
    T0 = time.time()
    global BOOT_B
    if args.quick:
        BOOT_B = 400
    log("=" * 118)
    log("Kinked-Curve Kink-Proximity Rate Anticipation -- Aave v3 / SparkLend / Compound v3 (USD headline; WETH + Fluid/Euler secondary)")
    log(f"run started {pd.Timestamp.now('UTC'):%Y-%m-%d %H:%M:%S} UTC   argv={sys.argv[1:]}")
    log(f"PRE-REGISTERED: lag={DECISION_LAG}  LAMBDA={LAMBDA}  SIGMA_WIN={SIGMA_WIN} (min {SIGMA_MIN_OBS} obs)  H_HOLD={H_HOLD}  control(ii) K={K_REACT} H={H_REACT}  "
        f"tiers={[int(t) for t in TIERS]} per book  headline=${HEADLINE_TIER:,.0f} {HEADLINE_SCENARIO} (${ALONGSIDE_TIER:,.0f} alongside)  "
        f"PRIMARY graded series = {PRIMARY_KEY}  BOOT_L={BOOT_L} B={BOOT_B} SEED={SEED}")
    log("=" * 118)

    # ---------------- data (all from disk; no RPC)
    log("\n[1] Grid, prices, panel (all on disk)")
    grid = load_grid()
    panel = load_panel()
    dates = pd.DatetimeIndex(sorted(panel["date"].unique()))
    grid = grid.reindex(dates)
    assert grid["block"].notna().all(), "grid does not cover the panel dates"
    eth = nv.eth_price_2300utc(dates)
    prices = nv.token_prices_usd(dates, eth).bfill(limit=3)      # USDC has no Llama price on the first grid day
    log(f"  {len(dates)} days {dates[0].date()} .. {dates[-1].date()}; ETH 23:00 UTC first ${eth.iloc[0]:.0f} last ${eth.iloc[-1]:.0f}; "
        f"base fee gwei p10/p50/p90 {grid['basefee_gwei'].quantile(.1):.2f}/{grid['basefee_gwei'].median():.2f}/{grid['basefee_gwei'].quantile(.9):.2f}")
    log(f"  panel rows {len(panel)}; ok rows per venue: " + ", ".join(f"{k}={int(v)}" for k, v in panel.groupby('venue')['ok_bool'].sum().items()))

    log("\n[2] Gas units (REAL receipts, reused from the sibling measurement CSVs) and cost scenarios")
    uq = nv.gas_unit_quantiles()
    for k_, v in uq.items():
        log(f"  {k_:20s} n={v['n']:4d} p25 {v['p25']:8.0f} p50 {v['p50']:8.0f} p75 {v['p75']:8.0f}  [{v.get('fallback', v.get('source', ''))}]")
    gas = {sc: nv.gas_table(grid, eth, uq, sc) for sc in COST_SCENARIOS}
    for sc in COST_SCENARIOS:
        g = gas[sc]
        log(f"  {sc:12s} {COST_SCENARIOS[sc]}  Aave withdraw+supply USD: median ${np.median(g['aave_withdraw'] + g['aave_supply']):.2f}  "
            f"p90 ${np.quantile(g['aave_withdraw'] + g['aave_supply'], .9):.2f}  max ${np.max(g['aave_withdraw'] + g['aave_supply']):.2f}; approve median ${np.median(g['approve']):.2f}")

    # ---------------- books
    log("\n[3] Books: contract-exact rate r_v(u), slope s_v(u), sigma_v -- from the AS-OF-DATE on-chain curve")
    books = {t: Panel(panel, grid, ks, prices) for t, ks in USD_BOOKS.items()}
    weth = {t: Panel(panel, grid, ks, prices) for t, ks in WETH_BOOKS.items()}
    short = {t: Panel(panel, grid, ks, prices) for t, ks in SHORT_BOOKS.items()}
    starts = {t: book_start(P) for t, P in books.items()}
    starts_w = {t: book_start(P) for t, P in weth.items()}
    venue_diag = {}
    for grp in (books, weth, short):
        for t, P in grp.items():
            for j, k in enumerate(P.keys):
                if k in venue_diag:
                    continue
                ex = P.exists[:, j]
                if not ex.any():
                    continue
                anc = P.r_obs[ex, j] / np.where(P.r_curve[ex, j] > 1e-9, P.r_curve[ex, j], np.nan)
                kinks = []
                for d in np.where(ex)[0]:
                    sg = P.segs[d, j]
                    kinks.append(sg[1][0] if len(sg) > 1 else np.nan)
                kinks = np.array(kinks, dtype=float)
                above = np.nanmean(P.u[ex, j] > kinks) if np.isfinite(kinks).any() else np.nan
                srcs = pd.Series(P.csrc[ex, j]).value_counts().to_dict()
                venue_diag[k] = dict(days=int(ex.sum()), first=str(P.dates[ex][0].date()), last=str(P.dates[ex][-1].date()),
                                     distinct_curves=int(len(set(P.curve_id[ex, j].tolist()))), curve_sources=srcs,
                                     u_med=float(np.nanmedian(P.u[ex, j])), frac_days_above_kink=float(above) if np.isfinite(above) else None,
                                     r_curve_med_pct=float(np.nanmedian(P.r_curve[ex, j]) * 100), slope_med=float(np.nanmedian(P.slope[ex, j])),
                                     slope_p90=float(np.nanquantile(P.slope[ex, j], .9)), sigma_med=float(np.nanmedian(P.sigma[ex, j])),
                                     penalty_med_pp=float(np.nanmedian(P.slope[ex, j] * P.sigma[ex, j]) * 100),
                                     penalty_p90_pp=float(np.nanquantile(P.slope[ex, j] * P.sigma[ex, j], .9) * 100),
                                     anchor_med=float(np.nanmedian(anc)), anchor_p10=float(np.nanquantile(anc, .1)), anchor_p90=float(np.nanquantile(anc, .9)),
                                     frac_anchor_off_5pct=float(np.nanmean(np.abs(anc - 1) > 0.05)),
                                     S_med=float(np.nanmedian(P.S[ex, j])))
                v = venue_diag[k]
                log(f"  {k:18s} {v['days']:4d}d {v['first']}..{v['last']}  curves {v['distinct_curves']:2d} {srcs}  u med {v['u_med']:.3f}  above-kink {v['frac_days_above_kink'] if v['frac_days_above_kink'] is None else round(v['frac_days_above_kink'], 3)}  "
                    f"r_curve med {v['r_curve_med_pct']:.2f}%  slope med {v['slope_med']:.3f} p90 {v['slope_p90']:.3f}  sigma med {v['sigma_med']:.4f}  penalty med {v['penalty_med_pp']:.2f}pp p90 {v['penalty_p90_pp']:.2f}pp  "
                    f"anchor r_obs/r_curve med {v['anchor_med']:.3f} [{v['anchor_p10']:.3f},{v['anchor_p90']:.3f}] off>5% {v['frac_anchor_off_5pct']:.2f}")
    log("  book start (first period where BOTH kink and reactive signals are finite): " + ", ".join(f"{t} {books[t].dates[starts[t]].date()}" for t in books)
        + "; WETH " + ", ".join(f"{weth[t].dates[starts_w[t]].date()}" for t in weth))

    # ---------------- runs: scenarios x tiers (USD headline books)
    log("\n[4] USD books -- scenarios x tiers.  Arms: KINK (score) | SPOT K=1 (primary control) | REACT K=7 | EQUAL | best STATIC")
    results = {}
    runs_all = {}
    t_run = time.time()
    for scen in COST_SCENARIOS:
        for tier in TIERS:
            quiet = not (scen == HEADLINE_SCENARIO and tier in (HEADLINE_TIER, ALONGSIDE_TIER))
            if not quiet:
                log(f"\n  --- {scen}  ${tier:,.0f} per book ---")
            S, R = grade_books(books, starts, tier, gas[scen], "year", f"{scen} ${tier / 1e6:g}M", quiet)
            results[f"{scen}|{int(tier)}"] = S
            runs_all[(scen, tier)] = R
        log(f"  [{scen} done, {time.time() - t_run:.0f}s]")

    # ---------------- capital curve
    log("\n[5] CAPITAL CURVE (typical): KINK minus each control by tier")
    log("  tier      | KINK ann%  SPOT ann%  REACT ann%  EQ ann%  STATIC ann% | G_i Sh  PF  clears | G_ii Sh  PF  clears | rot kink/spot/react")
    cc = {}
    for tier in TIERS:
        S = results[f"{HEADLINE_SCENARIO}|{int(tier)}"]
        a, g1, g2 = S["ann_pct"], S["G_i_kink_minus_spot_k1"], S["G_ii_kink_minus_react7"]
        cc[int(tier)] = dict(ann=a, g_i=dict(sharpe=g1["sharpe"], pf=g1["pf"], clears=g1["clears"], sharpe_ci=g1["sharpe_ci"], pf_ci=g1["pf_ci"]),
                             g_ii=dict(sharpe=g2["sharpe"], pf=g2["pf"], clears=g2["clears"], sharpe_ci=g2["sharpe_ci"], pf_ci=g2["pf_ci"]), rotations=S["rotations"])
        log(f"  ${tier / 1e6:5.2f}M   | {a['kink']:+8.3f}  {a['spot']:+8.3f}  {a['react']:+9.3f}  {a['equal']:+7.3f}  {a['static_best']:+9.3f}   | "
            f"{g1['sharpe']:+6.2f} {g1['pf']:5.2f} {'PASS' if g1['clears'] else 'FAIL':6s} | {g2['sharpe']:+6.2f} {g2['pf']:5.2f} {'PASS' if g2['clears'] else 'FAIL':6s} | "
            f"{S['rotations']['kink']}/{S['rotations']['spot']}/{S['rotations']['react']}")
    log("  other scenarios at the headline tier: " + "; ".join(
        f"{sc}: G_i Sh {results[f'{sc}|{int(HEADLINE_TIER)}']['G_i_kink_minus_spot_k1']['sharpe']:+.2f} PF {results[f'{sc}|{int(HEADLINE_TIER)}']['G_i_kink_minus_spot_k1']['pf']:.2f} "
        f"{'PASS' if results[f'{sc}|{int(HEADLINE_TIER)}']['G_i_kink_minus_spot_k1']['clears'] else 'FAIL'}" for sc in COST_SCENARIOS))

    # ---------------- headline + PRE-REGISTRATION ENFORCEMENT (programmatic)
    H = results[f"{HEADLINE_SCENARIO}|{int(HEADLINE_TIER)}"]
    assert PRIMARY_KEY in H and PREREG["PRIMARY_GRADED_SERIES"] == PRIMARY_KEY
    Hp = H[PRIMARY_KEY]
    clears = bool(Hp["gate4"] and Hp["fluke"]["gate4_after_drop"])
    assert clears == bool(gate4(Hp["sharpe_ci"][0], Hp["pf_ci"][0]) and gate4(Hp["fluke"]["sharpe_ci"][0], Hp["fluke"]["pf_ci"][0]))
    beats_ii = bool(H["G_ii_kink_minus_react7"]["clears"])
    if clears:
        verdict = "curve mechanics: KINK beats the K=1 spot control (primary) on gate 4 + fluke"
    elif beats_ii:
        verdict = "smoothing removal, not curve mechanics: KINK beats the K=7 reactive rule but NOT the K=1 spot control"
    else:
        verdict = "no edge: KINK beats neither the K=1 spot control nor the K=7 reactive rule on gate 4 + fluke"
    enforcement = dict(primary_series=PRIMARY_KEY, headline_scenario=HEADLINE_SCENARIO, headline_tier=HEADLINE_TIER,
                       clears_bar_derived_only_from=PRIMARY_KEY, enforced_in_code=True,
                       control_arms_run_regardless=dict(spot_k1=bool(H["G_i_kink_minus_spot_k1"]["periods"] > 0), react7=bool(H["G_ii_kink_minus_react7"]["periods"] > 0),
                                                        static_best=bool(H["G_iii_kink_minus_static_best"]["periods"] > 0), equal=bool(H["G_iv_kink_minus_equal"]["periods"] > 0)),
                       verdict_rule="clears_bar := gate4(G_i) AND fluke(G_i); if G_ii clears but G_i does not -> 'smoothing removal, not curve mechanics'")

    # ---------------- secondary: WETH book (different numeraire; never mixed into the USD headline)
    log(f"\n[6] SECONDARY: WETH book (typical, ${HEADLINE_TIER:,.0f} and ${ALONGSIDE_TIER:,.0f}) -- reported separately")
    sec = {}
    for tier in (HEADLINE_TIER, ALONGSIDE_TIER):
        S, _ = grade_books(weth, starts_w, tier, gas[HEADLINE_SCENARIO], "year", f"WETH typical ${tier / 1e6:g}M", quiet=False, sens=False)
        sec[int(tier)] = S

    # ---------------- short-span variant (Fluid / Euler), quarterly OOS
    log(f"\n[7] SHORT-SPAN VARIANT: USDC/USDT books with Fluid + Euler v2 added (quarterly OOS; typical; from the first short-venue day)")
    var = {}
    try:
        first_short = {}
        for t, P in short.items():
            sj = [j for j, k in enumerate(P.keys) if k.startswith(("fluid", "euler"))]
            first_short[t] = int(np.argmax(P.exists[:, sj].any(1))) + DECISION_LAG
        st0 = max(first_short.values())
        starts_s = {t: max(book_start(P), st0) for t, P in short.items()}
        log(f"  start {short['USDC'].dates[st0].date()} (first day a Fluid/Euler venue exists + lag)")
        for tier in (HEADLINE_TIER, TIERS[-1]):
            S, _ = grade_books(short, starts_s, tier, gas[HEADLINE_SCENARIO], "quarter", f"variant typical ${tier / 1e6:g}M", quiet=False, sens=False)
            var[int(tier)] = S
    except Exception as e:  # noqa: BLE001
        log(f"  variant failed: {e!r}")
        var["error"] = repr(e)

    # ---------------- diagnostics (typical, headline tier, USD books)
    log(f"\n[8] DIAGNOSTICS (typical, ${HEADLINE_TIER:,.0f} per book, USD books) -- never used to pick the headline")
    diag = {}
    gT = gas[HEADLINE_SCENARIO]
    idx = books["USDC"].dates

    def variant(label, kind="year", **kw):
        S, _ = grade_books(books, starts, HEADLINE_TIER, kw.pop("gas_", gT), kind, label, quiet=True, sens=False, **kw)
        g1, g2 = S["G_i_kink_minus_spot_k1"], S["G_ii_kink_minus_react7"]
        log(f"    {label:52s} G_i Sh {g1['sharpe']:+.2f} CI[{g1['sharpe_ci'][0]:+.2f},{g1['sharpe_ci'][1]:+.2f}] PF {g1['pf']:.2f} CI[{g1['pf_ci'][0]:.2f},{g1['pf_ci'][1]:.2f}] "
            f"{'PASS' if g1['clears'] else 'FAIL'} | G_ii Sh {g2['sharpe']:+.2f} CI[{g2['sharpe_ci'][0]:+.2f},{g2['sharpe_ci'][1]:+.2f}] PF {g2['pf']:.2f} {'PASS' if g2['clears'] else 'FAIL'} "
            f"| ann kink {S['ann_pct']['kink']:+.3f}% spot {S['ann_pct']['spot']:+.3f}% react {S['ann_pct']['react']:+.3f}%  rot {S['rotations']['kink']}/{S['rotations']['spot']}")
        return S

    log("  LAMBDA sensitivity (LAMBDA=0 is the spot control itself -> G_i identically 0):")
    diag["lambda"] = {}
    for lam in (0.25, 0.5, 2.0, 4.0):
        diag["lambda"][lam] = variant(f"LAMBDA={lam}", lam=lam)
    log("  H_HOLD sensitivity:")
    diag["h_hold"] = {h: variant(f"H_HOLD={h}", h_hold=float(h)) for h in (7, 90)}
    log("  grading / cost robustness:")
    diag["no_self_impact"] = variant("grading: NO self-impact haircut", impact="none")
    diag["snapshot_accrual"] = variant("grading: snapshot-rate proxy (r_obs/365)", grade="snapshot")
    diag["gas_x3"] = variant("gas x3", gas_=nv.gas_table(grid, eth, uq, HEADLINE_SCENARIO, gas_mult=3.0))
    diag["gas_x10"] = variant("gas x10", gas_=nv.gas_table(grid, eth, uq, HEADLINE_SCENARIO, gas_mult=10.0))
    diag["score_on_r_obs"] = variant("score level = observed r_obs (slope term unchanged)", rate_src="obs")
    diag["lag0"] = variant("decision lag 0 (state at the period-start block)", lag=0)
    diag["lag2"] = variant("decision lag 2", lag=2)

    # mechanism check: does the fragility term predict the subsequent rate decline?  (forward-looking; diagnostic only)
    log("  mechanism: forward 30-day realised supply APR minus today's r_curve, regressed on the fragility term s*sigma (pooled USD venues):")
    xs, ys, kk_above, kk_below, e_spot, e_kink = [], [], [], [], [], []
    for t, P in books.items():
        for j in range(P.m):
            for d in range(P.n - H_HOLD):
                if not P.exists[d, j] or not np.isfinite(P.sigma[d, j]):
                    continue
                w = P.ret[d:d + H_HOLD, j]
                if np.isfinite(w).sum() < H_HOLD * 0.8:
                    continue
                fwd = float(np.nanmean(w)) * PPY
                pen = P.slope[d, j] * P.sigma[d, j]
                xs.append(pen)
                ys.append(fwd - P.r_curve[d, j])
                e_spot.append(abs(fwd - P.r_curve[d, j]))
                e_kink.append(abs(fwd - (P.r_curve[d, j] - LAMBDA * pen)))
                sg = P.segs[d, j]
                kink_u = sg[1][0] if len(sg) > 1 else np.nan
                (kk_above if (np.isfinite(kink_u) and P.u[d, j] > kink_u) else kk_below).append(fwd - P.r_curve[d, j])
    xs, ys = np.array(xs), np.array(ys)
    beta = float(np.polyfit(xs, ys, 1)[0]) if len(xs) > 10 else np.nan
    corr = float(np.corrcoef(xs, ys)[0, 1]) if len(xs) > 10 else np.nan
    diag["mechanism"] = dict(n=int(len(xs)), beta_fwd_change_on_penalty=beta, corr=corr, implied_lambda=-beta,
                             mean_fwd_change_above_kink_pp=float(np.mean(kk_above) * 100) if kk_above else None, n_above=len(kk_above),
                             mean_fwd_change_below_kink_pp=float(np.mean(kk_below) * 100) if kk_below else None, n_below=len(kk_below),
                             mae_spot_pp=float(np.mean(e_spot) * 100), mae_kink_pp=float(np.mean(e_kink) * 100))
    dm = diag["mechanism"]
    log(f"    n={dm['n']} venue-days: beta = {beta:+.3f} (corr {corr:+.3f}); implied LAMBDA = {-beta:+.3f} vs pre-registered {LAMBDA}; "
        f"mean forward 30d change: above kink {dm['mean_fwd_change_above_kink_pp']:+.2f}pp (n={dm['n_above']}) vs below {dm['mean_fwd_change_below_kink_pp']:+.2f}pp (n={dm['n_below']}); "
        f"MAE of the 30d-forward rate: spot {dm['mae_spot_pp']:.2f}pp vs kink score {dm['mae_kink_pp']:.2f}pp")

    # oracle upper bound (perfect 1-day foresight, gas paid) and capture
    RH = runs_all[(HEADLINE_SCENARIO, HEADLINE_TIER)]
    orc = {t: run_policy(books[t], HEADLINE_TIER, gT, "oracle", start=starts[t]) for t in books}
    o_c, live = combine(orc, books)
    k_c, _ = combine({t: RH[t]["kink"] for t in books}, books)
    s_c, _ = combine({t: RH[t]["spot"] for t in books}, books)
    diag["oracle"] = dict(oracle_minus_spot=float((o_c - s_c)[live].sum()), kink_minus_spot=float((k_c - s_c)[live].sum()))
    log(f"  oracle (perfect next-day foresight, gas paid) minus SPOT: ${diag['oracle']['oracle_minus_spot']:+,.0f}; KINK minus SPOT ${diag['oracle']['kink_minus_spot']:+,.0f}")
    # cross-stablecoin, all 7 USD venues in ONE book, NO swap cost (upper bound; not gradeable)
    try:
        allk = [k for ks in USD_BOOKS.values() for k in ks]
        Pall = Panel(panel, grid, allk, prices)
        st_all = {"ALL": book_start(Pall)}
        S, _ = grade_books({"ALL": Pall}, st_all, HEADLINE_TIER, gT, "year", "cross-stable 7-venue book, NO swap cost (upper bound)", quiet=True, sens=False)
        g1 = S["G_i_kink_minus_spot_k1"]
        diag["cross_stable_no_swap_cost"] = dict(G_i=g1, G_ii=S["G_ii_kink_minus_react7"], ann_pct=S["ann_pct"], rotations=S["rotations"])
        log(f"  cross-stable 7-venue book (NO swap cost, NO principal-price exposure; upper bound only): G_i Sh {g1['sharpe']:+.2f} CI[{g1['sharpe_ci'][0]:+.2f},{g1['sharpe_ci'][1]:+.2f}] "
            f"PF {g1['pf']:.2f} {'PASS' if g1['clears'] else 'FAIL'}; ann kink {S['ann_pct']['kink']:+.3f}% spot {S['ann_pct']['spot']:+.3f}% react {S['ann_pct']['react']:+.3f}%; rot {S['rotations']}")
    except Exception as e:  # noqa: BLE001
        diag["cross_stable_no_swap_cost"] = dict(error=repr(e))
        log(f"  cross-stable diagnostic failed: {e!r}")
    # where does G_i come from?  per book x year attribution and time-in-venue
    attr = {}
    for t, P in books.items():
        g = RH[t]["kink"].pnl - RH[t]["spot"].pnl
        yr = P.dates.year.to_numpy()
        attr[t] = {int(y): float(g[(yr == y) & live].sum()) for y in sorted(set(yr.tolist()))}
        tv = {k: float((RH[t]["kink"].held == j).mean()) for j, k in enumerate(P.keys)}
        ts = {k: float((RH[t]["spot"].held == j).mean()) for j, k in enumerate(P.keys)}
        log(f"  {t}: G_i by year {attr[t]}; time in venue KINK {({k: round(v, 3) for k, v in tv.items()})} SPOT {({k: round(v, 3) for k, v in ts.items()})}")
    diag["attribution_G_i_book_year"] = attr

    # ---------------- BUG-CLASS CHECKS
    log("\n[9] BUG-CLASS CHECKS")
    bugs = {}
    # (a) look-ahead via curve params: the AS-OF curve is used, never today's snapshot
    fa = {}
    for t, P in books.items():
        for j, k in enumerate(P.keys):
            ex = P.exists[:, j]
            used = len(set(P.curve_id[ex, j].tolist()))
            sub = panel[(panel["venue"] == k) & panel["ok_bool"]]
            if P.kind[j] == "comet":
                in_panel = int(sub[["kink", "s_lo", "s_hi", "s_base"]].round(12).drop_duplicates().shape[0])
            else:
                in_panel = int(pd.Series(np.where(sub["curve_raw"].notna(), sub["curve_raw"].astype(str), "fallback:" + sub["r_borrow"].round(12).astype(str))).nunique())
            # frozen-at-last-day counterfactual: recompute the score with the LAST day's curve on every day
            dl = int(np.where(ex)[0][-1])
            ct, sg, fee_l = P.ctype[dl, j], P.segs[dl, j], P.fee[dl, j]
            rc_last = np.array([float(nv.supply_eval(ct, sg, fee_l, np.array([u]))[0]) if np.isfinite(u) else np.nan for u in P.u[:, j]])
            sl_last = np.array([supply_slope(ct, sg, fee_l, float(u)) if np.isfinite(u) else np.nan for u in P.u[:, j]])
            score_asof = P.r_curve[:, j] - LAMBDA * P.slope[:, j] * P.sigma[:, j]
            score_last = rc_last - LAMBDA * sl_last * P.sigma[:, j]
            m_ = ex & np.isfinite(score_asof) & np.isfinite(score_last)
            differs = float(np.mean(np.abs(score_asof[m_] - score_last[m_]) > 1e-9)) if m_.any() else None
            # first curve change: the slope used on that date must come from the NEW curve, the day before from the OLD one
            chg = [d for d in range(1, P.n) if ex[d] and ex[d - 1] and P.curve_id[d, j] != P.curve_id[d - 1, j]]
            ex_chg = None
            if chg:
                d = chg[0]
                s_new = supply_slope(P.ctype[d, j], P.segs[d, j], P.fee[d, j], float(P.u[d, j]))
                s_old = supply_slope(P.ctype[d - 1, j], P.segs[d - 1, j], P.fee[d - 1, j], float(P.u[d, j]))
                ex_chg = dict(date=str(P.dates[d].date()), slope_used=float(P.slope[d, j]), slope_from_new_curve=float(s_new), slope_from_old_curve_at_same_u=float(s_old),
                              used_equals_new=bool(abs(P.slope[d, j] - s_new) < 1e-12), curve_changes=len(chg))
            fa[k] = dict(distinct_curves_used=used, distinct_curves_in_panel=in_panel, frac_days_score_differs_if_curve_frozen_at_last=differs, first_change=ex_chg)
    bugs["a_curve_lookahead"] = fa
    ok_a = all(v["distinct_curves_used"] == v["distinct_curves_in_panel"] and (v["first_change"] is None or v["first_change"]["used_equals_new"]) for v in fa.values())
    bugs["a_ok"] = bool(ok_a)
    log(f"  (a) curve look-ahead: distinct curves used == distinct in panel for every venue: {ok_a}; "
        + "; ".join(f"{k}: {v['distinct_curves_used']}/{v['distinct_curves_in_panel']} curves, score differs on {v['frac_days_score_differs_if_curve_frozen_at_last']:.0%} of days if the curve were frozen at the last day"
                    + (f", first change {v['first_change']['date']} slope used {v['first_change']['slope_used']:.3f} = new {v['first_change']['slope_from_new_curve']:.3f} (old would be {v['first_change']['slope_from_old_curve_at_same_u']:.3f})" if v['first_change'] else "")
                    for k, v in fa.items()))
    # (b) off-by-one: r_obs at t is the rate EARNED over [t, t+1): exact accrual identity + no-interaction days + fwd/bwd fit
    fb = {}
    SPY = nv.SPY
    for t, P in {**books, **weth}.items():
        for j, k in enumerate(P.keys):
            ex = P.exists[:, j]
            row = {}
            if P.kind[j] == "aave":
                m_ = ex & np.isfinite(P.liq_index_stored[:, j]) & np.isfinite(P.last_update[:, j])
                bts = grid["block_ts"].to_numpy().astype(float)
                pred = P.liq_index_stored[m_, j] * (1 + P.r_obs[m_, j] * (bts[m_] - P.last_update[m_, j]) / SPY)
                row["accrual_identity_max_rel"] = float(np.max(np.abs(pred / P.index[m_, j] - 1)))
            g = P.ret[:, j]
            bts = grid["block_ts"].to_numpy().astype(float)
            dt = np.r_[bts[1:] - bts[:-1], np.nan] / SPY
            fwd = P.r_obs[:, j] * dt
            bwd = np.r_[P.r_obs[1:, j], np.nan] * dt
            m_ = np.isfinite(g) & np.isfinite(fwd) & np.isfinite(bwd) & (fwd > 0) & (bwd > 0)
            row["corr_fwd"] = float(np.corrcoef(g[m_], fwd[m_])[0, 1])
            row["corr_bwd"] = float(np.corrcoef(g[m_], bwd[m_])[0, 1])
            row["med_relerr_fwd"] = float(np.median(np.abs(g[m_] / fwd[m_] - 1)))
            row["med_relerr_bwd"] = float(np.median(np.abs(g[m_] / bwd[m_] - 1)))
            if np.isfinite(P.last_update[:, j]).any():
                noint = m_ & (np.r_[P.last_update[1:, j], np.nan] == P.last_update[:, j])
                row["no_interaction_days"] = int(noint.sum())
                row["no_interaction_max_relerr_fwd"] = float(np.max(np.abs(g[noint] / fwd[noint] - 1))) if noint.any() else None
            fb[k] = row
    bugs["b_offbyone"] = fb
    noint_ok = all((v.get("no_interaction_max_relerr_fwd") is None or v["no_interaction_max_relerr_fwd"] < 2e-3) for v in fb.values())
    ident_ok = all(v.get("accrual_identity_max_rel", 0.0) < 1e-9 for v in fb.values())
    bugs["b_ok"] = bool(noint_ok and ident_ok)
    log(f"  (b) off-by-one: Aave accrual identity index == liq_index_stored*(1+r_obs*(ts-last_update)/SPY) max rel err {max(v.get('accrual_identity_max_rel', 0) for v in fb.values()):.1e} -> {ident_ok}; "
        f"on venue-days with NO interaction between blocks the realised growth equals r_obs[t]*dt/SPY: "
        + ", ".join(f"{k} n={v['no_interaction_days']} max rel err {v['no_interaction_max_relerr_fwd']:.1e}" for k, v in fb.items() if v.get("no_interaction_days"))
        + f" -> {noint_ok}; fwd vs bwd corr: " + ", ".join(f"{k} {v['corr_fwd']:.3f}/{v['corr_bwd']:.3f}" for k, v in fb.items()))
    # (c) ok == False rows are missing, never u = 0
    fc = {}
    for t, P in {**books, **weth, **short}.items():
        for j, k in enumerate(P.keys):
            if k in fc:
                continue
            notok = ~P.ok[:, j]
            fc[k] = dict(rows_not_ok=int(notok.sum()), raw_u_zero_on_not_ok=int(np.sum(np.nan_to_num(P.u_raw[notok, j], nan=-1) == 0)),
                         exists_on_not_ok=int(P.exists[notok, j].sum()), u_nan_on_not_ok=bool(np.all(np.isnan(P.u[notok, j]))),
                         score_nan_on_not_ok=bool(np.all(np.isnan((P.r_curve - LAMBDA * P.slope * P.sigma)[notok, j]))))
    bugs["c_not_ok_rows"] = fc
    bugs["c_ok"] = bool(all(v["exists_on_not_ok"] == 0 and v["u_nan_on_not_ok"] and v["score_nan_on_not_ok"] for v in fc.values()))
    log(f"  (c) ok==False rows treated as missing (u NaN, score NaN, never enters exists): {bugs['c_ok']}; "
        + ", ".join(f"{k} {v['rows_not_ok']} rows (raw u==0 on {v['raw_u_zero_on_not_ok']})" for k, v in fc.items() if v['rows_not_ok']))
    # (d) cost sign
    allg = np.concatenate([RH[t]["kink"].gas for t in books])
    allr = np.concatenate([RH[t]["kink"].reb for t in books])
    Rnog = {t: run_policy(books[t], HEADLINE_TIER, gT, "kink", start=starts[t], gas_on=False) for t in books}
    bugs["d_cost_sign"] = dict(gas_min=float(allg.min()), gas_only_on_rotation_days=bool((allg[~allr] == 0).all()), gas_positive_on_all_rotations=bool((allg[allr] > 0).all()),
                               net_le_gross_all_days=bool(all(np.all(RH[t]["kink"].pnl <= RH[t]["kink"].gross + 1e-9) for t in books)),
                               costfree_total=float(sum(Rnog[t].pnl.sum() for t in books)), costed_total=float(sum(RH[t]["kink"].pnl.sum() for t in books)),
                               mean_gas_per_rotation=float(allg[allr].mean()) if allr.any() else None)
    bd = bugs["d_cost_sign"]
    bugs["d_ok"] = bool(bd["gas_min"] >= 0 and bd["gas_only_on_rotation_days"] and bd["gas_positive_on_all_rotations"] and bd["net_le_gross_all_days"] and bd["costfree_total"] >= bd["costed_total"])
    log(f"  (d) cost sign: gas min {bd['gas_min']:.4f}; only on rotation days {bd['gas_only_on_rotation_days']}; >0 on every rotation {bd['gas_positive_on_all_rotations']}; "
        f"net<=gross every day {bd['net_le_gross_all_days']}; cost-free ${bd['costfree_total']:+,.0f} >= costed ${bd['costed_total']:+,.0f}; mean gas/rotation ${bd['mean_gas_per_rotation']:.2f} -> {bugs['d_ok']}")
    # (e) the K=1 control arm is run and reported regardless of who wins
    bugs["e_control_run"] = enforcement["control_arms_run_regardless"]
    bugs["e_ok"] = bool(all(enforcement["control_arms_run_regardless"].values()))
    log(f"  (e) control arms run and graded regardless: {enforcement['control_arms_run_regardless']} -> {bugs['e_ok']}")
    # (f) look-ahead injection: +25pp on compound_v3_USDC's score from day D; positions may differ from day D+lag, never before
    D = 500
    PU = books["USDC"]
    jC = PU.keys.index("compound_v3_USDC")
    Rinj = run_policy(PU, HEADLINE_TIER, gT, "kink", start=starts["USDC"], inject=(jC, D, 0.25))
    Rb = RH["USDC"]["kink"]
    diff = np.where(Rinj.held != Rb.held)[0]
    first_diff = int(diff[0]) if len(diff) else -1
    bugs["f_lookahead_injection"] = dict(inject_day=D, first_day_positions_differ=first_diff, expected_ge=D + DECISION_LAG,
                                         ok=bool(first_diff < 0 or first_diff >= D + DECISION_LAG), held_after=str(PU.keys[Rinj.held[D + DECISION_LAG + 1]]))
    bugs["f_ok"] = bugs["f_lookahead_injection"]["ok"]
    log(f"  (f) look-ahead injection (+25pp on compound_v3_USDC score from day {D}): positions first differ on day {first_diff} (must be >= {D + DECISION_LAG}); "
        f"held two days later: {bugs['f_lookahead_injection']['held_after']} -> {'OK' if bugs['f_ok'] else 'FAIL'}")
    # (g) lag comparison on the KINK net and on G_i (peek -1 uses the period-END block state; bug-check only)
    pk = {}
    for lg in (-1, 0, 1, 2):
        Rk = {t: run_policy(books[t], HEADLINE_TIER, gT, "kink", start=starts[t], lag=lg) for t in books}
        Rs = {t: run_policy(books[t], HEADLINE_TIER, gT, "spot", start=starts[t], lag=lg) for t in books}
        ck, lv = combine(Rk, books)
        cs, _ = combine(Rs, books)
        sh, pf, _ = sharpe_pf(ck[lv])
        sh2, pf2, _ = sharpe_pf((ck - cs)[lv])
        pk[lg] = dict(kink_net_total=float(ck[lv].sum()), kink_net_sharpe=sh, G_i_total=float((ck - cs)[lv].sum()), G_i_sharpe=sh2, G_i_pf=pf2)
        log(f"  (g) decision lag {lg:+d}: KINK net ${ck[lv].sum():+,.0f} Sh {sh:+.2f} | G_i ${(ck - cs)[lv].sum():+,.0f} Sh {sh2:+.2f} PF {pf2:.2f}{'   <- PEEK (period-END state; bug-check only)' if lg == -1 else ''}")
    bugs["g_lag"] = pk
    bugs["g_peek_better_than_causal"] = bool(pk[-1]["kink_net_total"] > pk[1]["kink_net_total"])
    log(f"      peek > causal on the KINK net: {bugs['g_peek_better_than_causal']} (a peek that is NOT better would make the timing suspect)")
    # (h) independent recompute of the KINK arm's headline P&L straight from the panel CSV (dict lookups, no Panel arrays)
    try:
        Pd = panel.set_index(["venue", "date"])
        rec_tot = 0.0
        for t, P in books.items():
            R = RH[t]["kink"]
            for d in range(P.n - 1):
                j = R.held[d]
                if j < 0:
                    continue
                k = P.keys[j]
                x = R.pos[d, j]
                try:
                    r0, r1 = Pd.loc[(k, idx[d])], Pd.loc[(k, idx[d + 1])]
                except KeyError:
                    continue
                if not (bool(r0["ok_bool"]) and bool(r1["ok_bool"])):
                    continue
                growth = float(r1["index"]) / float(r0["index"]) - 1.0
                rec = dict(r0)
                rec["kind"] = P.kind[j]
                ct, sg, _ = nv.row_curve(rec)
                S_, B_ = float(r0["S"]), float(r0["B"])
                fee_ = float(r0["rf"]) if np.isfinite(r0["rf"]) else 0.0
                s0 = float(nv.supply_eval(ct, sg, fee_, np.array([B_ / S_]))[0]) if S_ > 0 else 0.0
                s1 = float(nv.supply_eval(ct, sg, fee_, np.array([B_ / (S_ + x)]))[0]) if S_ > 0 else 0.0
                hc = s1 / s0 if (s0 > 1e-12 and B_ > 0) else 1.0
                rec_tot += x * growth * hc * float(prices[P.token[j]].iloc[d])
            rec_tot -= R.gas.sum()
        eng = float(sum(RH[t]["kink"].pnl.sum() for t in books))
        bugs["h_independent_recompute"] = dict(engine=eng, recomputed=float(rec_tot), rel_diff=abs(eng - rec_tot) / max(abs(eng), 1e-9))
        log(f"  (h) independent P&L recompute from the raw panel: engine ${eng:+,.2f} vs recomputed ${rec_tot:+,.2f} (rel diff {bugs['h_independent_recompute']['rel_diff']:.2e})")
        # and the excess identity: G_i == sum over books of (kink pnl - spot pnl), rebuilt from the per-book runs
        g_chk = sum(RH[t]["kink"].pnl - RH[t]["spot"].pnl for t in books)
        g_used = (k_c - s_c)
        bugs["h_excess_identity_ok"] = bool(np.allclose(g_chk[live], g_used[live]))
        bugs["h_ok"] = bool(bugs["h_independent_recompute"]["rel_diff"] < 1e-6 and bugs["h_excess_identity_ok"])
        log(f"      excess identity (G_i == sum_books kink-spot): {bugs['h_excess_identity_ok']} -> {bugs['h_ok']}")
    except Exception as e:  # noqa: BLE001
        bugs["h_independent_recompute"] = dict(error=repr(e))
        bugs["h_ok"] = False
        log(f"  (h) recompute unavailable: {e!r}")
    # (i) haircut == nv.VState.haircut on random samples; slope == numerical derivative of nv.supply_eval
    rng = np.random.default_rng(SEED)
    hc_err, sl_err = 0.0, 0.0
    for _ in range(300):
        t = list(books)[int(rng.integers(len(books)))]
        P = books[t]
        d, j = int(rng.integers(P.n)), int(rng.integers(P.m))
        if not P.exists[d, j] or P.B[d, j] <= 0:
            continue
        x = HEADLINE_TIER / P.price[d, j]
        vs = nv.VState(P.S[d, j], P.B[d, j], P.fee[d, j], P.ctype[d, j], P.segs[d, j], P.r_obs[d, j], np.inf, P.keys[j], j)
        hc_err = max(hc_err, abs(float(vs.haircut(x)) - P.haircut(d, j, x)))
        if P.csrc[d, j] != "fallback_flat_observed_borrow":
            u = float(P.u[d, j])
            h = 1e-6
            num = (float(nv.supply_eval(P.ctype[d, j], P.segs[d, j], P.fee[d, j], np.array([u + h]))[0]) - float(nv.supply_eval(P.ctype[d, j], P.segs[d, j], P.fee[d, j], np.array([u - h]))[0])) / (2 * h)
            kinks = [lo for (lo, hi, a, b) in P.segs[d, j] if 0 < lo < 1]
            if all(abs(u - kk) > 2 * h for kk in kinks):
                sl_err = max(sl_err, abs(num - P.slope[d, j]) / max(abs(P.slope[d, j]), 1e-9))
    bugs["i_haircut_and_slope"] = dict(max_abs_haircut_diff_vs_VState=float(hc_err), max_rel_slope_err_vs_numeric=float(sl_err))
    bugs["i_ok"] = bool(hc_err < 1e-12 and sl_err < 1e-5)
    log(f"  (i) grading haircut == nv.VState.haircut (max |diff| {hc_err:.1e}); analytic slope == numerical d/du of nv.supply_eval off the kink (max rel {sl_err:.1e}) -> {bugs['i_ok']}")
    # (j) full window, no cherry-picked span; per-year table is in the headline block
    bugs["j_window"] = dict(first=str(idx[0].date()), last=str(idx[-1].date()), grid_days=int(len(idx)), live_days_headline=int(H["live_days"]),
                            years=list(Hp["by_period"].keys()), sigma_sign_convention="penalty subtracts LAMBDA*slope*sigma (slope>0, sigma>0) -> score <= rate",
                            sign_check_score_le_rate=bool(np.all((books["USDC"].r_curve - LAMBDA * books["USDC"].slope * books["USDC"].sigma)[np.isfinite(books["USDC"].sigma)] <= books["USDC"].r_curve[np.isfinite(books["USDC"].sigma)] + 1e-15)))
    log(f"  (j) window {idx[0].date()}..{idx[-1].date()} ({len(idx)} grid days, {H['live_days']} live headline days, years {list(Hp['by_period'].keys())}); "
        f"penalty sign: score <= rate on every day {bugs['j_window']['sign_check_score_le_rate']}")

    # ---------------- verdict
    log("\n[10] VERDICT")
    log(f"  HEADLINE (typical, ${HEADLINE_TIER:,.0f} per book, USD books, PRIMARY = {PRIMARY_KEY}): Sharpe {Hp['sharpe']:+.3f} CI[{Hp['sharpe_ci'][0]:+.3f},{Hp['sharpe_ci'][1]:+.3f}]  "
        f"PF {Hp['pf']:.3f} CI[{Hp['pf_ci'][0]:.3f},{Hp['pf_ci'][1]:.3f}]  gate4={'PASS' if Hp['gate4'] else 'FAIL'}  fluke(drop {Hp['fluke']['best_period']})={'PASS' if Hp['fluke']['gate4_after_drop'] else 'FAIL'}")
    for gk in ("G_ii_kink_minus_react7", "G_iii_kink_minus_static_best", "G_iv_kink_minus_equal"):
        v = H[gk]
        log(f"  {gk:32s}: Sharpe {v['sharpe']:+.3f} CI[{v['sharpe_ci'][0]:+.3f},{v['sharpe_ci'][1]:+.3f}]  PF {v['pf']:.3f} CI[{v['pf_ci'][0]:.3f},{v['pf_ci'][1]:.3f}]  "
            f"gate4={'PASS' if v['gate4'] else 'FAIL'} fluke={'PASS' if v['fluke']['gate4_after_drop'] else 'FAIL'}")
    A = results[f"{HEADLINE_SCENARIO}|{int(ALONGSIDE_TIER)}"][PRIMARY_KEY]
    log(f"  ${ALONGSIDE_TIER:,.0f} alongside: Sharpe {A['sharpe']:+.3f} CI[{A['sharpe_ci'][0]:+.3f},{A['sharpe_ci'][1]:+.3f}]  PF {A['pf']:.3f} CI[{A['pf_ci'][0]:.3f},{A['pf_ci'][1]:.3f}]  {'PASS' if A['clears'] else 'FAIL'}")
    a = H["ann_pct"]
    log(f"  ECONOMICS (headline): KINK {a['kink']:+.3f}% p.a. net vs SPOT {a['spot']:+.3f}% vs REACT {a['react']:+.3f}% vs EQUAL {a['equal']:+.3f}% vs best static {a['static_best']:+.3f}%")
    log(f"  verdict: {verdict}")
    log(f"  CLEARS BAR (gate 4 AND fluke on the PRE-REGISTERED primary series {PRIMARY_KEY} at typical ${HEADLINE_TIER:,.0f}): {clears}")
    bug_ok = {k: bugs[k] for k in bugs if k.endswith("_ok")}
    log(f"  bug-class checks: {bug_ok}")
    log(f"\nrun finished in {time.time() - T0:.0f}s")

    res = dict(candidate="Kinked-Curve Kink-Proximity Rate Anticipation (Aave v3 / SparkLend / Compound v3; WETH + Fluid/Euler secondary)",
               run_utc=str(pd.Timestamp.now("UTC")), preregistered=PREREG, preregistration_enforcement=enforcement,
               venue_diagnostics=venue_diag, book_starts={t: str(books[t].dates[starts[t]].date()) for t in books}, gas_units=uq,
               results=results, capital_curve=cc, headline=Hp, headline_all_series={k: H[k] for k in H if k.startswith(("G_", "control_"))} | {k: H[k] for k in ("ann_pct", "rotations", "total_gas_usd", "static_best_venue", "kink_vs_spot_same_venue")},
               alongside_50k=results[f"{HEADLINE_SCENARIO}|{int(ALONGSIDE_TIER)}"], secondary_weth=sec, short_variant=var, diagnostics=diag,
               bug_checks=bugs, verdict=verdict, clears_bar=clears)
    RES_PATH.write_text(json.dumps(nv.clean(res), indent=1))
    LOG_PATH.write_text("\n".join(_log_lines), encoding="utf-8")
    log(f"results -> {RES_PATH}\nlog -> {LOG_PATH}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="B=400 bootstrap draws (debug only; never for the headline)")
    main(ap.parse_args())
