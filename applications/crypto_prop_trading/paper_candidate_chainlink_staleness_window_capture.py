#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Chainlink Staleness-Window Capture on an Oracle-Priced Venue -- full-rigor test WITH a mandatory venue-realism gate.

CANDIDATE
---------
Angle:     Oracle price-feed lag / staleness arbitrage -- trading DIRECTLY AGAINST a venue that executes at the frozen
           on-chain Chainlink answer (distinct from the already-tested cross-chain-oracle-lead-into-Aave-liquidation OEV).
Mechanism: Between two Chainlink transmissions the on-chain answer is a frozen price; a venue that executes at that answer
           is short a free option.  Take the stale side the moment the CEX price has moved past the feed's deviation
           threshold, close at the correcting round.
Sources:   Gansaeuer, Ben Aoun, Droll, Hartenstein, "Price Oracle Accuracy Across Blockchains: A Measurement and Analysis",
           CAAW 2025 / Springer LNCS 2026 (DOI 10.1007/978-3-032-00492-5_3) -- Table 1 (per-network deviation threshold /
           heartbeat; Arbitrum BTC/USD and ETH/USD = +/-0.05 %, 86,400 s as of Dec 2024) and the worked staleness-arbitrage
           example in Sec. 6.2 (local text: data/crosschain_oev/venue_realism/gansaeuer_caaw25_paper22_text.txt).
           Vakhmyanin & Volkovich, "Price Arbitrage for DeFi Derivatives", IEEE ICBC 2023 -- the perp-venue embodiment
           (Mycelium on Arbitrum, Chainlink 2.5 % threshold).  FULL TEXT PAYWALLED: mechanism corroborated only via the
           Gansaeuer literature review (Sec. 2.2) -- UNVERIFIED FROM THE PRIMARY SOURCE.
           Nadler, Schuler, Schaer, "Blockchain Price Oracles: Accuracy and Violation Recovery", SSRN 4700164 / JCF 2025 --
           PAYWALLED; only the target-corridor / violation-duration framing is borrowed, none of its coefficients.

RULE (pre-registered; frozen in PREREG below and echoed in the log BEFORE any P&L)
-------------------------------------------------------------------------------
Data alignment: for each feed f = (chain, asset) the VENUE answer is the causal step function P_o(t) = answer of the last
AnswerUpdated event with its own updatedAt <= t, on the PUBLIC Chainlink proxy (phase-stitched at the proxy's real
phaseAggregators switch blocks).  CEX reference P_c(t) = Binance 1-minute spot close; a bar labelled t covers [t, t+60 s)
so its close is acted on at t+60 s (bug-class b).  USDT != USD: P_c is deflated by the Binance USDC/USDT close of the last
completed hourly bar (causal), P_c_usd = P_c / USDCUSDT.  Deviation d(t) = P_c_usd(t) / P_o(t) - 1.
ENTRY: first minute t with |d(t)| >= THETA_f and no open position; direction sign(d(t)) (long if CEX above the stale
       answer); filled at P_o(t + L), L in {0, 15, 60} s = pre-registered execution-latency arms.
EXIT:  first AnswerUpdated with updatedAt > fill time (strictly; same-second ties resolved by (block, logIndex) chain
       order), filled at P_o(updatedAt + L).
Gross return = sign * (P_o(exit) - P_o(fill)) / P_o(fill).  Net = gross - round-trip venue fee - spread - pro-rated
borrow fee over the holding time - execution/gas fee.
THETA_f = the feed's documented on-chain deviation threshold (Chainlink reference-data directory, pulled 2026-09-08:
data/crosschain_oev/venue_realism/rdd_<chain>-1.json), cross-checked against the MEASURED threshold (5th percentile of
|dp/p| between consecutive non-heartbeat updates, estimator reused verbatim from the OEV script) by calendar year.
Secondary (pre-registered, reported in full, never selected on): THETA in {0.05, 0.10, 0.25, 0.50, 1.0} %.

MANDATORY REALISM GATE (resolved BEFORE any P&L; see [REALISM GATE] in the log)
------------------------------------------------------------------------------
Venue candidate: GMX v1 on Arbitrum -- the only 2024-2026 venue whose contracts demonstrably read the public Chainlink
proxies used here (VaultPriceFeed.priceFeeds(WETH) = 0x639Fe6ab..., priceFeeds(WBTC) = 0x6ce18586..., read live
2026-09-08).  Its execution price over the sample was established from on-chain state at dated heights
(data/crosschain_oev/venue_realism/gmx_v1_regime.json, gmx_v1_pricefeed_live.json, gmx_v1_position_router_probe.json)
and from the contract source (gmx-io/gmx-contracts VaultPriceFeed.sol / FastPriceFeed.sol, fetched 2026-09-09).
The gate's verdict and the resulting labelling of every P&L number are printed in the log; the strategy is CONFIRMED-
eligible only if a documented stale-answer-executing venue exists AND gates 4+5 pass on that venue's own period.

COST SCENARIOS (HFM pattern, disclosed)
--------------------------------------
OPTIMISTIC : L = 0 s, fill at the stale on-chain answer, fee 0.10 %/side (GMX v1 Vault.marginFeeBasisPoints = 10 during
             keeper execution, read on-chain 2026-09-08 and 2025-12-16; GMX v1 docs: "0.1 % of position size" on open and
             close), spread 0, no borrow, no gas.
TYPICAL    : L = 15 s, stale fill, fee 0.10 %/side, spread 0 (VaultPriceFeed.spreadBasisPoints(WETH/WBTC) = 0 read
             2026-09-08; the venue quotes max = min when the secondary feed is off), borrow 0.01 %/h pro-rated (GMX v1
             borrow-fee formula at 100 % utilisation -- an upper bound), 2 x PositionRouter.minExecutionFee in ETH at the
             trade-time ETH price (1.8e-4 ETH until 2025-06-30, 2.0e-5 ETH after -- both read on-chain).
PESSIMISTIC: L = 15 s, the venue executes at a FRESH keeper / Data-Streams price (modelled as the latest Binance USD close
             at fill and at exit) -- mechanically nulls the stale-answer edge; bounds venue-realism risk.
Notional: USD 10,000 per trade (P&L in USD; returns are notional-free).

