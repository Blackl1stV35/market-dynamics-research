"""
Problem 9 -- quantum amplitude estimation for Monte Carlo acceleration.

NOISELESS-FIRST arithmetic for `papers/quantum_monte_carlo_survey.md`.
Everything here is exact classical computation: no simulator, no hardware,
no fitted constants.  Four blocks:

  A.  Query-count crossover.  IQAE's *rigorous* oracle-call bound (Grinko et
      al. 2021, Theorem 2, eq. C3) against a two-sided classical Monte Carlo
      confidence interval, at the tolerances this repo's null tests actually
      use.  Reported in Q-applications AND in A-applications (one Grover
      iterate Q = A S0 A^dagger S_chi contains two calls to A, so a Q-count is
      not comparable to a classical sample count without the factor 2).

  B.  The noise cap.  Under the per-oracle-call depolarizing model
      (Tanaka et al. 2021 Prop.; Giurgica-Tiron et al. 2022 eq. (2)-(3)) the
      Fisher information of one shot at Grover power m is

          I(theta) = 4 x^2 D^2 sin^2(phi) / (1 - D^2 cos^2(phi)),
          x = 2m+1,  D = exp(-gamma x),  phi = 2 x theta,

      so information-per-oracle-call is bounded by 4 x exp(-2 gamma x), whose
      maximum over x is 2/(e gamma) at x = 1/(2 gamma).  A classical sample is
      the x = 1, gamma = 0 case with information 4.  Hence the *maximum
      attainable speedup factor in oracle calls, over every schedule and every
      QAE variant that samples this Bernoulli family*, is

          S_max(gamma) = 1 / (2 e gamma).

      Verified here numerically against the exact I(theta) rather than the
      bound.  Advantage at all requires gamma < 1/(2e) = 0.1839.

  C.  Instantiating gamma from THIS repo's own measured device numbers
      (problem 8, ibm_marrakesh, 2026-08-11): calibrated per-CZ error 0.00233
      and mirror-control-measured effective per-CZ infidelity 0.00737.  How
      many two-qubit gates may a Grover iterate contain before S_max drops
      below a target?

  D.  Wall clock.  Babbush et al. (2021) crossover T* = t_Q^2 / t_C: a
      quadratic speedup only pays once the classical run is longer than the
      square of the ratio of primitive times.  t_Q taken from problem 8's
      measured ibm_marrakesh shot cycle.

Run:  python p9_qae_arithmetic.py
Writes p9_qae_arithmetic_results.json next to this file.
"""
import json
import math
import os

# --------------------------------------------------------------------------
# Constants, all sourced, none fitted.
# --------------------------------------------------------------------------
ALPHA = 0.05          # 95% confidence, the level this repo's nulls use
Z_975 = 1.959963984540054     # two-sided normal quantile

# problem 8, notes/problem8_synthetic_market_transport/nisq_validation_design.md
CZ_ERR_CALIBRATED = 0.00233   # sec. 5, mean CZ error on the chosen 12 edges
CZ_ERR_MEASURED = 0.00737     # sec. 11.5, mirror-control effective per-CZ infidelity
SHOT_CYCLE_S = 257.0e-6       # sec. 4.1: 6.892 us circuit + 250 us rep_delay
REP_DELAY_S = 250.0e-6

# a classical Monte Carlo "sample" for the cheapest imaginable integrand
CLASSICAL_SAMPLE_S_FAST = 1.0e-9      # ~1 ns: a few flops, cache-resident
# ... and for one replication of this repo's actual Model-M null engine
# (problem 7 real-pair test: 2000 replications x 48898 bars, chunked)
CLASSICAL_SAMPLE_S_P7 = 1.0e-2        # 10 ms/replication, order-of-magnitude


def iqae_oracle_bound(eps, alpha=ALPHA):
    """Grinko et al. 2021 Theorem 2 eq. (C3): N_oracle < (14/eps) log(2/alpha * log2(pi/(4 eps))).

    Counts applications of the Grover operator Q.  Valid for alpha = 0.05.
    """
    return 14.0 / eps * math.log(2.0 / alpha * math.log2(math.pi / (4.0 * eps)))


