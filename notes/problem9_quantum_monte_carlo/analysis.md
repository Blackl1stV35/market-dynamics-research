# Problem 9 - Does quantum amplitude estimation accelerate *this* repo's Monte Carlo?

*Branch `problem9-quantum-monte-carlo`. Written 2026-08-12, downstream of
`papers/quantum_monte_carlo_survey.md` section 7 and of
`notes/problem8_synthetic_market_transport/nisq_validation_design.md`, whose
discipline this document follows: **settle the question by exact noiseless
computation first; hardware, if at all, comes last and minimal.***

**Status: DECIDED, NOISELESSLY. NO-GO. Zero QPU-seconds spent (0 of the 566
remaining); no network call was made at all - every device number is read from
problem 8's committed `ibm_marrakesh` snapshot and hardware results.**

Code: `research/problem9_quantum_monte_carlo/`
(`p9_target.py`, `p9_bound.py`, `p9_circuit.py`, `p9_oracle.py`,
`p9_control.py`, `p9_verdict.py`). Every number below is emitted into
`research/problem9_quantum_monte_carlo/results/*.json` by those scripts. None is
hand-transcribed.

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| What is the target task? | The **one-sided empirical tail of `D_trip` under the matched Model-M null N1** at the primary span `T = 224 d` - problem 7's decisive contrast P4. Tightest pair **STORJ/BAT**, `D_trip = 6.229`, `p_hat = 0.0205 +- 0.0031` at the 2 000 replications the study ran (section 1). |
| Is the noiseless prize worth having? | **Barely.** At the tolerance the *decision* needs (`eps = 0.00608`, to separate `p_hat` from the Holm threshold `0.05/6`), state-of-the-art csAE needs **1 415 applications of `A`** against **2 087** classical replications: a **1.47x** speedup. The classical job takes **20 seconds** on this laptop. At `eps = 0.01` the speedup is **0.90x** - quantum is *worse*. Section 2. |
| What does the oracle actually cost? | One replication draws **97 797 Gaussian variates** and does **2.0e6** floating-point operations. As a reversible circuit that is **3.1e6 qubits** at 32-bit variates and, at the most generous conceivable floor of one two-qubit gate per classical flop, **2.0e6 CZ**. Section 5. |
| Does a Grover iterate on real hardware have room for it? | **No, by 4-5 orders of magnitude.** At `ibm_marrakesh`'s *measured* per-CZ infidelity 0.00737 the entire two-qubit-gate budget for **any** speedup is **24 CZ** (closed form 24.9), i.e. at most **48 random bits per sample**. The target task needs 3.1e6 random bits - **65 198x** over budget on an assumption-free bound alone. Section 6. |
| What is the largest task that *does* fit? | Built and transpiled, not estimated: a **1-observation sign-flip permutation test (2 randomisations)** at the measured error rate; a **7-observation one (128 randomisations)** at the calibrated rate. Both are exactly enumerable by hand. Section 6.2. |
| Is there a result that kills it independently of all of that? | **Yes, and it is new. Theorem 2 (section 4.2): if the coherent per-Grover-iterate phase is unknown, the Fisher information about `theta` per oracle call never exceeds the classical value 4 - the speedup is exactly zero, for every schedule, every depth, every shot count and every noise level.** Verified over 3 000 random schedules (max ratio 0.617) and exactly in closed form for two-point schedules. |
| Gate 0 - does the circuit reproduce the closed-form amplitude? | **Yes, to machine precision.** Max abs(P(marker) - sin^2((2m+1)theta)) over `m = 0..6` and three oracles: **9.5e-13**; transpiled `A` against the exact enumerated amplitude: **1.7e-15**. Section 3. |
| Should we spend real QPU seconds? | **NO-GO.** All three pre-registered Gate-2 conditions fail, two by 3-5 orders of magnitude and the third structurally. Worse, the minimal job that *would* measure the one unmeasured constant **cannot deliver its own read-out**: at 20 000 shots only `m = 0` and `m = 1` clear shot noise, which is two points for a two-parameter model. Section 10. |
| Did the classical control rescue anything? | **Honest no.** Generalised-Pareto tail extrapolation on 20 disjoint 2 000-replication blocks of a fresh **40 000-replication** reference null buys only **1.1x - 3.1x**, and Cornish-Fisher is *worse* than naive. Reported as a negative, not buried. Section 8. |

**Bottom line.** Problem 8's quantum RBM failed because the algorithm had no
proven speedup and lost by thirteen orders of magnitude. QAE is different: the
speedup is a theorem. It fails here for three independent reasons, any one of
which is sufficient - **the prize is 1.5x at this repo's real tolerance, the
oracle is five orders of magnitude too large for the device, and an unknown
coherent phase reduces the speedup to exactly one.** The third is a general
result about QAE that appears in none of the 23 papers the survey read.

---

## 1. The target task, taken from this repo's own machinery

Not invented for this study. `applications/problem7_statarb_realpair_results.md`
section 4 (iii) reports the decisive contrast **P4**,
`D_trip = Theta_hat * mean(m_full^2 - m_op1^2)/2`, graded against a **matched
Model-M null N1** - a simulation of Model M at each pair's own measured
`(kappa, s, sigma_B, chi, drift_B)`, run through the *identical* estimator over
the *identical* anchor geometry, 2 000 replications per pair. The quantity a
quantum computer would estimate is the tail probability

