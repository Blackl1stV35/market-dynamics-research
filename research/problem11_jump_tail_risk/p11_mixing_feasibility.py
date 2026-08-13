"""
Problem 11, part 1: does the mixing rate Boly-Cheysson-Nguyen (arXiv:2311.11730,
Theorem 3.1) actually prove for a subcritical multivariate Hawkes process satisfy the
rate condition that Hsing (1991) / Drees (2000) -type Hill-estimator CLTs under
mixing require?

Boly-Cheysson-Nguyen Theorem 3.1 (as extracted, verified against the full text):
    alpha_N(tau) = O(tau^{-gamma})   for every 0 < gamma < beta,
where beta > 0 is the order such that the reproduction kernels have a finite
(1+beta)-moment: sup_{i,j} int t^{1+beta} h_ij(t) dt < infinity.
This is POLYNOMIAL decay, not geometric -- confirmed by full-text search (no
"mixing"/"geometric" exponential-rate corollary anywhere in that paper). The
survey text (market_dynamics_survey_area9.md section 1.4 item 1) calls this
"geometrically beta-mixing", which this script's companion note flags as an
overstatement of what is actually proven.

The rate condition that Hill/POT CLTs under strong/beta mixing need is, in every
treatment we found (the "big-block/small-block" construction used from Hsing 1991
through Drees 2000/2002 and its descendants, e.g. Drees & Rootzen 2010, and the
arXiv:1804.10948 paper's own Assumption 2.1(A2), which we did manage to download
and read -- see notes for the exact quoted fragment), of the following shape:
there must exist an intermediate block-length sequence r_n -> infinity, with
r_n = o(k_n) (k_n = the effective number of upper order statistics / exceedances,
k_n = n * P(|X| > u_n) -> infinity), such that

    k_n * beta(r_n)  ->  0                                              (*)

(the exact normalizing constant in front of beta(.) varies across papers/editions
by factors like n/k_n vs k_n itself, but the qualitative content is identical:
the mixing coefficient evaluated at the block length must vanish faster than the
reciprocal of the number of blocks used to cover the k_n extremes).

This script checks, purely as algebra (then illustrates numerically), for which
polynomial decay exponents gamma a valid r_n exists, and maps the answer back onto
Boly-Cheysson-Nguyen's beta (which sets the ceiling on the attainable gamma), and
in turn onto the physical parameter that gates beta: the finite-moment order of
the Hawkes reproduction (temporal excitation) kernel.
"""
import json
import numpy as np

RESULTS_DIR = "results"


def feasibility_threshold():
    """
    Take r_n = k_n^theta for theta in (0,1) (the standard parametrization: r_n grows
    polynomially in k_n but slower than k_n itself, so r_n = o(k_n) is automatic for
    any theta<1). Condition (*) becomes

        k_n * beta(r_n) ~ k_n * r_n^{-gamma} = k_n * k_n^{-theta*gamma} = k_n^{1 - theta*gamma}.

    This -> 0 as k_n -> infinity iff theta*gamma > 1. Since theta ranges over (0,1),
    a feasible theta exists iff gamma > 1 (take any theta in (1/gamma, 1)); if
    gamma <= 1, 1/gamma >= 1 and no theta in (0,1) can clear the bar -- the
    big-block/small-block construction has no valid intermediate sequence, for ANY
    polynomial-in-k_n choice of r_n. (Faster-than-polynomial r_n, e.g. r_n = k_n /
    log k_n, does not rescue gamma<=1 either: k_n * (k_n/log k_n)^{-gamma} =
    k_n^{1-gamma} (log k_n)^{gamma}, which still diverges/does not vanish for
    gamma<1 and only borderline-fails to vanish at gamma=1, so gamma=1 exactly
    remains infeasible up to log factors and gamma<1 is infeasible outright.)
    """
    gammas = [0.1, 0.3, 0.5, 0.8, 1.0, 1.01, 1.2, 1.5, 2.0, 3.0, 5.0, 10.0]
    rows = []
    for g in gammas:
        feasible = g > 1.0
        theta_lo = 1.0 / g if g > 0 else np.inf
        theta_range = [theta_lo, 1.0] if feasible else None
        rows.append({
            "gamma": g,
            "feasible": bool(feasible),
            "theta_lower_bound_1_over_gamma": theta_lo,
            "feasible_theta_range": theta_range,
        })
    return rows


def numeric_illustration():
    """
    Concrete finite-n illustration. For several gamma, and the two most common Hill-
    estimator order-statistic growth rules (k_n = n^0.5 and k_n = n^(2/3)), pick
    theta at the *midpoint* of the feasible range (or, if infeasible, at the value
    minimizing k_n^{1-theta*gamma} among theta in a fine grid on (0,1)) and evaluate
    k_n * r_n^{-gamma} across n = 10^3 .. 10^15 (log-spaced) to show convergence to
    0 (feasible gamma) vs. non-vanishing / growing behaviour (infeasible gamma).
    """
    ns = np.logspace(3, 15, 25)
    theta_grid = np.linspace(0.01, 0.99, 197)
    out = {}
    for k_rule, k_exp in [("k_n=n^0.5", 0.5), ("k_n=n^(2/3)", 2.0 / 3.0)]:
        kn = ns ** k_exp
        block = {}
        for g in [0.5, 0.8, 1.0, 1.5, 2.0, 5.0]:
            if g > 1.0:
                theta = 0.5 * (1.0 / g + 1.0)  # midpoint of feasible range
            else:
                # best achievable theta (still fails, but show the best case)
                theta = theta_grid[np.argmin([1 - t * g for t in theta_grid])]
            rn = kn ** theta
            val = kn ** (1.0 - theta * g)  # = kn * rn^{-g}
            monotone_decreasing = bool(np.all(np.diff(val) < 0))
            block[f"gamma={g}"] = {
                "theta_used": float(theta),
                "values_at_each_n": [float(v) for v in val],
                "monotone_decreasing_over_grid": monotone_decreasing,
                "vanishes_asymptotically": bool(theta * g > 1.0),  # analytic fact, not a numeric threshold
                "value_at_n=1e15": float(val[-1]),
                "value_at_n=1e3": float(val[0]),
            }
        out[k_rule] = block
    out["n_grid"] = [float(n) for n in ns]
    return out


