# Problem 8 — Design: is a synthetic market simulation's *transport displacement* a lead indicator?

*Branch `problem8-synthetic-market-transport`. Written 2026-08-06, downstream of
`papers/synthetic_market_transport_survey.md` (commit `49e074e`).*

**Status: DESIGN ONLY. Nothing has been trained, no market data has been touched for any
predictive quantity, and this document is not yet frozen** — freezing happens at the end of
§7's gate stage, per §7.6. Arithmetic: `research/problem8_synthetic_transport/p8_design_arithmetic.py`
(this pass) and `p8_resource_arithmetic.py` (survey pass). Both re-runnable, no model code.

**Commissioning question** (user's words, treated as a hypothesis to validate, not a mandate):

> "test hypothesis to reject null if synthetic trading market simulation can positively be a
> lead indicator by transporting probability distribution using frontier neural network
> (opinion: hybrid quantum-classical boltzmann restricted machine? validate and treat as my
> guide opinion)" … "apply native programming language, customised dependencies are considered
> if you want to invent something new to overcome breakthrough, novelty, barrier; no partial
> complete unless are validated that is failed to reject"

---

## 0. Verdict on the user's architecture opinion, stated first

Three claims, three answers. The survey reached these; this pass **re-verified the load-bearing
citations independently and changed two of the survey's own design conclusions** (§1).

| the user's claim | verdict | why |
|---|---|---|
| "synthetic simulation is a **lead indicator**" | **ill-posed as stated; restated and kept** | Proposition 1 (survey §1.4): `S = g(F_t, U)` ⟹ `I(Y;S) ≤ I(Y;F_t)`. A simulator cannot lead its own conditioning set. The testable residue is *comparative*: does the transport functional extract predictive content a **matched-capacity direct forecaster on the identical `F_t`** does not? §2 makes that operational. |
| "by **transporting probability distribution**" | **kept — this is the novel part, and it survived a second search** | The signed entropic displacement between the simulated conditional law and the realised trailing law is precise, computable, and untested as a predictor. The nearest thing in the literature is the **variance risk premium** (§1.5) — which is the same shape of object and *does* predict, but is built from option prices, i.e. from information genuinely outside `F_t`. That precedent both legitimises the functional form and predicts a much weaker effect here. |
| "using a **hybrid quantum-classical restricted Boltzmann machine**" | **rejected as the vehicle — and replaced with a cheap local test of its own premise (Arm Q0)** | Four independent grounds in survey §6; re-confirmed here, plus the strongest counter-case (Layden et al.) read and found not to rescue it (§1.4). But rather than reject by citation, §3.6 specifies **Arm Q0**, a ~3 GPU-hour experiment on the user's own data that tests the *premise* of quantum-assisted RBM training directly and can, in principle, revive the quantum route with a pre-registered trigger. |

**One-line summary.** Keep the transport idea, drop the Boltzmann machine, replace "lead
indicator" with a comparative predictive-content test, and run the whole thing on
**BTCUSDT perpetual 1-minute data** rather than a 24×5 instrument — because that is the one
instrument where the statistically detectable effect size and the economically viable effect
size are within ~2.4× of each other rather than ~12× (§6.3).

---

## 1. What this pass changed relative to the survey

The survey's §7 listed seven things it could not establish. Five were chased; **four of them
changed the design**, which is why this section exists rather than a straight elaboration of
survey §5.

### 1.1 The survey's primary statistical test is built on a null that is provably invalid in general — **REPLACED**

Survey §5.2 proposed **Giacomini–White (2006)** conditional predictive ability as the primary
test. GW was listed as UNVERIFIED-SOURCE ("cited but not read").

> **Zhu & Timmermann, "Can Two Forecasts Have the Same Conditional Expected Accuracy?"
> (arXiv:2006.03238, stat.ME).** Abstract, verbatim: *"The approach for testing equal predictive
> accuracy for pairs of forecasting models proposed by Giacomini and White (2006) assumes that
> the parameters of the underlying forecasting models are estimated using a rolling window of
> fixed width and incorporates the effect of parameter estimation in the null hypothesis. **We
> show that a necessary and sufficient condition for the conditionally expected loss differential
> of two forecasting models to be a martingale difference sequence is that the outcome is a
> simple average of the two forecasts.** When the forecasts contain parameter estimation errors,
> this means that the conditional mean of the outcome has to be a function of past estimation
> errors—a condition that fails in many situations. We also show that the null can fail even in
> the absence of parameter estimation for many types of stochastic processes in common use."*
> **[VERIFIED — abstract read verbatim from the arXiv record. Confidence: high on the quotation;
> moderate on my reading of its scope, since I did not read the proofs (the PDF fetch returned
> unparsed binary).]**

**Consequence, and it is not cosmetic.** The GW null is not "the two forecasts are equally good";
it is "the conditional loss differential is a martingale difference sequence", and Zhu–Timmermann
show that is a much stronger and generally false requirement. A GW rejection here would be
uninterpretable — it could be rejecting the MDS property rather than equal accuracy.

**Replacement (§5.1):** a **forecast-encompassing conditional-moment test** —
`E[(Y_{t+h} − f^D_t) · s_t] = 0` — whose null is unambiguous (a single regression coefficient
is zero), combined with a **surrogate-calibrated** null distribution rather than an asymptotic
one, in line with this repo's problem-7 practice (`SYNTHESIS.md`: the martingale-placebo
by-product). Clark–West is likewise demoted to a reported secondary, since its null is also a
population-MSPE statement whose finite-sample behaviour under a rolling scheme is exactly what
is in dispute.

### 1.2 The transport signal is *not* estimable the way the survey implied — **FIXED, and the fix is the design's main technical enabler**

Survey §5.2 defines the signal on path laws and §2.2 insists on adapted Wasserstein. It never
asked whether `AW` between *empirical* path laws converges. It does not.

> **Proposition 2 (the empirical path measure is `AW`-inconsistent).** Let `μ` be the law of a
> discrete-time process `(X_1, X_2)` on `R^d × R^d` whose first marginal `μ^1` is atomless and
> whose kernel `μ_{x}(dx_2)` is `μ^1`-a.s. non-degenerate. Let `μ̂_n` be the empirical measure of
> `n` i.i.d. paths. Then a.s. the `n` first coordinates are distinct, so under `μ̂_n` every
> conditional law is a Dirac mass, and for every `p ≥ 1`
>
>     AW_p(μ̂_n, μ)^p  ≥  E_{y ∼ μ^1} [ V_p(μ_y) ],      V_p(ν) := inf_a ∫ |a − z|^p ν(dz) > 0,
>
> **uniformly in `n`.** In particular `AW_p(μ̂_n, μ) ↛ 0`.
>
> *Proof.* Any bicausal coupling `π` of `μ̂_n` and `μ` factorises as a coupling `π_1` of the first
> marginals together with, `π_1`-a.e. `(x,y)`, a coupling of the conditional laws
> `μ̂_n(·|x) = δ_{x_2}` and `μ_y`. The cost of coupling a Dirac at `a` with `μ_y` is
> `∫|a−z|^p μ_y(dz) ≥ V_p(μ_y)`. Integrating against `π_1` and taking the infimum over `π` gives
> the bound; the second marginal of `π_1` is `μ^1`. ∎ **PROVEN** (elementary; two lines, given in
> full, so no citation risk).

This is not a novel observation — it is the standard motivation for the adapted-empirical-measure
literature, and the point is stated in that literature as *"statistical aspects of the adapted
Wasserstein distance are bottlenecked by the failure of empirical measures to converge under this
distance"* (arXiv:2401.14883 abstract). **[Confidence: high on Proposition 2, which I proved
above; moderate on the attribution, which is from the arXiv record of Hou's paper, not a primary
reading of Backhoff et al.]** But the survey did not notice it, and it invalidates the obvious
implementation: computing `AW_2` between 256 sampled simulated paths and 128 realised blocks
returns a quantity that does **not** converge to the population `AW_2` no matter how many paths
are drawn.

Three fixes exist in the literature; the design uses the third.

| fix | source | rate | verdict |
|---|---|---|---|
| **adapted empirical measure** (quantise the conditioning path onto a grid whose mesh shrinks with `n`) | Backhoff, Bartl, Beiglböck & Wiesel, arXiv:2002.07261 — *"an adapted variant of the empirical measure that consistently estimates the laws of stochastic processes in full generality"*, with *"virtually the same optimal rates … known for the classical empirical measure wrt. Wasserstein distance"* | classical-`W` rates, i.e. `n^{−1/d}` — **curse of dimensionality**, and at `d = 60` that is unusable | rejected |
| extension to `R^d`, a.s. convergence + rates under moment conditions | "Convergence of adapted empirical measures on `R^d`", arXiv:2211.10162 / *Ann. Appl. Probab.* 34(5), 2024 **[authors not verified — cited by arXiv id and title only]** | same family | not needed |
| **smoothed adapted Wasserstein** — convolve both measures with an isotropic Gaussian of fixed width `σ` before computing `AW_p` | **Larsson, Park & Wiesel, "The fast rate of convergence of the smooth adapted Wasserstein distance", arXiv:2503.10827** (Mar 2025, rev. Mar 2026): *"the smooth adapted Wasserstein distance achieves the fast rate of convergence `E[AW_p^{(σ)}(μ̂_n, μ)] ≲ n^{−1/2}`"* for subgaussian measures, because *"any subgaussian measure convolved with a Gaussian distribution has locally Lipschitz kernels"* | **`n^{−1/2}`, dimension-free** | **adopted** |

**[VERIFIED — the Larsson–Park–Wiesel rate and mechanism read verbatim from the arXiv abstract.
Confidence: high on the statement, moderate on my use of it, since I did not read the proof and
in particular did not check how the implied constant depends on `σ` and `d`. §7's gate **V2**
measures the realised rate numerically at the design's actual `(σ, N, d)` rather than trusting
the asymptotic statement — that check is mandatory and is a stop condition.]**

Also found and adopted: **Hou, "Convergence of the Adapted Smoothed Empirical Measures"
(arXiv:2401.14883**, Jan 2024, rev. Sep 2025), which combines the two — the adapted empirical
measure alone *"lead[s] to fewer distinct samples"*, and the smoothed adapted variant
*"provide[s] as many distinct samples as desired"*, with convergence in mean, in deviation and
almost surely. That is the right estimator for a 256-path sample.

**This is the single most important technical change in this design pass.** Without it the
magnitude signal is a non-convergent statistic and the whole experiment is void; with it, it is
a `√n`-rate estimator at `d = 60`.

### 1.3 The survey's "AW is mandatory" design rule is right about the *generator* and wrong about the *signal* — **SCOPED**

Survey §2.2 concludes: *"Any transport-based signal in this design must be built on `AW_p` or a
computable upper bound of it, not on `W_p`."* That is correct for a signal defined on **path
laws**. It is vacuous for a signal defined on a **pre-registered finite-dimensional readout** of
the path: a measure on `R^m` carries the trivial filtration, so `AW_p = W_p` identically and the
Backhoff–Beiglböck discontinuity theorem has nothing to bite on.

So the adapted machinery enters this design in exactly two places, and the design says which:

1. **Generator training** — the generator's *conditional* laws must be right, and path-`W`
   fidelity does not control them. This is what the causality constraint buys, via
   **Acciaio, Eckstein & Hou, "Time-Causal VAE" (arXiv:2411.02947)**: they *"prove that the
   TC-VAE loss provides an upper bound on the causal Wasserstein distance between market
   distributions and generated distributions"*, which *"controls the discrepancy between optimal
   values of various dynamic stochastic optimization problems"*. **[VERIFIED at abstract level;
   proof not read; model size and code availability not stated in the record I could reach.]**
2. **The magnitude signal** `s^mag` (§4.2), which *is* a path-law functional and therefore does
   need smoothed `AW`.

The **directional** signal `s^dir` (§4.1) is deliberately defined on an `m = 3` readout, where
static entropic OT applies and estimation theory exists. Defining it on paths instead would be
more ambitious and has **no estimation theory for the map** — it is retained as a declared
*exploratory* arm only (§4.3).

### 1.4 The two remaining quantum leads were read; neither changes the rejection — **CLOSED**

