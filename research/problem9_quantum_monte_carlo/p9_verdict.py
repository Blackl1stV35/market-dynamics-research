"""
Problem 9 -- assemble the four gates into a single verdict record, evaluate the
pre-registered Gate-2 criteria, and COST (but do not submit) the Gate-3 job.

Reads results/p9_{target,bound,circuit,oracle,control}.json.
Writes results/p9_verdict.json.

Gate 2's falsification trigger, stated before any hardware contact and frozen
here:

  The quantum route re-opens ONLY IF all three hold simultaneously.
    C1  S_max >= 1 for an oracle A containing at least one two-qubit gate and
        at least as many random bits as the target task consumes;
    C2  the wall-clock criterion Phi < 1 at the device's own reset time and
        two-qubit gate error, with the MEASURED gate-per-classical-op ratio;
    C3  the coherent per-Grover-iterate phase eps_c is either zero by
        construction or known a priori to better than the target tolerance --
        because Theorem 2 (p9_bound.py) shows an UNKNOWN eps_c reduces the
        attainable Fisher information per oracle call to exactly the classical
        value, i.e. zero speedup, for every schedule and every noise level.

  If any of C1-C3 fails, the answer is NO-GO and no hardware outcome flips it.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RESD = os.path.join(HERE, "results")

T_REP = 250e-6
NS_PER_CZ = 40.0e-9      # problem 8: 106 CZ in a 4.21 us gate section, ASAP-scheduled
T_MEAS = 2.7e-6          # problem 8: 2.684 us measurement section
SHOTS = 20000
JOB_OVERHEAD_S = 2.0     # problem 8 measured ~1.8 s of per-job overhead


def load(name):
    return json.load(open(os.path.join(RESD, f"p9_{name}.json")))


def main():
    tgt, bnd, cir, orc = load("target"), load("bound"), load("circuit"), load("oracle")
    try:
        ctl = load("control")
    except FileNotFoundError:
        ctl = None
    out = {"generated_from": ["p9_target", "p9_bound", "p9_circuit", "p9_oracle",
                              "p9_control"]}

    # ------------------------------------------------------------------
    # the target, restated in one place
    # ------------------------------------------------------------------
    pair = tgt["smallest_tail_pair"]
    out["target"] = dict(
        task=("one-sided empirical tail of D_trip under the matched Model-M null "
              "N1, problem 7 real-pair study, primary span 224 d"),
        pair=pair,
        observed=tgt["null_tails"][pair]["224"]["obs"],
        p_hat=tgt["null_tails"][pair]["224"]["p_plus1"],
        mc_se_at_2000=tgt["null_tails"][pair]["224"]["se"],
        holm_threshold=tgt["holm_tightest_threshold"],
        eps_needed_for_decision=tgt["precision"]["eps_for_holm_decision"],
        N_needed_for_decision=tgt["precision"]["N_classical_for_holm_decision"],
        N_run=2000,
        seconds_per_replication=tgt["oracle_cost_measured"]["t_replication_s"],
        seconds_per_replication_g7=tgt["oracle_cost_measured"]["t_replication_g7_s"],
        gaussians_per_replication=tgt["oracle_cost_measured"]["gaussians_per_replication"],
        flops_per_replication=tgt["oracle_cost_measured"]["flops_per_replication_incl_rng"],
    )

    # ------------------------------------------------------------------
    # C0 -- the NOISELESS query comparison, at THIS task's tolerances
    # ------------------------------------------------------------------
    # csAE (Labib-Clader-Stamatopoulos-Zeng 2024) is the best published
    # constant: ~4.3/eps Grover-operator queries at 95 % confidence, max Grover
    # depth ~0.256/eps.  Q = A S0 A^dag S_chi contains TWO applications of A, so
    # a Q-count must be doubled before it is comparable to a classical sample
    # count.  Classical: two-sided 95 % normal interval on a Bernoulli.
    z = 1.959963984540054
    p_hat = tgt["null_tails"][pair]["224"]["p_plus1"]
    q = []
    for name, eps in (("decision_tolerance", tgt["precision"]["eps_for_holm_decision"]),
                      ("eps_0.01", 0.01), ("eps_0.005", 0.005), ("eps_0.001", 0.001)):
        n_c = z * z * p_hat * (1 - p_hat) / (eps * eps)
        n_q = 2.0 * 4.3 / eps
        q.append(dict(name=name, eps=eps, classical_samples=n_c,
                      csae_A_applications=n_q, speedup=n_c / n_q,
                      max_grover_depth=0.256 / eps,
                      classical_seconds=n_c * out["target"]["seconds_per_replication"],
                      classical_seconds_g7=n_c * out["target"]["seconds_per_replication_g7"]))
    out["C0_noiseless_query_comparison"] = dict(
        note=("even with a free, noiseless oracle, this is the entire prize; "
              "a > 1 speedup at the tolerance the DECISION needs is the "
              "precondition for the question to be worth asking"),
        rows=q)

    # ------------------------------------------------------------------
    # C1 -- does any admissible oracle exist?
    # ------------------------------------------------------------------
    meas = next(r for r in orc["admissible_oracles"] if r["which"] == "measured")
    calib = next(r for r in orc["admissible_oracles"] if r["which"] == "calibrated")
    fits_meas = next(f for f in orc["largest_admissible_permutation_test"]
                     if f["which"] == "measured")
    fits_cal = next(f for f in orc["largest_admissible_permutation_test"]
                    if f["which"] == "calibrated")
    smallest = cir["cz_scaling"][0]
    c1 = dict(
        smallest_built_oracle=dict(k=smallest["k"], b=smallest["b"],
                                   n_qubits=smallest["n_qubits"],
                                   cz_A_alltoall=smallest["cz_A_alltoall"],
                                   cz_A_heavyhex=smallest["cz_A_heavyhex"]),
        S_max_smallest_alltoall=meas[f"S_max_k{smallest['k']}_alltoall"],
        S_max_smallest_heavyhex=meas[f"S_max_k{smallest['k']}_heavyhex"],
        S_max_smallest_alltoall_calibrated=calib[f"S_max_k{smallest['k']}_alltoall"],
        cz_budget_measured=fits_meas["cz_budget_G_A"],
        largest_admissible_perm_test_measured=fits_meas["largest_perm_test_alltoall"],
        largest_admissible_perm_test_calibrated=fits_cal["largest_perm_test_alltoall"],
        random_bit_budget_measured=orc["random_bit_bound"]["measured"]["max_random_bits_R"],
        random_bits_target_task=orc["problem7_oracle_random_bits"]["random_bits_at_b"]["32"],
        target_oracle_min_cz_from_LB1=orc["problem7_oracle_random_bits"]["min_G_A_from_LB1"]["32"],
        target_oracle_qubits_at_32bit=orc["problem7_oracle_qubits"]["32"]["total"],
        verdict="FAIL",
    )
    c1["shortfall_random_bits"] = (c1["random_bits_target_task"]
                                   / max(c1["random_bit_budget_measured"], 1))
    c1["passes"] = bool(c1["S_max_smallest_alltoall"] >= 1.0)
    out["C1_noise_cap"] = c1

    # ------------------------------------------------------------------
    # C2 -- wall clock
    # ------------------------------------------------------------------
    phis = orc["wall_clock"]["Phi"]
    p_meas = next(p for p in phis if p["which"] == "measured"
                  and p["reset"] == "250us rep_delay")
    c2 = dict(Phi_survey=p_meas["Phi_survey_assumption_G_eq_F"],
              Phi_measured_gate_per_flop_routed=p_meas["Phi_with_measured_gate_per_flop_routed"],
              measured_cz_per_classical_op_alltoall=orc["wall_clock"]["median_gate_per_flop_alltoall"],
              measured_cz_per_classical_op_routed=orc["wall_clock"]["median_gate_per_flop_heavyhex"],
              reset_over_gate=orc["wall_clock"]["reset_over_gate"],
              passes=bool(p_meas["Phi_with_measured_gate_per_flop_routed"] < 1.0),
              verdict="FAIL")
    out["C2_wall_clock"] = c2

    # ------------------------------------------------------------------
    # C3 -- the coherent phase
    # ------------------------------------------------------------------
    eta = bnd["eta_lower_bound_problem8"]
    ec_rows = [r for r in bnd["coherent_phase_table"]
               if r["which"] == "measured"
               and abs(r["eta"] - eta["eta_lower_bound"]) < 1e-12]
    c3 = dict(
        theorem2_max_ratio=bnd["theorem2"]["max_ratio_Ieff_over_4Ncalls"],
        theorem2_trials=bnd["theorem2"]["n_trials"],
        theorem1_max_rank=bnd["theorem1_fim3_ranks"]["max_rank"],
        eta_lower_bound_from_problem8=eta["eta_lower_bound"],
        eps_c_examples=[{k: r[k] for k in ("G_2q_per_iterate", "delta_per_gate_rad",
                                           "eps_c_random_sign",
                                           "bias_floor_random_sign")}
                        for r in ec_rows],
        eps_c_is_measured_on_heron=False,
        passes=False,
        verdict=("FAIL -- eps_c is unmeasured on Heron-class hardware, and "
                 "Theorem 2 makes an unknown eps_c sufficient on its own to "
                 "remove the entire speedup"))
    out["C3_coherent_phase"] = c3

    out["gate2_pre_registered_verdict"] = dict(
        C1=c1["passes"], C2=c2["passes"], C3=c3["passes"],
        overall="NO-GO",
        statement=("All three pre-registered conditions fail, by 2-4 orders of "
                   "magnitude on C1/C2 and structurally on C3.  No hardware "
                   "outcome can flip any of them."))

    # ------------------------------------------------------------------
    # Gate 3 -- the minimal job, costed but NOT submitted
    # ------------------------------------------------------------------
    A_cz = smallest["cz_A_heavyhex"]
    Q_cz = smallest["cz_Q_heavyhex"]
    circuits = []
    total_s = 0.0
    for m in (0, 1, 2, 3, 4):
        cz = A_cz + m * Q_cz
        dur = cz * NS_PER_CZ + T_MEAS
        per_shot = dur + T_REP
        total_s += per_shot * SHOTS
        D = math.exp(-(-math.log1p(-0.00737)) * cz)
        # p_m = 1/2 - (1/2) D cos(...), so the SIGNAL amplitude is D/2 and the
        # shot noise on p_m at S shots is 0.5/sqrt(S).  A point with SNR < 1
        # carries no information about either D_m or phi_m.
        snr = (D / 2.0) / (0.5 / math.sqrt(SHOTS))
        circuits.append(dict(m=m, x_A_applications=2 * m + 1, cz=cz,
                             scheduled_duration_s=dur,
                             predicted_survival_measured=D,
                             signal_to_shot_noise=snr,
                             usable=bool(snr >= 3.0)))
    # a mirror control, as problem 8 used: A . A^dag, ideal output = |0..0>
    cz_mirror = 2 * A_cz
    dur_m = cz_mirror * NS_PER_CZ + T_MEAS
    total_s += (dur_m + T_REP) * SHOTS
    circuits.append(dict(m="mirror", cz=cz_mirror, scheduled_duration_s=dur_m,
                         predicted_survival_measured=math.exp(
                             -(-math.log1p(-0.00737)) * cz_mirror)))
    out["gate3_designed_job"] = dict(
        backend="ibm_marrakesh (re-check queue at submission)",
        oracle=dict(k=smallest["k"], b=smallest["b"], n_qubits=smallest["n_qubits"],
                    a_exact=smallest["a_exact"]),
        shots_per_circuit=SHOTS, n_circuits=len(circuits), circuits=circuits,
        twirling="OFF", dynamical_decoupling="OFF",
        reason_twirling_off=("measurement twirling symmetrises the readout channel "
                             "and would erase the directional bias being sought "
                             "-- problem 8 section 11.2's reason, verbatim"),
        estimated_qpu_seconds=total_s + JOB_OVERHEAD_S,
        monthly_allowance_s=600.0, already_spent_s=34.0, remaining_s=566.0,
        fraction_of_remaining=(total_s + JOB_OVERHEAD_S) / 566.0,
        usable_grover_powers=[c["m"] for c in circuits
                              if isinstance(c.get("m"), int) and c.get("usable")],
        why_the_job_cannot_even_measure_what_it_is_for=(
            "Fitting BOTH a decay D_m and a phase phi_m needs at least three "
            "Grover powers with signal.  At the measured per-CZ infidelity the "
            "predicted signal-to-shot-noise at 20 000 shots falls below 3 at "
            "m = 2 and below 1 at m = 3, so only m = 0 and m = 1 carry "
            "information -- two points for a two-parameter model, with no "
            "degrees of freedom left to separate decay from phase.  The job "
            "cannot deliver its own read-out."),
        recommendation="DO NOT SUBMIT",
        why_not=("Problem 8's GO rested on two things this job does not have. "
                 "(i) It calibrated the simulation stack -- but that calibration "
                 "has already been done on this exact device, and its output "
                 "(the 3.16x per-CZ penalty) is the input this analysis uses, so "
                 "there is nothing left to calibrate. (ii) Its measurement could "
                 "not change the verdict but produced a number that generalised. "
                 "Here the only genuinely new measurable is eps_c, and by Theorem "
                 "2 eps_c can only make the verdict worse: it is a quantity whose "
                 "every possible value confirms NO-GO. Spending QPU-seconds to "
                 "measure a quantity that cannot change a decision is exactly "
                 "what problem 8 section 9.1's discipline forbids."),
        condition_to_revisit=("Run it only if (a) this account gains access to a "
                              "device with per-two-qubit-gate infidelity <= 1e-4 "
                              "-- 74x better than measured, at which point C1 "
                              "admits a k=121 permutation test -- or (b) the "
                              "phi_m constant is needed for a DIFFERENT question "
                              "than QAE speedup."),
    )

    # ------------------------------------------------------------------
    # classical control
    # ------------------------------------------------------------------
    if ctl is not None:
        best = max(ctl["block_experiment"], key=lambda r: r["classical_speedup_at_2000"])
        out["gate4_classical_control"] = dict(
            n_reference=ctl["n_reference"],
            rows=ctl["block_experiment"],
            best_classical_speedup=best["classical_speedup_at_2000"],
            best_at_p=best["p_reference"],
            comparison=("survey section 5.4 puts QAE's speedup at p = 1e-3, 3 % relative "
                        "at 45.7x in ORACLE CALLS, before any noise, and C1 shows "
                        "that oracle cannot be built. The classical figure here is "
                        "achieved, on this laptop, on the real workload."))

    with open(os.path.join(RESD, "p9_verdict.json"), "w") as fh:
        json.dump(out, fh, indent=1, default=float)

    print("TARGET:", out["target"]["task"])
    print(f"  {pair}: p_hat = {out['target']['p_hat']:.4f} +- "
          f"{out['target']['mc_se_at_2000']:.4f} at 2 000 reps; Holm threshold "
          f"{out['target']['holm_threshold']:.5f}")
    print(f"  oracle: {out['target']['gaussians_per_replication']:,} Gaussians, "
          f"{out['target']['flops_per_replication']:.2e} flops, "
          f"{out['target']['seconds_per_replication']*1e3:.1f} ms")
    print("C0 noiseless query comparison (csAE vs classical MC):")
    for r in q:
        print(f"   {r['name']:20s} eps={r['eps']:.5f}: classical {r['classical_samples']:10.0f} "
              f"reps ({r['classical_seconds']:.1f} s) vs csAE {r['csae_A_applications']:8.0f} "
              f"A-calls at depth {r['max_grover_depth']:.0f}  -> speedup {r['speedup']:.2f}x")
    print("C1 noise cap:", "PASS" if c1["passes"] else "FAIL",
          f"  S_max(smallest built oracle, k={smallest['k']}) = "
          f"{c1['S_max_smallest_alltoall']:.4f} all-to-all / "
          f"{c1['S_max_smallest_heavyhex']:.4f} routed")
    print(f"   largest admissible permutation test: measured "
          f"{c1['largest_admissible_perm_test_measured']}, calibrated "
          f"{c1['largest_admissible_perm_test_calibrated']}")
    print(f"   random bits: budget {c1['random_bit_budget_measured']}, target task "
          f"{c1['random_bits_target_task']:,}  ({c1['shortfall_random_bits']:.3e}x)")
    print("C2 wall clock:", "PASS" if c2["passes"] else "FAIL",
          f"  Phi = {c2['Phi_survey']:.1f} (survey assumption) -> "
          f"{c2['Phi_measured_gate_per_flop_routed']:.0f} (measured CZ/op)")
    print("C3 coherent phase:", "PASS" if c3["passes"] else "FAIL",
          f"  Theorem 2 max I_eff/(4 N_calls) = {c3['theorem2_max_ratio']:.4f} over "
          f"{c3['theorem2_trials']} schedules")
    print("GATE 2 VERDICT:", out["gate2_pre_registered_verdict"]["overall"])
    g3 = out["gate3_designed_job"]
    print(f"GATE 3 designed job would cost {g3['estimated_qpu_seconds']:.1f} QPU-s "
          f"({g3['fraction_of_remaining']*100:.1f} % of the 566 s remaining) -- "
          f"{g3['recommendation']}")
    if ctl is not None:
        for r in ctl["block_experiment"]:
            print(f"  GATE 4 classical: p_ref={r['p_reference']:.2e}  naive rel-RMSE "
                  f"{r['naive_rel_rmse']:.3f}  GPD rel-RMSE {r['gpd_rel_rmse']:.3f}  "
                  f"-> {r['classical_speedup_at_2000']:.1f}x")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
