# Survey: Quantum Amplitude Estimation as an Accelerator for This Repo's Monte Carlo Workloads

**Date:** 2026-08-12
**Branch:** `problem9-quantum-monte-carlo`
**Status:** first-pass literature survey (survey area #8 / problem 9), **plus** the noiseless
arithmetic that decides the question. **Nothing has been run on a simulator or on hardware.**

**Commissioning question.** Problems 1–8 lean constantly on Monte Carlo: synthetic-ground-truth
null validation, moving-block bootstrap intervals, permutation tests, power analysis. Unlike the
quantum-RBM sampling idea killed in problem 8 — which had *no* proven speedup — quantum amplitude
estimation (QAE) has a **proven quadratic speedup** over classical Monte Carlo for estimating an
expectation. The open question is whether that speedup survives at NISQ circuit depth and noise,
at a problem size this repo would actually run.

**Method discipline** (as in this repo's seven earlier surveys). Claims are labelled **PROVEN**
(theorem), **EMPIRICAL** (replicated measurement), **HEURISTIC** (analogy/conjecture/
simulation-only), **VERIFIED-HERE** (recomputed while writing this survey; script named), and
**UNVERIFIED-SOURCE** (primary text not reached; basis stated). Following `SYNTHESIS.md`
(2026-08-06) — *reading a paper's abstract is not reading the paper* — all sixteen load-bearing
papers below were fetched as full PDFs and read, including the appendices and the numerical
sections, which is where §3's most important caveats live.

All numbers marked **VERIFIED-HERE** are emitted by
`research/problem9_qmc/p9_qae_arithmetic.py` into
`research/problem9_qmc/p9_qae_arithmetic_results.json`. None is hand-transcribed.

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| Is the quadratic speedup real? | **Yes, PROVEN** (BHMT 2002 Thm 12; Montanaro 2015 Thm 5). This is the genuine difference from problem 8's RBM sampler, which had no proven speedup at all. |
| Does it survive the removal of QPE (the NISQ variants)? | **Yes, and better than the folklore suggests.** The best published algorithm (csAE, Labib–Clader–Stamatopoulos–Zeng 2024) needs `~4.3/eps` Grover-operator queries at 95 % confidence with no QFT, no controlled-`Q`, and one measured qubit. §2. |
| Does it survive at **this repo's** tolerances (`eps` 0.01–0.05)? | **Barely, and much less than "quadratic" suggests.** In oracle-call units the crossover against classical MC is at `eps = 0.1117`, and the speedup at `eps = 0.01` is **11.2x**, not 100x. At `eps = 0.05` it is **2.2x**. The constants eat most of the asymptotics in exactly this band. **VERIFIED-HERE** §5.1. |
| Does it survive **noise**? | **There is a hard, variant-independent cap.** Under the standard per-oracle-call depolarizing model the maximum attainable speedup in oracle calls is `S_max = 1/(2 e gamma)`, so *any* advantage requires `gamma < 1/(2e) = 0.1839` per Grover iterate. At problem 8's own **measured** `ibm_marrakesh` per-CZ infidelity of 0.00737 that permits **27.5 two-qubit gates** in a Grover iterate for any advantage at all, and **2.5** for a 10x advantage. §5.2, **VERIFIED-HERE**. |
| Does it survive **wall clock**? | **No, by a factor of ~150 on current superconducting hardware — and the oracle size cancels out of the criterion.** §5.3 derives `Phi = 2 e p_2q f_clock (2 p_2q t_rep + t_2q) < 1`; `ibm_marrakesh` as measured gives `Phi = 150.4`. The per-two-qubit-gate error required to reach `Phi = 1` is `5.4e-4`, i.e. **13.6x better than measured, 4.3x better than calibrated**. **VERIFIED-HERE**. |
| Is the noise resilience literature trustworthy? | **Partly. The analytical results are solid; the "we beat classical" hardware claims are not what they appear.** Every hardware demonstration I could find that makes a quantum-vs-classical claim compares QAE against *classical sampling of the same oracle run on the same QPU*, not against a classical computer — the IonQ paper says so explicitly and to its credit (§3.2). One IBM benchmark's "outperforms naive sampling" spends ~10.7x the query budget on the quantum arm (§3.3, **VERIFIED-HERE**). |
| Is anything genuinely open? | **Yes — one thing, and it is measurable at low cost.** Every noise-resilience result in the literature assumes a **depolarizing** or **Gaussian-phase** channel. Problem 8 measured on this very device that the depolarizing model *fails* (8.3-SE `lambda` split at identical circuit depth), and that the residual is a **directional bias** which more shots cannot remove. Nobody has measured the two constants that decide QAE's fate on a 2026 Heron-class device: the effective per-Grover-iterate decay `gamma_eff` and the coherent phase-bias floor. §7. |

**Bottom line.** The mathematics is sound and the NISQ variants really do remove the QPE
requirement. What kills it for this repo is a pincer that needs no hardware to establish: at
coarse tolerance the constants eat the speedup, and at fine tolerance the depth required exceeds
what any current device can hold coherently — and in between, the wall-clock criterion fails by
two orders of magnitude on the exact device this account has access to. §7 states the one
question that a single, cheap hardware job could still answer, and why it is worth answering.

---

## 1. Canonical QAE: what it costs

### 1.1 The theorem

**PROVEN.** Brassard, Høyer, Mosca & Tapp, *Quantum Amplitude Amplification and Estimation*
(quant-ph/0005055; AMS Contemp. Math. 305, 2002). Given `A` with
`A|0> = sqrt(1-a)|psi_0> + sqrt(a)|psi_1>` and a Boolean `chi` marking the good subspace, define
the Grover operator `Q = -A S_0 A^{-1} S_chi`. Algorithm `Est_Amp(A, chi, M)` — apply `F_M`,
then `Lambda_M(Q)`, then `F_M^{-1}`, then measure — outputs `a~` with, verbatim (Theorem 12):

> `|a~ - a| <= 2 pi k sqrt(a(1-a))/M + k^2 pi^2/M^2`
> with probability at least `8/pi^2` when `k = 1` and with probability greater than
> `1 - 1/(2(k-1))` for `k >= 2`. It uses exactly `M` evaluations of `f`.

So `eps = O(1/M)` against classical `eps = O(1/sqrt(N))`: the quadratic speedup, and Theorem 15
shows the relative-error version is `Theta((1/eps) sqrt(N/t))`, which BHMT note is optimal.

### 1.2 What that costs in circuit terms

Three requirements, all of which are exactly what a NISQ device cannot supply:

1. **A control register of `log2(M)` qubits** and a **quantum Fourier transform** over it. At the
   `eps = 1e-3` used in quantum-finance resource estimates, `M ~ 3e3`, so 12 ancillas and a
   12-qubit QFT.
2. **Controlled `Q^{2^j}`.** Every Grover iterate must be run *controlled* on an ancilla, which
   for a hardware-native two-qubit basis roughly doubles its cost and destroys any structure the
   compiler could have fused. Problem 8 measured this class of effect directly: removing barriers
   so `RZZ·SWAP` pairs could fuse cut a 13-qubit circuit from 174 CZ to 106 CZ, a 39 % reduction.
   Controlled versions forfeit that.
3. **Coherent sequential depth `M`.** This is the binding constraint. `M` applications of `Q` must
   run without decoherence; `Q` contains two applications of `A` plus two multi-controlled
   reflections.

### 1.3 Montanaro's generalisation, with its log factors kept

**PROVEN.** Montanaro, *Quantum speedup of Monte Carlo methods* (arXiv:1504.06987; Proc. R. Soc. A
471, 20150301). The abstract's "near-quadratic speedup" is precise, and the "near" matters.
Theorem 5, verbatim:

> Let `|psi> = A|0^n>`, `U = 2|psi><psi| - I`. Algorithm 3 uses `O(log(sigma/eps) log log(sigma/eps))`
> copies of `|psi>`, uses `U` `O((sigma/eps) log^{3/2}(sigma/eps) log log(sigma/eps))` times, and
> estimates `E[v(A)]` up to additive error `eps` with success probability at least `2/3`.

Two things to carry forward. First, the bounded-output case (Theorem 3) is clean —
`t = O(1/eps)` — but the bounded-*variance* case, which is the one that covers a general
estimator, pays `log^{3/2}` and `log log` factors. Second, Montanaro's own framing of the
classical baseline is worth quoting because it is exactly the regime this repo lives in: "if
`sigma = 1`, to estimate `mu` up to 4 decimal places we would need to run `A` over 100 million
times." This repo does not need four decimal places. That is the crux of §5.

---

## 2. The NISQ-friendly variants: what actually survives

All of these remove QPE. The question this section answers is not "do they work" (they do) but
**"what constant do they pay, and how deep do they still have to go?"** — because at `eps` between
0.01 and 0.05 the constant *is* the answer.

### 2.1 MLAE — amplitude estimation without phase estimation

**PROVEN (scaling) / HEURISTIC (error bound).** Suzuki, Uno, Raymond, Tanaka, Onodera & Yamamoto,
*Amplitude estimation without phase estimation* (arXiv:1904.10246; Quantum Inf. Process. 19, 75).
Measure the last qubit of `Q^{m_k} A|0>` at several powers `m_k` with `N_k` shots each and combine
by maximum likelihood. Two schedules:

* **LIS** (`m_k = k`): `N_q ~ N_shot M^2`, Fisher information `~ N_shot M^3 / (3a(1-a))`, so
  `eps ~ N_q^{-3/4}` — a real but sub-Heisenberg advantage.
* **EIS** (`m_k = 2^{k-1}`): `N_q ~ N_shot 2^{M+1}`, `I ~ N_shot 2^{2(M+1)}/3`, so `eps ~ N_q^{-1}`
  — asymptotically optimal.

**The honest caveat, stated by IQAE's authors and confirmed by my own reading:** MLAE gives a
*lower* bound on the estimation error via Fisher information and **no upper bound**. Grinko et al.
put it directly: "[10] does not provide an upper bound for the estimation error." Searching the
full MLAE text for `noise` and `depolarizing` returns **zero hits** — the paper is entirely
noiseless. Its noise analysis came two years later, from a partly overlapping author list (§3.1).

### 2.2 IQAE — the first rigorous QPE-free algorithm

**PROVEN.** Grinko, Gacon, Zoufal & Woerner, *Iterative Quantum Amplitude Estimation*
(arXiv:1912.05559; npj Quantum Information 7, 52). Theorem 2, verbatim, for `1-alpha = 0.95`:

> `IQAE` computes `[theta_l, theta_u]` with `theta_u - theta_l <= 2 eps` and
> `P[theta_a not in [theta_l, theta_u]] <= alpha` ... Furthermore, for the total number of
> `Q`-applications, `N_oracle`, it holds that `N_oracle < (14/eps) log( (2/alpha) log2(pi/(4 eps)) )`.

This is the first QPE-free QAE with a rigorous upper bound and small constants, and it is the
Qiskit default. Note carefully: `N_oracle` counts applications of **`Q`**, and `Q` contains **two**
applications of `A`. A `Q`-count is therefore not comparable to a classical sample count without
a factor of two — an accounting point that §5.1 shows is load-bearing at this repo's tolerances.

### 2.3 The depth/shots trade-off — the genuinely NISQ-motivated idea

**PROVEN.** Giurgica-Tiron, Kerenidis, Labib, Prakash & Zeng, *Low depth algorithms for quantum
amplitude estimation* (arXiv:2012.03348; Quantum 6, 745). Two algorithms, **Power-law AE** and
**QoPrime AE**, with

> `N = O~(1/eps^{1+beta})` oracle calls and ... `D = O(1/eps^{1-beta})` [sequential depth] ...
> These algorithms interpolate between the classical algorithm (`beta = 1`) and the standard
> quantum algorithm (`beta = 0`) and achieve a tradeoff `ND = O(1/eps^2)`.

**`ND = O(1/eps^2)` is the single most important structural fact in this literature and it is
conserved.** You may spend your `1/eps^2` as `N` shots at depth `D`; shortening the circuit buys
back exactly the shots you saved. There is no free lunch in depth. The authors are candid: "even
applying the oracle `U` once may already necessitate better quality quantum computers than the
ones we have today."

### 2.4 Optimality and the best published constants

* **Aaronson & Rall**, *Quantum Approximate Counting, Simplified* (arXiv:1908.10846; SOSA 2020) —
  first rigorous QFT-free approximate counting at BHMT's query complexity. IQAE's authors note
  "the constants involved are very large — likely too large for practical application."
* **Nakaji**, *Faster Amplitude Estimation* (arXiv:2003.02417) — explicitly targets the constant:
  "the constant factor is large and thus the bound is loose. Our contribution ... the constant
  factor is small."
* **Fukuzawa, Ho, Irani & Zion**, *Modified IQAE is Asymptotically Optimal* (arXiv:2208.14612) —
  first QFT-free algorithm that is **both** asymptotically optimal `O((1/eps) log(1/alpha))`
  **and** keeps IQAE's small constants.
* **Rall & Fuller**, *Amplitude Estimation from Quantum Signal Processing* (arXiv:2207.08628;
  Quantum 7, 937) — QSP instead of reflections; non-destructive and unbiased variants, and a
  simpler depth-for-repetitions trade.
* **Labib, Clader, Stamatopoulos & Zeng**, *Quantum amplitude estimation from classical signal
  processing* (arXiv:2405.14697) — **the current state of the art, and the number this survey
  uses.** Mapping AE onto direction-of-arrival estimation and post-processing with ESPRIT plus
  compressed sensing gives "a worst-case sequential query complexity of `~4.3/eps` and a parallel
  query complexity of `~0.26/eps` at 95 % confidence ... a 16x improvement over Rall and Fuller
  ... for ... parallel query complexity, which to our knowledge is the best published result for
  amplitude estimation." Their concrete anchor (Table II): `eps = 1e-3` at 95 % confidence needs
  **4 488 sequential queries at maximum Grover depth 256**.

**Answer to "what speedup survives their own overhead": essentially all of it, asymptotically.**
The NISQ variants are a genuine success story — QPE really was unnecessary. The speedup dies
somewhere else entirely, and §5 says where.

---

## 3. Noise resilience: what is established, what is simulated, what is hoped for

This is the section where the literature is weakest and where care is most needed.

### 3.1 The analytical core — solid, and it is a *cap*, not a correction

**PROVEN, under a depolarizing model.** Tanaka, Suzuki, Uno, Raymond, Onodera & Yamamoto,
*Amplitude estimation via maximum likelihood on noisy quantum computer* (arXiv:2006.16223;
Quantum Inf. Process. 20, 293), restated as Proposition 2.4 of Giurgica-Tiron et al.: with a
per-oracle-call depolarizing rate `gamma`, measuring after `m` Grover iterates gives a Bernoulli
with

```
p = 1/2 - (1/2) e^{-gamma(2m+1)} cos(2(2m+1) theta)
```

and the Fisher information of a schedule `{m_k}` with `N_shot` shots each is

```
I_f(theta) = 4 N_shot sum_k (2m_k+1)^2 e^{-2 gamma (2m_k+1)} sin^2(2(2m_k+1)theta)
                              / (1 - e^{-2 gamma (2m_k+1)} cos^2(2(2m_k+1)theta)).
```

Three consequences, all in the primary sources:

* **A maximum useful depth.** Tanaka et al. eq. (19): Heisenberg scaling is preserved only while
  `(2 m_bar + 1)(1 - e^{-kappa}) <= 1`, i.e. `2 m_bar + 1 ~ 1/kappa`.
* **A precision floor.** Giurgica-Tiron et al. eq. (5): for a power-law schedule with exponent
  `beta`, `eps >= c gamma^{1/(1-beta)}` — you cannot buy precision below the noise scale by going
  deeper, only by going classical.
* **A quasi-linear hardware requirement.** Tanaka et al.: "if we want to reach the estimation
  error `eps = 1e-4` using `O(1/eps)` query calls, then we need `kappa` to be smaller than
  `~1e-3` ... if we need to decrease `eps` to `eps/10` then `kappa` should be improved to simply
  `kappa/10`."

§5.2 turns this into the cleanest available statement: a closed-form cap on the speedup factor.

### 3.2 The hardware record — smaller and more honest than the citing literature implies

**EMPIRICAL.** These are the real hardware runs. All of them.

| paper | device | oracle | max Grover depth | achieved `eps` |
|---|---|---|---|---|
| Tanaka et al. 2021 (arXiv:2006.16223) | `ibmq_valencia` | 2 qubits, then 3 | — | speedup seen at 2 qubits; **at 3 qubits "the estimation error is always bigger than that via the classical method"** |
| Giurgica-Tiron, Johri et al. 2021 (arXiv:2109.09685; PRResearch 4, 033034) | IonQ next-gen trapped ion | 4 qubits, 8 two-qubit gates | `t = 7`, >90 two-qubit gates, depth 60 | 0.014 at depth six, vs 0.053 saturating for direct sampling |
| Certo, Pham & Beaulieu 2022 (arXiv:2201.06987) | `ibm_nairobi` (QV 32) | 2 and 4 qubits | "outperform naive sampling **for up to 3 Grover iterations**", compiled depth 131 | mean 0.0017 at 7 iterations (2-qubit case) |
| Herbert, Williams, Guichard & Ng 2024 (arXiv:2109.04840) | IBM Athens/Bogota/Rome/Santiago, Lagos/Nairobi/Perth; Quantinuum H1 | 2 and 3 qubits | `m = 0..80` | noise-model fitting, not an estimation contest |

**The caveat that the citing literature drops.** The IonQ paper, which is the strongest result and
the one everyone cites, says so itself:

> Note that this is a proof-of-concept demonstration of the scaling advantage of AE. This is
> because the classical sampling comparison we use still uses the evaluation oracle on the QPU. To
> show practical quantum advantage, the quantum AE approach would need to best classical sampling
> with classical processors that today have a much higher clock speed and negligible error rates
> compared to QPUs.

That is exactly right, and it is the same trap problem 8 avoided by benchmarking the quantum
kernel against the block-Gibbs sweep RBM training actually uses rather than against a strawman.

### 3.3 One benchmark that does not survive an arithmetic check

**VERIFIED-HERE.** Certo et al. report that MLE "can currently outperform naive sampling for up to
3 Grover Iterations". Their stated protocol: LIS schedule, `m_k = k` for `k = 0..7`, 500 shots at
each; naive sampling up to 3 000 shots. The quantum arm's query budget is therefore
`500 * sum_{k=0}^{7}(2k+1) = 500 * 64 = 32 000` oracle calls against **3 000** for the classical
arm — a **10.7x** asymmetry (at the `k <= 3` cut-off they highlight, `500 * 16 = 8 000` against
3 000, still **2.7x**). Their own explanation for why the classical arm did not improve with more
shots is decisive: "the larger number of shots for naive sampling did not reduce the error, which
is most likely due to the fact that the inherent noise found on current hardware prohibits better
amplitude estimates" — i.e. the classical baseline was itself noise-limited **because it was also
run on the QPU**. This is not evidence of quantum advantage over classical Monte Carlo. (Their
error metric is described as relative, so I do not convert it to an absolute comparison; the query
asymmetry alone is unambiguous.)

### 3.4 The noise-model question, and where problem 8 already contradicts the literature

**EMPIRICAL, and this is the live scientific gap.** Herbert et al. (arXiv:2109.04840, v4 Nov 2024)
derive a Gaussian phase-noise model in which, after `m` Grover iterates,

```
p(0) - p(1) = e^{-2 k sigma_m} cos( 2 ( (2m+1) theta + k mu_m ) )
```

with the **depolarizing model being exactly the special case `k mu = 0`**. Fitting three models to
real data on seven IBM devices and Quantinuum H1, they report `R^2` in Table 1 and conclude that
"the proposed Gaussian noise model (with variable mean, and both with and without amplitude
damping) explains the experimental data better than the depolarizing noise model ... in almost all
cases", with depolarizing `R^2` as low as **0.64** where the Gaussian model reaches 0.90. They are
also explicit that amplitude damping is *not* captured: "As this random process is not independent
of the state, the proposed Gaussian noise model does not capture the error introduced by amplitude
damping, which manifests ... as a bias to the measurement statistics in favor of one of the qubit
states."

**This is the same finding problem 8 made independently, on the device this account uses, and
more sharply.** `notes/problem8_synthetic_market_transport/nisq_validation_design.md` §11.5
reports that on `ibm_marrakesh` two circuits of *identical depth* returned depolarizing fractions
0.399 and 0.476 by XEB — an **8.3-SE separation** where a globally depolarizing device must return
the same number — with XEB and MLE disagreeing by up to 0.194; and §11.6 measured a **directional**
mean-Hamming-weight shift of **-0.371 bits** across four circuits, the `T1`/readout-asymmetry
signature that a depolarizing channel cannot produce. §11.5 also measured the effective per-CZ
infidelity at **0.00737 against a calibrated 0.00233 — a 3.16x penalty**.

So: the entire noise-resilience literature for QAE rests on a channel model that this repo has
already falsified on the target hardware, and the residual is of the one type — bias — that more
shots cannot remove. §7 is built on this.

### 3.5 Error-mitigated and "noise-aware" QAE — real, but narrower than advertised

* Herbert et al.'s noise-aware procedure is a **shot-count correction**: given a maximum feasible
  depth, it quantifies "the number of additional shots that are needed ... to achieve the same
  total mean square error (MSE) as in the noiseless case." It buys back variance, not depth, and
  it inherits the `ND = O(1/eps^2)` conservation law of §2.3.
* Braun, Decker, Hegemann & Kerstan (arXiv:2204.01337) parallelise QPE/QAE and report resilience
  "not caused by the lower gate depth, but by the structure of the algorithm". Their own footnote
  is the most quotable line in the applied literature: "Practical applications with fidelities
  below 99.99999 % seem unrealistic" — i.e. a `1e-7` gate error requirement.
* **HEURISTIC / simulation-only.** Kirke (arXiv:2603.15664, 2026, solo-author preprint) runs seven
  QAE tail-risk experiments on Qiskit Aer with real NOAA data. Findings, verbatim from the
  abstract: fair oracle-model comparison gives QAE only "**1.5–2.5x lower RMSE**"; "conditional
  tail MC, importance sampling, and quasi-Monte Carlo with Sobol sequences ... **dramatically
  outperform QAE**"; and "**NISQ noise destroys the advantage entirely** (Experiment 2)" at
  `k = 3` Grover iterations on a ~700-gate circuit. This is simulator-only and not peer-reviewed,
  and I flag it as such — but it is the closest published work to the target §7 proposes, and its
  second finding (that variance-reduced classical methods are the real baseline) is the one this
  repo must not repeat problem 8's lesson about.

---

## 4. The oracle problem: the speedup can be lost before any noise appears

**PROVEN.** Herbert, *No quantum speedup with Grover-Rudolph state preparation for quantum Monte
Carlo integration* (arXiv:2101.02240; Phys. Rev. E 103, 063302). Theorem 1, verbatim:

> To achieve a RMSE of `eps^` using an unbiased quantum Monte-Carlo estimation method requires
> `Omega~(1/eps^2)` operations when the Grover-Rudolph method is used to prepare some log-concave
> distribution as a quantum state.

The mechanism: Grover-Rudolph builds `|psi_n>` by numerically integrating `p(x)` over each
subinterval; getting `|psi_n>` accurate enough to support a target `eps` costs its own classical
Monte Carlo, and "if we take into account the additional operations needed to build increasingly
precise oracles ... then we find that there is no quantum advantage." **The quadratic speedup is
in *query* complexity; whether it survives into *computational* complexity depends entirely on the
oracle.** Chakrabarti et al. (below) confirm the practical consequence: "we find that
Grover-Rudolph methods are not applicable in practice".

**EMPIRICAL / resource estimate.** Chakrabarti, Krishnakumar, Mazzola, Stamatopoulos, Woerner &
Zeng, *A Threshold for Quantum Advantage in Derivative Pricing* (arXiv:2012.03819; Quantum 5, 463).
For two real benchmark derivatives, their best method (re-parameterization) needs **T-count
`1.2e10`, T-depth `5.4e7`, 8 000 logical qubits** at a target error of `2e-3`, and:

> Assuming a target of 1 second for pricing an autocallable option, the quantum processor would
> need to execute T-gates at a rate of **10 MHz** at a code distance that can support `1e10`
> logical operations ... current estimates target logical clock rates around **10 kHz**.

Three orders of magnitude, in a fault-tolerant setting, for a problem whose classical baseline
they state takes "five to ten seconds ... with at least forty thousand paths".

**The structural argument, PROVEN in the perspective sense.** Babbush, McClean, Newman, Gidney,
Boixo & Neven, *Focus beyond quadratic speedups for error-corrected quantum advantage*
(arXiv:2011.04149; PRX Quantum 2, 010103). A quadratic speedup crosses over only after
`T* = t_Q^2 / t_C`, where `t_Q` and `t_C` are the quantum and classical primitive times. Their
minimal example — a 100-Toffoli primitive at `t_Q = 17 ms` against `t_C = 33 ns` — gives
`T* = 2.4 hours` and `M = 5.2e5` algorithm steps before break-even, and their quantum-accelerated
simulated annealing example gives **320 days**. Their conclusion: "quadratic speedups will not
enable quantum advantage on early generations of such fault-tolerant devices ... quartic speedups
look significantly more practical." §5.3 applies exactly this formula with this account's own
measured device numbers.

---

## 5. The arithmetic that decides it

All of §5 is **VERIFIED-HERE** (`research/problem9_qmc/p9_qae_arithmetic.py`, results in
`p9_qae_arithmetic_results.json`). No simulator, no hardware, no fitted constants. Device numbers
are taken from problem 8's `ibm_marrakesh` run, not from a datasheet.

### 5.1 The noiseless crossover, at this repo's tolerances

Classical baseline: a two-sided 95 % normal interval of half-width `eps` on a Bernoulli mean,
`N_c = z^2 a(1-a)/eps^2`, at `a = 1/2` (the worst case, and the right one for a permutation-test
statistic near its median). Quantum: the state-of-the-art csAE constant `4.3/eps` **Grover-operator**
queries, converted to `A`-applications by the factor 2 that `Q = A S_0 A^{-1} S_chi` demands, so
that both columns count evaluations of the same simulator.

| `eps` | csAE `A`-applications | classical MC samples | **speedup** | max Grover depth | `gamma` budget | max 2-qubit gates in `A` (at measured 0.00737) |
|---:|---:|---:|---:|---:|---:|---:|
| 0.05 | 172 | 384 | **2.23x** | 5.1 | 9.8e-2 | 13.3 |
| 0.02 | 430 | 2 401 | **5.58x** | 12.8 | 3.9e-2 | 5.3 |
| **0.01** | **860** | **9 604** | **11.17x** | **25.6** | **2.0e-2** | **2.65** |
| 5e-3 | 1 720 | 38 415 | 22.3x | 51.2 | 9.8e-3 | 1.33 |
| 1e-3 | 8 600 | 960 365 | 111.7x | 256 | 2.0e-3 | 0.27 |
| 1e-4 | 86 000 | 9.60e7 | 1 117x | 2 560 | 2.0e-4 | 0.027 |

**Crossover: `eps = 0.1117`.** Below that, quantum is cheaper in oracle calls; above it, worse.

*(Two transparency notes on that table. The query column uses csAE's **fitted worst-case**
`4.3/eps`; their tabulated point at `eps = 1e-3, delta = 0.95` is 4 488 sequential queries against
the fit's 4 300, so the fit is ~4 % optimistic and the speedups above are correspondingly ~4 %
generous. The depth column extrapolates `D_max = 0.256/eps` from their single tabulated
`eps = 1e-3 -> 256` point; it is the right order and is used only to set the `gamma` budget.)*

Three readings, and the third is the one that matters.

* **The speedup at this repo's tolerances is 2x–11x, not 100x.** "Quadratic speedup" at
  `eps = 0.01` means `1e4 -> 1e2` in the abstract, but the real constant is `8.6/eps` against
  `0.96/eps^2`, so the realised factor is `0.112/eps`.
* **Weaker guarantees are worse still.** With IQAE's *rigorous* bound `(14/eps) log(...)`, the
  crossover in `A`-applications is at **`eps = 6.09e-3`**, and at `eps = 0.01` the guaranteed
  quantum cost is **1.61x the classical cost**. Canonical BHMT boosted to 95 % by an
  exact-binomial median-of-7 crosses over at **`eps = 0.0214`** and gives only **2.16x** at
  `eps = 0.01`. The 11.2x above is the most generous honest number available.
* **At `eps = 0.01` the classical job is 9 604 samples.** For a scalar integrand that is
  microseconds on this repo's own laptop; for problem 7's Model-M null engine it is about five
  times the 2 000 replications actually run, and that study's binding constraint was the *cost per
  replication*, not the sample count — a cost the quantum oracle would have to pay too, coherently
  and reversibly. **There is no compute wall here that QAE breaks.** This is the same structural
  finding as problem 8 §10 — "at 13 qubits the sampling question is already moot" — arrived at
  from the opposite direction.

### 5.2 The noise cap, in closed form and variant-independent

**PROVEN (given the depolarizing model), VERIFIED-HERE.** From the Fisher information of §3.1,
with `x = 2m+1` oracle calls per shot, the `theta`-independent bound `I <= 4 x^2 e^{-2 gamma x}`
holds (checked numerically against the exact expression over a `(gamma, m, theta)` grid: maximum
excess `1.2e-10`, i.e. zero to floating point). Information **per oracle call** is therefore at
most `4 x e^{-2 gamma x}`, maximised at `x* = 1/(2 gamma)` with value `2/(e gamma)`. A classical
sample is exactly the `x = 1, gamma = 0` case, whose Fisher information in `theta` is exactly 4
for every `theta`. Hence, by Cramér–Rao, for any regular estimator and **any** schedule — IQAE,
MLAE, power-law, QoPrime, csAE, QSP, anything that samples this Bernoulli family:

```
        S_max(gamma)  =  1 / (2 e gamma)        [ speedup factor in oracle calls ]
        any advantage requires  gamma < 1/(2e) = 0.1839  per Grover iterate.
```

This is a mild sharpening of Tanaka et al.'s `2 m_bar + 1 ~ 1/kappa`, not new mathematics; the
value is that it converts a device's gate errors directly into a ceiling on the speedup.
Instantiated with problem 8's own measurements (`gamma = 1 - (1 - p_2q)^G` for `G` two-qubit gates
per Grover iterate):