```
p(pair, T) = P_N1[ D_trip^sim  >=  D_trip^obs ] .
```

Recomputed from the committed null draws (`p9_target.py`, primary span 224 d):

| pair | `D_trip^obs` | exceedances / 2 000 | `p_hat` | MC s.e. |
|---|---:|---:|---:|---:|
| **STORJ/BAT** | **6.229** | **40** | **0.0205** | **0.0031** |
| IOST/KSM | 4.727 | 102 | 0.0515 | 0.0049 |
| ADA/XTZ | 2.498 | 473 | 0.2369 | 0.0095 |
| AVAX/NEAR | 2.637 | 539 | 0.2699 | 0.0099 |
| XLM/RSR | 0.649 | 1 579 | 0.7896 | 0.0091 |
| AAVE/COMP | -1.661 | 1 999 | 0.9995 | 0.0005 |

Six pairs are Holm-corrected, so the decision threshold on the smallest `p` is
`0.05/6 = 0.008333`. Separating `p_hat = 0.0205` from that at two standard
errors needs `eps = 0.006078`, i.e. **2 087 replications** - which is what was
run. **At the tolerance the inference actually needs, the classical job is
already done, and it takes 20.2 seconds.**

An independent 40 000-replication run (section 8) puts the same tail at
**0.01710**, 1.1 s.e. from the 2 000-replication value - the estimator and the
pipeline are wired correctly.

### 1.1 The one place a real compute wall exists

Deviation **D3** of that study: G7-filtering the nulls "requires an
Engle-Granger test at every anchor of every replication (171 x 2 000 per pair).
That is affordable at 100 replications ... but not at 2 000." Measured here:

| workload | per replication | 2 000 reps | `p = 1e-3` at 10 % rel. (3.84e5) | `p = 1e-4` at 10 % rel. (3.84e6) |
|---|---:|---:|---:|---:|
| plain N1 null | **9.66 ms** | 19 s | 1.03 h | **10.3 h** |
| G7-filtered null | **856 ms** | 28 min | 91 h | **913 h** |

So the honest statement of where a quantum accelerator *would* be worth having
is the bottom-right cell: **913 hours**. That is the target this analysis
steel-mans against, not the 20-second one.

---

## 2. The noiseless prize, at this task's own tolerances

Before any noise: csAE (Labib-Clader-Stamatopoulos-Zeng 2024), the best
published constant at `~4.3/eps` **Grover-operator** queries, converted to
applications of `A` by the factor 2 that `Q = A S0 A^dag S_chi` demands, against
a two-sided 95 % normal interval on a Bernoulli at `p_hat = 0.0205`:

| target | `eps` | classical replications | csAE `A`-applications | speedup | max Grover depth | classical wall clock |
|---|---:|---:|---:|---:|---:|---:|
| **the decision** | **0.00608** | **2 087** | **1 415** | **1.47x** | 42 | **20.2 s** |
| - | 0.01 | 771 | 860 | **0.90x** | 26 | 7.4 s |
| - | 0.005 | 3 084 | 1 720 | 1.79x | 51 | 29.8 s |
| - | 0.001 | 77 098 | 8 600 | 8.96x | 256 | 744.6 s |

The "quadratic speedup" at this repo's operating point is **1.5x**, and at
`eps = 0.01` it is a **slowdown**. This is the survey's section 5.1 finding,
instantiated on the actual statistic rather than at a round-number tolerance:
the realised factor is `0.112/eps`, and `eps` here is 6e-3, not 1e-6.

Everything after this section asks whether even *that* 1.5x survives. It does
not, three times over.

---

## 3. Gate 0 - the circuit, and the standard it is held to

### 3.1 The oracle: a real inference primitive, exactly solvable

Every null test in problems 1-8 is a tail probability of a statistic under a
randomisation law. The smallest exactly-solvable member of that family is the
**sign-flip (Fisher randomisation) permutation test**

```
a  =  2^{-k} * #{ eps in {0,1}^k : sum_i eps_i c_i  >=  T } ,   theta = arcsin(sqrt(a))
```

for integer weights `c_i`. It is a genuine primitive (the paired permutation
test), its amplitude is *defined* by enumeration rather than approximated, and
it has the same three-part structure as the Model-M null of section 1: draw
randomness, accumulate a statistic, compare to a threshold. So a gate count here
is a floor for anything this repo would actually want.

The circuit (`p9_circuit.py`), built as cheaply as is known how - every choice
generous to the quantum side:

* `k` "sign" qubits into uniform superposition by `H^k` - the randomness;
* `b` accumulator qubits, added into by a **Fourier-basis (Draper) adder**, the
  cheapest published adder in two-qubit-gate count: one controlled phase per
  (weight, accumulator qubit) pair, no carry chain, no ancillas. The adder's
  bit convention is **verified, not assumed** - `QFT . add(c) . QFT^dag` maps
  `|a> -> |a+c mod 2^b>` for all 256 `(a, c)` pairs at `b = 4`, max error
  **7.8e-16**;
