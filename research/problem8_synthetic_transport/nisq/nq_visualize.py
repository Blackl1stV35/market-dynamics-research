"""Visualize the real ibm_marrakesh hardware run (job d9tm50ntfhrs73du5qq0).

Purely a reporting/documentation script -- it computes nothing new and feeds
no downstream gate.  It renders four PNGs into results/figures/ straight from
files nq_fetch.py / nq_backend_snapshot.py already wrote:

  1. quantum_circuit.png        the exact 13-qubit circuit that ran (via
                                 nq_circuit.line_circuit, same call nq_submit
                                 used), drawn with Qiskit's matplotlib backend.
  2. quantum_device_topology.png the 156-qubit chip's real coupling graph
                                 (device_edges), with the 13-qubit physical
                                 path used on this job highlighted.
  3. quantum_real_histogram.png the actual 20,000-shot outcome counts for the
                                 primary circuit, top 25 bitstrings by count.
  4. quantum_calibration.png    real per-qubit readout/T1 for the 13 qubits
                                 used, plus the device-wide 2-qubit gate error
                                 distribution (176 real couplings, minus 6
                                 flagged dead at error==1.0).

The device-wide topology/calibration numbers came from `backend_snapshot_*`,
which only records full per-qubit detail (T1/T2/readout) for the pre-selected
13-qubit subgraph -- not all 156 qubits -- so panels 1-2 of the calibration
figure are per-qubit bars over those 13, not a chip-wide histogram; only the
2-qubit-error panel and the topology graph are genuinely chip-wide.

No credentials or network access are touched -- everything here is already
on disk under results/.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import json
import sys

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
FIGURES = RESULTS / "figures"

sys.path.insert(0, str(HERE))
import nq_circuit as NC  # noqa: E402


def load():
    model = np.load(RESULTS / "target_model.npz")
    job = json.loads((RESULTS / "hw_job.json").read_text())
    snap = json.loads((RESULTS / "backend_snapshot_ibm_marrakesh.json").read_text())
    counts = np.load(RESULTS / "hw_counts.npz")
    return model, job, snap, counts


def plot_circuit(model, job, out):
    f, J = model["f"], model["J"]
    qc, _ = NC.line_circuit(f, J, gamma=0.6, t=2.0, alpha=1.0, measure=True, barriers=True)
    fig = qc.draw("mpl", fold=40, style={"name": "iqp"})
    fig.suptitle(
        f"Real circuit run on ibm_marrakesh (job {job['job_id']})\n"
        "13-qubit Layden quantum-sampling kernel, gamma=0.6, t=2.0",
        fontsize=11,
    )
    fig.savefig(out, dpi=150, bbox_inches="tight")
    plt.close(fig)


def plot_topology(job, snap, out):
    layout = job["initial_layout"]
    n_qubits = snap["num_qubits_device"]
    device_edges = snap["device_edges"]  # "a_b" -> float error, all 176 real chip couplings
    edge_pairs = [tuple(map(int, k.split("_"))) for k in device_edges.keys()]

    # No real (x, y) chip coordinates are in the snapshot, so lay qubits out
    # on a plain grid sized to the qubit count -- an index, not a claim about
    # heavy-hex geometry. The red path IS real: consecutive entries in
    # `layout` are the actual physically-coupled qubits nq_hw_plan routed on.
    side = int(np.ceil(np.sqrt(n_qubits)))
    xs = [i % side for i in range(n_qubits)]
    ys = [-(i // side) for i in range(n_qubits)]

    fig, ax = plt.subplots(figsize=(10, 10))
    for a, b in edge_pairs:
        if a < n_qubits and b < n_qubits:
            ax.plot([xs[a], xs[b]], [ys[a], ys[b]], color="#dddddd", lw=0.7, zorder=1)
    ax.scatter(xs, ys, s=25, color="#4477aa", zorder=2)
    used_xs, used_ys = [xs[q] for q in layout], [ys[q] for q in layout]
    ax.plot(used_xs, used_ys, color="#d62728", lw=2.5, zorder=3, alpha=0.6)
    ax.scatter(used_xs, used_ys, s=170, color="#d62728", zorder=4,
               label="qubits used in this run (in path order)")
    for q in layout:
        ax.annotate(str(q), (xs[q], ys[q]), fontsize=7, ha="center", va="center",
                    color="white", zorder=5)
    ax.set_title(
        f"ibm_marrakesh -- real {n_qubits}-qubit device, {len(edge_pairs)} real 2-qubit couplings\n"
        f"red path = the 13 physical qubits actually used, job {job['job_id']}"
    )
    ax.legend(loc="upper right")
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(out, dpi=150, bbox_inches="tight")
    plt.close(fig)


def plot_histogram(job, counts, out, tag="primary_s3585_g0.6_t2.0", top_k=25):
    primary = counts[tag]
    order = np.argsort(primary)[::-1][:top_k]
    labels = [format(i, "013b") for i in order]
    vals = primary[order]
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.bar(range(top_k), vals, color="#2ca02c")
    ax.set_xticks(range(top_k))
    ax.set_xticklabels(labels, rotation=90, fontsize=7)
    ax.set_ylabel("shot count (of 20,000)")
    ax.set_title(
        f"REAL ibm_marrakesh hardware output -- top {top_k} measured bitstrings\n"
        f"circuit: {tag}, job {job['job_id']}"
    )
    fig.savefig(out, dpi=150, bbox_inches="tight")
    plt.close(fig)


def plot_calibration(job, snap, out):
    layout = job["initial_layout"]
    qubits = snap["qubits"]              # only the 13 pre-selected qubits, keyed by index string
    device_edges = snap["device_edges"]  # all 176 real chip couplings, flat float error
    used_edges = snap["edges"]           # the 12 edges on the path actually used

    two_q = list(device_edges.values())
    n_broken = sum(1 for v in two_q if v >= 0.999)
    two_q_clean = [v for v in two_q if v < 0.999]
    used_two_q = [e["error"] for e in used_edges.values()]

    qubit_labels = [str(q) for q in layout]
    readout_by_qubit = [qubits[str(q)]["readout_error"] for q in layout]
    t1_by_qubit = [qubits[str(q)]["T1_s"] * 1e6 for q in layout]

    fig, axes = plt.subplots(1, 3, figsize=(15, 4))

    axes[0].bar(qubit_labels, readout_by_qubit, color="#ff7f0e", alpha=0.85)
    axes[0].axhline(snap["device_median"]["readout_error"], color="#333333", ls="--", lw=1,
                     label=f"chip-wide median = {snap['device_median']['readout_error']:.4f}")
    axes[0].set_title("Readout error, the 13 qubits used\n(bar per physical qubit)")
    axes[0].set_xlabel("physical qubit index")
    axes[0].set_ylabel("error rate")
    axes[0].legend(fontsize=8)

    axes[1].bar(qubit_labels, t1_by_qubit, color="#2ca02c", alpha=0.85)
    axes[1].set_title("T1 relaxation time, the 13 qubits used")
    axes[1].set_xlabel("physical qubit index")
    axes[1].set_ylabel("microseconds")

    axes[2].hist(two_q_clean, bins=25, color="#9467bd", alpha=0.8,
                 label=f"{len(two_q_clean)} working couplings\n({n_broken} flagged dead/error=1.0, excluded)")
    for v in used_two_q:
        axes[2].axvline(v, color="#d62728", lw=1.3)
    axes[2].set_title("2-qubit gate error, all 156-qubit chip\n(red lines: couplings used)")
    axes[2].set_xlabel("error rate")
    axes[2].legend(fontsize=8)

    fig.suptitle(
        f"ibm_marrakesh real calibration, fetched {snap['fetched_utc']}  |  "
        f"device median 2Q error {snap['device_median']['two_qubit_error']:.4f}, "
        f"readout {snap['device_median']['readout_error']:.4f}"
    )
    fig.tight_layout()
    fig.savefig(out, dpi=150, bbox_inches="tight")
    plt.close(fig)


def main():
    FIGURES.mkdir(exist_ok=True)
    model, job, snap, counts = load()
    plot_circuit(model, job, FIGURES / "quantum_circuit.png")
    plot_topology(job, snap, FIGURES / "quantum_device_topology.png")
    plot_histogram(job, counts, FIGURES / "quantum_real_histogram.png")
    plot_calibration(job, snap, FIGURES / "quantum_calibration.png")
    print(f"wrote 4 figures to {FIGURES}")


if __name__ == "__main__":
    main()
