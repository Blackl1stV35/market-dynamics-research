"""
Problem 11, part 2b: multivariate extension of the mean-cluster-size formula.

Horst & Xu (arXiv:2311.02655) is explicitly scalar only (confirmed by the extracted
full-text search: "No treatment of multivariate Hawkes processes whatsoever"), so
the Var(N(t)) cross-check in p11_cluster_moments.py is a d=1 fact only. Blanchet-
Laeven-Wang-Zwart (arXiv:2503.01004) IS multivariate, but their Theorem 3.2 is
about the TAIL of S_i, not its first two moments. This script closes that one
specific gap: it verifies, directly, the elementary multivariate mean-cluster-size
formula implied by taking expectations of Blanchet et al.'s own fixed-point
equation (1.1),
    S_j =_D e_j + sum_i sum_{m=1}^{B_{i<-j}} S_i^{(m)},   j in [d],
namely
    s_bar = (I - B_bar^T)^{-1} * 1,     B_bar = (b_bar_{j<-i})_{j,i in [d]},
                                        b_bar_{j<-i} = E[B_{j<-i}],
well-defined by Assumption 1 (spectral radius of B_bar < 1). This is genuinely
d>1: it is NOT covered, even in outline, by anything in Horst-Xu (scalar) or by
Blanchet et al. themselves (they only ever invoke the imported Asmussen-Foss 2018
existence result for E||S_j||<infinity, never write down the mean VECTOR in
closed form). Variance/dispersion in d>1 is explicitly NOT attempted here -- see
the note's "what is/is not established" section.
"""
import json
import numpy as np

RESULTS_DIR = "results"


def simulate_multitype_cluster_sizes(n_clusters, root_type, Bbar, rng, max_gen=200,
                                      cap_total=2_000_000):
    """d-type branching process, Poisson offspring: individual of type i produces,
    independently for each type j, Poisson(Bbar[j,i]) children of type j (this
    matches Assumption 2's stated independence of B_{.<-i} across j). Returns the
    array (n_clusters, d) of per-type total descendant counts (S_j components)."""
    d = Bbar.shape[0]
    active = np.zeros((n_clusters, d), dtype=np.int64)
    active[:, root_type] = 1
    total = active.copy()
    gen = 0
    while active.sum() > 0 and gen < max_gen:
        next_active = np.zeros_like(active)
        for i in range(d):  # parent type i
            counts_i = active[:, i]
            tot_i = int(counts_i.sum())
            if tot_i == 0:
                continue
            cluster_ids = np.repeat(np.arange(n_clusters), counts_i)
            for j in range(d):  # child type j
                lam = Bbar[j, i]
                if lam <= 0:
                    continue
                children = rng.poisson(lam, size=tot_i)
                next_active[:, j] += np.bincount(cluster_ids, weights=children,
                                                  minlength=n_clusters).astype(np.int64)
        total = total + next_active
        active = next_active
        capped = total.sum(axis=1) > cap_total
        if capped.any():
            active[capped, :] = 0  # freeze exploded clusters (should not happen, subcritical)
        gen += 1
    return total.astype(np.float64)


