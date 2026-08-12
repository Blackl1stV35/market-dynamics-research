"""
Problem 9 -- what the TARGET oracle actually costs, and what a Grover iterate on
2026 Heron-class hardware can actually hold.

Five blocks.  Every device number comes from problem 8's own ibm_marrakesh
measurements; every circuit number comes from p9_circuit.py's transpiled counts;
nothing is taken from a datasheet or a paper's estimate.

A.  AN ASSUMPTION-FREE LOWER BOUND ON ANY MONTE CARLO ORACLE.
    A QAE oracle A must produce, coherently, the superposition over the sample
    space that the classical estimator draws from.  If one classical sample
    consumes R random bits, then A acts on at least R qubits carrying that
    randomness, and EVERY one of them must influence the marked qubit -- else
    that bit could not affect the estimator.  A two-qubit gate touches two
    qubits, so

        G_A  >=  R / 2      two-qubit gates,                              (LB1)

    with no assumption whatever about how the estimator is computed.  Inverting
    the noise cap of p9_bound.py gives the maximum affordable R.

B.  THE REVERSIBLE COST OF THE ACTUAL PROBLEM-7 ORACLE, in three tiers, from
    "no reversible circuit can beat this" to "what a real synthesis emits":
      tier 0  1 two-qubit gate per classical floating-point operation;
      tier 1  Gidney temporary-AND floor: 2 CX per AND, b-bit add = b ANDs,
              b-bit multiply = b^2 ANDs  (arXiv:1709.06648; Cuccaro et al.
              quant-ph/0410184; schoolbook multiplier);
      tier 2  Toffoli = 6 CX (Shende-Markov optimal CNOT count), multiply
              = 2 b^2 Toffoli (Haener-Roetteler-Svore style controlled
              multiplier).
    Plus the qubit count, which is the part no compilation trick removes.

C.  THE ADMISSIBLE-ORACLE SET.  Invert S_max >= 1 for the largest G_A a Grover
    iterate may contain, at the measured and the calibrated per-CZ infidelity,
    and read off -- from p9_circuit.py's MEASURED CZ counts -- which permutation
    tests fit.  This is the sharpest form of the verdict: the set of oracles
    that admit any QAE speedup at all on this device contains only problems
    that are exactly enumerable by hand.

D.  THE WALL-CLOCK CRITERION Phi, with a MEASURED correction.  Survey section 5.3
    assumes G_A >= F (the reversible circuit has at least as many gates as the
    classical computation).  p9_circuit.py measures the real ratio for the
    smallest honest oracle, and it is not 1.

E.  TWO CORRECTIONS TO THE SURVEY'S OWN ARITHMETIC, both stated because they
    move the numbers in the quantum method's FAVOUR and are still not enough.

Run:  python p9_oracle.py       (needs results/p9_circuit.json and p9_target.json)
Writes results/p9_oracle.json
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RESD = os.path.join(HERE, "results")

# --- problem 8, ibm_marrakesh (notes/problem8.../nisq_validation_design.md) ---
P2Q_MEASURED = 0.00737       # section 11.5 mirror-control effective per-CZ infidelity
P2Q_CALIBRATED = 0.00233     # section 5 mean CZ error on the chosen 12 edges
T_REP = 250e-6               # section 8 rep_delay, this account's own backend default
T_2Q = 68e-9                 # section 8 CZ duration
F_CLOCK = 1e9                # conservative single-core classical op rate


def lam(p):
    return -math.log1p(-p)


def s_max(G_A, G_0, p2q, m_max=200000):
    """S_max = max over integer m of x * D_x^2 for the circuit Q^m A.

    Q^m A contains G_A + m*(2 G_A + G_0) two-qubit gates and x = 2m+1
    applications of A.  D = (1-p2q)^(gates).  Classical information per
    application of A is 4; quantum is at most 4 x D^2 (p9_bound.py).
    """
    L = lam(p2q)
    G_Q = 2 * G_A + G_0
    best, arg = 0.0, 0
    m = 0
    while m <= m_max:
        x = 2 * m + 1
        v = x * math.exp(-2.0 * L * (G_A + m * G_Q))
        if v > best:
            best, arg = v, m
        if 2.0 * L * (G_A + m * G_Q) > 60.0:
            break
        m += 1
    return best, arg


def max_G_A(p2q, G_0=0, hi=100000):
    """Largest G_A for which S_max >= 1 (bisection on the integer-m maximiser)."""
    if s_max(1, G_0, p2q)[0] < 1.0:
        return 0
    lo, h = 1, hi
    while lo < h:
        mid = (lo + h + 1) // 2
        if s_max(mid, G_0, p2q)[0] >= 1.0:
            lo = mid
        else:
            h = mid - 1
    return lo


def main():
    circ = json.load(open(os.path.join(RESD, "p9_circuit.json")))
    tgt = json.load(open(os.path.join(RESD, "p9_target.json")))
    out = {}

    # ==================================================================
    # A. assumption-free random-bit bound
    # ==================================================================
    A = {}
    for tag, p2q in (("measured", P2Q_MEASURED), ("calibrated", P2Q_CALIBRATED),
                     ("hypothetical_1e-4", 1e-4), ("hypothetical_1e-6", 1e-6)):
        g = max_G_A(p2q, G_0=0)
        A[tag] = dict(p_2q=p2q, max_G_A_for_S_ge_1=g, max_random_bits_R=2 * g,
                      closed_form_G_A=1.0 / (2 * math.e * lam(p2q)))
    out["random_bit_bound"] = A

    ocm = tgt["oracle_cost_measured"]
    R_bits = {}
    for b in (1, 8, 16, 32, 53):
        R_bits[str(b)] = ocm["gaussians_per_replication"] * b
    out["problem7_oracle_random_bits"] = dict(
        gaussians_per_replication=ocm["gaussians_per_replication"],
        random_bits_at_b=R_bits,
        min_G_A_from_LB1={k: v / 2 for k, v in R_bits.items()})

    # ==================================================================
    # B. reversible cost of the actual problem-7 Model-M null oracle
    # ==================================================================
    n_bars = ocm["n_bars"]
    n_g = ocm["gaussians_per_replication"]
    # operation inventory, read off the source of p7_rp_lib.simulate_modelM,
    # Prefix, anchor_stats:
    #   normals      : n_g inverse-CDF evaluations (3 mul + 3 add + 64-entry QROM)
    #   dPB, cumsum  : n mul + 2n add
    #   OU lfilter   : n mul + n add
    #   Prefix       : 12 arrays of length n, ~1 mul + 1 add per element
    #   anchors      : 167 x 4 x ~60 flops  (negligible, kept for completeness)
    n_anch = ocm["n_anchors"]
    muls = 3 * n_g + n_bars + n_bars + 12 * n_bars
    adds = 3 * n_g + 2 * n_bars + n_bars + 12 * n_bars
    qrom = 64 * n_g
    flops = muls + adds + 60 * n_anch * 4
    tiers = {}
    tiers["tier0_one_2q_gate_per_flop"] = dict(
        note="absurdly generous floor; no reversible circuit can beat it",
        G_A=float(flops))
    for b in (16, 32, 53):
        and_mul, and_add = b * b, b
        tiers[f"tier1_gidney_floor_b{b}"] = dict(
            note="2 CX per AND; add = b ANDs; multiply = b^2 ANDs; "
                 "uncomputation free (measurement-based)",
            G_A=float(2 * (muls * and_mul + adds * and_add + qrom)))
        tiers[f"tier2_toffoli6cx_b{b}"] = dict(
            note="Toffoli = 6 CX; multiply = 2 b^2 Toffoli; add = b Toffoli; "
                 "Bennett uncomputation factor 2",
            G_A=float(2 * 6 * (muls * 2 * and_mul + adds * and_add + qrom)))
    out["problem7_oracle_gate_tiers"] = dict(
        n_bars=n_bars, n_anchors=n_anch, multiplies=muls, adds=adds,
        qrom_toffoli=qrom, classical_flops=flops, tiers=tiers)

    qub = {}
    for b in (16, 32, 53):
        qub[str(b)] = dict(randomness_qubits=n_g * b,
                           workspace_qubits_generous=32 * 64,
                           total=n_g * b + 32 * 64)
    out["problem7_oracle_qubits"] = qub

    # survival of ONE application of A, and the p_2q that would be needed
    surv = {}
    for name, t in tiers.items():
        G = t["G_A"]
        surv[name] = dict(
            G_A=G,
            survival_measured=math.exp(-lam(P2Q_MEASURED) * G),
            survival_calibrated=math.exp(-lam(P2Q_CALIBRATED) * G),
            p2q_for_survival_1_over_e=1.0 - math.exp(-1.0 / G),
            p2q_for_S_max_ge_1=1.0 - math.exp(-1.0 / (2 * math.e * G)))
    out["problem7_oracle_survival"] = surv

    # ==================================================================
    # C. the admissible-oracle set, from MEASURED CZ counts
    # ==================================================================
    adm = []
    for tag, p2q in (("measured", P2Q_MEASURED), ("calibrated", P2Q_CALIBRATED),
                     ("hypothetical_1e-4", 1e-4), ("hypothetical_1e-6", 1e-6)):
        row = dict(which=tag, p_2q=p2q)
        for s in circ["cz_scaling"]:
            n = s["n_qubits"]
            G0 = s["cz_S0_steelman_floor"]
            row[f"S_max_k{s['k']}_alltoall"] = s_max(s["cz_A_alltoall"], G0, p2q)[0]
            row[f"S_max_k{s['k']}_heavyhex"] = s_max(s["cz_A_heavyhex"],
                                                     s["cz_Q_heavyhex"]
                                                     - 2 * s["cz_A_heavyhex"], p2q)[0]
        row["max_G_A_G0_10"] = max_G_A(p2q, G_0=10)
        adm.append(row)
    out["admissible_oracles"] = adm

    # invert the measured CZ-per-controlled-phase law to the largest (k, b)
    cz_per_cp = circ["cz_per_cp_alltoall"]
    cz_per_cp_hh = circ["cz_per_cp_heavyhex"]
    fits = []
    for tag, p2q in (("measured", P2Q_MEASURED), ("calibrated", P2Q_CALIBRATED),
                     ("hypothetical_1e-4", 1e-4), ("hypothetical_1e-6", 1e-6)):
        budget = max_G_A(p2q, G_0=10)
        best = None
        best_hh = None
        for k in range(1, 20000):
            # b must hold the statistic: with the CHEAPEST non-degenerate weights
            # (all c_i = 1) the sum reaches k, and build_A needs 2^(b-1) > sum,
            # i.e. b = ceil(log2(k+1)) + 1.  Any real test needs at least this.
            b = int(math.ceil(math.log2(k + 1))) + 1
            cp = k * b + b * (b - 1)
            if cz_per_cp * cp <= budget and (best is None or k > best[0]):
                best = (k, b, cp)
            if cz_per_cp_hh * cp <= budget and (best_hh is None or k > best_hh[0]):
                best_hh = (k, b, cp)
        fits.append(dict(which=tag, p_2q=p2q, cz_budget_G_A=budget,
                         largest_perm_test_alltoall=best,
                         largest_perm_test_routed=best_hh,
                         log10_randomisations_alltoall=(best[0] * math.log10(2.0))
                         if best else None,
                         log10_randomisations_routed=(best_hh[0] * math.log10(2.0))
                         if best_hh else None))
    out["largest_admissible_permutation_test"] = fits

    # ==================================================================
    # D. wall clock, with the MEASURED gate-to-flop ratio
    # ==================================================================
    # the smallest honest oracle: k weights => k adds + 1 comparison classically
    ratios = []
    for s in circ["cz_scaling"]:
        F = s["k"] + 1
        ratios.append(dict(k=s["k"], classical_ops=F,
                           cz_A_alltoall=s["cz_A_alltoall"],
                           cz_A_heavyhex=s["cz_A_heavyhex"],
                           ratio_alltoall=s["cz_A_alltoall"] / F,
                           ratio_heavyhex=s["cz_A_heavyhex"] / F))
    med_free = sorted(r["ratio_alltoall"] for r in ratios)[len(ratios) // 2]
    med_hh = sorted(r["ratio_heavyhex"] for r in ratios)[len(ratios) // 2]

    def phi(p2q, t_rep=T_REP, f_clock=F_CLOCK, gate_per_flop=1.0):
        return (2 * math.e * p2q * f_clock * (2 * p2q * t_rep + T_2Q)) * gate_per_flop

    P = []
    for tag, p2q in (("measured", P2Q_MEASURED), ("calibrated", P2Q_CALIBRATED)):
        for tr, trn in ((T_REP, "250us rep_delay"), (5e-6, "5us active reset")):
            P.append(dict(which=tag, p_2q=p2q, reset=trn,
                          Phi_survey_assumption_G_eq_F=phi(p2q, tr),
                          Phi_with_measured_gate_per_flop_alltoall=phi(p2q, tr,
                                                                       gate_per_flop=med_free),
                          Phi_with_measured_gate_per_flop_routed=phi(p2q, tr,
                                                                     gate_per_flop=med_hh)))
    out["wall_clock"] = dict(gate_per_flop=ratios,
                             median_gate_per_flop_alltoall=med_free,
                             median_gate_per_flop_heavyhex=med_hh,
                             Phi=P,
                             reset_term_ns=2 * P2Q_MEASURED * T_REP * 1e9,
                             gate_term_ns=T_2Q * 1e9,
                             reset_over_gate=2 * P2Q_MEASURED * T_REP / T_2Q)

    # ==================================================================
    # E. corrections to the survey's own arithmetic
    # ==================================================================
    # (E1) the survey's table 5.2 sets gamma = 1-(1-p2q)^G with G = two-qubit
    #      gates per GROVER ITERATE, but its Fisher derivation defines gamma as
    #      the decay per APPLICATION OF A (x = 2m+1 counts A's, not Q's).  Those
    #      differ by a factor 2.  (E2) it uses a probability where the model
    #      needs an exponent.  Both corrections FAVOUR the quantum side.
    G = 106
    gamma_survey = 1 - (1 - P2Q_MEASURED) ** G
    out["survey_corrections"] = dict(
        G_two_qubit_gates=G,
        gamma_as_survey_computed=gamma_survey,
        S_max_as_survey_reported=1.0 / (2 * math.e * gamma_survey),
        gamma_per_A_application_exponent=lam(P2Q_MEASURED) * (G / 2.0),
        S_max_corrected=1.0 / (2 * math.e * lam(P2Q_MEASURED) * (G / 2.0)),
        note="both corrections make S_max LARGER; the verdict is unchanged "
             "because the shortfall is orders of magnitude, not factors of 2")

    with open(os.path.join(RESD, "p9_oracle.json"), "w") as fh:
        json.dump(out, fh, indent=1, default=float)

    # ------------------------- console -------------------------
    print("A. assumption-free random-bit budget for ANY QAE oracle:")
    for k, v in A.items():
        print(f"   p_2q={v['p_2q']:.2e} -> G_A <= {v['max_G_A_for_S_ge_1']:6d} CZ "
              f"-> at most {v['max_random_bits_R']:6d} random bits per sample")
    print(f"   problem-7 null oracle draws {n_g:,} Gaussians = "
          f"{R_bits['32']:,} random bits at 32 bits each")
    print(f"   -> G_A >= {R_bits['32']//2:,} CZ by (LB1) alone, against a budget of "
          f"{A['measured']['max_G_A_for_S_ge_1']}")
    print("B. reversible cost of the actual oracle:")
    for k, v in surv.items():
        print(f"   {k:32s} G_A={v['G_A']:.3e} CZ  survival(measured)="
              f"{v['survival_measured']:.3e}  needs p_2q<={v['p2q_for_S_max_ge_1']:.2e}")
    for b, v in qub.items():
        print(f"   qubits at {b} bits/variate: {v['total']:,}")
    print("C. largest permutation test that admits ANY speedup:")
    for f in fits:
        print(f"   {f['which']:18s} G_A budget {f['cz_budget_G_A']:5d} CZ -> "
              f"all-to-all k={f['largest_perm_test_alltoall']}, "
              f"routed k={f['largest_perm_test_routed']}")
    print("D. wall clock:")
    print(f"   measured CZ per classical op (median): all-to-all {med_free:.1f}, "
          f"routed {med_hh:.1f}")
    for p in P:
        print(f"   {p['which']:11s} {p['reset']:18s} Phi(survey)={p['Phi_survey_assumption_G_eq_F']:9.2f}"
              f"  Phi(measured G/F, routed)={p['Phi_with_measured_gate_per_flop_routed']:11.1f}")
    print(f"   reset term {out['wall_clock']['reset_term_ns']:.0f} ns vs gate term "
          f"{out['wall_clock']['gate_term_ns']:.0f} ns "
          f"({out['wall_clock']['reset_over_gate']:.0f}x)")
    sc = out["survey_corrections"]
    print(f"E. survey section 5.2 convention: S_max reported {sc['S_max_as_survey_reported']:.3f}, "
          f"corrected {sc['S_max_corrected']:.3f} (still < 1)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
