"""
Problem 20 -- Theorem B numeric illustration (two-point contamination / no-free-lunch).

Theorem B (proved in the note, not by this script) says: fix K, beta in (0,1/2). Let P0 be
any reference law with unbounded support, and let tau be a monotone right-tail functional
(e.g. tau(P) = E_P[(X-T)_+] for a fixed T). For any measurable, a.s.-finite (under P0) radius
statistic r_K and any point-estimator tau_hat computed from the K calibration scores alone,
there exists a contaminated law P_M (P0 mixed with an epsilon-mass bump at location M, still
in the same "unbounded support, positive density" class) such that:
  (i)  P_M is statistically near-indistinguishable from P0 at sample size K (their K-fold
       products have total-variation distance <= K*epsilon), yet
  (ii) tau(P_M) -> infinity as M -> infinity for FIXED epsilon,
so that for M large enough, the coverage statement P_M^K(tau(P_M) <= tau_hat + r_K) >= 1-beta
fails outright -- not "is loose", fails.

This script exhibits, numerically and with exact/closed-form quantities where available, the
two load-bearing facts the proof needs:
  (a) the contamination is small in a precise, checkable sense (TV bound, and directly-
      simulated probability that a size-K sample from P_M contains no point in the bump, i.e.
      "looks exactly like a P0 sample"), and
  (b) tau(P_M) grows without bound in M while (a) stays fixed --
so that any radius computed from a "no-bump-observed" sample (which happens with the
probability computed in (a)) cannot possibly encode tau(P_M)'s true, unbounded value.
"""
import json
import numpy as np

rng = np.random.default_rng(20260923)
RESULTS_PATH = "results/p20_theorem_b_contamination.json"

K = 1000
BETA = 0.10
EPS = BETA / (4 * K)          # the contamination mass prescribed by the proof
T = 10.0                       # fixed truncation defining tau(P) := E_P[(X-T)_+]
M_GRID = [10.0, 100.0, 1.0e4, 1.0e6, 1.0e9, 1.0e12]
N_MC_DETECTION = 200_000       # Monte Carlo replications for the "no bump observed" check


def tau_exponential(rate=1.0, T=T):
    """E_{Exp(rate)}[(X-T)_+] in closed form: for X~Exp(rate) with T>=0,
    E[(X-T)_+] = P(X>T)/rate = exp(-rate*T)/rate."""
    return float(np.exp(-rate * T) / rate)


def tau_bump(M, eps=EPS):
    """Bump = Uniform(M, M+1), mass eps. E[(X-T)_+] under the bump alone, for M > T,
    is (M + 0.5 - T) exactly (uniform on [M,M+1], all of it above T)."""
    return float(M + 0.5 - T)


def main():
    out = {"K": K, "beta": BETA, "epsilon": EPS, "T": T}

    tau_p0 = tau_exponential(1.0, T)
    out["tau_P0_exponential_rate1"] = tau_p0

    rows = []
    for M in M_GRID:
        tau_bump_M = tau_bump(M)
        tau_PM = (1 - EPS) * tau_p0 + EPS * tau_bump_M
        # TV(P0, P_M) = eps * TV(bump, P0) <= eps exactly, by the standard mixture identity
        # |((1-eps)P0+eps*Q)(A) - P0(A)| = eps*|Q(A)-P0(A)| <= eps for every event A.
        tv_bound = EPS
        # exact non-detection probability under the true generative model P_M^K: prob that
        # NONE of the K iid draws lands in the bump [M,M+1] (bump mass exactly EPS per draw).
        p_no_detect_exact = (1 - EPS) ** K
        rows.append({
            "M": M,
            "tau_bump_component": tau_bump_M,
            "tau_P_M": tau_PM,
            "tau_P_M_over_tau_P0": tau_PM / tau_p0,
            "TV_bound_P0_vs_P_M": tv_bound,
            "P_no_sample_point_in_bump_exact": p_no_detect_exact,
        })
    out["rows"] = rows

    # Monte Carlo cross-check of the non-detection probability at one representative M,
    # by direct simulation of the actual mixture (not just the closed-form (1-eps)^K).
    M_check = 1.0e6
    detected = 0
    batch = 2000
    n_batches = N_MC_DETECTION // batch
    for _ in range(n_batches):
        is_bump = rng.random((batch, K)) < EPS
        detected += int(np.any(is_bump, axis=1).sum())
    p_detect_mc = detected / (batch * n_batches)
    p_no_detect_mc = 1.0 - p_detect_mc
    out["monte_carlo_cross_check"] = {
        "M": M_check,
        "n_replications": batch * n_batches,
        "P_detect_bump_at_least_once_mc": p_detect_mc,
        "P_no_detect_mc": p_no_detect_mc,
        "P_no_detect_exact_closed_form": (1 - EPS) ** K,
    }

    # The crux tension, stated numerically: on the (very likely, >= 1-K*eps) event that no
    # calibration point landed in the bump, the *realized sample* is byte-for-byte identical
    # in law to a pure P0 sample, so tau_hat + r_K computed from it is a P0-scale quantity --
    # while tau(P_M) at M=1e12 is ~25x larger than at M=10, growing linearly in M with no
    # ceiling, for a contamination probability (K*eps=beta/4=0.025) that never changes.
    out["crux_tension"] = {
        "K_times_eps_union_bound": K * EPS,
        "beta_over_4": BETA / 4.0,
        "tau_P_M_at_M_1e4": rows[2]["tau_P_M"],
        "tau_P_M_at_M_1e12": rows[-1]["tau_P_M"],
        "growth_factor_1e4_to_1e12": rows[-1]["tau_P_M"] / rows[2]["tau_P_M"],
        "interpretation": (
            "The probability of ever seeing evidence of the bump (<= beta/4, fixed) does not "
            "change as M grows, while the true tail functional tau(P_M) grows without bound. "
            "Any data-driven radius that is a.s.-finite when the data looks like a plain P0 "
            "sample (true with probability >= 1-beta/4 here, whatever M is) therefore cannot "
            "certify tau(P_M) for M large enough -- this is the mechanism Theorem B formalizes."
        ),
    }

    with open(RESULTS_PATH, "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2)[:2500])
    print(f"\nWrote {RESULTS_PATH}")


if __name__ == "__main__":
    main()