def kernel_moment_ceiling():
    """
    Map gamma's ceiling (Boly-Cheysson-Nguyen's beta, the kernel's finite-moment
    order) onto concrete kernel shapes, including one already used elsewhere in
    THIS repo: problem 2's hyper-rough Hawkes kernel,
        phi(x) = alpha * (1+x)^{-(1+alpha)},
    read directly from research/p2_hawkes_hyperrough_sim.py (line 5 of that
    file for the functional form; lines ~249-253 for the exact alpha values
    the script's own main() runs: 0.30, 0.45 ("hyper-rough"), 0.70 ("rough
    control") -- not an invented grid).
    For phi(x) ~ C x^{-(1+alpha)} as x -> infinity, int x^p phi(x) dx < infinity
    iff p < alpha. Boly-Cheysson-Nguyen need p = 1+beta < alpha for some beta > 0,
    i.e. beta < alpha - 1. Since a valid beta > 0 additionally requires the rate
    condition (*) above (gamma up to but not including beta), the whole chain
    needs alpha - 1 > 1, i.e. alpha > 2, for the mixing rate to have a chance of
    satisfying the Hsing/Drees rate condition through this specific route.
    """
    alphas = [0.1, 0.2, 0.3, 0.5, 0.9, 1.0, 1.5, 2.0, 2.001, 2.5, 3.0, 5.0]
    rows = []
    for a in alphas:
        beta_ceiling = a - 1.0  # sup beta with finite (1+beta)-moment (open, strict)
        # Boly-Cheysson-Nguyen deliver gamma < beta_ceiling (any gamma below it).
        # Rate condition (*) needs gamma > 1 achievable, i.e. beta_ceiling > 1.
        rate_condition_satisfiable = beta_ceiling > 1.0
        rows.append({
            "kernel_tail_exponent_alpha": a,
            "kernel_moment_order_ceiling_beta": beta_ceiling,
            "boly_et_al_theorem_applies_at_all": bool(beta_ceiling > 0.0),
            "hsing_drees_rate_condition_satisfiable": bool(rate_condition_satisfiable),
        })
    # This repo's own kernel family, problem 2 (research/p2_hawkes_hyperrough_sim.py):
    # exact alpha values the script's own main() actually runs (line ~249-253):
    # 0.30, 0.45 labelled "hyper-rough", 0.70 labelled "rough control" (i.e. even
    # the non-hyper-rough control case is included here, not invented).
    p2_alphas = [
        (0.30, "hyper-rough alpha=0.30"),
        (0.45, "hyper-rough alpha=0.45"),
        (0.70, "rough control alpha=0.70"),
    ]
    p2_rows = []
    for a, label in p2_alphas:
        beta_ceiling = a - 1.0
        p2_rows.append({
            "problem2_alpha": a,
            "problem2_label": label,
            "kernel_moment_order_ceiling_beta": beta_ceiling,
            "boly_et_al_theorem_applies_at_all": bool(beta_ceiling > 0.0),
        })
    return {"generic_powerlaw_kernel_grid": rows, "this_repos_problem2_kernel_family": p2_rows}


def main():
    result = {
        "feasibility_threshold_table": feasibility_threshold(),
        "numeric_illustration": numeric_illustration(),
        "kernel_moment_ceiling": kernel_moment_ceiling(),
        "conclusion": (
            "The Hsing(1991)/Drees(2000)-type big-block/small-block rate condition "
            "for the polynomial mixing rate alpha_N(tau)=O(tau^{-gamma}) proven by "
            "Boly-Cheysson-Nguyen (2311.11730) Theorem 3.1 is satisfiable iff "
            "gamma>1, and Boly-Cheysson-Nguyen only deliver gamma up to (not "
            "including) beta, the reproduction kernel's finite-moment order. So the "
            "condition is satisfiable iff beta>1, i.e. iff the Hawkes excitation "
            "kernel has a finite moment of order strictly greater than 2. This "
            "fails outright (beta_ceiling <= 0, the Boly-Cheysson-Nguyen theorem "
            "does not even apply) for this repo's own problem-2 hyper-rough kernel "
            "family (alpha in (0,1/2], giving beta_ceiling = alpha-1 <= -0.5)."
        ),
    }
    with open(f"{RESULTS_DIR}/p11_mixing_feasibility.json", "w") as f:
        json.dump(result, f, indent=2)
    print(json.dumps({k: v for k, v in result.items() if k != "numeric_illustration"}, indent=2)[:3000])
    print("\nWROTE results/p11_mixing_feasibility.json")


if __name__ == "__main__":
    main()