* the accumulator is **pre-loaded with `R - T`**, `R = 2^(b-1) > sum c_i`, so
  "sum >= T" is exactly "the accumulator's most significant bit is 1". **The
  comparator is therefore free**: no comparison circuit, no marker ancilla, no
  uncomputation. `S_chi` is a single `Z` - zero two-qubit gates.

```
A = H^k . load(R-T) . QFT_b . [ k*b controlled phases ] . QFT_b^dag
Q = A S0 A^dag S_chi ,   S0 = I - 2|0..0><0..0| on all k+b qubits
```

### 3.2 The gate

Because `a` is *defined* by enumeration, `P(marker = 1)` after `Q^m A` **must**
equal `sin^2((2m+1) theta)` exactly; any deviation is a bug, not modelling
error. Statevector, `m = 0..6`, three different oracles:

| oracle | `k` | `b` | qubits | `a` exact | max abs(P_sv - sin^2((2m+1)theta)) | transpiled `A` vs exact `a` |
|---|---:|---:|---:|---:|---:|---:|
| `c = (1,2,3,4,5,6)`, `T = 13` | 6 | 6 | 12 | 22/64 = 0.34375 | **6.95e-13** | **4.44e-16** |
| `c = (3,1,4,1,5)`, `T = 8` | 5 | 5 | 10 | 15/32 = 0.46875 | 2.91e-13 | 6.66e-16 |
| `c = (2,3,5,7,11,13,17)`, `T = 32` | 7 | 7 | 14 | 55/128 = 0.4296875 | 9.53e-13 | 1.67e-15 |

**Gate 0: PASS.** The 1e-13 in the middle column is the accumulation over a
seven-fold composition of the Grover iterate; a single transpiled `A` reproduces
the exact amplitude to **1.7e-15**, the same standard problem 8's Gate 1 met at
9.2e-15.

### 3.3 What it costs in CZ, routed onto the real device