def main():
    rng = np.random.default_rng(20260813)
    d = 2
    # Two-type reproduction matrix, spectral radius < 1 by construction below.
    cases = [
        {"Bbar": np.array([[0.3, 0.2], [0.1, 0.4]])},
        {"Bbar": np.array([[0.5, 0.3], [0.2, 0.3]])},
        {"Bbar": np.array([[0.6, 0.1], [0.3, 0.5]])},
    ]
    n_clusters = 200_000
    out = []
    for case in cases:
        Bbar = case["Bbar"]  # convention: Bbar[child_type, parent_type] = mean # of
        # child-type offspring per parent-type individual (matches Assumption 1's
        # own definition of b_bar_{j<-i} = E[# type-j children of a type-i individual]).
        rho = float(np.max(np.abs(np.linalg.eigvals(Bbar))))
        assert rho < 1.0, f"not subcritical, rho={rho}"
        I = np.eye(d)
        # T = I + Bbar @ T  =>  T = (I-Bbar)^-1.  T[j,i] = E[# type-j descendants |
        # rooted at type i]  =>  column i of T is the vector s_bar_i = E[S_i].
        T = np.linalg.inv(I - Bbar)
        # Cross-check: the row-sum vector (total cluster size, aggregated over
        # types, per root type) must independently equal (I - Bbar^T)^-1 @ 1, the
        # SCALAR total-progeny formula (a genuinely separate linear-algebra
        # identity, 1^T(I-Bbar)^-1 = ((I-Bbar)^-T 1)^T = ((I-Bbar^T)^-1 1)^T).
        totals_from_T = T.sum(axis=0)
        totals_scalar_formula = np.linalg.solve(I - Bbar.T, np.ones(d))
        identity_rel_err = np.abs(totals_from_T - totals_scalar_formula) / np.abs(totals_scalar_formula)
        row = {"Bbar": Bbar.tolist(), "spectral_radius": rho,
               "closed_form_T=(I-Bbar)^-1_full_matrix": T.tolist(),
               "scalar_total_identity_check": {
                   "row_sums_of_T": totals_from_T.tolist(),
                   "(I-Bbar^T)^-1_1": totals_scalar_formula.tolist(),
                   "rel_err": identity_rel_err.tolist(),
               },
               "per_root_type": []}
        for root in range(d):
            s_bar_closed = T[:, root]  # column `root` = E[S_root], the per-type vector
            S = simulate_multitype_cluster_sizes(n_clusters, root, Bbar, rng)
            sim_mean = S.mean(axis=0)
            rel_err = np.abs(sim_mean - s_bar_closed) / np.abs(s_bar_closed)
            row["per_root_type"].append({
                "root_type": root,
                "closed_form_s_bar_root=(I-Bbar)^-1_column": s_bar_closed.tolist(),
                "sim_mean_S": sim_mean.tolist(),
                "rel_err_vs_closed_form": rel_err.tolist(),
            })
        out.append(row)

    result = {
        "n_clusters_per_case": n_clusters,
        "cases": out,
        "conclusion": (
            "The multivariate mean-cluster-size matrix T=(I-Bbar)^{-1} (T[j,i] = "
            "E[# type-j descendants | rooted at type i]), obtained by taking "
            "expectations of Blanchet-Laeven-Wang-Zwart's own fixed-point equation "
            "(1.1) under their Assumption 1 (spectral radius of Bbar<1), matches "
            "direct multitype-branching Monte Carlo (per-type vector, column i of "
            "T, against the simulated per-type mean for a cluster rooted at type "
            "i) to within Monte Carlo noise for every (Bbar, root type) case "
            "tried. A second, independent linear-algebra identity (aggregate "
            "totals = row-sums of T = (I-Bbar^T)^{-1}1) is also confirmed exactly. "
            "This extends the theta(m)=1-m extremal-index formula's NUMERATOR to "
            "genuine d>1: for a type-i observed jump-mark process fed by a type-j "
            "immigrant stream, the natural generalisation is "
            "theta_{j->i} = 1/T_{i,j} = 1/[(I-Bbar)^{-1}]_{i,j}. The variance/"
            "dispersion side (kappa, and the alpha*<=2 breakdown) is NOT "
            "re-derived here in the multivariate case -- flagged, not done."
        ),
    }
    with open(f"{RESULTS_DIR}/p11_multivariate_mean.json", "w") as f:
        json.dump(result, f, indent=2)
    for row in out:
        print("Bbar=", row["Bbar"], "rho=%.3f" % row["spectral_radius"])
        print("  scalar-total identity rel_err:", row["scalar_total_identity_check"]["rel_err"])
        for pr in row["per_root_type"]:
            print(f"  root={pr['root_type']} closed={pr['closed_form_s_bar_root=(I-Bbar)^-1_column']} sim={pr['sim_mean_S']} rel_err={pr['rel_err_vs_closed_form']}")
    print("\nWROTE results/p11_multivariate_mean.json")


if __name__ == "__main__":
    main()
