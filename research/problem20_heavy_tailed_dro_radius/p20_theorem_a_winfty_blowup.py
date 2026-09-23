"""
Problem 20 -- Theorem A numeric illustration.

Claim being illustrated (proved analytically in the note, not by this script):
for ANY reference distribution P with unbounded support, W_infty(P_hat_K, P) = +infinity
almost surely, for every K and every realized calibration sample -- not "large", not
"hard to bound", but exactly infinite, deterministically, because

    W_infty(P1,P2) = sup_{u in (0,1)} |q_u(P1) - q_u(P2)|             (paper's eq. 23)

and for the empirical measure P_hat_K (K atoms), q_u(P_hat_K) is capped at the sample max
X_(K) for every u < 1, while q_u(P) -> +infinity as u -> 1 whenever P has unbounded support
(light- or heavy-tailed, the distinction in the paper's own Definition 4.9 plays no role here).

This script does not "test" that claim probabilistically (it is a deterministic fact, not
a high-probability one) -- it exhibits the mechanism concretely: for one fixed calibration
sample from each of a light-tailed (Normal) and a heavy-tailed (two-sided Pareto) reference,
it shows the true quantile q_u(P) diverging while the empirical quantile stays pinned at the
sample max, at a sequence of quantile levels u -> 1, confirming sup_u |gap(u)| is unbounded
(not merely large at the levels evaluated).
"""
import json
import numpy as np
from scipy import stats

rng = np.random.default_rng(20260923)

RESULTS_PATH = "results/p20_theorem_a_winfty_blowup.json"

K = 1000
# right-tail exceedance probabilities 1-u, going deep into levels no finite recalibration
# would ever reach -- chosen purely to make the mechanism visually unmistakable, not because
# any of these levels is itself decision-relevant.
ONE_MINUS_U = np.array([1e-3, 1e-6, 1e-9, 1e-15, 1e-30, 1e-100, 1e-300])


def two_sided_pareto_isf(p, alpha, x_m):
    """Right-tail inverse-survival for X = S*Y, S=+-1 w.p. 1/2, Y~Pareto(alpha,x_m).
    For small p (right tail, p<0.5 always here): P(X>t)=0.5*(x_m/t)^alpha for t>=x_m,
    so t = x_m*(2p)^(-1/alpha)."""
    return x_m * (2.0 * p) ** (-1.0 / alpha)


def run_case(name, sampler, true_isf):
    x = sampler(K)
    x_max = float(np.max(x))
    rows = []
    for p in ONE_MINUS_U:
        u = 1.0 - p
        q_true = float(true_isf(p))
        q_hat = x_max  # empirical (1-p)-quantile is pinned at the sample max for any u<1
        rows.append({
            "one_minus_u": float(p),
            "q_true": q_true,
            "q_hat_capped_at_sample_max": q_hat,
            "gap": q_true - q_hat,
        })
    # confirm monotone, unbounded growth of the gap as u -> 1
    gaps = [r["gap"] for r in rows]
    monotone_increasing = all(gaps[i] < gaps[i + 1] for i in range(len(gaps) - 1))
    return {
        "name": name,
        "K": K,
        "sample_max": x_max,
        "rows": rows,
        "gap_monotone_increasing_as_u_to_1": bool(monotone_increasing),
        "gap_at_loosest_level": gaps[0],
        "gap_at_tightest_level": gaps[-1],
        "gap_ratio_tightest_over_loosest": gaps[-1] / gaps[0] if gaps[0] != 0 else None,
    }


def main():
    out = {}

    # Case 1: light-tailed, unbounded -- standard Normal (Definition 4.9's own "light-tailed"
    # example; note it is still UNBOUNDED, so Lemma 4.6's compact-support hypothesis already
    # fails here, before heavy tails even enter the picture).
    out["normal_light_tailed_unbounded"] = run_case(
        "Normal(0,1)",
        lambda k: rng.standard_normal(k),
        lambda p: float(stats.norm.isf(p)),
    )

    # Case 2: heavy-tailed, unbounded -- two-sided Pareto(alpha=2.5, x_m=1).
    alpha, x_m = 2.5, 1.0
    out["two_sided_pareto_heavy_tailed_unbounded"] = run_case(
        f"TwoSidedPareto(alpha={alpha},x_m={x_m})",
        lambda k: rng.choice([-1.0, 1.0], size=k) * (
            (rng.pareto(alpha, size=k) + 1.0) * x_m
        ),
        lambda p: two_sided_pareto_isf(p, alpha, x_m),
    )

    out["interpretation"] = (
        "In both cases the true quantile diverges while the empirical quantile is pinned at "
        "the (finite) sample max for every quantile level below 1 -- the gap grows without "
        "bound as u -> 1, for a LIGHT-tailed unbounded reference exactly as for a HEAVY-tailed "
        "one. Since W_infty is the SUP of this gap over all u in (0,1), W_infty(P_hat_K,P) is "
        "not merely 'large' at these levels -- it is +infinity exactly, for this or any other "
        "finite sample, whenever P has unbounded support. Tail weight (Definition 4.9's light "
        "vs heavy distinction) is irrelevant to this specific fact."
    )

    with open(RESULTS_PATH, "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2)[:2000])
    print(f"\nWrote {RESULTS_PATH}")


if __name__ == "__main__":
    main()
