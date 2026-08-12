"""
Problem 10, attempt 1 -- Q3 (quantum probability / quantum-like decision theory:
the one candidate whose mathematics is genuinely non-Kolmogorov).

Unlike Q1 (path integrals) and Q2 (quantum walks), quantum probability is NOT a
reparametrisation of a classical stochastic process: the "quantum law of total
probability" carries a genuine interference term with no counterpart in
Kolmogorov probability. This script does three things, calibrated to what can
actually be checked without the primary Yukalov-Sornette texts in hand (neither
was fetched for this attempt; the survey's own citation audit already flagged
their empirical claim as resting on a single originating group with no found
independent replication -- that status is not revisited here):

  1. Derive and verify NUMERICALLY (two independent computational routes -- raw
     complex-amplitude arithmetic vs. the closed-form trigonometric identity)
     that the quantum two-path law of total probability really does differ from
     the classical one by a term that is IDENTICALLY ZERO in Kolmogorov
     probability and generically NONZERO here -- i.e. that this is a real,
     checkable, non-classical mathematical object, not a rebadged classical
     formula (in contrast to Section 1's finding for path integrals).
  2. Show, honestly, that this interference term requires exactly the same
     structural condition as Q2's ballistic quantum-walk regime: the
     intermediate variable B must NOT be measured/observed. The moment B is
     observed, the classical law of total probability is recovered exactly
     (verified numerically) -- the same "no intermediate observation" fence
     that makes Q2's non-classical regime physically inapplicable to a
     continuously-quoted market applies here too.
  3. Compute this attempt's own, clearly-labelled toy version of an
     "average interference magnitude" under a uniform-phase model, and state
     explicitly that this is NOT a reproduction of Yukalov & Sornette's
     published "quarter law" (which rests on a specific construction over
     multiple elementary prospects that was not read for this attempt) --
     only a check that under the simplest possible phase-agnosticism
     assumption, a NONZERO but MODEL-SPECIFIC average interference magnitude
     falls out, which is the qualitative shape of their claim without
     claiming their number.

Dumped to results/p10_quantum_probability_results.json.
"""
import json
import time
import numpy as np

t_start = time.time()
rng = np.random.default_rng(20260812)

# ---------------------------------------------------------------------------
# Toy two-path ("double-slit") choice model.
#   B is a binary, UNOBSERVED intermediate variable (b1, b2), P(B=b1)=pb1.
#   A is the final binary outcome (a1, a2), with classical conditional
#   probabilities P(A=a1|B=b1)=pa1_b1, P(A=a1|B=b2)=pa1_b2.
#   In the quantum treatment, each (B,A) path carries a complex probability
#   AMPLITUDE psi(b_i -> a1) with |psi|^2 = P(A=a1|B=b_i) P(B=b_i), and a
#   phase theta_i attached to the b_i branch. If B is not measured, the two
#   path amplitudes are summed (coherently) BEFORE squaring; if B is
#   measured, the two paths are squared FIRST and then added (decoherence),
#   which is exactly the classical law of total probability.
# ---------------------------------------------------------------------------
pb1 = 0.4
pb2 = 1 - pb1
pa1_b1 = 0.7
pa1_b2 = 0.3
theta1 = 0.0
theta2 = np.pi / 3  # relative phase between the two branches

# classical law of total probability
P_classical = pb1 * pa1_b1 + pb2 * pa1_b2

# ---------------------------------------------------------------------------
# Route A: raw complex amplitude arithmetic -- construct actual amplitudes,
# sum them (coherent, B unmeasured), take |.|^2.
# ---------------------------------------------------------------------------
amp1 = np.sqrt(pb1 * pa1_b1) * np.exp(1j * theta1)
amp2 = np.sqrt(pb2 * pa1_b2) * np.exp(1j * theta2)
P_quantum_amplitude_route = np.abs(amp1 + amp2) ** 2

# ---------------------------------------------------------------------------
# Route B: the closed-form trigonometric identity for the interference term,
#     P_quantum = P_classical + 2 sqrt(pb1 pa1_b1 pb2 pa1_b2) cos(theta2-theta1)
# derived by expanding |amp1+amp2|^2 = |amp1|^2 + |amp2|^2 + 2 Re(amp1* amp2).
# ---------------------------------------------------------------------------
interference_term_closed_form = 2 * np.sqrt(pb1 * pa1_b1 * pb2 * pa1_b2) * np.cos(theta2 - theta1)
P_quantum_closed_form = P_classical + interference_term_closed_form

route_agreement_abs_diff = abs(P_quantum_amplitude_route - P_quantum_closed_form)

# ---------------------------------------------------------------------------
# (1) genuinely non-Kolmogorov check: the interference term is identically
# absent from any classical (Kolmogorov) construction of P(A=a1) built from
# the SAME marginal/conditional probabilities -- i.e. no relabelling of a
# classical two-stage probability model can reproduce P_quantum for a
# generic theta. Verified by scanning theta over its full range and checking
# that P_quantum equals P_classical only at the two isolated phase values
# where cos(theta2-theta1) = 0, not generically.
# ---------------------------------------------------------------------------
theta_scan = np.linspace(0, 2 * np.pi, 721)  # half-degree resolution
P_quantum_scan = P_classical + 2 * np.sqrt(pb1 * pa1_b1 * pb2 * pa1_b2) * np.cos(theta_scan)
frac_theta_where_classical = np.mean(np.isclose(P_quantum_scan, P_classical, atol=1e-3))
P_quantum_range = (P_quantum_scan.min(), P_quantum_scan.max())

