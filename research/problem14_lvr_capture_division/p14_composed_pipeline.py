"""
Full composed pipeline: simulate the actual CPMM + Poisson-block + fee process (tracking
real (P_pool, P_ext), not just the reduced-form log-mispricing) to get a realistic
per-unit-time arbitrage-extraction rate ARB_bar(sigma,gamma,lambda), then apply this
note's own closed-form auction-division layer to split it into:

    LP net-of-fee residual   = -ARB_bar                     (MMR, cited/unchanged)
    searcher net profit rate =  searcher_share(N,alpha) * ARB_bar
    proposer revenue rate    =  proposer_share_spsb(N,alpha) * ARB_bar

Block-time variance is reported explicitly (Var[block time] = 1/lambda^2 for a Poisson
process) alongside lambda, per the task's explicit request.

Also: an honest limitation check -- the whole "apply the SAME fixed share to the
aggregate" step relies on searcher count N and affiliation alpha being the SAME across
opportunities of different size. This section also runs one illustrative extension where
N scales with opportunity size (bigger mispricings draw more searchers) to show how much
the aggregate division shifts once that assumption is dropped.
"""
import json
import numpy as np
from pathlib import Path
import p14_lib as lib

OUT = Path(__file__).parent / "results" / "p14_composed_pipeline_results.json"
out = {}
rng = np.random.default_rng(20260813 + 5)


def simulate_full_process(sigma, gamma, lam, n_arrivals, rng, P0=100.0):
    """Track actual (P_pool, P_ext) across n_arrivals Poisson block arrivals (exact
    jump-time simulation, no time-discretization error). Returns per-arrival profit
    (0 if no trade) and total elapsed time."""
    gaps = rng.exponential(1.0 / lam, size=n_arrivals)
    logP_ext = np.log(P0)
    logP_pool = np.log(P0)
    profits = np.empty(n_arrivals)
    for i in range(n_arrivals):
        logP_ext += sigma * np.sqrt(gaps[i]) * rng.standard_normal()
        P_ext = np.exp(logP_ext)
        P_pool = np.exp(logP_pool)
        z = logP_ext - logP_pool
        if z > np.log(1.0 / (1 - gamma)) or z < np.log(1 - gamma):
            profit = lib.cpmm_arb_profit(P_pool, P_ext, gamma, L=1.0)
            profits[i] = profit
            # reset pool to the edge (matches the MMR reduced-form convention verified
            # in p14_fee_arb_profit_check.py): post-trade log-mispricing = sign(z)*gamma_log
            gamma_log = np.log(1.0 / (1 - gamma)) if z > 0 else np.log(1 - gamma)
            logP_pool = logP_ext - gamma_log
        else:
            profits[i] = 0.0
    T_total = gaps.sum()
    return profits, T_total


# ---- Baseline illustrative parameters ------------------------------------------------
# Illustrative, NOT calibrated to real DEX/MEV data (no real data was fetched in this
# attempt -- flagged explicitly in the note). Time unit = 1 day; sigma = daily vol,
# lambda = blocks/day, gamma = pool fee tier.
sigma_base = 0.03      # ~3%/day price vol, roughly consistent with XAUUSD/majors-scale FX
gamma_base = 0.003     # 30 bps, a common Uniswap v3 fee tier
lam_base = 7200.0      # ~12-second Ethereum blocks => 7200 blocks/day

n_arrivals = 400_000
profits, T_total = simulate_full_process(sigma_base, gamma_base, lam_base, n_arrivals, rng)
ARB_bar_base = profits.sum() / T_total
frac_trades = float((profits > 0).mean())
p_trade_theory = lib.p_trade_closed_form(sigma_base, gamma_base, lam_base)

print(f"Baseline: sigma={sigma_base}, gamma={gamma_base}, lambda={lam_base}/day "
      f"(block-time variance = {1/lam_base**2:.3e} day^2)")
print(f"  empirical P_trade = {frac_trades:.5f}  (MMR closed form: {p_trade_theory:.5f})")
print(f"  ARB_bar (empirical, simulated) = {ARB_bar_base:.6f} per day (L=1 units)")

out["baseline_params"] = dict(sigma=sigma_base, gamma=gamma_base, lam=lam_base,
                               block_time_variance=1 / lam_base ** 2)
out["baseline_p_trade_empirical"] = frac_trades
out["baseline_p_trade_theory"] = p_trade_theory
out["baseline_ARB_bar"] = float(ARB_bar_base)

# ---- Division table: sweep N and alpha at the baseline ARB_bar ----------------------
N_list = [1, 2, 3, 5, 10, 20, 50]
alpha_list = [0.1, 1.0, 5.0, 20.0]
division_table = []
for N in N_list:
    for alpha in alpha_list:
        s = lib.searcher_share(N, alpha)
        p = lib.proposer_share_spsb(N, alpha)
        rho_c = lib.rho_corr_from_alpha(alpha, n_mc=100_000, seed=0) if alpha > 2 else np.nan
        division_table.append(dict(
            N=N, alpha=alpha, rho_corr=rho_c,
            searcher_share=float(s), proposer_share=float(p),
            LP_residual_per_day=float(-ARB_bar_base),
            searcher_revenue_per_day=float(s * ARB_bar_base),
            proposer_revenue_per_day=float(p * ARB_bar_base),
        ))

out["division_table_at_baseline"] = division_table
print(f"\n{'N':>3} {'alpha':>6} {'rho_corr':>9} {'search_%':>9} {'propos_%':>9} "
      f"{'search_$/day':>13} {'propos_$/day':>13}")