- **arXiv:2606.27561, the "~89 % Wasserstein improvement" lead.** The survey recorded this from a
  secondary summary and flagged it as "the single highest-value verification target left". Read:
  it is **Waller, Caruso, Makris, Nilavalan & Liang, "Quantum Generative Diffusion Model for
  Real-World Time Series" (QDiffusion-TS), 25 Jun 2026**. The actual claim is *~44 %* Wasserstein
  reduction on Apple/Amazon data relative to "its classical counterpart", not 89 %, together with
  a claimed ~3-orders-of-magnitude parameter reduction per replaced module and up to 71 % RMSE
  improvement when used for augmentation. **The record I could reach does not state the classical
  baseline's architecture or hyperparameters, whether it was tuned symmetrically, the qubit
  count, or whether results are hardware or simulator.** That is precisely the Bowles–Ahmed–Schuld
  pattern the survey warned about, and it is also *not a Boltzmann machine* — it is quantum layers
  inside a classical diffusion transformer, so even taken at face value it is not evidence for the
  user's architecture. **Correction to the survey: the 89 % figure was wrong and should be read as
  ~44 %. [VERIFIED — figures from the arXiv record; UNVERIFIED on baseline tuning because the
  paper does not disclose it.]**
- **Layden, Mazzola, Mishmash, Motta, Wocjan, Kim & Sheldon, "Quantum-enhanced Markov chain Monte
  Carlo", *Nature* 619 (2023) / arXiv:2203.12497** — the strongest counter-case, unread by the
  survey. Abstract, verbatim: the algorithm *"performs Markov chain Monte Carlo (MCMC) … to sample
  from the Boltzmann distribution of classical Ising models"* and *"converges in fewer iterations
  than common classical MCMC alternatives on relevant problem instances, both in simulations and
  experiments."* **[VERIFIED — abstract read verbatim.]** This is real and relevant: an RBM's
  negative phase *is* Boltzmann sampling of a classical Ising model. But (a) the demonstrated
  gain is an **empirical iteration count on selected instances**, not a proven asymptotic
  speedup; (b) it needs a **gate-model QPU with one qubit per spin**, i.e. ≥94 qubits with deep
  circuits for the published finance RBM — far beyond IBM's 10-minutes-per-28-days Open Plan; and
  (c) survey §4.3's argument is unaffected: at every scale reachable here the negative phase is
  *exactly* computable, so there is no sampling error to reduce. **Arm Q0 (§3.6) tests (c)
  empirically instead of asserting it.**

### 1.5 A near-miss precedent the survey missed, and a very recent near-neighbour — **BOTH INCORPORATED**

- **The variance risk premium is the same shape of object as `s^dir`, and it works.** Bollerslev,
  Tauchen & Zhou, *"Expected Stock Returns and Variance Risk Premia"*, *Review of Financial
  Studies* 22(11), 2009: the difference between an **implied** (forward-looking) variance and a
  **realised** variance predicts future excess returns, explaining, on the abstract's own account,
  more than 15 % of quarterly excess-return variation over 1990–2005. **[Confidence: moderate —
  abstract-level reading via search summaries, not the full paper; and this is an *in-sample* R²
  on a short sample, a figure that later literature has repeatedly cut down out-of-sample. Do not
  quote it as an effect-size target.]** Its relevance is conceptual and it cuts **both ways**:
  it establishes that a *gap between a model-implied law and a realised law* is a legitimate,
  established class of predictor — and it establishes that the working member of that class draws
  its implied law from **option prices**, which are information outside the price history. By
  Proposition 1 our simulator has no such source. So the honest prior is that `s^dir` should be
  **substantially weaker** than the VRP, and any large effect should be treated as a bug until
  proven otherwise. §7.5 turns this into a pre-registered "too good to be true" audit trigger.
- **Llorens-Terrazas & Meitz, "Generative Predictive Distributions for Time Series"
  (arXiv:2606.16773, 15 Jun 2026)** — a cGAN-based conditional predictive-distribution framework
  applied to equity returns, realised variance and realised covariances, with *"estimation in our
  applications taking approximately one minute on a standard laptop"*. **[VERIFIED at abstract
  level.]** It does **not** test a distributional functional as a return predictor, so the
  novelty claim survives. It does two things to this design: it is a legitimate cheap
  cross-check for Arm D, and its runtime is a standing rebuke to any budget that assumes a
  generator of this kind must cost hundreds of GPU-hours (§6).
- **Mazhar & Pham, "Direct Estimation of Schrödinger Bridge Time-Series Drifts: Finite-Sample,
  Asymptotic, and Adaptive Guarantees" (arXiv:2605.05432, 6 May 2026)** — the survey flagged this
  as possibly pre-supplying the drift theory and said "read it first". Read: it analyses *"a
  direct Nadaraya–Watson plug-in estimator"* of the SB drift, proving *"a uniform non-asymptotic
  bound for admissible bandwidth pairs, a pointwise CLT under genuine undersmoothing, and an
  adaptive bandwidth selector satisfying an oracle inequality"*, plus a matching minimax lower
  bound, under *"Hölder regularity, a marginal-density floor, and bounded support"*.
  **[VERIFIED — abstract read verbatim.]** It does supply the theory; the design therefore
  **reuses it rather than rebuilding it**, and inherits its warning: the estimator is
  nonparametric, so the drift must be read off a **low-dimensional** coordinate or the rate
  collapses. That independently corroborates §1.3's decision to define `s^dir` on `m = 3`.

---

## 2. Operational definition of "lead indicator", and the hypothesis

### 2.1 What "lead indicator" is allowed to mean here

Proposition 1 forbids the informational reading. The design replaces it with three conditions
that are individually checkable. `s_t` is a **lead indicator for horizon `h`** iff:

- **(L1) Measurability.** `s_t` is a function of `F_t` only — enforced by causal masking in the
  generator, by construction of every feature, and by a mandatory **timestamp audit** (§7.1/G1)
  that re-derives every input's last-touched bar index and asserts it is `≤ t`.
- **(L2) Incrementality.** `s_t` carries predictive content for `Y_{t+h}` *given the baseline
  forecast* — i.e. it survives a forecast-encompassing regression against arm D.
- **(L3) Non-redundancy.** That content is **not** attainable by a matched-capacity direct
  forecaster trained on the identical `F_t` — i.e. `ΔR²_OOS(S vs D) > 0`.

**L1+L2 alone is not the user's hypothesis**; it would only say "this is a useful feature".
Only **L1+L2+L3** supports the claim that *simulating and then transporting* does something a
forecaster does not. The design tests all three and reports them separately, because the most
likely real-world outcome is L1 ✓, L2 ✓, L3 ✗ — a positive that means much less than it looks.

### 2.2 The frozen hypothesis

Fix instrument `I`, horizon `h = 60` minutes, and a single common information set `F_t` (§3.1)
used **identically** by every arm.

> **H0 (to be rejected).** Conditional on `F_t`, the transport signal `s_t` has zero incremental
> out-of-sample predictive content for the realised `h`-step outcome `Y_{t+h}` relative to the
> matched direct forecaster D. Formally, in the OOS encompassing regression
>
>     Y_{t+h} − f^D_t  =  α + β · s_t + u_{t+h},
>
> **`β = 0`**; equivalently `ΔR²_OOS(S vs D) ≤ 0`.
>
> **H1.** `β ≠ 0` with `|ρ(s_t, Y_{t+h} − f^D_t)| ≥ ρ_floor` (§6.3), the sign consistent across
> folds, replicated on at least one secondary instrument, surviving Holm–Bonferroni across the
> four primary comparisons, and significant against the **surrogate-calibrated** null of §5.2 —
> not merely against an asymptotic one.

Two target families are pre-registered, and they are **not** symmetric in expectation:

| family | target `Y_{t+h}` | signal | role |
|---|---|---|---|
| **DIR** | signed `h`-step log return | `s^dir` (§4.1) | **the user's hypothesis.** Primary. |
| **MAG** | realised volatility over `[t, t+h]` | `s^mag` (§4.2) | Secondary **and positive control** (§7.3). Volatility is strongly predictable; if the pipeline cannot find that, the pipeline — not the market — is what failed. |

**Anti-fooling clauses, inherited verbatim from this repo's scar tissue** (`SYNTHESIS.md`):

1. **Equalise `F_t` across every arm.** Any input available to S is available to D, byte for
   byte, including the coarse trailing block-readout channel that `ν_t` is computed from (§3.1).
   This is the single easiest way to fake a positive and is audited in G1.
2. **Test the series that generates the decision.** `Y_{t+h}` is the mid-to-mid log return over
   exactly `[t, t+h]`, with no re-basing, no gap deletion, no session stitching. On a 24/7
   instrument (§3.2) there are no gaps to delete — which is a reason for choosing it.
3. **A control exonerates only the features it actually varies.** The GARCH null (§7.2/V1) is
   chosen because it differs from the data in *precisely* the dimension claimed (conditional mean
   given `F_t` is exactly zero) while retaining the nuisance the pipeline might otherwise exploit
   (volatility clustering).
4. **Freeze protocol, seeds and decision rule before any OOS number exists**, and commit the
   frozen file (§7.6).
5. **Report the placebo distribution as the null**, not the asymptotic one (§5.2).

---

## 3. Architecture

### 3.1 The common information set `F_t` (frozen; identical for S, D, and — where applicable — E)

Two branches, so that `ν_t` is exactly a function of `F_t`:

- **Fine branch:** the last `L = 240` one-minute bars × `d = 6` channels — log return, log
  range proxy, realised vol over the trailing 5/15/60 min, taker-buy volume share (order-flow
  imbalance, native in the Binance data), and log volume z-score.
- **Coarse branch:** the last `K = 128` **completed, non-overlapping** 60-minute block readouts
  × `m = 3` channels (block log return, block realised vol, normalised signed path area). This
  is 128 hours ≈ 5.3 days.
- **Deterministic:** `sin/cos` of time-of-day and day-of-week.

`ν_t`, the realised trailing path law, is the empirical measure of the `K = 128` coarse-branch
blocks. **It is therefore a deterministic function of an input that arm D also receives** — which
is what makes the S-vs-D comparison honest under Proposition 1, consequence 3.

### 3.2 Arms

| arm | what it is | GPU? |
|---|---|---|
| **U** | unconditional floor: stationary block bootstrap of historical 60-min blocks | no |
| **E** | econometric control: HAR-RV for MAG; zero-mean / AR(1) for DIR | no |
| **D** | **matched direct forecaster** — same TCN backbone, same `F_t`, same seeds, same training budget, a quantile/CRPS head. No sampling, no transport. | yes |
| **S** | **the hypothesis** — same TCN backbone, conditional **flow-matching** head with causal masking; signal = transport functionals of `(μ̂_t, ν_t)` | yes |
| **S⁻** | *ablation:* the same trained generator, but the signal is `μ̂_t`'s own conditional mean / quantiles. **No transport step.** Isolates whether transport adds anything over the generator. | free (reuses S) |
| **S_static** | *ablation:* transport on the `m = 3` readout with plain (unsmoothed, unadapted) OT. Isolates whether the causal/smoothed machinery earns its place. | free (reuses S) |
| **Q0** | the quantum-premise test (§3.6). Not a forecasting arm. | yes, ~3 h |

**The ablation ladder S / S⁻ / S_static is the part that makes a result interpretable rather
than a yes/no**, and it is nearly free because all three read off the same trained generator and
the same sampled paths. It separately falsifies the two halves of the user's idea: "does
simulating help" (S⁻ vs D) and "does transporting help" (S vs S⁻).

### 3.3 Backbone and capacity — sized to the *effective* sample, not the bar count

The survey proposed a 1.25 M-parameter TCN. **That is over-parameterised by a factor of ~50
against the effective sample and the design does not use it.** The argument, re-derived here:

> The number of *independent* prediction events is `bars / h`, not `bars`. Stride-1 training
> windows inflate the gradient-sample count ~60× without adding independent targets — adjacent
> targets share 59 of their 60 minutes. Over the frozen 24-month rolling training window
> (§4.4) there are **17,520** independent 60-minute blocks.

