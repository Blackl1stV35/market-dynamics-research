"""
Verify this note's own new closed-form SPSB priority-auction division formula:

    proposer_share_spsb(N,alpha) = (alpha+N)(N-1) / [(alpha+N-1)(N+1)]

for the conditionally-iid-Uniform(0,V), V~Pareto(v_min,alpha) pure-common-value model,
two independent ways:

(A) Direct Monte Carlo: fix true prize V0, draw N iid Uniform(0,V0) signals, compute the
    SPSB price using the claimed equilibrium bid b(x)=m_N(alpha)*x, average many draws,
    compare proposer revenue / V0 to the closed form.

(B) An actual best-response / equilibrium verification (not just re-deriving algebra):
    for a bidder with a FIXED true signal x, and rivals following the claimed equilibrium
    strategy, sweep the bidder's own bid (parametrized as if their signal were x') and
    check that expected payoff is maximized at x'=x -- i.e. that b(x)=v(x,x) really is a
    best response, not merely an algebraically convenient guess. This uses the EXACT
    conjugate posterior of V given X_1=x (Pareto(max(v_min,x),alpha+1)) to draw exact
    conditional samples of the rivals' signals -- no rejection sampling / binning needed.
"""
import json
import numpy as np
from pathlib import Path
import p14_lib as lib

OUT = Path(__file__).parent / "results" / "p14_auction_spsb_check_results.json"
out = {}
rng = np.random.default_rng(20260813 + 2)

# ---- Part A: direct MC of the SPSB mechanism vs closed form -------------------------
V0 = 1.0
N_grid = [2, 3, 5, 10, 20, 50]
alpha_grid = [0.1, 1.0, 5.0, 20.0, 100.0]
n_mc = 400_000

part_a = []
for N in N_grid:
    for alpha in alpha_grid:
        m = lib.spsb_bid_multiplier(N, alpha)
        U = rng.random((n_mc, N))
        X = V0 * U
        Xsorted = np.sort(X, axis=1)
        payment = m * Xsorted[:, -2]  # SPSB: winner pays b(second-highest signal)
        proposer_rev_emp = payment.mean()
        se = payment.std(ddof=1) / np.sqrt(n_mc)
        proposer_share_theory = lib.proposer_share_spsb(N, alpha)
        proposer_rev_theory = proposer_share_theory * V0
        z = (proposer_rev_emp - proposer_rev_theory) / se
        part_a.append(dict(N=N, alpha=alpha, m=m,
                            proposer_share_theory=float(proposer_share_theory),
                            proposer_rev_empirical=float(proposer_rev_emp),
                            se=float(se), z=float(z)))

print("Part A: SPSB closed form vs direct Monte Carlo (V0=1)")
print(f"{'N':>4} {'alpha':>7} {'share_theory':>13} {'rev_empirical':>14} {'se':>9} {'z':>7}")
n_bad_a = 0
for r in part_a:
    if abs(r["z"]) > 3.5:
        n_bad_a += 1
    print(f"{r['N']:>4} {r['alpha']:>7.2f} {r['proposer_share_theory']:>13.6f} "
          f"{r['proposer_rev_empirical']:>14.6f} {r['se']:>9.2e} {r['z']:>7.2f}")
out["part_a_spsb_mc_check"] = part_a
out["part_a_n_cells"] = len(part_a)
out["part_a_n_bad_zgt3p5"] = n_bad_a
print(f"\n{n_bad_a}/{len(part_a)} cells with |z|>3.5\n")

# ---- Part B: exact best-response / equilibrium check ---------------------------------
v_min = 0.01
x_true = 1.0
n_mc_b = 800_000

part_b = []
for N in [2, 3, 5, 10]:
    for alpha in [0.5, 2.0, 10.0]:
        m = lib.spsb_bid_multiplier(N, alpha)
        # exact posterior of V given X_1=x_true: Pareto(max(v_min,x_true), alpha+1)
        beta_post = alpha + 1
        z_post = max(v_min, x_true)
        # Pareto(scale=z_post, shape=beta_post): draw via inverse-CDF
        U_v = rng.random(n_mc_b)
        V_draws = z_post * U_v ** (-1.0 / beta_post)
        if N >= 2:
            U_y = rng.random(n_mc_b)
            Ymax = V_draws * U_y ** (1.0 / (N - 1))  # max of N-1 iid U(0,1), scaled by V
        else:
            Ymax = np.zeros(n_mc_b)

        # sweep deviation x' (bid as if signal were x'); win iff Ymax < x'. Same
        # (V_draws, Ymax) common random numbers reused for every x' -> a proper paired
        # (common-random-number) test of whether any deviation beats truthful bidding.
        x_grid = x_true * np.array([0.5, 0.7, 0.85, 0.93, 0.97, 1.00, 1.03, 1.07, 1.15, 1.30, 1.5])
        payoff_truth = np.where(Ymax < x_true, V_draws - m * Ymax, 0.0)
        eu = []
        best_z_vs_truth = 0.0
        best_xp_for_z = x_true
        for xp in x_grid:
            payoff_xp = np.where(Ymax < xp, V_draws - m * Ymax, 0.0)
            eu.append(payoff_xp.mean())
            if abs(xp - x_true) > 1e-9:
                diff = payoff_xp - payoff_truth  # paired: common random numbers
                d_mean = diff.mean()
                d_se = diff.std(ddof=1) / np.sqrt(len(diff))
                z_vs_truth = d_mean / d_se if d_se > 0 else 0.0
                if z_vs_truth > best_z_vs_truth:
                    best_z_vs_truth = z_vs_truth
                    best_xp_for_z = xp
        eu = np.array(eu)
        argmax_idx = int(np.argmax(eu))
        argmax_x = float(x_grid[argmax_idx])
        eu_at_truth = float(payoff_truth.mean())
        eu_max = float(eu[argmax_idx])
        rel_gap = (eu_max - eu_at_truth) / abs(eu_at_truth) if eu_at_truth != 0 else np.nan
        part_b.append(dict(N=N, alpha=alpha, m=m, x_grid=x_grid.tolist(), eu=eu.tolist(),
                            argmax_x=argmax_x, eu_at_truth=eu_at_truth, eu_max=eu_max,
                            rel_gap=float(rel_gap),
                            best_paired_z_of_any_deviation_beating_truth=float(best_z_vs_truth),
                            xp_achieving_that_z=float(best_xp_for_z)))
        print(f"N={N:>2} alpha={alpha:>5.1f}  m={m:.4f}  argmax x'={argmax_x:.3f} "
              f"(true x=1.000)  rel_gap={rel_gap:.4%}  "
              f"best paired z (any deviation beats truth)={best_z_vs_truth:+.2f} at x'={best_xp_for_z:.2f}")

out["part_b_best_response_check"] = part_b
worst_z = max(r["best_paired_z_of_any_deviation_beating_truth"] for r in part_b)
out["part_b_worst_paired_z_any_deviation_beats_truth"] = float(worst_z)
print(f"\nworst paired z (best deviation vs truthful bid, any cell): {worst_z:+.2f} "
      f"-- should NOT be significantly positive (>~3) in any cell if b(x)=v(x,x) is "
      f"really a best response to itself")

with open(OUT, "w") as f:
    json.dump(out, f, indent=2)
print(f"\nwrote {OUT}")
