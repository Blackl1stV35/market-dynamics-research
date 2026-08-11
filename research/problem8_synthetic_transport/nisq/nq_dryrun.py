"""GATE 2/3 -- noiseless and NOISY local dry run of the exact hardware payload.

Runs the circuit that will be submitted, on Aer, twice:
  * noiseless, at the planned shot count  -> the shot-noise FLOOR.  On 2^13
    outcomes even a perfect device shows a large raw TV distance, so the floor
    is what any hardware number has to be read against.
  * with the ibm_marrakesh noise model    -> the DRY-RUN PREDICTION.

Primary readout is NOT raw TV distance.  It is the depolarizing fraction

    p_meas(s') = (1 - lam) Q(s'|s0) + lam / 2^n ,

estimated two ways (a linear XEB-style estimator and the 1-parameter MLE).
That choice is forced by the physics of the experiment, not by convenience:
Layden's chain is exactly correct for ANY symmetric proposal, so noise cannot
bias it -- it can only slow it down -- and the global depolarizing limit is
exactly the mixture above, which nq_kernels.quantum_chain_gap already accepts as
``p_depol``.  So one scalar measured on hardware converts directly into a
rigorous statement about the hardware chain's mixing time versus the classical
samplers.  ``lam`` is also shot-efficient in a way TV distance is not.

Writes results/dryrun_<gamma>_<t>.json.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.circuit import Delay
from qiskit_aer import AerSimulator
from qiskit_aer.noise import RelaxationNoisePass
from scipy.optimize import minimize_scalar

import nq_circuit as C
import nq_kernels as K
import nq_noise as NZ
import nq_validate_circuit as V

RESULTS = Path(__file__).resolve().parent / "results"
N = C.N_Q
D = 1 << N
BASIS = ["cz", "rz", "sx", "x", "id"]


# --------------------------------------------------------------------------
# estimators
# --------------------------------------------------------------------------

def lam_xeb(q: np.ndarray, counts_vec: np.ndarray) -> tuple[float, float]:
    """Linear (unbiased) estimator of the depolarizing fraction, and its SE.

    E[q(s)] under p = (1-lam) q + lam/D  is  (1-lam) C + lam/D  with C = sum q^2,
    so  lam = (C - E[q(s)]) / (C - 1/D).
    """
    n_sh = counts_vec.sum()
    p_hat = counts_vec / n_sh
    Cq = float((q ** 2).sum())
    m = float((q * p_hat).sum())
    denom = Cq - 1.0 / D
    lam = (Cq - m) / denom
    var = float((p_hat * q ** 2).sum() - m ** 2)
    se = float(np.sqrt(max(var, 0.0) / n_sh) / abs(denom))
    return float(lam), se


def lam_mle(q: np.ndarray, counts_vec: np.ndarray) -> float:
    nz = counts_vec > 0
    qn, cn = q[nz], counts_vec[nz].astype(float)

    def nll(l):
        l = min(max(l, 0.0), 1.0)
        return -float((cn * np.log((1 - l) * qn + l / D + 1e-300)).sum())

    return float(minimize_scalar(nll, bounds=(0.0, 1.0), method="bounded",
                                 options={"xatol": 1e-6}).x)


def tvd(p, q):
    return 0.5 * float(np.abs(p - q).sum())


def fidelity(p, q):
    return float(np.sum(np.sqrt(np.clip(p, 0, None) * np.clip(q, 0, None))) ** 2)


def escape_rate(E: np.ndarray, s0: int, w: np.ndarray) -> tuple[float, float]:
    """Metropolis escape rate from s0 under a proposal distribution w, and its SE.

        eps(s0) = sum_{s' != s0} w(s') min(1, exp(-(E_s' - E_s0)))

    This is the ONE quantity the hardware can measure with NO model assumption:
    every shot contributes min(1, e^{-dE}) (or 0 if it returned s0), so the
    sample mean is unbiased whatever the noise channel is.  It matters because
    of the standard variational bound with test function f = 1_{s0}:

        gap  <=  eps(s0) / (1 - pi(s0))

    for any chain reversible w.r.t. pi.  So a measured escape rate converts
    into a RIGOROUS UPPER BOUND on the hardware chain's spectral gap, directly
    comparable to the classical baselines' exact gaps -- without assuming the
    noise is depolarizing.
    """
    # acceptance of a move s0 -> s' is min(1, exp(-(E_s' - E_s0))), i.e.
    # exp(min(0, E_s0 - E_s')).  Writing the difference the other way round makes
    # every UPHILL move accept with probability 1, which silently reports
    # escape ~ 1 from the Gibbs mode -- the self-check in ``_sanity`` below
    # catches exactly that.
    acc = np.exp(np.minimum(E[s0] - E, 0.0))
    acc[s0] = 0.0
    eps = float((w * acc).sum())
    var = float((w * acc ** 2).sum() - eps ** 2)
    return eps, max(var, 0.0)


def _sanity_escape(E: np.ndarray, pi: np.ndarray) -> dict:
    """Self-check with a proposal that is uniform over all states.

    From the GLOBAL ENERGY MINIMUM every move is uphill, so the escape rate must
    equal mean_s exp(-(E_s - E_min)) -- a small number.  From the global MAXIMUM
    every move is downhill, so it must equal (2^n - 1)/2^n ~ 1.  If the sign of
    the acceptance is flipped these two swap, which is unmissable.
    """
    lo, hi = int(np.argmin(E)), int(np.argmax(E))
    u = np.full(E.size, 1.0 / E.size)
    e_lo, _ = escape_rate(E, lo, u)
    e_hi, _ = escape_rate(E, hi, u)
    ref_lo = float((np.exp(-(E - E[lo])).sum() - 1.0) / E.size)
    # stronger check: on a small random instance the escape rate must equal
    # 1 - P(s,s) from nq_kernels' independently written Metropolis construction.
    import nq_exact as X
    ns = 8
    rng = np.random.default_rng(1)
    fs = rng.normal(0, 0.3, ns)
    Js = np.zeros((ns, ns))
    for i in range(ns):
        for jj in range(i + 1, ns):
            Js[i, jj] = Js[jj, i] = rng.normal(0, 0.25)
    ks = np.arange(1 << ns)
    Ss = 2.0 * ((ks[:, None] >> np.arange(ns)[None, :]) & 1) - 1.0
    Es = -(Ss @ fs) - 0.5 * np.einsum("ki,ij,kj->k", Ss, Js, Ss)
    Q = X.proposal_Q_frugal(Es, ns, 0.6, 2.0, K.alpha_scale(fs, Js), block=32)
    Sm = K._metropolis_symmetrised(Q.copy(), Es)
    dev = max(abs(escape_rate(Es, s, Q[s].astype(np.float64))[0]
                  - (1.0 - float(Sm[s, s]))) for s in (0, 5, 41, 200, 255))
    return {"escape_from_energy_min": e_lo, "expected_from_energy_min": ref_lo,
            "escape_from_energy_max": e_hi,
            "expected_from_energy_max": (E.size - 1) / E.size,
            "max_dev_vs_nq_kernels_1_minus_Pss": float(dev),
            "PASS": bool(abs(e_lo - ref_lo) < 1e-9
                         and abs(e_hi - (E.size - 1) / E.size) < 1e-9
                         and dev < 1e-6)}


# --------------------------------------------------------------------------

def build_payload(f, J, gamma, t, alpha, target):
    """Transpile + ASAP-schedule the line circuit onto the marrakesh Target."""
    qc, perm = C.line_circuit(f, J, gamma, t, alpha, measure=True)
    qt = transpile(qc, target=target, basis_gates=BASIS, optimization_level=3,
                   seed_transpiler=7)
    sched = transpile(qt, target=target, scheduling_method="asap",
                      optimization_level=0)
    return qc, qt, sched, perm


def circuit_duration_s(sched: QuantumCircuit, target) -> float:
    try:
        return float(sched.estimate_duration(target, unit="s"))
    except Exception:
        dt = float(target.dt)
        return float(sum(i.operation.duration for i in sched.data
                         if getattr(i.operation, "duration", None)) * 0) or dt


def main(gamma: float, t: float, shots: int = 20000, n_states: int = 4):
    d = np.load(RESULTS / "target_model.npz")
    f, J, E, pi = d["f"], d["J"], d["E"], d["pi"]
    alpha = K.alpha_scale(f, J)

    snap = NZ.load_snapshot()
    target, order = NZ.build_target(snap)
    noise = NZ.build_noise_model(snap, order, target)
    asym = NZ.readout_asymmetry(snap, order)

    qc, qt, sched, perm = build_payload(f, J, gamma, t, alpha, target)
    dur = circuit_duration_s(sched, target)

    # op_types=Delay ONLY: relaxation during gates is already inside the
    # basic_device_gate_errors channels, so applying it to every instruction
    # would double-count it.  This adds the IDLE decoherence that ASAP
    # scheduling exposes and that a gate-only noise model silently omits.
    relax = RelaxationNoisePass(
        t1s=[target.qubit_properties[q].t1 for q in range(N)],
        t2s=[target.qubit_properties[q].t2 for q in range(N)],
        dt=target.dt, op_types=Delay)

    rep = {
        "gamma": gamma, "t": t, "alpha": float(alpha), "shots_per_state": shots,
        "backend_snapshot": snap["backend"], "snapshot_utc": snap["fetched_utc"],
        "physical_line_order": order,
        "counts": {k: int(v) for k, v in qt.count_ops().items()},
        "depth": int(qt.depth()),
        "cz_depth": int(qt.depth(lambda i: i.operation.name == "cz")),
        "scheduled_duration_s": dur,
        "readout_asymmetry": {k: v for k, v in asym.items() if not isinstance(v, np.ndarray)},
        "escape_rate_self_check": _sanity_escape(E, pi),
    }
    if not rep["escape_rate_self_check"]["PASS"]:
        raise SystemExit("escape-rate self-check failed: " +
                         json.dumps(rep["escape_rate_self_check"]))

    # Use the SAME states the hardware job will use: the ones that make the
    # variational gap bound tightest (nq_noise_curve).  A dry run on different
    # states would predict a different experiment.
    nc = RESULTS / "noise_curve.json"
    if nc.is_file():
        cand = json.loads(nc.read_text())["exact_escape_rate"]["argmin_states"]
        states = cand[:n_states]
        rep["state_source"] = "noise_curve argmin of eps(s)/(1-pi(s))"
    else:
        states = V.pick_states(pi)[:n_states]
        rep["state_source"] = "generic picks (noise_curve.json absent)"
    sim_clean = AerSimulator(method="statevector")
    sim_noisy = AerSimulator(method="statevector", noise_model=noise)

    rows = []
    raw = {}   # raw shot histograms, saved so a change of ESTIMATOR never costs
               # a re-simulation -- and so the same is true of the hardware run
    for s0 in states:
        q = C.exact_column(f, J, gamma, t, alpha, s0)
        prep = QuantumCircuit(N, N)
        for p_line, site in enumerate(V.START_PERM):
            if (s0 >> site) & 1:
                prep.x(p_line)
        job = transpile(prep.compose(qc), target=target, basis_gates=BASIS,
                        optimization_level=3, seed_transpiler=7)
        job_s = transpile(job, target=target, scheduling_method="asap",
                          optimization_level=0)
        job_s = relax(job_s)

        t0 = time.time()
        c_clean = sim_clean.run(job, shots=shots, seed_simulator=101).result().get_counts()
        c_noisy = sim_noisy.run(job_s, shots=shots, seed_simulator=202).result().get_counts()
        el = time.time() - t0

        v_clean = np.zeros(D); v_noisy = np.zeros(D)
        for key, cnt in c_clean.items():
            v_clean[int(key.replace(" ", ""), 2)] += cnt
        for key, cnt in c_noisy.items():
            v_noisy[int(key.replace(" ", ""), 2)] += cnt

        raw[f"clean_{s0}"] = v_clean.astype(np.int32)
        raw[f"noisy_{s0}"] = v_noisy.astype(np.int32)
        lam_c, se_c = lam_xeb(q, v_clean)
        lam_n, se_n = lam_xeb(q, v_noisy)
        eps_exact, _ = escape_rate(E, s0, q)
        eps_c, var_c = escape_rate(E, s0, v_clean / shots)
        eps_n, var_n = escape_rate(E, s0, v_noisy / shots)
        denom = 1.0 - float(pi[s0])

        def blk(lx, sx, lm, tv, fi, eps, var):
            return {"tvd": tv, "fidelity": fi, "lam_xeb": lx, "lam_xeb_se": sx,
                    "lam_mle": lm,
                    "lam_xeb_minus_mle": lx - lm,
                    "escape_rate": eps,
                    "escape_rate_se": float(np.sqrt(var / shots)),
                    "gap_upper_bound": eps / denom,
                    "gap_upper_bound_se": float(np.sqrt(var / shots)) / denom}

        rows.append({
            "state": int(s0), "pi": float(pi[s0]),
            "collision_prob_sum_q2": float((q ** 2).sum()),
            "self_return_Q_ss": float(q[s0]),
            "exact_escape_rate": eps_exact,
            "exact_gap_upper_bound": eps_exact / denom,
            "noiseless": blk(lam_c, se_c, lam_mle(q, v_clean),
                             tvd(v_clean / shots, q), fidelity(v_clean / shots, q),
                             eps_c, var_c),
            "noisy": blk(lam_n, se_n, lam_mle(q, v_noisy),
                         tvd(v_noisy / shots, q), fidelity(v_noisy / shots, q),
                         eps_n, var_n),
            "sim_seconds": round(el, 1),
        })
        print(json.dumps(rows[-1], indent=1), flush=True)

    lam_n_all = np.array([r["noisy"]["lam_mle"] for r in rows])
    lam_c_all = np.array([r["noiseless"]["lam_mle"] for r in rows])
    rep["per_state"] = rows
    rep["summary"] = {
        "noiseless_lam_mle_mean": float(lam_c_all.mean()),
        "noiseless_lam_mle_max": float(lam_c_all.max()),
        "noisy_lam_mle_mean": float(lam_n_all.mean()),
        "noisy_lam_mle_sd": float(lam_n_all.std(ddof=1)) if len(lam_n_all) > 1 else 0.0,
        "noisy_lam_xeb_mean": float(np.mean([r["noisy"]["lam_xeb"] for r in rows])),
        "noisy_tvd_mean": float(np.mean([r["noisy"]["tvd"] for r in rows])),
        "noiseless_tvd_mean_SHOT_FLOOR": float(np.mean([r["noiseless"]["tvd"] for r in rows])),
        "noisy_fidelity_mean": float(np.mean([r["noisy"]["fidelity"] for r in rows])),
        "noiseless_fidelity_mean_SHOT_FLOOR": float(
            np.mean([r["noiseless"]["fidelity"] for r in rows])),
        "depolarizing_model_misfit_max_abs_xeb_minus_mle": float(
            np.max([abs(r["noisy"]["lam_xeb_minus_mle"]) for r in rows])),
        "exact_gap_upper_bound_min": float(
            np.min([r["exact_gap_upper_bound"] for r in rows])),
        "noisy_gap_upper_bound_min": float(
            np.min([r["noisy"]["gap_upper_bound"] for r in rows])),
        "noisy_gap_upper_bound_min_se": float(
            rows[int(np.argmin([r["noisy"]["gap_upper_bound"] for r in rows]))]
            ["noisy"]["gap_upper_bound_se"]),
    }
    print(json.dumps(rep["summary"], indent=1))
    (RESULTS / f"dryrun_g{gamma}_t{t}.json").write_text(json.dumps(rep, indent=1),
                                                        encoding="utf-8")
    np.savez_compressed(RESULTS / f"dryrun_counts_g{gamma}_t{t}.npz", **raw)
    return rep


if __name__ == "__main__":
    g = float(sys.argv[1]) if len(sys.argv) > 1 else 0.4
    tt = float(sys.argv[2]) if len(sys.argv) > 2 else 8.0
    sh = int(sys.argv[3]) if len(sys.argv) > 3 else 20000
    main(g, tt, sh)