RIGOR GATE (identical to the sibling FX project's)
-------------------------------------------------
1 strictly causal; 2 full real-data span 2024-01-01..2026-09-08 with real costs; 3 OOS by calendar year (2024, 2025,
2026-partial to 09-08); 4 95 % block bootstrap (block = 1 day as pre-registered; 30-day blocks as robustness) on annualised
Sharpe and daily profit factor, CONFIRMED-eligible only if Sharpe CI low > 0 AND PF CI low > 1; 5 fluke: drop the best
calendar year, gate 4 must still hold; 6 explicit bug-class checks (a)-(f) in [BUG-CLASS CHECKS].

CODE REUSE (explicit)
---------------------
REUSED: the AnswerUpdated record layout / aggregator->(feed, source, phase) attribution and the phaseAggregators + Aave
  DualAggregator handling documented in paper_candidate_crosschain_oracle_lead_liquidation_oev.py (this script uses the
  PUBLIC-proxy series only -- the venue reads the public proxy -- and never mixes in the Aave-facing series, which that
  script showed transmit independently, median +/-4..14 s offset); measure_threshold() copied verbatim from it; the
  statistics block (sharpe_pf / block_bootstrap / gate4 / by_year / fluke_check) copied from
  paper_candidate_defi_cross_protocol_stablecoin_rate_rotation.py (PPY = 365, daily USD P&L) so numbers are comparable;
  OP-stack block->timestamp formulas verified in the OEV script.  Raw logs come from that script's --fetch run (no new
  log scan); the only new RPC pulls are the small dated eth_calls in data/crosschain_oev/venue_realism/*.json.
NOT reused: problem7_statarb_* (CEX stat-arb framing; nothing applicable).
BUILT FRESH: proxy phase stitching with pseudo-events, minute-grid deviation engine, sequential entry/exit engine with
  the three latency arms, USDT-basis deflation, venue cost model, realism-gate reporting, bug-class harness.

Run:  python paper_candidate_chainlink_staleness_window_capture.py
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import re
import sys
import time

import numpy as np
import pandas as pd

ROOT = pathlib.Path(r"D:/market-dynamics-research")
DATA = ROOT / "data" / "crosschain_oev"
VR = DATA / "venue_realism"
OUT = ROOT / "applications" / "crypto_prop_trading" / "results_chainlink_staleness_window_capture"
OUT.mkdir(parents=True, exist_ok=True)
_LOG = open(OUT / "run.log", "w", encoding="utf-8")


def log(s: str = ""):
    print(s, flush=True)
    _LOG.write(s + "\n")
    _LOG.flush()


def utc(ts) -> str:
    return dt.datetime.fromtimestamp(int(ts), dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


# --------------------------------------------------------------------------- PRE-REGISTRATION (frozen before any P&L)
PREREG = dict(
    span=("2024-01-01", "2026-09-08"),
    theta_documented={  # Chainlink RDD pull 2026-09-08 (rdd_<chain>-1.json): deviation threshold of the public proxy's live aggregator
        ("arbitrum", "ETH"): 0.0005, ("arbitrum", "BTC"): 0.0005,
        ("optimism", "ETH"): 0.0015, ("optimism", "BTC"): 0.0010,
        ("base", "ETH"): 0.0015, ("base", "BTC"): 0.0010,
    },
    theta_sweep=[0.0005, 0.0010, 0.0025, 0.0050, 0.0100],
    latencies_s=[0, 15, 60],
    notional_usd=10_000.0,
    fee_side=0.0010,            # GMX v1 marginFeeBasisPoints = 10 during execution (on-chain), docs "0.1 %"
    spread_side=0.0,            # VaultPriceFeed.spreadBasisPoints(WETH/WBTC) = 0 (on-chain 2026-09-08)
    borrow_per_hour=0.0001,     # GMX v1 borrow fee 0.01 %/h at 100 % utilisation (upper bound)
    exec_fee_eth=[(0, 1.8e-4), (int(dt.datetime(2025, 7, 1, tzinfo=dt.timezone.utc).timestamp()), 2.0e-5)],  # PositionRouter.minExecutionFee, on-chain reads
    headline_scenario="TYPICAL",
    headline_latency_s=15,
    boot_block_days=1,          # pre-registered by the candidate brief
    boot_block_days_robust=30,  # FX-project convention, reported as robustness
    boot_B=5000,
    seed=20260909,
    ppy=365,
)
SCEN = {
    "OPTIMISTIC": dict(L=0, fee=PREREG["fee_side"], spread=0.0, borrow=0.0, gas=False, fresh=False),
    "TYPICAL": dict(L=15, fee=PREREG["fee_side"], spread=PREREG["spread_side"], borrow=PREREG["borrow_per_hour"], gas=True, fresh=False),
    "PESSIMISTIC": dict(L=15, fee=PREREG["fee_side"], spread=PREREG["spread_side"], borrow=PREREG["borrow_per_hour"], gas=True, fresh=True),
}
PPY = PREREG["ppy"]
BOOT_B = PREREG["boot_B"]
BOOT_CHUNK = 250
SEED = PREREG["seed"]
NOTIONAL = PREREG["notional_usd"]
START_TS = int(dt.datetime(2024, 1, 1, tzinfo=dt.timezone.utc).timestamp())

# --------------------------------------------------------------------------- chain / feed configuration (public proxies only)
# OP-stack timestamp formulas verified against live headers in the OEV script; Arbitrum has no formula -> interpolate from the logged
# updates' own updatedAt by block number (only needed to time-stamp proxy phase switches, +/- a few seconds).
CHAINS = {
    "arbitrum": dict(ts_formula=None, proxies={"ETH": "0x639Fe6ab55C921f74e7fac1ee960C0B6293ba612", "BTC": "0x6ce185860a4963106506C203335A2910413708e9"}),
    "optimism": dict(ts_formula=("op", 1686068903, 105235063), proxies={"ETH": "0x13e3Ee699D1909E989722E753853AE30b17e08c5", "BTC": "0xD702DD976Fb76Fffc2D3963D037dfDae5b04E593"}),
    "base": dict(ts_formula=("base", 1686789347, 0), proxies={"ETH": "0x71041dddad3595F9CEd3DcCFBe3D1F4b0a16Bb70", "BTC": "0x64c911996d3c6ac71f9b455b1e8e7266bcbd848f"}),
}
FEEDS = [("arbitrum", "ETH"), ("arbitrum", "BTC"), ("optimism", "ETH"), ("optimism", "BTC"), ("base", "ETH"), ("base", "BTC")]
CEX_SYM = {"ETH": "ETHUSDT", "BTC": "BTCUSDT"}


def load_phases() -> dict:
    """Proxy phase aggregators + switch blocks, resolved live (proxy_phases.json 2026-09-08; base/BTC re-resolved 2026-09-09 after the
    first probe used a mistyped proxy address -- base_btc_phases.json)."""
    pp = json.loads((VR / "proxy_phases.json").read_text())
    out = {}
    for ch, feed in FEEDS:
        k = f"{ch}/{feed}"
        if k == "base/BTC":
            e = json.loads((VR / "base_btc_phases.json").read_text())
        else:
            e = pp[k]
        aggs = {int(a): b.lower() for a, b in e["phaseAggregators"].items()}
        sw = {int(a): int(b) for a, b in e["switch_block"].items()}
        phases = []
        for ph in sorted(aggs):
            phases.append((ph, aggs[ph], sw.get(ph)))
        assert phases[0][2] is None and all(p[2] is not None for p in phases[1:]), (k, phases)
        out[(ch, feed)] = dict(proxy=e["proxy"], phases=phases)
    return out


# --------------------------------------------------------------------------- raw AnswerUpdated logs (from the OEV script's --fetch run)
LOG_RE = re.compile(rb'"b":(\d+),"li":(\d+),"a":"(0x[0-9a-f]{40})","p":(-?\d+),"r":(\d+),"ts":(\d+)')


def load_answers(chain: str) -> dict:
    cache = DATA / chain / "answers_cache_v1.npz"
    if cache.exists():
        z = np.load(cache, allow_pickle=True)
        return {k: (z[k].tolist() if k == "aggs" else z[k]) for k in z.files}
    t0 = time.time()
    aggs: dict[str, int] = {}
    B, LI, A, P, R, TS = [], [], [], [], [], []
    nA = 0
    with open(DATA / chain / "logs.jsonl", "rb") as f:
        for line in f:
            if b'"t":"A"' not in line:
                continue
            nA += 1
            m = LOG_RE.search(line)
            assert m is not None, line[:200]
            a = m.group(3).decode()
            ai = aggs.setdefault(a, len(aggs))
            B.append(int(m.group(1))); LI.append(int(m.group(2))); A.append(ai)
            P.append(int(m.group(4))); R.append(int(m.group(5))); TS.append(int(m.group(6)))
    out = dict(b=np.array(B, np.int64), li=np.array(LI, np.int64), agg=np.array(A, np.int32), p=np.array(P, np.int64),
               r=np.array(R, np.int64), ts=np.array(TS, np.int64), aggs=[a for a, _ in sorted(aggs.items(), key=lambda kv: kv[1])])
    assert out["b"].size == nA
    np.savez_compressed(cache, **{k: (np.array(v, dtype=object) if k == "aggs" else v) for k, v in out.items()})
    log(f"  [{chain}] parsed {nA:,} AnswerUpdated records from logs.jsonl in {time.time() - t0:.0f}s; cached -> {cache.name}")
    return out


def block_ts(chain: str, block: int, A: dict) -> int:
    f = CHAINS[chain]["ts_formula"]
    if f is not None:
        return int(f[1] + 2 * (block - f[2]))
    o = np.argsort(A["b"], kind="stable")
    return int(round(float(np.interp(block, A["b"][o], A["ts"][o]))))


def venue_series(chain: str, feed: str, A: dict, ph: dict) -> dict:
    """The PUBLIC proxy's answer as a causal step function: phase k's aggregator between the proxy's real switch blocks.
    At each switch a PSEUDO-event carries the answer the proxy starts returning (the new aggregator's last pre-switch answer);
    pseudo-events are NOT AnswerUpdated rounds: a trade whose window contains one is dropped (bug-class e)."""
    aggs = A["aggs"]
    idx_of = {a: i for i, a in enumerate(aggs)}
    parts = []
    switches = []
    prev_last_p = None
    phases = ph["phases"]
    for k, (phno, agg, sb) in enumerate(phases):
        assert agg in idx_of, f"{chain}/{feed} phase {phno} aggregator {agg} not in logs"
        m = A["agg"] == idx_of[agg]
        b, li, p, r, ts = A["b"][m], A["li"][m], A["p"][m], A["r"][m], A["ts"][m]
        o = np.lexsort((li, b))
        b, li, p, r, ts = b[o], li[o], p[o], r[o], ts[o]
        assert np.all(np.diff(ts) >= 0), f"{chain}/{feed} phase {phno}: updatedAt not monotone in (block, logIndex) order"
        lo = -1 if sb is None else sb
        hi = phases[k + 1][2] if k + 1 < len(phases) else None
        sel = (b >= lo) if hi is None else ((b >= lo) & (b < hi))
        if sb is not None:
            sw_ts = block_ts(chain, sb, A)
            pre = np.nonzero(b < sb)[0]
            if pre.size:
                j = pre[-1]
                p_sw = p[j]
                note = f"new aggregator's last pre-switch answer (round {r[j]}, {utc(ts[j])})"
            else:
                p_sw = prev_last_p
                note = "NO pre-switch answer of the new aggregator in the logs -> old answer carried until its first update (flagged)"
            jump = (p_sw / prev_last_p - 1) if prev_last_p else float("nan")
            switches.append(dict(phase=phno, block=sb, ts=int(sw_ts), jump=float(jump), note=note,
                                 old_phase_updates_after_switch=int((b[:0].size if k == 0 else 0))))
            parts.append(dict(b=np.array([sb]), li=np.array([-1]), p=np.array([p_sw]), r=np.array([-1]), ts=np.array([sw_ts]),
                              pseudo=np.array([True]), phase=np.array([phno])))
        parts.append(dict(b=b[sel], li=li[sel], p=p[sel], r=r[sel], ts=ts[sel], pseudo=np.zeros(int(sel.sum()), bool), phase=np.full(int(sel.sum()), phno)))
        if sel.any():
            prev_last_p = p[sel][-1]
    S = {k: np.concatenate([q[k] for q in parts]) for k in ("b", "li", "p", "r", "ts", "pseudo", "phase")}
    # chain order: (block, logIndex); pseudo li = -1 sorts first within its block
    o = np.lexsort((S["li"], S["b"]))
    S = {k: v[o] for k, v in S.items()}
    assert np.all(np.diff(S["ts"]) >= 0), f"{chain}/{feed}: stitched series not monotone in updatedAt"
    S["p"] = S["p"].astype(float) / 1e8
    S["pseudo_cum"] = np.cumsum(S["pseudo"].astype(np.int64))
    S["switches"] = switches
    return S


# measure_threshold: COPIED VERBATIM from paper_candidate_crosschain_oracle_lead_liquidation_oev.py
def measure_threshold(s: dict) -> dict:
    """Empirical deviation threshold: |dp/p| between consecutive updates, excluding heartbeat-driven updates
    (gap >= half the 99.5th-percentile gap).  p05 is the threshold estimate -- measured, never assumed."""
    p, ts = s["p"], s["ts"]
    if p.size < 50:
        return dict(n=int(p.size))
    dpp = np.abs(np.diff(p) / p[:-1]); gap = np.diff(ts)
    hb = float(np.percentile(gap, 99.5))
    m = gap < 0.5 * hb
    dev = dpp[m] if m.sum() > 50 else dpp
    return dict(n=int(p.size), median_gap_s=float(np.median(gap)), p90_gap_s=float(np.percentile(gap, 90)), heartbeat_est_s=hb,
                dev_p05=float(np.percentile(dev, 5)), dev_p25=float(np.percentile(dev, 25)), dev_median=float(np.median(dev)),
                threshold_est=float(np.percentile(dev, 5)))


# --------------------------------------------------------------------------- CEX reference (Binance 1-minute spot, contiguous)
def load_cex(feed: str) -> dict:
    sym = CEX_SYM[feed]
    z1 = np.load(ROOT / "data" / "crypto_lowcap" / f"{sym}_1m.npz")
    z2 = np.load(DATA / f"binance_1m_fill_{sym}.npz")
    o1, c1 = z1["open_ms"].astype(np.int64), z1["close"].astype(float)
    o2, c2 = z2["open_ms"].astype(np.int64), z2["close"].astype(float)
    head = o2 < o1[0]
    tail = o2 > o1[-1]
    om = np.concatenate([o2[head], o1, o2[tail]])
    cl = np.concatenate([c2[head], c1, c2[tail]])
    d = np.diff(om)
    assert np.all(d == 60_000), f"{sym}: 1-minute grid not contiguous after concatenation (unique diffs {np.unique(d)[:5]})"
    assert np.all(np.isfinite(cl)) and np.all(cl > 0)
    return dict(sym=sym, open_ms=om, close=cl, tdec=om // 1000 + 60)   # decision time = bar close = open + 60 s (bug-class b)


def load_usdc_q() -> dict:
    df = pd.read_csv(ROOT / "data" / "crypto_stablecoin" / "USDCUSDT_spot_1h.csv")
    ct = df["close_time_ms"].to_numpy(np.int64)
    q = df["close"].to_numpy(float)
    assert np.all(np.diff(ct) > 0)
    return dict(close_time_ms=ct, q=q)


def usdc_at(usdc: dict, t_s: np.ndarray) -> np.ndarray:
    """USDC/USDT close of the last hourly bar COMPLETED at or before t (causal)."""
    i = np.searchsorted(usdc["close_time_ms"], t_s.astype(np.int64) * 1000, side="right") - 1
    assert i.min() >= 0
    return usdc["q"][i]


# --------------------------------------------------------------------------- minute grid + rule engine
def build_grid(S: dict, cex: dict, usdc: dict, t_lo: int, t_hi: int) -> dict:
    T, P = S["ts"], S["p"]
    tdec = cex["tdec"]
    m = (tdec >= max(T[0], t_lo)) & (tdec <= min(T[-1], t_hi))
    tdec = tdec[m]; close = cex["close"][m]
    q = usdc_at(usdc, tdec)
    idx_o = np.searchsorted(T, tdec, side="right") - 1
    assert idx_o.min() >= 0
    po = P[idx_o]
    pc_usd = close / q
    return dict(tdec=tdec, close=close, q=q, pc_usd=pc_usd, idx_o=idx_o, po=po, age=tdec - T[idx_o],
                d_raw=close / po - 1.0, d_usd=pc_usd / po - 1.0)


def run_rule(G: dict, S: dict, theta: float, L: int, use_usd: bool = True, sign_flip: float = 1.0, lookahead: bool = False,
             d_override: np.ndarray | None = None) -> dict:
    """Sequential entry/exit engine. Returns per-trade arrays for the trades actually taken (straddle-flagged ones included, flagged)."""
    T, P, pc = S["ts"], S["p"], S["pseudo_cum"]
    n = T.size
    d = G["d_usd"] if use_usd else G["d_raw"]
    if d_override is not None:         # diagnostics only (re-centred deviation variant)
        d = d_override
    if lookahead:                      # bug-class (b) diagnostic ONLY: use the NEXT bar's close at this decision time
        d = np.concatenate([d[1:], [0.0]]) if use_usd else d
    cand = np.nonzero(np.abs(d) >= theta)[0]
    if cand.size == 0:
        return dict(n=0)
    tc = G["tdec"][cand]
    tf = tc + L
    idx_f = np.searchsorted(T, tf, side="right") - 1
    idx_x = idx_f + 1
    valid = idx_x < n
    idx_x_c = np.minimum(idx_x, n - 1)
    tx = T[idx_x_c]
    txf = tx + L
    idx_xf = np.searchsorted(T, txf, side="right") - 1
    # sequential selection: next entry only after the exit fill time
    sel = []
    i = 0
    m = cand.size
    while i < m:
        if not valid[i]:
            break
        sel.append(i)
        nxt = int(np.searchsorted(tc, txf[i], side="left"))
        assert nxt > i
        i = nxt
    sel = np.array(sel, np.int64)
    if sel.size == 0:
        return dict(n=0)
    j = cand[sel]
    f_, x_, xf_ = idx_f[sel], idx_x[sel], idx_xf[sel]
    assert np.all(T[f_] <= tf[sel]) and np.all(T[x_] > tf[sel]) and np.all(T[xf_] <= txf[sel])   # bug-class (c) off-by-one
    p_fill, p_exit = P[f_], P[xf_]
    sgn = sign_flip * np.sign(d[j])
    gross = sgn * (p_exit / p_fill - 1.0)
    straddle = (pc[xf_] - np.where(f_ > 0, pc[np.maximum(f_ - 1, 0)], 0)) > 0
    # fresh-price (pessimistic) fills: latest Binance USD close available at the fill / exit-fill instants
    gi_f = np.searchsorted(G["tdec"], tf[sel], side="right") - 1
    gi_x = np.searchsorted(G["tdec"], txf[sel], side="right") - 1
    fill_fresh, exit_fresh = G["pc_usd"][gi_f], G["pc_usd"][np.minimum(gi_x, G["tdec"].size - 1)]
    gross_fresh = sgn * (exit_fresh / fill_fresh - 1.0)
    return dict(n=int(sel.size), t_dec=G["tdec"][j], d=d[j], sgn=sgn, age=G["age"][j], t_fill=tf[sel], t_exit=tx[sel], t_exit_fill=txf[sel],
                hold_s=(txf[sel] - tf[sel]), p_o_dec=G["po"][j], p_fill=p_fill, p_exit=p_exit, gross=gross, gross_fresh=gross_fresh,
                straddle=straddle, upd_within_L=(f_ != G["idx_o"][j]), phase=S["phase"][f_], n_cand=int(cand.size))


def exec_fee_eth_at(t: np.ndarray) -> np.ndarray:
    out = np.full(t.shape, PREREG["exec_fee_eth"][0][1])
    for t0, v in PREREG["exec_fee_eth"][1:]:
        out[t >= t0] = v
    return out


def net_returns(tr: dict, scen: str, eth_px: np.ndarray) -> np.ndarray:
    c = SCEN[scen]
    gross = tr["gross_fresh"] if c["fresh"] else tr["gross"]
    cost = 2 * c["fee"] + 2 * c["spread"] + c["borrow"] * tr["hold_s"] / 3600.0
    if c["gas"]:
        cost = cost + 2 * exec_fee_eth_at(tr["t_dec"]) * eth_px / NOTIONAL
    return gross - cost


# --------------------------------------------------------------------------- statistics (COPIED from the stablecoin-rotation script)
def sharpe_pf(r: np.ndarray):
    if r.size < 2:
        return np.nan, np.nan, np.nan
    m, sd = float(r.mean()), float(r.std(ddof=0))
    sh = m / sd * np.sqrt(PPY) if sd > 0 else np.nan
    P, G = float(r[r > 0].sum()), float(-r[r < 0].sum())
    pf = P / G if G > 0 else (np.inf if P > 0 else np.nan)
    return sh, pf, m * PPY


def block_bootstrap(r: np.ndarray, L: int, B: int = BOOT_B, seed: int = SEED):
    N = r.size
    if N < L + 1:
        return (np.nan,) * 4
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(N / L))
    off = np.arange(L)
    rp = np.maximum(r, 0.0)
    rn = np.maximum(-r, 0.0)
    sh_all, pf_all = [], []
    done = 0
    while done < B:
        b = min(BOOT_CHUNK, B - done)
        st = rng.integers(0, N - L + 1, size=(b, nb))
        idx = (st[:, :, None] + off[None, None, :]).reshape(b, -1)[:, :N]
        x = r[idx]
        m = x.mean(1)
        sd = x.std(1)
        with np.errstate(invalid="ignore", divide="ignore"):
            sh = np.where(sd > 0, m / sd * np.sqrt(PPY), np.nan)
            pf = rp[idx].sum(1) / rn[idx].sum(1)
        sh_all.append(sh)
        pf_all.append(pf)
        done += b
    sh = np.concatenate(sh_all)
    pf = np.concatenate(pf_all)
    sh = sh[np.isfinite(sh)]
    pf = pf[np.isfinite(pf)]
    if sh.size == 0 or pf.size == 0:
        return (np.nan,) * 4
    return (float(np.percentile(sh, 2.5)), float(np.percentile(sh, 97.5)),
            float(np.percentile(pf, 2.5)), float(np.percentile(pf, 97.5)))


def gate4(sl, pl) -> bool:
    return bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0 and pl > 1.0)


def summarise(r: np.ndarray, label: str, L: int, quiet: bool = False) -> dict:
    sh, pf, ann = sharpe_pf(r)
    sl, shh, pl, ph = block_bootstrap(r, L)
    out = dict(label=label, days=int(r.size), sharpe=sh, sharpe_ci=[sl, shh], pf=pf, pf_ci=[pl, ph], ann_pnl_usd=ann,
               total_pnl_usd=float(r.sum()), block_len_days=L, gate4=gate4(sl, pl))
    if not quiet:
        log(f"  {label:58s} Sh {sh:+7.3f} CI[{sl:+7.3f},{shh:+7.3f}]  PF {pf:6.3f} CI[{pl:5.3f},{ph:6.3f}]  "
            f"total ${r.sum():+11.0f}  gate4={'PASS' if out['gate4'] else 'FAIL'}")
    return out


def by_year(idx: pd.DatetimeIndex, r: np.ndarray, extra: dict | None = None) -> dict:
    yr = idx.year.to_numpy()
    out = {}
    for y in sorted(set(yr.tolist())):
        i = yr == y
        sh, pf, ann = sharpe_pf(r[i])
        row = dict(days=int(i.sum()), sharpe=sh, pf=pf, total_pnl_usd=float(r[i].sum()), ann_pnl_usd=ann)
        if extra:
            for kx, v in extra.items():
                row[kx] = float(v[i].sum()) if v.dtype != bool else int(v[i].sum())
        out[int(y)] = row
    return out


def fluke_check(idx: pd.DatetimeIndex, r: np.ndarray, L: int) -> dict:
    yb = by_year(idx, r)
    yr = idx.year.to_numpy()
    best = max(yb, key=lambda y: (yb[y]["sharpe"] if np.isfinite(yb[y]["sharpe"]) else -9e9))
    keep = yr != best
    rr = r[keep]
    sh, pf, ann = sharpe_pf(rr)
    sl, shh, pl, ph = block_bootstrap(rr, L)
    return dict(best_year=int(best), days=int(keep.sum()), sharpe=sh, sharpe_ci=[sl, shh], pf=pf, pf_ci=[pl, ph], gate4_after_drop=gate4(sl, pl))


# --------------------------------------------------------------------------- daily aggregation
DAY0 = START_TS // 86400
DAY1 = int(dt.datetime(2026, 9, 8, tzinfo=dt.timezone.utc).timestamp()) // 86400
ND = DAY1 - DAY0 + 1
DAYS_IDX = pd.DatetimeIndex([dt.datetime.fromtimestamp((DAY0 + i) * 86400, dt.timezone.utc).replace(tzinfo=None) for i in range(ND)])


def daily_from_trades(t_exit_fill: np.ndarray, net: np.ndarray, mask: np.ndarray | None = None) -> np.ndarray:
    arr = np.zeros(ND)
    if mask is not None:
        t_exit_fill, net = t_exit_fill[mask], net[mask]
    di = (t_exit_fill // 86400 - DAY0).astype(np.int64)
    ok = (di >= 0) & (di < ND)
    np.add.at(arr, di[ok], NOTIONAL * net[ok])
    return arr


def coverage_mask(t_lo: int, t_hi: int) -> np.ndarray:
    lo = int(np.ceil(t_lo / 86400)) - DAY0
    hi = int(np.floor(t_hi / 86400)) - DAY0
    m = np.zeros(ND, bool)
    m[max(lo, 0):min(hi, ND - 1) + 1] = True
    return m


def pct(a, p):
    return float(np.percentile(a, p)) if np.size(a) else float("nan")


# --------------------------------------------------------------------------- realism gate (documented facts, no assumptions)
def realism_gate() -> dict:
    reg = json.loads((VR / "gmx_v1_regime.json").read_text())
    live = json.loads((VR / "gmx_v1_pricefeed_live.json").read_text())
    pr = json.loads((VR / "gmx_v1_position_router_probe.json").read_text())
    log("\n[REALISM GATE] -- resolved BEFORE any P&L.  Venue must execute at the on-chain aggregator answer over the traded sample.")
    log("  Candidate venue: GMX v1 on Arbitrum One (Vault 0x489ee077994B6658eAfA855C308275EAd8097C4A, VaultPriceFeed "
        f"{reg['Vault.priceFeed()']}, PositionRouter {pr['position_router']}).")
    log(f"  Reads the SAME public proxies used here: VaultPriceFeed.priceFeeds(WETH) = {live['VaultPriceFeed.priceFeeds(WETH)']}, "
        f"priceFeeds(WBTC) = {live['VaultPriceFeed.priceFeeds(WBTC)']} (live read {live['_read_utc']}).")
    log("  Execution-price mechanism (gmx-io/gmx-contracts VaultPriceFeed.sol + FastPriceFeed.sol, GitHub master fetched 2026-09-09):")
    log("    VaultPriceFeed.getPrice -> getPrimaryPrice (Chainlink) then, if isSecondaryPriceEnabled, FastPriceFeed.getPrice(token, ref, max):")
    log("      * keeper price fresher than priceDuration (300 s) and within maxDeviationBasisPoints -> returns the KEEPER price (fresh multi-CEX median)")
    log("      * keeper price older than priceDuration -> Chainlink ref +/- spreadBasisPointsIfInactive; older than maxPriceUpdateDelay -> +/- spreadBasisPointsIfChainError")
    log("    Keepers call setPricesWith*AndExecute: fresh prices are written and pending PositionRouter requests executed IN THE SAME TX.")
    log("  On-chain regime history (gmx_v1_regime.json, eth_call at dated heights; gmx_v1_position_router_probe.json):")
    hist = reg["history"]
    for k in sorted(hist):
        h = hist[k]
        age = None
        try:
            age = int(dt.datetime.fromisoformat(h["ts"]).timestamp()) - int(h["sec_lastUpdatedAt"])
        except Exception:  # noqa: BLE001
            pass
        log(f"    {h['ts'][:19]}  isSecondaryPriceEnabled={h['isSecondaryPriceEnabled']}  isSwapEnabled={h['isSwapEnabled']}  "
            f"keeper lastUpdatedAt age={age if age is not None else '?'} s (priceDuration=300, spreadIfInactive={reg['SecondaryFeed.spreadBasisPointsIfInactive()']} bps)")
    log(f"    secondary (keeper) feed DISABLED at block {reg['secondary_disabled_block']} = {reg['secondary_disabled_ts']} -> only from then on does the vault price at the raw Chainlink answer.")
    for k in ["2024-01-01", "2025-07-01", "secondary_disabled_2025-12-16", "2026-03-01", "2026-06-01", "head"]:
        row = pr[k]
        q = row.get("getRequestQueueLengths[incStart,incLen,decStart,decLen]")
        log(f"    PositionRouter @ {k:28s}: increase requests processed = {q[0]:,}  decrease = {q[2]:,}  minExecutionFee = {row['minExecutionFee()'] / 1e18:.1e} ETH  "
            f"minBlockDelayKeeper = {row['minBlockDelayKeeper()']}  minTimeDelayPublic = {row['minTimeDelayPublic()']} s  Vault.isSwapEnabled = {row['Vault.isSwapEnabled()']}  "
            f"marginFeeBps(at rest) = {row['Vault.marginFeeBasisPoints()']}")
    inc_a = pr["2024-01-01"]["getRequestQueueLengths[incStart,incLen,decStart,decLen]"][0]
    inc_b = pr["2025-07-01"]["getRequestQueueLengths[incStart,incLen,decStart,decLen]"][0]
    inc_c = pr["secondary_disabled_2025-12-16"]["getRequestQueueLengths[incStart,incLen,decStart,decLen]"][0]
    inc_d = pr["head"]["getRequestQueueLengths[incStart,incLen,decStart,decLen]"][0]
    log(f"    -> increase-position requests: {inc_b - inc_a:,} in 2024-01-01..2025-07-01 (~{(inc_b - inc_a) / 547:.0f}/day), "
        f"{inc_c - inc_b:,} in 2025-07-01..2025-12-16, {inc_d - inc_c:,} in 2025-12-16..2026-09-08 (~{(inc_d - inc_c) / 266:.1f}/day).")
    log("  Public record: GMX disabled V1 trading and GLP mint/redeem on Arbitrum and Avalanche after the 2025-07-09 GLP exploit "
        "(GMX_IO, X, 2025-07-10, https://x.com/GMX_IO/status/1943336664102756471; The Block 2025-07-09 'Hacker drains $42 million'); "
        "on-chain Vault.isSwapEnabled 1 -> 0 between 2025-07-04 and 2025-07-18 agrees.")
    verdict = dict(
        venue="GMX v1 Arbitrum",
        regime_A=dict(span="2024-01-01..2025-12-16", execution="keeper FastPriceFeed price (fresh multi-CEX median) at every sampled height; Chainlink only as a +/-maxDeviation bound or a fallback with a 20 bps/side inactive spread",
                      stale_answer_executable=False),
        regime_B=dict(span="2025-12-16..2026-09-08", execution="raw Chainlink primary (spread 0) BUT V1 trading disabled since 2025-07-10, swaps off, ~0.8 position requests/day, keeper-dependent execution",
                      stale_answer_executable=False),
        other_venues="Mycelium (Vakhmyanin & Volkovich's venue) defunct since 2023; gTrade custom on-demand DON then Chainlink Data Streams (Jan 2024); "
                     "Synthetix Perps V2 (Optimism) off-chain Pyth delayed orders; GMX v2 Chainlink Data Streams -- per the candidate brief / public docs, "
                     "NOT independently re-verified here; no Base or Optimism venue executing at the public proxy answer could be documented",
        status="NOT_TESTABLE",
    )
    log("  VERDICT: no documented 2024-2026 period on any of the three chains in which a trader could execute at the stale on-chain answer:")
    log("    regime A (2024-01-01..2025-12-16): the vault executed at the KEEPER price, not the stale answer  -> fails the gate;")
    log("    regime B (2025-12-16..2026-09-08): priced at raw Chainlink, but trading disabled and effectively dead   -> fails the gate.")
    log("  => monetisation is NOT_TESTABLE.  Everything below is (i) the MEASUREMENT of staleness deviations / durations / gross capturable gap,")
    log("     and (ii) a BOUNDING exercise on a HYPOTHETICAL stale-answer venue with GMX v1's documented fee schedule -- NOT a tradeable P&L.")
    return verdict


# --------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="skip the theta sweep (diagnostics only)")
    args = ap.parse_args()
    T0 = time.time()
    log("=" * 110)
    log("Chainlink Staleness-Window Capture on an Oracle-Priced Venue -- measurement + realism gate + bounded P&L")
    log(f"run started {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M:%S} UTC   argv={sys.argv[1:]}")
    log("[PRE-REGISTRATION] " + json.dumps({k: (v if not isinstance(v, dict) else {f'{a}/{b}': c for (a, b), c in v.items()}) for k, v in PREREG.items()}, default=str))
    log("=" * 110)

    verdict = realism_gate()

    log("\n[1] Data")
    phases = load_phases()
    usdc = load_usdc_q()
    log(f"  USDC/USDT hourly reference: {len(usdc['q']):,} bars {utc(usdc['close_time_ms'][0] // 1000)} .. {utc(usdc['close_time_ms'][-1] // 1000)}")
    cex = {f: load_cex(f) for f in ("ETH", "BTC")}
    for f, c in cex.items():
        log(f"  Binance {c['sym']} 1m: {c['close'].size:,} bars {utc(c['open_ms'][0] // 1000)} .. {utc(c['open_ms'][-1] // 1000)} (contiguous, asserted)")
    T_LO, T_HI = START_TS, int(cex["ETH"]["tdec"][-1])
    eth_tdec, eth_close = cex["ETH"]["tdec"], cex["ETH"]["close"]

    ANS = {ch: load_answers(ch) for ch in CHAINS}
    S = {}
    for ch, feed in FEEDS:
        s = venue_series(ch, feed, ANS[ch], phases[(ch, feed)])
        S[(ch, feed)] = s
        n_real = int((~s["pseudo"]).sum())
        log(f"  {ch:8s}/{feed}: proxy {phases[(ch, feed)]['proxy']}  {n_real:,} AnswerUpdated  {utc(s['ts'][0])} .. {utc(s['ts'][-1])}  phases {[p[0] for p in phases[(ch, feed)]['phases']]}")
        for sw in s["switches"]:
            log(f"      phase {sw['phase']} switch @ block {sw['block']} = {utc(sw['ts'])}: proxy answer jump {sw['jump'] * 1e4:+.2f} bps ({sw['note']})")

    # ---------------- measurement: thresholds, cadence, deviations
    log("\n[2] MEASUREMENT -- update cadence, measured vs documented threshold, minute-grid deviation of Binance (USD-deflated) vs stale answer")
    G = {}
    meas = {}
    for ch, feed in FEEDS:
        s = S[(ch, feed)]
        real = ~s["pseudo"]
        mt = measure_threshold(dict(p=s["p"][real], ts=s["ts"][real]))
        yrs = {}
        for y in (2024, 2025, 2026):
            my = real & (s["ts"] >= int(dt.datetime(y, 1, 1, tzinfo=dt.timezone.utc).timestamp())) & (s["ts"] < int(dt.datetime(y + 1, 1, 1, tzinfo=dt.timezone.utc).timestamp()))
            if my.sum() > 100:
                m2 = measure_threshold(dict(p=s["p"][my], ts=s["ts"][my]))
                yrs[y] = dict(n=m2["n"], threshold_est=m2["threshold_est"], median_gap_s=m2["median_gap_s"], heartbeat_est_s=m2["heartbeat_est_s"])
        g = build_grid(s, cex[feed], usdc, T_LO, T_HI)
        G[(ch, feed)] = g
        th = PREREG["theta_documented"][(ch, feed)]
        ad = np.abs(g["d_usd"]); ar = np.abs(g["d_raw"])
        basis = np.abs(1.0 / g["q"] - 1.0)
        row = dict(n_updates=mt["n"], median_gap_s=mt["median_gap_s"], p90_gap_s=mt["p90_gap_s"], heartbeat_est_s=mt["heartbeat_est_s"],
                   threshold_measured=mt["threshold_est"], threshold_documented=th, by_year=yrs,
                   minutes=int(g["tdec"].size), abs_d_usd_bps=dict(p50=pct(ad, 50) * 1e4, p90=pct(ad, 90) * 1e4, p99=pct(ad, 99) * 1e4, max=float(ad.max()) * 1e4),
                   frac_minutes_ge_theta_doc=float((ad >= th).mean()), frac_minutes_ge_theta_raw=float((ar >= th).mean()),
                   age_s=dict(p50=pct(g["age"], 50), p90=pct(g["age"], 90), p99=pct(g["age"], 99)),
                   usdt_basis_bps=dict(mean=float(basis.mean()) * 1e4, p50=pct(basis, 50) * 1e4, p90=pct(basis, 90) * 1e4, max=float(basis.max()) * 1e4),
                   mean_d_raw_bps=float(g["d_raw"].mean()) * 1e4, mean_d_usd_bps=float(g["d_usd"].mean()) * 1e4)
        meas[(ch, feed)] = row
        log(f"  {ch:8s}/{feed}: updates {mt['n']:,}  gap median {mt['median_gap_s']:.0f}s p90 {mt['p90_gap_s']:.0f}s  heartbeat~{mt['heartbeat_est_s']:.0f}s | threshold measured {mt['threshold_est'] * 1e4:.2f} bps "
            f"vs documented {th * 1e4:.0f} bps  by-year {{{', '.join(f'{y}: {v['threshold_est'] * 1e4:.2f}' for y, v in yrs.items())}}}")
        log(f"             minute grid {g['tdec'].size:,} min: |d_usd| p50 {row['abs_d_usd_bps']['p50']:.2f} p90 {row['abs_d_usd_bps']['p90']:.2f} p99 {row['abs_d_usd_bps']['p99']:.2f} max {row['abs_d_usd_bps']['max']:.1f} bps; "
            f"minutes >= theta_doc: {row['frac_minutes_ge_theta_doc'] * 100:.2f}% (raw USDT: {row['frac_minutes_ge_theta_raw'] * 100:.2f}%); staleness age p50 {row['age_s']['p50']:.0f}s p90 {row['age_s']['p90']:.0f}s; "
            f"USDT basis |1/q-1| mean {row['usdt_basis_bps']['mean']:.2f} bps p90 {row['usdt_basis_bps']['p90']:.2f} max {row['usdt_basis_bps']['max']:.1f}; mean d raw {row['mean_d_raw_bps']:+.2f} -> usd {row['mean_d_usd_bps']:+.2f} bps")

    # ---------------- rule runs
    log("\n[3] RULE RUNS -- gross capturable gap per latency arm (measurement) and net P&L per cost scenario (hypothetical venue)")
    thetas_all = sorted(set(PREREG["theta_sweep"]) | set(PREREG["theta_documented"].values()))
    if args.quick:
        thetas_all = sorted(set(PREREG["theta_documented"].values()))
    results = dict(prereg={k: (v if not isinstance(v, dict) else {f"{a}/{b}": c for (a, b), c in v.items()}) for k, v in PREREG.items()},
                   realism_gate=verdict, measurement={f"{a}/{b}": v for (a, b), v in meas.items()}, runs={}, primary={}, portfolio={}, bug_checks={})
    TR = {}      # (feed, theta, L) -> trades
    DAILY = {}   # (feed, theta, scen) -> daily USD array
    COV = {}
    for ch, feed in FEEDS:
        s, g = S[(ch, feed)], G[(ch, feed)]
        COV[(ch, feed)] = coverage_mask(int(g["tdec"][0]), int(g["tdec"][-1]))
        for th in thetas_all:
            for L in PREREG["latencies_s"]:
                tr = run_rule(g, s, th, L)
                TR[((ch, feed), th, L)] = tr
                key = f"{ch}/{feed}|theta={th * 1e4:.0f}bps|L={L}"
                if tr["n"] == 0:
                    results["runs"][key] = dict(n=0)
                    continue
                keep = ~tr["straddle"]
                gr = tr["gross"][keep]
                eth_px = eth_close[np.minimum(np.searchsorted(eth_tdec, tr["t_dec"], side="right") - 1, eth_close.size - 1)]
                row = dict(n_candidates=tr["n_cand"], n_trades=int(tr["n"]), n_straddle_dropped=int((~keep).sum()),
                           gross_mean_bps=float(gr.mean()) * 1e4, gross_median_bps=float(np.median(gr)) * 1e4, gross_p10_bps=pct(gr, 10) * 1e4, gross_p90_bps=pct(gr, 90) * 1e4,
                           gross_winrate=float((gr > 0).mean()), hold_s_p50=pct(tr["hold_s"][keep], 50), hold_s_p90=pct(tr["hold_s"][keep], 90),
                           upd_within_L_frac=float(tr["upd_within_L"][keep].mean()), fresh_gross_mean_bps=float(tr["gross_fresh"][keep].mean()) * 1e4, scen={})
                for scen, c in SCEN.items():
                    if c["L"] != L:
                        continue
                    net = net_returns(tr, scen, eth_px)
                    dly = daily_from_trades(tr["t_exit_fill"], net, keep)
                    DAILY[((ch, feed), th, scen)] = dly
                    r = dly[COV[(ch, feed)]]
                    sh, pf, ann = sharpe_pf(r)
                    row["scen"][scen] = dict(net_mean_bps=float(net[keep].mean()) * 1e4, total_usd=float(r.sum()), sharpe=sh, pf=pf)
                results["runs"][key] = row
                sc = "  ".join(f"{k}: net {v['net_mean_bps']:+.2f}bps Sh {v['sharpe']:+.2f} PF {v['pf']:.3f}" for k, v in row["scen"].items())
                log(f"  {key:40s} trades {tr['n']:7,d} (cand {tr['n_cand']:8,d}, straddle {int((~keep).sum())}) gross mean {row['gross_mean_bps']:+.2f} med {row['gross_median_bps']:+.2f} bps win {row['gross_winrate'] * 100:.1f}% "
                    f"hold p50 {row['hold_s_p50']:.0f}s updWithinL {row['upd_within_L_frac'] * 100:.0f}% | fresh-fill gross {row['fresh_gross_mean_bps']:+.2f} | {sc}")

    # ---------------- primary configuration: documented theta, three scenarios, full statistics
    log("\n[4] PRIMARY (pre-registered): documented theta per feed; headline = TYPICAL scenario (L = 15 s); block bootstrap block = 1 day, B = 5000")
    L1, L30 = PREREG["boot_block_days"], PREREG["boot_block_days_robust"]
    prim = {}
    for scen in SCEN:
        log(f"  --- scenario {scen} ({'fresh-price fill' if SCEN[scen]['fresh'] else 'stale-answer fill'}, L = {SCEN[scen]['L']} s)")
        per_feed = {}
        port = np.zeros(ND); port_cov = np.zeros(ND, bool)
        by_chain = {ch: np.zeros(ND) for ch in CHAINS}; by_asset = {a: np.zeros(ND) for a in ("ETH", "BTC")}
        for ch, feed in FEEDS:
            th = PREREG["theta_documented"][(ch, feed)]
            dly = DAILY.get(((ch, feed), th, scen))
            if dly is None:
                continue
            cov = COV[(ch, feed)]
            r = dly[cov]
            sm = summarise(r, f"{ch}/{feed} theta={th * 1e4:.0f}bps", L1)
            sm["by_year"] = by_year(DAYS_IDX[cov], r)
            sm["fluke"] = fluke_check(DAYS_IDX[cov], r, L1)
            sm["robust_block30"] = summarise(r, "", L30, quiet=True)
            per_feed[f"{ch}/{feed}"] = sm
            port += dly; port_cov |= cov
            by_chain[ch] += dly; by_asset[feed] += dly
        r = port[port_cov]
        sm = summarise(r, f"PORTFOLIO (6 feeds, equal notional) [{scen}]", L1)
        sm["by_year"] = by_year(DAYS_IDX[port_cov], r)
        sm["fluke"] = fluke_check(DAYS_IDX[port_cov], r, L1)
        sm["robust_block30"] = summarise(r, f"PORTFOLIO robustness block=30d [{scen}]", L30)
        for y, v in sm["by_year"].items():
            log(f"      {y}{' (partial to 09-08)' if y == 2026 else ''}: days {v['days']}  Sh {v['sharpe']:+.3f}  PF {v['pf']:.3f}  total ${v['total_pnl_usd']:+.0f}")
        fl = sm["fluke"]
        log(f"      fluke (drop best year {fl['best_year']}): Sh {fl['sharpe']:+.3f} CI[{fl['sharpe_ci'][0]:+.3f},{fl['sharpe_ci'][1]:+.3f}]  PF {fl['pf']:.3f} CI[{fl['pf_ci'][0]:.3f},{fl['pf_ci'][1]:.3f}]  gate4 after drop = {'PASS' if fl['gate4_after_drop'] else 'FAIL'}")
        chains = {ch: summarise(by_chain[ch][port_cov], f"  chain {ch} [{scen}]", L1) for ch in CHAINS}
        assets = {a: summarise(by_asset[a][port_cov], f"  asset {a} [{scen}]", L1) for a in ("ETH", "BTC")}
        prim[scen] = dict(per_feed=per_feed, portfolio=sm, by_chain=chains, by_asset=assets)
    results["primary"] = prim

    # closest-to-real sub-window: Arbitrum feeds after the keeper feed was disabled (the only Chainlink-priced regime), TYPICAL
    reg = json.loads((VR / "gmx_v1_regime.json").read_text())
    t_sw = int(dt.datetime.fromisoformat(reg["secondary_disabled_ts"]).timestamp())
    log(f"\n[4b] Closest-to-real sub-window: Arbitrum ETH+BTC, {utc(t_sw)} .. end (GMX v1 priced at raw Chainlink; trading disabled -- see gate), TYPICAL")
    sub = np.zeros(ND); subcov = np.zeros(ND, bool)
    for feed in ("ETH", "BTC"):
        th = PREREG["theta_documented"][("arbitrum", feed)]
        tr = TR[(("arbitrum", feed), th, SCEN["TYPICAL"]["L"])]
        keep = (~tr["straddle"]) & (tr["t_dec"] >= t_sw)
        eth_px = eth_close[np.minimum(np.searchsorted(eth_tdec, tr["t_dec"], side="right") - 1, eth_close.size - 1)]
        sub += daily_from_trades(tr["t_exit_fill"], net_returns(tr, "TYPICAL", eth_px), keep)
        subcov |= coverage_mask(max(t_sw, int(G[("arbitrum", feed)]["tdec"][0])), int(G[("arbitrum", feed)]["tdec"][-1]))
    results["closest_to_real_arbitrum_post_2025_12_16_TYPICAL"] = summarise(sub[subcov], "Arbitrum ETH+BTC post-2025-12-16 [TYPICAL]", L1)

    # ---------------- pre-registered secondary sweep: full statistics for EVERY theta x scenario on the 6-feed portfolio (no selection)
    log("\n[5] SECONDARY SWEEP (pre-registered, every cell reported): 6-feed portfolio per theta x scenario -- bootstrap block = 1 day")
    sweep = {}
    for th in PREREG["theta_sweep"]:
        for scen in SCEN:
            port = np.zeros(ND); port_cov = np.zeros(ND, bool); ntr = 0
            for ch, feed in FEEDS:
                dly = DAILY.get(((ch, feed), th, scen))
                if dly is None:
                    continue
                port += dly; port_cov |= COV[(ch, feed)]
                tr = TR[((ch, feed), th, SCEN[scen]["L"])]
                ntr += int(tr["n"]) if tr["n"] else 0
            r = port[port_cov]
            sm = summarise(r, f"theta={th * 1e4:.0f}bps [{scen}] ({ntr:,} trades)", L1)
            sm["by_year"] = by_year(DAYS_IDX[port_cov], r)
            sm["fluke"] = fluke_check(DAYS_IDX[port_cov], r, L1)
            sm["n_trades"] = ntr
            yrs = "  ".join(f"{y}: Sh {v['sharpe']:+.2f} PF {v['pf']:.2f}" for y, v in sm["by_year"].items())
            fl = sm["fluke"]
            log(f"        by year: {yrs} | fluke drop {fl['best_year']}: Sh {fl['sharpe']:+.2f} CI[{fl['sharpe_ci'][0]:+.2f},{fl['sharpe_ci'][1]:+.2f}] PF {fl['pf']:.3f} CI[{fl['pf_ci'][0]:.3f},{fl['pf_ci'][1]:.3f}] -> {'PASS' if fl['gate4_after_drop'] else 'FAIL'}")
            sweep[f"theta={th * 1e4:.0f}bps|{scen}"] = sm
    results["secondary_sweep_portfolio"] = sweep

    # ---------------- bug-class checks
    log("\n[BUG-CLASS CHECKS]")
    bc = {}
    # (a) USDT != USD
    a_rows = {}
    for ch, feed in FEEDS:
        th = PREREG["theta_documented"][(ch, feed)]
        g = G[(ch, feed)]
        n_usd = int((np.abs(g["d_usd"]) >= th).sum()); n_raw = int((np.abs(g["d_raw"]) >= th).sum())
        share = float(np.median(np.abs(g["d_raw"] - g["d_usd"])) / max(np.median(np.abs(g["d_raw"])), 1e-12))
        a_rows[f"{ch}/{feed}"] = dict(trigger_minutes_raw=n_raw, trigger_minutes_usd=n_usd, median_basis_share_of_abs_d=share)
    bc["a_usdt_basis"] = a_rows
    log("  (a) USDT != USD: CEX close deflated by the causal hourly USDC/USDT close; trigger minutes raw vs deflated at theta_doc: " +
        "; ".join(f"{k} {v['trigger_minutes_raw']:,}->{v['trigger_minutes_usd']:,} (basis = {v['median_basis_share_of_abs_d'] * 100:.0f}% of median |d|)" for k, v in a_rows.items()))
    # (a') residual reference offset: even deflated, d has a systematic mean of about -2 bps (Chainlink's multi-venue USD aggregate sits above
    # Binance's deflated price).  Causal re-centring: subtract the PREVIOUS UTC day's median d_usd.  Diagnostic only (not the pre-registered rule).
    a2 = {}
    for ch, feed in FEEDS:
        th = PREREG["theta_documented"][(ch, feed)]
        s, g = S[(ch, feed)], G[(ch, feed)]
        day = g["tdec"] // 86400
        udays, inv = np.unique(day, return_inverse=True)
        med = np.array([np.median(g["d_usd"][inv == i]) for i in range(udays.size)])
        prev = np.full(udays.size, np.nan)
        prev[1:] = med[:-1]
        dc = g["d_usd"] - np.nan_to_num(prev[inv], nan=0.0)
        trc = run_rule(g, s, th, 0, d_override=dc)
        tr0 = TR[((ch, feed), th, 0)]
        a2[f"{ch}/{feed}"] = dict(trigger_minutes_recentred=int((np.abs(dc) >= th).sum()), gross_L0_recentred_bps=float(trc["gross"][~trc["straddle"]].mean()) * 1e4 if trc["n"] else float("nan"),
                                  gross_L0_prereg_bps=float(tr0["gross"][~tr0["straddle"]].mean()) * 1e4 if tr0["n"] else float("nan"), n_trades_recentred=int(trc["n"]))
    bc["a2_recentred"] = a2
    log("  (a') residual offset after deflation (mean d_usd ~ -2 bps): causal previous-day-median re-centring changes trigger minutes / L=0 gross to: " +
        "; ".join(f"{k} {v['trigger_minutes_recentred']:,} min, {v['n_trades_recentred']:,} trades, gross {v['gross_L0_prereg_bps']:+.2f} -> {v['gross_L0_recentred_bps']:+.2f} bps" for k, v in a2.items()))
    # (b) look-ahead: decision at bar close (open+60 s); oracle step uses updatedAt <= t.  Two deliberate misalignments are run so the engine's
    # timing sensitivity is visible: (i) the exact bug named in the brief -- acting at the bar's OPEN on that bar's close; (ii) next-bar close.
    b_rows = {}
    for ch, feed in FEEDS:
        th = PREREG["theta_documented"][(ch, feed)]
        s, g = S[(ch, feed)], G[(ch, feed)]
        assert np.all(s["ts"][g["idx_o"]] <= g["tdec"])
        tr0 = TR[((ch, feed), th, 0)]
        la = run_rule(g, s, th, 0, lookahead=True)
        cex_mis = dict(cex[feed], tdec=cex[feed]["open_ms"] // 1000)          # bar labelled t acted on AT t (60 s early) -- the named bug
        g_mis = build_grid(s, cex_mis, usdc, T_LO, T_HI)
        mis = run_rule(g_mis, s, th, 0)
        b_rows[f"{ch}/{feed}"] = dict(causal_gross_mean_bps=float(tr0["gross"][~tr0["straddle"]].mean()) * 1e4 if tr0["n"] else float("nan"),
                                      causal_winrate=float((tr0["gross"][~tr0["straddle"]] > 0).mean()) if tr0["n"] else float("nan"),
                                      mislabel_bar_open_gross_mean_bps=float(mis["gross"][~mis["straddle"]].mean()) * 1e4 if mis["n"] else float("nan"),
                                      mislabel_bar_open_winrate=float((mis["gross"][~mis["straddle"]] > 0).mean()) if mis["n"] else float("nan"),
                                      mislabel_bar_open_trades=int(mis["n"]),
                                      nextbar_gross_mean_bps=float(la["gross"][~la["straddle"]].mean()) * 1e4 if la["n"] else float("nan"))
    bc["b_lookahead"] = b_rows
    log("  (b) look-ahead: asserted updatedAt(P_o(t)) <= t for every grid minute; decision at open+60 s.  Deliberate misalignments (L=0, gross bps / win-rate): " +
        "; ".join(f"{k} causal {v['causal_gross_mean_bps']:+.2f}/{v['causal_winrate'] * 100:.0f}% | bar-open mislabel {v['mislabel_bar_open_gross_mean_bps']:+.2f}/{v['mislabel_bar_open_winrate'] * 100:.0f}% ({v['mislabel_bar_open_trades']:,} tr) | next-bar {v['nextbar_gross_mean_bps']:+.2f}" for k, v in b_rows.items()))
    # (c) off-by-one on the exit round -- asserted inside run_rule for every trade; ties by (block, logIndex)
    ties = {f"{ch}/{feed}": int((np.diff(S[(ch, feed)]["ts"]) == 0).sum()) for ch, feed in FEEDS}
    bc["c_exit_offbyone"] = dict(asserted="T[fill] <= t_fill < T[exit] and T[exit_fill] <= t_exit+L for every trade", same_second_update_pairs=ties)
    log(f"  (c) exit round strictly after the fill: asserted per trade; same-second consecutive updates (resolved by (block, logIndex) chain order): {ties}")
    # (d) sign: mirrored run must be the exact negative of the gross; borrow fee is unsigned (paid on both sides on GMX v1)
    d_rows = {}
    for ch, feed in FEEDS:
        th = PREREG["theta_documented"][(ch, feed)]
        s, g = S[(ch, feed)], G[(ch, feed)]
        tr0 = TR[((ch, feed), th, 0)]
        flip = run_rule(g, s, th, 0, sign_flip=-1.0)
        d_rows[f"{ch}/{feed}"] = dict(gross_mean_bps=float(tr0["gross"].mean()) * 1e4, flipped_gross_mean_bps=float(flip["gross"].mean()) * 1e4,
                                      exact_mirror=bool(np.allclose(tr0["gross"], -flip["gross"])))
    bc["d_sign"] = d_rows
    log("  (d) sign: long when Binance(USD) > stale answer, short when below; mirrored run is the exact negative: " +
        "; ".join(f"{k} {v['gross_mean_bps']:+.2f}/{v['flipped_gross_mean_bps']:+.2f} bps mirror={v['exact_mirror']}" for k, v in d_rows.items()) +
        ".  Funding/borrow: GMX v1 charges the borrow fee to BOTH sides (no sign), applied as a pure cost.")
    # (e) aggregator-generation stitching
    e_rows = {f"{ch}/{feed}": S[(ch, feed)]["switches"] for ch, feed in FEEDS}
    bc["e_phase_stitching"] = e_rows
    log("  (e) phase stitching: proxy switches from real phaseAggregators/phaseId binary search; roundId resets are never read as price moves; "
        "answer jump at each switch and straddling trades dropped: " + "; ".join(f"{k} {[f'{sw['jump'] * 1e4:+.2f}bps' for sw in v]}" for k, v in e_rows.items()))
    # (f) cherry-picking
    bc["f_cherry_picking"] = "all 6 feeds x all 5 sweep thresholds (+ documented) x 3 latency arms x 3 scenarios reported; primary = documented theta, TYPICAL, 6-feed portfolio fixed before any run"
    log("  (f) cherry-picking: every chain/asset/theta/latency/scenario cell is reported in results.json; the primary cell was fixed in PREREG before any run.")
    results["bug_checks"] = bc

    # ---------------- verdict
    hp = prim[PREREG["headline_scenario"]]["portfolio"]
    clears = bool(hp["gate4"] and hp["fluke"]["gate4_after_drop"] and verdict["status"] != "NOT_TESTABLE")
    log("\n[VERDICT]")
    log(f"  Realism gate: {verdict['status']} -- no documented stale-answer-executing venue in 2024-2026 (GMX v1: keeper-priced until 2025-12-16, then closed).")
    log(f"  Hypothetical-venue headline (TYPICAL, 6-feed portfolio): Sharpe {hp['sharpe']:+.3f} CI[{hp['sharpe_ci'][0]:+.3f},{hp['sharpe_ci'][1]:+.3f}]  "
        f"PF {hp['pf']:.3f} CI[{hp['pf_ci'][0]:.3f},{hp['pf_ci'][1]:.3f}]  gate4={'PASS' if hp['gate4'] else 'FAIL'}  fluke={'PASS' if hp['fluke']['gate4_after_drop'] else 'FAIL'}")
    op = prim["OPTIMISTIC"]["portfolio"]
    log(f"  Hypothetical-venue OPTIMISTIC bound (L=0, stale fill, fees only): Sharpe {op['sharpe']:+.3f} CI[{op['sharpe_ci'][0]:+.3f},{op['sharpe_ci'][1]:+.3f}]  PF {op['pf']:.3f} CI[{op['pf_ci'][0]:.3f},{op['pf_ci'][1]:.3f}]")
    log(f"  clears_bar = {clears}")
    results["verdict"] = dict(clears_bar=clears, realism_status=verdict["status"], headline=hp, optimistic=op)

    # ---------------- outputs
    (OUT / "results.json").write_text(json.dumps(results, indent=1, default=lambda o: (o.tolist() if hasattr(o, "tolist") else str(o))))
    rows = []
    for ch, feed in FEEDS:
        th = PREREG["theta_documented"][(ch, feed)]
        tr = TR[((ch, feed), th, PREREG["headline_latency_s"])]
        if tr["n"] == 0:
            continue
        df = pd.DataFrame({k: v for k, v in tr.items() if isinstance(v, np.ndarray)})
        df.insert(0, "feed", f"{ch}/{feed}")
        rows.append(df)
    if rows:
        pd.concat(rows).to_csv(OUT / "trades_primary_theta_doc_L15.csv", index=False)
    log(f"\nwrote {OUT / 'results.json'} and {OUT / 'trades_primary_theta_doc_L15.csv'}; elapsed {time.time() - T0:.0f}s")


if __name__ == "__main__":
    main()
