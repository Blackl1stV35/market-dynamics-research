"""
Problem 9, Gate 0 -- the smallest QAE oracle that is a genuine miniature of this
repo's inference, built, verified to machine precision, and costed in CZ on the
real ibm_marrakesh coupling map.

WHY THIS ORACLE.  Every null test in problems 1-8 is a tail probability of a
statistic under a randomisation law.  The smallest exactly-solvable member of
that family is the **sign-flip (Fisher randomisation) permutation test**:

    p = 2^{-k} * #{ eps in {0,1}^k : sum_i eps_i c_i >= T }

for integer weights c_i.  It is a real inference primitive (the paired
permutation test), its amplitude is known EXACTLY by enumeration, and it has the
same structure -- draw randomness, accumulate a statistic, compare to a
threshold -- as the Model-M null of p9_target.py.  So a CZ count here is a
lower bound on any oracle this repo would actually want.

THE CIRCUIT, built as cheaply as is known how (every choice is generous to the
quantum side):

  * k "sign" qubits put in uniform superposition by H^k -- the randomness.
  * b "accumulator" qubits holding sum_i eps_i c_i in a Fourier-basis (Draper)
    adder, which is the cheapest published adder in two-qubit-gate count:
    one controlled-phase per (weight, accumulator qubit) pair, no carry chain,
    no ancillas.
  * The accumulator is PRE-LOADED with R - T where R = 2^(b-1) > sum_i c_i, so
    that "sum >= T" is exactly "the accumulator's most significant bit is 1".
    That makes the comparator FREE: no comparison circuit, no marker ancilla,
    no uncomputation.  The good subspace is a single qubit's value.

  A = H^k . load(R-T) . QFT_b . [ k*b controlled-phases ] . QFT_b^dag
  Q = A S0 A^dag S_chi,   S_chi = Z on the accumulator MSB (0 two-qubit gates),
                          S0    = I - 2|0..0><0..0| on all k+b qubits.

GATE 0 STANDARD (problem 8's): the amplitude is DEFINED by enumeration, not
approximated, so P(marker = 1) after Q^m A must equal sin^2((2m+1) theta) to
machine precision.  Any deviation is a bug, not modelling error.

Run:  python p9_circuit.py
Writes results/p9_circuit.json
"""
import itertools
import json
import math
import os

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import ZGate
from qiskit.quantum_info import Statevector
from qiskit.transpiler import CouplingMap

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RESD = os.path.join(HERE, "results")
SNAP = os.path.join(ROOT, "research", "problem8_synthetic_transport", "nisq",
                    "results", "backend_snapshot_ibm_marrakesh.json")

BASIS = ["cz", "sx", "rz", "x", "id"]


# ---------------------------------------------------------------------------
# Fourier-basis (Draper) adder, with its bit convention verified, not assumed
# ---------------------------------------------------------------------------
def qft(qc, qs):
    """Textbook QFT on qs (qs[0] = LSB of the integer), no output swaps."""
    b = len(qs)
    for j in reversed(range(b)):
        qc.h(qs[j])
        for i in range(j):
            qc.cp(math.pi / 2 ** (j - i), qs[i], qs[j])


def iqft(qc, qs):
    b = len(qs)
    for j in range(b):
        for i in reversed(range(j)):
            qc.cp(-math.pi / 2 ** (j - i), qs[i], qs[j])
        qc.h(qs[j])


def add_const(qc, qs, c, ctrl=None):
    """Add integer c (mod 2^b) to the Fourier-transformed register qs.

    Phase convention verified by verify_adder() below rather than assumed.
    """
    b = len(qs)
    for j in range(b):
        # The swap-free QFT above leaves the transform in REVERSED bit order:
        # output qubit j carries weight 2^(b-1-j).  Verified by verify_adder().
        ang = 2.0 * math.pi * c * (2 ** (b - 1 - j)) / (2 ** b)
        if ctrl is None:
            qc.p(ang, qs[j])
        else:
            qc.cp(ang, ctrl, qs[j])


def verify_adder(b=4):
    """Assert QFT . add(c) . IQFT maps |a> -> |a+c mod 2^b> for all a, c."""
    worst = 0.0
    for c in range(2 ** b):
        for a in range(2 ** b):
            qc = QuantumCircuit(b)
            for j in range(b):
                if (a >> j) & 1:
                    qc.x(j)
            qft(qc, list(range(b)))
            add_const(qc, list(range(b)), c)
            iqft(qc, list(range(b)))
            sv = Statevector.from_instruction(qc).data
            tgt = (a + c) % (2 ** b)
            worst = max(worst, abs(abs(sv[tgt]) - 1.0))
    return worst


