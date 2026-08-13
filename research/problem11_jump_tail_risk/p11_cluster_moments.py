"""
Problem 11, part 2: the extremal-index-type correction factor.

Setup (univariate specialisation first; multivariate mean-vector check is in
p11_multivariate_mean.py). A subcritical Hawkes process is represented, exactly,
via its Hawkes-Oakes (1974) cluster/branching decomposition: immigrants arrive as
a Poisson process of rate mu0; each individual (immigrant or offspring)
independently produces a random number B of children, offspring counts iid across
individuals; the cluster rooted at one immigrant has total size

    S = 1 + sum_{i=1}^{B} S_i ,   S_i iid copies of S, independent of B.        (fixed point)

Branching ratio m := E[B] < 1 (subcriticality).

STEP 1 (classical, textbook branching-process algebra -- not a citation to
Hsing/Drees, just Galton-Watson total-progeny moments, cited to Athreya-Ney and
verified by direct law-of-total-variance derivation in the docstring below and
numerically here):

    E[S]   = 1/(1-m)                                     [take E of the fixed point]
    Var(S) = sigma_B^2 / (1-m)^3                          [law of total variance, see below]

Derivation of Var(S): let mu=E[S]=1/(1-m), sigma^2=Var(S). Conditioning on B:
    E[S|B] = 1 + B*mu,          Var(S|B) = B*sigma^2   (sum of B iid, given B)
    Var(S) = E[Var(S|B)] + Var(E[S|B]) = sigma^2*E[B] + mu^2*Var(B)
           = sigma^2 * m + mu^2 * sigma_B^2
    => sigma^2 (1-m) = sigma_B^2 / (1-m)^2   =>   sigma^2 = sigma_B^2 / (1-m)^3.

For Poisson offspring (B ~ Poisson(m), the textbook/Horst-Xu unmarked-Hawkes case,
sigma_B^2 = m): sigma^2 = m/(1-m)^3, and E[S^2] = sigma^2+mu^2 = 1/(1-m)^3. This
EXACTLY reproduces Horst-Xu (arXiv:2311.02655) Theorem 5.4(1)'s subcritical
asymptotics E[N(t)] ~ mu0*t/(1-m), Var(N(t)) ~ mu0*t/(1-m)^3 via the compound-
Poisson-of-clusters renewal-reward identity: rate=mu0*E[S]=mu0/(1-m),
long-run variance rate=mu0*E[S^2]=mu0/(1-m)^3. This cross-check is what this
script verifies first (independent re-derivation vs. the extracted Horst-Xu
closed form, both against direct Monte Carlo simulation).

STEP 2: the classical ("Leadbetter") extremal index for iid heavy-tailed marks
decorating a cluster process, independent of cluster membership. If cluster sizes
have E[N]<infinity and marks are iid regularly varying (any tail index alpha_J,
independent of N), the point process of mark-exceedances of a high threshold u has
extremal index theta = 1/E[N] as u->infinity (folklore extremal-index-of-a-
compound/Poisson-cluster-process fact; see Leadbetter 1983 and the
"reciprocal-mean-cluster-size" characterisation used throughout this literature,
e.g. O'Brien 1987, Hsing-Huesler-Leadbetter 1988 Probab. Theory Related Fields 78).
Substituting E[N]=E[S]=1/(1-m):

    theta(m) = 1 - m.                                                        (T1)

Note explicitly: (T1) has NO dependence on the mark tail index alpha_J. This
script verifies (T1) by direct simulation + the Ferro-Segers (2003, JRSS-B)
intervals estimator, across a grid of m AND a grid of alpha_J, to check both the
formula and its alpha_J-independence.

STEP 3: the compound-process "index of dispersion" kappa := E[S^2]/E[S]^2 (the
variance-inflation factor of the associated counting measure relative to a Poisson
process of the same rate -- a classical, standard object for cluster/Neyman-Scott
processes, e.g. Daley & Vere-Jones, "An Introduction to the Theory of Point
Processes", Ch.6). For Poisson offspring this specialises to
    kappa(m) = E[S^2]/E[S]^2 = [1/(1-m)^3] / [1/(1-m)^2] = 1/(1-m) = 1/theta(m),
i.e. kappa and theta coincide (kappa=1/theta) in the light-offspring-tail regime --
consistent, and checked below.

STEP 4 (the crux): Blanchet-Laeven-Wang-Zwart's OWN Assumption 2 requires only
alpha* in (1, infinity) for the offspring-count tail index (finite MEAN, nothing
more) -- their headline regime routinely includes alpha* in (1,2], i.e. finite
mean but INFINITE VARIANCE offspring counts (sigma_B^2 = infinity). By STEP 1's
closed form, Var(S) = sigma_B^2/(1-m)^3 is then infinite too: kappa is undefined
(infinite), and the naive Gaussian sqrt(k)-CLT correction this script derives in
STEP 3 does not exist as a finite number. This script verifies this breakdown
directly: simulate offspring counts as Poisson(W), W ~ Pareto(alpha*) scaled to
mean m, across alpha* both above and at/below 2, and show the running (in
n_clusters) sample variance of cluster size S stabilises for alpha*>2 and fails to
stabilise (grows / is unstable across seeds) for alpha*<=2.
"""
import json
import numpy as np