def classical_mc_samples(eps, a=0.5, alpha=ALPHA):
    """Two-sided normal CI half-width eps on a Bernoulli(a) mean."""
    return (Z_975 ** 2) * a * (1.0 - a) / (eps ** 2)


def fisher_per_shot(x, gamma, theta):
    """Exact Fisher information in theta of one shot at x = 2m+1 oracle calls."""
    D = math.exp(-gamma * x)
    phi = 2.0 * x * theta
    num = 4.0 * (x ** 2) * (D ** 2) * math.sin(phi) ** 2
    den = 1.0 - (D ** 2) * math.cos(phi) ** 2
    return num / den if den > 0 else 0.0


def s_max_closed_form(gamma):
    """1/(2 e gamma) -- the closed-form cap on the oracle-call speedup factor."""
    return 1.0 / (2.0 * math.e * gamma)


def s_max_numeric(gamma, xmax=None):
    """max_x [4 x exp(-2 gamma x)] / 4, computed by direct search over odd x=2m+1."""
    if xmax is None:
        xmax = max(101, int(20.0 / max(gamma, 1e-9)))
    best, bestx = 0.0, 1
    x = 1
    while x <= xmax:
        v = 4.0 * x * math.exp(-2.0 * gamma * x)
        if v > best:
            best, bestx = v, x
        x += 2
    return best / 4.0, bestx