| rung | `C` | layers | params | params / independent sample | fwd GFLOP/sample |
|---|---|---|---|---|---|
| small | 32 | 8 | 29 k | 1.67 | 0.0147 |
| **mid (default)** | **64** | **12** | **165 k** | **9.41** | **0.0885** |
| large | 128 | 16 | 854 k | 48.75 | 0.4719 |
| *survey's rung* | 128 | 24 | 1 247 k | **71.19** | 0.7078 |

At 9.4 params per independent sample even the default rung is on the wrong side of the
over-fitting rule of thumb, so **`small` is a live candidate and not a formality** — which is
precisely why the rung is validation-selected rather than asserted.

Dilated causal TCN, kernel 3, sequence 300 (240 context + 60 horizon). **The rung is selected on
validation folds inside the development region only (§4.4) and then frozen**; `small` and `large`
bracket it, and the survey's rung is retained solely as a declared over-capacity robustness arm.
**VERIFIED-HERE** (`p8_design_arithmetic.py` §2).

**Generative head: conditional flow matching**, deterministic ODE. ~~8 Euler steps at sampling
time~~ — **superseded by amendments A2/A3 (§10): the reference measure is a driftless Gaussian
random walk, not white noise, and the integrator is Heun (2nd order) with 8 steps = 16 function
evaluations.** The original reasoning — sampling is ~35 % of the total budget (§6.1) and 8 steps
versus a 50-step DDPM is a ~6× saving on that term — was correct about cost and wrong about
accuracy: at this design's actual target covariance an 8-step Euler integration against a white
base delivers **27.6 %** of the target dispersion *even with the exact velocity field*, which is
the entire ~3.9× under-dispersion the first dev-scale run exhibited. See §10/A2 for the
measurement and §7.4(d) for the gate that now catches it.

**Causality constraint:** encoder/decoder masked so the induced coupling is causal, per
Acciaio–Eckstein–Hou. Per §1.3 this is load-bearing for *generator correctness*, not for the
directional signal's definition, and the design says so rather than over-claiming.

### 3.4 What is genuinely novel (build it) versus what should be a library call (do not rebuild it)

The user's allowance — *"customised dependencies are considered if you want to invent something
new"* — is honoured by inventing **exactly two** numerical kernels, and the arithmetic says which
two. Everything else is a library call, because rebuilding it would be work without novelty.

**REUSE, unmodified:**
- TCN + conditional flow matching training: PyTorch. Standard, well-tested, and the survey's own
  §1.5 warning means the generator is a *component*, not the contribution.
- Static entropic OT / Sinkhorn: `POT`. 2.6×10⁷ flop per event, 6 s over the *entire* study.
- SB drift estimation: the Nadaraya–Watson plug-in with the adaptive bandwidth selector of
  **Mazhar & Pham (arXiv:2605.05432)** — proven minimax-rate-optimal, so building a competitor
  would be strictly worse work.
- RBM contrastive divergence, HAR-RV, block bootstrap, Holm–Bonferroni: standard.

**BUILD, and build native (compiled: Rust/C++ or CUDA, not a Python loop):**

1. **A smoothed nested/bicausal OT solver** at this design's shape (`T = 60` steps, `N = 256`
   simulated vs `K = 128` realised, adaptive conditioning bins, Gaussian smoothing width `σ`).
   *Why it does not exist:* `POT` has no bicausal solver; the adapted-OT literature's reference
   code is research-grade and not written for 200 k evaluations. *Why native:* the flop count is
   trivial (3.9×10⁸/event → **92 s of arithmetic across the whole study**) but the control flow
   is a 60-deep backward recursion over ~8 conditioning cells with irregular access, i.e.
   ~10⁸ Python-interpreter iterations if written naively — **hours-to-days of pure overhead on a
   92-second computation** (197,100 events × 60 steps × 8 cells ≈ 9.5×10⁷ inner iterations; at a
   conservative 1 µs of interpreter overhead each that is ~26 hours of doing nothing).
   That ratio is the entire justification, and it is the honest kind:
   this kernel is *overhead-bound*, which is exactly where a compiled implementation is worth
   writing and nowhere else. **VERIFIED-HERE** (`p8_design_arithmetic.py` §4).
2. **An exact RBM negative-phase enumerator** for Arm Q0 — a chunked reduction over `2^{n_h}`
   hidden configurations. A naive PyTorch version materialises a `2^{n_h} × n_v` tensor and dies;
   the computation is **bandwidth-bound, not flop-bound** (§3.6), which again is precisely the
   case where a hand-written kernel earns its place.

**Explicitly NOT built:** any Boltzmann machine as a *forecasting* arm, quantum or classical;
any quantum simulator; any re-implementation of diffusion/flow-matching training.

### 3.5 What is novel *scientifically* (as opposed to numerically)

1. The **signed entropic displacement of the current state** between a simulated conditional law
   and a realised trailing law, tested as a predictor (§4.1). No prior work found, in two
   independent searches.
2. The **smoothed-adapted-Wasserstein displacement as a regime gauge** — the first use of
   Larsson–Park–Wiesel's `n^{−1/2}` result to make a path-law transport statistic *estimable* in
   an applied predictive setting.
3. The **S / S⁻ / S_static ablation**, which converts "does the user's idea work" into two
   separately falsifiable sub-questions.
4. **Arm Q0**: a direct, local, hardware-free test of the *premise* of quantum-assisted Boltzmann
   training on real market data. As far as I can find, the quantum-RBM literature has never run
   the exact-negative-phase control at the scale where it is computable.

### 3.6 Arm Q0 — testing the user's opinion on its own terms, not by citation

Every quantum-assisted-RBM proposal rests on one premise: *the negative phase
`⟨v_i h_j⟩_{p_θ}` is intractable, contrastive divergence approximates it badly, and a quantum
sampler would do better.* Rather than reject the user's architecture purely by literature, **Q0
tests that premise directly, on the user's own market data, with no quantum hardware**, by
computing the negative phase **exactly** via
`Z = Σ_h e^{b·h} Π_i (1 + e^{a_i + (Wh)_i})`.

| `n_h` | `2^{n_h}` | flop/grad | flop-bound | **bandwidth-bound (chunked)** | 5 000 steps |
|---|---|---|---|---|---|
| 16 | 65 536 | 4.2e6 | 0.0 ms | 0.4 ms | 0.00 h |
| 20 | 1.05e6 | 6.7e7 | 0.1 ms | 6.0 ms | 0.01 h |
| 25 | 3.36e7 | 2.1e9 | 2.6 ms | 192 ms | 0.27 h |
| 28 | 2.68e8 | 1.7e10 | 20.5 ms | 1.53 s | 2.1 h |
| 30 | 1.07e9 | 6.9e10 | 81.8 ms | 6.14 s | 8.5 h |

**Correction to the survey:** survey §4.3 quoted "82 ms/gradient" at `n_h = 30` from the flop
count alone. The enumeration streams `2^{n_h} × n_v` floats, so it is **bandwidth-bound** and the
honest figure is ~6 s/gradient. The conclusion survives comfortably — `n_h ≤ 25` is trivially
cheap — but the survey's number was optimistic by ~75× and is corrected here. **VERIFIED-HERE.**

**Q0 protocol.** Kondratyev–Schwarz-style Bernoulli RBM, `n_v = 64` (4 series × 16-bit encoding
of the block readouts), `n_h ∈ {16, 20, 25}` plus one confirmatory `n_h = 30` run, 3 seeds,
trained three ways: **exact gradient**, **CD-1**, **CD-25**. Scored by held-out negative
log-likelihood (exactly computable at these `n_h`) and by KL on the discretised marginals, i.e.
Perot's metric. Cost: ~3 GPU-hours total.

> **Q0's pre-registered read-out, which is the falsifiable form of the user's opinion:**
> - **If exact ≈ CD-k** (held-out NLL gap below the seed-to-seed spread): the negative phase is
>   *not* the bottleneck on this data at this scale. **A better sampler — quantum or otherwise —
>   has nothing to fix, and the quantum-RBM route is closed empirically, on the user's own data,
>   not by citation.** This is the outcome the survey's §4.3 predicts.
> - **If exact ≫ CD-k** *and* the best `n_h` on validation is at the top of the ladder (so the
>   useful model is beyond exact enumeration): sampling quality genuinely binds, and the quantum
>   question becomes live again. **Trigger, stated in advance:** in that case the thing to
>   provision is **gate-model hardware for Layden-style quantum-enhanced MCMC (§1.4), not a
>   D-Wave annealer** — and the honest note is that a ≥94-qubit deep-circuit workload is well
>   beyond IBM's Open Plan (10 min / 28 days), so it would be a funded, separate project.

---

## 4. The signal — precise definitions

Let `μ̂_t = p_θ(· | F_t)` be the generator's conditional law over `[t, t+h]`, sampled as
`N = 256` paths; `ν_t` the empirical law of the `K = 128` trailing realised blocks (§3.1);
`π: R^{60} → R^3` the frozen readout `(block log return, block realised vol, normalised signed
path area)`.

### 4.1 `s^dir` — the directional signal (PRIMARY)

Let `T_ε^{ν→μ̂}` be the **entropic barycentric projection** from `ν_t^π` to `μ̂_t^π` at fixed
regularisation `ε` (Sinkhorn; Pooladian & Niles-Weed, arXiv:2109.12004). Let `x_t = π(`most
recently completed block`)`. Then

    s^dir_t  :=  ⟨e_1 , T_ε^{ν→μ̂}(x_t) − x_t⟩ / σ̂_t ,

with `σ̂_t` the trailing block-return sd (scale normalisation, so the signal is comparable across
volatility regimes).

**What it is, in words:** *"the market is currently at state `x_t`; where does the simulator's
conditional law put a market at that state?"* It is the rank/quantile-matched displacement of the
current state along the return coordinate.

**Why it is not trivially a difference of means.** The *average* displacement
`∫ (T_ε − id) dν` equals `mean(μ̂) − mean(ν)` identically, so an average-displacement signal
would collapse to a difference of means. Evaluating the map at the **current state** does not
collapse; it is a genuinely state-dependent, signed functional and it is where the shape of the
transport enters. **This distinction is a design contribution — the survey's §2.4 wording
("the drift `b*_t`") does not make it, and the obvious reading of that wording collapses.**

> **AMENDMENT A5 (2026-08-09, §10): it escapes that collapse and falls into a second one this
> section did not anticipate.** Because `ν_t` is a 128-block **pooled** law while `μ̂_t` is a
> **one-block conditional** law, the map must shrink — `a_t := sd(μ̂_t)/sd(ν_t) < 1` — and
> identically
>
>     s^dir_t  =  s^loc_t  +  s^disp_t  +  s^shape_t ,
>     s^loc = mean(μ̂)−mean(ν) over sd(ν)   (this is exactly the S⁻ ablation)
>     s^disp = −(1 − a_t)·z_t              (a restatement of the current state)
>     s^shape = the remainder
>
> with `z_t` the standardised current block readout. At the dev region's calibrated
> `a_t ≈ 0.855` the `s^disp` term alone is **~92 %** of `Var(s^dir)`, and it was 97 % at the
> first dev-scale generator's degenerate `a_t = 0.221`. The collinearity is therefore
> **structural to this section, not a generator defect**, and no amount of generator quality
> removes it. §5.1's P1 now controls for `z_t`; `s^shape` is reported separately; §7.2's V2
> resolution criterion is restated on the orthogonalised signal. Full text and the rejected
> alternatives: §10/A5.
>
> **AMENDMENT A6 (2026-08-10, §10) corrects the two numbers in the paragraph above.** `0.855` is
> the *median* of the dispersion ratio, not the moment a calibrated `a_t` matches (`rms(a_t) =
> 1.1365`, `sd(a_t) = 0.5682`), and the "~92 %" follows only from holding `a_t` constant. At a
> generator whose dispersion tracks trailing volatility the `s^disp` share is **~24 %**. The
> decomposition and the `z_t` control stand; "no amount of generator quality removes it" does
> not. §10/A6.

**Estimability.** Fixed `ε` and `m = 3`. Pooladian & Niles-Weed's estimator is the barycentric
projection of the entropic plan; **[UNVERIFIED-RATE — I could not confirm the explicit `n`, `d`,
`ε` dependence from the record I could reach; a secondary summary reports a dimension-free
`n^{−1/2}` in the semi-discrete case.]** The design therefore does **not rely on the asymptotic
claim**: gate **V2** (§7.2) measures the estimator's realised convergence at the design's actual
`(N, K, ε, m)` against an analytically known Gaussian-to-Gaussian ground truth, and a failure
there is a stop condition.

