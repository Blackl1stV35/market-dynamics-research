#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""
Self-test for paper_trade_naive_hedge.py.  Read-only against the repo caches and public endpoints.

  T1  ee_rate_for()  ==  pdlp.gm_entry_exit_cost()                      (cost-port equality)
  T2  full-history replay of the paper ledger engine reproduces the COMMITTED results.json
      self-funding ledger (rotations, rotation cost, worst margin coverage, Sharpe, ann. return)
      for the 3-pool primary arm and for the 2-pool ETH+BTC arm
  T3  funding-attribution sensitivity: backtest bucket (ft-1 ms) vs nominal-time bucket (ft-1 s)
  T4  live fetch path reproduces the cached backtest panel for recent days (D, GM NAV, prices,
      Binance open, funding)
  T5  Binance exchange filters and a live order-book walk work
"""
import os
import sys
import json
import math

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CT = os.path.dirname(HERE)
sys.path.insert(0, CT)
sys.path.insert(0, HERE)

import paper_candidate_pdlp_delta_hedged_vault_lp as pdlp          # noqa: E402
import paper_candidate_naive_delta_neutral_gm_lp as naive          # noqa: E402
import paper_trade_naive_hedge as paper                            # noqa: E402

FAILS = []


def check(name, ok, detail=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}  {detail}", flush=True)
    if not ok:
        FAILS.append(name)


def close(a, b, rel=1e-9, ab=1e-12):
    return abs(a - b) <= max(ab, rel * max(abs(a), abs(b)))


def build_feed(funding_fn):
    panels, _ = pdlp.build_panel()
    idx, M = pdlp.align_panel(panels)
    perp = {s: naive.load_perp_daily_open(paper.BINANCE[s]).reindex(idx) for s in paper.POOLS_ALL}
    fund = {s: funding_fn(paper.BINANCE[s]).reindex(idx) for s in paper.POOLS_ALL}
    Dm = M["D"].values
    r_gm = M["r_gm"].values
    perp_df = pd.DataFrame(perp)
    r_perp = perp_df.pct_change().values

    def fwd(v):
        return np.vstack([v[1:], np.full((1, v.shape[1]), np.nan)])
    valid = (np.isfinite(Dm).all(axis=1) & np.isfinite(fwd(r_gm)).all(axis=1)
             & np.isfinite(fwd(r_perp)).all(axis=1))
    vi = np.where(valid)[0]
    return panels, idx, M, perp, fund, int(vi[0]), int(vi[-1])


def replay(panels, idx, M, perp, fund, f0, l0, params, arm_names):
    arms = {n: paper.new_arm(n) for n in arm_names}
    prev = None
    for t in range(f0, l0 + 1):
        snap = dict(ts=int(idx[t].timestamp()), date=str(idx[t].date()),
                    pools={s: dict(D=float(M["D"].values[t, i]), gm_px=float(M["gm_px"].values[t, i]))
                           for i, s in enumerate(paper.POOLS_ALL)},
                    perp_open={s: float(perp[s].values[t]) for s in paper.POOLS_ALL})
        fnd = None if prev is None else {s: float(fund[s].values[t - 1]) for s in paper.POOLS_ALL}
        paper.advance_engine(arms, prev, snap, fnd, params)
        prev = snap
    return arms


def eq_metrics(arm):
    e = pd.Series([x["eq"] for x in arm["eq"]])
    return naive.metrics(e.pct_change().dropna(), "replay", ci=False)


def main():
    params = pdlp.fetch_market_params()
    print("T1  cost-port equality")
    ref = pdlp.gm_entry_exit_cost(params, dict(paper.SC), paper.CAPITAL)[0]
    got = paper.ee_rate_for(params, paper.POOLS_ALL)
    check("ee_rate_for(3 pools) == pdlp.gm_entry_exit_cost", close(ref, got, 1e-12), f"{got:.8f} vs {ref:.8f}")

    print("T2  full-history replay vs committed results.json (self-funding ledger)")
    panels, idx, M, perp, fund, f0, l0 = build_feed(naive.load_funding_daily)
    print(f"      replay span {idx[f0].date()} -> {idx[l0].date()}  n={l0 - f0 + 1}")
    arms = replay(panels, idx, M, perp, fund, f0, l0, params, ["primary", "ethbtc", "const050", "unhedged"])
    for name, path in [("primary", "results_naive_delta_neutral_gm_lp/results.json"),
                       ("ethbtc", "results_naive_delta_neutral_gm_lp_ETHBTC_ONLY/results.json")]:
        ref = json.load(open(os.path.join(CT, path)))["self_funding_ledger"]
        arm = arms[name]
        m = eq_metrics(arm)
        check(f"{name}: rotations", arm["n_tx"] == ref["n_rotations"], f"{arm['n_tx']} vs {ref['n_rotations']}")
        check(f"{name}: rotation cost USD", close(arm["tx_cost"], ref["rotation_cost_usd"], 1e-9),
              f"{arm['tx_cost']:.6f} vs {ref['rotation_cost_usd']:.6f}")
        check(f"{name}: worst margin coverage", close(arm["minbal_ratio"], ref["worst_margin_coverage"], 1e-9),
              f"{arm['minbal_ratio']:.9f} vs {ref['worst_margin_coverage']:.9f}")
        for k in ["n", "ann_ret", "ann_vol", "sharpe", "pf", "max_dd"]:
            check(f"{name}: metric {k}", close(float(m[k]), float(ref["metrics"][k]), 1e-9),
                  f"{float(m[k]):.10g} vs {float(ref['metrics'][k]):.10g}")
    print(f"      shadow arms over the same history (no committed reference): "
          f"const050 Sharpe {eq_metrics(arms['const050'])['sharpe']:.3f}, "
          f"unhedged Sharpe {eq_metrics(arms['unhedged'])['sharpe']:.3f}")

    print("T3  funding attribution sensitivity (backtest bucket vs nominal-settlement bucket)")

    def nominal_funding(sym_b):
        frames = []
        for suffix in ["", "_tail_20260908", "_tail_20260910"]:
            p = os.path.join(naive.PERPBASIS, f"{sym_b}_funding{suffix}.csv")
            if os.path.exists(p):
                frames.append(pd.read_csv(p)[["funding_time_ms", "funding_rate"]])
        f = pd.concat(frames, ignore_index=True)
        f["funding_time_ms"] = f["funding_time_ms"].astype("int64")
        f["k"] = f["funding_time_ms"] // 1000
        f = f.drop_duplicates(subset=["k"], keep="first").sort_values("k")
        day = (f["funding_time_ms"].values - 1000) // 86_400_000
        g = pd.Series(f["funding_rate"].astype(float).values,
                      index=pd.to_datetime(day * 86_400_000, unit="ms", utc=True))
        return g.groupby(level=0).sum().sort_index()
    _, _, _, perp2, fund2, g0, g1 = build_feed(nominal_funding)
    arms2 = replay(panels, idx, M, perp2, fund2, g0, g1, params, ["primary"])
    m_bt, m_nom = eq_metrics(arms["primary"]), eq_metrics(arms2["primary"])
    frac = float(np.mean([(fund[s].values[:-1] != fund2[s].values[:-1]).mean() for s in paper.POOLS_ALL]))
    print(f"      share of pool-days whose funding sum differs between conventions: {frac:.1%}")
    print(f"      primary ledger Sharpe: backtest bucket {m_bt['sharpe']:.4f} | nominal bucket {m_nom['sharpe']:.4f} "
          f"| ann_ret {m_bt['ann_ret']:.4%} vs {m_nom['ann_ret']:.4%}")
    check("funding-convention effect on Sharpe is below 0.05", abs(m_bt["sharpe"] - m_nom["sharpe"]) < 0.05,
          f"delta {m_nom['sharpe'] - m_bt['sharpe']:+.4f}")

    print("T4  live fetch path vs cached backtest panel (last 3 cached days)")
    last = [idx[-1 - k] for k in (1, 2, 3)]
    for ts_ in last:
        ts = int(ts_.timestamp())
        snap = paper.acquire_snapshot(ts, 0)
        if snap is None:
            check(f"snapshot {ts_.date()} fetched", False)
            continue
        bad = []
        for s in paper.POOLS_ALL:
            row = panels[s].loc[ts_]
            for k_live, k_pan in [("D", "D"), ("gm_px", "gm_px"), ("px", "px"), ("pool_value", "pool_value"),
                                  ("gm_px_recon", "gm_px_recon")]:
                if not close(snap["pools"][s][k_live], float(row[k_pan]), 1e-9):
                    bad.append(f"{s}.{k_live} {snap['pools'][s][k_live]:.10g} vs {float(row[k_pan]):.10g}")
            if not close(snap["perp_open"][s], float(perp[s].loc[ts_]), 1e-12):
                bad.append(f"{s}.perp_open")
        check(f"live path == cached panel on {ts_.date()} (D, GM NAV, price, pool value, perp open)", not bad,
              "; ".join(bad[:3]))
    print("      funding window sums, live API vs cached (informational, conventions differ by design):")
    for ts_ in last:
        for s in paper.POOLS_ALL:
            live = paper.funding_window_sum(paper.BINANCE[s], int(ts_.timestamp()))
            bt = fund[s].loc[ts_]
            nom = fund2[s].loc[ts_]
            print(f"        {ts_.date()} {s}: live {live[0]:+.8f} ({live[1]} prints)  cached-backtest {bt:+.8f}  cached-nominal {nom:+.8f}")
            check(f"live funding == cached nominal-bucket funding {ts_.date()} {s}", close(live[0], float(nom), 1e-9, 1e-12))

    print("T5  Binance filters + live book walk")
    fl = paper.fetch_filters()
    check("exchange filters for ETH/BTC/SOL", set(fl) == set(paper.BINANCE.values()), str(fl))
    bd = paper.book_diag("ETHUSDT", 30000.0, "sell", None)
    check("book walk returns a finite slippage", math.isfinite(bd["slip_bp"]) and not bd["book_exhausted"],
          f"slip {bd['slip_bp']:.3f} bp, half-spread {bd['half_spread_bp']:.3f} bp")

    print()
    if FAILS:
        print(f"SELFTEST FAILED ({len(FAILS)}): " + "; ".join(FAILS))
        sys.exit(1)
    print("SELFTEST PASSED")


if __name__ == "__main__":
    main()