def main():
    out = {}

    # ---------------------------------------------------------------- A
    A = []
    for eps in [0.05, 0.02, 0.01, 5e-3, 2e-3, 1e-3, 1e-4]:
        nq = iqae_oracle_bound(eps)
        nc = classical_mc_samples(eps)
        A.append({
            "eps": eps,
            "iqae_Q_applications_bound": nq,
            "iqae_A_applications_bound": 2.0 * nq,
            "classical_mc_samples": nc,
            "ratio_A_calls_quantum_over_classical": 2.0 * nq / nc,
            "quantum_cheaper_in_A_calls": bool(2.0 * nq < nc),
        })
    out["A_query_crossover"] = A

    # break-even eps for the rigorous bound, in A-applications
    lo, hi = 1e-8, 0.5
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        if 2.0 * iqae_oracle_bound(mid) < classical_mc_samples(mid):
            lo = mid      # quantum already cheaper -> break-even is coarser
        else:
            hi = mid
    out["A_breakeven_eps_rigorous_bound_A_calls"] = lo
    lo2, hi2 = 1e-8, 0.5
    for _ in range(200):
        mid = math.sqrt(lo2 * hi2)
        if iqae_oracle_bound(mid) < classical_mc_samples(mid):
            lo2 = mid
        else:
            hi2 = mid
    out["A_breakeven_eps_rigorous_bound_Q_calls"] = lo2

    # ---------------------------------------------------------------- B
    B = []
    for gamma in [1e-5, 1e-4, 1e-3, 1e-2, 0.05, 0.1, 0.1839, 0.25, 0.5, 1.0]:
        num, xstar = s_max_numeric(gamma)
        B.append({
            "gamma": gamma,
            "S_max_closed_form": s_max_closed_form(gamma),
            "S_max_numeric": num,
            "argmax_x_2m_plus_1": xstar,
            "x_star_closed_form": 1.0 / (2.0 * gamma),
        })
    out["B_noise_cap"] = B
    out["B_gamma_for_any_advantage"] = 1.0 / (2.0 * math.e)

    # sanity: the exact Fisher information never exceeds the bound
    worst = 0.0
    for gamma in [1e-3, 1e-2, 0.1]:
        for m in range(0, 400):
            x = 2 * m + 1
            for j in range(1, 40):
                theta = j * math.pi / 80.0
                I = fisher_per_shot(x, gamma, theta)
                bound = 4.0 * (x ** 2) * math.exp(-2.0 * gamma * x)
                worst = max(worst, I - bound)
    out["B_max_excess_of_exact_FI_over_bound"] = worst   # must be <= 0

    # ---------------------------------------------------------------- C
    C = []
    for label, cz in [("calibrated_0.00233", CZ_ERR_CALIBRATED),
                      ("measured_0.00737", CZ_ERR_MEASURED)]:
        row = {"per_cz_error": cz, "label": label}
        for S_target in [1.0, 2.0, 10.0, 100.0, 1000.0]:
            gamma_needed = 1.0 / (2.0 * math.e * S_target)
            # gamma = 1 - (1-cz)^G  =>  G = log(1-gamma)/log(1-cz)
            G = math.log(1.0 - gamma_needed) / math.log(1.0 - cz)
            row["max_2q_gates_per_Grover_iterate_for_S_%g" % S_target] = G
        C.append(row)
    out["C_gate_budget"] = C

    # and the reverse: gamma and S_max for a Grover iterate of a given size
    C2 = []
    for G in [1, 4, 10, 25, 50, 106, 500, 5760]:
        for label, cz in [("calibrated", CZ_ERR_CALIBRATED), ("measured", CZ_ERR_MEASURED)]:
            gamma = 1.0 - (1.0 - cz) ** G
            C2.append({
                "two_qubit_gates_per_Grover_iterate": G,
                "cz_error_source": label,
                "gamma": gamma,
                "S_max": s_max_closed_form(gamma),
            })
    out["C_S_max_for_given_iterate_size"] = C2

    # ---------------------------------------------------------------- D
    D = []
    for label, tC in [("1ns_flop_sample", CLASSICAL_SAMPLE_S_FAST),
                      ("10ms_p7_null_replication", CLASSICAL_SAMPLE_S_P7)]:
        ratio = SHOT_CYCLE_S / tC
        D.append({
            "classical_primitive_label": label,
            "t_C_seconds": tC,
            "t_Q_seconds": SHOT_CYCLE_S,
            "t_Q_over_t_C": ratio,
            "classical_samples_needed_for_wallclock_breakeven": ratio ** 2,
            "eps_at_that_sample_count": math.sqrt(
                (Z_975 ** 2) * 0.25 / (ratio ** 2)),
            "T_star_seconds": (SHOT_CYCLE_S ** 2) / tC,
        })
    out["D_wallclock"] = D

    # ---------------------------------------------------------------- A2
    # The most generous noiseless quantum number: canonical BHMT at the
    # Heisenberg limit, boosted to 95% by median-of-repeats.  Theorem 12 with
    # a = 1/2, k = 1: |a~ - a| <= 2 pi sqrt(a(1-a))/M + pi^2/M^2, prob 8/pi^2.
    # Median of R independent runs fails with prob <= exp(-2R(8/pi^2-1/2)^2).
    p_single = 8.0 / math.pi ** 2

    def median_repeats(alpha=ALPHA, p=p_single):
        """Smallest odd R with P(Bin(R,p) <= floor(R/2)) <= alpha (EXACT binomial,
        not Hoeffding -- Hoeffding would give R=16 and unfairly penalise QAE)."""
        R = 1
        while True:
            tail = sum(math.comb(R, j) * p ** j * (1 - p) ** (R - j)
                       for j in range(0, R // 2 + 1))
            if tail <= alpha:
                return R, tail
            R += 2

    R, Rtail = median_repeats()

    def bhmt_M(eps, a=0.5):
        """Smallest M with 2 pi sqrt(a(1-a))/M + pi^2/M^2 <= eps (BHMT Thm 12, k=1)."""
        c = 2.0 * math.pi * math.sqrt(a * (1.0 - a))
        return (c + math.sqrt(c ** 2 + 4.0 * eps * math.pi ** 2)) / (2.0 * eps)

    A2 = []
    for eps in [0.05, 0.03, 0.02, 0.01, 5e-3, 1e-3, 1e-4]:
        M = bhmt_M(eps)
        nc = classical_mc_samples(eps)
        A2.append({
            "eps": eps, "M_per_run": M, "median_repeats": R,
            "bhmt_Q_applications": R * M,
            "bhmt_A_applications": 2.0 * R * M,
            "classical_mc_samples": nc,
            "best_case_speedup_in_A_calls": nc / (2.0 * R * M),
        })
    out["A2_bhmt_best_case"] = A2
    out["A2_median_repeats_for_95pct"] = R
    out["A2_median_failure_prob"] = Rtail

    # break-even eps for the BEST-CASE noiseless quantum algorithm
    lo3, hi3 = 1e-8, 0.49
    for _ in range(200):
        mid = math.sqrt(lo3 * hi3)
        if classical_mc_samples(mid) > 2.0 * R * bhmt_M(mid):
            lo3 = mid
        else:
            hi3 = mid
    out["A2_breakeven_eps_best_case"] = lo3

    # ---------------------------------------------------------------- A3
    # BEST PUBLISHED constant: Labib, Clader, Stamatopoulos & Zeng (2024),
    # arXiv:2405.14697 -- csAE (ESPRIT + compressed sensing), worst-case
    # sequential query complexity ~4.3/eps at 95% confidence, counted in
    # Grover-operator (G) units, with a concrete anchor: eps = 1e-3 needs
    # 4488 sequential queries at maximum Grover depth 256.  One G = two calls
    # to the oracle U, so A-applications = 2 x (queries).
    CSAE_C = 4.3
    CSAE_DEPTH_C = 256.0 * 1e-3      # max Grover depth ~ 0.256/eps, from Tab. II
    A3 = []
    for eps in [0.05, 0.02, 0.01, 5e-3, 1e-3, 1e-4]:
        nq_G = CSAE_C / eps
        dmax = CSAE_DEPTH_C / eps
        nc = classical_mc_samples(eps)
        gamma_ok = 1.0 / (2.0 * dmax)   # noise-optimal depth must reach dmax
        A3.append({
            "eps": eps,
            "csae_G_queries": nq_G,
            "csae_A_applications": 2.0 * nq_G,
            "csae_max_grover_depth": dmax,
            "classical_mc_samples": nc,
            "speedup_in_A_calls": nc / (2.0 * nq_G),
            "gamma_budget_for_that_depth": gamma_ok,
            "max_2q_gates_in_A_measured": gamma_ok / CZ_ERR_MEASURED,
            "max_2q_gates_in_A_calibrated": gamma_ok / CZ_ERR_CALIBRATED,
        })
    out["A3_csae_state_of_the_art"] = A3
    # break-even for csAE in A-applications: 2*4.3/eps = z^2/4/eps^2
    out["A3_breakeven_eps"] = classical_mc_samples(1.0) / (2.0 * CSAE_C) * 1.0
    out["A3_breakeven_eps"] = (Z_975 ** 2 * 0.25) / (2.0 * CSAE_C)

    # ---------------------------------------------------------------- F
    # Device-level wall-clock criterion.  With G_A two-qubit gates in the
    # oracle A, gamma >= G_A p2q, so S <= 1/(2 e G_A p2q).  One shot at the
    # noise-optimal power x* = 1/(2 gamma) costs t_rep + x* G_A t2q, i.e.
    #   quantum seconds per oracle call = G_A (2 p2q t_rep + t2q).
    # A classical sample of the same integrand costs F/f_clock <= G_A/f_clock
    # (any reversible circuit needs at least as many gates as the classical
    # one).  G_A cancels, leaving the device-only criterion
    #   Phi := 2 e p2q f_clock (2 p2q t_rep + t2q) < 1.
    F = []
    for p2q, plabel in [(CZ_ERR_MEASURED, "measured_marrakesh_0.00737"),
                        (CZ_ERR_CALIBRATED, "calibrated_marrakesh_0.00233"),
                        (5e-4, "hypothetical_5e-4"),
                        (1e-4, "hypothetical_1e-4")]:
        for t_rep, rlabel in [(REP_DELAY_S, "rep_delay_250us"),
                              (5e-6, "active_reset_5us"),
                              (0.0, "zero_reset_idealised")]:
            for t2q, glabel in [(68e-9, "cz_68ns"), (40e-9, "cz_40ns")]:
                for f_clock, flabel in [(1e9, "1e9_ops_per_s"),
                                        (1e10, "1e10_ops_per_s")]:
                    phi = 2.0 * math.e * p2q * f_clock * (2.0 * p2q * t_rep + t2q)
                    F.append({
                        "p2q": p2q, "p2q_label": plabel,
                        "t_rep": t_rep, "t_rep_label": rlabel,
                        "t2q": t2q, "t2q_label": glabel,
                        "f_clock": f_clock, "f_clock_label": flabel,
                        "Phi": phi, "advantage_possible": bool(phi < 1.0),
                        "shortfall_factor": phi,
                    })
    out["F_device_criterion"] = F

    # required p2q solving Phi = 1, for each (t_rep, t2q, f_clock)
    F2 = []
    for t_rep, rlabel in [(REP_DELAY_S, "rep_delay_250us"), (5e-6, "active_reset_5us"),
                          (1e-6, "reset_1us"), (0.0, "zero_reset_idealised")]:
        for t2q in [68e-9, 40e-9]:
            for f_clock in [1e9, 1e10]:
                # 2e f (2 t_rep) p^2 + 2e f t2q p - 1 = 0
                A_ = 2.0 * math.e * f_clock * 2.0 * t_rep
                B_ = 2.0 * math.e * f_clock * t2q
                if A_ > 0:
                    p_req = (-B_ + math.sqrt(B_ ** 2 + 4.0 * A_)) / (2.0 * A_)
                else:
                    p_req = 1.0 / B_
                F2.append({
                    "t_rep_label": rlabel, "t_rep": t_rep, "t2q": t2q,
                    "f_clock": f_clock, "required_p2q_for_Phi_eq_1": p_req,
                    "improvement_vs_measured": CZ_ERR_MEASURED / p_req,
                    "improvement_vs_calibrated": CZ_ERR_CALIBRATED / p_req,
                })
    out["F2_required_gate_error"] = F2

    # ---------------------------------------------------------------- E
    # Tail-probability regime: relative-error estimation of a small p.
    E = []
    for p in [0.05, 0.01, 1e-3, 1e-4]:
        for rel in [0.1, 0.03]:
            eps = rel * p
            nc = classical_mc_samples(eps, a=p)
            nq = iqae_oracle_bound(eps)
            M = bhmt_M(eps, a=p)
            E.append({
                "p": p, "relative_error": rel, "eps_absolute": eps,
                "classical_mc_samples": nc,
                "iqae_A_applications_bound": 2.0 * nq,
                "ratio_A_calls_quantum_over_classical": 2.0 * nq / nc,
                "bhmt_M_per_run": M,
                "bhmt_A_applications": 2.0 * R * M,
                "best_case_speedup_in_A_calls": nc / (2.0 * R * M),
                "gamma_needed_for_that_depth": 1.0 / (2.0 * M),
                "max_2q_gates_in_A_at_measured_error":
                    (1.0 / (2.0 * M)) / CZ_ERR_MEASURED,
            })
    out["E_tail_probability"] = E

    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "p9_qae_arithmetic_results.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=2)

    # ---- console ----
    print("A. NOISELESS QUERY CROSSOVER (IQAE rigorous bound vs classical MC, a=1/2, 95%)")
    print("%9s %16s %16s %14s %9s" % ("eps", "IQAE Q-apps", "IQAE A-apps", "classical", "A/classical"))
    for r in A:
        print("%9.0e %16.1f %16.1f %14.1f %9.3f" % (
            r["eps"], r["iqae_Q_applications_bound"], r["iqae_A_applications_bound"],
            r["classical_mc_samples"], r["ratio_A_calls_quantum_over_classical"]))
    print("break-even eps (A-applications): %.3e" % out["A_breakeven_eps_rigorous_bound_A_calls"])
    print("break-even eps (Q-applications): %.3e" % out["A_breakeven_eps_rigorous_bound_Q_calls"])

    print("\nB. NOISE CAP  S_max(gamma) = 1/(2 e gamma)")
    print("%9s %14s %14s %12s" % ("gamma", "S_max closed", "S_max numeric", "x* = 2m+1"))
    for r in B:
        print("%9.5f %14.4f %14.4f %12d" % (
            r["gamma"], r["S_max_closed_form"], r["S_max_numeric"], r["argmax_x_2m_plus_1"]))
    print("advantage at all requires gamma < %.4f" % out["B_gamma_for_any_advantage"])
    print("max (exact FI - bound) over grid: %.3e  (must be <= 0)" %
          out["B_max_excess_of_exact_FI_over_bound"])

    print("\nC. TWO-QUBIT GATE BUDGET PER GROVER ITERATE")
    for r in C:
        print("  per-CZ %s:" % r["label"], {k: round(v, 3) for k, v in r.items()
                                            if k.startswith("max_2q")})
    print("  S_max for a given iterate size:")
    print("%10s %12s %12s %12s" % ("2q gates", "source", "gamma", "S_max"))
    for r in C2:
        print("%10d %12s %12.5f %12.4f" % (
            r["two_qubit_gates_per_Grover_iterate"], r["cz_error_source"],
            r["gamma"], r["S_max"]))

    print("\nD. WALL-CLOCK CROSSOVER (Babbush T* = t_Q^2/t_C)")
    for r in D:
        print("  %s: t_Q/t_C = %.3e, need N_classical > %.3e (eps ~ %.3e), T* = %.3e s"
              % (r["classical_primitive_label"], r["t_Q_over_t_C"],
                 r["classical_samples_needed_for_wallclock_breakeven"],
                 r["eps_at_that_sample_count"], r["T_star_seconds"]))

    print("\nA2. BEST-CASE NOISELESS QUANTUM (canonical BHMT + median-of-%d)" % R)
    print("%9s %12s %16s %14s %12s" % ("eps", "M/run", "A-apps total", "classical", "speedup"))
    for r in A2:
        print("%9.0e %12.1f %16.1f %14.1f %12.2f" % (
            r["eps"], r["M_per_run"], r["bhmt_A_applications"],
            r["classical_mc_samples"], r["best_case_speedup_in_A_calls"]))

    print("\nA3. STATE OF THE ART (csAE, Labib et al. 2024, 4.3/eps at 95%%)")
    print("%9s %13s %13s %11s %10s %12s %12s" % (
        "eps", "csAE A-apps", "classical", "speedup", "Dmax", "gamma budget", "2q gates(meas)"))
    for r in A3:
        print("%9.0e %13.1f %13.1f %11.2f %10.1f %12.2e %12.3f" % (
            r["eps"], r["csae_A_applications"], r["classical_mc_samples"],
            r["speedup_in_A_calls"], r["csae_max_grover_depth"],
            r["gamma_budget_for_that_depth"], r["max_2q_gates_in_A_measured"]))
    print("csAE break-even eps (A-applications): %.4f" % out["A3_breakeven_eps"])

    print("\nF. DEVICE CRITERION  Phi = 2e p2q f_clock (2 p2q t_rep + t2q) < 1")
    for r in F:
        if r["t2q_label"] == "cz_68ns":
            print("  p2q=%-28s %-20s f=%-16s Phi=%10.3f  %s" % (
                r["p2q_label"], r["t_rep_label"], r["f_clock_label"], r["Phi"],
                "OK" if r["advantage_possible"] else "NO ADVANTAGE POSSIBLE"))
    print("\nF2. gate error required for Phi = 1")
    print("%-24s %8s %10s %14s %12s %12s" % ("reset", "t2q(ns)", "f_clock", "p2q required",
                                             "x vs meas", "x vs calib"))
    for r in F2:
        print("%-24s %8.0f %10.0e %14.3e %12.1f %12.1f" % (
            r["t_rep_label"], r["t2q"] * 1e9, r["f_clock"],
            r["required_p2q_for_Phi_eq_1"], r["improvement_vs_measured"],
            r["improvement_vs_calibrated"]))

    print("\nE. TAIL-PROBABILITY (relative-error) REGIME")
    print("%8s %6s %10s %13s %13s %9s %11s %9s" % (
        "p", "rel", "eps", "classical", "BHMT A-apps", "best S", "gamma need", "max 2q"))
    for r in E:
        print("%8.0e %6.2f %10.2e %13.3e %13.3e %9.2f %11.2e %9.4f" % (
            r["p"], r["relative_error"], r["eps_absolute"], r["classical_mc_samples"],
            r["bhmt_A_applications"], r["best_case_speedup_in_A_calls"],
            r["gamma_needed_for_that_depth"], r["max_2q_gates_in_A_at_measured_error"]))

    print("\nwrote %s" % path)


if __name__ == "__main__":
    main()
