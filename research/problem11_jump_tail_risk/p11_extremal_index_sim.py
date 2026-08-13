"""
Problem 11, part 2c: direct empirical verification of theta(m) = 1 - m as the
extremal index of the MARK process of a subcritical Hawkes process with iid
heavy-tailed marks, AND of its claimed independence from the mark tail index
alpha_J -- simulate a full marked Hawkes process (exponential kernel, branching
ratio m), attach an iid Pareto(alpha_J) mark to every point (immigrant or
offspring), and estimate the extremal index of the resulting mark sequence with
the standard Ferro & Segers (2003, JRSS-B 65(3):545-556) "intervals estimator",
which uses only inter-exceedance times and needs no free tuning parameter beyond
the threshold.

Ferro-Segers estimator, given N exceedance times among n observations with
inter-exceedance-time gaps T_1,...,T_{N-1} (in units of point-index, i.e.
discrete positions in the arrival-ordered sequence) and threshold-crossing rate
p_hat = N/n -> 0:
    if max(T_i) <= 2:  theta_hat = min(1, 2*(sum T_i)^2 / ((N-1) sum T_i^2))
    else:               theta_hat = min(1, 2*(sum(T_i-1))^2 / ((N-1) sum((T_i-1)(T_i-2))))
This is cited and used exactly as published -- not re-derived.
"""
import json
import numpy as np

RESULTS_DIR = "results"


def simulate_marked_hawkes(m, delta, mu0, T, rng, max_gen=300):
    """Exponential-kernel Hawkes process (branching ratio m, decay delta), full
    point process realised via the cluster/branching representation with actual
    arrival times, over [0, T]. Returns sorted arrival times array."""
    n_imm = rng.poisson(mu0 * T)
    frontier = np.sort(rng.uniform(0, T, size=n_imm))
    all_times = [frontier]
    gen = 0
    while len(frontier) > 0 and gen < max_gen:
        n_active = len(frontier)
        n_children_each = rng.poisson(m, size=n_active)
        n_children = int(n_children_each.sum())
        if n_children == 0:
            break
        parent_rep = np.repeat(frontier, n_children_each)
        offsets = rng.exponential(1.0 / delta, size=n_children)
        child_times = parent_rep + offsets
        child_times = child_times[child_times <= T]
        all_times.append(child_times)
        frontier = child_times
        gen += 1
    times = np.concatenate(all_times)
    times.sort()
    return times


def ferro_segers_theta(exceedance_positions, N_total):
    """exceedance_positions: sorted integer indices (arrival order) where the mark
    exceeded the threshold. N_total unused here (kept for signature clarity)."""
    pos = np.asarray(exceedance_positions)
    N = len(pos)
    if N < 3:
        return None
    Tg = np.diff(pos).astype(float)  # inter-exceedance gaps, N-1 of them
    if np.max(Tg) <= 2:
        num = 2.0 * (np.sum(Tg)) ** 2
        den = (N - 1) * np.sum(Tg ** 2)
    else:
        Tm1 = Tg - 1.0
        num = 2.0 * (np.sum(Tm1)) ** 2
        den = (N - 1) * np.sum(Tm1 * (Tg - 2.0))
    if den <= 0:
        return None
    return float(min(1.0, num / den))


def run_case(m, alpha_J, rng, mu0=0.08, delta=5.0, T=60000.0, quantile=0.995):
    # mu0 << delta: clusters are well-separated bursts (mean inter-immigrant gap
    # 1/mu0=12.5 vs. mean inter-offspring gap 1/delta=0.2), so "arrival order" and
    # "cluster membership" are (almost always) aligned -- the regime the classical
    # at-most-one-exceedance-per-cluster argument for theta=1/E[cluster size]
    # actually describes. With heavy interleaving (mu0 comparable to delta) this
    # breaks down: see the note for the failed first attempt at mu0=2,delta=3.
    times = simulate_marked_hawkes(m, delta, mu0, T, rng)
    n = len(times)
    marks = rng.pareto(alpha_J, size=n) + 1.0  # standard Pareto-I-like tail, iid, independent of cluster structure
    u = np.quantile(marks, quantile)
    exceed_idx = np.where(marks > u)[0]
    theta_hat = ferro_segers_theta(exceed_idx, n)
    return {
        "m": m, "alpha_J": alpha_J, "n_points": int(n), "n_exceedances": int(len(exceed_idx)),
        "threshold_quantile": quantile,
        "theta_hat_ferro_segers": theta_hat,
        "closed_form_theta=1-m": 1.0 - m,
    }


def main():
    rng = np.random.default_rng(20260813)
    results = []
    # (a) vary m at fixed alpha_J: does theta_hat track 1-m?
    for m in [0.2, 0.4, 0.6, 0.8]:
        for alpha_J in [2.5]:
            for rep in range(3):
                results.append({"group": "vary_m", "rep": rep, **run_case(m, alpha_J, rng)})
    # (b) vary alpha_J at fixed m: does theta_hat stay ~constant (independent of alpha_J)?
    for alpha_J in [1.2, 1.8, 2.5, 4.0, 8.0]:
        for m in [0.5]:
            for rep in range(3):
                results.append({"group": "vary_alphaJ", "rep": rep, **run_case(m, alpha_J, rng)})

    # aggregate
    def agg(group):
        rows = [r for r in results if r["group"] == group]
        keys = sorted(set((r["m"], r["alpha_J"]) for r in rows))
        out = []
        for (m, aJ) in keys:
            vals = [r["theta_hat_ferro_segers"] for r in rows if r["m"] == m and r["alpha_J"] == aJ
                     and r["theta_hat_ferro_segers"] is not None]
            out.append({
                "m": m, "alpha_J": aJ,
                "theta_hat_mean_over_reps": float(np.mean(vals)) if vals else None,
                "theta_hat_std_over_reps": float(np.std(vals)) if vals else None,
                "closed_form_1_minus_m": 1.0 - m,
                "n_reps_used": len(vals),
            })
        return out

    summary = {
        "vary_m_at_fixed_alphaJ=2.5": agg("vary_m"),
        "vary_alphaJ_at_fixed_m=0.5": agg("vary_alphaJ"),
        "raw_runs": results,
    }
    with open(f"{RESULTS_DIR}/p11_extremal_index_sim.json", "w") as f:
        json.dump(summary, f, indent=2)

    print("=== theta_hat vs 1-m, alpha_J fixed at 2.5 ===")
    for row in summary["vary_m_at_fixed_alphaJ=2.5"]:
        print(f"  m={row['m']:.2f}  theta_hat={row['theta_hat_mean_over_reps']:.3f}+-{row['theta_hat_std_over_reps']:.3f}  1-m={row['closed_form_1_minus_m']:.3f}")
    print("=== theta_hat vs alpha_J, m fixed at 0.5 (checking alpha_J-independence) ===")
    for row in summary["vary_alphaJ_at_fixed_m=0.5"]:
        print(f"  alpha_J={row['alpha_J']:.2f}  theta_hat={row['theta_hat_mean_over_reps']:.3f}+-{row['theta_hat_std_over_reps']:.3f}  1-m={row['closed_form_1_minus_m']:.3f}")
    print("\nWROTE results/p11_extremal_index_sim.json")


if __name__ == "__main__":
    main()
