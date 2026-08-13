"""
Problem 11, part 2c REVISED. The first attempt (p11_extremal_index_sim.py) tested
iid marks fully INDEPENDENT of the Hawkes branching structure, and found
theta_hat ~= 1 regardless of m or alpha_J (see its printed output / JSON) --
i.e. it FALSIFIED the theta(m)=1-m claim derived by analogy in
p11_cluster_moments.py's docstring. On reflection this is correct and the
analogy was wrong: if marks are truly iid and independent of which point
belongs to which cluster, knowing one point's mark is large tells you nothing
about a DIFFERENT point's mark (independence), so the number of *simultaneous*
mark-exceedances within one cluster is asymptotically negligible (O(p(u)^2), not
O(p(u))) regardless of cluster size -- Hawkes self-excitation clusters the
TIMING of points, not (by itself) the SIZE of their marks. Verified, not
asserted: this script keeps that falsified model as a labelled control case.

This script now tests the mechanism the open problem is actually pointing at,
and the one Blanchet-Laeven-Wang-Zwart's own Remark 5 construction implies: mark
size and excitation/reproduction are COUPLED. A point with an unusually large
mark (jump size) triggers MORE children on average -- concretely, individual i
with mark J_i has offspring count ~ Poisson(m * J_i / E[J]), so the *unconditional*
mean offspring count is still m (subcriticality preserved), but conditionally on
a large mark, the offspring count is large too. This directly implements
Blanchet et al.'s Assumption-2 heavy-tailed-offspring mechanism with an EXPLICIT
identification alpha* = alpha_J (offspring-count tail index = mark tail index),
resolving the ambiguity flagged in the note between "Blanchet et al.'s offspring
tail index" and "the jump-mark tail index" the survey's open-problem phrasing
asks about: in this natural size-linked model they are the SAME parameter.
"""
import json
import numpy as np

RESULTS_DIR = "results"


def simulate_size_linked_hawkes(m, delta, mu0, T, alpha_J, rng, max_gen=300,
                                 cap_children_per_gen=2_000_000):
    """Exponential-kernel Hawkes process where offspring count of a point with
    mark J is Poisson(m * J / E[J]), J ~ Pareto(alpha_J) (shifted, support
    [1,infty), E[J]=alpha_J/(alpha_J-1))."""
    EJ = alpha_J / (alpha_J - 1.0)
    n_imm = rng.poisson(mu0 * T)
    frontier_t = np.sort(rng.uniform(0, T, size=n_imm))
    frontier_mark = rng.pareto(alpha_J, size=n_imm) + 1.0
    all_t = [frontier_t]
    all_mark = [frontier_mark]
    gen = 0
    while len(frontier_t) > 0 and gen < max_gen:
        rate = m * frontier_mark / EJ
        n_children_each = rng.poisson(np.clip(rate, 0, 1e6))
        n_children = int(n_children_each.sum())
        if n_children == 0 or n_children > cap_children_per_gen:
            break
        parent_rep_t = np.repeat(frontier_t, n_children_each)
        offsets = rng.exponential(1.0 / delta, size=n_children)
        child_t = parent_rep_t + offsets
        keep = child_t <= T
        child_t = child_t[keep]
        child_mark = (rng.pareto(alpha_J, size=n_children) + 1.0)[keep]
        all_t.append(child_t)
        all_mark.append(child_mark)
        frontier_t, frontier_mark = child_t, child_mark
        gen += 1
    times = np.concatenate(all_t)
    marks = np.concatenate(all_mark)
    order = np.argsort(times)
    return times[order], marks[order]


def ferro_segers_theta(exceedance_positions):
    pos = np.asarray(exceedance_positions)
    N = len(pos)
    if N < 5:
        return None
    Tg = np.diff(pos).astype(float)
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
    times, marks = simulate_size_linked_hawkes(m, delta, mu0, T, alpha_J, rng)
    n = len(times)
    u = np.quantile(marks, quantile)
    exceed_idx = np.where(marks > u)[0]
    theta_hat = ferro_segers_theta(exceed_idx)
    return {
        "m": m, "alpha_J": alpha_J, "n_points": int(n), "n_exceedances": int(len(exceed_idx)),
        "theta_hat_ferro_segers": theta_hat,
        "naive_iid_mark_prediction_theta=1": 1.0,
    }


def main():
    rng = np.random.default_rng(20260813)
    results = []
    for m in [0.2, 0.4, 0.6, 0.8]:
        for alpha_J in [3.0]:
            for rep in range(4):
                results.append({"group": "vary_m_alphaJ=3.0", "rep": rep, **run_case(m, alpha_J, rng)})
    for alpha_J in [1.5, 2.0, 2.5, 3.0, 5.0, 10.0]:
        for m in [0.5]:
            for rep in range(4):
                results.append({"group": "vary_alphaJ_m=0.5", "rep": rep, **run_case(m, alpha_J, rng)})

    def agg(group):
        rows = [r for r in results if r["group"] == group]
        keys = sorted(set((r["m"], r["alpha_J"]) for r in rows))
        out = []
        for (m, aJ) in keys:
            vals = [r["theta_hat_ferro_segers"] for r in rows if r["m"] == m and r["alpha_J"] == aJ
                     and r["theta_hat_ferro_segers"] is not None]
            nexc = [r["n_exceedances"] for r in rows if r["m"] == m and r["alpha_J"] == aJ]
            out.append({
                "m": m, "alpha_J": aJ,
                "theta_hat_mean_over_reps": float(np.mean(vals)) if vals else None,
                "theta_hat_std_over_reps": float(np.std(vals)) if vals else None,
                "mean_n_exceedances": float(np.mean(nexc)),
                "n_reps_used": len(vals),
            })
        return out

    summary = {
        "vary_m_at_fixed_alphaJ=3.0": agg("vary_m_alphaJ=3.0"),
        "vary_alphaJ_at_fixed_m=0.5": agg("vary_alphaJ_m=0.5"),
        "raw_runs": results,
        "control_note": (
            "The first, iid-mark model (p11_extremal_index_sim.py / "
            "results/p11_extremal_index_sim.json) is kept as a labelled control: "
            "it gave theta_hat ~ 1 for every (m, alpha_J), falsifying the naive "
            "theta=1-m analogy. This script's size-linked model is the one that "
            "actually implements a mark-excitation coupling."
        ),
    }
    with open(f"{RESULTS_DIR}/p11_extremal_index_sim2.json", "w") as f:
        json.dump(summary, f, indent=2)

    print("=== SIZE-LINKED model: theta_hat vs m, alpha_J=3.0 fixed ===")
    for row in summary["vary_m_at_fixed_alphaJ=3.0"]:
        print(f"  m={row['m']:.2f}  theta_hat={row['theta_hat_mean_over_reps']}+-{row['theta_hat_std_over_reps']}  n_exc~{row['mean_n_exceedances']:.0f}")
    print("=== SIZE-LINKED model: theta_hat vs alpha_J, m=0.5 fixed ===")
    for row in summary["vary_alphaJ_at_fixed_m=0.5"]:
        print(f"  alpha_J={row['alpha_J']:.2f}  theta_hat={row['theta_hat_mean_over_reps']}+-{row['theta_hat_std_over_reps']}  n_exc~{row['mean_n_exceedances']:.0f}")
    print("\nWROTE results/p11_extremal_index_sim2.json")


if __name__ == "__main__":
    main()
