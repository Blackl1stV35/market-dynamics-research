# Problem 8 — NISQ hardware validation: does a real quantum sampler help *this* RBM?

*Branch `problem8-nisq-hardware-validation`. Written 2026-08-12, downstream of
`papers/synthetic_market_transport_survey.md` §3.4/§4.4 and
`notes/problem8_synthetic_market_transport/design.md` §1.4/§3.6.*

**Status: SIMULATOR-VALIDATED DESIGN, PRE-REGISTERED, NOT YET SUBMITTED.**
Zero of the 600 monthly QPU-seconds have been consumed. Everything below was
produced on local simulators (Qiskit Aer) and on exact classical enumeration.
The only network traffic was read-only calibration/queue metadata, which costs
no QPU time.

Code: `research/problem8_synthetic_transport/nisq/`. Every number in this
document is emitted by `nq_report.py` from the JSON results — none is
hand-transcribed.

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| Is the preserved work correct? | **The exact-model half yes, the circuit half did not exist.** `nq_model.py` / `nq_kernels.py` are correct (independently re-derived, §1). But nothing in the preserved tree built a *quantum circuit* — the kernel existed only as a `2^13 × 2^13` matrix, so nothing could have been run on a simulator or on hardware. That was the real gap, and it is now closed. |
| Does the circuit reproduce the exact kernel? | **Yes, to machine precision** — max total-variation **9.2e−15**, classical fidelity **1.0 to 14 decimals**, between the transpiled CZ/SX/RZ circuit and exact enumeration (§3). A hard gate: the kernel is *defined* as `A·B·A`, not approximated by it, so there is no Trotter-error excuse and the correct answer is exactly 1.0. |
| Does the quantum sampler beat the classical one? | **No, and not because of noise.** Steel-manned it reaches gap **0.023300** against **0.035590** for a block-Gibbs sweep, and the *entire* range hardware noise can move it across is `[0.013101, 0.023300]` — every point of which is below the classical baseline. Layden's actual randomised-`(gamma,t)` algorithm scores **0.012624**, *below* a structureless uniform proposal. See §4. |
| What does the noisy dry run predict? | Depolarizing fraction `lambda ≈ 0.26`, classical fidelity 0.754 against a 0.794 shot-noise floor, and an assumption-free hardware gap bound of **0.02232 ± 0.00106 — 12.6 σ below block Gibbs** (§5.1). |
| Should we spend real QPU seconds? | **GO, at 6.8 % of the monthly budget (40.9 s of 600 s), as confirmation and as a measurement — explicitly not as the deciding evidence.** See §9. |

---

## 1. Audit of the preserved work

A previous session crashed mid-design. What survived, and what it is actually worth:

| file | state | verdict |
|---|---|---|
| `nq_model.py` | complete | **CORRECT.** Re-derived independently by `nq_verify_model.py` (§2): the RBM→Ising map is an exact energy shift, `log Z` agrees by two routes, and the joint Gibbs measure's visible marginal equals the analytic `p(v)`. |
| `nq_kernels.py` | complete | **CORRECT.** The symmetrised-Metropolis closed form `S[i,j] = Q[i,j] e^{−|E_i−E_j|/2}` was re-derived by hand and matches; the frugal rebuild (§1.1) reproduces `proposal_Q` **bit-for-bit**. |
| `nq_scan.py` | crashed at 3 of 36 grid points | **CORRECT BUT UNRUNNABLE ON THIS MACHINE.** Root cause found: `proposal_Q` materialises a 537 MB complex64 matrix and then several ~270 MB float32 temporaries, peaking near 1.9 GB. Replaced by `nq_scan_lite.py` (§1.1). |
| `nq_creds.py` | complete | **SOUND.** Paths-not-contents through env vars; used unchanged. No credential ever entered a file, a log, or this document. |
| `nq_backend_snapshot.py` + snapshot | complete | **CORRECT, with one fact it does not state.** The 13 chosen `ibm_marrakesh` qubits are listed sorted, but they form a **simple path** `13–14–15–19–35–34–33–39–53–54–55–59–75` (13 nodes, 12 edges — a tree). Everything downstream depends on the path order, not the sorted order; `nq_noise.path_order` reconstructs it and refuses to proceed if the subgraph is not a path. |
| `results/target_model.*` | complete | **VERIFIED** (§2). |
| **a quantum circuit** | **absent** | **BUILT HERE** (`nq_circuit.py`, §3). |

