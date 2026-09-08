"""Post-hoc adversarial diagnostics for the ONE arm of paper_candidate_dex_cross_pool_cyclic_arbitrage.py that
passed the TYPICAL gate (USDC -> WETH -> WBTC -> USDC, thin 0.30% WBTC pools) while the pre-registered PRIMARY arm failed.
Checks: (1) net by staleness of the WBTC pool states at the fill, (2) a mint/burn proxy (in-range L changing between
consecutive same-tick-cell swaps = liquidity events a Swap-only feed cannot see), (3) a causal fresh-state filter and the
assumption-free strict cell cap, re-gated.  NOT a pre-registered rule; output logged to results_dex_cyclic_arb/wbtc_arm_diag.log.
Run 2026-09-08 (see that log for the actual numbers)."""
import sys, json, numpy as np
sys.path.insert(0, "D:/market-dynamics-research/applications/crypto_prop_trading")
import paper_candidate_dex_cross_pool_cyclic_arbitrage as X
import paper_candidate_concentrated_liquidity_optimal_range_lp as lp
X.log = lambda s="": None
G = X.load_gas()
keys = ["USDC_WETH_005", "WBTC_WETH_030", "WBTC_USDC_030"]
ST = {k: X.state_table(k) for k in keys}
# (3) mint/burn proxy: consecutive swaps in the SAME tick cell whose post-swap L differs
for k in ["USDC_WETH_005", "USDC_WETH_030", "WBTC_WETH_030", "WBTC_USDC_030"]:
    P = lp.load_pool(k); sp = X.POOLS[k]["spacing"]
    tk = np.asarray(P["tick"]); L = np.asarray(P["liq"])
    same = (np.floor_divide(tk[1:], sp) == np.floor_divide(tk[:-1], sp))
    ch = (L[1:] != L[:-1]) & same
    rel = np.abs(L[1:][ch] / L[:-1][ch] - 1)
    print(f"[mint/burn proxy] {k}: L changed between consecutive same-cell swaps in {ch.sum()/same.sum()*100:.2f}% of cases; |dL/L| median {np.median(rel)*100:.3f}% p90 {np.percentile(rel,90)*100:.2f}%")
    del P, tk, L
for label, opts in [("pre-registered (spacing cap)", {}), ("strict cell cap", dict(cap_mode="cell"))]:
    R = X.run_arm("wbtc_triangle", ST, G, opts)
    S = R["scenarios"]["TYPICAL"]; T = S["_trades"]; res = S["_res"]
    SIG = X._SIG_CACHE["wbtc_triangle"]
    fb = T["fill_blocks"]
    stale = np.max(np.stack([fb - ST[k]["ub"][X.idx_at(ST[k], fb)] for k in ["WBTC_WETH_030", "WBTC_USDC_030"]]), axis=0)
    suc = T["success"]; net = T["net"]
    print(f"\n[{label}] TYPICAL net ${net.sum():,.0f}; successes {suc.sum()}")
    for lo, hi in [(0, 1), (2, 5), (6, 20), (21, 100), (101, 10**9)]:
        m = (stale >= lo) & (stale <= hi)
        print(f"   WBTC-pool state age {lo:>3d}-{hi if hi < 1e8 else 'inf':>3} blocks: attempts {m.sum():5d} successes {(m & suc).sum():4d} net ${net[m].sum():>+10,.0f}  (success net ${net[m & suc].sum():>+10,.0f})")
    # variant: only attempt when every pool state is <= 2 blocks old at the SIGNAL (causal filter)
    sb = T["sig_blocks"]
    stale_sig = np.max(np.stack([sb - ST[k]["ub"][X.idx_at(ST[k], sb)] for k in keys]), axis=0)
    fresh = stale_sig <= 2
    net2 = np.where(fresh, net, 0.0); sub2 = T["submit"] & fresh
    days = res["days"]; di = np.searchsorted(days, np.where(T["fill_blocks"] == T["fill_blocks"], res["days"][0], 0), side="right") - 1  # placeholder
    # rebuild daily series for the filtered set using fill timestamps from the engine's day assignment: recompute via bincount on the same days
    # (the engine does not expose fill_ts in _trades, so approximate day by the signal-block state ts)
    ts_sig = SIG["ts"][np.flatnonzero(SIG["entry"])]
    di = np.searchsorted(days, ts_sig, side="right") - 1
    ok = (di >= 0) & (di < len(days)) & sub2
    pnl = np.bincount(di[ok], weights=net2[ok], minlength=len(days))
    g = lp.gate(pnl / X.CAPITAL, pnl)
    rr = dict(days=days, ret=pnl / X.CAPITAL, pnl=pnl); f = lp.fluke(rr)
    print(f"   causal fresh-state filter (all states <= 2 blocks old at signal): attempts {sub2.sum()} successes {(sub2 & suc).sum()} net ${net2.sum():,.0f}  "
          f"Sharpe {g['sharpe_point']:+.2f} [{g['sharpe_lo']:+.2f},{g['sharpe_hi']:+.2f}] PF {g['pf_point']:.2f} [{g['pf_lo']:.2f},{g['pf_hi']:.2f}] {'PASS' if g['clears'] else 'FAIL'} | fluke ex{f['excluded_year']} Sharpe [{f['sharpe_lo']:+.2f},{f['sharpe_hi']:+.2f}] PF [{f['pf_lo']:.2f},{f['pf_hi']:.2f}] {'PASS' if f['clears'] else 'FAIL'}")
    yrs = np.array([lp.yr_of(int(t)) for t in ts_sig])
    print("   success net by year:", {int(y): round(float(net[suc & (yrs == y)].sum())) for y in sorted(set(yrs.tolist()))})
    # which cycle direction and which leg's cap binds
    print("   direction split of successes:", {SIG['names'][c]: int((suc & (T['sig_dir'] == c)).sum()) for c in range(len(SIG['names']))})