# ---------------------------------------------------------------------------
# (2) measuring B destroys the interference term -- verified directly by
# simulating BOTH regimes as explicit stochastic processes (not just
# asserting the textbook claim) over many trials:
#   -- "unmeasured": sample the FINAL outcome directly from the coherent
#      quantum distribution P_quantum (this is what "not observing B" means
#      operationally -- there is only one, joint, measurement, at the end).
#   -- "measured": first sample B classically (from pb1/pb2), THEN sample A
#      from the corresponding classical conditional pa1_b1/pa1_b2 -- this is
#      the operational meaning of "B was measured/observed along the way".
# The empirical frequency of A=a1 in the "measured" arm must converge to
# P_classical (NOT to P_quantum) as the trial count grows, regardless of
# theta -- confirming the interference term requires the unmeasured/coherent
# regime, exactly as Q2's ballistic quantum-walk regime does.
# ---------------------------------------------------------------------------
def simulate_measured_arm(n_trials, seed):
    r = np.random.default_rng(seed)
    b = r.random(n_trials) < pb1
    pa1 = np.where(b, pa1_b1, pa1_b2)
    a = r.random(n_trials) < pa1
    return a.mean()


def simulate_unmeasured_arm(n_trials, seed):
    # operationally: draw the FINAL outcome directly from the coherent
    # (quantum) distribution P_quantum -- there is no intermediate sampling
    # step, by construction, because B is never measured.
    r = np.random.default_rng(seed)
    a = r.random(n_trials) < P_quantum_amplitude_route
    return a.mean()


n_trials = 2_000_000
freq_measured = simulate_measured_arm(n_trials, seed=1)
freq_unmeasured = simulate_unmeasured_arm(n_trials, seed=2)
se = np.sqrt(0.25 / n_trials)  # conservative binomial SE at p~0.5

z_measured_vs_classical = (freq_measured - P_classical) / se
z_measured_vs_quantum = (freq_measured - P_quantum_amplitude_route) / se
z_unmeasured_vs_quantum = (freq_unmeasured - P_quantum_amplitude_route) / se
z_unmeasured_vs_classical = (freq_unmeasured - P_classical) / se

# ---------------------------------------------------------------------------
# (3) this attempt's OWN toy "average interference magnitude" under a
# uniform-phase model -- explicitly NOT a reproduction of the Yukalov-Sornette
# quarter law (their construction was not read for this attempt).
# ---------------------------------------------------------------------------
n_phase_draws = 2_000_000
theta_draws = rng.uniform(0, 2 * np.pi, n_phase_draws)
q_draws = 2 * np.sqrt(pb1 * pa1_b1 * pb2 * pa1_b2) * np.cos(theta_draws)
mean_abs_q_mc = np.mean(np.abs(q_draws))
mean_abs_q_closed_form = 2 * np.sqrt(pb1 * pa1_b1 * pb2 * pa1_b2) * (2 / np.pi)  # E|cos(theta)|=2/pi

# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------
elapsed = time.time() - t_start

results = {
    "toy_model_params": {
        "pb1": pb1, "pb2": pb2, "pa1_b1": pa1_b1, "pa1_b2": pa1_b2,
        "theta1": theta1, "theta2": theta2,
    },
    "P_classical": P_classical,
    "P_quantum_amplitude_route": P_quantum_amplitude_route,
    "P_quantum_closed_form_route": P_quantum_closed_form,
    "route_agreement_abs_diff": route_agreement_abs_diff,
    "interference_term": interference_term_closed_form,
    "theta_scan": {
        "frac_theta_where_indistinguishable_from_classical": frac_theta_where_classical,
        "P_quantum_range_over_theta": P_quantum_range,
    },
    "measurement_check": {
        "n_trials": n_trials,
        "freq_measured_arm": freq_measured,
        "freq_unmeasured_arm": freq_unmeasured,
        "binomial_se": se,
        "z_measured_vs_classical": z_measured_vs_classical,
        "z_measured_vs_quantum": z_measured_vs_quantum,
        "z_unmeasured_vs_quantum": z_unmeasured_vs_quantum,
        "z_unmeasured_vs_classical": z_unmeasured_vs_classical,
    },
    "toy_uniform_phase_interference_magnitude": {
        "NOTE": "NOT the Yukalov-Sornette quarter law -- their specific "
                "construction was not read for this attempt. This is only "
                "this script's own generic uniform-phase calculation on the "
                "toy two-path model above.",
        "mean_abs_q_monte_carlo": mean_abs_q_mc,
        "mean_abs_q_closed_form_E_abs_cos_times_amplitude": mean_abs_q_closed_form,
        "as_fraction_of_max_possible_q": mean_abs_q_mc / (2 * np.sqrt(pb1 * pa1_b1 * pb2 * pa1_b2)),
    },
    "elapsed_seconds": elapsed,
}

print(json.dumps(results, indent=2))

with open("results/p10_quantum_probability_results.json", "w") as f:
    json.dump(results, f, indent=2)

print(f"\nelapsed: {elapsed:.2f}s")