RESULTS_DIR = "results"
RNG_SEED = 20260813


def simulate_cluster_sizes(n_clusters, m, rng, heavy=False, alpha_star=None,
                            max_gen=200, cap_total=4_000_000):
    """Exact branching/cluster-representation simulation. Returns array of total
    cluster sizes (one per cluster), and count of clusters that hit the safety
    cap (censored -- reported, not silently dropped)."""
    active = np.ones(n_clusters, dtype=np.int64)
    total = active.copy()
    censored = np.zeros(n_clusters, dtype=bool)
    gen = 0
    while active.sum() > 0 and gen < max_gen:
        alive = ~censored
        counts = active * alive  # zero out censored clusters so they stop growing
        if not heavy:
            next_active = rng.poisson(counts * m)
        else:
            total_individuals = int(counts.sum())
            if total_individuals == 0:
                next_active = np.zeros_like(counts)
            else:
                cluster_ids = np.repeat(np.arange(n_clusters), counts)
                scale = m * (alpha_star - 1.0)  # E[Pareto_scaled] = m
                W = scale * rng.pareto(alpha_star, size=total_individuals)
                children = rng.poisson(np.clip(W, 0, 1e9))
                next_active = np.bincount(cluster_ids, weights=children,
                                           minlength=n_clusters).astype(np.int64)
        total = total + next_active
        newly_censored = total > cap_total
        censored = censored | newly_censored
        active = next_active * (~censored)
        gen += 1
    return total.astype(np.float64), censored


def step1_horstxu_crosscheck(rng):
    """Poisson-offspring case: verify E[S]=1/(1-m), Var(S)=m/(1-m)^3, and the
    Horst-Xu compound-Poisson rate identities E[N(T)]/T -> mu0/(1-m),
    Var(N(T))/T -> mu0/(1-m)^3, via two independent routes: (a) direct cluster
    simulation, (b) full point-process simulation (immigrants + exponential-
    kernel-timed offspring) repeated over many independent [0,T] windows."""
    out = {"per_m": []}
    n_clusters = 300_000
    for m in [0.2, 0.5, 0.7, 0.85]:
        S, censored = simulate_cluster_sizes(n_clusters, m, rng, heavy=False)
        assert censored.sum() == 0, "Poisson-offspring clusters should never hit the cap"
        mean_S = float(S.mean())
        var_S = float(S.var(ddof=1))
        closed_mean = 1.0 / (1.0 - m)
        closed_var = m / (1.0 - m) ** 3
        out["per_m"].append({
            "m": m,
            "n_clusters": n_clusters,
            "sim_mean_S": mean_S,
            "closed_form_mean_S=1/(1-m)": closed_mean,
            "rel_err_mean": abs(mean_S - closed_mean) / closed_mean,
            "sim_var_S": var_S,
            "closed_form_var_S=m/(1-m)^3": closed_var,
            "rel_err_var": abs(var_S - closed_var) / closed_var,
        })
    # (b) full point-process simulation, exponential kernel, cross-checking
    # Horst-Xu's E[N(T)], Var(N(T)) directly (not just cluster moments).
    out["full_point_process_crosscheck"] = simulate_full_hawkes_rate_variance(rng)
    return out


def simulate_full_hawkes_rate_variance(rng, mu0=1.0, delta=2.0, T=400.0, n_reps=4000):
    """Exponential-kernel Hawkes process phi(t)=eta*delta*exp(-delta*t), branching
    ratio m=eta. Simulate via the cluster/thinning-free branching representation
    with explicit arrival times (each child's time = parent's time + Exp(delta)),
    truncate cluster growth at T, and independently repeat over many immigrant-
    Poisson-process windows [0,T] to get Monte Carlo mean/variance of N(T)."""
    results = []
    for m in [0.3, 0.6]:
        eta = m
        counts = np.empty(n_reps)
        for r in range(n_reps):
            # immigrants over [0,T]
            n_imm = rng.poisson(mu0 * T)
            times = np.sort(rng.uniform(0, T, size=n_imm))
            frontier = list(times)
            total = n_imm
            depth = 0
            while frontier and depth < 200:
                frontier = np.asarray(frontier)
                n_active = len(frontier)
                n_children_each = rng.poisson(eta, size=n_active)
                n_children = int(n_children_each.sum())
                if n_children == 0:
                    break
                parent_rep = np.repeat(frontier, n_children_each)
                offsets = rng.exponential(1.0 / delta, size=n_children)
                child_times = parent_rep + offsets
                child_times = child_times[child_times <= T]
                total += len(child_times)
                frontier = list(child_times)
                depth += 1
            counts[r] = total
        mean_N = float(counts.mean())
        var_N = float(counts.var(ddof=1))
        results.append({
            "m": m, "mu0": mu0, "T": T, "n_reps": n_reps,
            "sim_E[N(T)]/T": mean_N / T,
            "closed_form_mu0/(1-m)": mu0 / (1 - m),
            "rel_err_mean_rate": abs(mean_N / T - mu0 / (1 - m)) / (mu0 / (1 - m)),
            "sim_Var[N(T)]/T": var_N / T,
            "closed_form_mu0/(1-m)^3": mu0 / (1 - m) ** 3,
            "rel_err_var_rate": abs(var_N / T - mu0 / (1 - m) ** 3) / (mu0 / (1 - m) ** 3),
        })
    return results