for r in division_table:
    rc = f"{r['rho_corr']:.3f}" if not np.isnan(r["rho_corr"]) else "n/a(a<=2)"
    print(f"{r['N']:>3} {r['alpha']:>6.2f} {rc:>9} {r['searcher_share']*100:>8.2f}% "
          f"{r['proposer_share']*100:>8.2f}% {r['searcher_revenue_per_day']:>13.6f} "
          f"{r['proposer_revenue_per_day']:>13.6f}")

# ---- Block-time-variance sweep (lambda sweep, fixed N,alpha) ------------------------
lam_list = [900.0, 1800.0, 3600.0, 7200.0, 14400.0, 28800.0]  # coarser to finer blocks
N_fix, alpha_fix = 5, 2.0
bt_table = []
for lam in lam_list:
    profits_l, T_l = simulate_full_process(sigma_base, gamma_base, lam, 200_000, rng)
    arb_l = profits_l.sum() / T_l
    s = lib.searcher_share(N_fix, alpha_fix)
    p = lib.proposer_share_spsb(N_fix, alpha_fix)
    bt_table.append(dict(lam=lam, block_time_variance=1 / lam ** 2, ARB_bar=float(arb_l),
                          searcher_revenue=float(s * arb_l), proposer_revenue=float(p * arb_l)))

out["block_time_variance_sweep"] = bt_table
print(f"\nBlock-time variance sweep (N={N_fix}, alpha={alpha_fix}):")
print(f"{'lambda/day':>11} {'blocktime_var':>14} {'ARB_bar':>10} {'search_$':>10} {'propos_$':>10}")
for r in bt_table:
    print(f"{r['lam']:>11.0f} {r['block_time_variance']:>14.3e} {r['ARB_bar']:>10.6f} "
          f"{r['searcher_revenue']:>10.6f} {r['proposer_revenue']:>10.6f}")
print("(as lambda grows / block-time variance shrinks, MMR's Theorem 3 predicts ARB_bar "
      "shrinks like lambda^{-1/2} -- check the ratio below)")
ratios = [bt_table[i]["ARB_bar"] / bt_table[i - 1]["ARB_bar"] for i in range(1, len(bt_table))]
lam_ratios = [lam_list[i] / lam_list[i - 1] for i in range(1, len(lam_list))]
expected_ratios = [r ** -0.5 for r in lam_ratios]
print(f"observed ARB_bar ratios:  {[f'{r:.3f}' for r in ratios]}")
print(f"expected (lambda^-1/2):   {[f'{r:.3f}' for r in expected_ratios]}")
out["block_time_sweep_ARB_ratios_observed"] = ratios
out["block_time_sweep_ARB_ratios_expected_sqrt_law"] = expected_ratios

# ---- Illustrative extension: N depends on opportunity size --------------------------
# bin trades by profit-size percentile within the baseline simulation; assign a
# plausible N(percentile) (more searchers compete for bigger opportunities), fixed alpha.
trade_profits = profits[profits > 0]
deciles = np.quantile(trade_profits, np.linspace(0, 1, 11))
N_by_decile = [1, 1, 2, 2, 3, 4, 5, 8, 12, 20]  # illustrative, increasing with size
alpha_fix2 = 2.0
agg_ARB = 0.0
agg_searcher = 0.0
agg_proposer = 0.0
size_dependent_table = []
for d in range(10):
    lo, hi = deciles[d], deciles[d + 1]
    mask = (trade_profits >= lo) & (trade_profits <= hi if d == 9 else trade_profits < hi)
    decile_sum = trade_profits[mask].sum()
    N_d = N_by_decile[d]
    s_d = lib.searcher_share(N_d, alpha_fix2)
    p_d = lib.proposer_share_spsb(N_d, alpha_fix2)
    agg_ARB += decile_sum
    agg_searcher += s_d * decile_sum
    agg_proposer += p_d * decile_sum
    size_dependent_table.append(dict(decile=d, N=N_d, decile_profit_sum=float(decile_sum),
                                      searcher_share=float(s_d), proposer_share=float(p_d)))

overall_searcher_share_sizedep = agg_searcher / agg_ARB
overall_proposer_share_sizedep = agg_proposer / agg_ARB
# compare to using a SINGLE flat N (e.g. the volume-weighted average N) applied uniformly
flat_N_equiv = np.average(N_by_decile, weights=[t["decile_profit_sum"] for t in size_dependent_table])
s_flat = lib.searcher_share(flat_N_equiv, alpha_fix2)
p_flat = lib.proposer_share_spsb(flat_N_equiv, alpha_fix2)

out["size_dependent_N_illustration"] = dict(
    N_by_decile=N_by_decile, table=size_dependent_table,
    aggregate_searcher_share_size_dependent=float(overall_searcher_share_sizedep),
    aggregate_proposer_share_size_dependent=float(overall_proposer_share_sizedep),
    volume_weighted_flat_N_equivalent=float(flat_N_equiv),
    aggregate_searcher_share_if_flat_N_used=float(s_flat),
    aggregate_proposer_share_if_flat_N_used=float(p_flat),
)
print(f"\nSize-dependent-N illustration: if N rises from 1 (small opportunities) to 20 "
      f"(largest decile), aggregate proposer share = {overall_proposer_share_sizedep:.4f} "
      f"vs {p_flat:.4f} if a single volume-weighted-average N={flat_N_equiv:.2f} were "
      f"(incorrectly) applied uniformly -- a "
      f"{abs(overall_proposer_share_sizedep-p_flat)/p_flat:.2%} relative difference, "
      f"because proposer share is a CONVEX function of N over this range so Jensen's "
      f"inequality bites: the size-weighted mix of shares is not the share of the mix.")

with open(OUT, "w") as f:
    json.dump(out, f, indent=2, default=lambda o: None if isinstance(o, float) and np.isnan(o) else o)
print(f"\nwrote {OUT}")
