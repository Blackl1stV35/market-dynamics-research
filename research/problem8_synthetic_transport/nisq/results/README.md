# results/ — what each file is

Produced by the scripts one directory up.  Nothing here contains credentials;
`backend_snapshot_*.json` and `backend_status.json` hold only public device
calibration and queue metadata.

| file | produced by | contents |
|---|---|---|
| `target_model.npz` / `.json` | `nq_model.py` | the 13-qubit RBM (W, a, b), its Ising form (f, J), all 2^13 energies and the exact Gibbs measure |
| `verify_model.json` | `nq_verify_model.py` | independent brute-force re-derivation of the above; Gate 0 |
| `backend_snapshot_ibm_marrakesh.json` | `nq_backend_snapshot.py` | real calibration of the selected 13-qubit subgraph (a PATH), incl. asymmetric readout |
| `backend_status.json` | `nq_backend_status.py` | queue depths and gate durations of the three operational Herons, 2026-08-11 |
| `scan_gamma_t.json` | `nq_scan_lite.py` | exact spectral gaps: 36-point (gamma,t) grid, the Layden randomised mixture, and the classical baselines |
| `scan.log` | `nq_scan.py` | the pre-crash partial run (3 of 36 points); kept as the audit trail |
| `scan_lite2.log` | `nq_scan_lite.py` | the resumed run that completed the grid |
| `scan_lite_interleaved_incident.log` | `nq_scan_lite.py` x3 | interleaved output of three accidentally-concurrent scans; kept because §1.1 of the design note cites it |
| `validate_circuit_g*_t*.json` | `nq_validate_circuit.py` | Gate 1: circuit vs exact kernel at three operating points |
| `dryrun_g0.6_t2.0.json` | `nq_dryrun.py` | Gates 2/3: noiseless and marrakesh-noise Aer runs at the four states the hardware job will use |
| `dryrun_counts_g0.6_t2.0.npz` | `nq_dryrun.py` | the raw shot histograms behind that file, so changing an estimator never costs a re-run |
| `noise_curve.json` | `nq_noise_curve.py` | exact gap vs depolarizing fraction, exact escape rates for all 8192 states, and the stationary bias from asymmetric readout / T1 |
| `hw_plan.json` | `nq_hw_plan.py` | the exact circuits, shot counts and QPU-second estimate of the planned hardware job |
| `run_all2.log` | `nq_run_all.py` | console transcript of the final sequential pipeline |

## The real-hardware run (2026-08-11, `ibm_marrakesh`, job `d9tm50ntfhrs73du5qq0`)

| file | produced by | contents |
|---|---|---|
| `backend_snapshot_ibm_marrakesh_presubmit.json` | `nq_backend_snapshot.py --qubits ...` | calibration re-fetched at submission time for the **pre-registered** 13 qubits (not a fresh beam search), so a recalibration could not silently move the experiment |
| `presubmit_check.json` | `nq_presubmit_check.py` | the sec 9.3 conditions: subgraph still a path, calibration drift vs the committed snapshot, Gate 1 re-run |
| `submission.json` | `nq_submit.py` | the exact submitted payload, its per-circuit statevector verification against the exact kernel, the guards, the cost estimate and the job id |
| `hw_counts.npz` | `nq_fetch.py` | **RAW hardware shot histograms**, one length-2^13 integer vector per circuit, indexed by Ising site |
| `hw_job.json` | `nq_fetch.py` | job metadata and the real QPU seconds the platform charged |
| `hw_comparison.json` | `nq_compare.py` | the four-way table (exact / noiseless-sim / noise-model-predicted / hardware) and readouts R1-R4 |
| `usage_log.json` | `nq_usage.py` | QPU-second tally before submission, after submission and after completion. Account identifiers are redacted at write time |

## figures/ — visual record of the real hardware run

Requested purely for visual inspection ("what does the real quantum hardware
run actually look like") -- these plots feed no gate and change no
conclusion; everything in them is already covered by the tables above.

| file | produced by | contents |
|---|---|---|
| `quantum_circuit.png` | `nq_visualize.py` | the exact 13-qubit circuit submitted (`nq_circuit.line_circuit`), Qiskit `draw("mpl")` |
| `quantum_device_topology.png` | `nq_visualize.py` | ibm_marrakesh's real 156-qubit / 176-coupling graph, with the 13-qubit physical path used on this job highlighted |
| `quantum_real_histogram.png` | `nq_visualize.py` | top-25 measured bitstrings, actual 20,000-shot counts, `primary_s3585_g0.6_t2.0` circuit |
| `quantum_calibration.png` | `nq_visualize.py` | real per-qubit readout error and T1 for the 13 qubits used, plus the device-wide 2-qubit gate error distribution (170 working couplings, 6 flagged dead) |
