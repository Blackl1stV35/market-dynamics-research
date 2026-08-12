# Problem 10, attempt 1 — Quantum probability / path-integral formalism as a market model

*Branch `attempts/problem10-quantum_probability`. Written 2026-08-12, downstream of
`papers/synthetic_market_transport_survey.md` (the quantum-Boltzmann-machine no-go) and
`notes/problem9_quantum_monte_carlo/analysis.md` (the quantum-amplitude-estimation no-go), whose
discipline this document follows: real numbers from real files, closed-form derivations checked
numerically wherever possible, an explicit verdict table stated first, and an honest account of
what is and is not established.*

**Candidate, as selected by survey:** quantum-mechanical *formalism* as a modeling language for
markets, independent of quantum hardware — three sub-literatures: (a) Baaquie-style path-integral
option pricing and quantum-field-theoretic forward-rate models; (b) quantum walks as a generative
model of the price process; (c) quantum-like/quantum-probability models of decision-making
(Khrennikov; Yukalov–Sornette). The survey verdict that selected this candidate reached
`EARLY_KILL` on literature grounds (citation audit + Feynman-Kac / decoherence arguments, not
independent derivation or numerics). This attempt's job is to check those arguments by hand and
against real computation, not to re-read the same abstracts.

**Repo grounding, checked before writing anything else.** A repo-wide search for
`Baaquie|path integral|quantum walk|Schrodinger|Konno|Kendon|quantum probability` (excluding this
repo's unrelated "Schrödinger bridge" generative-modeling material, `papers/synthetic_market_
transport_survey.md` §2.3) returns **zero hits** — this is genuinely new ground for the repo, not
a re-tread. `ROADMAP.md` records two prior, closed quantum threads for comparison: problem 8
(quantum-assisted Boltzmann-machine sampling, killed on a *classical-tractability* argument — at
every scale this laptop can reach there is no sampling problem left for a quantum sampler to
accelerate) and problem 9 (quantum amplitude estimation, killed by three independent arguments: a
random-bit/qubit-count wall, a reset-time/gate-time wall, and a new theorem that an unknown
coherent phase collapses the speedup to exactly classical). This candidate needs **no quantum
hardware anywhere** — every claim below is checked by ordinary linear algebra, ODE integration, and
Monte Carlo on this laptop — so problem 9's device-snapshot numbers (`ibm_marrakesh`, 156 qubits,
device-median *calibrated* two-qubit error **0.00331**,
`research/problem8_synthetic_transport/nisq/results/backend_snapshot_ibm_marrakesh.json`, and a
separately *measured* effective per-CZ infidelity of **0.00737** backed out of a real 212-CZ
mirror-control circuit's hardware fidelity decay — 3.2x worse than that same circuit's own
calibrated prediction of 0.00233 —
`research/problem8_synthetic_transport/nisq/results/hw_comparison.json`,
`R3_mirror_control.hw_effective_per_cz_infidelity` vs. `R3_mirror_control.calibrated_mean_cz_error`)
are cited only for contrast in §5, never as a load-bearing input. *(Corrected during adversarial
verification — see preamble below — from an earlier draft that mislabelled 0.00737 as "the 13-qubit
subgraph's worst calibrated per-CZ infidelity" from `backend_snapshot_ibm_marrakesh.json`; that
file's actual worst calibrated edge in the subgraph is 0.003638. Both 0.00331 and 0.00737 are real,
repo-sourced numbers — the fix is only which file and which quantity each belongs to.)*

Code: `research/problem10_quantum_paradigms/` (`p10_pathintegral_gbm.py`,
`p10_pathintegral_stochvol.py`, `p10_forward_rate_field.py`, `p10_quantum_walk.py`,
`p10_quantum_probability.py`). Every number below is emitted into
`research/problem10_quantum_paradigms/results/*.json` by those scripts. None is hand-transcribed.
Total wall-clock for every numerical claim in this document: **193.0 s** on this laptop, 0
QPU-seconds, 0 GPU-hours.

---

> **ADVERSARIALLY VERIFIED 2026-08-12 — VERDICT: CONFIRMED, with four corrections, by three
> independent verifiers (converging PARTIAL -> CONFIRMED-with-corrections; none found any error
> that touches the headline NO-GO).** All three verifiers independently re-derived the Q1
> stochastic-volatility moment-ODE system from Ito's lemma by hand (one via sympy symbolic
> differentiation) and solved it with a different integrator (scipy RK45/Radau) than the note's own
> fixed-step RK4, matching to ~1e-13; independently reproduced Konno's exact constant
> `1-1/sqrt(2)` via a from-scratch quantum-walk simulator and, separately, direct integration of
> Konno's published closed-form limiting density; independently reproduced the Q3 interference
> arithmetic and the `p=1` exact-classical-walk reduction; and confirmed the 193.0s total and every
> cited repo file/number are real and traceable, not invented. Two verifiers ran a Cox-Ross-Rubinstein
> binomial tree and/or an independent Milstein-scheme Monte Carlo neither of which the original note
> used, as a further cross-check on the base-case duality. **Four corrections, applied above:**
> (1) the `0.28%` interference-free-phase-range figure (§0, §3.1) was a 721-point grid-quantization
> artefact (2 of 721 grid points land exactly on `cos`'s zero-crossings because 720 is divisible by
> 4) overstating the true continuum measure `~0.142%` by roughly 2x; the qualitative conclusion is
> unaffected. (2) The `0.00737` device number (§0) was mislabelled as "the 13-qubit subgraph's worst
> calibrated per-CZ infidelity" from `backend_snapshot_ibm_marrakesh.json` (whose actual worst edge
> is `0.003638`); it is in fact a different, real, repo-sourced number — an empirically *measured*
> effective per-CZ infidelity from a 212-CZ mirror-control hardware run
> (`hw_comparison.json:R3_mirror_control.hw_effective_per_cz_infidelity`). Explicitly non-load-bearing
> either way. (3) §1.2's Crank-Nicolson convergence ratios were mis-rounded (`4.05, 4.02, 4.03`
> stated; `4.046, 4.016, 4.006` computed exactly from the note's own committed JSON) — still
> converging to the correct `O(dx^2)` value of 4. (4) Proposition 2 (§4.1) originally cited "the
> direct simulation in §3.2" as evidence of a continuum-in-`p` collapse for Q3; that script tests
> only the two endpoints (`p=0`, `p=1`), not a `p`-sweep like Q2's genuine 8-point one — reworded to
> claim only what each simulation actually shows. One attribution imprecision (§2.1, Kendon-Tregenna
> vs. the broader contemporaneous decoherent-quantum-walk literature) was softened but not counted as
> a numeric correction, since no claimed number was wrong. Verification code:
> `D:/Temp/claude/d--xauusd-system/9c564d34-654f-4a6b-bd23-31779955c95a/scratchpad/p10_verify/`
> (session scratchpad, not repo-committed, per this project's convention for independent-verification
> scripts that share no code with the attempt under test).

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| **Q1 — Baaquie path-integral pricing (base case).** Is the "path integral" price a distinct computation from the classical Black–Scholes PDE price? | **No, and not even approximately — it is the identical number by construction.** Single-step Gaussian-propagator quadrature vs. closed-form Black–Scholes: abs diff **1.2e-9** (quadrature precision). Composing the propagator explicitly over `N = 1, 2, 4, 8, 16, 32, 64` Trotter slices by numerical convolution: max spread across all seven `N` values is **8.5e-14** — the "path integral" is *exactly* insensitive to how many slices you use, because summing over paths of a Gaussian process is a closed-form identity, not an approximation that improves with slice count. An unrelated, independent classical method (Crank–Nicolson finite differences on the same PDE) converges to the same price with its own, different (`O(dx^2+dt^2)`) error, from 0.211 down to 0.0032 as the grid is refined 8×. §1. |
| **Q1 (continued) — Baaquie stochastic-volatility path integral (the harder, headline claim).** Same duality for the 2-factor "Merton–Garman" OU-volatility model his 1997 paper is titled after? | **Yes, confirmed by two independent classical routes that never mention a path integral.** A hand-derived, closed 4-moment ODE system (Ito's lemma + Gaussian OU moments, no Monte Carlo, no PDE grid) gives `E[x_T]=4.613905`, `Var[x_T]=0.033326`. Direct Euler–Maruyama simulation of the same SDE (400k paths): `E[x_T]=4.613936±0.000288` (z=-0.11), `Var[x_T]=0.033160±0.000081` (z=2.04 at dt=1e-3, shrinking to **z=-0.32** at 4× finer dt) — the residual is Euler discretisation bias, not a real disagreement, confirmed by its own convergence. §2. |
| **Q1 — forward-rate quantum field theory.** Is Baaquie's "Gaussian quantum field" for the whole forward curve a distinct object from the classical stochastic-string HJM covariance kernel it is used to justify? | **No — they are defined to be the same number.** New general statement (Proposition 1, §1.4): for *any* Gaussian action, the path-integral propagator is algebraically identical to the inverse of the action's quadratic form, i.e. the covariance matrix of a classical Gaussian random field with that density — not merely equal in value but the same completing-the-square computation. Verified on a toy 8-maturity stiffness matrix: propagator by direct inversion vs. an independent linear-solve route agree to **1.0e-15**; Monte-Carlo-simulated covariance of a classical correlated-Brownian-shock construction converges to the propagator as sample size grows (rel. Frobenius error 0.079 → 0.0017 over `10^2`–`10^6` draws, log-log slope **-0.40**, consistent with the `n^{-1/2}` law an ordinary sample-covariance estimator obeys). §1.4. |
| **Q2 — quantum walks.** Is there a market-relevant regime with genuinely non-Gaussian statistics? | **Only in a regime that cannot observe a market at all.** Built a real 1D Hadamard quantum walk on this laptop and measured, not cited: the fully coherent walk's variance/`T^2` converges to **0.292894** at `T=800` against Konno's exact closed-form constant `1-1/√2 = 0.292893` — agreement to 5 significant figures — with fitted log-log slope **1.9997** (exactly the theorem's ballistic exponent 2). Adding a per-step position-measurement probability `p` (the Kendon–Tregenna decoherence model, implemented here as an explicit quantum-trajectory Monte Carlo, not assumed) collapses the slope smoothly and monotonically: **1.9983 (p=0) → 1.9087 (p=0.01) → 1.8398 (0.02) → 1.6497 (0.05) → 1.4674 (0.1) → 1.2547 (0.2) → 1.0847 (0.5) → 0.9755 (p=1, the pure classical random walk)**. Any nonzero tick-by-tick observation of price is a `p>0` measurement in this sense. §2. |
| **Q3 — quantum probability / quantum-like decision theory.** Is there genuinely non-Kolmogorov mathematical content anywhere in this candidate? | **Yes — the one candidate where the answer is really yes**, verified two independent ways (raw complex-amplitude arithmetic vs. the closed-form interference identity, agreeing to **1.1e-16**) on a toy two-path choice model: interference term **+0.2245**, nonzero (exceeding `1e-3`) for
**~99.86%** of phase values by continuum measure (closed form: `|cos(theta)|<0.00223` on an
interval of total measure `~0.142%` around `cos`'s two zeros — see §3.1's correction note for why
the naive 721-point grid count is a worse estimate of this). But it requires *exactly* the same structural condition as Q2's non-classical regime — the intermediate variable must never be measured. Verified directly: simulating the "measured" arm (2,000,000 trials) converges to the classical law (z = -0.52 SD from classical, **z = -636 SD from the quantum prediction**); the "unmeasured" arm converges to the quantum law (z = -0.72 SD from quantum, **z = +634 SD from classical**). The specific Yukalov–Sornette "quarter law" numeric claim was **not** independently reproduced (their construction was not read here); a generic uniform-phase toy calculation on this attempt's own model gives an average interference magnitude of 0.286, honestly labelled as not their result. No bridge from this micro-level object to any market-level (price-process) statistic was found or constructed here — same negative the survey already reported. §3. |
| **New argument this attempt adds** (the "genuinely new" bar the task set). | **Proposition 2, the "measurement fence" (§4.1).** Q2's and Q3's non-classical regimes are not two unrelated facts; they are the *same* structural requirement — coherent superposition over an unmeasured intermediate degree of freedom — applied to two different objects (a walker's position; a decision-maker's unresolved context). Both vanish identically, for reasons independent of the specific numbers, the instant that intermediate object is measured. A continuously-quoted market is, definitionally, a sequence of executed trades, each of which *is* a measurement of the price process in exactly this operational sense — so no market-price observable can retain either non-classical feature, for the same reason in both cases. This is the direct structural echo, in an unrelated sub-field, of problem 9's own Theorem 2 (an unknown coherent phase collapses QAE's speedup to exactly classical): coherence-dependent quantum advantages evaporate under precisely the condition — repeated observation — that a real, continuously-traded market imposes by construction. |
| **Resource check (inverted, as the survey found).** | No hardware wall exists to check — every computation in this document is small classical linear algebra, ODE integration, or Monte Carlo. That *removes* the fastest kill-path this repo's discipline usually reaches for; the verdict rests entirely on the mathematical-equivalence arguments above. Total wall-clock for every numerical result in this document: **193.0 s** (1.77 s + 96.43 s + 0.32 s + 94.33 s + 0.15 s across the five scripts), 0 QPU-seconds of the 566 remaining, 0 GPU-hours. §5. |
| **Overall verdict** | **NO-GO.** None of the three formalism families supplies a market-*process* model with mathematical content beyond its classical dual, in any regime a real, continuously-observed price series could occupy. Q1 is a proven, numerically airtight duality (not new — Feynman-Kac is a century-old theorem — but checked here rather than only cited, including for the harder stochastic-volatility and forward-rate cases the survey did not independently verify). Q2 and Q3 both contain genuinely non-classical mathematics, but Proposition 2 shows, for a new and general structural reason, that neither survives contact with an observable price process. §6. |

---

## 1. Q1 base case — Baaquie's Gaussian path integral is Black–Scholes, exactly

### 1.1 The theorem being instantiated

**Feynman–Kac (standard; Karatzas–Shreve, *Brownian Motion and Stochastic Calculus*, Thm 5.7.6;
Kac 1949).** For `dX_t = b(X_t) dt + sigma(X_t) dW_t` and a sufficiently regular payoff `g`, the
function `u(t,x) = E[ e^{-r(T-t)} g(X_T) | X_t = x ]` solves the backward Kolmogorov PDE
`u_t + b u_x + (sigma^2/2) u_xx - r u = 0`, `u(T, .) = g`, and `u` is *also* representable as
a Euclidean path integral over trajectories from `x` to `T` weighted by `exp(-S[path])` for
the action associated to the same generator. **These are two representations of one function, not
two computations that happen to agree.** Baaquie's own language makes the identification explicit
(J. Physique I 7 (1997) 1733: the path integral "recast[s] the equation of Merton and Garman");
what this section checks is that the identification is not merely asserted but reproduces the same
number to the precision each method is capable of.

### 1.2 Four independent numerical routes, base (GBM) case

Parameters: `S0=100, K=100, T=1, r=0.05, sigma=0.20` (`research/problem10_quantum_paradigms/
p10_pathintegral_gbm.py`, `results/p10_gbm_results.json`).

Baaquie's Hamiltonian for this case is `H = -(sigma^2/2) d^2/dx^2 - (r - sigma^2/2) d/dx`
in `x = ln S`; its propagator (the "path integral kernel") is, by direct diagonalisation, the
free-particle-with-drift heat kernel — a single Gaussian in `x` with mean
`x0 + (r - sigma^2/2) T` and variance `sigma^2 T`. That is not an approximation of the
Black–Scholes transition density; it *is* the Black–Scholes transition density, because both are
defined as the fundamental solution of the same PDE.

| route | method | price | vs. (A) |
|---|---|---:|---:|
| **(A)** | Black–Scholes closed form | **10.450583572185565** | — |
| **(B)** | single Gaussian-propagator integral (quadrature) — Baaquie's own derivation, carried out | 10.450583573428027 | **1.24e-9** |
| **(C)**, `N=1` | Trotter-composed path integral, 1 slice, FFT-convolution on a discretised `x`-grid | 10.450574471403327 | 9.10e-6 |
| **(C)**, `N=64` | same, 64 Trotter slices | 10.450574471403270 | 9.10e-6 |
| **(D)**, `200×200` grid | Crank–Nicolson finite difference (unrelated to path integrals) | 10.661323421619205 | 0.2107 |
| **(D)**, `1600×1600` grid | same, refined | 10.453820714667454 | 0.0032 |

Two things worth separating. **The multi-step composition (C) is exactly insensitive to `N`** —
the max spread across `N = 1, 2, 4, 8, 16, 32, 64` is `8.5e-14`, i.e. **zero to floating point**.
This is the sharpest way to see that "summing over paths" buys nothing beyond the single Gaussian
integral it collapses to: composing `N` short-time propagators by explicit convolution is an exact
algebraic identity for Gaussians (the sum of independent Gaussians is Gaussian), not an
approximation whose error shrinks as the number of path-integral slices grows — in contrast to a
genuine simulation method, where more steps should change the answer (in a controlled, convergent
way) if the object being approximated is not already closed-form. The `9.1e-6` gap between (B)/(C)
and (A) is a *discretisation-grid* artefact of the convolution's finite `dx`, orthogonal to `N`.
**The independent finite-difference route (D), which shares no code and no derivation with (B)/(C),
converges to the same number from a completely different direction, with its own characteristic
error law** — the ratio of successive (D) errors as the grid is doubled, computed exactly from the
full-precision values in `results/p10_gbm_results.json` (`0.21074/0.05209 = 4.046`,
`0.05209/0.01297 = 4.016`, `0.01297/0.00324 = 4.006`; corrected during adversarial verification from
an earlier draft's rounding slip of `4.05, 4.02, 4.03`), matching Crank–Nicolson's `O(dx^2+dt^2)`
second-order convergence exactly (halving the grid step should quarter the error; it does, three
times in a row, converging toward the theoretical ratio of 4.0 as the grid refines). Three unrelated
numerical methods, one number.

### 1.3 The harder claim — Baaquie's own headline result, the stochastic-volatility model

Baaquie's 1997 paper is titled *"...with stochastic volatility"*; the base case above is a warm-up.
The real claim is the two-factor "Merton–Garman" model,

```
dx = (r - v^2/2) dt + v dW1,     dv = k(vbar - v) dt + eps dW2,     corr(dW1,dW2) = rho.
```

`research/problem10_quantum_paradigms/p10_pathintegral_stochvol.py`,
`results/p10_stochvol_results.json`. Parameters: `k=3.0, vbar=0.25, eps=0.15, rho=-0.5, v0=0.25`,
chosen so `P(v_t<0)` is negligible (`vbar` sits `4.08` equilibrium standard deviations from 0).

**Route 1 — a hand-derived, closed moment-ODE system, no path integral, no PDE grid, no Monte
Carlo anywhere.** Because `v_t` is Gaussian (an OU process), all of its own moments `E[v_t^n]` are
elementary closed-form functions of `t` (Vasicek-type formulas:
`m(t) = vbar + (v0-vbar) e^{-kt}`, `s2(t) = (eps^2/2k) (1 - e^{-2kt})`,
`E[v^2]=m^2+s2`, `E[v^3]=m^3+3*m*s2`, `E[v^4]=m^4+6*m^2*s2+3*s2^2`). Applying Ito's lemma to `x`,
`xv`, `xv^2`, `x^2` in turn and taking expectations gives a system that **closes exactly at 4th
order** (every term on the right-hand side is either one of the four state variables or one of the
elementary Gaussian moments above — re-derived here, not looked up):

```
dE[x]/dt    = r - E[v^2]/2
dE[xv]/dt   = r E[v] - E[v^3]/2 + k*vbar*E[x] - k*E[xv] + eps*rho*E[v]
dE[xv^2]/dt = r E[v^2] - E[v^4]/2 + 2k*vbar*E[xv] - 2k*E[xv^2] + eps^2*E[x] + 2*eps*rho*E[v^2]
dE[x^2]/dt  = 2r E[x] - E[xv^2] + E[v^2]
```

Integrated by RK4 (20,000 steps; Richardson check against 40,000 steps: max component
difference `1.8e-14`, i.e. the ODE solve itself is converged), this gives, with **no reference to a
Hamiltonian, a propagator, or a path integral anywhere in the derivation**:

```
E[x_T] = 4.613904627529169        Var[x_T] = 0.03332618968460821
```

**Route 2 — direct Monte Carlo of the SDE** (Euler–Maruyama, 400,000 paths, antithetic variates,
`dt=1e-3`): `E[x_T] = 4.613936 +/- 0.000288` (`z = -0.11` vs. route 1 — indistinguishable),
`Var[x_T] = 0.033160 +/- 0.000081` (`z = 2.04` vs. route 1). The `z=2.04` gap is exactly what an
`O(dt)` Euler-Maruyama discretisation bias predicts for a variance-type functional of a
non-linear-coefficient SDE; **re-running the identical simulation at 4× finer `dt` (2000 steps
instead of 500, same seed) moves the gap to `z=-0.32`** — a residual that *shrinks toward zero as
`dt` shrinks* is the signature of discretisation bias, not of a real disagreement between the two
routes, and this convergence check was run rather than assumed.

**Reading.** Two classical methods that share no code, no derivation, and (for route 1) no
stochastic simulation whatsoever agree on the first two moments of the terminal log-price under
Baaquie's own headline stochastic-volatility model, to within Monte Carlo noise that itself
shrinks correctly with the discretisation. This is the Feynman-Kac duality instantiated for the
*harder* case the survey only supported by citing the theorem's generality — done here as an
independent numerical check specific to this model, not previously in the repo or (as far as this
attempt's non-exhaustive search found) written down this concretely elsewhere.

### 1.4 The forward-rate quantum field theory — a general proposition, not just a citation

The survey's account of Baaquie's most ambitious extension — treating the whole forward-rate curve
as a Gaussian quantum field — rests on citing Kennedy (1994/1997) and Santa-Clara & Sornette
(*Review of Financial Studies* 14(1), 2001) as the classical "stochastic string" HJM model the field
theory reduces to, without re-deriving the reduction. This attempt states and checks the general
fact that makes the reduction automatic, in `research/problem10_quantum_paradigms/
p10_forward_rate_field.py`, `results/p10_forward_rate_field_results.json`.

> **Proposition 1 (Gaussian path integrals are trivial as propagators).** Let `M` be any symmetric
> positive-definite `N x N` matrix (a discretised "action" for a Gaussian field `f`, e.g. Baaquie's
> or Kennedy's curvature-penalising stiffness operator on the maturity axis). Define the path
> integral two-point function
> `< f_i f_j > = [ integral of f_i f_j exp(-0.5 f^T M f) df ] / [ integral of exp(-0.5 f^T M f) df ]`.
> Then `< f_i f_j > = (M^{-1})_{ij}`, exactly — the same number, by the same completing-the-square
> computation, as the covariance matrix of a classical Gaussian random vector with density
> proportional to `exp(-0.5 f^T M f)`. **Proof.** Standard multivariate-Gaussian moment identity
> (the defining property of a Gaussian integral); no finance content anywhere in the statement or
> proof.

The content of "quantum field theory of the forward-rate curve" is therefore, for any Gaussian
action, definitionally the classical Gaussian-random-field / stochastic-string generalisation of
HJM — "propagator" and "covariance kernel" are not two objects proven equal; they are one
object under two names. Checked concretely on a toy `N=8`-maturity curve with a curvature-penalty
stiffness matrix `M = mu * (D2)^T D2 + m * I` (`mu=4`, `m=0.15`, `D2` a discretised second
difference; `M` confirmed SPD, eigenvalues in `[0.150, 66.22]`):

* **Propagator by direct inversion vs. an independent linear-solve route** (`np.linalg.solve` on a
  single column, sharing no numerical routine with the full matrix inverse): max difference
  **1.0e-15**.
* **Sampling directly from a classical Gaussian with covariance `G = M^{-1}` via its Cholesky
  factor** (exactly Kennedy/Santa-Clara–Sornette's "stochastic string" construction, with zero
  field-theoretic language anywhere in the code) and computing the empirical sample covariance:
  relative Frobenius-norm error to `G` falls **0.0788 → 0.0279 → 0.0093 → 0.0058 → 0.0017** over
  `10^2, 10^3, 10^4, 10^5, 10^6` draws, log-log slope **-0.40** — consistent with the `n^{-1/2}` law
  an ordinary sample-covariance estimator obeys (the modest deviation from the textbook `-0.5` is
  typical Monte Carlo noise at only 5 grid points on a log-log fit, not a discrepancy in the
  underlying claim, which is confirmed exactly by the first bullet's `1e-15` agreement).

This is a genuinely general statement (Proposition 1 needs nothing specific to interest rates,
Baaquie's stiffness form, or any particular `N`), and it settles the forward-rate case more
decisively than a citation does: **there is no `M` for which the "quantum field" propagator and
the classical covariance kernel could disagree**, because they are the same linear-algebra object
by construction, for every choice of action.

---

## 2. Q2 — quantum walks: the ballistic-to-diffusive collapse, built and measured

`research/problem10_quantum_paradigms/p10_quantum_walk.py`, `results/p10_quantum_walk_results.json`.

### 2.1 The theorems being instantiated (not re-derived)

**Konno's weak-limit theorem** (Konno 2002 and successors; see also Grimmett–Janson–Scudo): the
rescaled position of a fully coherent (zero intermediate measurement) 1D discrete-time Hadamard
quantum walk converges in law to a compactly supported, non-Gaussian, doubly-peaked distribution,
with `Var(X_t) ~ c * t^2` (ballistic), `c = 1 - 1/sqrt(2)` for the symmetric initial coin state used
here. **Kendon & Tregenna** (*Phys. Rev. A* 67, 042315, 2003) and the contemporaneous **Brun,
Carteret & Ambainis** (*Phys. Rev. Lett.* 91, 130602, 2003): the decoherent quantum-walk literature
of that period establishes that any nonzero per-step decoherence drives the walk from this ballistic
regime back into the classical diffusive (`Var(X_t) ~ t`) universality class. *(Attribution note,
adversarial verification: Kendon & Tregenna's own paper derives a decay-rate bound on how the
ballistic variance shrinks as `p` grows from 0; the general crossover result is more commonly
credited jointly to that paper and to Brun-Carteret-Ambainis. The qualitative claim used below —
and independently reproduced by direct simulation in §2.3 — is not in doubt; only the single-paper
attribution was over-precise.)*

### 2.2 Building the walk and reproducing Konno's constant

A real Hadamard-coin quantum walk was implemented (coin `H = (1/sqrt2) * [[1,1],[1,-1]]`,
conditional shift, symmetric initial coin state `(|up> + i|down>) / sqrt(2)`)
and evolved unitarily (zero measurement) for `T = 50, 100, 200, 400, 800` steps:

| `T` | measured `Var(X_T)` | `Var(X_T)/T^2` | Konno's exact constant `1-1/sqrt2` |
|---:|---:|---:|---:|
| 50 | 732.82 | 0.293128 | 0.292893 |
| 100 | 2929.42 | 0.292942 | 0.292893 |
| 200 | 11716.23 | 0.292906 | 0.292893 |
| 400 | 46863.43 | 0.292896 | 0.292893 |
| **800** | **187452.18** | **0.292894** | **0.292893** |

Agreement to **5 significant figures** at `T=800`, converging monotonically as `T` grows — exactly
the theorem's prediction, reproduced by direct simulation rather than assumed. Fitted log-log
slope of `Var(X_T)` against `T` over this range: **1.9997** (theorem: exactly 2).

### 2.3 Decoherence, implemented as an explicit quantum-trajectory Monte Carlo

At each step, independently with probability `p`, each ensemble member's walker position is
projectively measured (sampled from `|amplitude|^2` and collapsed) — the standard "quantum
trajectory" unravelling of a decoherence channel, and exactly Kendon & Tregenna's own model of
"measure the walker's position at each step with probability `p`." **A genuine bug was caught and
fixed while building this**: the naive estimator (averaging each trajectory's own *residual*
quantum variance) silently drops the *between-trajectory* variance of the collapsed means, which is
the entire signal once `p` is large enough that most trajectories are fully collapsed by the final
step. The corrected estimator uses the law of total variance,
`Var(X_T) = E[ Var(X_T | trajectory) ] + Var( E[X_T | trajectory] )`,
verified at `p=1` (full decoherence, i.e. an explicit classical +/-1 random walk) against the
closed-form classical answer `Var(X_T)=T`: measured `156.0` at `T=160` against `T=160` exactly
(well within the Monte Carlo standard error `~4.1` for 3000 trajectories).

`N_TRAJ = 3000`, `T = 20, 40, 80, 160`, log-log slope of `Var(X_T)` vs. `T` at each `p`:

| `p` | slope | | `p` | slope |
|---:|---:|---|---:|---:|
| 0.00 | **1.9983** | | 0.10 | 1.4674 |
| 0.01 | 1.9087 | | 0.20 | 1.2547 |
| 0.02 | 1.8398 | | 0.50 | 1.0847 |
| 0.05 | 1.6497 | | **1.00** | **0.9755** |

A **smooth, monotonic collapse** from the ballistic exponent 2 (unmeasured) to the classical
diffusive exponent 1 (fully measured every step), with even a tiny `p=0.01` already pulling the
slope down by `0.09` — reproducing Kendon–Tregenna's qualitative claim as a direct, quantitative
measurement on this laptop rather than a citation. The `p=1` slope of 0.9755 (vs. the exact
classical value 1) reflects ordinary finite-`T`/finite-ensemble bias at this sample size, not a
disagreement in kind — consistent with the `Var(X_{160})=156.0` vs. `160` check above.

### 2.4 Why this regime cannot model an observed market

The one regime in which a quantum walk's statistics genuinely differ in kind from anything in this
repo's classical toolkit (Hawkes/rough-vol, problem 2, CONFIRMED) is `p=0` — zero intermediate
measurement over the entire horizon. A continuously-quoted, continuously-traded market is not that:
every executed trade is an observation of the price. §4.1 makes this precise and connects it to Q3.

---

## 3. Q3 — quantum probability: the one genuinely non-classical piece, and its fence

`research/problem10_quantum_paradigms/p10_quantum_probability.py`,
`results/p10_quantum_probability_results.json`.

### 3.1 The interference term is real, not a rebadged classical formula

Toy two-path choice model: an unobserved binary context `B` (`P(B=b1)=0.4`), a final binary
outcome `A` with classical conditionals `P(A=a1|B=b1)=0.7`, `P(A=a1|B=b2)=0.3`, and a
relative phase `theta2-theta1 = pi/3` between the two branches' probability amplitudes.

* **Classical law of total probability:** `P_classical(a1) = 0.4*0.7 + 0.6*0.3 = 0.46`.
* **Quantum, via raw complex-amplitude arithmetic** (construct `psi1 = sqrt(0.4*0.7) * e^{i*theta1}`,
  `psi2 = sqrt(0.6*0.3) * e^{i*theta2}`, sum, square modulus):
  `P_quantum = 0.6844994432064364`.
* **Quantum, via the closed-form interference identity**
  `P_quantum = P_classical + 2*sqrt(P(b1)P(a1|b1)P(b2)P(a1|b2)) * cos(theta2-theta1)`:
  `0.6844994432064365`. **Agreement between the two routes: 1.1e-16** — the closed-form identity is
  algebraically exact, not a curve fit.
* **Interference term:** `q = P_quantum - P_classical = +0.2245`. Scanning `theta`
  over its full range (721 points, half-degree resolution): `P_quantum` is
  indistinguishable from `P_classical` (within `1e-3`) at only **0.28%** of the *grid points*
  scanned — generically, the interference term is a real, nonzero departure from Kolmogorov
  probability, in contrast to Q1's path integrals (where the "quantum" answer is the classical
  answer at *every* parameter value, not just most of them).
  **Correction (adversarial verification):** that 0.28% figure is a grid-resolution artefact, not a
  resolution-independent statistic — 721 is chosen so that 2 of its grid points land exactly on
  `cos(theta)`'s zero-crossings (`theta = pi/2, 3*pi/2`, where `q(theta)` is smallest), because
  `(721-1)=720` is divisible by 4; a differently-phased 1000-point grid gives a different figure
  (`0.20%`). The correct, grid-independent quantity is the continuum measure of
  `{theta : |q(theta)| < 1e-3}`: since `q(theta) = 0.44900*cos(theta)`, the condition is
  `|cos(theta)| < 0.002227`, which by the small-angle approximation near each of `cos`'s two zeros
  has total measure `~4*0.002227 = 0.008908` radians out of `2*pi`, i.e. **`~0.142%`** — about half
  the originally reported figure. The qualitative conclusion (interference is nonzero at all but a
  negligible sliver of phase values) is unaffected either way; only the specific reported percentage
  changes.

### 3.2 The fence: it requires zero intermediate measurement, verified directly

Two explicit stochastic simulations, 2,000,000 trials each, sharing no code with each other or with
the closed-form check above:

* **"Measured" arm** — `B` is sampled first (classically), *then* `A` is sampled from the
  corresponding classical conditional. This is the operational meaning of "the intermediate
  variable was observed." Empirical frequency: `0.459815`. Binomial SE `~ 3.5e-4`.
  **`z = -0.52` vs. the classical prediction (0.46) — indistinguishable. `z = -636` vs. the
  quantum prediction (0.684) — overwhelmingly rejected.**
* **"Unmeasured" arm** — the final outcome is drawn directly from the coherent quantum
  distribution (the operational meaning of "B was never observed along the way"). Empirical
  frequency: `0.684244`. **`z = -0.72` vs. the quantum prediction — indistinguishable. `z = +634`
  vs. the classical prediction — overwhelmingly rejected.**

Interference is not a fragile numerical coincidence that measurement merely perturbs — it is
**switched off completely and reproducibly**, to within ordinary sampling noise at 2 million
trials, the instant the intermediate variable is actually observed. This is the same structural
fence Kendon & Tregenna proved for quantum walks (§2), independently confirmed here for the
completely different mathematical object (a discrete choice probability rather than a spatial
variance), by two entirely different simulations.

### 3.3 What is honestly not established here

* **The Yukalov–Sornette "quarter law" was not independently reproduced.** Their specific
  construction (averaging a particular interference statistic over multiple elementary prospects,
  the source of the published `~1/4` figure) was not read for this attempt, exactly as
  flagged in the survey verdict that selected this candidate (`claim_status: disputed`, no
  independent replication found by that survey either). This attempt's own generic
  uniform-phase calculation on its *own* toy model — `E[|q|]` when `theta` is drawn uniformly on
  `[0, 2*pi)` — gives `0.2859` by direct Monte Carlo (2,000,000 draws) against the closed form
  `2*sqrt(P(b1)P(a1|b1)P(b2)P(a1|b2)) * (2/pi) = 0.2858` (agreement to 4 digits, as
  expected for `E[|cos(theta)|] = 2/pi`, a standard identity). **This is a different number from
  Yukalov–Sornette's `1/4`, computed under a different (and simpler) assumption, on this attempt's
  own toy model — it is not a check of their claim in any sense and is labelled as such in the
  script's own output.**
* **No bridge from this micro-level (single-choice) interference object to any aggregate,
  market-level statistic was found or constructed here.** This repeats, rather than resolves, the
  survey's own negative finding on this point.
* **This section's evidence is entirely about a toy decision model, not a price process.** Nothing
  here bears on whether real human trading decisions exhibit measurable quantum-like interference
  — only on the *mathematical* fact that such interference, if present, requires exactly the
  no-intermediate-measurement condition established in §3.2.

---

## 4. Synthesis — the measurement fence, and why it closes both Q2 and Q3 for a market

### 4.1 Proposition 2 (new to this attempt)

> **Proposition 2 (the measurement fence).** Let `Y` be any observable whose law is asserted to
> follow non-classical (Kolmogorov-violating, or non-Gaussian-in-a-way-no-classical-Markov-process
> produces) statistics *because* it is computed via coherent superposition over an intermediate,
> structurally unmeasured degree of freedom `Z` — a quantum walker's coin/position history before
> the readout (Q2), or a decision-maker's unresolved context before the choice (Q3). Then:
> (i) the non-classical content of `Y`'s law vanishes identically at `p=1` (fully measured) and is
> present at `p=0` (fully unmeasured) — established directly for both Q2 and Q3 (§2.3's explicit
> 8-point sweep and §3.2's two endpoints, respectively) — and, for Q2 specifically, §2.3's sweep
> shows this is not merely a two-point fact but a smooth, monotonic collapse in `p`, already losing
> most of its ballistic character by `p=0.05`; (ii) a continuously-quoted, continuously-traded
> market is, by definition, a process in
> which every executed trade constitutes an observation of the price (and, for any microstructural
> `Z` a model might posit as "intermediate" — order-book state, latent regime, market-maker
> inventory — every subsequent quote or fill is *evidence about* `Z`, which is operationally a
> measurement of it in exactly the Born-rule sense the theorem requires); hence (iii) **no
> observable, tradeable market statistic can retain the non-classical content of either Q2 or Q3,
> for the same structural reason in both cases** — not because the specific numbers happen to be
> small, but because the market's own defining feature (continuous observability) is exactly the
> condition both theorems name as the one that erases the effect.

This is new in the sense that Q2 (quantum walks, studied by quantum-computing theorists) and Q3
(quantum probability, studied by quantum-cognition psychologists) are disjoint literatures with, as
far as this attempt's search found, no prior cross-reference connecting their no-go conditions —
each field's own "decoherence kills it" result (Kendon–Tregenna for walks, §2.3; the folklore
"measurement destroys interference" for quantum cognition, verified concretely here rather than
merely asserted, §3.2) is usually stated as a fact about that field's own object, not as one
instance of a single principle applied to markets specifically. Proposition 2 states the shared
mechanism once and applies it directly to the market-observability question this candidate was
surveyed for.

### 4.2 The structural echo of problem 9's Theorem 2

This is the same *shape* of result problem 9 found in an unrelated sub-field: `notes/
problem9_quantum_monte_carlo/analysis.md` §4.2's Theorem 2 proves that an *unknown* coherent
per-Grover-iterate phase collapses quantum amplitude estimation's speedup to exactly the classical
Fisher-information rate, for every schedule, depth, shot count, and noise level — coherence is the
resource, and any leakage of coherence (there: an uncharacterised phase; here: any per-step
measurement) collapses the quantum-specific content to zero, not merely degrades it. Problem 9's
Theorem 2 and this attempt's Proposition 2 are independent results in different areas of the
literature (quantum estimation theory vs. quantum walks/quantum cognition) that instantiate the
same general fact: **quantum advantage of any kind is a coherence budget, and every mechanism this
repo has examined for spending it — an unknown phase, a per-step position measurement, an executed
trade — is exactly the mechanism that empties the budget to zero.**

---

## 5. Resource check (inverted, as the survey predicted)

Unlike problems 8 and 9, this candidate needed no hardware-resource wall to reach a verdict, because
none of the three formalism families requires quantum hardware in the first place:

* **Path integrals (Q1)** are classical PDE/SDE solves and Gaussian linear algebra — every
  computation in §1 ran on one CPU core in well under two minutes combined, most of it
  (96.4 s) spent on 800,000 Monte Carlo paths for the stochastic-volatility cross-check, not on
  anything resembling a quantum circuit.
* **Quantum walks (Q2)** are unitary matrix evolutions on a state space of size `O(T)` — trivially
  classically simulable, consistent with this repo's own problem-8 finding that pure quantum states
  up to `n ~ 26-28` qubits (`~2^27 - 2^28` amplitudes) simulate exactly on this laptop's
  RAM (`papers/synthetic_market_transport_survey.md` §4.1); the walks built here (`T <= 800`
  positions) are many orders of magnitude smaller than that ceiling.
* **Quantum probability (Q3)** is a handful of complex numbers per toy model.

That absence of a resource wall is itself the informative fact, in the same inverted sense the
survey verdict anticipated: it removes the fastest, cheapest kill-path this repo's discipline
usually reaches for first (problem 9's Gate 1/Gate 2 device-number check killed that candidate in
minutes of exact arithmetic before any literature dive was needed), and forces the verdict onto the
mathematical-equivalence arguments in §1–§4 instead. **Total wall-clock for every numerical result
in this document, summed exactly from the five scripts' own reported `elapsed_seconds`:
`1.7717 + 96.4298 + 0.3183 + 94.3304 + 0.1502 = 193.00` seconds** — about 3.2 minutes, on the same
7.3 GB-RAM laptop with no GPU that runs this repo's other work, and zero contact with the
566/600 remaining IBM Quantum QPU-seconds or any RunPod GPU spend.

---

## 6. What this attempt establishes, and what it does not

**Established, by direct construction and numerical check (not only citation):**

* Q1's Feynman-Kac duality for GBM option pricing, to `1e-9`–`1e-14` precision across four
  independent numerical routes, including the striking exact-insensitivity-to-Trotter-slice-count
  result (§1.2).
* Q1's duality extended to Baaquie's own headline stochastic-volatility model, via a newly derived
  closed 4-moment ODE system checked against direct SDE simulation with a demonstrated
  discretisation-bias explanation for the one residual (`z=2.04 -> z=-0.32`) (§1.3).
* Q1's forward-rate field-theory reduction, elevated from a citation to a general Proposition
  (Prop. 1) with a concrete `1e-15`-level numerical instance (§1.4).
* Q2's ballistic scaling and Konno's exact constant, reproduced to 5 significant figures by direct
  simulation, and the Kendon–Tregenna decoherence collapse, measured as a smooth, monotonic
  variance-scaling-exponent trajectory from 2.00 to 0.98 as a function of measurement probability
  `p` (§2).
* Q3's interference term as a genuinely non-Kolmogorov object (two independent routes, `1e-16`
  agreement) and its complete, directly-measured collapse under intermediate observation
  (`z=+/-630`-scale rejections) (§3).
* Proposition 2, a new structural argument unifying Q2's and Q3's no-go conditions and applying
  them specifically to market observability, with an explicit structural echo to problem 9's own
  Theorem 2 (§4).

**Not established, stated plainly:**

* **This does not refute quantum probability or quantum walks as mathematical objects.** Both
  contain real, checkable, non-classical content (§2, §3.1) — the claim is narrower: neither
  survives the specific condition (continuous observability) that defines a traded market.
* **The Yukalov–Sornette quarter law was not independently checked.** §3.3 states exactly what was
  and was not computed here; the survey's own `disputed` status on that claim is unchanged by this
  attempt.
* **Proposition 2 is a structural argument, not a full impossibility theorem for every conceivable
  market microstructure model.** A sufficiently exotic construction in which some genuinely
  unobserved latent variable persists *between* trades (rather than being revealed by them) is not
  excluded by this argument in full generality — only the natural reading, in which every
  executed trade is treated as an observation of the traded quantity, is covered. Stating and
  closing that generalisation rigorously (if a market microstructure model exists in which a latent
  `Z` is provably never revealed by the trade sequence) is not attempted here.
* **The forward-rate Monte Carlo convergence slope (`-0.40` vs. an expected `-0.5`) is measured at
  only 5 log-spaced sample sizes on an 8-dimensional toy curve** — adequate to confirm the
  direction and rough rate, not a precision instrument; the load-bearing check for Proposition 1 is
  the exact (`1e-15`) direct linear-algebra identity, not the Monte Carlo slope.
* **None of this bears on whether quantum *hardware* (rather than quantum *formalism*) could ever
  help this repo's actual computational workloads** — that question was already closed, separately
  and on different grounds, by problems 8 and 9. This attempt is purely about the mathematical
  content of the formalism as a market *model*, independent of any device.
* **Timings are laptop timings** under whatever background load existed at run time (one Euler-
  Maruyama sub-run initially ran far slower under an inefficient memory layout — a real bug in an
  early version of `p10_pathintegral_stochvol.py`, fixed and re-run; the reported 193.0 s reflects
  the corrected, final scripts). Nothing in the verdict turns on a factor of 2 in any wall-clock
  number; every load-bearing quantity above is either an exact algebraic identity or a
  multi-sigma statistical comparison.

---

## 7. Reproduction

```
cd research/problem10_quantum_paradigms
python p10_pathintegral_gbm.py         # Q1 base case: 4 independent routes, GBM option price
python p10_pathintegral_stochvol.py    # Q1 harder case: moment-ODE vs Monte Carlo, stoch-vol
python p10_forward_rate_field.py       # Q1 forward-rate case: Proposition 1, toy 8-maturity check
python p10_quantum_walk.py             # Q2: Konno constant + Kendon-Tregenna decoherence collapse
python p10_quantum_probability.py      # Q3: interference identity + measurement-fence check
```

Total: **193.0 s**, 0 QPU-seconds, 0 GPU-hours. The only external inputs referenced anywhere in
this document are problem 8's committed `ibm_marrakesh` device snapshot (cited once, in §0/§5, for
contrast only — never a load-bearing input to any verdict here) and this repo's own prior survey
and problem-9 documents, read in full before this note was written. No network call was made by any
script in `research/problem10_quantum_paradigms/`.