# ---------------------------------------------------------------------------
# The oracle A
# ---------------------------------------------------------------------------
def exact_amplitude(weights, T):
    k = len(weights)
    cnt = 0
    for eps in itertools.product((0, 1), repeat=k):
        if sum(e * w for e, w in zip(eps, weights)) >= T:
            cnt += 1
    return cnt / float(2 ** k), cnt


def build_A(weights, T):
    """Returns (circuit, k, b, marker_qubit, a_exact).  Marker = accumulator MSB."""
    k = len(weights)
    tot = sum(weights)
    b = int(math.ceil(math.log2(tot + 1))) + 1          # 2^(b-1) > tot
    R = 2 ** (b - 1)
    assert R > tot, (R, tot)
    assert 0 <= T <= R, (T, R)
    n = k + b
    sign = list(range(k))
    acc = list(range(k, k + b))
    qc = QuantumCircuit(n, name="A")
    qc.h(sign)
    load = R - T
    for j in range(b):
        if (load >> j) & 1:
            qc.x(acc[j])
    qft(qc, acc)
    for i in range(k):
        add_const(qc, acc, weights[i], ctrl=sign[i])
    iqft(qc, acc)
    a, cnt = exact_amplitude(weights, T)
    return qc, k, b, acc[-1], a, cnt


def build_Q(A, n, marker):
    """Q = A S0 A^dag S_chi with S_chi = Z(marker), S0 = I - 2|0><0|."""
    qc = QuantumCircuit(n, name="Q")
    qc.z(marker)                                  # S_chi  (0 two-qubit gates)
    qc.compose(A.inverse(), range(n), inplace=True)
    qc.x(range(n))                                # S0 = X^n . MCZ . X^n
    if n == 1:
        qc.z(0)
    else:
        qc.append(ZGate().control(n - 1), list(range(n)))
    qc.x(range(n))
    qc.compose(A, range(n), inplace=True)
    return qc


def p_marker(circ, n, marker):
    sv = Statevector.from_instruction(circ).data
    probs = np.abs(sv) ** 2
    idx = np.arange(2 ** n)
    return float(probs[(idx >> marker) & 1 == 1].sum())


# ---------------------------------------------------------------------------
# device coupling map
# ---------------------------------------------------------------------------
def marrakesh_coupling():
    """The real 156-qubit heavy-hex coupling map, from problem 8's committed snapshot.

    `device_edges` is keyed "a_b" with the measured CZ error as the value.
    """
    snap = json.load(open(SNAP))
    pairs = []
    errs = []
    for key, err in snap["device_edges"].items():
        a, b = (int(v) for v in key.split("_"))
        pairs.append([a, b])
        pairs.append([b, a])
        errs.append(float(err))
    return CouplingMap(pairs), snap, errs


def cz_count(circ, coupling=None, seed=11):
    t = transpile(circ, basis_gates=BASIS, coupling_map=coupling,
                  optimization_level=3, seed_transpiler=seed)
    ops = t.count_ops()
    return int(ops.get("cz", 0)), int(t.depth()), t