### 1.1 The memory fix, and a real incident worth recording

`nq_exact.proposal_Q_frugal` builds the same matrix column-block by column-block
into one reused `float32` buffer: peak ~320 MB instead of ~1.9 GB, and
`check_against_reference` proves it is **bit-identical** to `nq_kernels.proposal_Q`
(`max_abs_diff = 0.0` at n = 7).

Separately, three copies of the scan were accidentally launched concurrently
(three different backgrounding idioms all succeeded where one appeared to fail),
consuming ~1 GB and contending for CPU — the exact failure mode this project has
already recorded once. They were detected by command-line inspection and killed;
the scan was made **resumable** (`nq_scan_lite.py` skips grid points already in
the JSON) so the 16 completed points were not lost. Sequential-only remains the
rule.

---

## 2. Gate 0 — the exact classical ground truth

The target is the preserved 13-qubit RBM: `n_v = 9`, `n_h = 4`, complete
bipartite (36 couplings), trained by the **exact** log-likelihood gradient on
400 000 encoded BTCUSDT-perp 1-minute log returns. 13 qubits is deliberate: it
is the exact-representation ceiling survey §4.1 identified, i.e. the largest
instance for which the full `2^n` Gibbs measure is available on this machine.

`nq_verify_model.py` re-derives everything from `(W, a, b)` alone, by a route
sharing no code with `nq_model.py`, and checks it brute-force over all `2^13`
states.

| check | value |
|---|---|
| RBM→Ising map is a pure energy shift (`ptp` of the offset) | `1.24e−14` |
| TV(binary-energy Gibbs, Ising-energy Gibbs) | `7.00e−16` |
| TV(stored `pi`, recomputed `pi`) | `0.0` |
| max abs error in `f`, in `J` | `0.0`, `0.0` |
| `log Z` from the `2^13` sum vs from the `2^{n_h}` sum | agree to `0.0` |
| TV(visible marginal of the 13-spin Gibbs measure, analytic `p(v)`) | `6.16e−16` |
| entropy | 6.2557 nats (uniform: 9.0109) |
| max state probability | 0.009317 |
| states carrying 99 % of the mass | 3120 of 8192 |
| held-out NLL / uniform baseline | 5.365439 / 6.238325 nats |
| **ALL CHECKS** | **PASS** |

**Gate 0: PASS.** The ground truth is exact, not approximate. The model is also
a real model, not a toy: it beats the uniform baseline by 0.87 nats/sample.

---

## 3. Gate 1 — the circuit reproduces the kernel exactly

### 3.1 What is being built

Layden et al.'s proposal kernel is

```
U(gamma, t) = A · B · A ,   A = ⊗_i RX(gamma·t),
                            B = diag_s exp(−i·t·(1−gamma)·alpha·E(s))
```

This is a **definition**, not a Trotter approximation of `e^{−iHt}`: the
algorithm's correctness needs only that `U` be complex-symmetric, and `A·B·A` is
exactly symmetric for every `(gamma, t)`. So the noiseless circuit must reproduce
`Q(s'|s) = |⟨s'|U|s⟩|²` to machine precision, and any deviation is a bug rather
than a modelling error. That makes this the single most important gate.

Conventions were derived once and then checked numerically: `nq_model` fixes
`s_i = 2·bit_i − 1` in Qiskit's little-endian index order, and Qiskit's `Z` has
eigenvalue `+1` on `|0⟩`, so `Z_i = −s_i` and