### 4.2 `s^mag` — the magnitude signal (SECONDARY + positive control)

    s^mag_t  :=  AW_2^{(σ)}( μ̂_t , ν_t )

— the **smoothed adapted Wasserstein distance** (§1.2) between the full 60-step path laws,
`σ` frozen as a fraction of the trailing per-minute return sd, computed by the native nested
solver of §3.4. Unsigned; targets realised volatility, not sign.

### 4.3 `s^path` — exploratory only

The bicausal-OT displacement of the current path at its first step. **Declared exploratory
because there is no estimation theory for a bicausal barycentric map**, cannot enter the primary
decision rule, and is reported with that caveat attached at the point of use.

### 4.4 Data, splits, folds

**Primary instrument: BTCUSDT perpetual, 1-minute, Binance public API.** Reasons, in order:

1. **No session gaps.** 24/7. Anti-fooling clause 2 forbids gap deletion and session stitching;
   on a 24×5 instrument the weekend is a permanent wedge between the fitted series and the traded
   series — exactly the wedge that downgraded problem 7's verdict.
2. **Free, public, verifiable, re-downloadable** — no broker feed, no gated vendor.
3. **Native order-flow proxy** (`taker_buy` volume share) already in the repo's own extraction
   format (`data/crypto_lowcap/BTCUSDT_1m.npz`: 1,051,200 bars = exactly 730 days, Aug 2024 →
   Aug 2026, with `close`, `volume`, `taker_buy`). **The extraction path already works; only the
   history needs extending** back to the perpetual's 2019-09 launch (~3.63 M bars, ~111 MB —
   negligible against 7.3 GB RAM).
4. **The best scientific-vs-economic ratio available** (§6.3).

**Secondary instruments (replication; cannot upgrade the primary verdict, can only corroborate
or contradict):**
- **ETHUSDT perp 1m** (same venue, ~6.7 yr) — tests robustness to the *instrument*.
- **EURUSD M1** (HistData/Dukascopy, 16 yr available; the most recent 84 months used so the fold
  geometry is identical to the crypto arms) — tests robustness to the *asset class and
  microstructure*, and has ample history for the full 6-fold geometry.
- *Optional third:* **XAUUSD M1** from the parent project — the user's own market. It supports
  only 5 folds (§6.3) and has the least power margin of the four, so it is reported alongside but
  does not count toward the replication requirement.

Requirement: the result must hold on the primary **and** in ≥1 of {ETHUSDT, EURUSD}.

**Frozen fold geometry** (identical across instruments so the arms are comparable):

- **Development region:** the earliest 24 months. Used for *everything* iterative — gate
  validation, capacity selection, hyperparameters, debugging, and as fold 1's training data.
  **No OOS statistic is ever computed on it.**
- **Walk-forward:** **6 consecutive OOS folds of 9 months each** (54 months), each preceded by a
  **fixed-width 24-month rolling training window** (fixed width, not expanding — this keeps the
  params-per-independent-sample ratio constant across folds, which an expanding window would not,
  and it matches the rolling-window convention the forecasting literature is written for).
- **Why 24 and not 30 months — the window length is set by power, not taste.** 24 + 54 = 78
  months fits inside BTCUSDT-PERP's ~82.8-month history (launch 2019-09) with ~4.8 months of
  slack. A 30-month window leaves room for only **five** folds and pushes the detectable `ρ` to
  0.0238, uncomfortably close to the pre-registered `ρ_floor` of 0.025. The cost of the shorter
  window is a tighter capacity budget (§3.3), which the ladder absorbs.
- **Counts:** 17,520 independent training blocks per fold; **6,570 OOS events per fold**;
  **39,420 OOS events pooled** on BTCUSDT.

---

## 5. Statistical test and null validation

### 5.1 Primary test — forecast encompassing, not Giacomini–White

Per §1.1, GW is dropped. On the pooled OOS sample, for each target family:

- **P1 (incrementality, L2):** OLS of the *baseline's* forecast error on the signal
  **and on the shared trailing-state control `z_t`** (amendment A5),
  `Y_{t+h} − f^D_t = α + γ z_t + β s_t + u`. Null `β = 0`. Reported with Newey–West HAC (short
  lag, since events are non-overlapping by construction) **and** with the surrogate null of
  §5.2, which is primary. `ρ̂` is the **partial** correlation of `s_t` with the baseline's error
  given `z_t` (Frisch–Waugh); `ρ_floor` is a statement about that quantity. The uncontrolled
  regression is reported alongside and is **never** the read-out — without the control a
  rejection is equally consistent with arm D under-fitting one of its own inputs (§10/A5).
  **Superseded by A6 (§10, resolved 2026-08-11): the binding control set widens to
  `[z_t, a_t, a_t·z_t]`,** `Y_{t+h} − f^D_t = α + γ₁ z_t + γ₂ a_t + γ₃ (a_t·z_t) + β s_t + u`,
  because the linear `z_t`-only control leaves the `a_t·z_t` interaction — itself `F_t`-measurable
  and available to D — unremoved (`gate_stage_results.md` §H.3.3, §N.1). This paragraph's
  equation and the `z_t`-only statistic it defines are retained and reported alongside, never as
  the read-out, per the same "report every option, bind one" discipline this paragraph already
  uses for the uncontrolled regression.
- **P2 (non-redundancy, L3):** `ΔR²_OOS(S vs D)`, paired across folds and seeds; null `≤ 0`.
  Amendment A5: the comparison is `(f^D, z_t)` versus `(f^D, z_t, s_t)`, with every coefficient
  estimated recursively on strictly prior events, so a positive `ΔR²` means the signal beats a
  baseline that already exploits the shared input. **Superseded by A6: the binding comparison is
  `(f^D, z_t, a_t, a_t·z_t, s_t)` versus `(f^D, z_t, a_t, a_t·z_t)`**, for the same reason.
- **P3 (ablation):** the same two statistics for **S vs S⁻** (does transport add over the
  generator?) and **S⁻ vs D** (does generating add over forecasting?), and **S vs S_static**
  (does the smoothed/adapted machinery add over plain OT?).
- **P4 (floor arms):** S vs E and S vs U, to confirm the whole stack beats the econometric and
  unconditional floors — a sanity requirement, not a claim.

Holm–Bonferroni across the **four primary comparisons** (2 families × {vs D, vs E}), `α = 0.0125`.
P3 is diagnostic and is *not* in the primary decision rule — it explains a result, it cannot
create one.

### 5.2 The null distribution is generated, not assumed

Three surrogates, each destroying exactly one thing:

- **N1 — block-permutation placebo (primary significance null).** Rebuild the instrument as
  `x_0 + cumsum(block-permute(Δx))`, permuting whole 60-minute blocks so the *within-block* path
  shape and the marginal increment law are preserved while the *cross-block* temporal ordering —
  the only thing `s_t` can be exploiting — is destroyed. Re-run the **entire pipeline** (train,
  sample, transport, test) on each surrogate. 200 replications (the binding cost, §6.1).
  `p = (1 + #{null ≥ real}) / (1 + R)`.
- **N2 — phase randomisation.** Preserves the autocovariance function (hence realised-vol
  structure) and destroys higher-order/nonlinear structure. Distinguishes "the signal is linear
  second-order structure the baseline already has" from "the signal is nonlinear".
- **N3 — interval estimation.** A non-overlapping **batch-means Student-`t`** interval, block
  length pre-registered from gate V3's measured coverage. **The percentile block bootstrap is
  excluded a priori** — problem 7's gate V2 found it never reached 0.85 coverage at any block
  length for a level statistic on one overlapping-window path, and that lesson transfers.

### 5.3 Reported alongside, never as the verdict

Clark–West and Diebold–Mariano-with-HAC, for comparability with the forecasting literature, each
annotated with the caveat that their nulls are population statements whose finite-sample validity
under a rolling scheme is exactly what §1.1 puts in dispute.

---

## 6. Compute budget — the honest verdict

All figures **VERIFIED-HERE** (`research/problem8_synthetic_transport/p8_design_arithmetic.py`),
at 0.84 TFLOP/s effective on the GTX 1650 (2.8 TFLOP/s peak × 30 % utilisation: small 1-D convs,
no tensor cores) and a 15× ratio for an RTX 4090 on this workload class.

### 6.1 The numbers

Protocol: 6 folds × 5 seeds × 2 GPU arms = **60 training runs** per instrument, plus OOS sampling
for 30 fold-seeds (6,570 events × 256 paths × 8 ODE steps each), plus an 18-run capacity-selection
pass confined to the development region.

| rung | 1 run | 60 runs | sampling | **total, 1 instrument** | **total, 3 instruments** |
|---|---|---|---|---|---|
| small (29 k) | 0.05 h | 3 h | 2 h | 17 h (0.7 d) | 27 h (1.1 d) |
| **mid (165 k) — default** | **0.31 h** | **18 h** | **12 h** | **42 h (1.8 d)** | **103 h (4.3 d)** |
| large (854 k) | 1.64 h | 98 h | 63 h | 174 h (7.2 d) | 497 h (20.7 d) |
| *survey's 1.25 M rung* | 2.46 h | 148 h | 95 h | 254 h (10.6 d) | 738 h (30.7 d) |

(capacity-selection pass: 12 GPU-h, included in the "total" columns)

Not in the table, and each small: **Arm Q0** ~3 GPU-h; the **transport layer** ~100 s *in total*
across all 197,100 fold-seed-events (§3.4 — it is 4 orders of magnitude below the generator and
must not influence any architecture decision); the **N1 surrogate null**, which is the one item
that can blow the budget — 200 full-pipeline replications is 200× the training cost if taken
literally. **Mitigation, pre-registered:** N1 re-trains the generator on **20** surrogates
(enough to measure the null's *location and scale*), and the remaining 180 replications re-use a
surrogate-trained generator with fresh sampling seeds. The inflation this induces in the null's
variance is measured in gate V4 and reported.

### 6.2 Verdict

> **The 4 GB GTX 1650 is sufficient in memory for every rung** — peak activations at batch 128
> are 0.33 GB (mid), 0.88 GB (large), 1.32 GB (survey rung); weights + Adam + gradients are
> 2.5–19 MB. **VRAM was never the constraint and a 2 GB card would do.**
>
> **The local machine is also sufficient in *time* for the primary instrument at the default
> rung: ~42 GPU-hours ≈ 1.8 days.** This **revises the survey's verdict** (342 GPU-h / 14 days),
> and the revision is driven by a substantive argument, not a re-guess: §3.3 shows the model must
> be ~7× smaller because the *effective* sample is 17.5 k blocks, not 6 M windows, and a smaller
> model is ~8× cheaper per sample.
>
> **Cloud is genuinely needed for the full frozen protocol, and here is the specific tier and
> the specific reason.** Three instruments × the N1 surrogate null × the large-rung robustness
> arm is where it breaks: 3 instruments at the large rung is **497 GPU-h ≈ 21 days** locally, and
> the surrogate null multiplies the primary instrument's cost by ~20× (mitigated to ~4× by the
> shared-generator shortcut above, which still means ~170 GPU-h ≈ 7 days locally for the null
> alone at the default rung). **Specify: one RunPod RTX 4090 24 GB** — 3 instruments at the
> default rung is **7 GPU-h ($2–5)**; at the large rung **33 GPU-h ($11–23)**; **budget
> 60–120 GPU-h ≈ $25–85** including the surrogate null, re-runs and failed configurations. An
> A5000 24 GB is an acceptable substitute (~2× the hours, similar total cost). **An 80 GB
> A100/H100 is not required and would be wasted money — no model in this design exceeds 1.4 GB of
> activations.** The 24 GB card is wanted for *concurrency* (4 configs at once, turning the debug
> loop from days into hours), not capacity.
>
> **Recommended split, which minimises spend:** run the **entire gate stage (§7.2), the capacity
> ladder, and Arm Q0 locally** — those are the iterative parts, they are cheap, and iterating on
> a rented instance is the expensive way to do it. Rent the 4090 only for the **frozen** main
> protocol and the surrogate null, which are embarrassingly parallel and run unattended.
>
> **The one hard local constraint is RAM, not VRAM:** retaining raw OOS paths costs 385 MB per
> fold-seed against 5.5 GB usable, so the pipeline must stream the pre-registered functionals and
> never materialise the path tensor. This is an implementation requirement, not a budget item.