def main():
    os.makedirs(RESD, exist_ok=True)
    out = {}

    # ---- adder convention, verified ----
    wa = verify_adder(4)
    out["adder_verification_max_abs_err"] = wa
    assert wa < 1e-12, wa
    print(f"Draper adder verified on all 256 (a,c) pairs at b=4: max err {wa:.2e}")

    cmap, snap, errs = marrakesh_coupling()
    out["device"] = dict(backend=snap["backend"], fetched=snap["fetched_utc"],
                         n_qubits=snap["num_qubits_device"],
                         n_edges=len(errs),
                         median_two_qubit_error=snap["device_median"]["two_qubit_error"],
                         mean_device_cz_error=float(np.mean(errs)),
                         best_decile_cz_error=float(np.quantile(errs, 0.1)))

    # ---- Gate 0: the exact-amplitude test, on a genuine permutation test ----
    cases = [
        dict(w=[1, 2, 3, 4, 5, 6], T=13),
        dict(w=[3, 1, 4, 1, 5], T=8),
        dict(w=[2, 3, 5, 7, 11, 13, 17], T=32),
    ]
    gate0 = []
    for cs in cases:
        A, k, b, marker, a_ex, cnt = build_A(cs["w"], cs["T"])
        n = k + b
        theta = math.asin(math.sqrt(a_ex))
        Q = build_Q(A, n, marker)
        rows = []
        worst = 0.0
        circ = QuantumCircuit(n)
        circ.compose(A, range(n), inplace=True)
        for m in range(0, 7):
            if m > 0:
                circ.compose(Q, range(n), inplace=True)
            p_sv = p_marker(circ, n, marker)
            p_th = math.sin((2 * m + 1) * theta) ** 2
            worst = max(worst, abs(p_sv - p_th))
            rows.append(dict(m=m, p_statevector=p_sv, p_theory=p_th,
                             abs_err=abs(p_sv - p_th)))
        # and the same test on the TRANSPILED circuit (CZ/SX/RZ/X, all-to-all)
        circ_t = transpile(QuantumCircuit(n).compose(A, range(n)),
                           basis_gates=BASIS, optimization_level=3,
                           seed_transpiler=7)
        p_t = p_marker(circ_t, n, marker)
        gate0.append(dict(weights=cs["w"], T=cs["T"], k=k, b=b, n_qubits=n,
                          marker=marker, a_exact=a_ex, count_marked=cnt,
                          theta=theta, rows=rows, max_abs_err=worst,
                          transpiled_A_p_marker=p_t,
                          transpiled_A_abs_err=abs(p_t - a_ex)))
        print(f"  k={k} b={b} n={n}  a_exact={a_ex:.10f} ({cnt}/{2**k})  "
              f"max |P_sv - sin^2((2m+1)th)| over m=0..6 = {worst:.3e}  "
              f"transpiled A err {abs(p_t - a_ex):.3e}")
    out["gate0"] = gate0
    worst_all = max(g["max_abs_err"] for g in gate0)
    out["gate0_max_abs_err"] = worst_all
    assert worst_all < 1e-12, worst_all

    # ---- CZ cost of A and of Q, routed onto real heavy-hex ----
    scaling = []
    for k in range(3, 10):
        weights = list(range(1, k + 1))
        tot = sum(weights)
        T = (tot + 1) // 2
        A, kk, b, marker, a_ex, cnt = build_A(weights, T)
        n = kk + b
        Q = build_Q(A, n, marker)
        cz_A_free, d_A_free, _ = cz_count(A)
        cz_A_hh, d_A_hh, _ = cz_count(A, cmap)
        cz_Q_free, d_Q_free, _ = cz_count(Q)
        cz_Q_hh, d_Q_hh, _ = cz_count(Q, cmap)
        cp_analytic = k * b + b * (b - 1)          # k*b adds + 2 QFTs
        # Steel-manned floor for Q: 2 x CZ(A) plus the cheapest known n-controlled
        # Z.  Gidney's measurement-based temporary-AND ladder needs n-2 AND gates
        # (2 CX each) to compute and an AND^dag that costs 0 CX, so 2(n-2) CX is
        # a floor no published construction beats.  Qiskit's ancilla-free
        # synthesis (cz_Q_alltoall) is what a real compiler emits.
        cz_Q_floor = 2 * cz_A_free + 2 * (n - 2)
        scaling.append(dict(k=kk, b=b, n_qubits=n, a_exact=a_ex,
                            cp_gates_analytic=cp_analytic,
                            cz_A_alltoall=cz_A_free, depth_A_alltoall=d_A_free,
                            cz_A_heavyhex=cz_A_hh, depth_A_heavyhex=d_A_hh,
                            cz_Q_alltoall=cz_Q_free, cz_Q_heavyhex=cz_Q_hh,
                            cz_Q_steelman_floor=cz_Q_floor,
                            cz_S0_steelman_floor=2 * (n - 2),
                            routing_overhead=cz_A_hh / max(cz_A_free, 1)))
        print(f"  k={kk:2d} b={b} n={n:2d}: CP(analytic)={cp_analytic:4d}  "
              f"CZ(A) free={cz_A_free:5d} heavy-hex={cz_A_hh:6d}  "
              f"CZ(Q) free={cz_Q_free:5d} heavy-hex={cz_Q_hh:6d}")
    out["cz_scaling"] = scaling

    # ---- fit CZ(A) ~ alpha * (k b + b(b-1)) and extrapolate ----
    x = np.array([s["cp_gates_analytic"] for s in scaling], dtype=float)
    yf = np.array([s["cz_A_alltoall"] for s in scaling], dtype=float)
    yh = np.array([s["cz_A_heavyhex"] for s in scaling], dtype=float)
    out["cz_per_cp_alltoall"] = float(np.sum(x * yf) / np.sum(x * x))
    out["cz_per_cp_heavyhex"] = float(np.sum(x * yh) / np.sum(x * x))
    print(f"  CZ per controlled-phase: all-to-all {out['cz_per_cp_alltoall']:.2f}, "
          f"routed onto ibm_marrakesh {out['cz_per_cp_heavyhex']:.2f}")

    with open(os.path.join(RESD, "p9_circuit.json"), "w") as fh:
        json.dump(out, fh, indent=1, default=float)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