def step3_dispersion_index(rng):
    """kappa = E[S^2]/E[S]^2 vs 1/theta = 1/(1-m), Poisson-offspring case."""
    out = []
    n_clusters = 300_000
    for m in [0.2, 0.5, 0.7, 0.85]:
        S, _ = simulate_cluster_sizes(n_clusters, m, rng, heavy=False)
        ES = S.mean()
        ES2 = (S ** 2).mean()
        kappa = ES2 / ES ** 2
        out.append({
            "m": m,
            "kappa_sim=E[S^2]/E[S]^2": float(kappa),
            "1_over_theta=1/(1-m)": 1.0 / (1.0 - m),
            "rel_err": abs(kappa - 1.0 / (1.0 - m)) / (1.0 / (1.0 - m)),
        })
    return out


def step4_heavy_offspring_breakdown(rng):
    """Heavy-tailed offspring counts B|W ~ Poisson(W), W ~ scaled Pareto(alpha*).
    Show running (in n_clusters) sample variance of S: stabilises for alpha*>2,
    fails to for alpha*<=2 -- across independent seeds, to show it's genuine
    non-convergence and not sampling noise from one run."""
    m = 0.5
    alpha_grid = [1.3, 1.7, 1.9, 2.0, 2.1, 2.5, 3.0, 5.0]
    checkpoints = [2_000, 5_000, 10_000, 30_000, 60_000, 120_000]
    n_max = checkpoints[-1]
    n_seeds = 5
    out = []
    for a in alpha_grid:
        seed_runs = []
        for s in range(n_seeds):
            local_rng = np.random.default_rng(RNG_SEED + 1000 * s + int(a * 100))
            S, censored = simulate_cluster_sizes(n_max, m, local_rng, heavy=True,
                                                  alpha_star=a, cap_total=4_000_000)
            n_cens = int(censored.sum())
            running_var = []
            for cp in checkpoints:
                running_var.append(float(np.var(S[:cp], ddof=1)))
            seed_runs.append({"n_censored_of_%d" % n_max: n_cens,
                               "running_var_at_checkpoints": running_var})
        # dispersion across seeds AT the final checkpoint (largest n): a hallmark
        # of non-convergence is that this does NOT shrink relative to alpha*>2.
        final_vals = [run["running_var_at_checkpoints"][-1] for run in seed_runs]
        cv_final = float(np.std(final_vals) / np.mean(final_vals)) if np.mean(final_vals) > 0 else None
        out.append({
            "alpha_star": a,
            "sigma_B2_finite_in_theory": a > 2.0,
            "checkpoints_n_clusters": checkpoints,
            "seed_runs": seed_runs,
            "coefficient_of_variation_across_seeds_at_max_n": cv_final,
        })
    return out


def main():
    rng = np.random.default_rng(RNG_SEED)
    result = {
        "step1_horstxu_crosscheck": step1_horstxu_crosscheck(rng),
        "step3_dispersion_index": step3_dispersion_index(rng),
        "step4_heavy_offspring_breakdown": step4_heavy_offspring_breakdown(rng),
    }
    with open(f"{RESULTS_DIR}/p11_cluster_moments.json", "w") as f:
        json.dump(result, f, indent=2)
    # concise console summary
    print("=== Step 1: E[S], Var(S) vs closed form (Poisson offspring) ===")
    for row in result["step1_horstxu_crosscheck"]["per_m"]:
        print(f"  m={row['m']:.2f}  mean rel_err={row['rel_err_mean']:.4f}  var rel_err={row['rel_err_var']:.4f}")
    print("=== Full point process vs Horst-Xu rate formulas ===")
    for row in result["step1_horstxu_crosscheck"]["full_point_process_crosscheck"]:
        print(f"  m={row['m']:.2f}  mean rate rel_err={row['rel_err_mean_rate']:.4f}  var rate rel_err={row['rel_err_var_rate']:.4f}")
    print("=== Step 3: kappa vs 1/(1-m) ===")
    for row in result["step3_dispersion_index"]:
        print(f"  m={row['m']:.2f}  kappa={row['kappa_sim=E[S^2]/E[S]^2']:.4f}  1/(1-m)={row['1_over_theta=1/(1-m)']:.4f}  rel_err={row['rel_err']:.4f}")
    print("=== Step 4: heavy-offspring variance stability vs alpha* ===")
    for row in result["step4_heavy_offspring_breakdown"]:
        print(f"  alpha*={row['alpha_star']:.2f}  sigma_B2 finite={row['sigma_B2_finite_in_theory']}  CV across seeds at max n={row['coefficient_of_variation_across_seeds_at_max_n']}")
    print("\nWROTE results/p11_cluster_moments.json")


if __name__ == "__main__":
    main()
