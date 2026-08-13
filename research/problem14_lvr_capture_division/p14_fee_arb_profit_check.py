"""
Two independent checks of the fee/Poisson-block layer (MMR, arXiv:2305.14604):

(A) This note's own hand-derived closed-form CPMM-with-proportional-fee arbitrage profit
    A(P_pool, P_ext, gamma), both trade directions, checked against brute-force
    constrained optimization across a swept grid of (P_pool/P_ext ratio, gamma).

(B) MMR's own closed-form no-trade-band probability P_trade = 1/(1+eta),
    eta = sqrt(2 lambda) gamma / sigma, checked via direct simulation of their own
    reduced-form log-mispricing process (driftless BM between Poisson(lambda) block
    arrivals, reset to the band edge whenever an arrival finds |z|>gamma), swept across
    a real range of (sigma, gamma, lambda).
"""
import json
import numpy as np
from pathlib import Path
import p14_lib as lib

OUT = Path(__file__).parent / "results" / "p14_fee_arb_profit_check_results.json"
out = {}
rng = np.random.default_rng(20260813 + 1)

# ---- Part A: closed-form arb profit vs brute force ---------------------------------
grid_ratio = [0.80, 0.90, 0.95, 0.99, 1.01, 1.05, 1.10, 1.25, 1.50]
grid_gamma = [0.001, 0.003, 0.01, 0.03]
P_pool0 = 100.0
L = 1.0

part_a = []
max_rel_err_a = 0.0
for gamma in grid_gamma:
    for ratio in grid_ratio:
        P_ext = P_pool0 * ratio
        closed = lib.cpmm_arb_profit(P_pool0, P_ext, gamma, L)
        brute = lib.cpmm_arb_profit_bruteforce(P_pool0, P_ext, gamma, L)
        rel_err = abs(closed - brute) / max(brute, 1e-12) if brute > 1e-9 else abs(closed - brute)
        max_rel_err_a = max(max_rel_err_a, rel_err if brute > 1e-9 else 0.0)
        part_a.append(dict(gamma=gamma, ratio=ratio, closed_form=closed, brute_force=brute,
                            rel_err=rel_err))

print("Part A: closed-form vs brute-force CPMM fee-arbitrage profit")
print(f"{'gamma':>7} {'ratio':>7} {'closed':>12} {'brute':>12} {'rel_err':>10}")
for r in part_a:
    print(f"{r['gamma']:>7.3f} {r['ratio']:>7.2f} {r['closed_form']:>12.6f} "
          f"{r['brute_force']:>12.6f} {r['rel_err']:>10.2e}")
out["part_a_closed_form_vs_bruteforce"] = part_a
out["part_a_max_rel_err_where_trade_occurs"] = max_rel_err_a
print(f"\nmax relative error (trades that actually occur): {max_rel_err_a:.2e}\n")

# ---- Part B: P_trade closed form vs direct simulation -------------------------------
part_b = []
n_arrivals = 300_000
sigma_grid = [0.3, 0.6, 1.0]
gamma_grid = [0.002, 0.005, 0.01]
lam_grid = [1.0, 5.0, 20.0]

for sigma in sigma_grid:
    for gamma in gamma_grid:
        for lam in lam_grid:
            trades, absz = lib.simulate_z_process(sigma, gamma, lam, n_arrivals, rng)
            p_trade_emp = trades.mean()
            p_trade_theory = lib.p_trade_closed_form(sigma, gamma, lam)
            n_arr = len(trades)
            se = np.sqrt(p_trade_emp * (1 - p_trade_emp) / n_arr)
            z = (p_trade_emp - p_trade_theory) / se if se > 0 else np.nan
            part_b.append(dict(sigma=sigma, gamma=gamma, lam=lam, n_arrivals=n_arr,
                                p_trade_theory=p_trade_theory, p_trade_empirical=float(p_trade_emp),
                                se=float(se), z=float(z)))

print("Part B: P_trade closed form (MMR Thm 1) vs direct simulation")
print(f"{'sigma':>6} {'gamma':>7} {'lam':>6} {'n_arr':>8} {'theory':>9} {'empirical':>10} {'z':>7}")
n_bad = 0
for r in part_b:
    flag = "  <-- |z|>3" if abs(r["z"]) > 3 else ""
    if abs(r["z"]) > 3:
        n_bad += 1
    print(f"{r['sigma']:>6.2f} {r['gamma']:>7.3f} {r['lam']:>6.1f} {r['n_arrivals']:>8d} "
          f"{r['p_trade_theory']:>9.5f} {r['p_trade_empirical']:>10.5f} {r['z']:>7.2f}{flag}")

out["part_b_p_trade_check"] = part_b
out["part_b_n_cells"] = len(part_b)
out["part_b_n_cells_z_gt_3"] = n_bad
print(f"\n{n_bad}/{len(part_b)} cells with |z|>3 (expect ~{0.0027*len(part_b):.2f} by chance at 3-sigma)")

with open(OUT, "w") as f:
    json.dump(out, f, indent=2)
print(f"\nwrote {OUT}")