**A standing check on all of the above:** Llorens-Terrazas & Meitz (§1.5) fit a comparable
conditional generative predictive distribution in *"approximately one minute on a standard
laptop"*. If the realised cost of one training run exceeds ~0.5 h at the default rung, the
implementation — not the hardware — is what should be examined first.

### 6.3 Power, and the two verdicts that must never be conflated

| instrument | folds | OOS events | `n_eff` (0.6 serial haircut) | `α` | detectable `ρ`, 80 % power | OOS `R²` |
|---|---|---|---|---|---|---|
| **BTCUSDT** (primary) | 6 | 39,420 | 23,652 | 0.0125 | **0.0217** | 0.047 % |
| EURUSD (replication) | 6 | 28,080 | 16,848 | 0.05 | 0.0216 | 0.047 % |
| ETHUSDT (replication) | 6 | 39,420 | 23,652 | 0.05 | 0.0182 | 0.033 % |
| *XAUUSD (optional, user's market)* | *5* | *23,400* | *14,040* | *0.05* | *0.0236* | *0.056 %* |

**`ρ_floor` is pre-registered at 0.025** — above every arm's detectable threshold, so a result at
the floor is genuinely powered on all four rather than borderline. XAUUSD, with only 5 folds
available, has the least margin (0.0236 vs 0.025) and is reported as the optional arm.
**VERIFIED-HERE** (`p8_design_arithmetic.py` §7).

The economic verdict is **separate and pre-committed as such**:

| instrument | `σ` over 60 min | round-trip cost | `ρ` needed to break even | ratio to detectable `ρ` |
|---|---|---|---|---|
| **BTCUSDT perp** | ~70 bp | 9.0 bp taker / 3.6 bp maker | 0.129 / **0.051** | 5.9× / **2.4×** |
| XAUUSD | ~12 bp | ~3 bp | 0.250 | 11.5× |
| EURUSD | ~6 bp | ~1.5 bp | 0.250 | 11.5× |

**This is the substantive reason BTCUSDT is primary.** The survey's arithmetic (on XAUUSD) put
the economically viable effect an order of magnitude above the statistically detectable one. On
BTCUSDT at maker fees the gap is **~2.4×** — still a gap, so the two verdicts remain separate,
but close enough that a strong scientific positive would be economically *interesting* rather
than automatically irrelevant. **[The `σ` and cost figures are order-of-magnitude planning
inputs, not measured on the data; they are re-measured on the development region during the gate
stage and the table is amended before freezing.]**

> **Two pre-registered verdicts, reported separately, never merged:**
> **(A) scientific** — does `s_t` carry incremental OOS predictive content? **(B) economic** —
> does it survive costs? **"A = yes, B = no" is the single most likely outcome and is pre-committed
> as a valid, complete result**, not a partial one, per the user's "no partial complete"
> instruction.

---

## 7. Gates, and what "reject" / "fail to reject" / "inconclusive" mean

### 7.1 Audit gates (must pass before any training)

- **G1 — timestamp audit.** For every feature and every arm, re-derive the maximum bar index
  touched and assert `≤ t`. Assert byte-identity of the `F_t` tensors handed to S and D. A
  failure here voids everything downstream.
- **G2 — data QC.** Gap census, duplicate-timestamp census, exchange-outage windows, price-scale
  discontinuities. Declared, not silently repaired. (The parent project's own high/close data-swap
  incident is the reason this is a gate and not a footnote.)

### 7.2 Synthetic-ground-truth gates — RUN FIRST, on no real data

Per this repo's hardest-learned rule: **validate the null against synthetic ground truth before
trusting it on real data.**

| gate | DGP / construction | PASS criterion | why it exists |
|---|---|---|---|
| **V0 — recovery** | a DGP where the transport displacement provably carries signal (two-regime process whose conditional law shifts one block *before* its mean does) | pipeline recovers the planted effect at ≥80 % power at the design's `n` | proves the pipeline *can* detect what it is looking for |
| **V1 — size, and the sharp control** | **GARCH(1,1) with i.i.d. symmetric innovations.** Conditional mean given `F_t` is exactly zero; volatility clustering is strong. | DIR family rejects at ≤ nominal rate; **MAG family *does* reject** | this is the control that "varies exactly the dimension claimed" (`SYNTHESIS.md` 2026-08-06). A DIR rejection here is a false positive by construction; a MAG non-rejection means the pipeline is blind |
| **V2 — estimator resolution** ⚠ | Gaussian-to-Gaussian, where the entropic map and `AW_2^{(σ)}` are analytically known | measured convergence in `N` consistent with `n^{−1/2}`, **and** the estimator's noise floor at `N`, `K = 128` below `ρ_floor = 0.025` in signal units — **amendment A5: measured on the `z_t`-orthogonalised signal, and `N` is a free parameter set by this criterion rather than fixed at 256; superseded by A6 (resolved 2026-08-11): measured on the `[z_t, a_t, a_t·z_t]`-orthogonalised signal** | **the stop condition.** §1.2/§4.1 rest on asymptotic rates I did not verify in the primary sources. If the estimator cannot resolve an effect of the size the study is powered for, the study is void *before* it starts. The raw-signal version of this criterion is **not** sufficient: at the first dev-scale generator it passed with +14.7 % margin while the transport-specific component failed by 0.5 %, and the pass was an artefact of a defect the run's own calibration would have flagged (§10/A2, A4). At three dev-scale runs the `z_t`-only-orthogonalised criterion has since failed outright (`gate_stage_results.md` §I.2, §L.7) with at most 10.8–13.5 % of what it resolves being transport-specific content — the A6-widened criterion is stricter still and has not yet been measured at a real generator (§10/A6, `gate_stage_results.md` §N.1.6) |
| **V3 — interval coverage** | the real design's overlapping/serial geometry, synthetic DGP | nominal-90 % interval covers in [0.85, 0.95] at every fold | problem 7's V2 failed exactly here and the naive bootstrap had to be discarded |
| **V4 — surrogate size and the shared-generator shortcut** | N1/N2 surrogates on a martingale DGP | placebo rejection rate ≤ nominal; the §6.1 shortcut's variance inflation measured and reported | validates the null *and* the budget compromise that makes it affordable |

**Amendment A8 (§10), 2026-08-11 — a selection is a measurement.** V2b does not merely *test* a
configuration, it *selects* the `(bins, σ)` pair every `s^mag` number in the study is computed
with. That selection is now required to be replicated over several independent seed blocks,
constrained by the same 5 % bias tolerance the gate then grades it against, conservative on
near-ties, stability-audited in every run, and drawn from device-independent noise. The rule and
the reason are in §10/A8; the failure that forced it is `gate_stage_results.md` §J.1 and §K.2.

**Amendment A9 (§10), 2026-08-11 — the 5 % V2b tolerance is a one-sided test on a noisy
statistic, and it is only a valid test at all at σ = 0.** Two further defects found applying A8
in full: the bias screen compared a point estimate against 5 % while ignoring that the statistic's
own seed-to-seed sd is ~3.5 % (`gate_stage_results.md` §M.5), and the 5 % target itself
(`aw2_analytic`, the *unsmoothed* bicausal distance) is provably not a valid comparison for
σ > 0 candidates, since equal-kernel smoothing on both laws can only weaken an adapted-Wasserstein
distance (proof and fix in §10/A9; `gate_stage_results.md` §O.5–§O.6).

### 7.3 The positive control (a gate on the real data, run before the primary read-out)

The MAG family must recover known volatility persistence: arm **E (HAR-RV) must beat arm U by a
large, unambiguous margin** in the pipeline's own OOS scoring. **If it does not, the pipeline is
broken and no DIR result may be reported.** This is what makes a DIR null interpretable — it
distinguishes "no signal" from "no pipeline".

### 7.4 Generator fidelity — a gate, never a score

Per survey §1.5, the generator is *never* scored on marginal realism. But if `μ̂_t` is not
recognisably a market simulation, the user's hypothesis was not tested. Gate only:
(a) simulated 60-min return kurtosis within [0.5, 2]× realised; (b) ACF of `|r|` at lags 1–10
inside the realised bootstrap CI; (c) **memorisation check** — nearest-neighbour distance from
simulated paths to *training* paths not systematically smaller than train-to-holdout, since
membership-inference leakage is documented in this generator family.

**Implementation requirements on (b), added 2026-08-09 because the first implementation of this
gate could not fail** (§D.2, §E.2). Three, all pre-registered here **before** the criterion is
next computed, because `p8_verify_dev_gate.py` established that the estimator-and-interval choice
is **outcome-determining** for §7.6(iv) and therefore may not be settled after seeing a number:

1. **Same estimator on both legs** — the within-block, per-window-demeaned ACF, since that is
   what the 60-step simulated paths admit. Comparing it against a full-series ACF over 1.05 M
   bars, as the first implementation did, is not a comparison.
2. **A confidence interval on the mean, resampled at the simulator's own window count.** The
   simulated statistic being tested is itself a *mean* over thousands of simulated windows, so
   the correct pairing is a CI for a mean, not a per-window **prediction** interval — the latter
   is ~`√n` times wider and is the only reading under which the observed generator passes.
   Matching the resample size to the simulated window count makes the interval a statement about
   the comparison's resolution rather than about the 17,519-window archive's precision, which is
   the concession that keeps the criterion from being vacuously strict. **Both choices are made
   here in the direction that makes the gate harder to pass**, which is the correct direction for
   a pre-registration written by someone who has already seen the failure.
3. **Criterion (b) appears in the gate's `pass` field.** A gate that cannot fail is not a gate.

The `acf_sim_positive_all10` statistic is **non-diagnostic and is not a criterion**: under this
estimator real BTCUSDT also goes negative (at lag 6), so a perfect generator would fail it.

**(d) CONDITIONAL CALIBRATION — NEW, amendment A4 (§10).** Criteria (a)–(c) are all
**scale-invariant** — kurtosis is computed on `simret/sd(simret)`, the ACF is normalised by its
own variance, the memorisation check uses paths divided by their own sd — so a generator whose
conditional law is 3.9× too narrow passes all three, which is exactly what happened. Since the
primary signal is a *displacement in the return coordinate*, the generator's conditional
dispersion is the fidelity property that most directly damages it, and it was absent from this
section. Gate, on the development region:

- **(d1) central-interval coverage.** The realised next-block return must fall inside `μ̂_t`'s
  central 50 % and 90 % intervals at within **±0.05** of nominal. (A 3.9× under-dispersed law
  covers ~0.30 at the nominal 0.90 — this criterion catches the defect on day one, and it is
  CPU-cheap and distribution-free.)
- **(d2) dispersion ratio.** `rms_t(a_t)` against the realised benchmark
  `sd_t[(Y_{t+h} − mean(ν_t))/sd(ν_t)]` must lie in **[0.75, 1.33]**.
- **(d3) ODE-discretisation stability.** The measured dispersion at the frozen step count and at
  4× that count must agree within **5 %**. This gates the *cause* rather than the symptom, and it
  is the criterion that sets the frozen integrator and step count (A3).
- The PIT histogram of `u_t = F_{μ̂_t}(Y_{t+h})` is **reported** (a U-shape is the signature of
  under-dispersion) but is not itself a threshold, per this section's "gate, never a score" rule.

**(d4) CONDITIONAL SKILL — NEW, amendment A7 (§10).** Criteria (a)–(c) and (d1)–(d3) are all
passed by a **zero-velocity** generator, whose output law simply *is* the reference measure
`N(0, σ̂_t√60)` — the reference is already scaled by `σ̂_t`, so a model with no conditional content
still produces a varying `a_t` and a varying `s_loc`. Nothing above therefore establishes that
`μ̂_t` depends on `F_t` at all, which is what the hypothesis needs. Gate, on held-out
development-region events:

- **the generator's CRPS must beat two conditionally uninformative references**, each with a
  moving-block bootstrap CI (block = 24 events) whose lower bound excludes zero: `N(0, σ̂_t√60)`
  (the reference measure), and — primary — `σ̂_t√60 · W` with `W` the pooled standardised outcome
  law of the **training** region, i.e. the same uninformative model handed the correct marginal
  *shape*. The marginal shape is free in exactly the sense `σ̂_t` is free, so a criterion that does
  not charge for it can be cleared by a model that learned the unconditional law and nothing else.
- **Reported, never binding:** the location / dispersion / shape decomposition of the skill,
  obtained by substituting the generator's own `m̂_t` and `ŝ_t` into the reference. The **location**
  component is the DIR family's premise; it is not gated, because at the design's own detectable
  effect size its statistic is to first order the same `ρ√n` §5.1's primary regression computes, so
  gating on it would make the fidelity check pass only when the hypothesis is already true.
- **Interpretation rule:** a (d4) pass without a positive location component certifies conditional
  information in the MAG direction only, and may not be reported as establishing the DIR premise.

### 7.5 The "too good to be true" trigger

If `|ρ̂| > 0.15` on the DIR family — i.e. within reach of the *tradeable* threshold and ~6× the
detectable one, and far above the option-implied VRP precedent (§1.5) which has genuinely
exogenous information that this design does not — **the result is treated as a suspected leak
until a full re-audit of G1 and of the `Y_{t+h}` construction clears it.** Per Proposition 1
there is no information channel that would justify an effect that size, so the prior on "bug"
exceeds the prior on "discovery".

### 7.6 Decision rule (to be frozen at the end of the gate stage, before any OOS number exists)

**REJECT H0** (the user's hypothesis is supported) requires **all** of:
1. G1, G2, V0–V4 passed, and the §7.3 positive control passed;
2. on **BTCUSDT**, DIR-family `β ≠ 0` **in the `[z_t, a_t, a_t·z_t]`-controlled P1 regression**
   (A5, superseded by A6 §10, resolved 2026-08-11 — `gate_stage_results.md` §N.1) with
   `|ρ̂_partial| ≥ 0.025`, N1 surrogate `p < 0.0125` (Holm), consistent sign in
   **≥ 4 of 6 folds**;
3. `ΔR²_OOS > 0` pooled for `(f^D, z_t, a_t, a_t·z_t, s_t)` over `(f^D, z_t, a_t, a_t·z_t)`
   (A5/A6), N1 `p < 0.0125` — i.e. **L3 holds, not just L2**;
4. replication with the same sign and uncorrected `p < 0.05` on **≥ 1 of the 2 secondary
   instruments**;
5. §7.5 not triggered, or triggered and cleared by re-audit.

**FAIL TO REJECT H0** (a complete, reportable result — and the more likely one) requires:
1. all gates passed, including V2 and the positive control — **so the study demonstrably had the
   power and the resolution to see the effect it was looking for**; and
2. pooled N1 `p > 0.05` on the DIR family.

Then the finding is stated plainly: *a transport-regularised conditional generative simulator's
displacement against the realised market carries no incremental predictive content over a
matched direct forecaster on the same information set, at ρ ≥ 0.025, on this instrument and
horizon* — with the ablation ladder (§3.2) reported to say **where** it failed.

**INCONCLUSIVE / UNDERPOWERED** — declared loudly, never absorbed — if **any** of:
- **(i)** V2 fails: the estimator's own noise floor **on the `[z_t, a_t, a_t·z_t]`-orthogonalised
  signal** (A5, superseded by A6 §10) exceeds `ρ_floor`;
- **(ii)** the §7.3 positive control fails: the pipeline cannot see a known signal;
- **(iii)** the measured serial-dependence haircut — measured on the **controlled** moment
  (A5/A6) — pushes `n_eff` below the requirement for `ρ = 0.03` (12,390);
- **(iv)** the §7.4 fidelity gate fails, **criteria (a)–(c), the calibration criterion (d)** (A4)
  **or the conditional-skill criterion (d4)** (A7): `μ̂_t` is not a market simulation, or its
  conditional law is not calibrated, or it carries no conditional information beyond the reference
  measure and marginal shape it is handed for free — so the hypothesis was not tested;
- **(v)** fold-to-fold sign instability with a significant pooled statistic — a regime artefact,
  not a signal.

**Note the design property that makes this compatible with "no partial complete": (i)–(iv) are
all evaluable *before* any OOS number is computed.** Inconclusiveness is therefore something the
gate stage discovers and reports up front — not an escape hatch available after the answer is
seen. Only **(v)** is post-hoc, and it is a specific, pre-defined pattern rather than a judgement
call.

---

## 8. What this design cannot establish (stated now, not later)

1. **It cannot rescue "leading indicator" in the informational sense.** Proposition 1 is a
   theorem. Even a full REJECT means "this estimator extracts more than that estimator", never
   "the simulation knew something the market did not".
2. **It cannot establish anything about quantum advantage.** Arm Q0 tests the *premise* of
   quantum-assisted RBM training on this data at this scale. A Q0 result of "exact ≈ CD" closes
   the route *here*; it says nothing about fault-tolerant hardware, and it is not a physics
   result.
3. **The negative literature findings remain search-based.** Two independent searches found no
   prior test of a simulated-vs-realised transport displacement as a predictor. That is
   absence-of-evidence over English arXiv/journal sources; practitioner grey literature was not
   searched.
4. **Three rate claims the design leans on were verified only at abstract level** — Larsson–Park–
   Wiesel's `n^{−1/2}`, Pooladian–Niles-Weed's map rate (worse: the explicit rate could not be
   confirmed at all), and Acciaio–Eckstein–Hou's causal upper bound. Gate **V2** exists precisely
   because of this and measures what matters numerically rather than trusting the asymptotics.
5. **One primary source remains unread and bears on §1.1's replacement test:** Giacomini & White
   (2006) itself, and the Zhu–Timmermann proofs (the PDF fetch returned unparsed binary both
   times). The design's response is to not depend on either — the surrogate-calibrated null needs
   no asymptotic theory — but the citation status is flagged rather than smoothed over.
6. **A REJECT would be a statement about one instrument, one horizon, one generator family.**
   The replication requirement (§7.6.4) guards against a single-series fluke; it does not
   establish generality across horizons or asset classes.

---

## 9. References added or corrected by this design pass

**Read at abstract/record level, quotations verified verbatim:**
- Zhu & Timmermann, *Can Two Forecasts Have the Same Conditional Expected Accuracy?*,
  arXiv:2006.03238 — **invalidates the survey's primary test.**
- Larsson, Park & Wiesel, *The fast rate of convergence of the smooth adapted Wasserstein
  distance*, arXiv:2503.10827 — **makes the magnitude signal estimable.**
- Hou, *Convergence of the Adapted Smoothed Empirical Measures*, arXiv:2401.14883.
- Backhoff, Bartl, Beiglböck & Wiesel, *Estimating processes in adapted Wasserstein distance*,
  arXiv:2002.07261.
- Mazhar & Pham, *Direct Estimation of Schrödinger Bridge Time-Series Drifts*, arXiv:2605.05432 —
  **supplies the drift estimator; reuse, do not rebuild.**
- Layden, Mazzola, Mishmash, Motta, Wocjan, Kim & Sheldon, *Quantum-enhanced Markov chain Monte
  Carlo*, *Nature* 619 (2023) / arXiv:2203.12497 — the strongest quantum counter-case; read,
  does not overturn the rejection.
- Waller, Caruso, Makris, Nilavalan & Liang, *Quantum Generative Diffusion Model for Real-World
  Time Series*, arXiv:2606.27561 — **survey's "89 %" corrected to ~44 %**, baseline tuning
  undisclosed, and not a Boltzmann machine.
- Llorens-Terrazas & Meitz, *Generative Predictive Distributions for Time Series*,
  arXiv:2606.16773 — near-neighbour; does not pre-empt the hypothesis; its runtime is a standing
  check on the compute budget.
- Hellstern, Maheshwari, Zaefferer, Braun & Döhler, *Variational Quantum Conditional Boltzmann
  Machines for Time-Series Forecasting: Architectures, Symmetric Hyperparameter Evaluation, and a
  Nonlinear Benchmark*, arXiv:2607.24065 (27 Jul 2026) — full title and abstract re-confirmed
  verbatim; the survey's characterisation is accurate.
- Acciaio, Eckstein & Hou, *Time-Causal VAE*, arXiv:2411.02947.
- Pooladian & Niles-Weed, *Entropic estimation of optimal transport maps*, arXiv:2109.12004 —
  **explicit rate NOT confirmed**; V2 measures it instead.

**Cited, not read, flagged:** Bollerslev, Tauchen & Zhou, *RFS* 22(11), 2009 (abstract level);
"Convergence of adapted empirical measures on `R^d`", arXiv:2211.10162 / *AAP* 34(5), 2024
(authors unverified); Giacomini & White, *Econometrica* 74(6), 2006; Clark & West,
*J. Econometrics* 138(1), 2007.

**Arithmetic:** `research/problem8_synthetic_transport/p8_design_arithmetic.py` (this pass),
`p8_resource_arithmetic.py` (survey pass).

---

---

## 10. Amendments

*Dated, numbered, and each one traceable to a specific finding. The document is still pre-freeze,
so the affected body sections carry an inline pointer rather than being left to silently disagree
with this section; nothing in the body has been rewritten to look as though it always said this.*

### 2026-08-09 — A1 to A5, downstream of the adversarial verification of the first dev-scale gate run

Source: `gate_stage_results.md` §D (first real run) and §E (independent adversarial
verification). Implementation: `research/problem8_synthetic_transport/`, commit range starting
`2c1b374`. Changelog with per-finding attribution: `gate_stage_results.md` §F.

---

**A1 — a gate stage may not resolve its own configuration by default. Affects §7.2.**

*Finding (§D.5, §E.1).* The first dev-scale run executed with `bins = 8, σ = 0.25` — the pair
gate V2 had **explicitly rejected** (−40 % relative bias against the analytic `AW_2`, 10 %
conditional-vol resolution at 1.99 sd versus 2.68 at the selected pair). It did so silently:
the driver read `results/gate_v2.json` inside a bare `except Exception:` and fell back to the
transport module's importable defaults, which happened to be the rejected pair. Every
`s^mag`-derived number in that run — V2c, the MAG `n_eff`, the MAG P1 — is therefore computed
with a rejected estimator, and nothing in the output said so.

*Amendment.* Add to §7.2, as a property of the gate stage rather than of any one gate:

> **Configuration resolution is itself gated.** No stage may substitute a default for a
> quantity another gate is responsible for selecting. Resolution failure — file absent,
> unparsable, missing its selection keys, selecting a configuration its own sweep never
> evaluated, or disagreeing with a fixed constant the code will actually use — is a **hard
> stop**, never a fallback. The **resolved** configuration, together with a hash of the file it
> came from and the code revision, is written into **every** stage's output, so that a result
> can never be separated from the configuration that produced it.

*Why it is a specification change and not a bug fix.* The design's §7 rests on "run the gates
first, then freeze"; a gate stage that can silently run on a configuration a prior gate rejected
does not implement that. The requirement is now stated where the gates are defined.

---

**A2 — the flow's reference measure is a driftless Gaussian random walk, not white noise.
Affects §3.3.**

*Finding (§E.3, §E.4).* The first dev-scale generator's conditional law was ~3.9× too narrow in
the block-return coordinate — the coordinate `s^dir` is built on — and §E.4 showed the V2
stop condition passed **because** of that defect: the Monte-Carlo error of a barycentric mean
scales with the spread of `μ̂`, so shrinking `μ̂` shrinks noise and signal together and the
attenuation ratio looks fine. Gate V2's own Gaussian toy, operating near the *calibrated*
dispersion, had failed the same criterion at `λ = 0.634`, and §4.4 of the results document had
dismissed that failure as a toy artefact. It was not.

*Root cause, measured rather than guessed* (`p8_dispersion_diag.py`, re-runnable, no GPU needed
for the decisive half). The training target is the within-block cumulative log-return path in
`σ̂_t` units. On the BTCUSDT development region its per-coordinate sd runs **1.62 → 9.16** from
`s = 0` to `s = 59`, and its covariance has **eigen-sds spanning 0.57 to 44.9**. The
flow-matching reference measure was `N(0, I_60)`: unit sd in every direction. For a Gaussian
base and Gaussian target the interpolant covariance `Σ_τ = (1−τ)²I + τ²Σ` commutes with `Σ`, so
the flow diagonalises in `Σ`'s eigenbasis and each eigendirection is an independent scalar ODE
whose exact gain is `√λ`. Discretising that gives, **for a perfectly trained model**:

| reference measure / coordinate | integrator | steps | NFE | attained ÷ target terminal sd |
|---|---|---|---|---|
| white `N(0,I)` on the path | Euler | 8 | 8 | **0.276** |
| white `N(0,I)` on the path | Euler | 32 | 32 | 0.612 |
| white `N(0,I)` on the path | Euler | 128 | 128 | 0.885 |
| white `N(0,I)` on the path | Heun | 128 | 256 | 0.986 |
| **Brownian / increment** | Euler | 8 | 8 | 0.848 |
| **Brownian / increment** | Euler | 32 | 32 | 0.960 |
| **Brownian / increment** | **Heun** | **8** | **16** | **0.997** |

The measured deficit in the dev run was `a = 0.221` against a calibrated `0.855`, i.e. **0.259**.
The prediction from discretisation alone is **0.276**. *(A6: against the correct benchmark
`rms(a_t) = 1.1365` the attained ratio is `0.210` against a predicted `0.276` — a 24 % gap, not
6 %. The diagnosis below rests on the step-count experiment and is unaffected.)* *The under-dispersion is not
under-training, not capacity, and not the `σ̂_t` normalisation of the target — it is the ODE
sampler integrating a flow whose reference measure is mismatched to the target by up to 45× in
the direction that carries the block return.* Confirmed empirically by training arm S both ways
on the development region (`p8_dispersion_diag.py full`): the white/Euler-8 generator's
dispersion ratio is 0.46 with 90 %-interval coverage 0.57, and raising the step count to 128
moves it to 0.62/0.70 — the deficit responds to *steps*, which is the signature of
discretisation and not of learning.

*Amendment.* §3.3's "conditional flow matching, deterministic ODE" is retained. The reference
measure is now specified, where before it was left implicit:

> **The flow's reference measure is a driftless Gaussian random walk at the trailing per-minute
> scale `σ̂_t`** — the natural reference for a cumulative log-return path, and the one that makes
> the base and the target commensurable in both scale and correlation structure. It is
> implemented as a white `N(0, I_60)` base in the **per-minute increment coordinate**
> `u = diff(path)`; `cumsum` is linear, causal and invertible, flow matching commutes with it
> (interpolant, velocity and conditional expectation all map through), and a prefix of `u`
> determines and is determined by the same prefix of the path, so §3.3's causal-masking
> argument and the induced coupling's causality are untouched. A secondary benefit: the
> velocity-matching MSE becomes homoscedastic across the 60 horizon coordinates, where against a
> white base the terminal coordinate carried ~50× the target variance of the first.

*What this does not claim.* It is not a post-hoc rescaling. No multiplicative correction is
applied to any sampled quantity; the reference measure is a modelling choice that leaves the
target law invariant in the exact-solution limit and changes only the conditioning of the
regression and the discretisation error — both of which were measured before and after.

---

**A3 — the ODE integrator and step count are set by a measured discretisation criterion, not by
cost. Affects §3.3 and §6.1.**

*Amendment.* The sampler is **Heun** (explicit trapezoid, 2nd order), 8 steps, **16 function
evaluations per path**. The step count is not frozen by fiat: it is the smallest that clears
§7.4(d3) — dispersion at `steps` and at `4 × steps` agreeing within 5 % — measured on the
development region for the rung actually selected. On the empirical check, Heun-8 drifts −3.3 %
against Heun-32 (passes) while Euler-8 drifts +10.9 % against Euler-32 (fails), which is why the
integrator changes and not merely the step count.

*Budget consequence, stated explicitly.* §6.1's sampling line item doubles (16 NFE against 8),
i.e. ~+35 % on the single-instrument total at the default rung. This is the honest alternative
to §E.4's projection that a *calibrated* generator would need `N ≈ 3,000–3,800` paths — a 12–15×
sampling cost — to restore V2c. That projection assumed the dispersion defect was permanent;
fixing the sampler is ~30× cheaper than paying for the defect.

---

**A4 — §7.4 gains a conditional-calibration criterion (d). Affects §7.4 and §7.6(iv).**

*Finding (§E.3).* All three of §7.4's original criteria are **scale-invariant**, so none of them
can see a calibration error, and the 3.9× defect was caught only indirectly, by criterion (b),
and only once (b) was implemented properly. A conditional generative model's calibration is the
fidelity property that most directly damages `s^dir`, and it was absent.

*Amendment.* §7.4(d), full text in §7.4 above: central-interval coverage at ±0.05 of nominal
(the binding criterion), dispersion ratio in [0.75, 1.33] of the realised benchmark, and
ODE-discretisation stability at 5 %. §7.6(iv) is widened to fire on (d) as well as (a)–(c).
Like the rest of §7.4 this is evaluable **before any OOS number exists**, which is what keeps
"no partial complete" compatible with an honest INCONCLUSIVE.

---

**A5 — the shared trailing state is controlled for, and `s^dir` is decomposed. Affects §4.1,
§5.1, §7.2/V2, §7.6.**

*Finding (§D.1, §E.3).* `s^dir` was 97 % of one of arm D's own input coordinates at the observed
generator, and — this is the part that is not a generator defect — it remains **~92 %** collinear
with `z_t` at a perfectly calibrated one. §4.1 anticipated the average-displacement collapse and
escaped it; it did not anticipate that a *pooled* reference law against a *conditional* simulated
law forces `a_t < 1` and hence a `−(1−a_t)z_t` term that dominates the displacement.

*Amendment.* Four changes, each stated where it binds:

1. **§4.1** now carries the exact per-event decomposition `s^dir = s^loc + s^disp + s^shape`.
   All three components are `F_t`-measurable and computed inside the transport step, so no
   regression and no look-ahead is involved in forming them.
2. **§5.1/P1** enters `z_t` as a control regressor; `ρ̂` becomes the partial correlation given
   `z_t`; the uncontrolled statistic is reported but is never the read-out. By Frisch–Waugh this
   is exactly a test on the orthogonalised signal, which is why it needs no causal
   orthogonalisation of `s_t` itself.
3. **§5.1/P2** compares `(f^D, z_t, s_t)` against `(f^D, z_t)`.
4. **§7.2/V2** measures the estimator's resolution on the orthogonalised signal, and `N` becomes
   a parameter set by that criterion. The `n_eff` haircut is measured on the controlled moment.

*Why this preserves the scientific content of the original hypothesis, and what it gives up.*
The commissioning question is whether *simulating and then transporting* extracts predictive
content a matched forecaster on the same `F_t` does not (§2.1/L3). A signal that is 92 % an
affine function of `z_t` — a coarse-branch channel arm D receives byte for byte — cannot answer
that question in either direction: a rejection would be consistent with arm D merely under-fitting
its own input, and a non-rejection would be consistent with the transport-specific part never
having been measured. Controlling for `z_t` removes exactly the component that both arms already
possess and leaves exactly the component the hypothesis is about. It is the same move §2.2's
anti-fooling clause 1 already makes at the *input* level ("any input available to S is available
to D") applied at the *statistic* level. What it gives up is honest and worth naming: `s^disp`'s
variation comes from `a_t`, a conditional-volatility-ratio forecast, so `a_t · z_t` is a genuine
state × vol interaction and is not pure restatement. It is removed from the DIR read-out anyway,
because vol content belongs to the MAG family, where `s^mag` tests it directly and where the
collinearity does not arise (`corr(s^mag, z_t) = −0.002` as measured).

*Two alternatives considered and rejected, recorded so the choice is auditable.*
(i) **Standardise both laws before transport**, so the map has unit slope. This removes `s^disp`
by construction but also removes `s^loc`, collapsing `s^dir` to a pure shape statistic and
discarding the location content that is the directional signal's main substance. Rejected: it
changes the estimand rather than the test.
(ii) **Replace the pooled `ν_t` with a conditional reference law** — e.g. arm D's own quantile
forecast — so both laws are one-block conditional and no shrinkage is forced. This is
scientifically interesting and remains available as a *declared secondary variant*, but it
changes the object under test from "simulated versus realised trailing law" to "simulated versus
forecast law", which is a different hypothesis from the one commissioned. Rejected as the primary.

### 2026-08-10 — A6, correcting A5's justification and re-opening its control set

**A6 — A5's factual justification is withdrawn; A5's action stands; the control set is an open
decision. Affects §5.1, §7.2/V2, §7.6.**

*Finding (`gate_stage_results.md` §G.4, §H.3).* A5 justified controlling for `z_t` by the claim
that `s^dir` remains "~92 % collinear with `z_t` at a perfectly calibrated generator", and that
this is "structural to design §4.1". **That figure is arithmetically wrong.** It benchmarks
`a_t = sd(µ̂_t)/sd(ν_t)` against 0.855, the *median* of `block realised vol / trailing sd`, and
holds it **constant**. The moment a calibrated `a_t` must match is `rms(a_t) = 1.1365` (both
because `Var(z_next) = E[a_t²] + o(1)` and because the V2c Monte-Carlo noise pools as
`rms(a_t)/√N`), and its dispersion is `sd(a_t) = 0.5682` — not zero. At a generator whose
conditional dispersion tracks trailing volatility, `R²(s^dir, z_t)` is **≈ 0.24**, and at an
oracle **≈ 0.13**. The `−(1−a_t)z_t` term is structural; its *dominance* is not, and no claim
that "no amount of generator quality removes it" should be frozen into this design.

*What is unchanged.* A5's four actions all stand: the `s^dir = s^loc + s^disp + s^shape`
decomposition, `z_t` as a P1/P2 control regressor with the partial `ρ̂` as the read-out, and V2
measured on the orthogonalised signal with `N` set by that criterion. Controlling for a shared
input is right whether it explains 92 % or 24 %.

*What is now open, and must be settled before §7.6's decision rule is committed.* Because `a_t`
varies, the residual A5's **linear** `z_t` control leaves behind is **99.9 % the `a_t·z_t`
interaction** (measured: residual sd 1.595 on `[1, z_t]`, falling to 0.041 on
`[1, z_t, a_t, a_t·z_t]`, against `s^loc`'s sd of 0.0415). Both factors are `F_t`-measurable and
both are fed to arm D, so a DIR rejection under the frozen control set is once again consistent
with arm D under-fitting one of its own inputs — the exact failure A5 exists to prevent, one
interaction up. A5's own text already concedes the interaction "is not pure restatement" while
asserting it is removed; it is not removed. Three options, none taken here:

(a) extend the DIR control set to `[z_t, a_t, a_t·z_t]`;
(b) make `s^shape` — `s^dir` net of `s^loc` and `s^disp` by construction, and already computed —
the DIR read-out, with `s^dir` reported alongside;
(c) declare the state × vol interaction in scope for the DIR family and defend it against §2.2's
anti-fooling clause, which would also require saying why it belongs in DIR rather than MAG.

*Why it is left open.* The choice changes the estimand, so it is a commissioning decision, not a
defect fix; and `gate_stage_results.md` §G.8 item 4 measures `a_t`'s realised dispersion at the
actual generator, which is the input any of the three options should be decided on.

> **A6 RESOLVED, 2026-08-11 (`gate_stage_results.md` §N).** This is a **later, dated resolution
> of an amendment that was itself already an amendment** — not a silent rewrite of the paragraph
> above, which stands as the historical record of what was found and why the decision was left
> open at the time. The decision was deferred through six subsequent sections
> (`gate_stage_results.md` §H.4, §I.7, §J.4, §L.7, §M.7) and is settled here, with full reasoning,
> in `gate_stage_results.md` §N.1. **Option (a) — extend the DIR control set to
> `[z_t, a_t, a_t·z_t]` — is adopted as PRIMARY / binding.** Options (b) (`s_shape` as the
> read-out) and the raw uncontrolled `s_dir` statistic are retained as reported, non-binding
> cross-checks; option (c) (declaring the interaction in scope for DIR) is rejected on the
> replicated evidence that arm D under-fits `z_t` (`CONTROL_ONLY z_t vs D`, `t = 2.155 → 2.431`
> across two independent generator draws — `gate_stage_results.md` §I.4, §L.6). The P1/P2
> equations in §5.1 and the V2c criterion in §7.2 are amended below to reflect this; §7.6's
> decision rule is amended to match. The choice is stated as a rule, not a preference: it
> completes an action A5 already committed to (removing dispersion-modulated content from the DIR
> read-out) that the linear `z_t`-only control did not achieve, and it does so by an *exact*
> algebraic identity — `s_disp = −(1 − a_t)·z_t = −z_t + a_t·z_t` lies exactly in the span of the
> extended control set, so `s_disp` is removed in full, not only its linear-in-`z_t` part. The
> honest cost is stated in `gate_stage_results.md` §N.1.4 and is not minimised here: this makes
> V2c resolution strictly harder, not easier, and the amended statistic's resolution at a real
> (non-null) generator has not yet been measured.


### 2026-08-11 — A7 and A8, downstream of the adversarial verification of the second dev-scale gate run

Source: `gate_stage_results.md` §J (adversarial verification of §I) and §G.3/§H.4, which specified
A7 twice without it being built. Implementation and changelog: `gate_stage_results.md` §K.

---

**A7 — §7.4 gains a conditional-SKILL criterion (d4). Affects §7.4 and §7.6(iv).**

*Finding (§G.3, §H.3, §H.4 item 1, §J.2.1).* Every criterion in §7.4, including the (d)
calibration block A4 added, is passed by a **zero-velocity generator** — one whose learned velocity
field is identically zero, so its output law *is* the flow's reference measure `N(0, σ̂_t√60)`.
(a)–(c) are scale-invariant; (d1)/(d2)/(d3) score 0.896 / 1.078 / 0.000 for that model and it
sweeps them outright once given the correct pooled shape; V2c-orthogonal passes for it at `N ≈ 45`.
The root cause is that the reference measure is already scaled by `σ̂_t`, so a model with **no**
conditional content still produces an `a_t` that correlates 0.43 with realised volatility and a
varying `s_loc`. §J.2.1's corrected statement of what the suite establishes is therefore: *the
generator is not the zero-velocity null, and whether `μ̂_t` varies with `F_t` — which is what the
hypothesis needs — is untouched.*

*Amendment.* Add to §7.4:

> **(d4) CONDITIONAL SKILL.** On held-out development-region events, the generator's predictive law
> for `Y_{t+h}` must beat, in **CRPS**, two conditionally uninformative reference laws, each with a
> moving-block bootstrap CI (block = 24 events) whose lower bound excludes zero:
> **(i)** `N(0, σ̂_t√60)`, the flow's reference measure; and **(ii)** `σ̂_t√60 · W`, where `W` is the
> pooled standardised outcome law estimated on the **training** region — the same
> conditionally-uninformative model given the correct marginal *shape*. (ii) is the primary: the
> marginal shape is free in exactly the sense `σ̂_t` is free, and a criterion that does not charge
> for it can be cleared by a generator that has learned the unconditional law and nothing else.
> **Reported, never binding:** the decomposition of the skill into location, dispersion and shape
> components, obtained by substituting the generator's own predicted location `m̂_t` and scale
> `ŝ_t` into the reference. The **location** component is the DIR family's premise, and it is
> reported rather than gated because at the design's own detectable effect size its statistic is
> to first order the `ρ√n` that §5.1's primary regression computes — gating on it would make the
> fidelity check pass only when the hypothesis is already true. **Interpretation rule:** a (d4)
> pass not accompanied by a positive location component certifies conditional information in the
> MAG direction only and may not be reported as establishing the DIR family's premise.

§7.6(iv) is widened to fire on (d4) as well as on (a)–(c) and (d1)–(d3). Like the rest of §7.4 it
is evaluable **before any OOS number exists**, and a failure means INCONCLUSIVE — "the hypothesis
was not tested" — never evidence against H0.

*Why it is a specification change and not a fix.* It adds a criterion the design did not have, it
is binding, and the choice of reference determines what the criterion means. All of it —
references, estimators, block length, pass rule and interpretation rule — is fixed in
`p8_skill.py`'s header before the criterion has ever been computed on real data, which is the same
pre-registration discipline §7.4(b) item 2 was written under and for the same reason.

---

**A8 — the V2b selection rule is bias-constrained, replicated and stability-audited, and the
gate's random draw is device-independent. Affects §7.2 and A1.**

*Finding (§J.1, §J.3.1, §K.2).* Gate V2 selects the `(bins, σ)` pair every `s^mag` number in the
study is computed with, by `argmax res_25pct` on a single-seed sweep. Re-running the identical code
with the identical hard-coded seeds selected a different pair — `(12, 0.5)` rather than `(16, 0.5)`
— on a 6 % margin in a Monte-Carlo ratio, with **9× the relative bias** (−0.238 against −0.027).
Three defects: the selection statistics were single-draw (the ratio's denominator is an sd from 48
replications, so the margin is inside its own noise); the rule was blind to §7.2's own V2b pass
criterion, so the gate could select a configuration its own verdict block then failed, with no
explanation attached; and near-ties were resolved by noise rather than conservatively. A fourth,
found while fixing them: the bias and monotonicity flags were computed at `σ = 0.0` regardless of
the selected smoothing width, i.e. they graded an estimator that was not the frozen one — the
failure mode A1 exists to forbid, one level down.

*Amendment.* Add to §7.2, as a property of any gate that *selects* a configuration:

> **A selection is a measurement, and is subject to the same standards.** A gate that freezes a
> configuration must (i) estimate its selection statistics over **several independent replication
> blocks** and report their spread, never a single draw; (ii) select **subject to** the criteria the
> gate itself will grade the selection against, so that a selection cannot be accepted while the
> verdict block records it as failing; (iii) treat candidates within one standard error of the best
> as tied and break ties **conservatively** — toward lower bias and lower variance — with the rule
> stated before the numbers exist; and (iv) report a **stability audit** (a leave-one-block-out
> re-selection, and the naive rule scored per block) so that instability is measured in every run
> rather than discovered by a later re-run. If no candidate satisfies the gate's own tolerance, the
> tolerance may be widened only along a pre-registered ladder, and the output must record both the
> tolerance used and that the selection is degraded.
>
> **The draw must be reproducible across machines.** `torch`'s CUDA normal fill assigns Philox
> sub-sequences to a launch grid whose block count is capped by the device's multiprocessor count,
> so the same seed is a different *sample* on a different GPU — which is the leading explanation for
> the re-selection above (run 1 local, run 2 on a rented card; identical code, identical seeds). Any
> gate whose output is a frozen configuration draws its base noise device-independently, and stamps
> the environment and a checksum of the draw into its output.

Consequences for A1: A1 required that a resolved configuration be traceable to the file it came
from; A8 requires additionally that the *selection recorded in that file* be reproducible and
audited, since a hash of an irreproducible selection pins only the bytes, not the decision.

*What is unchanged.* The candidate grid, the estimand (`res_25pct` against the analytic `AW_2²` on
the Brownian ground truth), §7.2's 5 % bias tolerance and the 2 sd resolution requirement. Only the
procedure that turns those measurements into a frozen pair, and the reproducibility of the
measurements themselves.

---

### 2026-08-11 — A9, two further defects found applying A8 in full (code only, no GPU run)

Source: `gate_stage_results.md` §M.5 (the bias screen's own noise) and §L.5 item 2 / §M.4 item 2
(the bias screen's target is invalid for `σ > 0`). Implementation and changelog:
`gate_stage_results.md` §O.5–§O.6.

---

**A9(i) — the V2b bias screen is a one-sided test on a statistic with a measured seed-to-seed sd
of ~3.5 %, not a raw comparison against 5 %. Affects §7.2/V2b.**

*Finding (§M.5).* At the run-3 frozen cell, per-seed biases spanned `[−0.066, +0.011]` — sd ≈
3.5 %, larger than the 5 % tolerance itself — so cells were excluded at well under one standard
error beyond the tolerance (`(16, 0.5)` at 0.59 SE, `(24, 0.5)` at 0.89 SE). A8's own principle
(iii) ("treat candidates within one standard error of the best as tied") was applied to the
*resolution* statistic but not to the *bias* screen that gates admission in the first place.

*Amendment.* The bias screen is now a one-sided test at a stated confidence level (90 %, Student-t
at `n_seeds − 1` degrees of freedom): a cell is excluded only if there is at least that much
confidence its *true* bias exceeds the 5 % tolerance, not merely because its point estimate does.
The verdict flag `V2b_bias_pass` is also re-pointed at the *same* seed-mean statistic the selection
itself used (it previously read a different, independently-drawn 24-replication figure, which is
why it could — and at run 3, did — disagree with the selection by ~3σ; `gate_stage_results.md`
§L.5 item 1).

---

**A9(ii) — the 5 % bias tolerance is only a valid test at σ = 0; smoothing can only weaken an
adapted-Wasserstein distance, never inflate it. Affects §7.2/V2b and §1.2.**

*Finding (§L.5 item 2, §M.4 item 2).* The bias screen grades every candidate — including
`σ > 0`, smoothed ones — against `aw2_analytic`, the closed form for the **unsmoothed** bicausal
distance. The observed bias at `σ > 0` is negative and its magnitude does not move cleanly with
`σ` across bin counts, which §L.5 read as "the screen structurally forbids smoothing" and §M.4
partly walked back ("systematic disadvantage, not prohibition").

*Proof, given here for the first time.* For equal-`σ` Gaussian smoothing applied independently to
two path laws `μ, ν`: **`AW_2^{(σ)}(μ, ν) ≤ AW_2(μ, ν)`.** *Construction:* take any bicausal
coupling achieving `AW_2(μ, ν)`, and additionally couple the two (same-scale, independent)
smoothing kernels **comonotonically** — apply the identical noise draw to both legs at each step,
a valid and causal choice since the two kernels have the same law at every step. This is one
*feasible* coupling of the smoothed laws `μ⋆K_σ` and `ν⋆K_σ`, and its cost equals the unsmoothed
coupling's cost exactly (the shared noise cancels in the position difference at every step). The
smoothed distance, an infimum over *all* couplings, is therefore at most this feasible coupling's
cost. **A smoothed estimator reading below `aw2_analytic` is consequently the expected direction
of a correct estimator, not evidence of one that is broken**, and grading it as biased for doing
so structurally disadvantages every `σ > 0` candidate regardless of estimator quality. What this
proof does *not* give is the exact finite-`(N, K, bins)` target a correctly-smoothed estimator
should converge to — the estimator adds independent per-atom noise to two *position-binned*
empirical clouds (the Hou / Larsson–Park–Wiesel construction, consistent as `N, K → ∞`), and
deriving its exact closed form at finite `(N, K, bins)` is a harder, unsolved problem: smoothing
breaks the Markov-in-position property that makes the `σ = 0` DP recursion exact, since a fresh,
non-cumulative noise term enters independently at every step.

*Amendment.* Per §M.4's own two named options, this pass takes **(ii): σ > 0 candidates are
exempted from the bias screen** (there is no valid target to grade them against yet) and compete
on resolution and monotonicity alone; deriving the exact smoothed closed form (§M.4's option (i))
remains open and is not attempted here. `§1.2`'s claim that the design's estimator has the
Larsson–Park–Wiesel `√n`-rate basis is therefore validated for the *estimator itself* (consistency
as `N, K → ∞` is what that literature proves) but the *finite-sample bias screen* that selects its
operating point cannot yet certify a numeric bias tolerance at `σ > 0` — only exempt it from an
invalid one.

*What is unchanged.* The candidate grid, the resolution and monotonicity criteria, the 5 %
tolerance itself (still binding at `σ = 0`), and A8's replication/tie-breaking/stability-audit
machinery, all of which apply exactly as before.

---

*Not yet frozen. Freezing occurs when §7.2's gates have all been run and §7.6's decision rule is
committed — before any OOS number exists. Any change after that commit is a dated amendment
appended to §10; the original text is not edited.*