| two-qubit gates per Grover iterate | `gamma` (calibrated 0.00233) | `S_max` | `gamma` (measured 0.00737) | `S_max` |
|---:|---:|---:|---:|---:|
| 1 | 0.0023 | 78.9 | 0.0074 | 25.0 |
| 10 | 0.0231 | 7.98 | 0.0713 | 2.58 |
| 25 | 0.0567 | 3.25 | 0.1688 | **1.09** |
| 50 | 0.1101 | 1.67 | 0.3092 | **0.59** |
| 106 (problem 8's actual `ibm_marrakesh` circuit) | 0.2191 | **0.84** | 0.5435 | **0.34** |
| 5 760 (problem 8's `K(64,30)` finance-scale oracle) | 1.000 | **0.18** | 1.000 | **0.18** |

Read off the gate budget: at the **measured** per-CZ infidelity a Grover iterate may contain
**27.5** two-qubit gates for *any* advantage, **13.0** for a factor of 2, **2.5** for a factor of
10. At the **calibrated** figure: 87.1 / 41.4 / 8.0. The 106-CZ circuit problem 8 actually ran on
this device is already past the point where QAE could beat classical sampling at all.

### 5.3 Wall clock: a device criterion in which the oracle size cancels

**Model, with assumptions stated.** Let `A` contain `G_A` two-qubit gates and let the same
computation cost `F` elementary classical operations. Assume (i) `G_A >= F` — any reversible
circuit needs at least as many gates as the classical one, generous to quantum since Toffoli
decomposition alone costs ~6 CZ; (ii) classical time per sample `t_C = F/f_clock`; (iii) quantum
time per shot `= t_rep + x G_A t_2q`, ignoring single-qubit gates, state preparation and readout,
all generous to quantum; (iv) `gamma >= G_A p_2q`. At the noise-optimal depth `x* = 1/(2 gamma)`
the quantum seconds per oracle call are `G_A (2 p_2q t_rep + t_2q)`, the classical seconds per
sample are at most `G_A / f_clock`, **`G_A` cancels**, and quantum wins only if
`S > f_clock (2 p_2q t_rep + t_2q)`. Combining with `S <= 1/(2 e G_A p_2q)` and `G_A >= 1`:

```
   Phi  :=  2 e * p_2q * f_clock * ( 2 p_2q t_rep + t_2q )  <  1 .
```

**VERIFIED-HERE**, with `t_rep = 250 us` (this account's own `ibm_marrakesh` `rep_delay`),
`t_2q = 68 ns`, `f_clock = 1e9` single-core operations/second (conservative — this repo's numpy
code is vectorised and does better):

| `p_2q` | reset | `f_clock` | `Phi` | verdict |
|---|---|---|---:|---|
| 0.00737 (measured) | 250 us | 1e9 | **150.4** | no advantage possible |
| 0.00737 (measured) | 5 us active reset | 1e9 | 5.68 | no advantage possible |
| 0.00233 (calibrated) | 250 us | 1e9 | 15.6 | no advantage possible |
| 0.00233 (calibrated) | 5 us active reset | 1e9 | 1.16 | no advantage possible |
| 5e-4 (hypothetical) | 250 us | 1e9 | 0.86 | possible |
| 5e-4 (hypothetical) | 250 us | 1e10 | 8.64 | no advantage possible |

Solving `Phi = 1` for the required two-qubit gate error:

| reset | `f_clock` | required `p_2q` | vs measured | vs calibrated |
|---|---:|---:|---:|---:|
| 250 us `rep_delay` | 1e9 | 5.42e-4 | **13.6x better** | 4.3x better |
| 250 us `rep_delay` | 1e10 | 1.36e-4 | 54.4x better | 17.2x better |
| 5 us active reset | 1e9 | 2.07e-3 | 3.6x better | 1.1x better |
| 5 us active reset | 1e10 | 2.61e-4 | 28.3x better | 8.9x better |

Two things are worth saying plainly. **First, the shortfall is one to two orders of magnitude, not
thirteen.** This is a materially different situation from problem 8's quantum RBM, where the
extrapolated survival was `3.1e-19`; QAE is a real algorithm that fails by a plausible engineering
margin. **Second, the dominant term is the measurement/reset cycle, not the gate.** With
`p_2q = 0.00737` and `t_rep = 250 us`, the `2 p_2q t_rep` term is `3 685 ns` against `t_2q = 68 ns`
— **54x larger**. Faster reset is worth more to QAE than better gates, up to a point, and no paper
in §2–§3 makes that point.

### 5.4 Where the advantage actually lives, and why that is the worst place for it

The repo's real Monte Carlo pain is not a mean at `eps = 0.01`. It is a **tail probability**:
`applications/problem7_statarb_realpair_results.md` D3 records that G7-filtering the nulls
"requires an Engle-Granger test at every anchor of every replication (171 x 2 000 per pair). That
is affordable at 100 replications" — a compute wall that cost the study a factor of 20 in null
resolution. Estimating a small `p` to fixed *relative* accuracy is exactly where QAE's advantage
is largest, because `N_c ~ 1/(p * rel^2)` while `N_q ~ 1/(rel * sqrt(p))`.

**VERIFIED-HERE**, canonical BHMT with an exact-binomial median-of-7 (95 %):

| `p` | rel. err | classical samples | quantum `A`-apps | **speedup** | required `gamma` | max 2-qubit gates in `A` (measured) |
|---:|---:|---:|---:|---:|---:|---:|
| 5e-2 | 3 % | 8.1e4 | 1.29e4 | 6.3x | 5.4e-4 | 0.074 |
| 1e-2 | 3 % | 4.2e5 | 2.94e4 | 14.4x | 2.4e-4 | 0.032 |
| 1e-3 | 3 % | 4.3e6 | 9.34e4 | **45.7x** | 7.5e-5 | **0.010** |
| 1e-4 | 3 % | 4.3e7 | 2.95e5 | **144x** | 2.4e-5 | **0.0032** |

**This is the pincer, and it closes without any hardware.** The regime where QAE would genuinely
help this repo — resolving a permutation p-value at the `1e-3`–`1e-4` level, where classical MC
really does cost `1e6`–`1e7` replications — demands Grover depths of `1e4`–`1e5`, hence a
per-iterate decay budget of `2e-5`–`8e-5`, hence an oracle containing **less than one hundredth of
a two-qubit gate** at the error rate this account's device actually delivers. And in the regime
where the depth is reachable, the classical job is already trivial. The two regimes do not
overlap, and the gap between them is roughly four orders of magnitude in `p_2q`.

Kirke's (2026) finding independently reinforces the classical side: for tail estimation the
honest baseline is not naive MC but importance sampling, conditional-tail MC and Sobol QMC, and
QMC's `O((log N)^d / N)` in low dimension *matches QAE's asymptotic rate with no quantum computer
at all*. Problem 8's central lesson was that the quantum method must be benchmarked against the
classical method actually in use (block Gibbs), not a strawman. The analogue here is that a
permutation p-value at `1e-4` should first be attacked with importance-sampled or
saddlepoint-approximated nulls, which cost nothing.

---

## 6. What is genuinely established vs. hoped-for — the honest ledger

| claim | status |
|---|---|
| QAE gives `O(1/eps)` query complexity vs classical `O(1/eps^2)` | **PROVEN** (BHMT Thm 12; optimal by Thm 15 / Aaronson–Rall) |
| Montanaro's general-estimator speedup with `log^{3/2}` overhead | **PROVEN** (Thm 5) |
| QPE can be removed with rigorous bounds and small constants | **PROVEN** (IQAE Thm 2; Fukuzawa et al.; Rall–Fuller; csAE) |
| Depth can be traded for shots at conserved `ND = O(1/eps^2)` | **PROVEN** (Giurgica-Tiron et al.) |
| Under depolarizing noise there is a maximum useful depth `~1/gamma` and a precision floor | **PROVEN given the model** (Tanaka et al. eq. 19; Giurgica-Tiron et al. eq. 5) |
| The depolarizing model describes real superconducting hardware | **FALSE.** Herbert et al. fit it worse than a Gaussian-mean model (`R^2` down to 0.64); problem 8 measured an 8.3-SE `lambda` split at identical depth on `ibm_marrakesh` |
| Noise-aware QAE recovers the speedup | **HEURISTIC.** It recovers *variance* at a fixed maximum depth. It does not extend depth, and it cannot remove a state-dependent bias — Herbert et al. say so about amplitude damping |
| QAE has beaten classical Monte Carlo on hardware | **NO SUCH RESULT EXISTS.** Every demonstration benchmarks against sampling the same oracle on the same QPU; the IonQ authors state this explicitly. The largest oracle ever run is 4 qubits / 8 two-qubit gates |
| Deeper is better on hardware up to a point | **EMPIRICAL and small.** 3 Grover iterations on `ibm_nairobi`; 6–7 on next-gen IonQ; Tanaka et al.'s 3-qubit IBM run was *worse than classical at every depth* |
| A useful QAE application is near | **NO.** Chakrabarti et al.: 8 000 logical qubits, T-depth `5.4e7`, 10 MHz logical clock against 10 kHz projected. Babbush et al.: quadratic speedups do not pay on early fault-tolerant machines |
| The oracle is free | **FALSE, PROVEN.** Herbert Thm 1: Grover–Rudolph state preparation destroys the speedup entirely for log-concave distributions |

---

## 7. The recommended target: one question, and how to decide it noiselessly

### 7.1 The question

> **Q9.** Under the noise channel that a 2026 Heron-class device *actually* has — which problem 8
> measured to be non-depolarizing and to carry a directional bias — what is the maximum attainable
> QAE speedup factor `S_max` over classical Monte Carlo, and does the resulting device criterion
> `Phi < 1` admit **any** oracle at all?
>
> Concretely: (a) derive `S_max` for a general channel as a Fisher-information-per-oracle-call
> bound, reducing to `1/(2 e gamma)` in the depolarizing special case; (b) show whether a coherent
> per-iterate phase bias imposes a **precision floor** independent of both shots and depth, and at
> what magnitude; (c) instantiate both with the two constants — `gamma_eff` and the bias floor —
> that appear on no calibration sheet and have never been measured on Heron-class hardware.

### 7.2 Why it is genuinely open

1. **Every noise-resilience result in §3.1 assumes a channel this repo has already falsified on
   the target device.** Tanaka et al., Giurgica-Tiron et al. and the depolarizing limb of Herbert
   et al. all assume `k mu = 0`. Herbert et al.'s own fits say `k mu != 0` on IBM hardware
   (2020–2023, 5-qubit machines); problem 8's §11.5/§11.6 say so on a 156-qubit Heron in 2026 with
   an 8.3-SE separation and a -0.371-bit directional shift. **Nobody has published the
   consequences for QAE.**
2. **A bias behaves categorically differently from a decay.** Depolarizing noise costs
   *variance*, which more shots recover — this is precisely what noise-aware QAE sells. A coherent
   phase offset `mu` per iterate makes the inferred angle converge to `theta + mu/2` regardless of
   shots or depth. At this repo's tolerance band a bias of `1e-2` is the whole answer. Whether the
   floor sits at `1e-2` or `1e-5` on current hardware is unknown and decides the question.
3. **The failure margin is small enough to be interesting.** §5.3 puts the shortfall at 13.6x in
   `p_2q` (measured) or 4.3x (calibrated), not the thirteen orders of magnitude that closed
   problem 8. A criterion this tight deserves its inputs measured rather than assumed —
   especially since problem 8 established that IBM's published calibration is **optimistic by
   2–3x** for exactly this kind of extrapolation.
4. **The dominant term is one nobody has flagged.** §5.3 shows `2 p_2q t_rep` exceeds `t_2q` by
   54x at current parameters: QAE on superconducting hardware is **reset-limited, not
   gate-limited**. That is a falsifiable, actionable claim absent from §2–§3.

### 7.3 What a rigorous noiseless-first analysis looks like

Exactly the problem-8 shape: settle it by exact computation, then spend at most one small job.

* **Gate 0 — exact classical ground truth.** Pick the smallest oracle for which the amplitude is
  known in closed form and the Grover iterate is a handful of two-qubit gates (a 2–3 qubit `A`
  with `a = sin^2(theta)` fixed analytically, as Herbert et al. and Tanaka et al. both use).
  Verify by statevector that the transpiled `Q^m A` reproduces `sin^2((2m+1)theta)` to machine
  precision, on the same "any deviation is a bug, not a modelling error" standard problem 8's
  Gate 1 used (it reached `9.2e-15`).
* **Gate 1 — the general-channel bound, derived and checked.** Generalise §5.2 from the
  depolarizing family to `p(m) = 1/2 - (1/2) D_m cos(2(2m+1)theta + 2 phi_m)` with arbitrary decay
  `D_m` and phase `phi_m`. Compute Fisher-information-per-oracle-call, get `S_max` as a
  variational problem over schedules, and confirm it collapses to `1/(2 e gamma)` at
  `D_m = e^{-gamma(2m+1)}, phi_m = 0`. Add the bias term to the *estimator* and show the
  Cramér–Rao bound no longer controls the MSE — the floor is `|d theta/d phi| * phi`, not a
  variance.
* **Gate 2 — the falsification trigger, pre-registered.** State before any hardware: the quantum
  route re-opens only if `Phi < 1` is achievable with an oracle of at least one two-qubit gate
  *and* the measured bias floor is below the target `eps`. §5.3 already shows the first condition
  fails at both the calibrated and the measured `p_2q`, so **on present numbers the pre-registered
  answer is NO-GO and no hardware outcome flips it** — exactly the commitment problem 8 §9.1 made
  and kept.
* **Gate 3 — the minimal measurement, and only if Gate 2's inputs are the thing in doubt.** One
  job, one backend, ~6 circuits: sweep `m = 0, 1, 2, 4, 8, 16, 32` on the Gate-0 oracle at fixed
  `theta`, 20 000 shots each, twirling and dynamical decoupling **off** (problem 8 §11.2's reason
  applies verbatim: measurement twirling would symmetrise the readout channel and erase the very
  bias being looked for). Fit `D_m` and `phi_m`; report `gamma_eff`, the bias floor, and the ratio
  of `gamma_eff` to the calibration-derived prediction — the direct QAE analogue of problem 8's
  3.16x mirror-control finding. Cost estimate on problem 8's measured basis
  (`(duration + 250 us) x 20 000` per circuit) is well under 30 of the 566 remaining QPU-seconds.
  The deliverable is a *number that generalises*: the maximum QAE speedup physically attainable on
  a 2026 Heron device, measured rather than assumed.
* **Gate 4 — the classical control that problem 8 taught us to build first.** Before any of the
  above, implement the importance-sampled / saddlepoint version of one of problem 7's null tails
  and measure how much it moves the achievable p-value resolution. If a `1e-4` p-value becomes
  affordable classically, the quantum question is moot in the same way problem 8's Arm Q0 made the
  sampling question moot at 13 qubits. **This is the highest-value item in the list and it costs
  zero QPU-seconds.**

### 7.4 What this cannot establish

* It cannot refute QAE. The speedup is a theorem, and at `eps = 1e-6` on a fault-tolerant machine
  it is real. What §5 establishes is narrower and is exactly what problem 9 needs: *for this
  repo's Monte Carlo workloads, at the tolerances its inference actually uses, on the hardware
  this account actually has, QAE is not an accelerator.*
* It cannot settle the fault-tolerant question. That is Chakrabarti et al.'s and Babbush et al.'s
  territory, and their answer (10 MHz logical clock, `T* = 320 days`) is discouraging but not this
  repo's to test.
* It says nothing about non-Monte-Carlo quantum algorithms. The `Phi` criterion is specific to
  amplitude estimation's structure: one measured qubit, a repeated Grover iterate, and a classical
  competitor that samples the same integrand.

---

## 8. Sources

Read in full (PDF, including appendices and numerical sections):

1. Brassard, Høyer, Mosca & Tapp, *Quantum Amplitude Amplification and Estimation*, quant-ph/0005055.
2. Montanaro, *Quantum speedup of Monte Carlo methods*, arXiv:1504.06987, Proc. R. Soc. A 471, 20150301 (2015).
3. Suzuki, Uno, Raymond, Tanaka, Onodera & Yamamoto, *Amplitude Estimation without Phase Estimation*, arXiv:1904.10246, Quantum Inf. Process. 19 (2020), doi:10.1007/s11128-019-2565-2.
4. Grinko, Gacon, Zoufal & Woerner, *Iterative Quantum Amplitude Estimation*, arXiv:1912.05559, npj Quantum Inf. (2021).
5. Aaronson & Rall, *Quantum Approximate Counting, Simplified*, arXiv:1908.10846, SOSA 2020, doi:10.1137/1.9781611976014.5.
6. Nakaji, *Faster Amplitude Estimation*, arXiv:2003.02417.
7. Giurgica-Tiron, Kerenidis, Labib, Prakash & Zeng, *Low depth algorithms for quantum amplitude estimation*, arXiv:2012.03348, Quantum (accepted 2022-06-20).
8. Tanaka, Suzuki, Uno, Raymond, Onodera & Yamamoto, *Amplitude estimation via maximum likelihood on noisy quantum computer*, arXiv:2006.16223, Quantum Inf. Process. 20, 293 (2021).
9. Herbert, Williams, Guichard & Ng, *Noise-Aware Quantum Amplitude Estimation*, arXiv:2109.04840v4 (2024).
10. Giurgica-Tiron, Johri, Kerenidis, Nguyen, Pisenti, Prakash, Sosnova, Wright & Zeng, *Low depth amplitude estimation on a trapped ion quantum computer*, arXiv:2109.09685, Phys. Rev. Research 4, 033034 (2022).
11. Certo, Pham & Beaulieu, *Benchmarking Amplitude Estimation on a Superconducting Quantum Computer*, arXiv:2201.06987.
12. Herbert, *The Problem with Grover-Rudolph State Preparation for Quantum Monte-Carlo*, arXiv:2101.02240, Phys. Rev. E 103, 063302 (2021).
13. Chakrabarti, Krishnakumar, Mazzola, Stamatopoulos, Woerner & Zeng, *A Threshold for Quantum Advantage in Derivative Pricing*, arXiv:2012.03819, Quantum (accepted 2021-05-19).
14. Babbush, McClean, Newman, Gidney, Boixo & Neven, *Focus beyond quadratic speedups for error-corrected quantum advantage*, arXiv:2011.04149, PRX Quantum 2, 010103 (2021).
15. Labib, Clader, Stamatopoulos & Zeng, *Quantum amplitude estimation from classical signal processing*, arXiv:2405.14697.
16. Fukuzawa, Ho, Irani & Zion, *Modified Iterative Quantum Amplitude Estimation is Asymptotically Optimal*, arXiv:2208.14612.

Read in part (abstract, results and the sections cited):

17. Rall & Fuller, *Amplitude Estimation from Quantum Signal Processing*, arXiv:2207.08628, Quantum 7, 937 (2023).
18. Braun, Decker, Hegemann & Kerstan, *Error Resilient Quantum Amplitude Estimation from Parallel Quantum Phase Estimation*, arXiv:2204.01337.
19. Kirke, *Quantum Amplitude Estimation for Catastrophe Insurance Tail-Risk Pricing: Empirical Convergence and NISQ Noise Analysis*, arXiv:2603.15664 (2026). **Preprint, solo author, simulator-only — flagged accordingly wherever cited.**
20. Woerner & Egger, *Quantum risk analysis*, arXiv:1806.06893, npj Quantum Inf. 5, 15 (2019); Stamatopoulos et al., *Option Pricing using Quantum Computers*, arXiv:1905.02666, Quantum 4, 291 (2020) — background on the finance oracles whose gate counts §5.2 uses.
21. Herbert, *Quantum Monte Carlo Integration: The Full Advantage in Minimal Circuit Depth*, arXiv:2105.09100, Quantum 6, 823 (2022).
22. Intallura, Korpas, Chakraborty, Lawrence, Wodecki, Kungurtsev & Marecek, *A Survey of Quantum Alternatives to Randomized Algorithms: Monte Carlo Integration and Beyond*, arXiv:2303.04945.
23. Dalzell, McArdle, Berta et al., *Quantum algorithms: A survey of applications and end-to-end complexities*, arXiv:2310.03011 — consulted for the end-to-end framing of §4.

Repo sources:

24. `notes/problem8_synthetic_market_transport/nisq_validation_design.md` §§5, 7.2, 11.1, 11.5–11.7, 12 — every device number in §5 (`p_2q` calibrated and measured, `rep_delay`, shot cycle, the depolarizing-model failure, the directional bias).
25. `applications/problem7_statarb_realpair_results.md` D3, §"Nulls" — the 2 000-replication null engine and the 100-replication compute wall that motivates §5.4.
26. `papers/synthetic_market_transport_survey.md` §§3.4, 4.4 — the precedent for benchmarking a quantum method against the classical method actually in use.