Transpiled to `cz/sx/rz/x` at `optimization_level=3`, both free of topology and
routed onto the **real 156-qubit `ibm_marrakesh` heavy-hex coupling map** (176
edges, from problem 8's committed snapshot of 2026-08-11):

| `k` | `b` | qubits | controlled phases | CZ(`A`) all-to-all | CZ(`A`) routed | CZ(`Q`) all-to-all | CZ(`Q`) routed |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 4 | 7 | 24 | **43** | **84** | 210 | 409 |
| 4 | 5 | 9 | 40 | 70 | 131 | 392 | 823 |
| 5 | 5 | 10 | 45 | 79 | 159 | 490 | 1 107 |
| 6 | 6 | 12 | 66 | 118 | 245 | 800 | 2 092 |
| 7 | 6 | 13 | 72 | 129 | 270 | 974 | 2 748 |
| 8 | 7 | 15 | 98 | 174 | 360 | 1 384 | 3 786 |
| 9 | 7 | 16 | 105 | 187 | 428 | 1 562 | 4 326 |

**1.78 CZ per controlled phase free of topology, 3.79 routed** - heavy-hex
routing costs 2.1x, the mirror image of the effect problem 8 measured when a
bespoke swap network beat the transpiler by 39 %.

---

## 4. Gate 1 - the general-channel bound, derived and checked

Model: after `m` Grover iterates, `x = 2m+1` applications of `A`,

```
p_m  =  1/2  -  (1/2) * D_m * cos( 2(2m+1) theta + 2 phi_m )              (M)
```

with an **arbitrary** decay `D_m in [0,1]` and phase `phi_m`. Depolarizing is
`D_m = exp(-gamma x), phi_m = 0` (Tanaka et al. 2021); Herbert et al.'s Gaussian
model is `D_m = exp(-2 k sigma_m), phi_m = k mu_m`. This generalises survey
section 5.2 off the depolarizing family - which problem 8 falsified on this very
device (an **8.3-SE `lambda` split between two circuits of identical depth**).

### 4.1 (a) Decay: the speedup cap for an arbitrary envelope

Fisher information of one shot:
`I_m(theta) = 4 x^2 D^2 sin^2(u) / (1 - D^2 cos^2(u))`, `u = 2 x theta + 2 phi_m`.
For `c = cos^2(u)`, the map `c -> (1-c)/(1-D^2 c)` is strictly decreasing, so
`I_m <= 4 x^2 D_m^2`, attained at `u = pi/2`. **Checked numerically over an
(x, D, theta, phi) grid: maximum excess 1.5e-11, i.e. zero to floating point.**
Information *per application of `A`* is at most `4 x D_m^2`. A classical sample
is the `x = 1, D = 1` case, whose Fisher information in `theta` is exactly 4 for
every `theta`. Hence, by Cramer-Rao, for **any** schedule and **any** QAE
variant that samples (M) - MLAE, IQAE, power-law, QoPrime, csAE, QSP-AE,
canonical BHMT:

```
        S_max  =  sup_{m >= 0}  (2m+1) * D_m^2                            (S)
```

Collapse check, `D_m = exp(-gamma x)`: `sup_x x exp(-2 gamma x) = 1/(2 e gamma)`
at `x* = 1/(2 gamma)`. Numerically, over integer `x`, against the closed form:

| `gamma` | 1e-1 | 1e-2 | 1e-3 | 1e-4 | 1e-5 |
|---|---:|---:|---:|---:|---:|
| numeric `S_max` | 1.8394 | 18.3903 | 183.9394 | 1 839.3972 | 18 393.9721 |
| `1/(2 e gamma)` | 1.8394 | 18.3940 | 183.9397 | 1 839.3972 | 18 393.9721 |
| rel. diff | 1.2e-16 | 2.0e-4 | 2.0e-6 | 2.0e-8 | 2.0e-10 |

The survey's formula is recovered as the special case it always was. (S) also
prices non-exponential envelopes for free: for `D_x = exp(-gamma x^alpha)`,
`S_max = (2 alpha gamma)^(-1/alpha) exp(-1/alpha)` - a **stretched** decay
(`alpha < 1`) helps enormously (`alpha = 0.5, gamma = 1e-2` gives 1 353 rather
than 18.4) and a **compressed** one (`alpha > 1`, the signature of correlated or
coherent error) hurts. That is the first quantitative reason to care what the
real channel is.

### 4.2 (b) Phase: THEOREMS 1 AND 2 - the part that is new

Physically, a coherent over-rotation contributes `eps_c` per Grover iterate and
`eps_A` from the `A`/`A^dag` pair, so `phi_m = m eps_c + eps_A`.

**THEOREM 1 (non-identifiability).**
`2(2m+1)theta + 2 m eps_c + 2 eps_A = 2(2m+1)(theta + eps_c/2) + 2(eps_A - eps_c/2)`.
The three parameters enter only through two combinations, so
`dp/dtheta = 2 dp/d(eps_c) + dp/d(eps_A)` identically and the 3x3 Fisher matrix
has rank at most 2: **with both coherent phases unknown, `theta` is not
identifiable at all.** *Checked: over 200 random schedules the rank is 2 in every
case, normalised abs(det) at most 3.7e-18.*

**THEOREM 2 (the rate collapses to classical).** Take `eps_A` known - the most
favourable case in which `theta` is identifiable. Profiling out `eps_c`,

```
I_theta^eff  =  4 * min_s  sum_k N_k w_k ( (x_k - 1) s + 1 )^2 ,
        w_k = D_k^2 sin^2(u_k) / ( sin^2(u_k) + (1-D_k^2) cos^2(u_k) )  <=  1 .
```

Evaluating at `s = 0` gives `4 sum_k N_k w_k`, and `w_k <= 1`, `x_k >= 1`, so

```
   I_theta^eff  <=  4 sum_k N_k  <=  4 sum_k N_k x_k  =  4 * (total applications of A)
```

- **exactly the Fisher information of the same number of classical samples.**
Equality needs every `x_k = 1` (all shots at `m = 0`, i.e. classical sampling)
*and* `D = 1`: any use of depth makes it strictly worse.

> **If the coherent per-Grover-iterate phase is unknown, quantum amplitude
> estimation has no asymptotic speedup at all - for every schedule, every
> depth, every shot count, and every noise level.**

*Checked over 3 000 random schedules (random `m` sets up to 200, random shot
counts, random `gamma`, `theta`, `eps_c`): maximum
`I_theta^eff / (4 N_calls)` = **0.617**, zero violations, with the two
independent computations of `I_theta^eff` (matrix inversion; the variational
form) agreeing to 1e-6.*

The mechanism is visible in closed form for a two-point schedule
`{(m=0, N0), (m=M, N1)}` at `D = 1`: `I_theta^eff = 4 N0` **exactly**,
independent of `M` and of `N1`. The deep shots contribute *nothing* to `theta`;
they are entirely consumed identifying `eps_c`. Verified at
`A in {3, 9, 33, 129}`, `N0 in {100, 1 000}`, `N1 in {1 000, 100 000}`:
`Var(theta_hat) = 1/(4 N0)` in every cell.

A corollary worth stating because it closes the obvious escape route: the only
way to pin `eps_c` is to compare a deep circuit against a shallow one, and the
shallow arm's information about `theta` is exactly the classical rate. There is
no schedule in which the Grover depth pays for its own calibration.

**Corollary - the bias floor, if `eps_c` is ignored rather than estimated.**
Standard QAE assumes `eps_c = 0` and converges to `theta + eps_c/2`, i.e. to
`a_hat = sin^2(theta + eps_c/2)`, with
`abs(a_hat - a) = abs(sin(2 theta + eps_c) sin(eps_c/2)) <= abs(sin(eps_c/2))`
- a bias independent of shots **and** of depth:

| `eps_c` (rad) | 1e-1 | 3e-2 | 1e-2 | 3e-3 | 1e-3 | 1e-4 |
|---|---:|---:|---:|---:|---:|---:|
| floor on abs(da) | 5.0e-2 | 1.5e-2 | 5.0e-3 | 1.5e-3 | 5.0e-4 | 5.0e-5 |

This is why a bias is categorically different from a decay, as the survey said:
noise-aware QAE sells back *variance*. Nothing sells back a bias.

### 4.3 (c) How large is `eps_c` on hardware this account can reach?

`eps_c` is unmeasured on Heron-class devices - that is the survey's point. But
problem 8 bounds it **from below**, which is the direction that matters.

A purely incoherent channel cannot be angle-dependent. Problem 8 section 11.5
measured two circuits of **identical depth** (106 CZ) but different angles
returning XEB depolarizing fractions **0.399 and 0.476**, an 8.3-SE separation.
Converting each to a per-CZ infidelity gives 0.004792 and 0.006078; the
difference, **0.001286**, is angle-dependent and therefore coherent, so the
coherent fraction of the measured 0.00737 is

```
        eta  >=  0.212 .
```

A single-axis over-rotation `delta` costs infidelity `sin^2(delta/2)`, so
`delta = 2 asin(sqrt(eta p_2q)) = 0.0790 rad` per two-qubit gate. Accumulated
over `G` gates in a Grover iterate - random signs, the *favourable* assumption:

| `G` (2q gates per iterate) | `eps_c` (rad) | bias floor on `a` |
|---:|---:|---:|
| 3 | 0.137 | **0.068** |
| 27 (the whole budget at measured `p_2q`) | 0.411 | **0.204** |

Against a target `eps` of 6e-3. The bias floor is **one to two orders of
magnitude above the tolerance**, on a lower bound. Two caveats, stated rather
than buried: the 8.3-SE split could in principle be angle-dependence of the XEB
*estimator* rather than of the channel, and coherent errors on different qubit
pairs need not add along a common axis. Both are reasons the number is an
*order-of-magnitude* bound. Neither rescues anything, because sections 5-7 fail
without it.

---

## 5. The oracle: what the target task actually requires

Read off the source of `p7_rp_lib.simulate_modelM`, `Prefix` and `anchor_stats`,
for `n = 48 898` bars and 171 anchors:

| quantity | value |
|---|---:|
| Gaussian variates per replication (`z1`, `z2`, `x0`) | **97 797** |
| multiplies | 977 963 |
| adds | 1 026 861 |
| classical floating-point operations | **2.05e6** |
| measured wall clock | **9.66 ms** |

**Qubits.** In QAE the randomness cannot be measured or discarded - `A` must be
a unitary that `A^dag` undoes - so every variate persists:

| bits per variate | 16 | 32 | 53 (float64 mantissa) |
|---|---:|---:|---:|
| randomness qubits | 1 564 752 | **3 129 504** | 5 183 241 |
| + generous workspace (32 x 64) | 1 566 800 | **3 131 552** | 5 185 289 |

Against 156 on `ibm_marrakesh`, and these are *logical* qubits.

**Two-qubit gates**, in three tiers from "no reversible circuit can beat this"
to "what a real synthesis emits":

| tier | assumption | `G_A` (CZ) | `p_2q` needed for `S_max >= 1` |
|---|---|---:|---:|
| 0 | 1 two-qubit gate per classical flop (absurdly generous) | **2.05e6** | **9.0e-8** |
| 1 | Gidney temporary-AND floor, 16-bit | 5.46e8 | 3.4e-10 |
| 1 | Gidney temporary-AND floor, 32-bit | 2.08e9 | 8.8e-11 |
| 2 | Toffoli = 6 CX, 32-bit, Bennett uncompute | 2.45e10 | 7.5e-12 |

Survival of **one** application of `A` at the measured 0.00737 is `0.0` to
double precision in every tier. Even tier 0 - which no reversible circuit can
achieve - needs a two-qubit error rate of **9e-8**, i.e. a *logical* error rate,
i.e. full fault tolerance.

---

## 6. The device criterion, and the admissible-oracle set

### 6.1 An assumption-free lower bound on any Monte Carlo oracle

> **(LB1)** If one classical sample consumes `R` random bits, then `A` acts on
> at least `R` qubits carrying that randomness, and every one of them must
> influence the marked qubit - otherwise that bit could not affect the
> estimator. A two-qubit gate touches two qubits, so **`G_A >= R/2`**.

No assumption about how the estimator is computed. Combining with (S) - where at
`G_0 = 0` the closed form is `G_A <= 1/(2 e lambda)`,
`lambda = -ln(1 - p_2q)`:

| `p_2q` | max `G_A` for `S_max >= 1`, integer `m` (closed form `1/(2 e lambda)`) | **max random bits per sample** |
|---|---:|---:|
| **0.00737 (measured)** | **24** (24.9) | **48** |
| 0.00233 (calibrated) | 78 (78.9) | 156 |
| 1e-4 (hypothetical) | 1 830 (1 839) | 3 660 |
| 1e-6 (hypothetical) | >= 100 000 (183 940) | >= 200 000 |

The target task consumes **3 129 504** random bits at 32-bit variates - a factor
**65 198** over the measured budget, from (LB1) alone, before a single
arithmetic gate is counted.

### 6.2 The admissible-oracle set, from measured CZ counts

`S_max` for the oracles actually built and transpiled in section 3.3 (`G_0`
taken at Gidney's floor `2(n-2)` for the all-to-all column - the most generous
`S0` construction published):

| `k` | CZ(`A`) free | **`S_max` measured, free** | `m*` | `S_max` measured, routed | `S_max` calibrated, free | `p_2q` needed for `S_max = 1` |
|---:|---:|---:|---:|---:|---:|---:|
| 3 | 43 | **0.529** | **0** | 0.289 | 1.670 | 3.9e-3 (1.9x better) |
| 4 | 70 | 0.355 | 0 | 0.144 | 1.055 | 2.4e-3 (3.0x) |
| 5 | 79 | 0.311 | 0 | 0.095 | 0.922 | 2.2e-3 (3.4x) |
| 6 | 118 | 0.175 | 0 | 0.027 | 0.577 | 1.5e-3 (5.0x) |
| 9 | 187 | 0.063 | 0 | 0.002 | 0.418 | 9.3e-4 (7.9x) |

Two things to read off, and the second is the sharper.

* **`m* = 0` in every row.** At the measured error rate the optimal QAE
  "schedule" applies **no Grover iterate at all** - it is classical sampling of
  a quantum oracle, which is the exact trap the IonQ authors flagged about their
  own experiment, now quantified on this account's device. And even that is
  `S = 0.53`, i.e. **1.9x worse than sampling on a classical computer**, because
  the oracle itself decoheres.
* **The largest permutation test that admits *any* speedup**, inverting the
  measured `1.78 CZ` / `3.79 CZ` per controlled phase with the minimum
  accumulator width `b = ceil(log2(k+1)) + 1`:

| device | CZ budget for `A` | largest `(k, b)` all-to-all | randomisations | routed |
|---|---:|---|---:|---|
| **measured 0.00737** | **21** | **`k = 1`** | **2** | `k = 1` |
| calibrated 0.00233 | 75 | `k = 7` | 128 | `k = 3` |
| hypothetical 1e-4 | 1 827 | `k = 121` | 2.6e36 | `k = 62` |
| hypothetical 1e-6 | 100 000 | `k = 4 095` | - | `k = 2 047` |

> **The set of oracles that admit any QAE speedup on 2026 Heron-class hardware
> contains only problems that are exactly enumerable by hand.** A 1-observation
> permutation test has two randomisations; a 7-observation one has 128. The
> first point at which a permutation test becomes non-enumerable (`k = 121`)
> needs a two-qubit gate error of 1e-4 - **74x better than measured, 23x better
> than calibrated**, and comparable to a surface-code logical rate.

(Using the device's *best-decile* edges rather than problem 8's chosen subgraph
changes nothing: 0.00203 against 0.00233.)

---

## 7. Wall clock, with the gate-per-flop ratio measured rather than assumed

Survey section 5.3 derives
`Phi := 2 e p_2q f_clock (2 p_2q t_rep + t_2q) < 1`, in which the oracle size
cancels **because it assumes `G_A >= F`** - a reversible circuit has at least as
many gates as the classical computation. That ratio is now measured on the
smallest honest oracle (`k` weights = `k` adds + 1 comparison classically):

**median CZ per classical operation: 16.1 all-to-all, 33.8 routed.** Not 1.

| device | reset | `Phi` (survey, `G = F`) | `Phi` (measured CZ/op, all-to-all) | `Phi` (measured, routed) |
|---|---|---:|---:|---:|
| **measured 0.00737** | 250 us `rep_delay` | **150.4** | 2 425 | **5 075** |
| measured 0.00737 | 5 us active reset | 5.68 | 91.6 | 191.6 |
| calibrated 0.00233 | 250 us `rep_delay` | 15.6 | 251.9 | 527.1 |
| calibrated 0.00233 | 5 us active reset | 1.16 | 18.6 | 39.0 |

The survey's `Phi = 150.4` is reproduced exactly, and the honest figure is
**5 075** - the shortfall is 3-4 orders of magnitude in `Phi`, not two.

The survey's other structural finding is confirmed and worth repeating because
no paper in its 23 states it: with `p_2q = 0.00737` and `t_rep = 250 us`, the
reset term `2 p_2q t_rep = 3 685 ns` exceeds the gate term `t_2q = 68 ns` by
**54x**. **QAE on superconducting hardware is reset-limited, not gate-limited.**
Faster reset is worth more than better gates - up to a point, and that point
(row 2 above) is still 192x short.

---

## 8. Gate 4 - the classical control, and its honest negative

Problem 8's central methodological lesson was to benchmark against the classical
method actually in use. Here that means: before asking whether QAE could resolve
a null tail at 1e-3 to 1e-4, ask whether a variance-reduced classical estimator
already can.

A fresh **40 000-replication** reference null was generated for STORJ/BAT at
`T = 224 d` - the same Model-M simulation, the same estimator, the same 171
anchors - in **422 s at 10.5 ms/replication**. It was split into 20 disjoint
2 000-replication blocks (the budget the study actually spent) and each block's
tail estimated three ways: the naive empirical tail; a peaks-over-threshold
**generalised-Pareto** extrapolation (the standard device for permutation
p-values, Knijnenburg et al., Bioinformatics 25:i161, 2009); and a
**Cornish-Fisher** expansion.

| reference `p` | threshold | naive rel-RMSE (theory) | GPD rel-RMSE (rel. bias) | CF rel-RMSE (rel. bias) | best classical gain |
|---:|---:|---:|---:|---:|---:|
| 1.00e-2 | 6.921 | 0.231 (0.222) | 0.216 (+0.045) | 0.403 (+0.223) | **1.14x** |
| 3.02e-3 | 8.699 | 0.461 (0.406) | 0.363 (-0.065) | 0.678 (+0.287) | **1.62x** |
| 1.02e-3 | 10.427 | 0.886 (0.698) | 0.567 (-0.183) | 0.971 (+0.337) | **2.44x** |
| 5.25e-4 | 11.304 | 1.278 (0.976) | 0.727 (-0.101) | 1.361 (+0.579) | **3.08x** |

**Reported as a negative.** The survey's Gate 4 hoped that "if a 1e-4 p-value
becomes affordable classically, the quantum question is moot the way Arm Q0 made
problem 8's sampling question moot". It does not become *free*: GPD buys
1.1-3.1x, and Cornish-Fisher is **worse than naive** and badly biased upward
(+0.34 relative at 1e-3) because a 171-anchor average is not Gaussian enough in
its far tail. That is the honest result and it is recorded here rather than
dropped.

It does not change the verdict, and the reason is arithmetic: the naive
classical cost of `p = 1e-4` at 10 % relative is **10.3 hours on this laptop**
(section 1.1). QAE's entire theoretical prize there, per survey section 5.4, is
144x in *oracle calls* - and sections 5-6 show that oracle cannot be built at
any depth on any device this account can reach. The G7-filtered variant's 913
hours is a real wall, but it is a wall against a *classical* algorithmic problem
(an Engle-Granger test per anchor per replication), and the fix is a faster
Engle-Granger test, not a quantum computer.

---

## 9. Gate 2 - the pre-registered verdict

Frozen before any hardware contact, in the shape problem 8 section 9.1 used and
kept. **The quantum route re-opens only if all three hold simultaneously:**

| # | condition | measured value | verdict |
|---|---|---|---|
| **C1** | `S_max >= 1` for an oracle containing at least one two-qubit gate and at least as many random bits as the target task | `S_max = 0.529` for the *smallest oracle ever built here* (`k = 3`); random-bit budget **48** against **3 129 504** required (**65 198x**) | **FAIL** |
| **C2** | `Phi < 1` at the device's own reset time and gate error, with the measured gate-per-classical-op ratio | `Phi = 5 075` (150.4 under the survey's `G = F` assumption) | **FAIL** |
| **C3** | the coherent per-iterate phase `eps_c` is zero by construction, or known a priori to better than the target `eps` | `eps_c` is **unmeasured** on Heron-class hardware, and by **Theorem 2** an unknown `eps_c` reduces the attainable speedup to exactly **1.0** | **FAIL** |