```
E = +Σ_i f_i Z_i − Σ_{i<j} J_ij Z_i Z_j
exp(−i·beta·E) = Π_i RZ(2·beta·f_i) · Π_{i<j} RZZ(−2·beta·J_ij),  beta = t(1−gamma)alpha
```

### 3.2 Routing: a bipartite swap network, not the transpiler's

The RBM's coupling graph is `K_{9,4}` — 36 couplings, complete bipartite, which
is exactly the graph that maps worst onto heavy-hex. The chosen subgraph is a
**line**, so:

* A topology-blind all-to-all swap network on 13 qubits needs **78** fused
  two-qubit blocks (all pairs).
* Because the graph is *bipartite*, only hidden–visible pairs ever need to meet.
  Marching the 4 hidden qubits rightward through the 9 visible ones by an
  odd-even transposition sort produces **exactly 36** adjacent hidden–visible
  transpositions — one per coupling, none wasted. `nq_circuit.line_circuit`
  asserts the coverage set equals `K_{9,4}` exactly and refuses to emit a
  circuit otherwise.

**A concrete compilation finding.** Emitting a `barrier()` between swap layers
(the natural way to write the network) blocks Qiskit's `ConsolidateBlocks`, and
the circuit compiles to **174 CZ / depth 200**. Removing the barriers lets each
`RZZ·SWAP` pair fuse into a single two-qubit block synthesised in 3 CZ, giving
**106 CZ / depth 132 / CZ-depth 34** — a 39 % reduction, and essentially the
theoretical floor of `3 × 36 = 108`.

### 3.3 The gate

At the chosen operating point `gamma = 0.6, t = 2.0` (`alpha = 1.302302`), over
7 initial states spanning the Gibbs mode, the anti-mode, a median state and four
draws from the target measure:

| comparison | max TV vs exact | min classical fidelity |
|---|---|---|
| all-to-all circuit (statevector) | `7.12e−16` | `1.0000000000000` |
| line swap network (statevector) | `7.28e−16` | `1.0000000000000` |
| **transpiled to CZ / SX / RZ on the line** | **`9.20e−15`** | **`1.0000000000000`** |
| 8192-shot Aer sample of the transpiled circuit | `2.66e−01` | `0.7725` |

Compiled payload: **36 RZZ + 36 SWAP** before synthesis → **106 CZ, 275 SX,
211 RZ, 13 measure; depth 134, CZ-depth 34**; ASAP-scheduled duration
**6.892 µs** (of which 2.684 µs is the measurement). The same gate was also
passed at `(0.4, 3.0)` and `(0.5, 2.0)`, and at `(0.4, 8.0)` — where
`gamma·t ≈ π` makes the kernel near-identity — so it is not a coincidence of one
angle.

**Gate 1: PASS.** Note the last row: on `2^13` outcomes even a *perfect* device
shows TV ≈ 0.3 at 8192 shots. That shot-noise floor is why the hardware read-out
is not a TV distance (§6).

---

## 4. The result that actually decides the question

`nq_scan_lite.py` gives the quantum kernel its **best possible** configuration —
`(gamma, t)` chosen with exact knowledge of the target, an advantage no honest
comparison would grant it — and computes exact spectral gaps at 13 qubits for it
and for every classical competitor.