### **VERDICT: NO-GO. No hardware outcome can flip any of the three.**

C1 and C2 are exact computations on committed device numbers, failing by 3-5
orders of magnitude. C3 is a theorem: it fails *structurally*, not
quantitatively - there is no value of `eps_c` that makes QAE faster than
classical Monte Carlo when `eps_c` is unknown, and there is no device
improvement that makes an unknown parameter known.

---

## 10. Gate 3 - the minimal hardware job, designed, costed, and NOT submitted

Designed in full so that the refusal is concrete rather than rhetorical.

**Oracle:** the `k = 3, b = 4` permutation test, 7 qubits, `a = 0.625` exactly.
**One job, 6 circuits, 20 000 shots each.** Twirling and dynamical decoupling
**off** - measurement twirling would symmetrise the readout channel and erase
the directional bias being sought (problem 8 section 11.2's reason, verbatim).

| circuit | CZ (routed) | scheduled duration | predicted survival at measured `p_2q` | signal / shot noise | usable? |
|---|---:|---:|---:|---:|---|
| `m = 0` | 84 | 6.1 us | 0.5372 | 76.0 | **yes** |
| `m = 1` | 493 | 22.4 us | 0.0261 | 3.69 | **yes** |
| `m = 2` | 902 | 38.8 us | 0.00127 | 0.18 | no |
| `m = 3` | 1 311 | 55.1 us | 6.1e-5 | 0.01 | no |
| `m = 4` | 1 720 | 71.5 us | 3.0e-6 | 0.00 | no |
| mirror `A . A^dag` | 168 | 9.4 us | 0.2886 | - | control |

**Cost: 36.1 QPU-seconds, 6.4 % of the 566 s remaining** - comfortably
affordable, and the same order as problem 8's 34 s.

### 10.1 Why it is nevertheless a NO

1. **It cannot deliver its own read-out.** Fitting both a decay `D_m` and a
   phase `phi_m` needs at least three Grover powers with signal. At 20 000 shots
   the predicted signal-to-shot-noise falls below 3 at `m = 2` and below 1 at
   `m = 3`. **Two usable points for a two-parameter model** leaves zero degrees
   of freedom to separate decay from phase - which is the entire purpose.
2. **There is nothing left to calibrate.** Problem 8's GO was justified in part
   because the Aer-from-calibration noise model made a falsifiable prediction
   that needed testing. That test has been run, on this exact device, and its
   output - the 3.16x mirror-control per-CZ penalty - is the *input* this
   analysis uses. Re-measuring it in a different circuit geometry is not new
   information.
3. **The one genuinely new measurable can only worsen the verdict.** `eps_c` is
   unmeasured, and measuring it would be publishable. But by Theorem 2 every
   possible value of `eps_c` confirms NO-GO: `eps_c = 0` is unfalsifiable from
   data (Theorem 1 says it is not identifiable), and any `eps_c > 0` adds a bias
   floor on top of an already-failed decay criterion. Spending QPU-seconds on a
   quantity whose every value confirms the same decision is exactly what problem
   8 section 9.1's discipline forbids.

### 10.2 The conditions under which to run it

Recorded so the refusal is falsifiable rather than final. Run this job if
**either**:

* this account gains access to a device with per-two-qubit-gate infidelity
  <= 1e-4 (74x better than measured), at which point C1 admits a `k = 121`
  permutation test with 2.6e36 randomisations and the question becomes live
  again; **or**
* the `phi_m` constant is needed for a *different* question than QAE speedup -
  in which case the job should be redesigned around a shallower oracle
  (`k = 1`, ~10 CZ) so that `m = 0, 1, 2, 4` all clear shot noise and the
  two-parameter fit is actually identified.

---

## 11. Corrections to the survey's own arithmetic

Both stated because they move the numbers **in the quantum method's favour** and
are still not enough. Recorded in the problem-8 section 12 spirit.

* **The `gamma` convention is inconsistent by a factor 2.** Survey section 5.2
  derives the Fisher bound with `x = 2m+1` counting applications of `A`, so its
  `gamma` is decay per `A`-application; but its instantiation table sets
  `gamma = 1 - (1-p_2q)^G` with `G` = two-qubit gates per **Grover iterate**,
  which is 2 `A`s. It also uses a *probability* where the model needs an
  *exponent*. Correcting both, at `G = 106` and the measured `p_2q`: the survey
  reports `S_max = 0.338`; the corrected value is **0.469**. Still below 1, so
  no conclusion moves.
* **`Phi` is generous by the gate-per-flop ratio.** Section 5.3's cancellation
  of the oracle size assumes `G_A >= F`. Measured here, the ratio is **16.1
  (free) / 33.8 (routed)**, so the honest `Phi` is 2 425-5 075 rather than
  150.4. This correction moves *against* the quantum method, and is the only one
  that does.

The survey's section 5.4 pincer - "the regime where QAE would help demands an
oracle containing less than one hundredth of a two-qubit gate" - is confirmed
with built circuits rather than estimates, and sharpened into section 6.2's
admissible-oracle set.

---

## 12. What this cannot establish

* **It does not refute QAE.** The quadratic speedup is a theorem and at
  `eps = 1e-6` on a fault-tolerant machine it is real. What is established is
  narrower and is exactly what problem 9 needs: *for this repo's Monte Carlo
  workloads, at the tolerances its inference actually uses, on the hardware this
  account actually has, QAE is not an accelerator - and at the tolerance the
  decision needs, the entire noiseless prize is 1.5x of a 20-second job.*
* **Theorem 2 is about an *unknown* coherent phase.** It does not apply to a
  device on which `eps_c` has been characterised to below the target tolerance
  and is stable between characterisation and use. No such characterisation
  exists for Heron-class hardware; establishing one is a real research
  programme, and section 10.2 says what it would take.
* **The oracle costs are for *this* estimator.** A Monte Carlo problem whose
  sample is cheap in random bits and expensive in arithmetic - a
  low-dimensional integral, say - sits in a different corner of the same
  criterion. Section 6.1's `R <= 48 random bits` is the general statement; the
  arithmetic bound is the binding one here and would need re-deriving elsewhere.
* **The classical control is one workload.** GPD's 1.1-3.1x is measured on the
  `D_trip` null of one pair at one span. Other statistics with heavier tails
  would favour extreme-value extrapolation more.
* **`eta >= 0.212` is a lower bound with caveats** (section 4.3), and the
  accumulation model for `eps_c` is heuristic. Nothing in sections 5-7, and
  nothing in Theorem 2, depends on it.
* **Timings are laptop timings.** `t_replication` measured 9.66 ms in one run
  and 15.79 ms in an earlier one under different load. Nothing here turns on a
  factor of two in the classical clock; the shortfalls are 3-5 orders of
  magnitude.

---

## 13. Reproduction

```
cd research/problem9_quantum_monte_carlo
python p9_target.py     # the target task, its tolerances, and the measured oracle cost
python p9_bound.py      # Gate 1: the general-channel bound, Theorems 1 and 2
python p9_circuit.py    # Gate 0: build, verify to 1e-13, transpile onto ibm_marrakesh
python p9_control.py    # Gate 4: 40 000-replication reference null, GPD vs CF vs naive
python p9_oracle.py     # the oracle resource model and the admissible-oracle set
python p9_verdict.py    # assemble, evaluate Gate 2, cost the unsubmitted Gate 3 job
```

Total: **0 QPU-seconds, 566 s of the monthly allowance still unspent.** The only
external inputs are problem 8's committed `ibm_marrakesh` snapshot and hardware
results, and problem 7's committed null draws - no network call was made.