Exact absolute spectral gaps over all `2^13` states (36-point `(gamma, t)` grid,
plus the mixture kernel that is Layden's *actual* algorithm):

| sampler | gap | relaxation steps |
|---|---|---|
| **block Gibbs sweep — what RBM training actually uses** | **0.035590** | **28.1** |
| quantum, best fixed `(gamma = 0.6, t = 2.0)`, steel-manned | 0.023300 | 42.9 |
| uniform-proposal independence Metropolis | 0.013101 | 76.3 |
| quantum, **Layden randomised mixture** (16 draws, `gamma ∈ [0.25, 0.6]`, `t ∈ [2, 20]`) | 0.012624 | 79.2 |
| single-spin-flip Metropolis | 0.001862 | 536.9 |

Top of the grid, showing the structure:

| gamma | t | gamma·t | gap |
|---|---|---|---|
| 0.6 | 2.0 | 1.20 | 0.02330 |
| 0.5 | 2.0 | 1.00 | 0.01756 |
| 0.6 | 8.0 | 4.80 | 0.01445 |
| 0.3 | 5.0 | 1.50 | 0.01408 |
| 0.7 | 2.0 | 1.40 | 0.01392 |

### 4.1 The verdict, and it does not depend on hardware

**Steel-manned, the quantum proposal still loses to the sampler RBM training
actually uses.** Best fixed `(gamma = 0.6, t = 2.0)` gap **0.023300** (relaxation
42.9 steps) against **0.035590** for a block-Gibbs sweep (28.1 steps): the
quantum chain needs **1.53× more iterations**, and each iteration is a 106-CZ
circuit plus a ~257 µs shot cycle where block Gibbs is 36 multiply-adds. Per unit
of wall clock that is a further factor of order `10^6` in the classical sampler's
favour, on top of the iteration count.

Two things sharpen this into something hardware cannot rescue.

* **The whole range noise can move the gap across is `[0.01310, 0.02330]`.** The
  global-depolarizing limit of the quantum kernel *is* the uniform-proposal
  independence sampler (`lambda -> 1`), whose gap is 0.013101. So every
  achievable noisy operating point lies between the uniform proposal and the
  noiseless quantum kernel — and **both ends are below block Gibbs (0.035590)**.
  The question was already decided at `lambda = 0`; noise only decides *by how
  much*.
* **Layden's actual algorithm is worse than a uniform proposal here.** Their
  method redraws `(gamma, t)` every step, so the operative kernel is the mixture,
  not the best fixed pair. The mixture over their stated ranges
  (`gamma ∈ [0.25, 0.6]`, `t ∈ [2, 20]`, 16 draws) gives gap **0.012624** — 3 %
  *below* the structureless uniform proposal, and 2.8× below block Gibbs. The
  fixed-pair number above is only reachable by tuning `(gamma, t)` against the
  exact target, which is not an available move in practice.

Why this instance is easy, stated so the result is not over-read: the gap tracks
`gamma·t mod π` almost deterministically (`gamma·t ≈ π` makes `A` a global bit
flip and `U` the identity, `gamma·t ≈ π/2` maximises mixing), and the target is
a bipartite Ising model with a 4-unit side. That is not the frustrated,
hard-instance regime Layden et al. claim an advantage in — see §10.

---

## 5. Gates 2 & 3 — the noisy dry run

`nq_noise.py` builds an Aer noise model offline from the committed
`ibm_marrakesh` snapshot: per-gate depolarizing calibrated against the reported
error rates, thermal relaxation from the real `T1`/`T2`, idle decoherence via
`RelaxationNoisePass` on an ASAP-scheduled circuit, and — deliberately by hand
rather than via `NoiseModel.from_backend` — **asymmetric** readout from
`prob_meas1_prep0` and `prob_meas0_prep1` separately, because a `Target` carries
only one scalar measure error and readout asymmetry is the one channel that
breaks *correctness* rather than speed.

Device error budget it is built from (`ibm_marrakesh`, snapshot 2026-08-11):

| | |
|---|---|
| mean CZ error on the chosen 12 edges | **0.00233** (device median 0.00331) |
| mean SX error | 0.000258 |
| mean readout error | 0.00661 |
| `T1` min / median | 58.2 / 145.4 µs |
| `T2` min / median | **19.8** / 84.1 µs |
| circuit duration (ASAP-scheduled) | 6.892 µs |

The `T2` minimum is the number to watch: one of the thirteen qubits has
`T2 = 19.8 µs` against a 4.2 µs gate section, so idle decoherence is a
first-order term, not a correction.

### 5.1 The dry run, at the four states the hardware job will actually use

10 000 shots per state, `gamma = 0.6, t = 2.0`. `"noiseless"` is the same circuit
with the noise model switched off — i.e. the **shot-noise floor** for the same
statistic.

| state | pi | noiseless TV *(floor)* | noisy TV | noisy fidelity | `lambda`_XEB | `lambda`_MLE |
|---|---|---|---|---|---|---|
| 3585 | 8.96e−3 | 0.2531 | 0.3136 | 0.7540 | 0.2654 ± 0.0156 | 0.1264 |
| 3649 | 4.41e−3 | 0.2472 | 0.3014 | 0.7642 | 0.2509 ± 0.0153 | 0.1114 |
| 3617 | 4.61e−3 | 0.2502 | 0.3137 | 0.7566 | 0.2763 ± 0.0153 | 0.1315 |
| 3841 | 3.54e−3 | 0.2457 | 0.3050 | 0.7671 | 0.2600 ± 0.0151 | 0.1260 |

**Noiseless-vs-exact fidelity is 1.0 to 14 decimal places** (§3); the 0.79 in the
"floor" column is *entirely* finite-shot noise on `2^13` outcomes, which is
precisely why TV and fidelity are not the read-out.

**The prediction that matters** — the assumption-free gap bound of §6.1:

| state | exact bound | noiseless 10 k-shot | **noisy 10 k-shot (predicted hardware)** | σ below block Gibbs |
|---|---|---|---|---|
| **3585** | 0.025321 | 0.024889 ± 0.001133 | **0.022322 ± 0.001055** | **12.6** |
| 3649 | 0.034025 | 0.032700 ± 0.001430 | 0.031500 ± 0.001390 | 2.9 |
| 3617 | 0.034432 | 0.033380 ± 0.001450 | 0.032190 ± 0.001420 | 2.4 |
| 3841 | 0.034787 | 0.033940 ± 0.001450 | 0.033860 ± 0.001450 | 1.2 |

Three things follow, all of which sharpen the hardware plan:

* **The noiseless sampled bound reproduces the exact bound** (0.024889 ± 0.001133
  vs 0.025321) — the estimator is unbiased and the pipeline is wired correctly
  end to end.
* **Noise *lowers* the escape rate** (0.0249 → 0.0221 at state 3585), because
  scattered proposals land at high energy and get rejected. The bound therefore
  gets *tighter* on real hardware, not looser.
* **State 3585 alone is decisive.** At 10 000 shots the predicted hardware bound
  sits **12.6 σ below the block-Gibbs gap**; at the planned 20 000 shots the
  standard error falls to ≈ 0.00075 and the separation becomes ≈ 17.7 σ. The
  other three states are included as replication, not as the argument.

**Caveat, reported rather than buried:** `lambda`_XEB ≈ 0.26 and `lambda`_MLE ≈ 0.12
disagree by up to 0.145. **The global-depolarizing model does not fit this
device's noise well** — the errors scatter probability onto states *near* the
ideal support rather than uniformly. So §7's `gap(lambda)` curve is indicative,
and the assumption-free bound above is the primary. This is exactly the
goodness-of-fit check R2 was defined to make, and it has already fired on the
simulator.

---

## 6. What the hardware measures, and why not fidelity

Three quantities, in increasing order of how much they assume.

1. **Escape rate `eps(s0) = Σ_{s'≠s0} Q(s'|s0)·min(1, e^{−(E_{s'}−E_{s0})})`** —
   *assumption-free*. Every shot contributes `min(1, e^{−ΔE})`, so the sample
   mean is unbiased whatever the noise channel is. It matters because of the
   standard variational bound with test function `f = 1_{s0}`:

   ```
   gap  ≤  eps(s0) / (1 − pi(s0))
   ```

   for any chain reversible w.r.t. `pi`. **A measured escape rate therefore
   converts directly into a rigorous upper bound on the hardware chain's spectral
   gap**, comparable to the classical baselines' exact gaps, with no depolarizing
   assumption. The bound holds for *every* `s0`, so we are free to run from the
   states that make it tightest — computed exactly in `nq_noise_curve.py`.
2. **Depolarizing fraction `lam`**, from `p = (1−lam)·Q + lam/2^n`, estimated by a
   linear XEB-style estimator and by 1-parameter MLE. Assumes the noise is
   globally depolarizing — which is *exactly* the regime in which Layden's chain
   stays correct — and converts into a predicted gap via §7's curve. **The
   XEB-vs-MLE disagreement is reported as the goodness-of-fit of that
   assumption**; a large disagreement means the depolarizing reading is wrong and
   only estimator (1) survives.
3. **TV distance / classical fidelity** — reported, but never as the verdict:
   at 8192 shots on `2^13` outcomes the floor is TV ≈ 0.3 even for a perfect
   device.

**A self-check that earned its keep.** The first implementation of the escape
rate had the acceptance difference the wrong way round, so every *uphill* move
accepted with probability 1 — which reports `escape ≈ 1` from the Gibbs mode and
would have made the primary read-out silently meaningless. It was caught, and
`nq_dryrun._sanity_escape` now runs on every invocation and aborts the run
unless (a) the escape rate from the global energy minimum under a uniform
proposal equals `mean_s exp(−(E_s − E_min))` exactly, (b) the rate from the
global maximum equals `(2^n − 1)/2^n`, and (c) the rate matches `1 − P(s,s)`
computed by `nq_kernels`' independently written Metropolis construction to
`< 1e−6` on a random 8-spin instance. The same guard will run on the hardware
data. Raw shot histograms are also saved to `.npz`, so changing an *estimator*
never costs a re-run — which on hardware would cost QPU seconds.

---

## 7. The exact noise-degradation curve, and the correctness question

### 7.1 The exact gap as a function of the depolarizing fraction

Because a depolarized symmetric proposal is still symmetric, `gap(lambda)` is an
*exact* function, computed once here so that a single measured scalar reads off
against it:

| lambda | 0.0 | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gap | 0.023300 | 0.022507 | 0.021683 | 0.020824 | 0.019926 | 0.018984 | 0.017995 | 0.016959 | 0.015880 | 0.014763 | 0.013101 |
| relaxation steps | 42.9 | 44.4 | 46.1 | 48.0 | 50.2 | 52.7 | 55.6 | 59.0 | 63.0 | 67.7 | 76.3 |

Monotone, and **the whole curve lies below block Gibbs (0.035590)** — the
"`lambda` at which the quantum chain falls below block Gibbs" is `0.0`. The dry
run's predicted `lambda ≈ 0.27` costs about 11 % of the gap; it is not the
reason the method loses.

### 7.2 The one thing noise can break: correctness, not speed

Depolarizing noise is symmetric, so it cannot bias the chain. **Asymmetric
readout and `T1` can**, and both push the same way (towards measuring `0`). On
the chosen qubits, mean `p(1|0) = 0.00372` against mean `p(0|1) = 0.00950` — a
2.6× asymmetry, up to 0.0200 on the worst qubit. Pushing the real confusion
channel through the proposal and solving for the Perron vector of the resulting
(now non-reversible) Metropolis chain:

| channel | TV from the true Gibbs measure | KL |
|---|---|---|
| asymmetric readout only | **0.00774** | 1.86e−4 |
| readout + effective `T1` damping over the 6.892 µs circuit | **0.06191** | 1.17e−2 |

That is a **bias, not a variance**: it does not shrink with more samples, and
readout-error *mitigation* cannot remove it, because a Metropolis proposal must
be an actual drawn bitstring and mitigation corrects histograms rather than
individual draws. A 6 % TV bias in the negative phase is larger than the
gradient signal an RBM is trying to estimate late in training.

---

## 8. The real-hardware job, precisely

**Backend: `ibm_marrakesh`** (Heron r2, 156 qubits). Chosen because it had by far
the shortest queue of the three operational Herons at plan time — **16 pending**
against 429 (`ibm_fez`) and 384 (`ibm_kingston`), fetched 2026-08-11 16:47 UTC.
Re-check at submission.

**Layout:** `initial_layout = [13, 14, 15, 19, 35, 34, 33, 39, 53, 54, 55, 59, 75]`
— the path order, not the sorted order. Compiling to the full 156-qubit coupling
map with this layout gives 107 CZ against 106 on the isolated line, i.e. routing
adds essentially nothing.

**One job, six circuits, 20 000 shots each (120 000 shots total):**

| # | role | gamma | t | initial state | CZ | CZ depth | scheduled duration |
|---|---|---|---|---|---|---|---|
| 1–4 | primary | 0.6 | 2.0 | 3585, 3649, 3617, 3841 | 106 | 34 | 6.89 µs |
| 5 | Layden randomised draw | 0.42 | 11.0 | 3585 | 106 | 34 | 6.93 µs |
| 6 | mirror control (`U·U†`) | 0.6 | 2.0 | 3585 | 212 | 68 | 11.06 µs |

The four primary states are **not** arbitrary: they are the exact minimisers of
`eps(s)/(1−pi(s))` over all 8192 states, i.e. the states from which the
variational bound of §6.1 is tightest. The tightest *ideal* bound is **0.025321**
(state 3585, `pi = 0.008962`, `E = −7.904`), already below block Gibbs 0.035590 —
so a faithful measurement from that state is by itself a rigorous, assumption-free
demonstration that the quantum chain relaxes more slowly than the classical one.

**Cost model and estimate.** Per shot = scheduled circuit duration + `rep_delay`.
`ibm_marrakesh`'s default `rep_delay` is **250 µs**, ~36× the circuit itself, so
it dominates:

```
sum over the 6 circuits of (duration + 250 us)  =  1545.56 us
  x 20 000 shots                                =  30.91 s   execution
  + 10 s assumed fixed per-job overhead          =  40.91 s   total
```

| | |
|---|---|
| **estimated QPU seconds** | **40.9 s** |
| monthly allowance | 600 s |
| **fraction of allowance** | **6.8 %** |
| **safety margin** | **14.7×** |
| consumed to date | **0 s** |

The 10 s overhead is deliberately pessimistic for a single Sampler job; the
execution term (30.9 s) is the part that is actually derived rather than assumed,
and it is dominated by a published, re-fetchable device parameter. Even if the
overhead were 5× worse than assumed, the job stays under 15 % of the allowance.

---

## 9. Go / no-go

### 9.1 Verdict: **GO** — as confirmation and measurement, not as evidence for §4

§4 settles the scientific question by exact classical computation, and **no
hardware outcome can flip it** (the entire noise-reachable range of the quantum
gap lies below the classical baseline). That is stated here, before submission,
so the run cannot later be retro-fitted into a positive claim. What the run *is*
worth:

1. It converts survey §4.4's *"would real quantum hardware change this? No"*
   from an argument into a measurement, on the user's own account — which is the
   entire purpose of this sub-thread.
2. It calibrates the simulation stack. The Aer noise model built from the
   marrakesh snapshot makes a specific, falsifiable prediction (§5); the device
   either matches it or does not. The same methodology underwrites the 94-unit
   extrapolation, so validating it is worth more than the sampling result.
3. It yields a **rigorous, assumption-free upper bound** on the hardware chain's
   spectral gap via the escape-rate bound (§6.1) — a stronger empirical statement
   than any simulation can make.
4. It costs **6.8 %** of a *monthly* allowance.

### 9.2 Pre-registered read-out (frozen before submission)

| # | measurement | what it decides |
|---|---|---|
| R1 | escape rate from the four bound-optimal states -> `gap ≤ eps/(1−pi)` | **Primary.** Compare to block Gibbs 0.035590. Assumption-free. **Pre-registered prediction: 0.0223 ± 0.0008 at state 3585, i.e. ~17.7 σ below.** |
| R2 | `lambda` by XEB and by MLE, at the primary `(gamma, t)` **and** at the Layden draw | The circuit depth is identical for all `(gamma, t)` — only angles change — so `lambda` must agree across the two within ~2 SE. **Predicted `lambda`_XEB ≈ 0.26.** XEB and MLE are *already* known to disagree (§5.1), so the depolarizing reading is indicative only; R1 stands regardless. |
| R3 | mirror control `P(s0)` | Model-free device fidelity on exactly this circuit shape, with an ideal output (one bitstring) that does not depend on the target model at all. `sqrt(P_mirror)` versus the Aer-predicted forward fidelity validates (or falsifies) the whole dry-run methodology — which is the part of this exercise with value beyond problem 8. |
| R4 | measured per-CZ penalty -> extrapolation to `K_{64,30}` | Turns the 94-unit ceiling from assumed into measured. |

**Falsification trigger, stated in advance:** the quantum route re-opens only if
the *noiseless* quantum gap exceeded block Gibbs, which §4 has already excluded
by exact enumeration. Therefore **no value of R1–R4 re-opens it.** They measure
the size of the NISQ penalty, not the sign of the comparison.

### 9.3 Conditions that must hold at submission time

* **Re-fetch calibration.** IBM recalibrates roughly daily; re-run
  `nq_backend_snapshot.py`, confirm the selected subgraph is still a path
  (`nq_noise.path_order` raises otherwise), and **re-run Gate 1 on the
  re-selected qubits** — abort if transpiled-vs-exact TV exceeds `1e-7`.
* **Re-check queues** across all three operational Herons and submit to the
  shortest; `ibm_marrakesh` was shortest at plan time by a wide margin
  (16 pending vs 429 and 384) but that changes hourly.
* **Budget guard.** `nq_hw_plan.py` refuses to emit a plan above 25 % of the
  600 s allowance. Submission is additionally gated on a human go/no-go: the
  `--submit` flag currently raises rather than submitting.
* **One job, no blind re-runs.** If it fails, diagnose offline against the dry
  run; do not spend a second allocation to "see if it works this time".

---

## 10. What this cannot establish

* **It does not refute Layden et al.** Their claim is about *hard* Ising
  instances. An `n_h = 4` RBM is an easy instance — block Gibbs relaxes in ~28
  sweeps — and it is easy for a structural reason (bipartite, one small side),
  not an accidental one. What is established is narrower and is exactly what
  problem 8 needs: *for the market-generator RBM task class, at the scale where
  ground truth exists, the quantum kernel does not help.*
* **It does not test 94 units.** It measures the per-CZ and per-idle-microsecond
  penalty at 13 units so that the extrapolation to the published 64+30 finance
  model is *measured* rather than assumed. The extrapolation itself is
  arithmetic, not experiment — and the arithmetic is brutal:

  | quantity | this experiment `K(9,4)` | published finance RBM `K(64,30)` |
  |---|---|---|
  | fused two-qubit blocks (bipartite swap network) | 36 | 1 920 |
  | CZ count (3 per block) | 106 | 5 760 |
  | CZ-only survival at the measured 0.00233 subgraph error | **0.781** | **1.43e−6** |
  | CZ-layer duration lower bound | 2.3 µs | **22.3 µs** (T2 median 84.1 µs, min 19.8 µs) |

  Even granting perfect readout, perfect single-qubit gates and zero idle time,
  the 94-unit model retains about **one part in 700 000** of its amplitude. This
  is the survey's §4.4 claim, now expressed in the device's own numbers rather
  than in an estimate.
* **13 qubits is where the sampling question is already moot.** Arm Q0 showed the
  exact negative phase is available up to `n_h ≈ 25–30`, so at this scale no
  sampler of any kind is needed. The experiment measures the NISQ penalty; it
  does not create a regime where a sampler would be useful.
* **One calibration snapshot.** The dry run is only as good as the
  2026-08-11 calibration; IBM recalibrates roughly daily, and the hardware run
  must re-fetch and re-select the subgraph at submission time.
